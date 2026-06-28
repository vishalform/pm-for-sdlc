# Problem 1-Pager → PRD  ·  <feature name>

> The 1-pager is the highest-leverage artifact — everything downstream inherits its
> clarity. AI scaffolds the commodity sections; the **problem framing, the why, and the
> success bar stay human.** Keep it minimal: a PRD is alignment, not documentation.

## 1-Pager (write this first; do not proceed without a measurable success bar)

- **Problem (as a testable hypothesis):** <who, in what situation, struggles to do what — and the evidence>
- **Why now:** <the trigger; if you can't state it, you're not ready>
- **Evidence:** <links to interviews/funnels/tickets — corroborated, not a single anecdote>
- **Target audience / segment:** <behavioral, not demographic>
- **Measurable success:** <one primary metric + exact definition + the pre-committed bar>
- **Counter-metrics / guardrails:** <what must NOT regress, and by how much>
- **Scope — in:** <the core that solves the problem>
- **Non-goals (defer, with reasons):** <closes debates before they start>

## PRD (expand only after the 1-pager is agreed)

- **Solution + why over alternatives:** <the chosen approach and what you rejected, briefly>
- **Core flows:** <happy path AND the recovery/error/empty states — the happy path is the minority of real usage>
- **Requirements:** <vertical user stories; acceptance criteria are the contract>
- **Instrumentation:** <events/properties to add — part of "done", enforced in QA>
- **Risks + dependencies:** <owner + mitigation + critical-path note for each>
- **Rollout:** <flag, ramp stages, rollback trigger defined cold, monitoring owner>

## Self-check before sharing
- [ ] Problem stated before any solution; success metric is measurable and pre-committed.
- [ ] Non-happy states specified (recovery, error, empty).
- [ ] Non-goals written with reasons.
- [ ] Every requirement traces to the problem (no orphan features).
- [ ] No fabricated requirement, number, or quote — claims link to evidence.
