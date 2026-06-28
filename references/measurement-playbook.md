# Measurement Playbook (SDLC-22–30)

**Goal of the phase:** read what shipped, decide ship/kill/iterate, catch regressions,
and feed the learning back to Strategy and Discovery. Measurement is the **most
autonomous-friendly** phase (much of it is checkable read-only computation), but the
*decisions* it informs (ship/kill, the money figure, what a failing eval means) stay human.

## The loop

```
dashboards + alerts (24/25) ─→ anomaly? ─→ metric RCA (23) ─→ data-quality/eval check (29)
experiment readout (22) ─┐
launch impact (26) ──────┼─→ dashboard (24) ─→ retros/recaps (30) ─→ Strategy
growth loops (27) ───────┤
retention/engagement (28)┘
```

## Which cluster for which question

| The question | Cluster |
|---|---|
| "Did the experiment win? ship or kill?" | SDLC-22 → `experiment_calc.py srm` first |
| "Why did this metric move?" | SDLC-23 |
| "Build/refresh the dashboard / weekly review / KPI" | SDLC-24 |
| "Set an alert / annotate a release / watch the rollout" | SDLC-25 |
| "Did the launch land? what's adoption?" | SDLC-26 |
| "Attribution / virality / paywall / pricing elasticity" | SDLC-27 |
| "Resurrection / usage-vs-retention / campaign audit / streaks" | SDLC-28 |
| "Is the data right? SQL / backfill / production AI evals" | SDLC-29 |
| "Run the retro / write the launch recap" | SDLC-30 |

## Stopping rules & hard gates

- **Run the SRM check FIRST on any experiment readout** (SDLC-22). An SRM failure is a **deterministic stop-and-fix**: the result is invalid regardless of lift. Don't read the readout until SRM clears. `experiment_calc.py srm --counts …`.
- **Judge against pre-registered criteria, not the eye** — stat-sig **plus** practical significance, with the pre-stated guardrail trade-off deciding net impact. Resist peeking.
- **A wide CI = underpowered, not flat.** Don't read a null as proof of no effect; compute the detectable-effect range.
- **RCA: eliminate measurement error before behavior.** Confirm the move is real (not an instrumentation break) before chasing a behavioral cause. Demand a mechanism + matching timestamp before asserting cause.
- **A subgroup win is a hypothesis for a new test, not a license** — pre-register segments and correct for multiple comparisons.
- **Causal claims need a control, not a pre/post** (SDLC-26/28) — `blast_gate.py` attaches `holdout_or_control`.

## Deterministic helpers

- `experiment_calc.py srm --counts a,b` — the mandatory exposure-health check before a readout.
- `experiment_calc.py power --p0 … --n …` — for a null result, the achievable MDE at this n (underpowered vs truly flat).
- `funnel.py` / `retention.py` — reused here for adoption funnels and post-launch retention.

## The gate in Measurement

- **Autonomous (read-only feed):** KPI refresh + scorecards + delta-flagging (SDLC-24), release annotation + rollout-health compare (SDLC-25), SRM/exposure-health (SDLC-22), adoption reach/frequency (SDLC-26), review sentiment trend (SDLC-02 reused), volume/null scans (SDLC-29), candidate-cause bundle assembly (SDLC-23). These are the bulk of the **reclaimable hours**.
- **Copilot (draft → confirm):** the weekly narrative, ranked RCA hypotheses + reconciliation, the readout vs criteria + guardrail trade-off, pre/post attribution, channel/elasticity analysis, prod-eval failure clustering, the retro/recap draft.
- **Human-led:** the **ship/kill call**, the **ledger money figure** (O-FIN-003, `--stake money` → `reconcile_to_source`), *which* failing evals matter, and the retro facilitation + honest framing of misses.

An out-of-range KPI is a **flag, not a silent overwrite** — even autonomous refreshes surface anomalies for a human rather than "correcting" them.

## Common cross-cluster pitfalls

- Peeking-driven calls; reading ratios that hide a volume drop; HARKing a subgroup winner.
- Chasing the aggregate instead of the smallest explaining segment; treating correlation as cause.
- Vanity-metric dashboard clutter; deltas without a why; comparing immature to mature cohorts.
- Optimizing opens instead of downstream lift; crediting spammy nudges while ignoring re-churn.
- For AI products: vibe-checking logs instead of running the eval suite (failing evals are the roadmap).

## Handoff to Strategy

Retros and the metric read feed the strategy loop: what worked, what the data says about where to play next, and which OKRs moved. That becomes the input to prioritization (SDLC-31) and the roadmap/OKR cycle (SDLC-32).
