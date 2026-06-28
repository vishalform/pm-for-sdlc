#!/usr/bin/env python3
"""market_sizing.py — a sized RANGE with explicit, attackable assumptions (stdlib-only).

The Atlas rule (SDLC-06): "Bound estimates with ranges, not point values; make
assumptions explicit and attackable — a defensible range beats false precision."

Model: a multiplicative estimate (e.g. reachable_population x adoption x annual_value).
Each factor carries a low/base/high. The script returns the low/base/high product AND a
one-factor-at-a-time sensitivity (which assumption swings the answer most) so the
conversation is about the load-bearing assumption, not a single fake number.

Input (each --factor is 'name,low,base,high'; values accept k/m/b/% suffixes):
  python market_sizing.py --factor "reachable_smbs,800k,1m,1.3m" \\
                          --factor "adoption,3%,6%,10%" \\
                          --factor "annual_value,1200,1500,1800"
  python market_sizing.py --data sizing.csv --json     # header: factor,low,base,high
  python market_sizing.py selftest
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys

_SUFFIX = {"k": 1e3, "m": 1e6, "b": 1e9}


def _num(s):
    s = str(s).strip().lower().replace(",", "").replace("$", "")
    if not s:
        raise ValueError("empty number")
    pct = s.endswith("%")
    if pct:
        s = s[:-1]
    mult = 1.0
    if s and s[-1] in _SUFFIX:
        mult = _SUFFIX[s[-1]]
        s = s[:-1]
    val = float(s) * mult
    return val / 100.0 if pct else val


def size(factors):
    """factors: list of dicts {name, low, base, high}. Returns the range + sensitivity."""
    if not factors:
        raise SystemExit("no factors given")

    def product(key):
        p = 1.0
        for f in factors:
            p *= f[key]
        return p

    base = product("base")
    low = product("low")
    high = product("high")
    # one-factor-at-a-time sensitivity: swing this factor low->high, others at base.
    sens = []
    for f in factors:
        others = 1.0
        for g in factors:
            if g is not f:
                others *= g["base"]
        lo = others * f["low"]
        hi = others * f["high"]
        sens.append({"factor": f["name"], "low": lo, "high": hi,
                     "swing": abs(hi - lo)})
    sens.sort(key=lambda x: -x["swing"])
    return {
        "base": base, "low": low, "high": high,
        "range_ratio": round(high / low, 2) if low else None,
        "driving_assumption": sens[0]["factor"] if sens else None,
        "sensitivity": sens,
        "factors": factors,
    }


def _read_factors(data, inline):
    raw = []
    if data:
        with open(data, encoding="utf-8") as fh:
            for r in csv.DictReader(io.StringIO(fh.read())):
                raw.append((r.get("factor") or r.get("name"), r.get("low"), r.get("base"), r.get("high")))
    for s in inline or []:
        parts = [p.strip() for p in s.split(",")]
        if len(parts) != 4:
            raise SystemExit(f"--factor needs 'name,low,base,high', got {s!r}")
        raw.append(tuple(parts))
    if not raw:
        raise SystemExit("no factors: pass --data FILE or one or more --factor")
    out = []
    for name, lo, base, hi in raw:
        try:
            lo_v, base_v, hi_v = _num(lo), _num(base), _num(hi)
        except ValueError as exc:
            raise SystemExit(f"bad factor {name!r}: {exc}")
        if not (lo_v <= base_v <= hi_v):
            raise SystemExit(f"factor {name!r} must satisfy low<=base<=high (got {lo_v},{base_v},{hi_v})")
        out.append({"name": name, "low": lo_v, "base": base_v, "high": hi_v})
    return out


def _fmt(n):
    for suf, div in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if abs(n) >= div:
            return f"{n/div:.2f}{suf}"
    return f"{n:.2f}"


def cmd_run(args):
    factors = _read_factors(args.data, args.factor)
    out = size(factors)
    if args.json:
        print(json.dumps(out, indent=2))
        return 0
    print("assumptions (low / base / high):")
    for f in factors:
        print(f"  {f['name']:<22}{_fmt(f['low']):>12}{_fmt(f['base']):>12}{_fmt(f['high']):>12}")
    print(f"\nSIZE RANGE:  {_fmt(out['low'])}  ..  [base {_fmt(out['base'])}]  ..  {_fmt(out['high'])}")
    print(f"low->high spans {out['range_ratio']}x — report the RANGE, not the base point.")
    print(f"\ndriving assumption (widest swing): {out['driving_assumption']}")
    print("sensitivity (swing this factor low->high, others at base):")
    for s in out["sensitivity"]:
        print(f"  {s['factor']:<22} {_fmt(s['low'])} .. {_fmt(s['high'])}   (swing {_fmt(s['swing'])})")
    print("\nattack the driving assumption first; that's where the estimate is really decided.")
    return 0


def cmd_selftest(args):
    f = _read_factors(None, ["pop,800k,1m,1.3m", "adoption,3%,6%,10%", "value,1200,1500,1800"])
    out = size(f)
    # base = 1e6 * 0.06 * 1500 = 90,000,000
    # low  = 8e5 * 0.03 * 1200 = 28,800,000 ; high = 1.3e6 * 0.10 * 1800 = 234,000,000
    checks = [
        ("base = 90M", abs(out["base"] - 90_000_000) < 1),
        ("low = 28.8M", abs(out["low"] - 28_800_000) < 1),
        ("high = 234M", abs(out["high"] - 234_000_000) < 1),
        ("adoption is the driving assumption", out["driving_assumption"] == "adoption"),
        ("suffix/percent parsing", _num("1.3m") == 1_300_000 and _num("6%") == 0.06),
    ]
    for name, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
    failed = [n for n, ok in checks if not ok]
    print(f"market_sizing selftest: {len(checks)-len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")
    p.add_argument("--factor", action="append", help="inline 'name,low,base,high' (repeatable; k/m/b/% ok)")
    p.add_argument("--data", help="CSV with header factor,low,base,high")
    p.add_argument("--json", action="store_true")
    st = sub.add_parser("selftest", help="golden-value checks (exit 1 on failure)")
    st.set_defaults(func=cmd_selftest)
    args = p.parse_args(argv)
    if args.cmd == "selftest":
        return args.func(args)
    return cmd_run(args)


if __name__ == "__main__":
    raise SystemExit(main())
