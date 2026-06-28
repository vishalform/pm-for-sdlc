# Strategy & Operations Playbook (SDLC-31–34)

**Goal of the phase:** decide *what to do and why*, sequence it, commit to outcomes, and
manage the humans around the work — then loop back to Discovery. This is the most
**human-led** phase: the differentiating insight, OKR accountability, and contractual
commitments cannot be delegated. AI is a drafter and a critic here, never the author of
the bet.

## The loop

```
strategy insight + vision (33) ─→ OKRs (32) ─→ roadmap (32) ─→ prioritization (31) ─→ alignment check (32)
                                                                          │
                                          orphan work / uncovered OKR ←───┘
                                          aligned → execute + manage up/across (34)
```

Prioritization starts **from strategy down**, not from the backlog up: the framework
sequences validated work; it does not discover the bet.

## Which cluster for which question

| The question | Cluster |
|---|---|
| "What's the strategy / vision / business case / win-loss read?" | SDLC-33 |
| "Set OKRs / build the quarterly roadmap / allocate capacity" | SDLC-32 |
| "Prioritize the backlog / RICE / won't-do / tech-debt / sunset" | SDLC-31 → `prioritize.py` |
| "Exec/board update / QBR / stakeholder ask / decision log / contract clause" | SDLC-34 |

## Stopping rules & hard gates

- **The differentiating insight is human-led** (SDLC-33). Use AI to analyze and to red-team the memo, never to *generate* the insight. A strategy that any competitor's AI would also produce is not a strategy.
- **A vision must be repeatable or it fails** — if the team can't say it back, it doesn't guide decisions. Compress ruthlessly.
- **A framework sequences validated work, it does not validate it** (SDLC-31). Honest low-confidence beats false precision; tie confidence to evidence, not optimism. Always answer "what are we **not** doing instead?"
- **Roadmap by outcomes; commit to direction, hedge on dates** (SDLC-32). Mark non-commitments. Every roadmap item should ladder to a KR; orphan work is a candidate cut.
- **OKR accountability cannot be delegated** (SDLC-32) — KRs are outcomes the team can influence, not tasks; fewer is better.
- **External/contractual commitments are obligations, not wishes** (SDLC-34) — escalate Legal/Security, never negotiate solo, commit only to what will ship. Label committed vs directional.

## Deterministic helpers

- `prioritize.py --data backlog.csv --capacity <N>` — RICE ranking that flags 100%-confidence rows and names the explicit opportunity cost (what drops below the line).

## The gate in Strategy

- **Autonomous:** essentially nothing — strategy is judgment, not a checkable read.
- **Copilot (draft → confirm):** RICE scoring with evidence-tied confidence, the workshop board, the won't-do list, debt-to-drag mapping, the OKR-anchored roadmap scaffold, candidate objectives/KRs, the business-case model with attackable assumptions + sensitivity, win-loss clustering, exec/QBR deck drafts, decision-log entries, trade-off framings.
- **Human-led:** the **differentiating insight and conviction** (SDLC-33), **OKR accountability** and sequencing (SDLC-32), the tech-debt/sunset allocation call (SDLC-31), the **exec room and the framing of bad news** (SDLC-34), and any **DPA/account commitment** (`--domain b2b-enterprise` → `stake=relationship`; high blast → `human_led`, escalate Legal/Security).

`prioritize.py` deliberately refuses to *decide* — it ranks and surfaces the opportunity cost, leaving the politics and the allocation to the human.

## Common cross-cluster pitfalls

- Template-filling or generic AI strategy with no unique insight; a vision that's just buzzwords or too long to remember.
- Gaming RICE inputs / treating confidence as optimism; arguing criteria live so one function dominates (use anonymous cross-functional scoring).
- Date-precise feature-list roadmaps that over-commit the quarter; KRs that are really tasks (sandbagged or moonshots); allocating 100% capacity with no buffer/debt slice.
- A flat "yes" (scope creep) or flat "no" (relationship damage) to a stakeholder; an activity dump that surprises leadership with bad news; agreeing to a clause solo.

## The loop back to Discovery

Strategy sets the outcomes that the next Discovery round investigates and the next
Definition round specs. The Atlas is a **loop, not a pipeline**: today's measured result
and strategic bet become tomorrow's discovery questions.
