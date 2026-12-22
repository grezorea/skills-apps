import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import draft_slack

BRIEF = {"channel": "#team-updates", "purpose": "Reminder", "owner": "A",
         "approver": "B", "message": "Standup in 10 minutes, thread replies please.",
         "steps": ["Post reminder", "Collect replies"]}

class SlackDraftTests(unittest.TestCase):
    def test_status_is_draft_never_posted(self):
        d = draft_slack.draft(dict(BRIEF))
        self.assertIn("NOT POSTED", d["status"])
        self.assertIn("approval required", d["status"])
        self.assertEqual(d["warnings"], [])

    def test_missing_approver_blocks(self):
        brief = dict(BRIEF); brief.pop("approver")
        d = draft_slack.draft(brief)
        self.assertTrue(d["status"].startswith("BLOCKED"))
        self.assertTrue(any("approver" in w for w in d["warnings"]))

    def test_mass_mention_flagged(self):
        d = draft_slack.draft(dict(BRIEF, message="@channel urgent update"))
        self.assertTrue(any("@channel" in w for w in d["warnings"]))

    def test_secret_redacted_everywhere(self):
        d = draft_slack.draft(dict(BRIEF, message="deploy token=abc123secretvalue now"))
        blob = json.dumps(d) + draft_slack.to_markdown(d)
        self.assertNotIn("abc123secretvalue", blob)
        self.assertIn("[REDACTED]", blob)

    def test_block_kit_shape(self):
        d = draft_slack.draft(dict(BRIEF))
        blocks = d["block_kit_draft"]["blocks"]
        self.assertEqual(blocks[0]["type"], "section")
        self.assertIn("Standup", blocks[0]["text"]["text"])

    def test_cli_writes_draft_files(self):
        with tempfile.TemporaryDirectory() as td:
            brief = Path(td) / "b.json"; brief.write_text(json.dumps(BRIEF))
            out = Path(td) / "d.md"
            script = Path(__file__).resolve().parents[1] / "scripts" / "draft_slack.py"
            proc = subprocess.run([sys.executable, str(script), str(brief), "--out-md", str(out)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("NOT POSTED", out.read_text())

if __name__ == "__main__":
    unittest.main()
