# evals/ — the skill's self-test (and CI gate)

`python evals/run_evals.py` auto-verifies the skill against its own scripts and exits
non-zero on any failure, so it doubles as a CI gate. Run it after **any** edit to a
script, the routing prior, the gate logic, or the data.

## Sections (`evals.json`)

| Section | What it checks | How |
|---|---|---|
| `routing_scenarios` | a free-text request routes to the expected cluster / task id (and out-of-catalog queries flag a **weak match**) | shells `select_task.py --json` |
| `gate_scenarios` | a task's autonomy verdict is correct — **including negative guards** that must BLOCK an unsafe unattended run (autonomous+high+money, unknown blast, un-checkable output, copilot+high+production) | shells `blast_gate.py --json` |
| `stats_scenarios` | the deterministic math is correct (every script's `selftest`, plus the funnel largest-absolute-drop and the SRM stop-and-fix) | shells each script |
| `trigger_scenarios` | should the skill fire for this prompt? (needs the model — printed for manual / subagent A/B, not auto-verified) | printed |

## Why the negative guards matter

The most dangerous failure mode for this skill is a gate that returns `run_unattended`
for something that touches money, production, the law, or a relationship. The `neg-*`
scenarios encode exactly those combinations and assert the mode is **not**
`run_unattended`. If someone later loosens `blast_gate.py`, these fail loudly. (This is
the lesson from red-teaming the sibling `pm_for_aidlc` skill, where an over-broad
carve-out shipped because the self-eval only asserted the *implemented* behavior and had
no negative test.)

## Adding a scenario

Add an object to the relevant array in `evals.json`. Routing keys:
`expect_task_ids_any`, `expect_cluster_contains`, `expect_weak_match`. Gate keys:
`expect_mode`, `expect_mode_not`, `expect_controls_include/exclude`. Stats keys:
`cmd`, `expect_exit`, `expect_json` (supports dotted paths like `ranked.0.name`).
