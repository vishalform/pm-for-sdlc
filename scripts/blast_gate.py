#!/usr/bin/env python3
"""blast_gate.py — turn a PM task's automatability read into an execution verdict.

This makes the Atlas "Automation Frontier" decision tree executable. Two questions
route any PM task:
  Q1  Is the output checkable against ground truth?   no -> can only draft.
  Q2  Is money / production / legal / a relationship at stake (blast)?  the more
      irreversible, the more a human owns the call.

Verdict = one MODE + a set of required CONTROLS + human-readable REASONS.

Modes (least -> most human involvement):
  run_unattended      a machine runs it with no human in the per-run loop (read-only feed).
  draft_then_confirm  the machine drafts; a human owns the decision before it takes effect.
  human_led           a human performs the task / presses the button; the machine only preps.

Controls (the safety envelope):
  human_confirm           explicit human sign-off before the action takes effect.
  legal_signoff           legal/compliance owns the wording or the disposition (never delegated).
  reconcile_to_source     a money figure must tie out to the ledger / source of truth.
  staged_rollout_rollback ramp behind a flag with a cold-defined rollback trigger + kill-switch.
  never_auto_mutate       surface candidates only; never silently mutate the backlog/system.
  ground_with_citations   every claim links to its source; never fabricate quotes/figures.
  holdout_or_control      a causal claim needs a holdout/control, not a pre/post correlation.
  human_owns_contact      a human owns the customer/stakeholder contact and the framing.

Axes:
  leverage   autonomous | copilot | human-led   (the task's intrinsic automatability)
  blast      low | med | high | unknown          (operational irreversibility)
  checkable  yes | no                            (derived from leverage unless given)
  stake      none | money | production | legal | relationship   (what the blast is)

Resolution for --id: reads ai_leverage + blast_radius from the task CSV. An UNKNOWN
blast never authorizes an unattended run — pass --blast to assert one.

Usage:
  python blast_gate.py --id T-077                       # north-star KPI refresh
  python blast_gate.py --id T-056                       # enable a feature flag
  python blast_gate.py --id O-FIN-004 --stake legal     # SAR disposition
  python blast_gate.py --leverage autonomous --blast low --checkable yes
  python blast_gate.py --leverage copilot --blast high --stake money --domain fintech
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # noqa: E402

LEVERAGE = {"autonomous", "copilot", "human-led"}
BLAST = {"low", "med", "high"}
CHECKABLE = {"yes", "no"}
STAKE = {"none", "money", "production", "legal", "relationship"}
DOMAIN = {"fintech", "marketplace", "b2b-enterprise", "plg", "consumer"}

_NORM = {"": "none", "-": "none", "n/a": "none", "human": "human-led", "true": "yes",
         "false": "no", "prod": "production", "compliance": "legal", "regulatory": "legal",
         "customer": "relationship", "b2b": "b2b-enterprise", "enterprise": "b2b-enterprise"}

# Clusters whose copilot drafts are grounded in source material (transcripts, tickets,
# competitor pages) -> a fabrication risk -> require citations even when drafting.
_GROUNDED_CLUSTERS = {"SDLC-01", "SDLC-02", "SDLC-03", "SDLC-07", "SDLC-19", "SDLC-33"}
# Clusters that make causal claims -> require a holdout/control, not pre/post correlation.
_CAUSAL_CLUSTERS = {"SDLC-22", "SDLC-26", "SDLC-27", "SDLC-28"}
# Backlog/system mutation -> surface candidates, never silently mutate.
_MUTATION_CLUSTERS = {"SDLC-16"}

# Per-id stake hints: high-blast edge-case tasks carry a specific stake even when the
# caller doesn't pass --stake, so `--id O-FIN-004` alone still attaches legal_signoff.
STAKE_HINTS = {
    "O-FIN-003": "money",        # ledger discrepancy — every cent ties out
    "O-FIN-004": "legal",        # SAR disposition — filing deadline
    "O-FIN-010": "legal",        # regulated disclosure copy
    "O-FIN-006": "legal",        # compliance audit trail
    "O-FIN-014": "legal",        # AML thresholds
    "O-B2B-005": "relationship", # DPA / contract clause
    "O-B2B-007": "relationship", # account roadmap commitment
    "O-B2B-014": "relationship", # custom vs platform contractual call
}
# Blast/leverage order for the "override lowers a known id" warning.
_BLAST_ORDER = {"low": 0, "med": 1, "high": 2, "unknown": -1}
_LEV_ORDER = {"autonomous": 0, "copilot": 1, "human-led": 2}


def _norm(value: str, allowed: set, axis: str) -> str:
    v = (value or "").strip().lower()
    v = _NORM.get(v, v)
    if v not in allowed:
        raise ValueError(f"invalid {axis}={value!r}; expected one of {sorted(allowed)}")
    return v


def _norm_blast(value: str) -> str:
    v = (value or "").strip().lower()
    v = _NORM.get(v, v)
    if v in BLAST:
        return v
    if v in ("unknown", "none", ""):
        return "unknown"
    raise ValueError(f"invalid blast={value!r}; expected low|med|high|unknown")


def _safe_blast(value: str):
    """Like _norm_blast but returns None on invalid input (never raises) for the
    override-warning comparison; verdict() then raises the clean error itself."""
    try:
        return _norm_blast(value)
    except ValueError:
        return None


def _bump_blast(value: str) -> str:
    order = ["low", "med", "high"]
    if value not in order:
        return "med" if value == "unknown" else value
    return order[min(order.index(value) + 1, len(order) - 1)]


def verdict(leverage, blast, checkable=None, stake=None, clusters_tags=None) -> dict:
    """Apply the Automation Frontier rules. The most-restrictive outcome wins."""
    leverage = _norm(leverage, LEVERAGE, "leverage")
    blast = _norm_blast(blast)
    stake = _norm(stake, STAKE, "stake") if stake else "none"
    if checkable:
        checkable = _norm(checkable, CHECKABLE, "checkable")
    else:
        # Derive: the autonomous handful is exactly the ground-truth-checkable work
        # (refresh, diff, scan, SRM). Everything else is treated as needs-a-human.
        checkable = "yes" if leverage == "autonomous" else "no"
    tags = set(clusters_tags or [])

    reasons, controls = [], set()

    # 1) Base mode from the build-order axis.
    if leverage == "human-led":
        mode = "human_led"
        reasons.append("leverage=human-led: a human performs the task; the machine only preps context.")
    elif leverage == "autonomous":
        mode = "run_unattended"
        reasons.append("leverage=autonomous: candidate for an unattended read-only run.")
    else:
        mode = "draft_then_confirm"
        reasons.append("leverage=copilot: the machine drafts; a human owns the decision.")

    # 2) Q1 — the key inversion: un-checkable output never runs unattended.
    if mode == "run_unattended" and checkable == "no":
        mode = "draft_then_confirm"
        reasons.append("checkable=no: output is not verifiable against ground truth -> draft for human review (the key inversion).")

    # 3) Q2 — irreversibility. High blast: a human presses the button.
    if blast == "high":
        if mode == "run_unattended":
            mode = "draft_then_confirm"
        controls.add("human_confirm")
        reasons.append("blast=high: money/production/legal/relationship at stake -> human confirm is mandatory even if drafting is automatable.")
    elif blast == "med" and mode == "run_unattended":
        # The copilot middle: a med-blast task drafts; it does not run unattended.
        mode = "draft_then_confirm"
        reasons.append("blast=med: some blast -> draft_then_confirm, not unattended.")

    # 3b) Unknown blast must never bless an unattended run.
    if blast == "unknown" and mode == "run_unattended":
        mode = "draft_then_confirm"
        controls.add("human_confirm")
        reasons.append("blast=unknown: pass --blast to authorize an unattended run; defaulting to draft_then_confirm.")

    # 4) Stake-specific controls (and the human-led escalations). Any non-none stake
    #    downgrades an unattended verdict — money/prod/legal/relationship is never
    #    "run it with no human in the loop" (enforced again by the final guard).
    if stake == "legal":
        controls.add("legal_signoff")
        if mode == "run_unattended":
            mode = "draft_then_confirm"
        if blast in ("med", "high"):
            mode = "human_led"
        reasons.append("stake=legal: legal/compliance owns the wording or disposition (SAR, DPA, regulated copy) — not delegable.")
    elif stake == "money":
        controls.add("reconcile_to_source")
        if mode == "run_unattended":
            mode = "draft_then_confirm"
        reasons.append("stake=money: the figure must reconcile to the ledger/source of truth before it is trusted.")
    elif stake == "production":
        controls.add("staged_rollout_rollback")
        if mode == "run_unattended":
            mode = "draft_then_confirm"
        reasons.append("stake=production: ramp behind a flag with a cold-defined rollback trigger + kill-switch.")
    elif stake == "relationship":
        controls.add("human_owns_contact")
        if mode == "run_unattended":
            mode = "draft_then_confirm"
        if blast == "high":
            mode = "human_led"
        reasons.append("stake=relationship: a human owns the customer/stakeholder contact and the framing.")

    # 5) Cluster-derived guardrails (apply regardless of mode).
    if tags & _MUTATION_CLUSTERS:
        controls.add("never_auto_mutate")
        reasons.append("backlog/system mutation: surface candidates only — never silently auto-close, reassign, or mutate.")
    if tags & _GROUNDED_CLUSTERS:
        controls.add("ground_with_citations")
        reasons.append("grounded draft: every claim must link to its source; never fabricate a quote, capability, or figure.")
    if tags & _CAUSAL_CLUSTERS:
        controls.add("holdout_or_control")
        reasons.append("causal claim: attribute lift with a holdout/control, not a pre/post correlation.")

    # 6) Final guard: you can only run unattended what you can check, at low blast,
    #    with NOTHING (money/prod/legal/relationship) at stake.
    if mode == "run_unattended" and not (checkable == "yes" and blast == "low" and stake == "none"):
        mode = "draft_then_confirm"
        reasons.append("run_unattended requires checkable=yes AND blast=low AND stake=none; downgrading to draft_then_confirm.")
    if mode == "run_unattended":
        reasons.append("NB: run_unattended assumes the check is a TRUSTED ground-truth comparison (a fixed definition / known total), not a self-report.")

    return {
        "mode": mode,
        "controls": sorted(controls),
        "reasons": reasons,
        "axes": {"leverage": leverage, "blast": blast, "checkable": checkable, "stake": stake},
    }


def apply_domain(blast, stake, domain):
    """Industry overlay — only ever TIGHTENS (Part VI edge cases). Returns (blast, stake, notes)."""
    domain = _norm(domain, DOMAIN, "domain")
    notes = []
    unset = stake in (None, "", "none")  # bug fix: caller passes None, not the string "none"
    if domain == "fintech":
        if unset:
            stake = "legal"
        notes.append("fintech: KYC/AML/disclosure work carries a regulator; default the stake to legal and confirm the legal reading.")
    elif domain == "b2b-enterprise":
        if unset:
            stake = "relationship"
        notes.append("b2b-enterprise: security questionnaires/DPAs/account commitments are contractual; escalate Legal/Security, never commit solo.")
    elif domain == "marketplace":
        notes.append("marketplace: model BOTH sides; a one-sided read (supply OR demand only) is a mis-diagnosis; gate scale on the liquidity threshold.")
    elif domain == "plg":
        notes.append("plg: activation = first technical success (deploy/call/query), not a UI step; the billing/upgrade flow must be fully self-serve.")
    elif domain == "consumer":
        notes.append("consumer: treat the notification channel as scarce; over-messaging accelerates uninstalls (guardrail can veto a CTR win).")
    return blast, stake, notes


def _resolve_by_id(task_id, csv_path, clusters):
    wanted = (task_id or "").strip().upper()
    for row in _common.load_csv(_common.resolve_csv(csv_path, _common.TASK_CSV_NAME)):
        if (row.get("id") or "").strip().upper() == wanted:
            cl = _common.cluster_for_task(wanted, clusters)
            meta = {"id": row.get("id"), "name": row.get("name"), "phase": row.get("phase"),
                    "cluster": (cl or {}).get("cluster_id"), "cadence": row.get("cadence"),
                    "stake_hint": STAKE_HINTS.get(wanted)}
            axes = {"leverage": row.get("ai_leverage", ""), "blast": row.get("blast_radius", "")}
            return axes, meta, ([(cl or {}).get("cluster_id")] if cl else [])
    raise SystemExit(f"task id {task_id!r} not found in the task CSV")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--id", help="task id (e.g. T-077, O-FIN-004); reads leverage+blast from the CSV")
    p.add_argument("--csv", help="path to pm_microtask_database.csv (override)")
    p.add_argument("--cluster-csv", dest="cluster_csv", help="path to sdlc_clusters.csv (override)")
    p.add_argument("--leverage", help="autonomous|copilot|human-led")
    p.add_argument("--blast", help="low|med|high (omit = unknown; unknown never authorizes unattended)")
    p.add_argument("--checkable", help="yes|no (default: derived from leverage)")
    p.add_argument("--stake", help="none|money|production|legal|relationship")
    p.add_argument("--domain", help="fintech|marketplace|b2b-enterprise|plg|consumer (overlay; only tightens)")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    clusters = _common.load_clusters(args.cluster_csv)
    meta, tags = {}, []
    stake = args.stake
    override_warn = []
    if args.id:
        axes, meta, tags = _resolve_by_id(args.id, args.csv, clusters)
        leverage = args.leverage or axes["leverage"]
        blast = args.blast or axes["blast"] or "unknown"
        stake = args.stake or meta.get("stake_hint")  # derive stake from a known high-blast id
        # Warn if an explicit flag LOWERS a known id's blast/leverage (a quiet downgrade).
        if args.blast and _BLAST_ORDER.get(_safe_blast(args.blast) or "x", -1) < _BLAST_ORDER.get((axes["blast"] or "unknown").lower(), -1):
            override_warn.append(f"--blast {args.blast} OVERRIDES the catalog blast={axes['blast']} for {args.id} (a downgrade — confirm this is intentional).")
        if args.leverage and _LEV_ORDER.get(args.leverage.lower(), 9) < _LEV_ORDER.get((axes["leverage"] or "").lower(), 9):
            override_warn.append(f"--leverage {args.leverage} OVERRIDES the catalog leverage={axes['leverage']} for {args.id} (more autonomous than the catalog — confirm).")
    else:
        if not args.leverage:
            p.error("without --id you must pass --leverage (and ideally --blast)")
        leverage = args.leverage
        blast = args.blast or "unknown"

    domain_notes = []
    if args.domain:
        try:
            blast, stake, domain_notes = apply_domain(blast, stake, args.domain)
        except ValueError as exc:
            p.error(str(exc))

    try:
        out = verdict(leverage, blast, args.checkable, stake, tags)
    except ValueError as exc:
        p.error(str(exc))
        return 2

    if override_warn:
        # An explicit flag that LOWERS a known catalog id below its stamped risk must not
        # be allowed to reach run_unattended on the operator's word alone.
        if out["mode"] == "run_unattended":
            out["mode"] = "draft_then_confirm"
            out["controls"] = sorted(set(out["controls"]) | {"human_confirm"})
            override_warn = override_warn + ["refusing to run unattended on an override of a known catalog id -> draft_then_confirm + human_confirm."]
        out["reasons"] = override_warn + out["reasons"]
        out["override_warning"] = override_warn
    if meta:
        out["task"] = meta
    if domain_notes:
        out["domain_notes"] = domain_notes

    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        if meta:
            print(f"task:     {meta.get('id')}  {meta.get('name')}")
            print(f"          cluster={meta.get('cluster')}  phase={meta.get('phase')}  cadence={meta.get('cadence')}")
        a = out["axes"]
        print(f"axes:     leverage={a['leverage']} blast={a['blast']} checkable={a['checkable']} stake={a['stake']}"
              + (f" domain={args.domain}" if args.domain else ""))
        print(f"MODE:     {out['mode']}")
        print(f"controls: {', '.join(out['controls']) if out['controls'] else '(none)'}")
        print("why:")
        for r in out["reasons"]:
            print(f"  - {r}")
        for n in domain_notes:
            print(f"  + overlay: {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
