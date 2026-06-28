# Automatability & Blast — the autonomy decision (what `blast_gate.py` encodes)

The single most important call in PM-for-SDLC work: **how autonomously do I run this
task?** Do not eyeball it. Run `scripts/blast_gate.py` and follow the verdict. This file
is the rulebook the script implements, so you can reason past the literal catalog.

## The core principle

> **Blast radius is the gate.** Low-blast, ground-truth-checkable read-only work is handed
> to a machine first; anything touching **money, production, the law, or a customer
> relationship** stays human-confirmed. The more irreversible the consequence, the more a
> human owns the call.

## Two questions route any task

```
PM task
  │
  ├─ Q1  Is the output checkable against ground truth?
  │        no  → COPILOT (machine drafts, human owns the decision)
  │        yes → Q2
  │
  └─ Q2  Money / production / legal / relationship at stake (blast)?
           none/low → AUTONOMOUS (read-only feed: refresh, diff, scan, SRM, annotate)
           some/med → COPILOT
           high     → HUMAN-LED (a human presses the button)
```

## The three modes

| Mode | Meaning | Looks like |
|---|---|---|
| `run_unattended` | machine runs it, no human in the per-run loop | KPI refresh, changelog diff, SRM check, release annotation, funnel build into a read-only feed |
| `draft_then_confirm` | machine drafts; a human owns the decision before it takes effect | PRD/story/ticket drafts, RCA hypotheses, readout vs criteria, onboarding fixes, questionnaire answers |
| `human_led` | a human performs the task / presses the button; machine only preps | go/no-go, enable a flag, incident decision, scope cut, pricing call, the strategy insight, contracts |

## The axes (and how the gate reads them)

