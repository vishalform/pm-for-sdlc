# Definition Playbook (SDLC-08–15)

**Goal of the phase:** turn a validated opportunity into a buildable, measurable spec
that the team aligns on — and hand it to Delivery. The spec spine (SDLC-08) is the trunk;
metrics, experiment, API, reliability, pricing, and activation specs branch off it and
roll up into the GTM/launch plan (SDLC-15).

## The loop

```
spec spine: problem→PRD→stories (08) ─┬─→ metrics + eval rubric + instrumentation (09)
                                       ├─→ experiment design (10)
                                       ├─→ API / platform spec (11)
                                       ├─→ reliability + rollout plan (12)
                                       ├─→ pricing + packaging (13)
                                       └─→ activation + onboarding (14)
                                              ↓ all roll up into ↓
                                       GTM + launch plan (15) ─→ Delivery
```

The problem 1-pager (T-028) is the **highest-leverage artifact** — everything downstream
inherits its clarity or its fog. Get it right before branching.

## Which cluster for which question

| The question | Cluster |
|---|---|
| "Write the problem statement / PRD / stories / prototype" | SDLC-08 |
| "What's the success metric? how do we instrument it? AI eval rubric?" | SDLC-09 |
| "Design the A/B test / how long to run it?" | SDLC-10 → `experiment_calc.py power` |
| "Spec the API / RFC / entitlements / DX" | SDLC-11 |
| "Plan the rollout / SLOs / deprecation / schema-change impact" | SDLC-12 |
| "Price and package it" | SDLC-13 |
| "Design onboarding / activation / habit / at-risk signals" | SDLC-14 |
| "Plan the launch / size the eng effort / cross-team deps" | SDLC-15 |

## Stopping rules & locks

- **Problem before solution.** If you can't state the problem as a testable hypothesis with evidence and a measurable success bar, stop — you're back in Discovery.
- **Pre-register and LOCK the experiment's ship/kill criteria + minimum runtime before launch** (SDLC-10). After this lock, criteria do not move — that's the defense against peeking and HARKing at readout.
- **The eval rubric is the PRD for an AI feature** (SDLC-09) — the PM owns and calibrates it; do not delegate "what good means" to engineers.
- **Never start a test you cannot power** (SDLC-10). If the required runtime is infeasible, raise the MDE or reconsider — don't launch underpowered.
- **Pricing: stated WTP validates in market, it doesn't set the price** (SDLC-13). The candidate range feeds an in-market test; the final call is human/finance.

## Deterministic helpers

- `experiment_calc.py power --p0 <base> --mde <effect>` — required sample size / duration before you launch (or `--n` to read achieved power). Flag infeasible runtimes.

## The gate in Definition

The pattern here is **copilot at med blast**: the machine scaffolds the commodity structure; the human owns the *why*, the bar, and the load-bearing cuts.

- **Autonomous:** the sample-size calculation (deterministic given inputs). Little else.
- **Copilot (draft → confirm):** PRD/story/edge-case/prototype drafts, candidate metrics + event specs, guardrail options, experiment design docs, API/RFC scaffolds, gating matrices, onboarding fixes, positioning + dependency maps. The fluent draft hides weak grounding — the human confirms the requirement is real and the success bar is right.
- **Human-led:** the problem framing and differentiating narrative, the AI eval rubric, the **pricing call**, deprecation cutoff + comms (`blast=high`), and the eng effort estimate (eng owns it — a PM-only point estimate is fiction; take a range + assumptions).

`blast_gate.py` returns `draft_then_confirm` for the SDLC-08–14 drafting work and escalates SDLC-12 deprecations / high-blast pricing to `human_confirm`.

## Common cross-cluster pitfalls

- Jumping to a solution; leaving a fuzzy or unmeasurable success metric.
- Writing the PRD for completeness (the unread doc) instead of alignment.
- A happy-path-only spec — the happy path is the *minority* of real usage; specify recovery, edge, and empty states.
- Tracking everything with inconsistent naming so the plan drifts from the code.
- Cost-plus pricing with no in-market validation; gating must-have value or making the free tier too thin.

## Handoff to Delivery

Hand off when you have: a locked problem + PRD + vertically-sliced stories with acceptance criteria, a primary success metric with an instrumentation contract, a staged rollout plan with a rollback trigger, and a launch plan with one sharp message. Stories + instrumentation become Delivery tickets (SDLC-16).
