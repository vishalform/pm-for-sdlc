# Metric RCA Verdict · <metric> moved <direction> on <date>

> Eliminate measurement error before behavior. Isolate the smallest segment explaining
> the aggregate. Prefer the cause whose timestamp matches a release/campaign. Never
> assert causation without a mechanism.

## 0. Is the move even real?
- [ ] Confirmed not an instrumentation break / tracking regression (checked event volumes + null rates vs deploys).
- If it's a data break → this is a data-quality issue (SDLC-29), not a behavior RCA. Stop here.

## 1. Scope the move
- **Smallest segment / surface / window that moved:** <…>
- **Numerator vs denominator:** <which side moved — watch mix-shift illusions>

## 2. Rank hypotheses by timestamp fit
| Hypothesis | Matching release/campaign timestamp? | Mechanism (why it would cause this)? | Evidence link |
|---|---|---|---|
| <…> | <…> | <…> | <…> |

## 3. Corroborate
- Replays / tickets for the affected cohort: <…>
- For a tool discrepancy: aligned definitions/windows/filters → picked source of truth: <…>
- For a money/ledger move: figure reconciled to the ledger (every cent ties out): <…>

## Verdict (one paragraph + confidence)
- **Cause:** <the timestamp-matched cause WITH its mechanism> — or **"inconclusive"** (an honest inconclusive beats false precision).
- **Confidence:** <low/med/high> · **Classification:** <real behavior change / measurement artifact>
- **Recommended action:** <…>
