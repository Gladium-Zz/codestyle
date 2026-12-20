"""Exercise the offline design exchange using synthetic records only."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "project/tools/design_review.py"
EXAMPLE = ROOT / "examples/dual-review"


class DesignReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        for name in ("brief.md", "A.md", "B.md", "review.json"):
            shutil.copyfile(EXAMPLE / name, self.folder / name)
        self.file = self.folder / "review.json"
        self.record = json.loads(self.file.read_text(encoding="utf-8"))

    def run_tool(self, command="check", *args, code=2):
        self.file.write_text(json.dumps(self.record), encoding="utf-8")
        result = subprocess.run([sys.executable, "-B", str(TOOL), command, str(self.folder), *args],
                                encoding="utf-8", capture_output=True)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout if code == 0 else result.stderr

    def resolve(self):
        self.record["issues"]["D-02"].update(state="resolved", resolution="模拟：预算满足",
                                             evidence="测试夹具：模拟报告 42")

    def test_initial_prompt_does_not_read_or_reveal_answers(self):
        (self.folder / "A.md").unlink()
        text = self.run_tool("prompt", code=0)
        self.assertIn(self.record["A"]["brief"], text)
        self.assertNotIn("草案 B", text)
        self.assertNotIn("D-01", text)
        self.assertIn("A.md", self.run_tool("prompt", "--target", "B"))

    def test_cross_prompts_identify_only_the_target(self):
        for author, target in (("A", "B"), ("B", "A")):
            text = self.run_tool("prompt", "--target", target, code=0)
            self.assertIn(self.record[author]["review_of"], text)
            self.assertIn("草案 " + target, text)
            self.assertNotIn("草案 " + author, text)

    def test_pending_then_resolved_does_not_grant_approval(self):
        self.assertIn("D-02", self.run_tool(code=1))
        self.resolve()
        self.assertIn("不代表实施或发布批准", self.run_tool(code=0))
        del self.record["reason"]
        self.assertIn("reason", self.run_tool())

    def test_independence_and_self_review(self):
        for field, value in (("session", " DEMO-B "), ("model", "模拟作者乙"),
                             ("model", "未知"), ("session", "unknown"),
                             ("independent", "true"), ("review", "待填"),
                             ("review_of", self.record["B"]["review_of"])):
            with self.subTest(field=field):
                old = self.record["A"][field]
                self.record["A"][field] = value
                self.run_tool()
                self.record["A"][field] = old

    def test_stale_input_and_draft(self):
        for name in ("A.md", "B.md", "brief.md"):
            path = self.folder / name
            old = path.read_bytes().replace(b"\r\n", b"\n")
            path.write_bytes(old.replace(b"\n", b"\r\n"))
            self.run_tool(code=1)
            path.write_bytes(old + b"changed")
            self.run_tool()
            path.write_bytes(old)

    def test_symlink_not_echoed_and_shared_draft_rejected(self):
        path = self.folder / "B.md"
        path.unlink()
        try:
            os.link(self.folder / "A.md", path)
        except OSError as exc:
            self.skipTest(str(exc))
        self.assertIn("独立保存", self.run_tool("prompt", "--target", "B"))
        path.unlink()
        try:
            path.symlink_to(self.folder / "review.json")
        except OSError as exc:
            self.skipTest(str(exc))
        self.assertIn("符号链接", self.run_tool("prompt", "--target", "B"))

    def test_no_issues_and_matching_designs_are_allowed(self):
        # Separate files with the same proposal are legitimate.
        shutil.copyfile(self.folder / "A.md", self.folder / "B.md")
        self.record["A"]["review_of"] = self.record["B"]["review_of"].replace("A@", "B@")
        self.record["A"]["issues"] = []
        self.record["B"]["issues"] = []
        self.record["issues"] = {}
        self.run_tool(code=0)

    def test_recheck_cannot_switch_brief_or_use_its_own_record(self):
        self.record.update(round=2, new_evidence="模拟：预算要求")
        self.run_tool("check", "--previous", str(self.folder))
        (self.folder / "brief.md").write_text("换了需求", encoding="utf-8")
        tag = self.run_tool("prompt", code=0).split("brief: ")[1].splitlines()[0]
        for key in ("A", "B"):
            self.record[key]["brief"] = tag
        self.assertIn("共同任务变更", self.run_tool("check", "--previous", str(EXAMPLE)))

    def test_problem_links_and_resolution_evidence(self):
        self.record["A"]["issues"] = ["D-03"]
        self.assertIn("issues", self.run_tool())
        self.record["A"]["issues"] = ["D-01"]
        del self.record["issues"]["D-01"]["evidence"]
        self.assertIn("evidence", self.run_tool())

    def test_second_round_requires_new_evidence_and_prior_record(self):
        self.record["round"] = 2
        self.assertIn("new_evidence", self.run_tool())
        self.record["new_evidence"] = "模拟：补充内存限制"
        self.assertIn("--previous", self.run_tool())
        args = ("check", "--previous", str(EXAMPLE))
        self.assertIn("两轮上限", self.run_tool(*args, code=1))
        self.resolve()
        self.run_tool(*args, code=0)
        self.record["issues"]["D-02"]["question"] = "替换成无关问题"
        self.assertIn("D-02", self.run_tool(*args))
        del self.record["issues"]["D-02"]
        self.record["B"]["issues"] = []
        self.assertIn("D-02", self.run_tool(*args))

    def test_round_limit_and_invalid_types(self):
        for value in (True, 0, 3, "2", None):
            self.record["round"] = value
            self.assertIn("round", self.run_tool())
        self.record["round"] = 1
        self.record["B"]["issues"] = [{}]
        self.run_tool()
        self.record = []
        self.run_tool()

    def test_reject_duplicate_keys_and_empty_template(self):
        self.record = json.loads((ROOT / "project/docs/delivery/templates/review.json")
                                 .read_text(encoding="utf-8"))
        self.run_tool()
        self.file.write_text('{"round": 1, "round": 2}', encoding="utf-8")
        result = subprocess.run([sys.executable, "-B", str(TOOL), "check", str(self.folder)],
                                encoding="utf-8", capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("重复", result.stderr)
