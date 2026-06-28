#!/usr/bin/env python3
"""select_task.py — map a free-text PM request to candidate SDLC task ids + cluster.

Keyword-scores a query against the classic task library (name, description,
reasoning_model, tools, pitfalls, steps) AND applies a small curated concept prior so
paraphrases route correctly — "prod is down, roll it back" -> incident response
(SDLC-20), not a generic match; "biggest drop in the signup funnel" -> funnel
analysis (SDLC-04); "should we automate the weekly KPI email" -> the KPI-refresh
autonomous row. Returns the top matches with each task's leverage/blast read so an id
can be handed straight to blast_gate.py. No fabricated data — every row is from the CSV.

Usage:
  python select_task.py "the activation funnel is leaking, where is the biggest drop"
  python select_task.py "exec wants to know why signups fell yesterday" --top 5
  python select_task.py "write a PRD for the new export feature"
  python select_task.py --cluster SDLC-20            # list a cluster's folded tasks
  python select_task.py "should I automate the KPI refresh" --json

Filters: --phase, --cluster, --leverage, --blast. --top N (default 8).
A weak top score (< --floor) prints the escape-hatch (compose, don't force-fit).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # noqa: E402

# A hit in the title counts more than a hit in a pitfall list.
FIELD_WEIGHTS = {
    "name": 6.0, "description": 3.0, "reasoning_model": 2.5, "archetype": 1.5,
    "tools_in_practice": 1.5, "common_pitfalls": 1.5, "ai_opportunity": 1.0,
    "general_steps": 1.0, "why_specific": 1.0, "trigger": 1.0, "why_pm_does_it": 0.8,
}

# Curated concept prior: (trigger phrases/tokens) -> (cluster boosts).
# Multi-word entries match as substrings of the query; single words as tokens.
# This fixes PM paraphrases that pure keyword scoring mis-routes.
CONCEPT_PRIOR = [
    (("incident", "outage", "prod is down", "production down", "site is down", "rollback",
      "roll it back", "roll back", "hotfix", "sev1", "sev 1", "p0", "pager", "war room",
      "escalation", "escalate", "500s", "500 errors", "throwing 500", "throwing errors",
      "on-call", "on call", "paged", "page the", "error rate", "errors spiking",
      "payments failed", "payments are failing", "checkout failing", "checkout is down",
      "degraded", "is down right now", "broke in production"),
     {"SDLC-20": 9}),
    (("suspicious transaction", "suspicious activity", "suspicious activity report",
      "file a sar", "sar alert", "aml alert", "money laundering", "flagged transaction"),
     {"SDLC-20": 8}),
    (("churn", "retention", "cohort", "aha moment", "aha event", "stickiness", "leaky bucket",
      "resurrect", "win-back", "winback", "dormant"),
     {"SDLC-05": 8, "SDLC-28": 4}),
    (("funnel", "drop-off", "dropoff", "drop off", "conversion drop", "biggest drop",
      "largest drop", "step conversion", "where users drop"),
     {"SDLC-04": 9}),
    (("prioritize", "prioritization", "rice", "backlog ranking", "what to build next",
      "sequence the backlog", "opportunity cost", "score the backlog"),
     {"SDLC-31": 9}),
    (("roadmap", "okr", "okrs", "key result", "capacity planning", "quarterly plan"),
     {"SDLC-32": 8}),
    (("pricing", "packaging", "willingness to pay", "wtp", "price point", "tiers", "paywall gating",
      "what should we charge", "what to charge", "how should we price", "how much to charge"),
     {"SDLC-13": 8, "SDLC-06": 3}),
    (("prd", "product requirements", "one-pager", "1-pager", "user stories", "acceptance criteria",
      "spec the feature", "write a spec", "scope and non-goals", "non-goals"),
     {"SDLC-08": 10}),
    (("experiment design", "a/b test", "ab test", "sample size", "power calculation",
      "pre-register", "ship criteria", "randomization unit", "mde"),
     {"SDLC-10": 9}),
    (("read out", "readout", "experiment result", "ship or kill", "stat sig", "srm",
      "sample ratio mismatch", "guardrail regression", "interpret the test", "did it win",
      "win or kill", "should we kill it", "did the test win", "ship it or kill it"),
     {"SDLC-22": 9}),
    (("root cause", "rca", "metric dropped", "metric fell", "why did the metric", "diagnose the drop",
      "spike in errors", "anomaly", "ledger discrepancy", "reconcile"),
     {"SDLC-23": 9}),
    (("kpi", "dashboard", "weekly review", "scorecard", "north star", "reporting cadence",
      "refresh the metric"),
     {"SDLC-24": 8}),
    (("alert", "annotation", "monitor the rollout", "perf regression", "threshold"),
     {"SDLC-25": 7}),
    (("interview", "discovery call", "jtbd", "jobs to be done", "user research synthesis",
      "snapshot", "customer story"),
     {"SDLC-01": 8}),
    (("feedback", "voice of customer", "nps", "support tickets", "app store review",
      "feature requests", "five whys"),
     {"SDLC-02": 8}),
    (("persona", "journey map", "opportunity tree", "opportunity solution tree", "research plan"),
     {"SDLC-03": 8}),
    (("market sizing", "tam", "sam", "som", "survey design", "benchmark", "is 20% good",
      "how big is the market", "how large is the market", "market size", "size the market",
      "addressable market"),
     {"SDLC-06": 8}),
    (("competitor", "competitive", "teardown", "changelog", "vendor", "build vs buy", "regulation",
      "soc2 gap", "docs as product"),
     {"SDLC-07": 8}),
    (("instrumentation", "tracking plan", "success metric", "guardrail metric", "eval rubric",
      "semantic layer", "data governance"),
     {"SDLC-09": 8}),
    (("api spec", "rfc", "entitlement", "rbac", "developer experience", "time-to-first-call",
      "platform capability"),
     {"SDLC-11": 7}),
    (("slo", "sli", "error budget", "deprecation", "migration plan", "schema change", "rollout plan",
      "change impact"),
     {"SDLC-12": 8}),
    (("onboarding", "activation", "habit", "time to value", "ttfv", "at-risk", "pql", "pqa",
      "empty state", "session zero"),
     {"SDLC-14": 8}),
    (("gtm", "launch plan", "positioning", "enablement", "cross-team", "eng estimate", "go to market"),
     {"SDLC-15": 7}),
    (("backlog grooming", "sprint planning", "triage", "delivery ticket", "request triage",
      "deal-linked request"),
     {"SDLC-16": 8}),
    (("bug triage", "qa", "acceptance review", "reproduce", "repro", "severity", "instrumentation qa"),
     {"SDLC-17": 8}),
    (("go/no-go", "go no go", "launch readiness", "enable the flag", "feature flag", "beta cohort",
      "flag cleanup"),
     {"SDLC-18": 9}),
    (("release notes", "changelog", "help doc", "enablement brief", "security questionnaire",
      "trust center", "internal faq"),
     {"SDLC-19": 8}),
    (("status update", "scope cut", "descope", "design critique", "talking points",
      "custom vs platform"),
     {"SDLC-21": 7}),
    (("adoption", "launch impact", "pre/post", "pre post", "feature adoption", "funded rate",
      "sell-through", "utilization"),
     {"SDLC-26": 8}),
    (("attribution", "growth loop", "virality", "k-factor", "kfactor", "monetization",
      "elasticity", "free to paid"),
     {"SDLC-27": 8}),
    (("dose-response", "engagement campaign", "campaign audit", "push notification", "streak",
      "messaging cadence"),
     {"SDLC-28": 7}),
    (("data quality", "sql query", "backfill", "quiet event", "production eval", "prod eval",
      "eval suite", "disintermediation"),
     {"SDLC-29": 8}),
    (("retro", "retrospective", "launch recap", "post-mortem", "postmortem", "post mortem"),
     {"SDLC-30": 8}),
    (("tech debt", "tech-debt", "sunset", "deprecate a feature", "won't-do", "wont do list",
      "growth experiment backlog"),
     {"SDLC-31": 6}),
    (("strategy", "vision", "business case", "roi", "win-loss", "win loss", "where to play",
      "differentiating insight", "take-rate", "interchange"),
     {"SDLC-33": 8}),
    (("managing up", "exec update", "board update", "qbr", "stakeholder request", "decision log",
      "dpa", "contract clause", "account commitment"),
     {"SDLC-34": 8}),
]

# Id-level prior for canonical, high-signal concepts where a coarse cluster boost is not
# enough to beat a generic keyword (e.g. "feature" appears in dozens of task names). These
# lift the ONE right task above its clustermates.
ID_PRIOR = [
    (("prd", "product requirements"), {"T-029": 14}),
    (("one-pager", "1-pager", "problem statement", "problem 1 pager"), {"T-028": 12}),
    (("user stories", "acceptance criteria"), {"T-030": 12}),
    (("sample size", "power calculation", "how long to run", "mde"), {"T-038": 14}),
    (("srm", "sample ratio mismatch"), {"T-137": 14}),
    (("largest drop", "biggest drop", "largest drop-off"), {"T-011": 10}),
    (("rollback", "roll it back", "roll back", "hotfix"), {"T-067": 12}),
    (("prod is down", "production is down", "production down", "site is down", "outage",
      "incident", "500s", "throwing 500", "throwing errors", "payments failed",
      "payments are failing", "checkout is down", "checkout failing", "page the on-call",
      "paged for", "broke in production", "is down right now", "sev1", "sev 1"),
     {"T-060": 11, "T-067": 6}),
    (("north star", "north-star", "kpi refresh", "refresh the kpi", "weekly kpi"), {"T-077": 12}),
    (("rice", "score the backlog", "prioritize the backlog"), {"T-089": 12}),
    (("retention curve", "aha", "leaky bucket"), {"T-012": 8, "T-013": 8}),
    (("market sizing", "tam", "sam", "som", "how big is the market", "market size", "size the market"), {"T-016": 12}),
    (("did it win", "win or kill", "ship it or kill it", "should we kill it"), {"T-069": 12}),
    (("suspicious transaction", "suspicious activity", "file a sar", "sar alert", "aml alert"), {"O-FIN-004": 13}),
    (("win-loss", "win loss"), {"T-099": 12}),
    (("decision log",), {"T-132": 12}),
    (("go/no-go", "go no go", "launch readiness"), {"T-055": 12}),
    (("enable the flag", "enable a flag", "turn on the flag"), {"T-056": 12}),
]


def _concept_bonus(query_phrase: str, query_tokens: list) -> tuple:
    qt = set(query_tokens)

    def hit(key: str) -> bool:
        return (key in query_phrase) if " " in key else (key in qt)

    cluster_bonus: dict = {}
    for triggers, clusters in CONCEPT_PRIOR:
        if any(hit(t) for t in triggers):
            for c, w in clusters.items():
                cluster_bonus[c] = cluster_bonus.get(c, 0) + w
    id_bonus: dict = {}
    for triggers, ids in ID_PRIOR:
        if any(hit(t) for t in triggers):
            for i, w in ids.items():
                id_bonus[i.upper()] = id_bonus.get(i.upper(), 0) + w
    return cluster_bonus, id_bonus


def _score_row(row: dict, query_tokens: list, query_phrase: str) -> float:
    score = 0.0
    qset = set(query_tokens)
    for field, weight in FIELD_WEIGHTS.items():
        text = row.get(field) or ""
        if not text:
            continue
        toks = _common.tokenize(text)
        if not toks:
            continue
        hits = sum(1 for t in toks if t in qset)
        if hits:
            score += weight * min(hits, 5) * 0.4 + weight
        if query_phrase and query_phrase in text.lower():
            score += weight * 1.5
    return score


def _passes_filters(row: dict, args, cluster_of) -> bool:
    if args.phase and args.phase.lower() not in (row.get("phase") or "").lower():
        return False
    if args.leverage and (row.get("ai_leverage") or "").lower() != args.leverage.lower():
        return False
    if args.blast and (row.get("blast_radius") or "").lower() != args.blast.lower():
        return False
    if args.cluster:
        c = cluster_of(row.get("id"))
        if not c or c.get("cluster_id", "").upper() != args.cluster.strip().upper():
            return False
    return True


def _axes(row: dict, cluster: dict | None) -> str:
    return (
        f"leverage={row.get('ai_leverage','?')} · blast={row.get('blast_radius','?')} · "
        f"cadence={row.get('cadence','?')}"
        + (f" · cluster={cluster.get('cluster_id')}" if cluster else "")
    )


def _list_cluster(cluster_id: str, args) -> int:
    clusters = _common.load_clusters(args.cluster_csv)
    key = cluster_id.strip().upper()
    if key not in clusters:
        raise SystemExit(f"cluster {cluster_id!r} not found (expected SDLC-01 .. SDLC-34)")
    cl = clusters[key]
    folds = [f.strip().upper() for f in (cl.get("fold_ids") or "").split(";") if f.strip()]
    rows = {(_r.get("id") or "").strip().upper(): _r
            for _r in _common.load_csv(_common.resolve_csv(args.csv, _common.TASK_CSV_NAME))}
    if args.json:
        out = {"cluster_id": cl.get("cluster_id"), "name": cl.get("name"), "phase": cl.get("phase"),
               "leverage": cl.get("leverage"), "blast": cl.get("blast"), "cadence": cl.get("cadence"),
               "mental_model": cl.get("mental_model"),
               "tasks": [{"id": t, "name": rows.get(t, {}).get("name", "(not in csv)"),
                          "leverage": rows.get(t, {}).get("ai_leverage", ""),
                          "blast": rows.get(t, {}).get("blast_radius", "")} for t in folds]}
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    print(f"{cl.get('cluster_id')}  {cl.get('name')}  [{cl.get('phase')}]")
    print(f"stamp: {cl.get('leverage')} · blast {cl.get('blast')} · {cl.get('cadence')}")
    print(f"model: {cl.get('mental_model')}\n")
    for t in folds:
        r = rows.get(t, {})
        print(f"  {t:<10} {r.get('name','(not in csv)')}")
        if r:
            print(f"             leverage={r.get('ai_leverage','?')}  blast={r.get('blast_radius','?')}")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("query", nargs="*", help="free-text description of the PM work")
    p.add_argument("--csv", help="path to pm_microtask_database.csv (override)")
    p.add_argument("--cluster-csv", dest="cluster_csv", help="path to sdlc_clusters.csv (override)")
    p.add_argument("--cluster", help="SDLC-XX: filter to / list a cluster's folded tasks")
    p.add_argument("--phase", help="Discovery|Definition|Delivery|Measurement|Strategy/Ops")
    p.add_argument("--leverage", help="autonomous|copilot|human-led")
    p.add_argument("--blast", help="low|med|high")
    p.add_argument("--top", type=int, default=8)
    p.add_argument("--floor", type=float, default=10.0,
                   help="weak-match floor; below it, print the escape-hatch (heuristic; scores unnormalized)")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    # --cluster with no query => list the cluster.
    if args.cluster and not args.query:
        return _list_cluster(args.cluster, args)
    if not args.query:
        p.error("provide a query, or use --cluster SDLC-XX to list a cluster")

    query_phrase = " ".join(args.query).strip().lower()
    query_tokens = _common.tokenize(query_phrase)
    if not query_tokens:
        p.error("query has no searchable terms after tokenization")

    rows = _common.load_csv(_common.resolve_csv(args.csv, _common.TASK_CSV_NAME))
    clusters = _common.load_clusters(args.cluster_csv)
    cluster_of = lambda tid: _common.cluster_for_task(tid, clusters)  # noqa: E731
    cluster_bonus, id_bonus = _concept_bonus(query_phrase, query_tokens)

    scored = []
    for row in rows:
        if not _passes_filters(row, args, cluster_of):
            continue
        s = _score_row(row, query_tokens, query_phrase)
        cl = cluster_of(row.get("id"))
        if cl:
            s += cluster_bonus.get(cl.get("cluster_id", "").upper(), 0)
        s += id_bonus.get((row.get("id") or "").strip().upper(), 0)
        if s > 0:
            scored.append((s, row, cl))
    scored.sort(key=lambda x: (-x[0], x[1].get("id", "")))

    results = []
    for s, row, cl in scored[: args.top]:
        results.append({
            "id": row.get("id"), "name": row.get("name"), "phase": row.get("phase"),
            "cluster": (cl or {}).get("cluster_id"), "leverage": row.get("ai_leverage"),
            "blast": row.get("blast_radius"), "cadence": row.get("cadence"),
            "axes": _axes(row, cl), "score": round(s, 2),
        })

    top_score = results[0]["score"] if results else 0.0
    weak = top_score < args.floor

    if args.json:
        print(json.dumps({"query": query_phrase, "weak_match": weak, "floor": args.floor,
                          "results": results}, indent=2, ensure_ascii=False))
        return 0

    if not results:
        print("no candidate tasks matched; broaden the query or drop a filter")
        return 0
    print(f"query: {query_phrase!r}  ->  top {len(results)} candidates\n")
    for r in results:
        print(f"[{r['score']:>5}] {r['id']:<9} {r['name']}")
        print(f"         phase={r['phase']}  {r['axes']}")
    if weak:
        print(f"\nWEAK MATCH (top score {top_score} < floor {args.floor}): likely out-of-catalog.")
        print("Use the compose / escape-hatch flow (SKILL.md): nearest cluster + the blast gate, or ask the human.")
    else:
        print("\nnext: pass an id (or its leverage+blast) to blast_gate.py for the execution verdict.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
