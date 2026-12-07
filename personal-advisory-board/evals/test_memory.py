"""Exercise the CLI across separate mentor visits with disposable databases."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "tools" / "mentor_memory.py"


class MemoryVisits(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "memory.db"
        self.cli("resume")

    def cli(self, *args, ok=True, parse_json=True):
        proc = subprocess.run([sys.executable, str(CLI), "--db", str(self.db), *args],
                              text=True, capture_output=True)
        self.assertEqual(proc.returncode == 0, ok, proc.stderr)
        if not ok:
            return proc.stderr
        return json.loads(proc.stdout) if parse_json else proc.stdout

    def note(self, name, kind, *options, ok=True):
        return self.cli("save", name, "--kind", kind, "--topic", "قراية", "--note", name,
                        "--quote", name, *options, ok=ok)

    def test_three_visits(self):
        self.note("exam", "goal", "--day", "2026-12-01")
        self.note("practice", "decision", "--parent", "exam", "--day", "2026-12-01")
        self.note("solve", "commitment", "--parent", "practice", "--day", "2026-12-02",
                  "--review", "2026-12-04")
        self.note("half", "outcome", "--parent", "solve", "--result", "progress", "--day", "2026-12-03")
        self.note("next-time", "check-in", "--parent", "solve", "--day", "2026-12-03")
        early = self.cli("brief", "--as-of", "2026-12-03")
        self.assertEqual(early["review_due"], [])
        self.assertEqual(early["last_check_in"]["name"], "next-time")
        due_brief = self.cli("brief", "--as-of", "2026-12-04")
        self.assertEqual(due_brief["review_due"][0]["name"], "solve")
        self.assertEqual(due_brief["review_due"][0]["overdue_days"], 0)
        for _ in range(2):
            self.note("done", "outcome", "--parent", "solve", "--result", "completed", "--day", "2026-12-05")
        self.assertEqual([r["name"] for r in self.cli("timeline", "exam")],
                         ["exam", "practice", "solve", "half", "next-time", "done"])
        self.assertEqual([r["name"] for r in self.cli("timeline", "solve", "--full")],
                         ["exam", "practice", "solve", "half", "next-time", "done"])
        brief = self.cli("brief", "--as-of", "2026-12-06")
        self.assertEqual(brief["counts"], {"review_due": 0, "open_goals": 1, "open_commitments": 0})
        self.assertEqual(brief["recent_outcomes"][0]["parent"], "solve")
        self.assertTrue(brief["saving"])
        self.cli("forget", "done", "--version", "1")
        overdue = self.cli("brief", "--as-of", "2026-12-06")
        self.assertEqual(overdue["counts"]["review_due"], 1)
        self.assertEqual(overdue["review_due"][0]["overdue_days"], 2)

    def test_validation_privacy_and_old_rows(self):
        # Simulate the preceding schema and a note whose original event date is unknown.
        with sqlite3.connect(self.db) as db:
            db.execute("DROP TABLE memory_track")
            db.execute("INSERT INTO memory(person,name,kind,note,quote) VALUES('me','old','goal','goal','quote')")
        self.assertIsNone(self.cli("timeline", "old")[0]["day"])
        self.note("step", "commitment", "--parent", "old", "--review", "2026-12-09")
        self.note("wrong", "outcome", "--parent", "missing", ok=False)
        self.note("bad-date", "goal", "--day", "2026-02-30", ok=False)
        self.cli("--person", "other", "resume")
        self.cli("--person", "other", "save", "private", "--kind", "commitment", "--parent", "old",
                 "--note", "n", "--quote", "q", "--topic", "x", ok=False)
        self.assertEqual(self.cli("--person", "other", "list"), [])
        self.cli("pause")
        self.note("paused", "goal", ok=False)
        self.cli("revise", "step", "--version", "1", "--kind", "commitment", "--note", "changed",
                 "--quote", "changed", "--topic", "قراية", "--clear-review")
        self.assertIsNone(self.cli("timeline", "old")[1]["review"])
        self.cli("forget", "old", "--version", "1")
        self.assertIsNone(self.cli("timeline", "step")[0]["parent"])
        self.assertEqual([r["name"] for r in self.cli("list")], ["step"])
        with sqlite3.connect(self.db) as db:
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_cross_lingual_recall_filters_and_export(self):
        self.cli("save", "study-hours", "--kind", "constraint", "--topic", "قراية",
                 "--note", "Max 4 hours per week during university exams",
                 "--quote", "نكمل القراية وعندي 4 سوايع فالسيمانة")
        self.cli("save", "freelance-rate", "--kind", "decision", "--topic", "خدمة", "--topic", "فلوس",
                 "--note", "Résumé portfolio before pricing client work",
                 "--quote", "الخدمة مع كليون تحتاج بورتفوليو")

        # Arabic prefix and taa-marbuta folding
        self.assertEqual(self.cli("recall", "الخدمه")[0]["name"], "freelance-rate")
        # French accent folding (NFKD)
        self.assertEqual(self.cli("recall", "resume")[0]["name"], "freelance-rate")
        # Cross-lingual Darija <-> English <-> French <-> Arabizi synonym recall
        self.assertEqual(self.cli("recall", "etudes")[0]["name"], "study-hours")
        self.assertEqual(self.cli("recall", "qraya")[0]["name"], "study-hours")
        self.assertEqual(self.cli("recall", "budget")[0]["name"], "freelance-rate")
        self.assertEqual(self.cli("recall", "flous")[0]["name"], "freelance-rate")
        # Timeline includes version
        self.assertEqual(self.cli("timeline", "study-hours")[0]["version"], 1)

        # Filters, topics, brief constraints, and exports
        self.assertEqual(len(self.cli("list", "--kind", "constraint")), 1)
        self.assertEqual(len(self.cli("list", "--topic", "فلوس")), 1)
        self.assertEqual(len(self.cli("recall", "قراية", "--limit", "1")), 1)

        brief = self.cli("brief", "--as-of", "2026-12-07")
        self.assertEqual(brief["constraints"][0]["name"], "study-hours")

        topics = {t["topic"]: t["count"] for t in self.cli("topics")}
        self.assertEqual(topics, {"خدمة": 1, "فلوس": 1, "قراية": 1})

        md = self.cli("export", "--format", "md", parse_json=False)
        self.assertIn("# Mentor Memory Export (me)", md)
        self.assertIn("study-hours", md)
        exported = self.cli("export", "--format", "json")
        self.assertEqual(len(exported["notes"]), 2)

    def test_version_conflict_and_invalid_links(self):
        self.note("g1", "goal")
        self.note("d1", "decision", "--parent", "g1")
        # Wrong version fails on revise and forget
        self.cli("revise", "g1", "--version", "99", "--kind", "goal", "--note", "x",
                 "--quote", "q", "--topic", "t", ok=False)
        self.cli("forget", "g1", "--version", "99", ok=False)
        # Re-saving identical key with modified note fails
        self.cli("save", "g1", "--kind", "goal", "--topic", "قراية", "--note", "different",
                 "--quote", "g1", ok=False)
        # Changing kind of parent into incompatible kind fails
        self.cli("revise", "g1", "--version", "1", "--kind", "outcome", "--note", "g1",
                 "--quote", "g1", "--topic", "قراية", ok=False)
        # Review date on decision (not goal/commitment) fails
        self.cli("save", "d2", "--kind", "decision", "--parent", "g1", "--topic", "قراية",
                 "--note", "d2", "--quote", "d2", "--review", "2026-12-20", ok=False)


if __name__ == "__main__":
    unittest.main()
