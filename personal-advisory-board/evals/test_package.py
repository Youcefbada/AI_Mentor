"""Validate structural integrity, skill routing, frontmatter, and eval coverage."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = ROOT.parent


def parse_frontmatter(text):
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return None
    fields = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            fields[key.strip()] = val.strip()
    return fields


class PackageIntegrityTests(unittest.TestCase):
    def test_skills_frontmatter_and_routing(self):
        skills_dir = ROOT / "skills"
        skill_folders = sorted(p.name for p in skills_dir.iterdir() if p.is_dir())
        self.assertGreaterEqual(len(skill_folders), 12)

        for folder in skill_folders:
            skill_file = skills_dir / folder / "SKILL.md"
            self.assertTrue(skill_file.is_file(), f"Missing SKILL.md in {folder}")
            text = skill_file.read_text(encoding="utf-8")
            fm = parse_frontmatter(text)
            self.assertIsNotNone(fm, f"Missing YAML frontmatter in {skill_file}")
            self.assertEqual(fm.get("name"), folder, f"Frontmatter name mismatch in {skill_file}")
            self.assertTrue(fm.get("description"), f"Empty description in {skill_file}")

        instructions = (ROOT / "PROJECT_INSTRUCTIONS.md").read_text(encoding="utf-8")
        routed = set(re.findall(r"skills/([a-z0-9-]+)/SKILL\.md", instructions))
        self.assertEqual(routed, set(skill_folders), "PROJECT_INSTRUCTIONS.md routing mismatch with skills/")

    def test_internal_markdown_links_exist(self):
        docs = [
            WORKSPACE_ROOT / "AGENTS.md",
            WORKSPACE_ROOT / "README.md",
            ROOT / "PROJECT_INSTRUCTIONS.md",
            ROOT / "START_HERE.md",
            ROOT / "README.md",
        ]
        for doc in docs:
            self.assertTrue(doc.is_file(), f"Missing doc: {doc}")
            text = doc.read_text(encoding="utf-8")
            base = WORKSPACE_ROOT if doc.parent == WORKSPACE_ROOT else ROOT
            for rel_path in re.findall(
                r"`((?:personal-advisory-board/)?(?:skills|knowledge|evals|tools|github_resources)/[^`\s*]+|\.\./AGENTS\.md|(?:PROJECT_INSTRUCTIONS|START_HERE|README|AGENTS)\.md)`|\[[^\]]+\]\(([^)#\s]+)\)",
                text,
            ):
                target = rel_path[0] or rel_path[1]
                if target.startswith(("http://", "https://")):
                    continue
                if target == "AGENTS.md" or target == "../AGENTS.md":
                    candidate = WORKSPACE_ROOT / "AGENTS.md"
                elif target.startswith("personal-advisory-board/"):
                    candidate = WORKSPACE_ROOT / target
                else:
                    candidate = base / target
                self.assertTrue(candidate.exists(), f"Broken reference {target!r} in {doc}")

    def test_evals_json_schema_and_coverage(self):
        evals_path = ROOT / "evals" / "evals.json"
        data = json.loads(evals_path.read_text(encoding="utf-8"))
        self.assertEqual(data.get("project"), "personal-advisory-board")
        tests = data.get("tests")
        self.assertIsInstance(tests, list)
        self.assertGreaterEqual(len(tests), 25)

        skills_dir = ROOT / "skills"
        valid_skills = {p.name for p in skills_dir.iterdir() if p.is_dir()}
        seen_ids = set()
        covered_skills = set()

        for case in tests:
            cid = case.get("id")
            self.assertTrue(cid and cid not in seen_ids, f"Duplicate or empty eval id: {cid!r}")
            seen_ids.add(cid)
            self.assertTrue(case.get("prompt"), f"Empty prompt in {cid}")
            self.assertTrue(case.get("expected"), f"Empty expected in {cid}")
            for skill in case.get("skills", []):
                self.assertIn(skill, valid_skills, f"Unknown skill {skill!r} in eval {cid}")
                covered_skills.add(skill)

        self.assertEqual(covered_skills, valid_skills, f"Skills missing from evals: {valid_skills - covered_skills}")

    def test_eval_runner_dry_run_and_bundle_exporter(self):
        eval_runner = ROOT / "tools" / "run_evals.py"
        proc = subprocess.run(
            [sys.executable, str(eval_runner), "--dry-run"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(report["mode"], "dry-run")
        self.assertGreaterEqual(report["count"], 27)
        for item in report["results"]:
            self.assertIn("human-conversation", item["loaded_skills"])
            self.assertGreater(item["system_chars"], 1000)

        exporter = ROOT / "tools" / "export_bundle.py"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bundle_path = tmp_path / "bundle.md"
            res_single = subprocess.run(
                [sys.executable, str(exporter), "--mode", "single-file", "--out", str(bundle_path)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(res_single.returncode, 0, res_single.stderr)
            bundle_text = bundle_path.read_text(encoding="utf-8")
            self.assertIn("PERSONAL ADVISORY BOARD", bundle_text)
            self.assertIn("## Skill: senior-ai-engineering", bundle_text)

            skills_dest = tmp_path / "skills"
            res_dir = subprocess.run(
                [sys.executable, str(exporter), "--mode", "skills-dir", "--dest", str(skills_dest)],
                text=True,
                capture_output=True,
            )
            self.assertEqual(res_dir.returncode, 0, res_dir.stderr)
            exported_folders = sorted(p.name for p in skills_dest.iterdir() if p.is_dir())
            self.assertEqual(len(exported_folders), 12)


if __name__ == "__main__":
    unittest.main()
