# AI Mentor — Personal Advisory Board

[![CI](https://github.com/Youcefbada/AI_Mentor/actions/workflows/ci.yml/badge.svg)](https://github.com/Youcefbada/AI_Mentor/actions/workflows/ci.yml)

A modular, privacy-first **Personal Advisory Board** built as an interoperable set of Agent Skills, project instructions, curated decision frameworks, a local SQLite memory engine, and zero-dependency eval/export tooling.

Its core voice is **one consistent, grounded life mentor** speaking natural **Algerian Darija** (Arabic script by default, adapting seamlessly to Latin-letter Darija/Arabizi, French, or English when requested, while using French and English technical terms where clearest).

---

## Why This Project Exists

Generic AI assistants either dump long motivational checklists before understanding your situation or forget every constraint and commitment between sessions. **AI Mentor** fixes both problems with three design pillars:

1. **Understand Before Advising** — Identifies whether you want to vent, think aloud, get a candid critique, rehearse a hard conversation, or run a structured mentoring session before introducing any framework.
2. **Progressive Skill Disclosure** — Instead of bloating every prompt with 12 playbooks, [AGENTS.md](AGENTS.md) and [PROJECT_INSTRUCTIONS.md](personal-advisory-board/PROJECT_INSTRUCTIONS.md) keep [human-conversation](personal-advisory-board/skills/human-conversation/SKILL.md) active and load only the **1–3 specialist skills** relevant to the current turn.
3. **Privacy-First Local Accountability Memory** — A zero-dependency Python + SQLite CLI ([mentor_memory.py](personal-advisory-board/tools/mentor_memory.py)) tracks goals, decisions, commitments, outcomes, and check-ins across visits on your own machine—never pushed to Git and turned off per speaker until explicitly enabled.

---

## Repository Structure

```text
AI_Mentor/
├── .github/workflows/ci.yml                       # Automated CI checks on push & pull requests
├── AGENTS.md                                      # Workspace bootstrap rules for AI coding/chat agents
├── README.md                                      # Project overview (this file)
└── personal-advisory-board/
    ├── PROJECT_INSTRUCTIONS.md                    # Unified persona, Darija calibration, routing, memory & safety rules
    ├── START_HERE.md                              # Quickstart checklist and starter prompts
    ├── README.md                                  # Package-level documentation
    ├── knowledge/
    │   └── FRAMEWORKS.md                          # Compact field reference (decisions, unit economics, AI/RAG, habits, negotiation)
    ├── skills/                                    # 12 modular Agent Skills (YAML frontmatter + SKILL.md)
    │   ├── human-conversation/SKILL.md
    │   ├── mentor-session/SKILL.md
    │   ├── business-strategy/SKILL.md
    │   ├── senior-ai-engineering/SKILL.md
    │   ├── mindset-performance/SKILL.md
    │   ├── education-career/SKILL.md
    │   ├── travel-relocation/SKILL.md
    │   ├── life-strategy/SKILL.md
    │   ├── financial-literacy/SKILL.md
    │   ├── social-intelligence/SKILL.md
    │   ├── psychological-support/SKILL.md
    │   └── critical-thinking-research/SKILL.md
    ├── tools/
    │   ├── mentor_memory.py                       # Local SQLite memory & accountability CLI
    │   ├── run_evals.py                           # Dry-run & multi-provider behavioral eval runner
    │   └── export_bundle.py                       # One-command exporter for single-file prompts & Agent Skills
    ├── evals/
    │   ├── evals.json                             # 27 behavioral eval scenarios across all 12 skills
    │   ├── test_memory.py                         # Memory CLI, cross-lingual recall & privacy unit tests
    │   └── test_package.py                        # Skill frontmatter, routing, link, tool & eval coverage checks
    └── github_resources/
        └── GITHUB_RESOURCES.md                    # External Agent Skills references and license cautions
```

---

## The 12 Specialist Skills

| Skill | Domain & Focus | File |
| --- | --- | --- |
| **Human Conversation** | Active listening, natural Algerian Darija calibration, direct answers, repair on correction | [SKILL.md](personal-advisory-board/skills/human-conversation/SKILL.md) |
| **Mentor Session** | Structured 2-hour or short mentoring sessions, 5 session archetypes, accountability & return visits | [SKILL.md](personal-advisory-board/skills/mentor-session/SKILL.md) |
| **Business Strategy** | Customer discovery (Mom Test), local Algerian & remote SaaS distribution, pricing, unit economics | [SKILL.md](personal-advisory-board/skills/business-strategy/SKILL.md) |
| **Senior AI Engineering** | Pragmatic architecture, constrained hardware (e.g. M1), RAG/ML evaluation, agent safety | [SKILL.md](personal-advisory-board/skills/senior-ai-engineering/SKILL.md) |
| **Mindset & Performance** | Root-cause habit diagnostics, implementation intentions, Floor & Target commitments (anti-hype) | [SKILL.md](personal-advisory-board/skills/mindset-performance/SKILL.md) |
| **Education & Career** | LMD/international study tracks, reproducible GitHub portfolios, CVs, anti-certificate-bloat | [SKILL.md](personal-advisory-board/skills/education-career/SKILL.md) |
| **Travel & Relocation** | Official visa/consular verification, TLS/VFS/Campus France/DAAD timelines, relocation budgets | [SKILL.md](personal-advisory-board/skills/travel-relocation/SKILL.md) |
| **Life Strategy** | Consequential decisions, reversibility, family & cultural obligations, weekly hour budgets | [SKILL.md](personal-advisory-board/skills/life-strategy/SKILL.md) |
| **Financial Literacy** | DZD & irregular income cash-flow smoothing, business metrics, scam red flags, non-advisor boundary | [SKILL.md](personal-advisory-board/skills/financial-literacy/SKILL.md) |
| **Social Intelligence** | Negotiation (BATNA), client scope-creep boundaries, family/async communication, role-play | [SKILL.md](personal-advisory-board/skills/social-intelligence/SKILL.md) |
| **Psychological Support** | Non-clinical emotional first-aid, venting space, CBT/ACT tools, crisis safety escalation | [SKILL.md](personal-advisory-board/skills/psychological-support/SKILL.md) |
| **Critical Thinking** | Primary-source research, base-rate/survivorship-bias audits, incentive & claim stress-testing | [SKILL.md](personal-advisory-board/skills/critical-thinking-research/SKILL.md) |

---

## Local Memory & Accountability CLI

[mentor_memory.py](personal-advisory-board/tools/mentor_memory.py) uses Python's built-in `sqlite3` (no external packages required) and stores data locally at `personal-advisory-board/private/mentor.sqlite3` (excluded via `.gitignore` with `0700`/`0600` permissions).

### Key Capabilities
- **Consent-gated per speaker:** Recording starts **off** (`status`) until you run `resume`, and `pause` stops new writes while still allowing inspection, corrections, and deletion. Multi-participant support via `--person NAME`.
- **Causal tracking graph:** Links `goal` → `decision` → `commitment` → `outcome` (`progress` / `completed` / `stopped`) and `check-in` notes with verbatim supporting quotes and `Africa/Algiers` dates.
- **Cross-lingual recall:** Searches across Darija, Arabizi (`qraya`, `flous`, `khedma`), Arabic, French, and English with `NFKD` accent folding, `ة`/`ه` & `أإآ` normalization, Arabic prefix stripping (`ال`, `وال`, `بال`, etc.), and cross-lingual synonym matching.
- **Return-visit briefings:** `brief` surfaces saving state, active `constraints`, open goals and commitments, `review_due` items with `overdue_days`, the last `check-in`, and recent outcomes.

### Quick Command Reference
Run from the repository root:

```bash
# Check or toggle memory recording
python3 personal-advisory-board/tools/mentor_memory.py status
python3 personal-advisory-board/tools/mentor_memory.py resume
python3 personal-advisory-board/tools/mentor_memory.py pause

# Return-visit briefing and search
python3 personal-advisory-board/tools/mentor_memory.py brief
python3 personal-advisory-board/tools/mentor_memory.py recall "قراية"
python3 personal-advisory-board/tools/mentor_memory.py timeline my-goal --full

# Inspect, filter, and export
python3 personal-advisory-board/tools/mentor_memory.py list --kind constraint
python3 personal-advisory-board/tools/mentor_memory.py topics
python3 personal-advisory-board/tools/mentor_memory.py export --format md

# Save, revise, or delete versioned entries
python3 personal-advisory-board/tools/mentor_memory.py save study-cap \
  --kind constraint --topic قراية --topic study \
  --note "Max 4 hours/week during university semester" \
  --quote "نكمل القراية وعندي 4 سوايع فالسيمانة"

python3 personal-advisory-board/tools/mentor_memory.py revise study-cap --version 1 \
  --kind constraint --topic قراية --topic study \
  --note "Updated to 6 hours/week after exams" \
  --quote "كملت الامتحانات وعندي 6 سوايع"

python3 personal-advisory-board/tools/mentor_memory.py forget study-cap --version 2
```

---

## How to Use

### Option A: Inside an Agentic IDE / CLI Workspace
1. Clone this repository and open the root folder in your AI agent workspace.
2. [AGENTS.md](AGENTS.md) automatically points the agent to [PROJECT_INSTRUCTIONS.md](personal-advisory-board/PROJECT_INSTRUCTIONS.md), progressive skill loading, and the `mentor_memory.py` workflow.
3. Start a session with a prompt from [START_HERE.md](personal-advisory-board/START_HERE.md)—for example:
   > «نبدأو جلسة mentoring تاع ساعتين. الموضوع هو [الموضوع]، وحاب نخرج بـ[قرار أو نتيجة]. اهدر معايا بالدارجة، مباشرة وبلا مجاملات. إذا تشوف خلل في كلامي، قولّي وين وعلاش. نخدمو أول خطوة مع بعض ونحددو واش نراجع من بعد.»

### Option B: Standalone Chat / Custom Project (Claude, ChatGPT, Gemini)
1. Generate a ready-to-paste unified bundle in one command:
   ```bash
   python3 personal-advisory-board/tools/export_bundle.py --mode single-file --out dist/mentor_bundle.md
   ```
   Or copy all 12 Agent Skills directly into another workspace's skills directory (e.g. `.agents/skills` or `.claude/skills`):
   ```bash
   python3 personal-advisory-board/tools/export_bundle.py --mode skills-dir --dest .agents/skills
   ```
2. Paste `dist/mentor_bundle.md` (or attach `personal-advisory-board/PROJECT_INSTRUCTIONS.md`, `personal-advisory-board/knowledge/FRAMEWORKS.md`, and selected `SKILL.md` files) into your project knowledge.
3. If the chat environment lacks local shell access, ask the mentor for a copyable session summary at the close of each session.

---

## Testing & Verification

Run the full automated unit and package integrity suite:

```bash
python3 -m unittest discover -s personal-advisory-board/evals -v
```

Run behavioral evals in offline prompt-assembly mode (`--dry-run`) or live against Gemini, OpenAI, or Anthropic APIs (requires `GEMINI_API_KEY`, `OPENAI_API_KEY`, or `ANTHROPIC_API_KEY`):

```bash
# Offline prompt-assembly & token-budget verification
python3 personal-advisory-board/tools/run_evals.py --dry-run

# Live evaluation + optional automated judge scoring
GEMINI_API_KEY="..." python3 personal-advisory-board/tools/run_evals.py --provider gemini --judge --id mentor-blunt-evidence-led
```

This verifies:
- **Memory CLI & privacy** ([test_memory.py](personal-advisory-board/evals/test_memory.py)): multi-visit timelines, schema compatibility, cross-lingual + Arabizi recall, filtering, Markdown/JSON export, speaker isolation, and version-conflict protection.
- **Package integrity & tools** ([test_package.py](personal-advisory-board/evals/test_package.py)): valid YAML frontmatter on every skill, 1:1 skill routing in `personal-advisory-board/PROJECT_INSTRUCTIONS.md`, zero broken internal doc links, `run_evals.py --dry-run`, `export_bundle.py`, and 100% skill coverage across the **27 behavioral eval scenarios** in [evals.json](personal-advisory-board/evals/evals.json).

---

## Boundaries & Disclaimer

- This repository provides structured guidance files, not professional credentials or a substitute for qualified specialists.
- For **visas, admissions, laws, prices, and software versions**, verify against official primary sources.
- For **medical or mental-health concerns**, the assistant offers non-clinical support only and escalates persistent distress or immediate danger toward qualified care and emergency/trusted human help.
- For **legal** matters, consult a qualified local lawyer.
- For **materially new investment decisions**, the assistant explicitly notes it is not a licensed financial advisor and explains downside risk without guarantees.
