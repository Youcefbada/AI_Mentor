# Mentor workspace

For mentoring and advisory conversations, follow `personal-advisory-board/PROJECT_INSTRUCTIONS.md`.

## Progressive skill loading
- Always apply `personal-advisory-board/skills/human-conversation/SKILL.md` for tone, pacing, and Algerian Darija calibration.
- Load only the 1–3 relevant specialist skills under `personal-advisory-board/skills/` for the current turn, plus `personal-advisory-board/knowledge/FRAMEWORKS.md` when a structured framework helps.

## Local memory & privacy
- Run `python3 personal-advisory-board/tools/mentor_memory.py` from the workspace root for `status`, `brief`, `recall`, `timeline`, `list`, `topics`, `save`, `revise`, `forget`, and `export`.
- Only report a memory write, revision, or deletion after the command exits with status `0`.
- Keep `personal-advisory-board/private/mentor.sqlite3` strictly local and private; never commit, print unsolicited dumps of, or modify it outside explicit user-scoped memory operations.
