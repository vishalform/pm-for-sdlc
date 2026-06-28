# Automatability Decision Record · <task>

> The canonical record for "how autonomously do we run this PM task?" Fill it from
> `scripts/blast_gate.py` — do not eyeball the call. The more irreversible the
> consequence, the more a human owns it.

## Task
- **Task / id:** <T-### or O-DOMAIN-### or a plain description>
- **Cluster / phase:** <SDLC-XX / phase>

## Axes (the gate inputs)
- **leverage:** <autonomous | copilot | human-led>
- **blast:** <low | med | high | unknown>  — what's at stake: <money | production | legal | relationship | none>
- **checkable against ground truth?** <yes | no>
- **domain overlay (if any):** <fintech | marketplace | b2b-enterprise | plg | consumer>

## Verdict (from `blast_gate.py`)
- **MODE:** <run_unattended | draft_then_confirm | human_led>
- **Controls required:** <human_confirm | legal_signoff | reconcile_to_source | staged_rollout_rollback | never_auto_mutate | ground_with_citations | holdout_or_control>
- **Reasons:** <paste the gate's why>

## Self-check (the inversions that must hold)
- [ ] If output is NOT checkable → mode is NOT `run_unattended`.
- [ ] If blast is high or unknown → a human confirms (mode is not `run_unattended`).
- [ ] If money/legal/production at stake → the matching control is present.
- [ ] If it mutates the backlog/system → `never_auto_mutate`.
- [ ] A read-only, low-blast, ground-truth-checkable task is the ONLY thing that runs unattended.
