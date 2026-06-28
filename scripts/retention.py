#!/usr/bin/env python3
"""retention.py — retention-curve flattening + the empirical AHA event (stdlib-only).

Two Atlas calcs (SDLC-05) the model should not eyeball:

  curve  Find the flattening point of a retention curve. "A curve that never flattens
         is a leaky bucket." Flattening = the period where the period-over-period drop
         falls below a threshold and stays there. Compare the plateau to a benchmark band.

  aha    The aha event is EMPIRICAL: the widest did-vs-didn't retention spread among
         actions with real adoption (>= ~30%). "Founder lore is usually wrong." A wide
         spread on a rarely-adopted action is flagged as likely self-selection, not aha.
         Supply n_did/n_didnt to gate the aha on a STATISTICALLY SIGNIFICANT spread
         (the difference CI must exclude 0) — a small-sample spread is not an aha.

  selftest golden-value checks (exit 1 on failure).

Examples:
  python retention.py curve --curve 100,55,42,38,37,36.6,36.4 --benchmark 35
  python retention.py aha --action "invited_teammate,0.62,0.31,0.45" \\
                          --action "set_avatar,0.70,0.34,0.04"
  python retention.py aha --data actions.csv     # header: action,did,didnt,adoption
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
from statistics import NormalDist

_NORM = NormalDist()


def _to_frac(x):
    return x / 100.0 if x > 1.0 else x


def two_prop_diff_ci(p1, n1, p0, n0, conf=0.95):
    """95% CI of the difference (p1 - p0) by normal approximation. Returns (lo, hi)."""
    if n1 <= 0 or n0 <= 0:
        return None
    z = _NORM.inv_cdf((1 + conf) / 2)
    se = math.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    d = p1 - p0
    return (d - z * se, d + z * se)


def analyze_curve(values, flat_eps=0.01, benchmark=None):
    vals = [_to_frac(v) for v in values]
    if len(vals) < 3:
        raise SystemExit("curve needs >= 3 points (e.g. D0,D1,D7,...)")
    deltas = [round(vals[i - 1] - vals[i], 6) for i in range(1, len(vals))]
    flatten_idx = None
    for i in range(1, len(deltas)):  # need a sustained flattening, so start at the 2nd delta
        if all(d < flat_eps for d in deltas[i:]):
            flatten_idx = i  # period index (0-based on the value list)
            break
    # the period index in value-space is flatten_idx (delta i is between val i and i+1)
    flattened = flatten_idx is not None
    plateau = vals[flatten_idx] if flattened else vals[-1]
    out = {
        "points": [round(v, 4) for v in vals],
        "period_drops": deltas,
        "flattened": flattened,
        "flatten_period_index": flatten_idx,
        "plateau_level": round(plateau, 4),
        "leaky_bucket": not flattened,
    }
    if benchmark is not None:
        bm = _to_frac(benchmark)
        out["benchmark"] = round(bm, 4)
        out["vs_benchmark"] = "above" if plateau >= bm else "below"
    return out


def analyze_aha(actions, min_adoption=0.30):
    rows = []
    for a in actions:
        spread = a["did"] - a["didnt"]
        eligible = a["adoption"] >= min_adoption
        row = {**a, "spread": round(spread, 4), "eligible": eligible}
        # If per-group sizes are given, test whether the spread is statistically real
        # (CI of the difference excluding 0) — a small-sample spread is not an aha.
        n_did, n_didnt = a.get("n_did"), a.get("n_didnt")
        if n_did and n_didnt:
            ci = two_prop_diff_ci(a["did"], n_did, a["didnt"], n_didnt)
            row["spread_ci95"] = [round(ci[0], 4), round(ci[1], 4)]
            row["significant"] = ci[0] > 0  # lower bound above 0
        else:
            row["spread_ci95"] = None
            row["significant"] = None  # unknown — no sample sizes supplied
        rows.append(row)
    eligible = [r for r in rows if r["eligible"]]
    eligible.sort(key=lambda r: -r["spread"])
    flagged = sorted([r for r in rows if not r["eligible"] and r["spread"] >= 0.15],
                     key=lambda r: -r["spread"])
    # An aha must have a POSITIVE spread; if sample sizes were supplied it must also be
    # statistically significant (CI lower bound > 0). Without sizes, positivity is the bar.
    aha = None
    for r in eligible:
        if r["spread"] <= 0:
            break  # sorted desc; nothing below the top can qualify either
        if r["significant"] is False:
            continue  # positive point estimate but not statistically real — skip
        aha = r
        break
    return {
        "min_adoption": min_adoption,
        "ranked_eligible": eligible,
        "aha": aha,
        "flagged_low_adoption": flagged,
    }


def _read_actions(data, inline):
    out = []
    raw = []  # tuples of (name, did, didnt, adoption, n_did|None, n_didnt|None)
    if data:
        with open(data, encoding="utf-8") as fh:
            text = fh.read()
        for r in csv.DictReader(io.StringIO(text)):
            raw.append((r.get("action") or r.get("name"), r.get("did"), r.get("didnt"),
                        r.get("adoption"), r.get("n_did"), r.get("n_didnt")))
    for s in inline or []:
        parts = [p.strip() for p in s.split(",")]
        if len(parts) not in (4, 6):
            raise SystemExit(f"--action needs 'name,did,didnt,adoption' or "
                             f"'name,did,didnt,adoption,n_did,n_didnt', got {s!r}")
        if len(parts) == 4:
            parts = parts + [None, None]
        raw.append(tuple(parts))
    if not raw:
        raise SystemExit("no actions: pass --data FILE or one or more --action")
    for name, did, didnt, adoption, n_did, n_didnt in raw:
        try:
            rec = {"action": name, "did": _to_frac(float(did)),
                   "didnt": _to_frac(float(didnt)), "adoption": _to_frac(float(adoption))}
            if n_did not in (None, "") and n_didnt not in (None, ""):
                rec["n_did"], rec["n_didnt"] = int(float(n_did)), int(float(n_didnt))
        except (TypeError, ValueError) as exc:
            raise SystemExit(f"bad action row {name!r}: {exc}")
        out.append(rec)
    return out


def cmd_curve(args):
    values = [float(x) for x in str(args.curve).replace(",", " ").split()]
    out = analyze_curve(values, args.flat_eps, args.benchmark)
    if args.json:
        print(json.dumps(out, indent=2))
        return 0
    print("retention curve: " + "  ".join(f"{v*100:.1f}%" for v in out["points"]))
    print("period drops:    " + "  ".join(f"{d*100:+.1f}" for d in out["period_drops"]) + "  (pp)")
    if out["flattened"]:
        print(f"FLATTENS at period index {out['flatten_period_index']} -> plateau {out['plateau_level']*100:.1f}%")
    else:
        print("DOES NOT FLATTEN in the observed window -> LEAKY BUCKET (no stable user base yet).")
    if "benchmark" in out:
        print(f"vs benchmark {out['benchmark']*100:.1f}%: plateau is {out['vs_benchmark']} the bar.")
    return 0


def cmd_aha(args):
    actions = _read_actions(args.data, args.action)
    out = analyze_aha(actions, args.min_adoption)
    if args.json:
        print(json.dumps(out, indent=2))
        return 0
    print(f"aha search (min adoption {args.min_adoption*100:.0f}%)\n")
    print(f"{'action':<22}{'spread':>8}{'did':>7}{'didnt':>7}{'adopt':>7}  {'95% CI / sig':<18}")
    for r in out["ranked_eligible"]:
        if r["spread_ci95"]:
            lo, hi = r["spread_ci95"]
            sig = f"[{lo*100:+.1f},{hi*100:+.1f}] {'SIG' if r['significant'] else 'ns'}"
        else:
            sig = "(no n: unverified)"
        print(f"{r['action']:<22}{r['spread']*100:>7.1f}{r['did']*100:>6.0f}%{r['didnt']*100:>6.0f}%{r['adoption']*100:>6.0f}%  {sig:<18}")
    if out["aha"]:
        a = out["aha"]
        sig = " — statistically significant" if a.get("significant") else (" (provide n_did/n_didnt to confirm significance)" if a.get("significant") is None else "")
        print(f"\nAHA candidate: {a['action']}  (widest spread {a['spread']*100:.1f}pp with {a['adoption']*100:.0f}% adoption){sig}")
    elif out["ranked_eligible"]:
        top = out["ranked_eligible"][0]
        if top["spread"] <= 0:
            print("\nno AHA: the best-adopted action has a non-positive retention spread "
                  "(neutral or anti-correlated) — it does not predict retention.")
        else:
            print(f"\nno AHA: the leading action ({top['action']}, +{top['spread']*100:.1f}pp) is NOT "
                  "statistically significant at this sample size — its CI includes 0. Gather more data "
                  "before calling it an aha.")
    else:
        print("\nno eligible action clears the adoption floor — raise reach before calling an aha.")
    for r in out["flagged_low_adoption"]:
        print(f"  flag: {r['action']} has a wide spread ({r['spread']*100:.1f}pp) but only "
              f"{r['adoption']*100:.0f}% adoption -> likely self-selection, NOT aha.")
    return 0


def cmd_selftest(args):
    c = analyze_curve([100, 55, 42, 38, 37, 36.6, 36.4], benchmark=35)
    aha = analyze_aha([
        {"action": "invited_teammate", "did": 0.62, "didnt": 0.31, "adoption": 0.45},
        {"action": "set_avatar", "did": 0.70, "didnt": 0.34, "adoption": 0.04},
    ])
    checks = [
        ("curve flattens", c["flattened"] is True),
        ("plateau ~36-38%", 0.36 <= c["plateau_level"] <= 0.38),
        ("plateau above benchmark 35%", c["vs_benchmark"] == "above"),
        ("leaky bucket curve detected", analyze_curve([100, 70, 50, 35, 24, 17])["leaky_bucket"]),
        ("aha = invited_teammate", aha["aha"]["action"] == "invited_teammate"),
        ("set_avatar flagged low-adoption", any(f["action"] == "set_avatar" for f in aha["flagged_low_adoption"])),
        ("negative-spread action is NOT aha",
         analyze_aha([{"action": "logout_a_lot", "did": 0.20, "didnt": 0.55, "adoption": 0.60}])["aha"] is None),
        ("small-n spread is NOT significant -> NOT aha",
         analyze_aha([{"action": "x", "did": 0.70, "didnt": 0.30, "adoption": 0.50, "n_did": 10, "n_didnt": 10}])["aha"] is None),
        ("large-n same spread IS significant -> aha",
         analyze_aha([{"action": "x", "did": 0.70, "didnt": 0.30, "adoption": 0.50, "n_did": 1000, "n_didnt": 1000}])["aha"] is not None),
    ]
    for name, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    failed = [n for n, ok in checks if not ok]
    print(f"retention selftest: {len(checks)-len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    cu = sub.add_parser("curve", help="retention-curve flattening point")
    cu.add_argument("--curve", required=True, help="retention by period, e.g. 100,55,42,38 (% or fraction)")
    cu.add_argument("--flat-eps", dest="flat_eps", type=float, default=0.01,
                    help="period-over-period drop (fraction) below which the curve is 'flat' (default 0.01 = 1pp)")
    cu.add_argument("--benchmark", type=float, help="category benchmark to compare the plateau against")
    cu.add_argument("--json", action="store_true")
    cu.set_defaults(func=cmd_curve)

    ah = sub.add_parser("aha", help="empirical aha = widest did-vs-didnt spread at real adoption")
    ah.add_argument("--action", action="append",
                    help="inline 'name,did,didnt,adoption' or 'name,did,didnt,adoption,n_did,n_didnt' (repeatable)")
    ah.add_argument("--data", help="CSV with header action,did,didnt,adoption[,n_did,n_didnt]")
    ah.add_argument("--min-adoption", dest="min_adoption", type=float, default=0.30,
                    help="adoption floor for an action to qualify as aha (default 0.30)")
    ah.add_argument("--json", action="store_true")
    ah.set_defaults(func=cmd_aha)

    st = sub.add_parser("selftest", help="golden-value checks (exit 1 on failure)")
    st.set_defaults(func=cmd_selftest)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
