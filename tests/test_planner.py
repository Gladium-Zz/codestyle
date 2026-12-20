"""Check the documented decisions, including conflicting or incomplete input."""
import json
from pathlib import Path
import subprocess
import sys
import unittest


TOOLS = Path(__file__).resolve().parents[1] / "project" / "tools"
sys.path.insert(0, str(TOOLS))
from plan_delivery import IMPACTS, plan  # noqa: E402


class PlannerTests(unittest.TestCase):
    def test_lite_fix_needs_no_new_spec(self):
        p = plan("maintenance", "local", ["none"], "standard")
        self.assertEqual(p["tier"], "lite")
        self.assertIn("复现", p["next"])
        self.assertNotIn("PLAYBOOK.md", p["read"])

    def test_standard_feature_and_system_scope(self):
        self.assertEqual(plan("engineering", "feature", ["none"])["tier"], "standard")
        self.assertEqual(plan("engineering", "system", ["none"])["tier"], "extended")

    def test_experiment_is_never_implementation_authorization(self):
        for scope in ("local", "feature", "system"):
            p = plan("explore", scope, ["none"], "proven")
            self.assertIn("隔离", p["next"])
            self.assertIn("不并入", p["stop"])
            self.assertIn("EVOLUTION.md", p["read"])

    def test_all_material_impacts_escalate_even_for_a_one_line_fix(self):
        for impact in IMPACTS:
            with self.subTest(impact=impact):
                p = plan("maintenance", "local", [impact], "proven")
                self.assertEqual(p["tier"], "extended")
                self.assertIn("确认", p["stop"])
                self.assertIn("回退", p["evidence"])

    def test_feedback_only_changes_work_batch(self):
        a = plan("engineering", "feature", ["privacy", "contract"], "limited")
        b = plan("engineering", "feature", ["privacy", "contract"], "proven")
        self.assertNotEqual(a.pop("cadence"), b.pop("cadence"))
        self.assertEqual(a, b)

    def cli(self, *args):
        return subprocess.run([sys.executable, str(TOOLS / "plan_delivery.py"), *args],
                              encoding="utf-8", capture_output=True)

    def test_missing_impact_never_defaults_to_low_risk(self):
        result = self.cli("--mode", "engineering", "--scope", "local", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["tier"], "extended")
        self.assertEqual(data["impact"], ["unknown"])

    def test_conflicting_flags_and_misspelling(self):
        for args in (("--impact", "none", "--impact", "money"), ("--impact", "mone")):
            result = self.cli("--mode", "maintenance", "--scope", "local", *args)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("Traceback", result.stderr)

    def test_collaboration_is_optional_and_preserves_risk_and_permissions(self):
        base = plan("explore", "local", ["privacy"])
        self.assertNotIn("collaboration", base)
        for mode in ("solo", "peer", "dual"):
            p = plan("explore", "local", ["privacy"], collaboration=mode)
            for key in ("tier", "stop", "next", "cadence", "evidence"):
                self.assertEqual(p[key], base[key])
            self.assertIn("collaboration", p)
        self.assertIn("缺口", plan("engineering", "system", ["none"],
                                 collaboration="solo")["collaboration"])

    def test_lite_does_not_require_dual_design(self):
        p = plan("maintenance", "local", ["none"], collaboration="dual")
        self.assertNotIn("COLLABORATION.md", p["read"])
        self.assertIn("无需双方案", p["collaboration"])

    def test_dual_cli(self):
        result = self.cli("--mode", "explore", "--scope", "system", "--impact",
                          "architecture", "--collaboration", "dual", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertIn("COLLABORATION.md", data["read"])
        self.assertIn("最多两轮", data["collaboration"])
