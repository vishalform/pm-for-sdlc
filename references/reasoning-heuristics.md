# Reasoning Heuristics — the non-obvious mental models for SDLC work

Each is a sharp, non-obvious claim — not a procedure (procedures live in the phase
playbooks). They exist so the agent can **improvise correctly** on a task not literally
in the catalog: route to the nearest cluster, run the blast gate, then reason from these.

## 0. The spine (load-bearing, applies everywhere)

- **Problem before solution.** A problem stated as a testable hypothesis with evidence beats a vague pain. If you can't say why-now, you're not ready.
- **Blast radius is the gate.** Low-blast, ground-truth-checkable read-only work goes to a machine first; money/prod/legal/relationship stays human-confirmed.
- **You can only automate unattended what you can check against ground truth.** Reversibility is not safety; the dominant risk is confident wrongness.
- **The largest absolute number guides effort, not the largest percentage.** A small % on a huge base loses more users than a huge % on a tiny one.
- **Pre-register the bar before the data exists.** Ship/kill criteria, success metrics, and quality bars set after seeing data are motivated reasoning (HARKing, peeking).
- **A correlation/gap is a hypothesis, not proof.** Demand a mechanism and a matching timestamp before asserting cause; watch self-selection and confounders.
- **Defer, don't delete; say no with a reason.** A logged reason turns a "no" into a decision and ends re-litigation.
- **One page that gets read beats a deck that doesn't.** Lead with the outcome and the ask; own the misses to earn credibility.

## 1. Discovery

- Elicit a concrete **past-behavior story**, not an opinion or a feature request — one vivid struggle beats ten "would you use this?" wishes (the Mom Test).
- A pattern is real only with **multiple independent corroborations**; the last interview is not automatically the most important (anti-recency).
- Weight feedback by **segment/account value**, not raw volume, or you optimize for whoever complains loudest. The scarce attention belongs to the rare net-new signal.
- Address the **opportunity space before the solution space**; personas are **behavioral, not demographic**; the deepest insight is often the lowest emotional point.
- A retention curve that **never flattens is a leaky bucket**; match the interval to natural usage frequency; the flattening *level* vs category sets the bar.
- **Aha is empirical:** the widest did-vs-didn't retention spread among actions with ≥~30% adoption. Founder lore is usually wrong.
- **Survey/stated intent overstates real behavior:** discount it; treat WTP as an upper bound (haircut 20–40%) that feeds an in-market test, never the final price.
- Bound estimates with **ranges, not point values**; a defensible range beats false precision.
- Copy the customer **problem, not the pixels**; sandbox-test a vendor before trusting its docs; most competitor changes are noise — flag only material moves.

## 2. Definition

- The PRD is **alignment, not documentation** — keep it minimal; AI scaffolds commodity sections, the narrative and the why stay human. Stories deliver vertical value; **acceptance criteria are the contract.**
- The **happy path is the minority of real usage** — specify recovery, edge, and empty states, not just success. A prototype is a *question*, not a commitment.
- **One primary metric** beats a dashboard; define numerator/denominator precisely; the tracking plan is a **contract enforced in CI**, and properties carry the analytical value.
- **Guardrails catch ecosystem damage:** pre-state the acceptable trade-off (X% regression per Y% lift) before optimizing.
- **Pre-register** the analysis plan and ship/kill criteria before data exists; the **randomization unit must match the metric**; never start a test you cannot power.
- For an API, **the API is the product** and time-to-first-call is activation; errors and limits are part of the contract; backward compatibility is a promise.
- **Ramp to limit blast radius**; a rollback trigger **defined cold** beats a judgment call mid-incident; SLOs reflect user expectation, not 100%.
- **Value-based, in-market** pricing beats cost-plus; gate the value-metric drivers while keeping the free tier genuinely useful; never gate baseline security.
- Onboarding is the highest-leverage growth surface: **fix the highest-drop step first and remove** any step not advancing activation; at-risk/PQL signals must be leading and backtested.
- Match launch effort to the impact tier; **one sharp message beats a feature list**; the critical-path dependency governs the timeline; PM-only estimates are fiction.

