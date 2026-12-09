"""Independent recomputation of the LDA PbTiO3 AO8 wall reading from the raw pw.x output (own parser; only the frozen
constants are read from wall_constants.json). Definitions as registered for test E: offset = u(cell 4) - u(cell 12),
u = unit-weight mean y-displacement of the AO-centred local cell (AO plane weight 1, the two BO2 half-planes 0.5);
P0 = half the difference of the two cells' Z_yy-weighted polarizations; f_eff = -C44 offset / (2 P0);
f_dom from the domain pattern (3 cells nearest each domain centre) on the frozen s0 and P_eta, times LW_bilinear;
Delta_E = f_eff - f_dom / 2."""
import json, re, sys
import numpy as np
W = sys.argv[1]; K = json.load(open(f"{W}/wall_constants.json"))
a = K["a_A"]; N = 16; OM = a ** 3; E2C = 16.02176634; RY_AU = 13.605693122994 / 0.529177210903
B = K["born"]; Z = np.array([B["A"], B["B"], B["O_perp"], B["O_par"], B["O_perp"]])      # order A, B, Oz, Oy, Ox (y charges)
basis = np.array([[0, 0, 0], [.5, .5, .5], [.5, .5, 0], [.5, 0, .5], [0, .5, .5]])
ideal = np.array([(np.array([c, 0, 0]) + basis[k]) * a for c in range(N) for k in range(5)]); bidx = np.tile(np.arange(5), N)
t = open(f"{W}/relax.out.2", errors="replace").read()
blocks = re.findall(r"ATOMIC_POSITIONS\s*\(angstrom\)\s*\n((?:.*\n){80})", t)
pos = np.array([[float(x) for x in l.split()[1:4]] for l in blocks[-1].splitlines()])
sym = [l.split()[0] for l in blocks[-1].splitlines()]
assert sym[:5] == ["Pb", "Ti", "O", "O", "O"] and len(pos) == 80, sym[:5]
k = t.rfind("Forces acting on atoms"); F = np.array([[float(v) for v in m] for m in re.findall(r"atom\s+\d+\s+type\s+\d+\s+force\s+=\s+(\S+)\s+(\S+)\s+(\S+)", t[k:])[:80]]) * RY_AU
dy = pos[:, 1] - ideal[:, 1]; dy -= a * np.round(dy / a)
xa = ideal[:, 0] / a; is_ao = np.isin(bidx, (0, 4))
def cell(c, w_at=None):
    d = np.mod(xa - c + N / 2, N) - N / 2
    w = np.where((np.abs(d) < 1e-9) & is_ao, 1.0, np.where((np.abs(np.abs(d) - .5) < 1e-9) & ~is_ao, .5, 0.0))
    assert abs(w.sum() - 5) < 1e-9
    return float(w @ dy / w.sum()), float((w * Z[bidx]) @ dy / OM) * E2C
u4, P4 = cell(4); u12, P12 = cell(12)
off = u4 - u12; P0 = 0.5 * (P4 - P12); feff = -K["C44_Pa"] * off * 1e-10 / (2 * P0)
out = []
for sgn, xc in ((1, 4), (-1, 12)):
    cs = sorted(range(N), key=lambda c: abs(((c + .25) - xc + N / 2) % N - N / 2))[:3]
    for c in cs:
        v = dy[c * 5:(c + 1) * 5]; out.append(sgn * (v - v.mean()))
Ud = np.mean(out, axis=0); PU = float(Z @ Ud) / OM; pd = Ud * K["P_eta"] / PU
fdom = K["LW_bilinear"] * (-float(pd @ np.array(K["s0"])) / (0.5 * K["P_eta"]))
dE = feff - fdom / 2
print(f"final positions: block {len(blocks)} of relax.out.2; max |F| {np.linalg.norm(F, axis=1).max():.2e} eV/A")
print(f"offset {off:+.6f} A; P0 {P0:.4f} C/m^2; f_eff {feff:+.4f} V; f_dom {fdom:+.4f} V; Delta_E {dE:+.4f} V")
print(f"domain pattern {np.round(Ud, 5).tolist()}")
r = json.load(open(f"{W}/wall_readings_1.json"))
print("stored:", {k_: r.get(k_) for k_ in ("offset_A", "P0_C_m2", "feff_V", "f_dom_V", "Delta_E_V")} if "offset_A" in r else list(r.keys())[:20])
