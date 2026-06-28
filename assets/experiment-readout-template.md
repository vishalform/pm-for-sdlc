# Experiment Readout · <test name>

> Judge against **pre-registered** criteria, not the eye. Run the SRM check FIRST — an SRM
> failure invalidates the result regardless of lift. Use `scripts/experiment_calc.py`.

## Pre-registration (filled BEFORE launch — do not edit after the lock)
- **Hypothesis:** <falsifiable>
- **Primary metric + exact definition:** <…>
- **Guardrails + trade-off rule:** <e.g. ship if primary +X% and guardrail Y regresses < Z%>
- **Ship / kill thresholds:** <pre-stated; no moving goalposts>
- **Randomization unit:** <must match the metric>
- **Min runtime / required n:** <from `experiment_calc.py power` — never start underpowered>

## Exposure health (run first)
- **SRM check:** `experiment_calc.py srm --counts <a,b>` → p = <…> · **SRM: <clear / DETECTED>**
  - If DETECTED: STOP. The result is invalid (assignment/logging/bot-filtering). Fix and rerun. Do not read below.

## Results (only if SRM is clear)
- **Primary lift + CI:** <+X% [lo, hi]> · stat-sig: <y/n> · practically significant: <y/n>
- **Guardrails:** <metric: delta — within/over the pre-stated bound>
- **Net impact (trade-off rule applied):** <…>
- **Null?** If the CI is wide, report the detectable-effect range — underpowered ≠ no effect.
- **Segments:** <only pre-registered ones; multiple-comparison corrected; a new win = a new test>

## Verdict
- **Decision:** <SHIP / KILL / ITERATE> — against the pre-stated criteria, not the eye.
- **Rationale (one paragraph):** <…>
- **Confidence + caveats:** <…>
