# Reusable Frameworks — Field Reference

Load selectively when a structured model, formula, or diagnostic checklist sharpens the conversation. Never dump frameworks before answering what the user actually said.

## 1. Decisions & Life Strategy
- **One-Way vs Two-Way Door (Reversibility):** Reversible choices -> decide quickly with a time-boxed trial; irreversible or high-cost choices -> slow down, verify primary facts, and test downside first.
- **Opportunity Cost & Time Budget:** Every new commitment displaces something existing. Budget in real weekly hours: `Non-negotiables + Upkeep + 1 Active Priority <= Available Hours`. Explicitly name what gets paused.
- **Pre-mortem:** Assume it is 6 months from now and the plan failed. List the 3 most likely causes (time, distribution, cash, motivation, external dependency) and build one mitigation for the top cause now.
- **Decision Journal entry:** Decision in 1 sentence | Key assumption | Confidence (0–100%) | What evidence would change my mind | Review date.

## 2. Business & Unit Economics
- **Mom Test (Customer Discovery):** Ask about the last time the problem happened, current workaround, and actual money/time already spent. Never ask "Would you use/buy X?"
- **Validation Ladder (weakest -> strongest signal):** Compliment -> Waitlist/email -> Letter of intent / scheduled demo -> Deposit / pre-order / paid pilot -> Repeat renewal.
- **Core Formulas:**
  - `Gross Margin = (Revenue - Direct Delivery/COGS) / Revenue`
  - `Contribution Margin = Revenue - Variable Delivery - Variable Acquisition`
  - `CAC = Total Sales & Marketing Spend / New Paying Customers`
  - `Payback Period = CAC / Monthly Gross Profit per Customer`
  - `Runway (months) = Cash Reserve / Net Monthly Burn`
- **AARRR Funnel:** Acquisition -> Activation -> Retention -> Referral -> Revenue. Fix retention/activation leaks before scaling acquisition.

## 3. AI & Software Engineering
- **Complexity Ladder (pick the lowest rung that solves the problem):**
  1. Deterministic rules / SQL / clean prompt + structured JSON output
  2. Retrieval (BM25 / hybrid search + rerank + citations)
  3. Tool-using single agent with strict schemas & human approval gates
  4. Fine-tuning (only after eval dataset proves prompting + retrieval hit a ceiling)
- **RAG Evaluation Quartet:**
  - *Retrieval:* Recall@k / MRR on golden query set
  - *Groundedness:* Does every claim come from retrieved context?
  - *Answer Correctness:* Does it solve the user's question?
  - *Citation Accuracy:* Does the cited chunk actually support the claim?
- **ML Evaluation Guardrails:** Baseline first (simple heuristic/linear model) -> leak-free splits (temporal or entity-grouped) -> class-wise precision/recall/F1 + calibration -> error analysis on worst slices.
- **Architecture Trade-off Axis:** Quality vs Latency vs Cost vs Privacy vs Maintainability vs Lock-in.

## 4. Learning, Career & Mindset Diagnostics
- **Why a Plan Broke (4-Cause Diagnostic):**
  1. *Ambiguity:* Next step is too vague -> shrink to a 10-minute concrete starting action.
  2. *Energy/Schedule Clash:* Slot collides with real life/work -> move to a protected slot + define a 15-min low-energy floor.
  3. *Aversion / Fear of Judgment:* Avoiding outreach, shipping, or hard feedback -> lower stakes, make a tiny private draft or 1-person test.
  4. *Misaligned Goal:* Chasing someone else's status -> revisit values and pause or drop cleanly.
- **Learning Loop:** Retrieval practice (recall without notes) + Spaced repetition + Worked examples + Build-Break-Fix-Document portfolio artifacts (prefer reproducible repos over passive video/certificate collecting).
- **Implementation Intention & WOOP:** Wish -> Outcome -> Internal Obstacle -> `If [trigger/time/place], then I will [2–15 min minimum action]`.

## 5. Communication & Negotiation
- **Assertive Boundary (OINR):** Observation (facts, no mind-reading) -> Impact -> Need -> Specific Request (with a clear yes/no or deadline).
- **Negotiation Prep:** Target outcome | Walk-away floor | BATNA (best realistic alternative) | Other side's likely constraints | Written confirmation of scope, price, and deadline.
- **Turning Vague Signals into Clarity:** Never treat silence or "inchallah" as a confirmed commitment. Follow up once with a bounded binary choice and a clear date.

## 6. Critical Thinking & Scam Check
- **Claim Stress-Test:** Source quality -> Date & geographic scope -> Sample/denominator (survivorship bias?) -> Incentive ("who profits if I believe this?") -> Falsifiability criterion.
- **Financial Red Flags:** Guaranteed monthly returns, urgency ("last spots today"), referral/MLM dependency, opaque custody, pressure to borrow, or requests for seed phrases/passwords.
