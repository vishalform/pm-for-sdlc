# Task Catalog — the 34 SDLC clusters (222 tasks)

The authoritative per-cluster index. Each cluster folds atomic tasks (`T-###` invariant,
`O-DOMAIN-###` industry edge case) that share a procedure. Stamp = `leverage · blast ·
cadence`. For full per-task fields use `scripts/select_task.py --cluster SDLC-XX` (reads
the vendored CSV). Procedures + loops live in the phase playbooks; sharp claims in
`reasoning-heuristics.md`; the autonomy call in `automatability-and-blast.md`.

> 5 tasks are intrinsically `autonomous`, 185 `copilot`, 32 `human-led` — the shape of
> the thesis: a small autonomous handful, a large copilot middle, a defended human-led core.

## I. Discovery (SDLC-01–07)

**SDLC-01 · Customer Interviews & Qualitative Synthesis** — T-001,T-002,T-003,T-134,T-130 · human-led→copilot · low (med advisory) · weekly–quarterly
Elicit a concrete past-behavior story; one-page snapshot per interview before memory decays; cluster to themes by corroboration count. JTBD = four forces + switch moment. Tools: Zoom/Gong/Grain, Dovetail, Notion, Miro. Pitfalls: leading the witness, recency bias, fabricated themes.

**SDLC-02 · Feedback & Voice-of-Customer Mining** — T-005,T-006,T-009,T-145,T-152,O-PLG-009,O-CON-007 · copilot (sentiment≈autonomous) · low · weekly–monthly
Dedupe inbound against known themes; rank by volume×severity×account-value; flag net-new signal; five-whys a recurring complaint. Tools: Productboard, Enterpret, Zendesk, AppFollow, G2. Pitfalls: every request treated as new, NPS-score fixation over comments.

**SDLC-03 · Opportunity, Persona & Journey Shaping** — T-004,T-019,T-022,T-020,T-021 · copilot · low–med · monthly–quarterly
Opportunity tree (every solution traces to a need); one behavioral persona per evidence cluster; journey = quant where × qual why; research plan maps each unknown to the cheapest decisive method. Tools: Miro/FigJam, Dovetail, User Interviews. Pitfalls: persona zoo, pretty map with no data.

**SDLC-04 · Funnel & Drop-off Analysis** — T-011,T-015,T-010,O-FIN-001,O-FIN-007,O-MKT-003 · copilot (funnel≈autonomous) · low (med regulated) · weekly–ad-hoc
Ordered steps + window + segment; read the **largest absolute drop**; open paths from the drop step; pull replays for the why. `scripts/funnel.py`. Tools: Amplitude, Mixpanel, Heap, Hex. Pitfalls: chasing % over absolute loss, stopping at where without why.

**SDLC-05 · Retention, Cohort, Activation & Churn** — T-012,T-013,T-014,T-023,T-024,O-CON-001,O-PLG-001,O-MKT-007,O-MKT-013,O-CON-009,O-PLG-007,O-MKT-010 · copilot (curve≈autonomous) · low–med · weekly–monthly
Plot the curve, find flattening vs benchmark; aha = widest did-vs-didn't spread at real adoption; behavioral cohorts; churn = stated + behavioral, voluntary vs involuntary. `scripts/retention.py`. Pitfalls: self-selection as causation, wrong usage interval.

**SDLC-06 · Sizing, Surveys, Benchmarking & WTP** — T-016,T-017,T-018,T-025,T-027,O-PLG-011 · copilot · low–med · monthly–quarterly
Size as a **range** with explicit assumptions + sensitivity; unbiased survey wording, read distributions not means; WTP haircut feeds an in-market test; align benchmark definitions. `scripts/market_sizing.py`. Pitfalls: false precision, stated WTP as final.

**SDLC-07 · Competitive, Technical & Vendor Scouting** — T-007,T-008,T-150,T-026,T-119,T-135,O-FIN-013,O-B2B-011,O-PLG-004 · copilot (changelog autonomous) · low · weekly–quarterly
Teardown the customer problem behind a feature; diff changelogs (material vs noise); sandbox-test vendors (lock-in + data ownership); translate regulation to dated product work. Tools: Visualping, Postman, Vanta. Pitfalls: feature mimicry, trusting vendor marketing.

## II. Definition (SDLC-08–15)

**SDLC-08 · Spec Spine: Problem, PRD, Stories, Scope & Prototype** — T-028,T-029,T-030,T-034,T-035,T-036,T-044,T-047 · copilot · med · sprint
Problem 1-pager (hypothesis+evidence+measurable success) → PRD → vertical stories with AC → edge/empty/recovery states → non-goals + risk register → prototype. Tools: Notion, Jira/Linear, Figma, v0. Pitfalls: solution-jumping, happy-path-only, the unread doc.

