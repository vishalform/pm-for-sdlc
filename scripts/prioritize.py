#!/usr/bin/env python3
"""prioritize.py — RICE scoring with the Atlas discipline baked in.

RICE = (Reach x Impact x Confidence) / Effort. The Atlas rule (SDLC-31): a framework
SEQUENCES validated work, it does not discover it. So this script:
  - ranks candidates by RICE,
  - flags 100%-confidence rows (rarely justified — tie confidence to evidence),
  - names the explicit opportunity cost (what drops below the line if you pick the top),
  - never invents inputs (you supply reach/impact/confidence/effort).

Impact scale (Intercom convention): 3=massive, 2=high, 1=medium, 0.5=low, 0.25=minimal.
Confidence: a fraction (0.8) or a percent (80) — both accepted; >1 is read as a percent.
Effort: person-months (or any consistent unit), must be > 0.

Input (CSV/TSV with header name,reach,impact,confidence,effort):
  python prioritize.py --data backlog.csv
  python prioritize.py --data backlog.csv --capacity 6     # mark what fits under capacity
  python prioritize.py --row "SSO,2000,2,0.8,3" --row "Export,5000,1,0.5,2" --json
  python prioritize.py selftest
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys


def _norm_conf(v: float) -> float:
    return v / 100.0 if v > 1 else v


def _read_rows(data, inline_rows):
    rows = []
    if data:
        with open(data, encoding="utf-8") as fh:
            text = fh.read()
        # accept comma or tab
        dialect = "\t" if ("\t" in text and "," not in text.splitlines()[0]) else ","
        for r in csv.DictReader(io.StringIO(text), delimiter=dialect):
            rows.append({k.strip().lower(): (v or "").strip() for k, v in r.items()})
    for raw in inline_rows or []:
        parts = [p.strip() for p in raw.split(",")]
        if len(parts) != 5:
            raise SystemExit(f"--row needs 'name,reach,impact,confidence,effort', got {raw!r}")
        name, reach, impact, conf, effort = parts
        rows.append({"name": name, "reach": reach, "impact": impact,
                     "confidence": conf, "effort": effort})
    if not rows:
        raise SystemExit("no candidates: pass --data FILE or one or more --row")
    out = []
    for r in rows:
        try:
            reach = float(r["reach"]); impact = float(r["impact"])
            conf = _norm_conf(float(r["confidence"])); effort = float(r["effort"])
        except (KeyError, ValueError) as exc:
            raise SystemExit(f"bad row {r}: {exc}")
        if effort <= 0:
            raise SystemExit(f"effort must be > 0 for {r.get('name')!r}")
        if reach < 0 or impact < 0:
            raise SystemExit(f"reach and impact must be non-negative for {r.get('name')!r}")
        if not 0 < conf <= 1:
            raise SystemExit(f"confidence must be in (0,1] (or 0-100%) for {r.get('name')!r}")
        out.append({"name": r.get("name", "?"), "reach": reach, "impact": impact,
                    "confidence": conf, "effort": effort,
                    "rice": round(reach * impact * conf / effort, 2)})
    return out


def rank(rows, capacity=None):
    ranked = sorted(rows, key=lambda x: -x["rice"])
    cum, under_line = 0.0, []
    for r in ranked:
        if capacity is not None:
            cum += r["effort"]
            r["fits"] = cum <= capacity
            if not r["fits"]:
                under_line.append(r["name"])
        r["overconfident"] = r["confidence"] >= 1.0
    return ranked, under_line


def cmd_run(args):
    rows = _read_rows(args.data, args.row)
    ranked, under_line = rank(rows, args.capacity)
    if args.json:
        print(json.dumps({"capacity": args.capacity, "ranked": ranked,
                          "below_the_line": under_line}, indent=2, ensure_ascii=False))
        return 0
    cap = f"  (capacity={args.capacity})" if args.capacity is not None else ""
    print(f"RICE ranking{cap}\n")
    print(f"{'#':>2} {'task':<22}{'RICE':>9}{'reach':>9}{'impact':>8}{'conf':>7}{'effort':>8}")
    for i, r in enumerate(ranked, 1):
        flag = "  <fits" if r.get("fits") else ("  cut" if args.capacity is not None else "")
        warn = "  !100%conf" if r["overconfident"] else ""
        print(f"{i:>2} {r['name']:<22}{r['rice']:>9.2f}{r['reach']:>9.0f}{r['impact']:>8.2f}"
              f"{r['confidence']*100:>6.0f}%{r['effort']:>8.1f}{flag}{warn}")
    top = ranked[0]["name"]
    print(f"\ntop pick: {top}")
    if under_line:
        print(f"explicit opportunity cost (drops below the line): {', '.join(under_line)}")
    if any(r["overconfident"] for r in ranked):
        print("WARN: 100%-confidence rows are rarely justified — tie confidence to evidence, not optimism.")
    print("reminder: RICE sequences validated work; it does not validate it. Always answer 'what are we NOT doing instead?'")
    return 0


def cmd_selftest(args):
    rows = _read_rows(None, ["SSO,2000,2,0.8,4", "Export,5000,1,0.5,2", "Polish,500,0.5,1,1"])
    ranked, under = rank(rows, capacity=3)
    # SSO: 2000*2*0.8/4=800 ; Export: 5000*1*0.5/2=1250 ; Polish: 500*0.5*1/1=250
    by = {r["name"]: r for r in ranked}
    checks = [
        ("Export RICE=1250", abs(by["Export"]["rice"] - 1250) < 1e-6),
        ("SSO RICE=800", abs(by["SSO"]["rice"] - 800) < 1e-6),
        ("Polish RICE=250", abs(by["Polish"]["rice"] - 250) < 1e-6),
        ("Export ranked #1", ranked[0]["name"] == "Export"),
        ("capacity=3 fits Export only (effort 2; +SSO 4>3)", by["Export"]["fits"] and not by["SSO"]["fits"]),
        ("Polish flagged 100%conf", by["Polish"]["overconfident"]),
    ]
    for name, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    failed = [n for n, ok in checks if not ok]
    print(f"prioritize selftest: {len(checks)-len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")
    p.add_argument("--data", help="CSV/TSV with header name,reach,impact,confidence,effort")
    p.add_argument("--row", action="append", help="inline 'name,reach,impact,confidence,effort' (repeatable)")
    p.add_argument("--capacity", type=float, help="total effort budget; marks what fits / gets cut")
    p.add_argument("--json", action="store_true")
    st = sub.add_parser("selftest", help="golden-value checks (exit 1 on failure)")
    st.set_defaults(func=cmd_selftest)
    args = p.parse_args(argv)
    if args.cmd == "selftest":
        return args.func(args)
    return cmd_run(args)


if __name__ == "__main__":
    raise SystemExit(main())
