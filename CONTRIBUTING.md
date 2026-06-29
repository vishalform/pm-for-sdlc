# Contributing to pm-for-sdlc

Thanks for improving the skill. It is a working artifact for coding agents, so the bar is:
**no behavior change ships without a self-test that would catch its revert.** This is the
same discipline the skill teaches (blast radius is the gate; you can only run unattended what
you can check against ground truth), applied to itself.

## Ground rules

- **Python standard library only.** No numpy/scipy/pandas. Scripts must run on Python 3.8+
  with no install step (CI does not `pip install`).
- **Scripts are executed, not read as logic.** Keep them deterministic, `--json`-friendly,
  and self-explaining (`--help`). Every threshold is a documented flag, never a magic number.
- **Progressive disclosure.** `SKILL.md` stays a lean router; heavy material lives in
  `references/` (one level deep). Don't inline a playbook into the router.
- **No fabricated data.** Tasks, clusters, tools, and citations must trace to the vendored
  CSV/catalog or a real source. Mark concept tags as `concept:…`, not as fake URLs.

## Run the self-tests before and after any change

```bash
python evals/run_evals.py            # 52/52 auto-verified (routing + gate + stats)
python scripts/funnel.py selftest
python scripts/prioritize.py selftest
python scripts/experiment_calc.py selftest
python scripts/retention.py selftest
python scripts/market_sizing.py selftest
```

CI runs all six on every push (`.github/workflows/ci.yml`). A red suite blocks the change.

## Changing the blast-radius gate

`scripts/blast_gate.py` implements `references/automatability-and-blast.md` exactly. If you
change a rule:

- Update the reference doc and the red-flags table together.
- Add a **negative guard** to `evals/evals.json` that asserts the *invariant*
  (e.g. `expect_mode_not: run_unattended`), not the current output — so a future revert fails
  the suite. Confirm it would by temporarily reverting your change and watching it go red.

## Changing the router

`scripts/select_task.py` maps free text to task ids and clusters. If you change routing:

- Add a positive scenario to `evals/evals.json` with phrasing that is *not* the literal
  trigger string (test the capability, not the lookup table).
- Add a negative routing guard where mis-routing would be unsafe (e.g. AIDLC eval work must
  not land on classic SDLC clusters).

## Changing a statistic

- Add a golden-value case to the relevant script `selftest`.
- Add a `stats_scenario` to `evals/evals.json` when the behavior is load-bearing for the skill.

## Pull requests

Keep PRs focused. In the description, state the behavior change, the guard that now protects
it, and paste the `run_evals.py` summary line. Surgical diffs only — match the existing style.
