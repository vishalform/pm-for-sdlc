# Launch Readiness / Go-No-Go · <release name>

> Ship only when monitoring AND rollback exist. **One unchecked critical item = no-go.**
> The decision is human-led and carries accountability. Enabling the flag is a separate,
> high-blast act — follow the staged ramp with a kill-switch one click away.

## Readiness (each owner confirms explicitly — silence is not a yes)

| Item | Owner | Status | Blocker? |
|---|---|---|---|
| Acceptance criteria all met (vs the written AC) | PM | ☐ | |
| Instrumentation live + verified (payload seen, matches the plan) | PM/Data | ☐ | critical |
| Monitoring + alerting in place | Eng | ☐ | critical |
| Rollback trigger defined COLD + kill-switch wired | Eng | ☐ | critical |
| Staged ramp plan (1/5/25/100%) + per-stage guardrails | PM/Eng | ☐ | |
| Docs / help center / enablement ready | PMM/Support | ☐ | |
| Open risks reviewed + owned | PM | ☐ | |
| Legal/compliance sign-off (if regulated copy/flow) | Legal | ☐ | critical if applicable |
| Beta feedback addressed (if applicable; representative cohort, treated as a gate) | PM | ☐ | |

## Go / No-Go
- **Decision:** <GO / NO-GO> · **Decider:** <name> · **Date:** <…>
- **If NO-GO:** the one red item + the rework owner: <…>

## Flag enablement (high blast — human presses the button)
- [ ] Enable at stage 1; verify targeting; watch guardrails before advancing.
- [ ] Advance only on healthy guardrails; **never skip to 100%**.
- [ ] Kill-switch tested and one click away.
- [ ] Post-launch: schedule the flag cleanup (a 100%-for-months flag is debt).
