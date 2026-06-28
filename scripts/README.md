# scripts/ — deterministic tools (stdlib-only, Python 3.8+)

Route every routing, autonomy, and quantitative decision through these so the model
never eyeballs a number or guesses an autonomy call. No third-party deps; each script
prints human-readable output by default and structured JSON with `--json`.

| Script | What it does | Key commands |
|---|---|---|
| `select_task.py` | Free-text request → candidate SDLC task ids + cluster + leverage/blast read. | `select_task.py "<request>"` · `select_task.py --cluster SDLC-04` · `--phase`, `--leverage`, `--blast`, `--top`, `--json` |
| `blast_gate.py` | A task's automatability read → execution MODE + CONTROLS (the Automation Frontier, executable). | `blast_gate.py --id T-056` · `--leverage … --blast … --stake … --checkable …` · `--domain` overlay |
| `prioritize.py` | RICE = Reach×Impact×Confidence/Effort; ranks, flags 100%-confidence, names the opportunity cost. | `prioritize.py --data backlog.csv --capacity 6` · `--row "name,reach,impact,conf,effort"` |
| `funnel.py` | Funnel conversion + the **largest absolute drop** (not the largest %). | `funnel.py --steps 10000,4200,3900,1200` |
| `experiment_calc.py` | Two-proportion sample size / power / MDE **and** the SRM (sample-ratio-mismatch) χ² stop-and-fix check. | `experiment_calc.py power --p0 0.2 --mde 0.02` · `experiment_calc.py srm --counts 50120,49880` |
| `retention.py` | Retention-curve flattening point (leaky-bucket detector) + the **empirical aha** (did-vs-didn't spread at real adoption). | `retention.py curve --curve 100,55,42,38` · `retention.py aha --data actions.csv` |
| `market_sizing.py` | A sized **range** (low/base/high) + one-factor sensitivity — never a single fake number. | `market_sizing.py --factor "pop,800k,1m,1.3m" --factor "adoption,3%,6%,10%" …` |
| `_common.py` | Shared CSV/cluster loaders + text utilities (no CLI). | — |

## Self-tests

Each math script ships golden-value checks; the suite is wired into `evals/run_evals.py`:

```bash
python scripts/funnel.py selftest
python scripts/prioritize.py selftest
python scripts/experiment_calc.py selftest
python scripts/retention.py selftest
python scripts/market_sizing.py selftest
```

## Conventions

- **Stdlib only.** Runs anywhere Python 3.8+ runs; no install step.
- **No fabricated inputs.** Scripts read from flags / files / stdin / the vendored CSVs in `../data/`. They never invent a number.
- **`--json` everywhere** for piping into other tools or an eval harness.
- **Report estimates as a range/CI, never "it went up."** `funnel` surfaces a 95% Wilson CI per step, `market_sizing` returns a low/base/high range, and `experiment_calc` gates on power/SRM. `retention aha` and `prioritize` return point estimates — treat a narrow spread or a close RICE gap as noise and validate before acting on it.