## 3. Delivery

- **Groom, don't execute** — surface candidates, never silently mutate the backlog; the PM still owns it. A ticket is self-contained context: link, don't duplicate, and include instrumentation.
- **Severity × reach** sets bug priority; a reliable repro is half the fix; **accept only against the written criteria** and trust nothing until you see the event payload.
- **Ship only when monitoring + rollback exist** — one unchecked critical item is a no-go. Enabling a flag is the irreversible-feeling act; keep a kill-switch one click away.
- **Lead with the user benefit**, call out breaking changes loudly; never answer a security questionnaire from scratch — reuse a vetted library mapped to controls.
- **Communicate early and often** even without full answers; **reversible mitigation first** — rollback beats a risky hotfix under pressure; don't let perfect diagnosis delay it.
- An **async update beats a status meeting**; when time runs short protect the core and **defer, don't delete**; critique against the problem statement, not taste.

## 4. Measurement

- Judge against **pre-registered criteria**: stat-sig **plus** practical significance; weigh guardrail trade-offs (net impact decides). **SRM invalidates results regardless of lift** — a deterministic stop-and-fix.
- **A wide CI means underpowered, not flat.** Absence of evidence ≠ evidence of absence. A subgroup win is a hypothesis for a *new* test, not a license.
- **Eliminate measurement error before behavior** — is the data itself broken? Isolate the **smallest segment explaining the aggregate**; prefer the cause whose timestamp matches a release.
- A dashboard serves **decisions, not vanity**; lead with **movers, not every metric**; a KPI refresh is deterministic — an out-of-range value is a *flag*, not a silent overwrite.
- **Adoption = reach × frequency among the eligible**; trend beats the day-one spike; pre/post is weaker than an experiment — state causal caveats honestly.
- **Retention-weighted attribution** beats signup-weighted; for loops, k>1 compounds and cycle time matters as much as k; at the paywall, optimize **revenue, not conversion**.
- Treat the **messaging channel as scarce**: judge against a CTR floor and *downstream* lift, not opens; over-messaging accelerates uninstalls.
- A **quiet critical event is an emergency**; reconcile a SQL query to a trusted total first; for AI products, **failing evals are the roadmap** (prod distribution ≠ staging).
- **Blameless on people, hard on process** — root cause beats symptom; an action without an owner is a wish.

## 5. Strategy & Operations

- Frameworks **sequence validated work, they don't discover it**; honest low-confidence beats false precision; always answer "what are we **not** doing instead?"
- **Roadmap by outcomes, not features** — commit to direction, hedge on dates; key results are outcomes, not tasks; plan to realistic capacity protecting a buffer/debt slice.
- **Strategy = insight + creativity, not a filled template** — use AI as a critic, never to generate the differentiating insight. A vision must be repeatable or it fails.
- Tie a business case to a **sensitivity range, not a single ROI**; separate product gaps from sales/pricing causes in win-loss, weighted by deal value.
- Reframe a feature ask as **priorities, not refusal** — force the opportunity-cost choice. Executives reward **signal**: outcomes over activity, one clear ask.
- **External/contractual commitments are obligations, not wishes** — escalate Legal/Security, never negotiate solo, commit only to what will ship.

## 6. Improvising on a novel request

1. `scripts/select_task.py "<request>"` → nearest cluster(s); if the top score is below the floor, say "weak match" and compose.
2. Name the composition: "closest to SDLC-XX, specialized for `<domain>`."
3. Reason from the spine (§0) + the relevant phase block above.
4. Run `scripts/blast_gate.py` on the estimated leverage+blast (supply `--blast`; unknown never authorizes unattended).
5. **Escape hatch:** if the fit is poor or blast/stake is high and you're unsure, say so and ask the human. A confident-but-wrong plan on a high-blast task is the failure to avoid.
