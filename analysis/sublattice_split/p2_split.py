#!/usr/bin/env python3
"""Part 1 supporting study (27 Nov 2026): where the polarization dependence of the coupling sits, by sublattice, in
BaTiO3, KNbO3 and PbTiO3. Read-only, one core, no DFT: every number comes from stored pw.x outputs through p1_path.slopes
and p1_path.coupling, and from stored patterns. Readings, thresholds and the expectation: p2_split_readings.json (written
before this script existed).
  Delta f_e(x) = -e . (s(x) - s(0)) / (AVG2 P_eta), e the soft mode in unit weights. With e_k = mean_O(e) + eps_k:
     A = -eps_A ds_A, B = -eps_B ds_B, cage = -sum_O eps_O ds_O   (unchanged by a uniform shift of the pattern: the same
                                                                   in unit and mass weights)
     acoustic = -mean_O(e) sum_k ds_k                              (sum ds = -Delta C44: the only convention-dependent part)
  kappa = c2/beta^2 from Delta f_e = c2 x^2 + c4 x^4 and d_B = u_B - mean_O(u) = beta x + beta3 x^3 (four backgrounds);
  kappa_BO the same for the B and cage parts only.
  python -u p2_split.py --flexo DIR (22_flexo) --readings JSON --out NEW_DIR
"""
import argparse
import json
import os
import sys

import numpy as np

import p1_path as PP
from bto_common import EV_A3_GPA, MASS as BTO_MASS, provenance

XS = (0.0, 0.5, 0.75, 1.0)
GHOSEZ = {"BTO": 0.52, "PTO": 0.77}
PARTS = ("A", "B", "cage")


def dAB(u):
    u = np.asarray(u, float); o = u[2:].mean()
    return float(u[0] - o), float(u[1] - o)


def fit_even(x, y):
    x = np.asarray(x, float)
    return np.linalg.lstsq(np.vstack([x**2, x**4]).T, np.asarray(y, float), rcond=None)[0]


def fit_odd(x, y):
    x = np.asarray(x, float)
    return np.linalg.lstsq(np.vstack([x, x**3]).T, np.asarray(y, float), rcond=None)[0]


def frames_done(fr):
    if not os.path.exists(os.path.join(fr, "order.txt")):
        return False
    for lab in open(os.path.join(fr, "order.txt")).read().split():
        f = os.path.join(fr, lab, "scf.out")
        if not os.path.exists(f) or "JOB DONE" not in open(f, errors="replace").read():
            return False
    return True


def load_bto(W):
    feff = json.load(open(os.path.join(W, "feff_dft", "frames_meta.json")))
    ref = {}
    for d in ("direct720", "direct720m"):
        ref.update(PP.slopes(os.path.join(W, d)))
    SR = json.load(open(os.path.join(W, "strainS", "frames", "strain_results.json")))
    K = json.load(open(os.path.join(W, "strain_readings.json")))
    Ps = feff["P_s"]; tags = ("P0", "Ps050", "Ps075", "Ps"); bg = {}
    for t, x in zip(tags, XS):
        v = feff["backgrounds"][t]
        bg[t] = dict(x=x, xP=float(v[0]) / Ps, u=np.array(v[1:6], float), r=ref.get(t), stored=SR["dense"][str(x)]["fe"],
                     stored_tol="G1_bto_stored_V", published=K["published"].get(f"{t}_fe"))
    return dict(key="BTO", name="BaTiO3", e=np.array(feff["soft_mode"], float), Pe=feff["P_eta"], c_com=feff["c_com"],
                mass=np.array([BTO_MASS[s] for s in ("Ba", "Ti", "O", "O", "O")], float), bg=bg, tags=tags, low=None,
                src="dense N = 8 frames (direct720, direct720m) on the stored pattern")