**SDLC-09 · Metrics, Instrumentation, Eval Rubric & Data Governance** — T-031,T-032,T-033,T-046,T-123,T-124,T-125,O-MKT-014,O-FIN-006,O-PLG-003,O-B2B-002 · copilot (eval rubric human-led) · med · sprint–monthly
One primary metric (exact def + window + counter-metrics); tracking plan as a CI contract; guardrail trade-off bounds; for AI features **the eval rubric is the new PRD** (PM owns it); semantic layer + data-team sign-off. Tools: Amplitude, Avo, dbt, Braintrust. Pitfalls: vanity metric, delegating the rubric.

**SDLC-10 · Experiment Design** — T-037,T-038,T-138,O-FIN-002,O-CON-002 · copilot (sample-size autonomous) · med · sprint
Falsifiable hypothesis; one primary metric + guardrails; variants + randomization unit; **pre-state ship/kill thresholds + min runtime and lock them**; power the test. `scripts/experiment_calc.py power`. Pitfalls: vague hypothesis, no pre-set criteria, underpowered start.

**SDLC-11 · API & Platform Capability Specs** — T-039,T-043,T-048,T-116,O-MKT-008,O-B2B-012 · copilot · med · sprint–ad-hoc
Design for the consumer's job; error semantics + rate limits + versioning are the contract; RFC with rejected alternatives; least-privilege role-action matrix; DX review (time-to-first-call). Tools: OpenAPI/Swagger, Stoplight, Postman. Pitfalls: consumer-blind design, over-permissive defaults.

**SDLC-12 · Reliability, Rollout Planning & Change-Impact** — T-040,T-117,T-118,T-121,O-FIN-009 · copilot (deprecation human-led) · med–high · sprint–quarterly
Staged ramp (1/5/25/100%) + per-stage guardrails + cold rollback trigger + kill-switch; SLI/SLO + error budget; trace every consumer of a schema change; deprecations need migration before cutoff. Tools: LaunchDarkly, Statsig, Datadog, dbt. Pitfalls: no rollback trigger, surprise deprecation.

**SDLC-13 · Pricing & Packaging** — T-041,T-042,O-PLG-012,O-PLG-010,O-B2B-004 · copilot (final call human/finance) · med · quarterly–ad-hoc
Value-metric + segments → candidate tiers; revenue + migration model + in-market validation; good/better/best gating (protect free value, never gate baseline security); PLG self-serve meter/proration/dunning. Tools: Stripe, Metronome. Pitfalls: cost-plus pricing, bill shock, gating must-haves.

