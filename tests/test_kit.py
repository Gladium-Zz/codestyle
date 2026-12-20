"""Smoke checks for a checkout or an unpacked kit; no platform CLI needed."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "project"
FORMS = ROOT / ".github/ISSUE_TEMPLATE"
ISSUES = "https://github.com/Gladium-Zz/codestyle/issues"


class KitTests(unittest.TestCase):
    def test_relative_markdown_links(self):
        for path in ROOT.rglob("*.md"):
            if ".git" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            self.assertEqual(text.count("```") % 2, 0, path)
            for ref in re.findall(r"\]\(([^)]+)\)", text):
                if ref.startswith(("https://", "http://", "#")):
                    continue
                target = (path.parent / ref.split("#", 1)[0]).resolve()
                self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), (path, ref))

    def test_shared_read_only_roles(self):
        for role in ("delivery-design", "delivery-qa", "delivery-review"):
            prompts = set()
            for platform in (".opencode", ".claude", ".codebuddy"):
                path = PROJECT / platform / "agents" / (role + ".md")
                pre, header, body = path.read_text(encoding="utf-8").split("---", 2)
                self.assertFalse(pre)
                self.assertIn("description:", header)
                if platform == ".opencode":
                    self.assertIn("mode: subagent", header)
                    rules = re.findall(r'action: ([^,]+), resource: [^,]+, effect: (\w+)', header)
                    self.assertEqual(rules[0], ('"*"', "deny"))
                    self.assertTrue(any(effect == "allow" for _, effect in rules))
                    self.assertTrue(all(action == "read" for action, _ in rules[1:]))
                else:
                    self.assertIn(f"name: {role}", header.splitlines())
                    self.assertIn("tools: Read", header.splitlines())
                for ref in re.findall(r"docs/delivery/[\w./-]+", body):
                    self.assertTrue((PROJECT / ref).is_file(), (path, ref))
                prompts.add(body.strip())
            self.assertEqual(len(prompts), 1, role)

    def test_portable_rules_are_in_both_entry_points(self):
        for path in (ROOT / "START.md", PROJECT / "AGENTS.md"):
            text = path.read_text(encoding="utf-8")
            for rule in ("L1", "L2", "L3", "L4", "探索", "工程", "维护", "轻量", "标准", "增强"):
                self.assertIn(rule, text)

    def test_collaboration_in_standalone_and_installed_guides(self):
        for path in (ROOT / "START.md", PROJECT / "AGENTS.md"):
            text = path.read_text(encoding="utf-8")
            for term in ("交叉评审", "两轮", "写入者", "自检", "未决"):
                self.assertIn(term, text, path)
            for name in ("COLLABORATION.md", "CALIBRATION.md"):
                self.assertIn(name, text)
                self.assertTrue((PROJECT / "docs/delivery" / name).is_file())

    def test_calibration_rubric_has_100_points(self):
        text = (PROJECT / "docs/delivery/CALIBRATION.md").read_text(encoding="utf-8")
        scores = re.findall(r"^\| [^|\n]+ \| (\d+) \|", text, re.MULTILINE)
        self.assertEqual(sum(map(int, scores)), 100)

    def test_feedback_links_match_upstream_forms(self):
        templates = {p.name for p in FORMS.glob("*.yml")} - {"config.yml"}
        self.assertEqual(len(templates), 4)
        urls = {f"{ISSUES}/new?template={name}" for name in templates}
        for path in (ROOT / "README.md", ROOT / "FEEDBACK.md", PROJECT / "docs/delivery/FEEDBACK.md"):
            text = path.read_text(encoding="utf-8")
            links = re.findall(r"\]\(([^)]+/issues/new\?[^)]+)\)", text)
            self.assertCountEqual(links, urls, path)
        self.assertIn(f"{ISSUES}/new/choose", (ROOT / "START.md").read_text(encoding="utf-8"))

    def test_feedback_is_opt_in_and_separate_from_business_issues(self):
        self.assertFalse((PROJECT / ".github/ISSUE_TEMPLATE").exists())
        for path in (ROOT / "START.md", PROJECT / "AGENTS.md"):
            text = path.read_text(encoding="utf-8")
            for rule in ("禁止自动上报", "业务项目", "docs/delivery/FEEDBACK.md"):
                self.assertIn(rule, text, path)

    def test_feedback_publication_notice_and_consent(self):
        # Offline smoke check of the checked-in layout, without a YAML dependency.
        chooser = (FORMS / "config.yml").read_text(encoding="utf-8")
        self.assertIn("blank_issues_enabled: false", chooser.splitlines())
        for path in FORMS.glob("[0-9]*.yml"):
            text = path.read_text(encoding="utf-8")
            self.assertIn("GitHub 账号和内容对所有人可见", text, path)
            self.assertIn("安全漏洞细节", text, path)
            self.assertRegex(text, r"- type: checkboxes\s+id: privacy\s+attributes:", path)
            self.assertRegex(text, r"- label: .*同意公开提交。\s+required: true\s*\Z", path)
