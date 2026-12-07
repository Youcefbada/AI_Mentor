"""Export Personal Advisory Board into a single system prompt or standard Agent Skills folder."""

import argparse
from pathlib import Path
import shutil


PACKAGE_ROOT = Path(__file__).resolve().parents[1]


def build_single_file(include_skills=None, include_frameworks=True):
    skills_dir = PACKAGE_ROOT / "skills"
    available = sorted(p.name for p in skills_dir.iterdir() if p.is_dir())
    chosen = available if not include_skills else include_skills

    sections = [
        "# PERSONAL ADVISORY BOARD — UNIFIED BUNDLE",
        (PACKAGE_ROOT / "PROJECT_INSTRUCTIONS.md").read_text(encoding="utf-8").strip(),
    ]
    if include_frameworks:
        sections.append((PACKAGE_ROOT / "knowledge" / "FRAMEWORKS.md").read_text(encoding="utf-8").strip())

    for skill in chosen:
        skill_file = skills_dir / skill / "SKILL.md"
        if not skill_file.is_file():
            raise FileNotFoundError(f"Unknown skill: {skill}")
        sections.append(f"## Skill: {skill}\n\n{skill_file.read_text(encoding='utf-8').strip()}")

    return "\n\n---\n\n".join(sections).rstrip() + "\n"


def export_skills_dir(dest):
    skills_dir = PACKAGE_ROOT / "skills"
    dest.mkdir(parents=True, exist_ok=True)
    copied = []
    for folder in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        target = dest / folder.name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(folder, target)
        copied.append(folder.name)
    return copied


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("single-file", "skills-dir"), required=True)
    parser.add_argument("--skill", action="append", help="Include only specific skill(s) in single-file mode")
    parser.add_argument("--no-frameworks", action="store_true", help="Omit knowledge/FRAMEWORKS.md")
    parser.add_argument("--out", type=Path, help="Output file path for single-file mode")
    parser.add_argument("--dest", type=Path, help="Destination skills directory for skills-dir mode")
    return parser.parse_args()


def main():
    args = arguments()
    if args.mode == "single-file":
        bundle = build_single_file(
            include_skills=args.skill,
            include_frameworks=not args.no_frameworks,
        )
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(bundle, encoding="utf-8")
            print(f"Wrote {args.out} ({len(bundle)} chars)")
        else:
            print(bundle, end="")
        return

    if not args.dest:
        raise ValueError("--dest is required when --mode skills-dir is selected.")
    copied = export_skills_dir(args.dest)
    print(f"Exported {len(copied)} skills to {args.dest}: {', '.join(copied)}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
