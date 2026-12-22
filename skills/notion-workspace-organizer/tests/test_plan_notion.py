import subprocess, sys, unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import plan_notion

REF = date(2026, 12, 22)
PAGES = [
    {"title": "Home", "parent": "", "last_edited": "2026-12-20", "owner": "A"},
    {"title": "Onboarding", "parent": "Home", "last_edited": "2026-12-15", "owner": "A"},
    {"title": "Onboarding", "parent": "Home", "last_edited": "2025-01-01", "owner": ""},
    {"title": "Untitled", "parent": "", "last_edited": "2026-06-01", "owner": ""},
    {"title": "Lost Page", "parent": "Ghost", "last_edited": "2026-12-01", "owner": "B"},
]

class PlanTests(unittest.TestCase):
    def setUp(self):
        self.report = plan_notion.analyse(PAGES, REF, stale_days=180)

    def test_duplicates_orphans_untitled(self):
        self.assertEqual(self.report["duplicates"], {"onboarding": 2})
        self.assertEqual(self.report["orphans"][0]["title"], "Lost Page")
        self.assertEqual(self.report["untitled"], ["Untitled"])

    def test_stale_uses_reference_date(self):
        stale_titles = {s["title"] for s in self.report["stale"]}
        self.assertIn("Onboarding", stale_titles)
        self.assertNotIn("Home", stale_titles)

    def test_every_action_approval_gated_and_not_applied(self):
        self.assertTrue(self.report["proposed_actions"])
        for a in self.report["proposed_actions"]:
            self.assertTrue(a["approval_required"])
            self.assertFalse(a["applied"])
        self.assertIn("plan-only", plan_notion.to_markdown(self.report))

    def test_deep_nesting_and_cycle(self):
        pages = [{"title": "L0", "parent": "", "last_edited": "", "owner": "A"}]
        for i in range(1, 7):
            pages.append({"title": f"L{i}", "parent": f"L{i-1}",
                          "last_edited": "", "owner": "A"})
        pages += [{"title": "X", "parent": "Y", "last_edited": "", "owner": "A"},
                  {"title": "Y", "parent": "X", "last_edited": "", "owner": "A"}]
        report = plan_notion.analyse(pages, REF, max_depth=4)
        self.assertTrue(any(d["title"] == "L6" for d in report["deep"]))
        self.assertTrue(report["cycles"])

    def test_clean_workspace_no_actions(self):
        pages = [{"title": "Home", "parent": "", "last_edited": "2026-12-21", "owner": "A"}]
        self.assertEqual(plan_notion.analyse(pages, REF)["proposed_actions"], [])

    def test_cli_on_sample(self):
        script = Path(__file__).resolve().parents[1] / "scripts" / "plan_notion.py"
        sample = Path(__file__).resolve().parents[1] / "examples" / "pages.csv"
        proc = subprocess.run([sys.executable, str(script), str(sample),
                               "--reference-date", "2026-12-22"],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Duplicate titles: 1", proc.stdout)

if __name__ == "__main__":
    unittest.main()
