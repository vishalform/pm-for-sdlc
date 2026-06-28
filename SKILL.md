---
name: pm-for-sdlc
description: >-
  Use when doing classic (non-AI-system) product management across the lifecycle:
  customer discovery/interviews, feedback/VoC synthesis, funnel drop-off and
  retention/cohort/churn analysis, market sizing/WTP, PRDs and user stories, success
  metrics and instrumentation, A/B experiment design and readout, pricing/packaging,
  onboarding/activation, backlog grooming and prioritization (RICE), roadmaps/OKRs,
  launch readiness and feature flags, incident response/rollback, metric RCA,
  dashboards/KPIs, growth loops, retros, strategy/business cases, and managing up. Also
  use to decide how autonomously to run a PM task by blast radius. Triggers: PM, product
  manager, SDLC, discovery, funnel, retention/aha, churn, cohort, activation, onboarding,
  PRD, A/B test, SRM, RICE, roadmap, OKR, go/no-go, incident, RCA, dashboard, launch,
  pricing, GTM, win-loss, fintech/marketplace/B2B/PLG/consumer. Use even when described
  in plain language. NOT for PM of an AI system itself (evals/prompts/agents/RAG) — use
  pm_for_aidlc.
license: MIT
metadata:
  version: 1.0.0
  author: Vishal Singh
---

# PM for SDLC

The operator skill for a **product manager** working the classic product lifecycle. It
turns the Product Manager's Atlas — **34 clusters / 222 atomic tasks** across Discovery →
Definition → Delivery → Measurement → Strategy — into executable behavior: **route to the
right playbook, decide how autonomously to run the task by its blast radius, run the
phase loop with explicit stopping rules, and do every number through a script.**

Core principle: **blast radius is the gate.** Low-blast, ground-truth-checkable read-only
work is handed to a machine first; anything touching **money, production, the law, or a
customer relationship** stays human-confirmed. You can only run unattended what you can
check against ground truth.

## When to use
- Any Discovery, Definition, Delivery, Measurement, or Strategy/Ops PM task (see the routing table).
- Deciding the autonomy level of a PM task (run it unattended? draft for review? do it by hand?).
- A task that maps to a `T-`/`O-` Atlas id, even phrased in plain language.
- Industry-specific PM work: fintech, marketplace, B2B/enterprise, PLG/devtools, consumer.

## When NOT to use
- **PM of an AI system itself** — writing/debugging evals, prompts, agent loops, RAG, model routing, LLM-as-judge. → use the `pm_for_aidlc` skill (this skill is its classic sibling).
- Pure engineering or design execution with no product-decision component.

## How to use it (execution-time orchestration)

```
request
  │
  ├─(1) ROUTE:  match to a cluster -> read that one references/*-playbook.md
  │             (find candidate task ids: scripts/select_task.py "<request>")
  │
  ├─(2) GATE:   decide autonomy by blast radius -> scripts/blast_gate.py
  │             -> run_unattended | draft_then_confirm | human_led (+ controls)
  │
  ├─(3) LOOP:   run the phase loop with explicit stopping rules (in the playbook)
  │
  ├─(4) MATH:   every number via scripts/ (funnel, RICE, power/SRM, retention, sizing)
  │
  └─(5) GROUND: cite sources for synthesized claims; never fabricate a quote/figure
```

If the request fits no task: **compose the closest cluster + reason from the heuristics**
(see the escape hatch) — do not force a bad fit.

### (1) Route by cluster → playbook

Match the work to a phase, then read **only** that playbook (progressive disclosure). Use
`scripts/select_task.py "<request>"` to get candidate task ids + each task's leverage/blast read.

| If the work is about… | Phase | Read this reference |
|---|---|---|
| Interviews, feedback/VoC, personas, funnels, retention, sizing, competitive/vendor scouting | Discovery | `references/discovery-playbook.md` |
| Problem/PRD/stories, metrics+eval rubric, experiment design, API specs, reliability/rollout, pricing, onboarding, GTM | Definition | `references/definition-playbook.md` |
| Backlog/sprint/triage, QA/acceptance, launch readiness & flags, release comms, incidents, scope cuts | Delivery | `references/delivery-playbook.md` |
| Experiment readout, metric RCA, dashboards/KPIs, alerts, adoption, growth loops, retention, data quality, retros | Measurement | `references/measurement-playbook.md` |
| Prioritization, roadmap/OKRs/capacity, strategy/vision/business case, managing up & across | Strategy/Ops | `references/strategy-ops-playbook.md` |
| Per-cluster detail (folds, stamp, tools, pitfalls) for any of the 34 clusters | (all) | `references/task-catalog.md` |
| Fintech / marketplace / B2B / PLG / consumer specialization of any task | (all) | `references/industry-edge-cases.md` |

### (2) Gate by blast radius (the autonomy decision)

**Do not eyeball the autonomy call — run the script.** Two questions route any task:
is the output checkable against ground truth, and is money/prod/legal/relationship at stake?

