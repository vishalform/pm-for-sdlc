#!/usr/bin/env python3
"""experiment_calc.py — power/sample-size + the SRM check (stdlib-only).

Two deterministic experiment calcs the Atlas insists you never eyeball:

  power   two-proportion sample size / power / MDE (normal approximation).
          "Power is deterministic given inputs — never start a test you cannot power"
          (SDLC-10). If the required runtime is infeasible, raise MDE or reconsider.

  srm     Sample Ratio Mismatch: chi-square goodness-of-fit of observed exposure counts
          vs the intended split. "SRM invalidates results regardless of lift — a
          deterministic stop-and-fix" (SDLC-22). Default alarm p < 0.001.

  selftest golden-value regression checks (exit 1 on failure).

Examples:
  python experiment_calc.py power --p0 0.20 --mde 0.02 --alpha 0.05 --power 0.8
  python experiment_calc.py power --p0 0.20 --n 5000           # achieved power at n/group
  python experiment_calc.py srm --counts 50120,49880           # 50/50 intended
  python experiment_calc.py srm --counts 9000,1000 --split 0.5,0.5
  python experiment_calc.py srm --counts 3300,3300,3400 --split 1,1,1
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from statistics import NormalDist

_NORM = NormalDist()


# ---------- chi-square survival via regularized incomplete gamma (Numerical Recipes) ----------
def _gser(a, x, itmax=500, eps=1e-12):
    """Lower regularized incomplete gamma P(a,x) by series (good for x < a+1)."""
    if x <= 0:
        return 0.0
    ap = a
    s = 1.0 / a
    delta = s
    for _ in range(itmax):
        ap += 1
        delta *= x / ap
        s += delta
        if abs(delta) < abs(s) * eps:
            break
    return s * math.exp(-x + a * math.log(x) - math.lgamma(a))


def _gcf(a, x, itmax=500, eps=1e-12):
    """Upper regularized incomplete gamma Q(a,x) by continued fraction (good for x >= a+1)."""
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, itmax):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def gammq(a, x):
    """Upper regularized incomplete gamma Q(a,x) = 1 - P(a,x)."""
    if x < 0 or a <= 0:
        raise ValueError("gammq: need x>=0, a>0")
    if x == 0:
        return 1.0
    if x < a + 1.0:
        return 1.0 - _gser(a, x)
    return _gcf(a, x)


def chi2_sf(x, df):
    """Survival function (upper tail p-value) of the chi-square distribution."""
    if x <= 0:
        return 1.0
    return gammq(df / 2.0, x / 2.0)


# ---------- power ----------
def two_prop_n(p0, p1, alpha, power):
    z_a = _NORM.inv_cdf(1 - alpha / 2)
    z_b = _NORM.inv_cdf(power)
    pbar = (p0 + p1) / 2
    num = (z_a * math.sqrt(2 * pbar * (1 - pbar)) + z_b * math.sqrt(p0 * (1 - p0) + p1 * (1 - p1))) ** 2
    den = (p1 - p0) ** 2
    return max(1, math.ceil(num / den))


def two_prop_power(p0, p1, alpha, n):
    z_a = _NORM.inv_cdf(1 - alpha / 2)
    pbar = (p0 + p1) / 2
    se_pooled = math.sqrt(2 * pbar * (1 - pbar))
    se_alt = math.sqrt(p0 * (1 - p0) + p1 * (1 - p1))
    if se_alt == 0:
        return 1.0
    z_b = (math.sqrt(n) * abs(p1 - p0) - z_a * se_pooled) / se_alt
    return _NORM.cdf(z_b)


def srm(counts, split=None, alarm=0.001):
    if len(counts) < 2:
        raise SystemExit("srm needs >=2 variant counts")
    total = sum(counts)
    if total <= 0:
        raise SystemExit("srm: total exposure must be > 0")
    if split is None:
        split = [1.0] * len(counts)
    if len(split) != len(counts):
        raise SystemExit("srm: --split must have the same length as --counts")
    sden = sum(split)
    expected = [total * (s / sden) for s in split]
    chi2 = sum((o - e) ** 2 / e for o, e in zip(counts, expected) if e > 0)
    df = len(counts) - 1
    p = chi2_sf(chi2, df)
    return {"counts": counts, "expected": [round(e, 1) for e in expected],
            "chi2": round(chi2, 4), "df": df, "p_value": p,
            "srm_detected": p < alarm, "alarm": alarm}


def cmd_power(args):
    if not 0 < args.p0 < 1:
        raise SystemExit("--p0 must be in (0,1)")
    if not 0 < args.alpha < 1:
        raise SystemExit("--alpha must be in (0,1)")
    if not 0 < args.power < 1:
        raise SystemExit("--power must be in (0,1)")
    if args.mde is not None and args.mde == 0:
        raise SystemExit("--mde must be non-zero (a zero effect needs infinite n)")
    if args.n is not None:
        if args.mde is None:
            raise SystemExit("power --n: also pass --mde to evaluate achieved power")
        p1 = args.p0 + (args.p0 * args.mde if args.rel else args.mde)
        p1 = min(max(p1, 1e-6), 1 - 1e-6)
        pw = two_prop_power(args.p0, p1, args.alpha, args.n)
        out = {"p0": args.p0, "p1": round(p1, 4), "n_per_group": args.n,
               "alpha": args.alpha, "achieved_power": round(pw, 4)}
        msg = f"p0={args.p0} p1={p1:.4f} n/group={args.n} -> achieved power = {pw:.4f}"
    else:
        if args.mde is None:
            raise SystemExit("power: pass --mde (compute n) or --n with --mde (compute power)")
        p1 = args.p0 + (args.p0 * args.mde if args.rel else args.mde)
        if not 0 < p1 < 1:
            raise SystemExit(f"implied p1={p1} out of (0,1)")
        n = two_prop_n(args.p0, p1, args.alpha, args.power)
        out = {"p0": args.p0, "p1": round(p1, 4), "alpha": args.alpha, "power": args.power,
               "n_per_group": n, "n_total": 2 * n}
        msg = f"p0={args.p0} p1={p1:.4f} alpha={args.alpha} power={args.power} -> n PER GROUP = {n} (total {2*n})"
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(msg)
    return 0


def _floats(label, raw):
    out = []
    for tok in str(raw).replace(",", " ").split():
        try:
            out.append(float(tok))
        except ValueError:
            raise SystemExit(f"{label}: not a number: {tok!r}")
    return out


def cmd_srm(args):
    counts = _floats("--counts", args.counts)
    if any(c < 0 for c in counts):
        raise SystemExit("--counts must be non-negative")
    split = _floats("--split", args.split) if args.split else None
    if split is not None and any(s < 0 for s in split):
        raise SystemExit("--split values must be non-negative")
    out = srm(counts, split, args.alarm)
    if args.json:
        print(json.dumps(out, indent=2))
        return 0
    print(f"counts={[int(c) for c in counts]}  expected={out['expected']}")
    print(f"chi2={out['chi2']}  df={out['df']}  p={out['p_value']:.6g}  (alarm p<{out['alarm']})")
    if out["srm_detected"]:
        print("SRM DETECTED: stop-and-fix. The split is broken (logging/assignment/bot filtering); "
              "the result is INVALID regardless of any lift. Do not read the readout until SRM clears.")
    else:
        print("no SRM: exposure split is consistent with the intended ratio; safe to read the readout.")
    return 0


def cmd_selftest(args):
    def approx(a, b, tol=1e-3):
        return abs(a - b) <= tol
    checks = []

    def chk(n, ok):
        checks.append((n, bool(ok)))

    # chi-square sf sanity: chi2=3.841 @ df=1 -> p~0.05 ; chi2=0 -> 1.0
    chk("chi2_sf(3.841,1)~0.05", approx(chi2_sf(3.841, 1), 0.05, 2e-3))
    chk("chi2_sf(0,1)=1", chi2_sf(0, 1) == 1.0)
    chk("chi2_sf(5.991,2)~0.05", approx(chi2_sf(5.991, 2), 0.05, 2e-3))
    # balanced split, tiny deviation -> no SRM
    r1 = srm([50120, 49880])
    chk("balanced 50120/49880 -> no SRM", not r1["srm_detected"] and r1["p_value"] > 0.05)
    # gross imbalance on intended 50/50 -> SRM
    r2 = srm([9000, 1000])
    chk("9000/1000 -> SRM", r2["srm_detected"] and r2["p_value"] < 1e-6)
    # power: detect 0.20 vs 0.25 at 80% needs ~1093/group (Evan Miller ref ~1030-1100)
    n = two_prop_n(0.20, 0.25, 0.05, 0.8)
    chk("n(.20->.25,80%) in [1000,1200]", 1000 <= n <= 1200)
    chk("power round-trips ~0.80", approx(two_prop_power(0.20, 0.25, 0.05, n), 0.80, 0.03))
    for name, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    failed = [n for n, ok in checks if not ok]
    print(f"experiment_calc selftest: {len(checks)-len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    pw = sub.add_parser("power", help="two-proportion sample size / power / MDE")
    pw.add_argument("--p0", type=float, required=True)
    pw.add_argument("--mde", type=float, help="effect size (absolute, or relative with --rel)")
    pw.add_argument("--rel", action="store_true", help="treat --mde as a fraction of p0")
    pw.add_argument("--alpha", type=float, default=0.05)
    pw.add_argument("--power", type=float, default=0.8)
    pw.add_argument("--n", type=int, help="n per group (compute achieved power instead of n)")
    pw.add_argument("--json", action="store_true")
    pw.set_defaults(func=cmd_power)

    sr = sub.add_parser("srm", help="sample ratio mismatch chi-square check")
    sr.add_argument("--counts", required=True, help="observed exposures per variant, e.g. 50120,49880")
    sr.add_argument("--split", help="intended ratio, e.g. 0.5,0.5 or 1,1,1 (default: equal)")
    sr.add_argument("--alarm", type=float, default=0.001, help="SRM p-value alarm threshold")
    sr.add_argument("--json", action="store_true")
    sr.set_defaults(func=cmd_srm)

    st = sub.add_parser("selftest", help="golden-value checks (exit 1 on failure)")
    st.set_defaults(func=cmd_selftest)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
