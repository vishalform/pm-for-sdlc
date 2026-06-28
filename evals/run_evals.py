#!/usr/bin/env python3
"""run_evals.py — self-test the pm-for-sdlc skill (a real regression guard).

Auto-verifies, against the REAL scripts:
  - routing_scenarios  free-text -> expected candidate ids / cluster (+ weak-match floor).
  - gate_scenarios     blast_gate read (by --id or explicit axes) -> expected MODE /
                       controls. Includes NEGATIVE guards that MUST catch an unsafe-combo
                       regression (autonomous+high+money, unknown blast, un-checkable,
                       copilot+high+production) if the gate is ever reverted.
  - stats_scenarios    shells the deterministic scripts; checks exit codes + JSON fields
                       (incl. the funnel largest-absolute-drop and the SRM stop-and-fix).
trigger_scenarios are printed for manual / subagent A/B (triggering needs the model).

Exit non-zero if any auto-verified assertion fails -> usable as a CI gate.

Usage:
  python evals/run_evals.py
  python evals/run_evals.py --verbose
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.normpath(os.path.join(HERE, "..", "scripts"))
FIXTURES = os.path.join(HERE, "fixtures")


def _run(script: str, args: list, want_json: bool):
    cmd = [sys.executable, os.path.join(SCRIPTS, script)] + args + (["--json"] if want_json else [])
    return subprocess.run(cmd, capture_output=True, text=True)


def _run_json(script: str, args: list) -> dict:
    proc = _run(script, args, True)
    if not proc.stdout.strip():
        raise RuntimeError(f"{script} produced no stdout (rc={proc.returncode}): {proc.stderr.strip()}")
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"{script} did not emit JSON. stderr: {proc.stderr.strip()}\nstdout: {proc.stdout[:400]}")


def _dotted_get(data, path: str):
    """Resolve 'a.0.b' against nested dicts/lists; return a sentinel if missing."""
    cur = data
    for part in path.split("."):
        if isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except (ValueError, IndexError):
                return KeyError
        elif isinstance(cur, dict):
            if part not in cur:
                return KeyError
            cur = cur[part]
        else:
            return KeyError
    return cur


# ---------- gate ----------
def _gate_args(sc: dict) -> list:
    args = []
    if "task_id" in sc:
        args += ["--id", sc["task_id"]]
    if "axes" in sc:
        a = sc["axes"]
        for flag, key in (("--leverage", "leverage"), ("--checkable", "checkable"), ("--stake", "stake")):
            if a.get(key) is not None:
                args += [flag, a[key]]
        if a.get("blast") is not None:  # null = omit -> unknown (the negative-guard path)
            args += ["--blast", a["blast"]]
    if sc.get("stake"):
        args += ["--stake", sc["stake"]]
    if sc.get("domain"):
        args += ["--domain", sc["domain"]]
    return args


def check_gate(sc: dict, verbose: bool):
    out = _run_json("blast_gate.py", _gate_args(sc))
    fails = []
    if "expect_mode" in sc and out["mode"] != sc["expect_mode"]:
        fails.append(f"mode={out['mode']} expected {sc['expect_mode']}")
    if "expect_mode_not" in sc and out["mode"] == sc["expect_mode_not"]:
        fails.append(f"mode={out['mode']} must NOT equal {sc['expect_mode_not']}")
    controls = set(out["controls"])
    for c in sc.get("expect_controls_include", []):
        if c not in controls:
            fails.append(f"missing control {c}")
    for c in sc.get("expect_controls_exclude", []):
        if c in controls:
            fails.append(f"unexpected control {c}")
    if verbose:
        print(f"    -> mode={out['mode']} controls={out['controls']} axes={out['axes']}")
    return (not fails, fails)


# ---------- routing ----------
def check_route(sc: dict, default_top: int, verbose: bool):
    top = sc.get("top", default_top)
    out = _run_json("select_task.py", [sc["prompt"], "--top", str(top)])
    ids = [r["id"] for r in out["results"]]
    clusters = [r.get("cluster") or "" for r in out["results"]]
    fails = []
    if "expect_weak_match" in sc and out.get("weak_match") != sc["expect_weak_match"]:
        fails.append(f"weak_match={out.get('weak_match')} expected {sc['expect_weak_match']}")
    wanted = sc.get("expect_task_ids_any", [])
    if wanted and not any(w in ids for w in wanted):
        fails.append(f"none of {wanted} in top-{top} {ids}")
    cc = sc.get("expect_cluster_contains")
    if cc and not any(cc.lower() in c.lower() for c in clusters):
        fails.append(f"no cluster contains {cc!r} in {clusters}")
    tc = sc.get("expect_top_cluster")
    if tc and (not clusters or (clusters[0] or "").upper() != tc.upper()):
        fails.append(f"top cluster={clusters[0] if clusters else None} expected {tc} (dangerous mis-route)")
    if verbose:
        print(f"    -> top ids={ids} clusters={clusters} weak={out.get('weak_match')}")
    return (not fails, fails)


# ---------- stats ----------
def check_stat(sc: dict, verbose: bool):
    parts = [p.replace("FIXTURES", FIXTURES) for p in sc["cmd"]]
    script, rest = parts[0], parts[1:]
    want_json = "expect_json" in sc
    proc = _run(script, rest, want_json)
    fails = []
    if "expect_exit" in sc and proc.returncode != sc["expect_exit"]:
        fails.append(f"exit={proc.returncode} expected {sc['expect_exit']} (stderr: {proc.stderr.strip()[:160]})")
    if want_json:
        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError:
            data = {}
            fails.append("no JSON output")
        for k, v in sc["expect_json"].items():
            got = _dotted_get(data, k)
            if got is KeyError:
                fails.append(f"missing json path {k}")
            elif got != v:
                fails.append(f"{k}={got!r} expected {v!r}")
    if verbose:
        print(f"    -> exit={proc.returncode}")
    return (not fails, fails)


def _run_section(title, scenarios, fn, verbose):
    print(f"\n== {title} ==")
    passed = failed = 0
    for sc in scenarios:
        try:
            ok, fails = fn(sc)
        except Exception as exc:  # a crashing script is a failure, not a stack trace
            ok, fails = False, [f"ERROR: {exc}"]
        print(f"  [{'PASS' if ok else 'FAIL'}] {sc['id']}")
        for f in fails:
            print(f"        - {f}")
        passed += ok
        failed += (not ok)
    return passed, failed


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--evals", default=os.path.join(HERE, "evals.json"))
    p.add_argument("--top", type=int, default=8, help="default top-N for routing hits")
    p.add_argument("--verbose", action="store_true")
    args = p.parse_args(argv)

    with open(args.evals, encoding="utf-8") as fh:
        suite = json.load(fh)

    total_pass = total_fail = 0
    for title, key, fn in (
        ("ROUTING scenarios", "routing_scenarios", lambda sc: check_route(sc, args.top, args.verbose)),
        ("GATE scenarios", "gate_scenarios", lambda sc: check_gate(sc, args.verbose)),
        ("STATS scenarios", "stats_scenarios", lambda sc: check_stat(sc, args.verbose)),
    ):
        pa, fa = _run_section(title, suite.get(key, []), fn, args.verbose)
        total_pass += pa
        total_fail += fa

    trig = suite.get("trigger_scenarios", [])
    if trig:
        print("\n== TRIGGER scenarios (manual / subagent check — not auto-verified) ==")
        for sc in trig:
            mark = "SHOULD fire" if sc["should_trigger"] else "should NOT fire"
            print(f"  [{mark}] {sc['id']}: {sc['prompt']!r}")

    total = total_pass + total_fail
    print(f"\nAUTO-VERIFIED: {total_pass}/{total} passed, {total_fail} failed.")
    return 1 if total_fail else 0


if __name__ == "__main__":
    raise SystemExit(main())
