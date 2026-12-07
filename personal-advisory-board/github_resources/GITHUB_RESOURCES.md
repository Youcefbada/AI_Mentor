# GitHub skills and repositories worth reviewing

These are external repositories; links and licenses should be checked before copying or integrating content. This package does not vendor their code.

## 1. Anthropic — Agent Skills
https://github.com/anthropics/skills
Why useful:
- Canonical examples of folder-based skills with `SKILL.md` and YAML frontmatter metadata.
- Includes a `skill-creator` workflow, templates, and evaluation patterns.
- Strong reference for progressive disclosure and testing skills against realistic prompts.
Recommended use: adopt the folder/metadata pattern and evaluation loop. Do not assume every example is directly relevant to this personal-advisor project.

## 2. Anthropic — Skill Creator
https://github.com/anthropics/skills/tree/main/skills/skill-creator
Why useful:
- Guides capturing intent, writing clear trigger descriptions, organizing references, and iterating with evals.
Recommended use: consult when adding or revising a skill or expanding `evals/evals.json` in this project.

## 3. astDeniss — Business Skills Library
https://github.com/astDeniss/business-skills
Why useful:
- Describes 69 operational business skills covering sales, marketing, SEO, paid ads, analytics, content, customer success, operations, product, hiring, and PR.
- Uses Agent Skills-style `SKILL.md` playbooks.
Recommended use: inspect relevant business playbooks selectively (sales, customer research, pricing, marketing, analytics). Avoid loading all 69 into every conversation.

## 4. Agent Skills specification
https://agentskills.io/
Why useful:
- Explains the interoperable Agent Skills format, progressive disclosure, and metadata conventions.
Recommended use: consult before adapting the package to another platform that supports Agent Skills.

## Integration cautions
- Read each repository's current LICENSE before copying files.
- Review dependencies and scripts before executing.
- Prefer adapting concepts and writing original project-specific skills (as done in `skills/*/SKILL.md` and validated by `evals/test_package.py`).
- Check whether the target platform supports dynamic skill loading; if not, keep only relevant files loaded per turn.
- GitHub popularity is not a quality guarantee. Review maintainers, activity, issues, license, and security.
