"""Run with python3 -m unittest discover -s tests from the kit directory."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "export-report"
SCRIPT = ROOT / "project" / "tools" / "check_delivery.py"


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "中文 变更"
        self.folder.mkdir()
        self.change = (EXAMPLE / "change.md").read_text(encoding="utf-8")
        self.data = json.loads((EXAMPLE / "cases.json").read_text(encoding="utf-8"))
        self.cases = self.data["cases"]

    def run_check(self, *args, code=0, raw=None):
        (self.folder / "change.md").write_text(self.change, encoding="utf-8-sig")
        (self.folder / "cases.json").write_text(
            raw if raw is not None else json.dumps(self.data), encoding="utf-8")
        proc = subprocess.run([sys.executable, str(SCRIPT), str(self.folder), *args],
                              encoding="utf-8", capture_output=True)
        self.assertEqual(proc.returncode, code, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        return proc.stderr

    def passing_fixture(self):
        for item in self.cases:
            item.update(status="pass", candidate="artifact:42", evidence="fixture#"+item["id"])

    def test_plan_does_not_count_as_acceptance(self):
        self.run_check("--plan")
        self.assertEqual(self.run_check("--candidate", "build-42", code=1).count("未通过"), 6)

    def test_exact_candidate(self):
        self.passing_fixture()
        self.run_check("--candidate", "artifact:42")
        self.cases[0]["candidate"] = "artifact:41"
        self.assertIn("TC-01 被测版本", self.run_check("--candidate", "artifact:42", code=1))

    def test_missing_evidence(self):
        self.passing_fixture()
        self.cases[0]["evidence"] = "  "
        self.assertIn("evidence", self.run_check("--candidate", "artifact:42", code=1))

    def test_uncovered_and_unknown(self):
        self.change += "\n### AC-04 不允许匿名导出\n"
        self.cases[0]["covers"] = ["AC-77"]
        msg = self.run_check("--plan", code=1)
        self.assertIn("AC-04 未关联", msg)
        self.assertIn("不存在的 AC-77", msg)

    def test_duplicates(self):
        self.change += "\n### AC-01 重复定义\n"
        self.cases.append(copy.deepcopy(self.cases[0]))
        msg = self.run_check("--plan", code=1)
        self.assertIn("重复编号 AC-01", msg)
        self.assertIn("TC-01 用例编号重复", msg)

    def test_invalid_json(self):
        for raw in ("{", '{"cases":[],"cases":[]}'):
            self.run_check("--plan", raw=raw, code=2)

    def test_malformed_records(self):
        self.cases[0].update(covers=[{}], status=[], level="待填", id=1)
        self.cases.append(None)
        self.run_check("--plan", code=1)

    def test_fences(self):
        self.change += "\n```md\n### AC-77 示例\n```\n"
        self.run_check("--plan")
        self.change += "\n~~~\n"
        self.run_check("--plan", code=1)

    def test_blocked_and_skipped(self):
        self.passing_fixture()
        for status in ("blocked", "fail", "skipped"):
            self.cases[2]["status"] = status
            self.assertIn(status, self.run_check("--candidate", "artifact:42", code=1))

    def test_requires_mode_and_fixed_version(self):
        self.run_check(code=2)
        self.run_check("--candidate", "latest", code=2)

    def test_unfilled_template_rejected(self):
        templates = ROOT / "project" / "docs" / "delivery" / "templates"
        self.change = (templates / "change.md").read_text(encoding="utf-8")
        self.data = json.loads((templates / "cases.json").read_text(encoding="utf-8"))
        self.run_check("--plan", code=1)

    def test_baseline_catches_removal_even_with_full_coverage(self):
        self.cases.pop()
        self.run_check("--plan")  # AC-03 still has TC-05.
        msg = self.run_check("--plan", "--baseline", str(EXAMPLE), code=1)
        self.assertIn("TC-06", msg)
        self.passing_fixture()
        msg = self.run_check("--candidate", "artifact:42", "--baseline", str(EXAMPLE), code=1)
        self.assertIn("TC-06", msg)

    def test_baseline_checks_definition_not_just_ids(self):
        self.change = self.change.replace("5001 行时", "9001 行时")
        self.cases[0]["then"] = "只检查响应状态"
        self.cases[2]["covers"] = ["AC-02"]
        msg = self.run_check("--plan", "--baseline", str(EXAMPLE), code=1)
        for expected in ("AC-03", "TC-01", "then", "TC-03", "covers"):
            self.assertIn(expected, msg)

    def test_baseline_allows_new_tests_results_and_handoff(self):
        self.change += "\n交接已更新。\n"
        self.cases[2]["covers"].reverse()
        self.cases.append(dict(self.cases[0], id="TC-07", given="同一组织存在重名工单"))
        self.cases.reverse()
        self.passing_fixture()
        self.run_check("--candidate", "artifact:42", "--baseline", str(EXAMPLE))

    def test_new_acceptance_condition_requires_review(self):
        self.change += "\n### AC-04 新增导出格式\n"
        self.cases.append(dict(self.cases[0], id="TC-07", covers=["AC-04"]))
        msg = self.run_check("--plan", "--baseline", str(EXAMPLE), code=1)
        self.assertIn("AC-04", msg)

    def test_bad_or_self_baseline_fails_closed(self):
        self.run_check("--plan", "--baseline", str(self.folder), code=2)
        self.run_check("--plan", "--baseline", str(self.folder / "missing"), code=2)
        template = ROOT / "project" / "docs" / "delivery" / "templates"
        self.run_check("--plan", "--baseline", str(template), code=1)

    def test_baseline_detects_a_shared_file(self):
        self.run_check("--plan")
        other = self.folder / "snapshot"
        other.mkdir()
        try:
            (other / "change.md").symlink_to(self.folder / "change.md")
        except OSError as exc:
            self.skipTest(str(exc))
        msg = self.run_check("--plan", "--baseline", str(other), code=2)
        self.assertIn("独立", msg)

    def test_new_pending_case_still_blocks_candidate(self):
        extra = dict(self.cases[0], id="TC-07")
        self.passing_fixture()
        self.cases.append(extra)
        self.run_check("--plan", "--baseline", str(EXAMPLE))
        msg = self.run_check("--candidate", "artifact:42", "--baseline", str(EXAMPLE), code=1)
        self.assertIn("TC-07 未通过", msg)
