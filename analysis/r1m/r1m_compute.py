#!/usr/bin/env python3
"""R1m thresholds (modulus_readings.json R1m, amendment 2 of 21:19 IST 2 Dec 2026) from the frozen threshold parts.
Input: a JSON {cell: {n05, n15, p05, p15, sign, grid, b_m, R1_hi, R1_lo}} transcribed verbatim from the cluster's
<cell>/wall/wall_pred.json (thresholds.parts null_max, pred_min at 0.05 and 0.15; sign; grid; R1_hi; R1_lo) and
prot_results.json M.b_m. Check first: the registered R1 thresholds recomputed from the parts must equal the frozen ones
(R1_hi = rnd(mid(n15, p15)), R1_lo = rnd(mid(n05, n15)), in the mirrored frame) -- else STOP (transcription or reading
of the rule wrong). Uses wall_common's own grid and rnd (the installed file, md5 1fe0e7e5bbcd)."""
import json, math, os, sys
_code = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "code")
sys.path[:0] = [os.path.join(_code, d) for d in ("prot", "wallE")]   # wall_common.py as installed on the cluster
import wall_common as WC
D = json.load(open(sys.argv[1])); out = {}
for c, v in D.items():
    s, g = float(v["sign"]), float(v["grid"]); bm = float(v["b_m"])
    n = lambda b: v["n05"] + (b - 0.05) * (v["n15"] - v["n05"]) / 0.10
    p = lambda b: v["p05"] + (b - 0.05) * (v["p15"] - v["p05"]) / 0.10
    hi15, lo15 = s * WC.rnd((n(0.15) + p(0.15)) / 2, g), s * WC.rnd((n(0.05) + n(0.15)) / 2, g)
    if abs(hi15 - v["R1_hi"]) > 1e-9 or abs(lo15 - v["R1_lo"]) > 1e-9:
        sys.exit(f"STOP {c}: the parts give R1 {hi15:g}/{lo15:g}, frozen {v['R1_hi']:g}/{v['R1_lo']:g}")
    disc15 = n(0.15) < s * hi15 < p(0.15) and n(0.05) < s * lo15 < p(0.05)
    hi = WC.rnd((n(bm) + p(bm)) / 2, g)
    lo_mid = WC.rnd((n(0.05) + n(bm)) / 2, g)
    n_plus = round((math.floor(n(0.05) / g + 1e-9) + 1) * g, 12)          # smallest grid value strictly above n(0.05)
    lo = max(lo_mid, n_plus)
    disc = n(bm) < hi < p(bm) and n(0.05) < lo < p(0.05) and lo < hi
    out[c] = dict(b_m=bm, n_bm=n(bm), p_bm=p(bm), n05=n(0.05), p05=p(0.05), R1m_hi=s * hi, R1m_lo=s * lo, lo_mid=s * lo_mid,
                  n_plus=s * n_plus, raised=lo > lo_mid, discriminating=disc, R1_check=dict(hi=hi15, lo=lo15, discriminating=disc15))
    ge, le = (">=", "<=") if s > 0 else ("<=", ">=")
    print(f"{c}: b_m {bm:.4f}; null top {n(0.05):+.4f} (5%), {n(bm):+.4f} (b_m); prediction bottom {p(0.05):+.4f} (5%), {p(bm):+.4f} (b_m)")
    print(f"   R1 (frozen, reproduced): {ge} {hi15:g} CONFIRMED, {le} {lo15:g} NULL, {'DISCRIMINATING' if disc15 else 'WEAK TEST'}")
    print(f"   R1m: {ge} {s * hi:g} V CONFIRMED, {le} {s * lo:g} V NO NONLINEAR COUPLING"
          + (f" (midpoint {s * lo_mid:g} raised to {s * n_plus:g}, amendment 2)" if lo > lo_mid else "")
          + f" -> {'DISCRIMINATING' if disc else 'WEAK TEST'}")
json.dump(out, open(sys.argv[2], "x"), indent=1)