**SDLC-14 · Activation, Onboarding & Habit Design** — T-106,T-110,T-113,T-147,O-MKT-011,O-B2B-010,O-PLG-002,O-PLG-013,O-CON-012,O-FIN-011,O-PLG-008,O-CON-004,O-B2B-006,O-PLG-005,O-CON-006 · copilot · med · sprint–monthly
Fix the worst-drop step (remove friction, don't add features); activation milestones to the aha, instrumented; habit metric tied to retention; at-risk/PQL/PQA leading signals, backtested. Tools: Amplitude, FullStory, Statsig, Pocus, Plotline. Pitfalls: adding features, lagging churn signals.

**SDLC-15 · GTM, Launch Planning & Cross-Team Coordination** — T-045,T-142,T-148,O-MKT-005 · copilot (eng estimate human-led) · med · sprint–ad-hoc
Launch tier + positioning + one key message + enablement; cross-team dependency map + critical path; eng owns the estimate (range + assumptions); marketplace supply seeding to liquidity. Tools: Notion, Jira, Aha, Miro. Pitfalls: message = feature list, PM-only point estimate.

## III. Delivery (SDLC-16–21)

**SDLC-16 · Backlog, Sprint & Request Triage** — T-049,T-050,T-051,T-066,T-068,O-B2B-003 · copilot · low–med · weekly–sprint
Sweep backlog → ready candidates (comment, never auto-close); complete tickets (AC+links+instrumentation); capacity-aware sprint set + goal; field requests → problem + account value. **never_auto_mutate.** Tools: Jira, Linear, Productboard, Salesforce. Pitfalls: auto-closing, context-free tickets, over-commitment.

**SDLC-17 · Quality Gates: Bug Triage, QA & Acceptance** — T-052,T-053,T-061,T-054,T-064,O-FIN-010 · copilot (regulated human-led) · low–high · daily–sprint
Triage by severity×reach (collapse duplicates); reliable repro (env + non-trigger conditions); QA edge/error/empty + verify analytics fires; accept only vs written AC; diff live events vs the tracking plan. Tools: Jira, Sentry, FullStory, Amplitude debugger. Pitfalls: happy-path QA, rubber-stamping missing instrumentation.

**SDLC-18 · Launch Readiness, Beta & Flag Ops** — T-055,T-056,T-063,T-133,T-143 · human-led (flag enable high-blast) · med–high · sprint–monthly
Readiness checklist (acceptance, instrumentation, rollback+monitoring, docs, open risks); cross-functional go/no-go; enable the flag at the planned stage (kill-switch one click away); representative beta as a gate; audit stale flags. Tools: LaunchDarkly, Statsig, PagerDuty. Pitfalls: shipping without rollback, skipping ramp to 100%.

**SDLC-19 · Release Comms & Enablement** — T-057,T-062,T-129,T-151,O-B2B-001,O-B2B-013 · copilot · low–med · sprint–ad-hoc
Benefit-led release notes (breaking changes loud); help doc + FAQ (screenshots, failure modes); field enablement (objections, demo); enterprise questionnaire from a vetted library + trust center. Tools: Notion, Zendesk, Scribe, Responsive, Vanta. Pitfalls: implementation-speak, claiming controls you lack.

**SDLC-20 · Incident Response, Rollback & Escalation** — T-059,T-060,T-067,T-131,O-FIN-004 · human-led · med–high · event-driven
Confirm scope+severity+impact; open a channel, send status updates; **reversible mitigation first** (rollback > risky hotfix); unblock/escalate fast; SAR disposition is a legal obligation with a deadline. Tools: PagerDuty, Datadog, Statuspage, LaunchDarkly. Pitfalls: silence until resolved, risky hotfix under stress, missed SAR.

**SDLC-21 · Delivery Comms, Scope Cuts & Critique** — T-058,T-065,T-127,T-144,O-B2B-014 · copilot (cut+critique human-led) · low–high · weekly–ad-hoc
Async status (outcomes not activity, risks + asks); scope cut protects the core (**defer not delete**); critique vs problem + non-happy states; custom-vs-platform prices perpetual maintenance. Tools: Slack, Notion, Loom, Figma, Salesforce. Pitfalls: activity reporting, silent core cut, bikeshedding.

## IV. Measurement (SDLC-22–30)

**SDLC-22 · Experiment Readout & Analysis** — T-069,T-078,T-079,T-086,T-137,O-FIN-005,O-CON-014 · copilot (SRM autonomous) · med · sprint–event
Run the **SRM check first** (deterministic stop-and-fix); read primary lift + CI vs pre-stated criteria; quantify guardrail regressions → net impact; a wide CI = underpowered; segments pre-registered + multiple-comparison flagged. `scripts/experiment_calc.py srm`. Pitfalls: peeking, HARKing a subgroup, null read as no-effect.

**SDLC-23 · Metric RCA & Diagnostics** — T-070,T-076,T-104,T-120,T-081,T-140,O-MKT-001,O-CON-010,O-FIN-003,O-PLG-014 · copilot · med–high · event-driven
Confirm the move is real (not instrumentation); scope the smallest segment; split numerator/denominator; overlay release + campaign timestamps; reconcile tool discrepancies definitionally; ledger ties out to the cent. Tools: Amplitude, Datadog, dbt, Hex. Pitfalls: correlation as cause, missing a tracking regression.

**SDLC-24 · Dashboards, KPIs & Reporting Cadence** — T-072,T-073,T-077,T-087,T-139,O-MKT-002,O-B2B-008 · copilot (KPI refresh autonomous) · low · weekly–quarterly
Dashboards serve decisions (verify definitions); KPI refresh is deterministic (out-of-range = flag, not overwrite); weekly review leads with movers + a why; cohort maturity caveats. Tools: Amplitude, Looker, dbt+cron. Pitfalls: vanity clutter, deltas without context.

**SDLC-25 · Alerts, Annotations & Rollout/Perf Monitoring** — T-071,T-083,T-080,O-FIN-014 · copilot (annotation autonomous) · med · ad-hoc–event
Alert sensitivity from baseline variance (backtest to avoid fatigue); auto-annotate releases at ship time; rollout health treatment vs control (hold beats hope); AML recall = regulatory floor, FP load fits review. Tools: Datadog, Amplitude, Grafana. Pitfalls: over-sensitive alerts, advancing despite warnings.

**SDLC-26 · Launch Impact & Adoption Measurement** — T-074,T-075,T-084,T-146,O-FIN-012,O-MKT-009,O-CON-013 · copilot (adoption≈autonomous) · low · weekly–monthly
Adoption = reach × frequency among the eligible (trend > day-one); pre/post with seasonality controls + causal caveats; conversion lift + downstream cannibalization; adoption funnel (discovery vs trial vs habit). **holdout_or_control.** Pitfalls: raw events not users, asserting the launch caused it.

**SDLC-27 · Growth Loops, Attribution & Monetization** — T-105,T-108,T-109,T-136,O-CON-005,O-CON-008,O-PLG-006 · copilot · low–med · monthly–quarterly
Retention-weighted channel attribution (state blind spots); k-factor + acceptance + cycle time; free→paid funnel + conversion-predicting usage; in-market elasticity → revenue-max with churn/refund guardrails. Tools: Amplitude, Hex, Stripe, Statsig. Pitfalls: volume over quality, last-touch myopia.

**SDLC-28 · Post-Launch Retention & Engagement** — T-111,T-112,T-114,O-CON-003,O-CON-011 · copilot · low–med · monthly
Resurrection trigger quality > volume (check re-churn); usage-vs-retention with dose-response + self-selection control; campaign audit vs holdout + CTR floor + downstream lift (not opens); streak-recovery softens the cliff. **holdout_or_control.** Pitfalls: correlation as cause, crediting spammy nudges.

**SDLC-29 · Data Quality, SQL & Production Evals** — T-085,T-122,T-126,T-088,O-MKT-006 · copilot (volume scan≈autonomous) · med · weekly–ad-hoc
Scan event volumes + null-rate changes vs deploys (a quiet critical event is an emergency); SQL reconciled to a trusted total with explicit dedup/nulls; backfill QA vs known points; for AI products **failing evals are the roadmap**. Tools: Amplitude, dbt tests, Hex, Braintrust. Pitfalls: only headline metrics, wrong grain, staging-only testing.

**SDLC-30 · Retrospectives & Launch Recaps** — T-082,T-128,T-141 · copilot (retros human-led) · low · sprint–ad-hoc
Outcomes vs intent; blameless on people, hard on process; root cause + owned actions; launch recap shows adoption + impact vs goal on one page, owns the misses. Tools: Notion, Confluence, Miro. Pitfalls: blame-y retro, symptom-level fixes, ownerless actions.

## V. Strategy & Operations (SDLC-31–34)

**SDLC-31 · Prioritization & Backlog Strategy** — T-089,T-096,T-097,T-107,T-115,T-149 · copilot (tech-debt+sunset human-led) · med · monthly–quarterly
Score impact/effort/confidence honestly with explicit opportunity cost; anonymous cross-functional workshop; public reasoned won't-do list; pay tech debt blocking upcoming work; sunset needs a migration story. `scripts/prioritize.py`. Pitfalls: gaming RICE, confidence as optimism.

**SDLC-32 · Roadmap, OKRs & Capacity Planning** — T-090,T-091,T-098,T-100,T-102 · copilot (OKRs human-led) · med · quarterly
Outcome-themed roadmap anchored on OKRs (direction committed, dates hedged); 2–3 objectives + measurable controllable KRs; capacity with maintenance/on-call/buffer; flag orphan work + uncovered OKRs. Tools: Productboard, Aha, Lattice. Pitfalls: dated feature lists, KRs that are tasks, 100% allocation.

**SDLC-33 · Strategy, Vision & Business Case** — T-092,T-093,T-099,T-101,O-FIN-008,O-MKT-004,O-MKT-012,O-B2B-009 · human-led (business case copilot) · med · quarterly–ad-hoc
Name the unique insight + where-to-play + why-it-wins (AI as critic only); one-page repeatable vision; business case with attackable assumptions + **sensitivity range**; win-loss product vs sales/price, weighted by deal size. Tools: Notion, Gong, Salesforce. Pitfalls: template-filling, single-point ROI.

**SDLC-34 · Managing Up & Across** — T-094,T-095,T-103,T-132,O-B2B-005,O-B2B-007 · human-led (drafting copilot) · med–high · monthly–ad-hoc
Reframe an ask as a trade-off (not yes/no), log it; exec/board update = signal + one ask; QBR outcomes vs OKRs, own the misses; decision log captures the why; DPA/account commitments escalate to Legal/Security. Tools: Slack, Notion, Productboard, CLM. Pitfalls: flat yes/no, activity dump, solo commitments.
