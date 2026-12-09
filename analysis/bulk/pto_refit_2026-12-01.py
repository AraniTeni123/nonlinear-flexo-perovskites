# PbTiO3 refit (post-hoc check; planned 19:09 IST 1 Dec 2026). Couplings: recorded 19:10 IST 1 Dec 2026 (direct:N8).
import numpy as np
d = {  # x, f_e (unit), se, f_e (mass)
 "Z0": (0.0, -1.085691577903731, 0.00013532188139194124, -4.005543831978291),
 "X012": (0.11999999999999997, -1.0599900784901346, 0.00010158882754327364, -3.9799548977722),
 "X025": (0.24999999999999994, -0.9796270455160632, 0.0001904326401005572, -3.9000393668154576),
 "X037": (0.36999999999999994, -0.8704674142280409, 8.524583045838204e-05, -3.792452788286214),
 "H": (0.5, -0.7262062738100361, 0.0001212235503975569, -3.6501156617026185),
 "Q": (0.7499999999999998, -0.41330416237381007, 0.00015508822408338873, -3.3460162432285854),
 "F": (1.0, -0.09268128402723974, 0.000297305309031358, -3.03833555104177),
 "X115": (1.1499999999999997, 0.09035655904407734, 0.00010282907126327886, -2.863707639632015),
 "X130": (1.2999999999999998, 0.2608503816598041, 0.0002527222171377567, -2.703038879925832),
 "X145": (1.45, 0.41778562141243886, 0.00010636907214457268, -2.5571891154078594)}
seven = ["Z0", "X012", "X025", "X037", "H", "Q", "F"]; ten = seven + ["X115", "X130", "X145"]
def fit(names, pw, w):
    x = np.array([d[n][0] for n in names]); y = np.array([d[n][w] - d["Z0"][w] for n in names])
    A = np.vstack([x**p for p in pw]).T; c, *_ = np.linalg.lstsq(A, y, rcond=None); r = y - A @ c
    dof = len(x) - len(pw); s2 = (r @ r) / dof if dof > 0 else np.nan; cov = s2 * np.linalg.inv(A.T @ A)
    return c, np.sqrt(np.diag(cov)), np.abs(r).max(), r
for w, lab in ((1, "unit"), (3, "mass")):
    print(f"== {lab} weights")
    for name, names, pw in (("(a) x2+x4, seven", seven, (2, 4)), ("(b) x2+x4, ten", ten, (2, 4)), ("(c) x2+x4+x6, ten", ten, (2, 4, 6))):
        c, se, rmax, r = fit(names, pw, w)
        print(f"   {name}: " + ", ".join(f"c{p} {ci:+.4f}({si:.4f})" for p, ci, si in zip(pw, c, se)) + f"; largest residual {rmax:.4f} V")
        if name.startswith("(a)"):
            for n in ("X115", "X130", "X145"):
                x = d[n][0]; pred = sum(ci * x**p for p, ci in zip(pw, c)); act = d[n][w] - d["Z0"][w]
                print(f"      extrapolated to {n} (x {x:.2f}): {pred:+.4f}, computed {act:+.4f}, error {act - pred:+.4f} V")
# unit-weight zero crossing from the computed points (linear in x^2 between F and X115)
x1, f1 = d["F"][0], d["F"][1]; x2, f2 = d["X115"][0], d["X115"][1]
X2 = x1**2 + (0 - f1) / (f2 - f1) * (x2**2 - x1**2); print(f"unit-weight f_e = 0 near x = {X2**0.5:.4f} (P = {X2**0.5 * 0.5955:.3f} C/m^2), linear in x^2 between F and X115")
c, se, rmax, r = fit(ten, (2, 4, 6), 1); xs = np.linspace(0, 1.45, 2901); f = d["Z0"][1] + c[0]*xs**2 + c[1]*xs**4 + c[2]*xs**6
print(f"(c) unit: f_e = 0 at x = {xs[np.argmin(abs(f))]:.4f}; d f_e/dx monotonic on [0, 1.45]: {bool(np.all(np.diff(f) > 0))}")