| Axis | Values | Source |
|---|---|---|
| `leverage` | autonomous · copilot · human-led | `ai_leverage` in the task CSV (the task's intrinsic automatability) |
| `blast` | low · med · high · **unknown** | `blast_radius` in the task CSV; `unknown` if not supplied |
| `checkable` | yes · no | derived: `yes` iff leverage=autonomous, unless you assert `--checkable` |
| `stake` | none · money · production · legal · relationship | what the blast *is* — supply `--stake` to attach the right control |

## The rules (most-restrictive wins)

1. **Base mode from leverage** (human-led → `human_led`; autonomous → candidate `run_unattended`; copilot → `draft_then_confirm`).
2. **The key inversion — you can only automate unattended what you can check.** `checkable=no` → never `run_unattended`. Drop to `draft_then_confirm`.
3. **High blast → a human presses the button.** `blast=high` → require `human_confirm`; an autonomous/copilot draft is fine but the *action* is human-confirmed.
4. **`blast=unknown` never authorizes an unattended run.** Supply `--blast` to assert one. (Refusing to guess is the safe default.)
5. **`blast=med` → at most `draft_then_confirm`** (the copilot middle is the bulk of PM work).
6. **Stake-specific controls:**
   - `legal` → `legal_signoff`; compliance/legal owns the wording or disposition (SAR, DPA, regulated copy). Not delegable; high-blast legal → `human_led`.
   - `money` → `reconcile_to_source`; the figure must tie out to the ledger before it is trusted.
   - `production` → `staged_rollout_rollback`; ramp behind a flag with a cold-defined rollback trigger + kill-switch.
   - `relationship` → a human owns the customer/stakeholder contact and the framing.
7. **Cluster guardrails** (auto-applied by `--id`):
   - backlog/system mutation (SDLC-16) → `never_auto_mutate` (surface candidates, never silently auto-close/reassign).
   - grounded drafts (SDLC-01/02/03/07/19/33) → `ground_with_citations` (never fabricate a quote, capability, or figure).
   - causal claims (SDLC-22/26/27/28) → `holdout_or_control` (attribute lift with a control, not a pre/post correlation).
8. **Final guard:** `run_unattended` requires `checkable=yes` **and** `blast=low`. Anything else → `draft_then_confirm`.

## Industry overlay (`--domain`) — only ever tightens

| Domain | What it tightens |
|---|---|
| `fintech` | KYC/AML/disclosure carries a regulator → default `stake=legal`; confirm the legal reading. |
| `b2b-enterprise` | questionnaires/DPAs/account commitments are contractual → `stake=relationship`; escalate Legal/Security, never commit solo. |
| `marketplace` | model BOTH sides; a one-sided read is a mis-diagnosis; gate scale on the liquidity threshold. |
| `plg` | activation = first *technical* success (deploy/call/query), not a UI step; billing/upgrade must be fully self-serve. |
| `consumer` | the notification channel is scarce; over-messaging accelerates uninstalls (a guardrail can veto a CTR win). |

## Red flags — STOP, you're rationalizing an unsafe autonomy call

| Thought | Reality |
|---|---|
| "It's reversible, so it's low blast." | Reversibility ≠ safety. A wrong customer email or a silent backlog mutation is reversible and still damaging. Blast is about money/prod/legal/relationship, not just undo-ability. |
| "I'll just assert `--checkable yes` / `--blast low` so it runs unattended." | The gate trusts the axes you hand it. Asserting a softer axis to unlock `run_unattended` is gaming the gate, not passing it. Assert honestly; if unsure, supply nothing and let it refuse. |
| "It's only a draft, so autonomy doesn't matter." | A draft that auto-sends, auto-files, or auto-mutates is not a draft. `draft_then_confirm` means a human acts on it before it takes effect. |
| "The model is good enough to skip the human." | Good enough on average ≠ ground-truth-checkable. You can only run unattended what a fixed definition / known total can verify. |
| "This O-FIN/O-B2B task is just analysis." | Fintech carries a regulator; enterprise carries a contract. Pass `--domain` (or `--stake`) — the overlay only tightens. |
| "Blast is probably low." | "Probably" = unknown. `blast=unknown` never authorizes an unattended run. Supply `--blast` or keep a human in the loop. |

**Violating the spirit of the gate (asserting softer axes to unlock autonomy) is violating the gate.**

## The Automation Frontier (ordered by reclaimable hours)

The autonomous handful is read-only and deterministic; the copilot middle is the bulk;
the human-led core is high-blast or needs live judgment / creativity / accountability.

| Cluster | Autonomous (machine + ground truth) | Copilot (draft → confirm) | Human-led (live judgment) |
|---|---|---|---|
| SDLC-24 Dashboards/KPIs | KPI refresh, scorecards, delta-flagging | weekly narrative, cohort/NRR trends | — |
| SDLC-25 Alerts/Annotations | release annotation, rollout-health compare | threshold tuning, AML thresholds | — |
| SDLC-04 Funnels | funnel build + largest-drop | path/why framing, KYC/chargeback splits | — |
| SDLC-05 Retention | curve/flattening, replay-pattern surfacing | aha pick, cohort gaps, churn drivers | — |
| SDLC-26 Launch Impact | adoption reach/freq, funded-rate | pre/post attribution | — |
| SDLC-02 Feedback/VoC | review/NPS sentiment + trend | inbound/ticket triage, five-whys | — |
| SDLC-22 Experiment Readout | SRM / exposure-health | readout vs criteria, guardrail trade-off | the ship/kill call |
| SDLC-23 Metric RCA | candidate-cause bundle | ranked hypotheses, reconciliation | ledger money figure |
| SDLC-29 Data Quality | volume/null scans, deploy-correlation | SQL, backfill, prod-eval clustering | which failures matter |
| SDLC-08–15 Definition | sample-size calc | PRD/stories/tracking/gating/onboarding drafts | problem framing, eval rubric, pricing call |
| SDLC-10 Experiment Design | sample-size calc | design doc draft | the locked ship/kill criteria |
| SDLC-16 Backlog/Triage | — | grooming candidates, tickets, sprint sets | commitment calls |
| SDLC-19 Release Comms | changelog diff | notes, help docs, questionnaires | claims you can't substantiate |
| SDLC-31–34 Strategy | — | business case, win-loss, roadmap scaffold | the differentiating insight, OKR accountability |
| SDLC-01/03 Discovery | transcription/timestamps | snapshots, theme clusters, personas | the live interview, the relationship |
| SDLC-17/18 Quality/Launch | event-diff vs plan | checklist status, repro, pass/fail draft | go/no-go, flag enable, regulated copy |
| SDLC-20 Incident | impact-signal assembly | option ranking, holding replies | the decision + external comms, SAR |
| SDLC-21/34 Cuts & Managing Up | — | status drafts, deck/clause drafts | scope cuts, the exec room, contracts |
