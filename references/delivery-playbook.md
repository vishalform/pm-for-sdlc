# Delivery Playbook (SDLC-16–21)

**Goal of the phase:** move groomed work through quality gates and a launch-readiness
decision into production — safely — and hand the shipped change to Measurement. This is
the phase with the **highest blast**: enabling a flag, an incident call, and a scope cut
are where money/prod/relationship live. The gate is strictest here.

## The loop

```
backlog/sprint/triage (16) ─→ QA + acceptance (17) ─→ go/no-go (18) ─┬─ no-go → rework (16)
                                                                     └─ go → ship/flag + release comms (18/19) ─→ Measurement
                                                       prod break → incident + rollback (20) → rework (16)
                              status / scope cuts / critique (21) runs alongside
```

## Which cluster for which question

| The question | Cluster |
|---|---|
| "Groom the backlog / write tickets / plan the sprint / triage requests" | SDLC-16 |
| "Triage this bug / reproduce it / QA the build / acceptance-review the story" | SDLC-17 |
| "Are we ready to ship? enable the flag? run the beta?" | SDLC-18 |
| "Write the release notes / help doc / enablement / security questionnaire" | SDLC-19 |
| "Production is degraded — what do we do?" | SDLC-20 |
| "Status update / cut scope / critique the design / custom-vs-platform" | SDLC-21 |

## Stopping rules & hard gates

- **One unchecked critical readiness item = no-go** (SDLC-18). Ship only when monitoring *and* rollback exist. The go/no-go call carries accountability — it's human-led.
- **Enabling a flag is human-led and irreversible-feeling** (SDLC-18). Follow the staged ramp (1/5/25/100%), watch guardrails before advancing, keep the kill-switch one click away. Never skip straight to 100%.
- **Incident: reversible mitigation first** (SDLC-20). Rollback beats a risky hotfix under pressure; don't let perfect diagnosis delay mitigation. Communicate early even without full answers.
- **Accept only against the written acceptance criteria** (SDLC-17), and trust nothing until you see the event payload — instrumentation is part of "done."
- **Scope cut: protect the core, defer don't delete** (SDLC-21). Confirm the cut still solves the problem; communicate the why to prevent re-litigation.
- **Backlog: surface candidates, never silently mutate** (SDLC-16) — no auto-close, no silent reassignment. The PM still owns the backlog.

## The gate in Delivery

This phase is the clearest demonstration of the blast-radius gate.

- **Autonomous:** event-diff vs the tracking plan, changelog diff for release notes, readiness-checklist *status assembly*. (Checkable, read-only.)
- **Copilot (draft → confirm):** grooming candidates, ticket pre-fill, sprint sets, bug severity/routing from logs, repro steps, criterion-by-criterion pass/fail drafts, release notes, help docs, enablement, questionnaire answers (from a vetted library), incident option ranking + holding replies, status updates, problem-anchored critique checklists.
- **Human-led (a human presses the button):** the go/no-go decision, **enabling/advancing a flag** (`blast=high`), the **incident decision + external comms** (`blast=high`), regulated disclosure copy (legal signs, not product), the scope cut, and any custom-vs-platform contractual call.

Run `blast_gate.py --id T-056` (enable flag) or `--id T-060` (incident comms) → `human_led` + `human_confirm`. `--id O-FIN-004 --stake legal` (SAR) → `human_led` + `legal_signoff`. SDLC-16 tasks carry `never_auto_mutate`.

## Common cross-cluster pitfalls

- Shipping without monitoring/rollback, or overriding a red readiness flag under date pressure.
- Happy-path-only QA; rubber-stamping acceptance while analytics silently doesn't fire.
- Staying silent during an incident until "resolved"; choosing a risky hotfix over a safe rollback.
- Auto-closing stale issues / silent backlog mutation that erodes trust.
- Implementation-speak release notes that bury a breaking change; claiming a security control you don't have.

## Handoff to Measurement

The shipped change (with its flag, instrumentation, and annotation) flows into Measurement: adoption read (SDLC-26), the dashboard (SDLC-24), and — if it was an experiment — the readout (SDLC-22). Annotate the release at ship time so later RCA has the timestamp.
