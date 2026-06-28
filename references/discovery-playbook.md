# Discovery Playbook (SDLC-01–07)

**Goal of the phase:** turn raw signal (interviews, feedback, behavior) into a validated
*opportunity* — a need worth solving, with evidence — and hand it to Definition. Most of
this is `copilot`: the machine slices/clusters/drafts; the human owns the read, the
weighting, and customer contact.

## The loop

```
interviews (01) + feedback (02) ─┐
funnel (04) + retention (05) ─────┼─→ opportunity/persona/journey (03) ─→ competitive context (07) ─→ Definition
sizing/WTP (06) ──────────────────┘
```

Qualitative and quantitative signal **converge** into opportunity shaping. Don't shape an
opportunity from one source: a funnel says *where*, an interview says *why*, a survey
*bounds* it. Cross-corroborate before you commit.

## Which cluster for which question

| The question | Cluster |
|---|---|
| "Talk to users / synthesize what they said" | SDLC-01 |
| "What is the inbound/support/review signal telling us?" | SDLC-02 |
| "Frame the opportunity / build a persona / map the journey" | SDLC-03 |
| "Where do users drop in the funnel?" | SDLC-04 → `funnel.py` |
| "Do users stick? what's the aha? why do they churn?" | SDLC-05 → `retention.py` |
| "How big is this? what's the WTP? is X% good?" | SDLC-06 → `market_sizing.py` |
| "What's the competitor/vendor/regulation picture?" | SDLC-07 |

## Stopping rules

- **Interview synthesis: stop at saturation** — ~the point where new interviews stop producing new themes (commonly ~5–8 in a segment). Don't over-interview a settled pattern.
- **A theme is real only with multiple independent corroborations.** A single vivid quote is a hypothesis, not a theme. Don't force a theme to hit a number.
- **A retention/cohort gap is a hypothesis, not proof.** Before promoting a driver, check dose-response and self-selection (`retention.py aha` flags low-adoption spreads).
- **Funnel finds where, not why.** Stop the funnel at the largest *absolute* drop; switch to path analysis + replays for the why. Don't ship a fix off the funnel alone.

## Deterministic helpers

- `funnel.py --steps …` — conversion + the **largest absolute drop** (it will tell you when the biggest % drop is a *different, smaller* step you should NOT chase).
- `retention.py curve …` — flattening point / leaky-bucket detection vs a benchmark.
- `retention.py aha --data …` — the empirical aha (widest did-vs-didn't spread at ≥adoption-floor), flagging self-selection traps.
- `market_sizing.py --factor …` — a low/base/high **range** with the driving assumption named.

## The gate in Discovery

Almost everything here is **low blast and read-only**, so the autonomous/copilot line is generous:

- **Autonomous (read-only feed):** funnel build + largest-drop, retention curve/flattening, review/NPS sentiment trend, interview transcription/timestamps. (`blast_gate.py` → `run_unattended` for these checkable, low-blast reads.)
- **Copilot (draft → confirm):** interview snapshots (grounded, cited), theme clusters, personas, journey overlays, sizing models, vendor/regulation maps. The human validates nothing-is-invented and owns the weighting.
- **Human-led:** the live interview itself, recruiting the right people, the strategic response to a competitor, and legal interpretation of a regulation (fintech: `--domain fintech` defaults the stake to legal).

**Grounding guardrail (SDLC-01/02/03/07):** every synthesized claim links to its source. `blast_gate.py` attaches `ground_with_citations` — never let auto-summaries fabricate a quote, a competitor capability, or a benchmark figure.

## Common cross-cluster pitfalls

- Optimizing for whoever complains loudest (volume without segment/account-value weighting).
- A "persona zoo" built on demographic fiction instead of behavior + evidence.
- Treating stated survey intent or WTP as real behavior (haircut it; it feeds an in-market test, never the final price).
- Feature-for-feature competitor mimicry that copies the pixels, not the customer problem.

## Handoff to Definition

You're ready to hand off when you have: a stated **target outcome**, an **opportunity that traces to a corroborated need**, the **where + why** of the current friction, and a **defensible size range**. That becomes the input to the problem 1-pager (SDLC-08).
