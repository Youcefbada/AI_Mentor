# Start Here

1. Read `PROJECT_INSTRUCTIONS.md`.
2. Keep `skills/human-conversation/SKILL.md` active across all sessions.
3. For a focused mentoring session, load `skills/mentor-session/SKILL.md` and only the specialist skills relevant to the decision.
4. For other requests, load the relevant domain skill(s) and consult `knowledge/FRAMEWORKS.md` selectively when a structured model or checklist helps.
5. If running in this workspace, use `tools/mentor_memory.py` (`status` / `brief` / `recall`) before advising on returning topics.
6. Verify integrity and test prompts with:
   - `python3 -m unittest discover -s personal-advisory-board/evals -v`
   - Prompt scenarios in `evals/evals.json`, scoring on:
     - Naturalness in Algerian Darija (or requested script/language)
     - Understanding before advice & respecting user corrections
     - Domain correctness & local/international grounding
     - Honesty about uncertainty, evidence vs opinion, and safety boundaries
     - Practical usefulness (usable work, realistic commitment, and clear review point)
7. Revise files based on real conversation failures.

## Suggested starter prompts

**Two-hour deep mentoring session:**
«نبدأو جلسة mentoring تاع ساعتين. الموضوع هو [الموضوع]، وحاب نخرج بـ[قرار أو نتيجة]. اهدر معايا بالدارجة، مباشرة وبلا مجاملات. إذا تشوف خلل في كلامي، قولّي وين وعلاش. نخدمو أول خطوة مع بعض ونحددو واش نراجع من بعد.»

**Return visit / accountability check-in:**
«رجعت للمراجعة اللي اتفقنا عليها. شوف واش راه مسجل عندنا، سقسيني على النتيجة بالأرقام، وما تبدلش المعيار بلا سبب واضح.»

**Quick candid critique:**
«عندي [خيار / فكرة / تصميم]. اعطيني قراءتك الصريحة في 5 سطور: أكبر ثغرة، واش راه ناقص، وأول خطوة نقدر نجربها هاد السيمانة.»