def load_ox(X, mat):
    D = os.path.join(X, mat)
    mm = json.load(open(os.path.join(D, "meta", "frames_meta.json"))); res = json.load(open(os.path.join(D, "bulk_results.json")))
    ox = json.load(open(os.path.join(X, "oxides.json")))["materials"][mat]
    sl = PP.slopes(os.path.join(D, "frames"))
    tags = ("Z0", "H", "Q", "F"); pj = {t: json.load(open(os.path.join(D, t, "path.json"))) for t in tags}
    P0 = pj["F"]["P"]; bg = {}
    for t, x in zip(tags, XS):
        bg[t] = dict(x=x, xP=pj[t]["P"] / P0, u=np.array(pj[t]["u"], float), r=sl.get(t), stored=res["couplings"][t]["fe"],
                     stored_tol="G1_ox_V", published=None)
    low = None; lt = ("X012", "X025", "X037"); fl = os.path.join(D, "frames_lowP")
    if frames_done(fl) and all(os.path.exists(os.path.join(D, t, "path.json")) for t in lt):
        sll = PP.slopes(fl); low = {}
        for t in lt:
            p = json.load(open(os.path.join(D, t, "path.json")))
            low[t] = dict(x=p["P"] / P0, u=np.array(p["u"], float), r=sll[t])
    sp = list(ox["mass"].keys()); m = ox["mass"]
    return dict(key=mat, name=ox["name"], e=np.array(mm["soft_mode"], float), Pe=mm["P_eta"], c_com=mm.get("c_com"),
                mass=np.array([m[sp[0]], m[sp[1]], m["O"], m["O"], m["O"]], float), bg=bg, tags=tags, low=low,
                src=f"ox/{mat}/frames on the relaxed backgrounds Z0, H, Q, F")


