# f2 from the bond-rotation (pair-spring) term, literature inputs only (Ghosez, Cockayne, Waghmare, Rabe, PRB 60, 836 (1999))
import numpy as np
HAB = 27.211386 / 0.529177**2            # eV/A^2 per Ha/bohr^2
M = dict(Ba=137.327, Pb=207.2, Ti=47.867, O=15.999)
D = {  # a (A); Born charges A, B, O_perp, O_par; eigenvector (A, B, O_perp, O_perp, O_par); B-O SR IFC (par, perp) Ha/bohr^2; DD (par, perp)
 "BaTiO3": dict(a=4.00, A="Ba", Z=(2.74, 7.32, -2.14, -5.78), eta=(0.0178, 0.6631, -0.2842, -0.2842, -0.6311), sr=(-0.2231, 0.0218), dd=(0.2325, -0.0430), P0=0.27),
 "PbTiO3": dict(a=3.97, A="Pb", Z=(3.87, 7.04, -2.57, -5.76), eta=(0.2314, 0.4024, -0.4792, -0.4792, -0.5704), sr=(-0.1877, 0.0239), dd=(0.1865, -0.0417), P0=0.60)}
for k, d in D.items():
    m = np.array([M[d["A"]], M["Ti"], M["O"], M["O"], M["O"]]); e = np.array(d["eta"]) / np.sqrt(m)
    Zv = np.array([d["Z"][0], d["Z"][1], d["Z"][2], d["Z"][2], d["Z"][3]]); Z0 = float(Zv @ e); Om = d["a"]**3
    kpar, kperp = -d["sr"][0], -d["sr"][1]                     # springs from SR IFCs (F = -C u: k = -C_offdiag)
    rot = (kpar - kperp) * HAB                                   # phi'' - phi'/r, eV/A^2
    eB, eOp = e[1], e[2]
    L2 = 3 * (eB + eOp) * (eB - eOp)**2 * rot                    # eV/A^2 per amplitude^2
    f2 = (Om / Z0)**2 * L2 / Z0 / 16.02176634**2                 # V m^4/C^2
    A0 = d["P0"] / 16.02176634 * Om / Z0; dlt = (eB - eOp) * A0
    drot = 1.5 * (dlt / (d["a"] / 2))**2 * rot                   # change of the transverse B-O_x spring at P0 by rotation, eV/A^2
    ddp = -d["dd"][1] * HAB                                       # dipolar part of that spring, eV/A^2 (k = -C)
    print(f"{k}: Z0 {Z0:.4f}, e_B+e_Operp {eB + eOp:+.4f}, Ti-O shift at P0 {dlt:.4f} A; rotation-term f2 {f2:+.3f} V m^4/C^2; "
          f"transverse Ti-O_x spring change at P0: rotation {drot:.3f} eV/A^2, dipolar part {ddp:.3f} eV/A^2 (x0.77 if Z*_Ti,yy drops 23%: {ddp * 0.23:.3f})")
