# pm-for-sdlc

[![self-test](https://github.com/vishalform/pm-for-sdlc/actions/workflows/ci.yml/badge.svg)](https://github.com/vishalform/pm-for-sdlc/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.8%2B%20stdlib--only-blue)
![license](https://img.shields.io/badge/license-MIT-green)
![self-tests](https://img.shields.io/badge/self--tests-52%2F52-brightgreen)

**An advanced [Agent Skill](https://agentskills.io) that turns the classic product-management lifecycle into executable behavior for an LLM agent.**

It packages **34 task clusters spanning 222 atomic PM tasks** — Discovery → Definition → Delivery → Measurement → Strategy — into a router, an autonomy gate, deterministic PM-math scripts, progressive-disclosure playbooks, templates, vendored data, and a self-test suite. Drop it into Cursor / Claude / Codex / Copilot and your agent will route a request to the right playbook, decide *how autonomously* to run it, and do every number through a script instead of eyeballing it.

> **Core principle — blast radius is the gate.** Low-blast, ground-truth-checkable, read-only work is handed to a machine first (`run_unattended`); anything touching **money, production, the law, or a customer relationship** stays human-confirmed. You can only run unattended what you can check against ground truth.

This is the classic-PM sibling of an AI-system PM skill — see [When to use](#when-to-use).

---

## Why it's different from a prompt or a cheat-sheet

| A cheat-sheet | This skill |
|---|---|
| Tells you *what* good PM looks like | **Routes** a request to the right cluster + playbook, then **runs the loop** with explicit stopping rules |
| You eyeball the funnel / the A/B result | **Deterministic scripts** compute the largest-absolute-drop, sample size, SRM, RICE, retention aha, market-size range |
| "Use judgment" on automation | A **blast-radius gate** returns `run_unattended` / `draft_then_confirm` / `human_led` + the required safety controls |
| Trust me | A **self-test suite** (52 auto-verified checks incl. negative safety guards) that runs as a CI gate |

## Install

Skills are directories. Put this repo where your agent looks for skills:

```bash
# Cursor (project)            → .cursor/skills/pm-for-sdlc/
# Cursor (personal)           → ~/.cursor/skills/pm-for-sdlc/
# Claude Code / Codex / etc.  → your agent's skills directory
git clone https://github.com/vishalform/pm-for-sdlc.git pm-for-sdlc
```

The agent auto-discovers it from the `name` + `description` in `SKILL.md`. No build step — the scripts are **stdlib-only Python 3.8+** (no `pip install`).

## Quickstart (the scripts work standalone too)

```bash
# Route a free-text PM request to the right cluster + tasks
python scripts/select_task.py "the activation funnel is leaking, where is the biggest drop"

# Decide how autonomously to run a task
python scripts/blast_gate.py --id T-056          # enable a feature flag -> human_led + human_confirm
python scripts/blast_gate.py --id T-077          # refresh a north-star KPI -> run_unattended

# Do the math (never eyeball it)
python scripts/funnel.py --steps 10000,4200,3900,1200      # largest ABSOLUTE drop + 95% CIs
python scripts/prioritize.py --data backlog.csv --capacity 6   # RICE + opportunity cost
python scripts/experiment_calc.py power --p0 0.20 --mde 0.02    # sample size before launch
python scripts/experiment_calc.py srm --counts 50120,49880     # SRM stop-and-fix check
python scripts/retention.py curve --curve 100,55,42,38 --benchmark 35
python scripts/market_sizing.py --factor "pop,800k,1m,1.3m" --factor "adoption,3%,6%,10%" --factor "value,1200,1500,1800"

# Run the skill's own test suite (CI gate)
python evals/run_evals.py
```

## When to use

Use it for any classic product-lifecycle work: customer discovery, funnels, retention/churn, PRDs and stories, success metrics, A/B design and readout, pricing, onboarding, backlog grooming and prioritization, roadmaps and OKRs, launch readiness and flags, incidents and rollback, metric RCA, dashboards, growth loops, retros, strategy, and managing up — plus fintech/marketplace/B2B/PLG/consumer specializations.

**Not** for product-managing an *AI system itself* (writing/debugging evals, prompts, agent loops, RAG, model routing). That's a different problem with a different skill (`pm_for_aidlc`); this one is its classic sibling.

## Architecture

```
pm-for-sdlc/
├── SKILL.md                       # the operator: route → gate → loop → math
├── references/                    # progressive disclosure (loaded on demand)
│   ├── automatability-and-blast.md  # the gate's rulebook + red-flags
│   ├── reasoning-heuristics.md      # the sharp, non-obvious mental models
│   ├── task-catalog.md              # all 34 clusters / 222 tasks
│   ├── discovery|definition|delivery|measurement|strategy-ops-playbook.md
│   └── industry-edge-cases.md       # fintech / marketplace / B2B / PLG / consumer
├── scripts/                       # deterministic, stdlib-only tools (+ self-tests)
│   ├── select_task.py  blast_gate.py
│   ├── funnel.py  prioritize.py  experiment_calc.py  retention.py  market_sizing.py
│   └── README.md
├── assets/                        # fill-in templates (PRD, readout, readiness, RCA, decision record)
├── data/                          # vendored: 222-task CSV + 34-cluster taxonomy
└── evals/                         # run_evals.py self-test (routing + gate + stats), CI-ready
```

Progressive disclosure keeps the context cost low: only `name` + `description` load at startup; `SKILL.md` loads when relevant; a reference or script loads only when the task needs it.

## How it was built and hardened

The content is distilled from *The Product Manager's Atlas* (Part A: the classic SDLC). The skill was then validated with an **eval-driven loop** — the same discipline it teaches:

1. **Write the evals first** (routing, gate, math) as the spec.
2. **Adversarial red-team** + **LLM-as-judge** + **web-research** subagents probed it for unsafe autonomy verdicts, routing mis-sends, math bugs, and stale facts.
3. **Fix → re-run → repeat** until all auto-verified checks pass (including **negative guards** that must block an unsafe `run_unattended`), the judge rubric clears the bar, and every external tool/method is verified current.

The negative guards are load-bearing: reverting the gate's safety logic makes the suite fail loudly.

## Contributing

PRs welcome. Before opening one, run `python evals/run_evals.py` and the script self-tests (`python scripts/<name>.py selftest`) and keep them green. New behavior should come with a new eval scenario (TDD for skills).

## License

[MIT](./LICENSE) © 2026 Vishal Singh.

Tool and methodology references in the playbooks point to third-party products and public PM literature; they are pointers to verify, not endorsements.