def parts(M, r, r0):
    """the split of f_e(r) - f_e(r0) for material M"""
    e, den = M["e"], PP.AVG2 * M["Pe"]
    eO = e[2:].mean(); eps = e - eO; c = -float(M["mass"] @ e) / float(M["mass"].sum())
    ds = np.array(r["s"], float) - np.array(r0["s"], float)
    out = dict(A=-eps[0] * ds[0] / den, B=-eps[1] * ds[1] / den, cage=-float(eps[2:] @ ds[2:]) / den,
               ac_unit=-eO * ds.sum() / den, ac_mass=-(eO + c) * ds.sum() / den, dsum=float(ds.sum()))
    out["dfe_unit"] = PP.coupling(e, r["s"], r["s_se"], M["Pe"])[0] - PP.coupling(e, r0["s"], r0["s_se"], M["Pe"])[0]
    out["dfe_mass"] = PP.coupling(e + c, r["s"], r["s_se"], M["Pe"])[0] - PP.coupling(e + c, r0["s"], r0["s_se"], M["Pe"])[0]
    out["dC44_GPa"] = float(r["C44"] - r0["C44"]); out["c"] = c
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--flexo", required=True); ap.add_argument("--readings", required=True); ap.add_argument("--out", required=True)
    o = ap.parse_args()
    if os.path.exists(o.out):
        sys.exit(f"{o.out} exists: results are never overwritten -- stop")
    K = json.load(open(o.readings)); th = K["thr"]
    print(provenance(None))
    W = o.flexo; X = os.path.join(W, "ox")
    MS = [load_bto(W), load_ox(X, "KNO"), load_ox(X, "PTO")]
    R = dict(prov=provenance(None), inputs=vars(o), readings_file=o.readings, materials={})
    lines = []

    def say(s):
        lines.append(s); print(s)

    # ------------------------------------------------------------------------------------------------ gates
    print("\n== gates")
    ok = True; S = {}
    for M in MS:
        bad = []
        miss = [t for t in M["tags"] if M["bg"][t]["r"] is None or M["bg"][t]["r"].get("incomplete")]
        if miss:
            print(f"CHECK G1 {M['name']}: frame sets missing or incomplete: {', '.join(miss)} -> FAIL"); ok = False; continue
        f = {t: PP.coupling(M["e"], M["bg"][t]["r"]["s"], M["bg"][t]["r"]["s_se"], M["Pe"])[0] for t in M["tags"]}
        dev = max(abs(f[t] - M["bg"][t]["stored"]) for t in M["tags"])
        pub = [abs(f[t] - M["bg"][t]["published"]) for t in M["tags"] if M["bg"][t]["published"] is not None]
        g1 = dev <= th[M["bg"][M["tags"][0]]["stored_tol"]] and all(p <= th["G1_bto_published_V"] for p in pub)
        print(f"CHECK G1 {M['name']}: f_e on {len(M['tags'])} backgrounds from {M['src']}; largest difference from the stored "
              f"couplings {dev:.1e} V" + (f", from the published values {max(pub):.1e} V" if pub else "") + f" -> {'PASS' if g1 else 'FAIL'}")
        r0 = M["bg"][M["tags"][0]]["r"]; S[M["key"]] = {t: parts(M, M["bg"][t]["r"], r0) for t in M["tags"]}
        idv = max(max(abs(sum(p[k] for k in PARTS) + p["ac_unit"] - p["dfe_unit"]), abs(sum(p[k] for k in PARTS) + p["ac_mass"] - p["dfe_mass"]))
                  for p in S[M["key"]].values())
        c44 = max(abs(-p["dsum"] * EV_A3_GPA - p["dC44_GPa"]) for p in S[M["key"]].values())
        cc = abs(S[M["key"]][M["tags"][0]]["c"] - M["c_com"]) if M["c_com"] is not None else 0.0
        g2 = idv <= th["G2_identity_V"] and c44 <= th["G2_C44_GPa"] and cc <= 1e-9
        print(f"CHECK G2 {M['name']}: the split adds up in unit and mass weights (largest residual {idv:.1e} V); sum of the slope "
              f"changes = -Delta C44 ({c44:.1e} GPa); mass-centre shift equals the stored c_com ({cc:.1e}) -> {'PASS' if g2 else 'FAIL'}")
        xs = max(abs(M["bg"][t]["xP"] - M["bg"][t]["x"]) for t in M["tags"])
        g3 = xs <= th["G3_x"]; xl = ", ".join("%g" % M["bg"][t]["x"] for t in M["tags"])
        print(f"CHECK G3 {M['name']}: backgrounds at x = {xl} (largest |P/P0 - x| {xs:.1e}) -> {'PASS' if g3 else 'FAIL'}")
        ok = ok and g1 and g2 and g3
    if not ok:
        print("\nSPLIT CHECK FAILED -- no readings")
        os.makedirs(o.out); json.dump(dict(R, failed=True), open(os.path.join(o.out, "split_results.json"), "w"), indent=1, default=float)
        sys.exit(1)

    # ------------------------------------------------------------------------------------------------ the split
    print("\n== the split of Delta f_e(x) (V); A, B and cage are the same in unit and mass weights, the acoustic part is not")
    print("   material  x      Delta f_e(unit)  A        B        cage     acoustic(unit)  acoustic(mass)  Delta f_e(mass)  "
          "d_A (A)   d_B (A)")
    T = {}
    for M in MS:
        k = M["key"]; rows = []
        for t in M["tags"]:
            p = S[k][t]; dA, dB = dAB(M["bg"][t]["u"])
            rows.append(dict(t=t, x=M["bg"][t]["x"], dA=dA, dB=dB, **{q: p[q] for q in ("dfe_unit", "dfe_mass", "ac_unit", "ac_mass") + PARTS}))
            print(f"   {M['name']:8s}  {M['bg'][t]['x']:4.2f}   {p['dfe_unit']:+.4f}          {p['A']:+.4f}  {p['B']:+.4f}  {p['cage']:+.4f}  "
                  f"{p['ac_unit']:+.4f}         {p['ac_mass']:+.4f}         {p['dfe_mass']:+.4f}          {dA:+.4f}   {dB:+.4f}")
        x = [r["x"] for r in rows]
        c2, c4 = fit_even(x, [r["dfe_unit"] for r in rows]); pc = {q: fit_even(x, [r[q] for r in rows]) for q in PARTS}
        b1, b3 = fit_odd(x, [r["dB"] for r in rows])
        T[k] = dict(name=M["name"], rows=rows, c2=c2, c4=c4, parts2={q: float(pc[q][0]) for q in PARTS}, beta=b1, beta3=b3,
                    kappa=c2 / b1**2, kappa_BO=(pc["B"][0] + pc["cage"][0]) / b1**2, dAdB=rows[-1]["dA"] / rows[-1]["dB"],
                    share={q: rows[-1][q] / rows[-1]["dfe_unit"] for q in PARTS},
                    share_ac={c: rows[-1][f"ac_{c}"] / rows[-1]["dfe_unit"] for c in ("unit", "mass")})
        print(f"   {M['name']:8s}  small x: Delta f_e = {c2:+.4f} x^2 {c4:+.4f} x^4 (x^2 parts: A {pc['A'][0]:+.4f}, B {pc['B'][0]:+.4f}, cage "
              f"{pc['cage'][0]:+.4f}); d_B = {b1:.4f} x {b3:+.4f} x^3 A; kappa {T[k]['kappa']:.2f} V/A^2, kappa_BO {T[k]['kappa_BO']:.2f} V/A^2")
        if M["low"]:
            r0 = M["bg"][M["tags"][0]]["r"]
            for t, b in M["low"].items():
                p = parts(M, b["r"], r0); dA, dB = dAB(b["u"])
                print(f"   {M['name']:8s}  {b['x']:4.2f}   {p['dfe_unit']:+.4f}          {p['A']:+.4f}  {p['B']:+.4f}  {p['cage']:+.4f}  "
                      f"{p['ac_unit']:+.4f}         {p['ac_mass']:+.4f}         {p['dfe_mass']:+.4f}          {dA:+.4f}   {dB:+.4f}   (low P, reported)")

    # ------------------------------------------------------------------------------------------------ readings
    print()
    for M in MS:
        k = M["key"]; sA = T[k]["share"]["A"]
        v = "A SITE MINOR" if abs(sA) <= th["S1_minor"] else "A SITE OPPOSES" if sA <= -th["S1_minor"] else "A SITE CONTRIBUTES"
        say(f"READING S1 ({M['name']}): Delta f_e(P0) {T[k]['rows'][-1]['dfe_unit']:+.4f} V = A {sA:+.0%} + B {T[k]['share']['B']:+.0%} + cage "
            f"{T[k]['share']['cage']:+.0%} + acoustic {T[k]['share_ac']['unit']:+.0%} (unit weights; mass weights {T[k]['share_ac']['mass']:+.0%}) -> {v}")
        T[k]["S1"] = v
    q = T["PTO"]["kappa"] / T["BTO"]["kappa"]; lo, hi = th["S2_same"]
    v2 = ("SAME Ti-O RESPONSE (HOW P IS CARRIED EXPLAINS f2)" if lo <= q <= hi else "WEAKER IN PbTiO3" if q <= th["S2_weaker"]
          else "STRONGER IN PbTiO3" if q >= th["S2_stronger"] else "PARTLY WEAKER" if q < lo else "PARTLY STRONGER")
    say(f"READING S2: kappa (coupling change per unit Ti off-centring squared, small P) PbTiO3 {T['PTO']['kappa']:.2f} against BaTiO3 "
        f"{T['BTO']['kappa']:.2f} V/A^2: ratio {q:.2f} (expected about 0.38) -> {v2}")
    qb = T["PTO"]["kappa_BO"] / T["BTO"]["kappa_BO"]; lo, hi = th["S3_same"]
    v3 = ("THE Ti-O CAGE RESPONDS THE SAME (THE DIFFERENCE IS ON THE A SITE)" if lo <= qb <= hi else "THE Ti-O CAGE ITSELF RESPONDS LESS"
          if qb <= th["S3_less"] else "BOTH")
    say(f"READING S3: kappa_BO (B site and cage only) PbTiO3 {T['PTO']['kappa_BO']:.2f} against BaTiO3 {T['BTO']['kappa_BO']:.2f} V/A^2: "
        f"ratio {qb:.2f} -> {v3}")
    say(f"READING S4 (reported): KNbO3 against BaTiO3 (Nb against Ti): kappa {T['KNO']['kappa']:.2f} against {T['BTO']['kappa']:.2f} "
        f"(ratio {T['KNO']['kappa'] / T['BTO']['kappa']:.2f}), kappa_BO ratio {T['KNO']['kappa_BO'] / T['BTO']['kappa_BO']:.2f}; d_A/d_B at P0: "
        + ", ".join(f"{T[k]['name']} {T[k]['dAdB']:.2f}" + (f" (cubic soft mode {GHOSEZ[k]:.2f})" if k in GHOSEZ else "") for k in ("BTO", "KNO", "PTO")))
    R["materials"] = T; R["lines"] = lines; R["failed"] = False; R["S2"] = dict(ratio=q, verdict=v2); R["S3"] = dict(ratio=qb, verdict=v3)
    os.makedirs(o.out)
    json.dump(R, open(os.path.join(o.out, "split_results.json"), "w"), indent=1, default=float)
    print(f"\n== written: {o.out}/split_results.json")


if __name__ == "__main__":
    main()
