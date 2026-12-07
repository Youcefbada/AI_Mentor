# Personal Advisory Board

A practical, modular set of Markdown skills and local SQLite memory tools for a single AI mentor with specialist capabilities. Default conversation language is natural Algerian Darija, with French/English technical terminology where clearest, and automatic adaptation to Arabic script, Latin-letter Darija (Arabizi), French, or English when requested.

## What's included
- `PROJECT_INSTRUCTIONS.md`: unified persona, Darija calibration, skill routing, conversation protocol, memory workflow, research standards, and safety boundaries.
- `START_HERE.md`: quickstart checklist and starter prompts.
- `skills/`: 12 modular `SKILL.md` skills covering conversation, life mentoring, business strategy, senior AI engineering, mindset, education/career, travel/relocation, life strategy, financial literacy, social intelligence, psychological support, and critical thinking.
- `knowledge/FRAMEWORKS.md`: field reference of decision models, unit economics formulas, engineering/ML evaluation checklists, habit diagnostics, and communication scripts.
- `tools/mentor_memory.py`: zero-dependency Python + SQLite local memory CLI with cross-lingual Darija/Arabic/French/English recall, goal-decision-commitment-outcome-check-in tracking, briefings, timelines, topic indexing, and JSON/Markdown export.
- `tools/`: zero-dependency Python CLIs (`mentor_memory.py`, `run_evals.py`, `export_bundle.py`).
- `evals/`: automated unit & package integrity tests (`evals/test_memory.py`, `evals/test_package.py`) and 27 behavioral eval scenarios (`evals/evals.json`).
- `github_resources/GITHUB_RESOURCES.md`: external Agent Skills references and integration cautions.

## How to use
1. Load `PROJECT_INSTRUCTIONS.md` as the system/project instructions (and `../AGENTS.md` if using an agentic workspace at the repo root).
2. Keep `skills/human-conversation/SKILL.md` active across every session and load only the 1–3 relevant `skills/*/SKILL.md` files per turn (progressive disclosure).
3. Keep user profile/memory in `private/mentor.sqlite3` separate from skill instructions. Saving starts off per speaker until explicitly enabled (`resume`).
4. Run automated checks with:
   ```bash
   python3 -m unittest discover -s personal-advisory-board/evals -v
   ```
5. Test conversational behavior against `evals/evals.json` and refine skills from real session failures.

## Local memory CLI
From the workspace root, run `python3 personal-advisory-board/tools/mentor_memory.py`:
- `status`, `resume`, `pause` — inspect or toggle recording for the active speaker (`--person NAME` before the subcommand for other participants).
- `brief` — summarize saving status, active constraints, due reviews (with `overdue_days`), open goals/commitments, last check-in, and recent outcomes.
- `recall "query"` — cross-lingual Darija/Arabic/French/English ranked search (`--kind`, `--limit`).
- `timeline KEY` (`--full`) — trace a goal/decision/commitment branch across days.
- `list` (`--kind`, `--topic`), `topics`, `export --format md|json` — inspect or export stored notes.
- `save`, `revise --version N`, `forget --version N` — create, update, or delete versioned notes with `--quote`, `--topic`, `--parent`, `--day`, `--review`, and `--result`.

The database lives at `personal-advisory-board/private/mentor.sqlite3` (`0700`/`0600` permissions, ignored by `.gitignore`). Keep it local and out of shared repositories.

## Important
These are guidance files, not professional credentials or a guarantee of expert performance. For current facts (visas, admissions, prices, laws, technology versions), research authoritative primary sources. For medical, legal, and materially new investment decisions, state limits clearly and encourage qualified local professionals.

## GitHub license note
The repositories listed in `github_resources/GITHUB_RESOURCES.md` belong to their respective authors and have their own licenses. This package does not copy their source code. Review licenses and security before integrating anything.