```bash
python scripts/blast_gate.py --id T-077                      # reads leverage+blast from the CSV
python scripts/blast_gate.py --id O-FIN-004 --stake legal    # SAR -> human_led + legal_signoff
python scripts/blast_gate.py --leverage copilot --blast high --stake money --domain fintech
```

It returns one **mode** (`run_unattended` | `draft_then_confirm` | `human_led`) + required
**controls** + reasons. The load-bearing rules (full table in `references/automatability-and-blast.md`):

- **Un-checkable output never runs unattended** (the key inversion) → `draft_then_confirm`.
- **`blast=high` (money/prod/legal/relationship) → a human presses the button** (`human_confirm`).
- **`blast=unknown` never authorizes an unattended run** — supply `--blast`.
- **Stake controls:** legal→`legal_signoff` (SAR/DPA/regulated copy, not delegable); money→`reconcile_to_source`; production→`staged_rollout_rollback`; relationship→a human owns the contact.
- **Cluster guardrails:** backlog (SDLC-16)→`never_auto_mutate`; grounded drafts (SDLC-01/02/03/07/19/33)→`ground_with_citations`; causal claims (SDLC-22/26/27/28)→`holdout_or_control`.
- **`--domain` overlay only tightens** (fintech→legal; b2b→relationship; etc.).

### (3) Run the loop (with stopping rules)

PM work is loops, not one-shots. Run the phase loop; **stop only on the stated rule.** Each
playbook has them; the load-bearing ones:

- **Discovery: stop interview synthesis at saturation** (~no new themes); a theme needs multiple independent corroborations; a funnel stops at the largest *absolute* drop, then hands to path/replay for the why.
- **Definition: pre-register and LOCK experiment ship/kill criteria + min runtime before launch**; never start a test you cannot power; for an AI feature the eval rubric is the PRD.
- **Delivery: one unchecked critical readiness item = no-go**; reversible mitigation (rollback) first in an incident; accept only against written criteria.
- **Measurement: run the SRM check FIRST** — an SRM failure invalidates the readout regardless of lift; a wide CI = underpowered, not flat; eliminate measurement error before chasing behavior.
- **Strategy: a framework sequences validated work, it doesn't discover it** — always answer "what are we NOT doing instead?"; the differentiating insight stays human.

### (4) Do the math only through scripts

Never let the model do the arithmetic or eyeball a chart. Route every quantitative claim:

| Need | Command |
|---|---|
| Funnel conversion + the **largest absolute drop** (not the largest %) | `scripts/funnel.py --steps a,b,c,d` |
| RICE ranking + opportunity cost (+ what fits capacity) | `scripts/prioritize.py --data backlog.csv --capacity N` |
| A/B sample size / power / MDE before launch | `scripts/experiment_calc.py power --p0 … --mde …` |
| **SRM** (sample-ratio-mismatch) stop-and-fix check at readout | `scripts/experiment_calc.py srm --counts a,b` |
| Retention-curve flattening / leaky-bucket; the empirical **aha** | `scripts/retention.py curve …` · `scripts/retention.py aha …` |
| Market size as a **range** + the driving assumption | `scripts/market_sizing.py --factor "name,low,base,high" …` |

See `scripts/README.md` for full interfaces. Report estimates as a range/CI with the
assumptions named, never "it went up."

### (5) Out-of-the-box requests (the escape hatch)

For a novel request with no clean catalog match:
1. `scripts/select_task.py "<request>"` → nearest cluster(s). If the top score is below the floor it prints **WEAK MATCH**.
2. Name the composition: "closest to SDLC-XX, specialized for `<domain>`."
3. Reason from `references/reasoning-heuristics.md` (the spine §0 + the phase block) — these generalize past the literal catalog.
4. Still run `blast_gate.py` on the estimated leverage+blast (supply `--blast`).
5. **Escape hatch:** if the fit is poor, or blast/stake is high and you're unsure, say so and ask the human. A confident-but-wrong plan on a high-blast task is the failure to avoid.

## Self-test

This skill ships its own eval suite. After any edit, run it:

```bash
python evals/run_evals.py
```

It checks routing (free-text → expected cluster/task), gate decisions (incl. **negative
guards** that must block an unsafe unattended run), and the deterministic-script math
self-tests. Exit non-zero if any auto-verified assertion fails → usable as a CI gate.

## Reference map (one level deep)

- Core: `references/automatability-and-blast.md` (the gate), `references/reasoning-heuristics.md` (the sharp models), `references/task-catalog.md` (all 34 clusters).
- Phase playbooks: `references/discovery-playbook.md`, `references/definition-playbook.md`, `references/delivery-playbook.md`, `references/measurement-playbook.md`, `references/strategy-ops-playbook.md`.
- Specializations: `references/industry-edge-cases.md`.
- Scripts: `scripts/` (`select_task`, `blast_gate`, `prioritize`, `funnel`, `experiment_calc`, `retention`, `market_sizing`, `_common`) + `scripts/README.md`.
- Templates: `assets/`. Data: `data/` (vendored `pm_microtask_database.csv` + `sdlc_clusters.csv`). Evals: `evals/`.
