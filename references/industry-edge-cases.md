# Industry Edge Cases (the `O-` tasks, by domain)

The 70 `O-DOMAIN-###` tasks are not separate clusters — each is a *specialization* of an
invariant `T-` task, folded into its parent cluster as a scenario row. This file groups
them by domain so you can apply the right overlay. Pass `--domain` to `blast_gate.py` to
tighten the autonomy call; the overlay only ever *tightens*, never loosens.

## Fintech (`O-FIN-*`) — a regulator is always in the room

The defining twist: work that looks like ordinary analysis carries **legal/compliance
obligations with filing deadlines**. Default `stake=legal`; confirm the legal reading.

- **KYC/onboarding drop-off (O-FIN-001):** split by vendor *failure reason code*; reattempt-to-success beats raw pass rate; recoverable ≠ fraud. Track to **funded** account, not just "passed" (O-FIN-012) — pass rate hides post-verification abandonment.
- **Risk-based step-up (O-FIN-002):** step up, don't reject; escalate verification depth only where risk actually is; A/B the routing.
- **Ledger discrepancy (O-FIN-003):** money mismatch — timing/fees/FX explain most; **every cent ties out** (audit). `--stake money` → `reconcile_to_source`. `blast=high`.
- **SAR disposition (O-FIN-004):** an AML alert is a legal obligation with a **filing deadline**; build a defensible evidence pack; **compliance decides, not product**. `--stake legal` → `human_led` + `legal_signoff`.
- **Compliance audit trail (O-FIN-006):** log the decision *rationale* with retention + immutability for a regulator.
- **Interchange/fee economics (O-FIN-008):** model interchange categories + regulatory caps, not flat fees.
- **AML thresholds (O-FIN-014):** recall on true typologies is the **regulatory floor**; false-positive load must fit review capacity; compliance approves.
- **Regulated disclosure copy (O-FIN-010):** word-for-word vs legally-approved text; compliance signs, not product. `blast=high`.

## Marketplace (`O-MKT-*`) — always model BOTH sides

The defining twist: a one-sided read is a **mis-diagnosis**. Supply and demand are coupled
through liquidity; gate scale on the liquidity threshold.

- **Liquidity drop (O-MKT-001):** is the match-rate fall supply- or demand-constrained? Never assume — check both sides.
- **Supply/demand balance (O-MKT-002):** track both sides *and the ratio* — flying a plane on two engines.
- **Match rate / time-to-match (O-MKT-003):** search→match→transaction + time-to-match by segment vs the liquidity threshold.
- **Take-rate change (O-MKT-004):** model both sides; raise rake only past liquidity; **disintermediation is the hidden cost**.
- **Supply seeding / cold-start (O-MKT-005):** seed the harder side, manually broker early matches, gate scale on liquidity.
- **Whale concentration (O-MKT-007):** top-N GMV share + churn risk; concentration = fragility.
- **Liquidity threshold (O-MKT-014):** the match-rate level (~65%) where retention holds; gates expansion + rake.
- **CAC by side (O-MKT-012):** spend follows the *constrained* side; rebalance as it shifts.

## B2B / Enterprise (`O-B2B-*`) — procurement and contracts gate the deal

The defining twist: security/compliance posture and **contractual commitments** gate
revenue. Default `stake=relationship`; escalate Legal/Security; never commit solo.

- **Security questionnaire (O-B2B-001):** reuse a vetted answer library mapped to controls; SME sign-off; **never claim controls you lack**.
- **Control evidence map (O-B2B-002):** organize by control domain with named owners + freshness, not per-deal scramble.
- **Deal-linked requests (O-B2B-003):** weight by ARR + logo; flag *implied commitments*; one deal ≠ the roadmap.
- **Enterprise security gating (O-B2B-004):** gate SSO/SCIM/audit/RBAC to the enterprise tier; **never gate baseline security** (table stakes).
- **PQA self-serve→sales handoff (O-B2B-006/010):** account-level intent signal (not time); don't kill self-serve.
- **SOC2 I-vs-II gap (O-B2B-011):** audit-attestation readiness gates deals; mind the observation-period timeline.
- **Admin/governance for IT (O-B2B-012):** the buyer is the IT admin; SCIM/audit/policy/residency are first-class.
- **DPA/contract clause (O-B2B-005) & account roadmap commitment (O-B2B-007):** `blast=high`, `human_led` — escalate Legal/Security; label committed vs directional; an unmet promise is a liability.
- **Enterprise win-loss (O-B2B-009):** recurring security-gate losses justify compliance investment; weight by ACV.

## PLG / DevTools (`O-PLG-*`) — the product (and the docs) sell themselves

The defining twist: **activation = first *technical* success** (deploy/call/query), not a
UI step; the billing/upgrade flow must be fully self-serve.

- **Dev activation (O-PLG-001/003):** activation is the first technical success; 5-step technical funnel with props (signup_source/plan/role).
- **Time-to-first-value in the quickstart (O-PLG-002):** docs/SDK/sample data drive sub-5-minute first value.
- **Docs as product (O-PLG-004):** docs *are* onboarding; runnable snippets; docs drop-off = activation drop-off.
- **PQL (O-PLG-005) & WAD habit (O-PLG-008):** user-level intent; weekly active developer cadence (not consumer DAU thinking).
- **Free-to-paid funnel (O-PLG-006):** convert the committed minority; the devtool conversion band is ~5–10%, not SaaS.
- **SDK empty-state / sample-data pre-loading (O-PLG-007/013):** pre-loaded workspace beats blank; A/B the lift.
- **Self-serve billing (O-PLG-010) & usage meter (O-PLG-012):** no sales touch; entitlement must match what's billed; alerts/caps prevent bill shock.
- **Devtool activation benchmark (O-PLG-011):** use the 25–40% band; >50% means the bar is too low.
- **API errors → activation (O-PLG-014):** first-call errors are activation killers; weight by funnel position.
- **GitHub/community signal (O-PLG-009):** tag bug/feature/docs by technical severity; an in-channel reply matters to dev trust.

## Consumer (`O-CON-*`) — attention and the notification channel are scarce

The defining twist: the messaging channel is a finite budget; **over-messaging accelerates
uninstalls**, and a guardrail can veto a CTR win.

- **D1/D7 cliff (O-CON-001):** focus session-zero; a later push can't fix the curve retroactively.
- **Retention loop ≠ campaign (O-CON-002):** if turning the push off collapses returns, it's a notification budget, not a loop.
- **Push CTR vs spam floor (O-CON-003):** below ~10% CTR it's spam — fix targeting before sending more.
- **Consumer habit (O-CON-004) & social-graph virality (O-CON-008):** streaks/Lx-7; retention jumps past a friend-count threshold (e.g. 3+).
- **In-app vs off-app shift (O-CON-005):** off-app reach is structurally decaying (AI inbox filtering); shift investment in-app.
- **Lapsed-vs-active cadence (O-CON-009) & opt-out/uninstall RCA (O-CON-010):** lapsed users tolerate less messaging; ~46% disable after 2–5 msgs/week.
- **Streak-recovery (O-CON-011):** a forgiving recovery (freeze) softens the cliff — but keep the stakes.
- **Value-first session-zero (O-CON-012):** deliver value before the signup/permission ask.
- **Feed/content depth (O-CON-013):** dwell/scroll/completion predict habit better than session counts.
- **Notification A/B (O-CON-014):** optimize the downstream action; an uninstall guardrail can veto a CTR win.
- **App rating drivers (O-CON-007):** correlate 1★/5★ drivers by app version; rating drives acquisition + ranking.
