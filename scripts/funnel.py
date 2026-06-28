#!/usr/bin/env python3
"""funnel.py — funnel conversion + the LARGEST ABSOLUTE DROP (not the largest %).

The Atlas rule (SDLC-04): the largest *absolute* drop guides effort, not the largest
percentage. A 90%->85% step on 100k users loses more people than a 40%->10% step on
500. This script computes both and names the one that actually leaks the most users, so
the model never eyeballs a funnel and chases a big-looking percentage on a tiny step.

The funnel finds WHERE, not WHY — pair the named step with path analysis / replays.

Usage:
  python funnel.py --steps 10000,4200,3900,1200
  python funnel.py --steps "visit:10000,signup:4200,activate:3900,paid:1200"
  python funnel.py --data funnel.tsv            # "name count" per line
  python funnel.py --steps 10000,4200,3900,1200 --json
  python funnel.py selftest
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from statistics import NormalDist

_NORM = NormalDist()


def wilson_interval(c, n, conf=0.95):
    """Wilson score interval for a proportion c/n (the step-conversion uncertainty)."""
    if n <= 0:
        return (0.0, 1.0)
    z = _NORM.inv_cdf((1 + conf) / 2)
    p = c / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def _parse_steps(inline, path):
    raw = ""
    if inline:
        raw = inline
    elif path:
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
    elif not sys.stdin.isatty():
        raw = sys.stdin.read()
    else:
        raise SystemExit("no data: pass --steps a,b,c / 'name:a,...' or --data FILE")
    names, counts = [], []
    # support "name:count,name:count", "name count\n", or bare "a,b,c"
    tokens = []
    for line in raw.replace(",", "\n").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            tokens.append(line)
    for i, tok in enumerate(tokens):
        if ":" in tok:
            n, c = tok.rsplit(":", 1)
        elif " " in tok:
            n, c = tok.rsplit(" ", 1)
        else:
            n, c = f"step{i+1}", tok
        try:
            counts.append(float(c.strip()))
        except ValueError:
            raise SystemExit(f"not a number in step {i+1}: {c!r}")
        names.append(n.strip())
    if len(counts) < 2:
        raise SystemExit("need at least 2 steps")
    if any(c < 0 for c in counts):
        raise SystemExit("funnel counts must be non-negative")
    for a, b in zip(counts, counts[1:]):
        if b > a:
            raise SystemExit(f"funnel counts must be non-increasing (got {b} after {a}); "
                             "a later step cannot exceed an earlier one")
    if counts[0] <= 0:
        raise SystemExit("top-of-funnel count must be > 0")
    return names, counts


def analyze(names, counts):
    top = counts[0]
    steps = []
    for i in range(1, len(counts)):
        prev, cur = counts[i - 1], counts[i]
        abs_drop = prev - cur
        pct_drop = (abs_drop / prev) if prev else 0.0
        lo, hi = wilson_interval(cur, int(prev)) if prev else (0.0, 0.0)
        steps.append({
            "from": names[i - 1], "to": names[i],
            "from_count": prev, "to_count": cur,
            "abs_drop": abs_drop, "pct_drop": round(pct_drop, 4),
            "step_conv": round(cur / prev, 4) if prev else 0.0,
            "step_conv_ci95": [round(lo, 4), round(hi, 4)],
            "cum_conv": round(cur / top, 4) if top else 0.0,
        })
    largest_abs = max(steps, key=lambda s: s["abs_drop"])
    largest_pct = max(steps, key=lambda s: s["pct_drop"])
    return {
        "overall_conv": round(counts[-1] / top, 4) if top else 0.0,
        "steps": steps,
        "largest_absolute_drop": {"step": f"{largest_abs['from']}->{largest_abs['to']}",
                                  "users_lost": largest_abs["abs_drop"],
                                  "pct_drop": largest_abs["pct_drop"]},
        "largest_pct_drop": {"step": f"{largest_pct['from']}->{largest_pct['to']}",
                             "users_lost": largest_pct["abs_drop"],
                             "pct_drop": largest_pct["pct_drop"]},
        "same_step": largest_abs is largest_pct,
    }


def cmd_run(args):
    names, counts = _parse_steps(args.steps, args.data)
    out = analyze(names, counts)
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    print(f"overall conversion: {out['overall_conv']*100:.2f}%  (top {counts[0]:.0f} -> {counts[-1]:.0f})\n")
    print(f"{'step':<26}{'conv':>7}{'95% CI':>16}{'drop %':>8}{'users lost':>12}")
    for s in out["steps"]:
        lo, hi = s["step_conv_ci95"]
        ci = f"[{lo*100:.1f},{hi*100:.1f}]"
        print(f"{s['from']+'->'+s['to']:<26}{s['step_conv']*100:>6.1f}%{ci:>16}{s['pct_drop']*100:>7.1f}%{s['abs_drop']:>12.0f}")
    la, lp = out["largest_absolute_drop"], out["largest_pct_drop"]
    print(f"\nLARGEST ABSOLUTE DROP (fix this first): {la['step']}  "
          f"-{la['users_lost']:.0f} users ({la['pct_drop']*100:.1f}%)")
    if not out["same_step"]:
        print(f"  (largest PERCENTAGE drop is a different, smaller step: {lp['step']} "
              f"at {lp['pct_drop']*100:.1f}% but only -{lp['users_lost']:.0f} users — do NOT chase it)")
    print("\nthe funnel finds WHERE, not WHY: pair this step with path analysis + session replays.")
    return 0


def cmd_selftest(args):
    # 10000->4200->3900->1200: drops 5800, 300, 2700. Largest ABS = step1 (5800).
    # Largest % = step3 (2700/3900=69.2%) vs step1 (58%). Different steps -> the whole point.
    out = analyze(["visit", "signup", "activate", "paid"], [10000, 4200, 3900, 1200])
    checks = [
        ("overall_conv=0.12", abs(out["overall_conv"] - 0.12) < 1e-9),
        ("largest_abs=visit->signup", out["largest_absolute_drop"]["step"] == "visit->signup"),
        ("largest_abs_users=5800", out["largest_absolute_drop"]["users_lost"] == 5800),
        ("largest_pct=activate->paid", out["largest_pct_drop"]["step"] == "activate->paid"),
        ("abs!=pct (the lesson)", not out["same_step"]),
    ]
    for name, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    failed = [n for n, ok in checks if not ok]
    print(f"funnel selftest: {len(checks)-len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")
    p.add_argument("--steps", help="counts: 'a,b,c' or 'name:a,name:b' (non-increasing)")
    p.add_argument("--data", help="file with 'name count' per line")
    p.add_argument("--json", action="store_true")
    st = sub.add_parser("selftest", help="golden-value checks (exit 1 on failure)")
    st.set_defaults(func=cmd_selftest)
    args = p.parse_args(argv)
    if args.cmd == "selftest":
        return args.func(args)
    return cmd_run(args)


if __name__ == "__main__":
    raise SystemExit(main())
