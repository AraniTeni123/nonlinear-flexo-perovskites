#!/usr/bin/env python3
"""Writes wall_procedure.json (the common wall procedure) with the time read from the clock; refuses to overwrite.
   make_wall_procedure.py OUT.json [--draft]"""
import json
import os
import sys
import time

out = sys.argv[1]; draft = "--draft" in sys.argv
if os.path.exists(out):
    sys.exit(f"STOP: {out} exists (never overwritten)")
try:
    import datetime
    from zoneinfo import ZoneInfo
    now = datetime.datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M IST")
except Exception:                                   # no zone data: the machine's own clock and zone name
    now = time.strftime("%Y-%m-%d %H:%M %Z")
W = {
 "name": "Common wall procedure: one wall method for BaTiO3, KNbO3, PbTiO3 and CaTiO3",
 "written": (f"{now}, from the clock" + (" (DRAFT for the dry runs, not the frozen file)" if draft else
             ", before any PBEsol wall of KNbO3, PbTiO3 or CaTiO3 exists. It supersedes the version frozen at 01:02 IST (md5 "
             "dd3ea0c58147) after the decision of 01:30 IST to make every main cell PBEsol (protocol amendment A2): the main "
             "cells' functional, the wall folders and the registrations paragraph changed; the model, the rules and the "
             "readings are the same (the code: see supersedes)")),
 "supersedes": {"written": "2026-11-28 01:02 IST", "md5": "dd3ea0c58147",
                "change": "KNbO3, PbTiO3 and CaTiO3 main cells LDA -> PBEsol (own lattice constant); their common walls are "
                          "PBEsol walls in prot/<cell>/wall; the LDA walls at Ref. DS22's cells are read as registered on 27 Nov",
                "code": "wall_common.py (the model, md5 1fe0e7e5bbcd) and wall_inputs.py (7360b79f2bea) unchanged; wall_read.py "
                        "changed only in where the walls are found (prot/<cell>/wall), the context they are read in (the "
                        "protocol's PBEsol cell) and the listing of the LDA walls (24f33f39b27d -> e2b5aa9873e9); wall_read.pbs "
                        "and wall_submit.sh only in the main cells' names",
                "withdrawn": "a version frozen at 02:00 IST (md5 9aa55b5dab38) said 'the code are the same', which is wrong for "
                             "wall_read.py; it was withdrawn before release, never installed, and is kept in "
                             "send/2026-11-28_history_0200"},
 "asked": "27 Nov 23:37 IST: 'the wall analysis should also be same all materials should be treated the same'",
 "principle": [
  "Every main cell (PBEsol for all four materials: BaTiO3 at 3.984 A, KNbO3, PbTiO3 and CaTiO3 at their own relaxed cubic "
  "lattice constants) gets test E's walls: AO and BO2 centred, 6+6 and 8+8 cells, "
  "and the AO 8+8 wall relaxed again without symmetry (Ising check). Each wall is built, relaxed and certified with test E's "
  "own scripts and amendments 1-4 (wallE_build, wallE_analysis, wallE_amend2, the Newton jump), the material entering only "
  "through its constants.",
  "The prediction is made the way BaTiO3's was (item F v2, 23 Nov): the continuum wall model of wall_model_v2.py, run by "
  "wall_common.py with the material's own inputs from the common protocol (seven polarizations at N = 8, the N = 6-16 "
  "dispersion, the long-wavelength C44, the relaxed path's turning/nonlinear split, the domain pattern), over AO/BO2, "
  "6+6/8+8, four widths and four kernels. The prediction is the relaxed-path sum rule; the null is the turning-only "
  "(bilinear) coupling, Delta_E = 0.",
  "The thresholds are test E's choices written as rules (below). On BaTiO3's item F inputs the rules give exactly test "
  "E's 0.08 / 0.04 / 0.119-0.159 / 0.02 / 0.01 V, and wall_common.py reproduces all 256 model walls of wall_model_v2 "
  "to 0.0 V (regression, wall_common.py --regress).",
  "A material's prediction is computed and frozen by wall_inputs.py as soon as the protocol's bulk data of its main cell "
  "are complete (B1, B2, the seven paths, the Born charges); the walls are read against it. The rules and the code are "
  "frozen here, before any oxide wall number is read, so the order in which walls and bulk data finish does not matter."],
 "model": {
  "code": "wall_common.py (wall_model_v2.py with the constants read from the inputs; identical algorithm)",
  "inputs": {
   "a_A, P0_C_m2": "the main cell's lattice constant and P0 (protocol, F background)",
   "C44_P0_Pa, C44_0_Pa": "long-wavelength C44(k) at P0 and at P = 0 (B2: C/N^2 fit over N = 6-16)",
   "KF": "-(C/f_inf)/(4 pi^2) of the soft-mode coupling's dispersion f_e(0; N) = f_inf + C/N^2 (B2), in a^2",
   "KC": "-(C/C44_inf)/(4 pi^2) of C44(k) at P0, C44(N) = C44_inf + C/N^2 (N = 6-16)",
   "LWB, LWN": "B2's long-wavelength factors of f_e(0) and of Delta f_e(P0) (BaTiO3 item F: 0.662/0.6036 and 1.076)",
   "F_SOFT": "the long-wavelength soft-mode coupling at P = 0 (B2's f_inf; BaTiO3 item F: -0.662 V)",
   "fixed_c2_c4": "B1's seven-background shape at N = 8 (reported model 'fixed mode' only)",
   "bil, nl": "relaxed-path coupling split on the seven backgrounds at N = 8: turning f(t(P); s(0)) and nonlinear "
              "f(t(P); s(P) - s(0)), t the path tangent du/dP (gate: they add up to the protocol's f_t to 1e-12 V)",
   "f_dom_Ps": "bilinear coupling of the P0 domain pattern, f(U(P0) P_eta / P0; s(0)) at N = 8 (times LWB in the model)",
   "U, P": "the seven backgrounds' patterns (AO-layer sum for the polar term of the unit-weight cells)",
   "xi_min_a": "Ref. DS22's Landau half-width (Table II, Eq. (10)) scaled by P0_DS22/P0 (it goes as 1/P0), in units of a, "
               "to 0.05 a; widths xi_min x (1, 1.4, 1.875, 2.5) (BaTiO3: 0.4, 0.56, 0.75, 1.0 a)"},
  "negative_K": "a negative KF or KC (a coupling or C44 growing with k) keeps the same first-order term as (1 + |K| q^2)"},
 "rules": {
  "sign": "a negative prediction is read in the mirrored frame (every Delta_E times the sign of the prediction)",
  "grid": "g = 10^(floor(log10 |prediction|) - 1) (BaTiO3: 0.01 V); the prediction quoted to g/10",
  "R1_hi": "midpoint between the null's largest and the prediction's smallest Delta_E over all model walls with the "
           "modulus off by 15% (null max + 0.15|f_eff null|, prediction min - 0.15|f_eff pred|), to g (BaTiO3: 0.0814 -> 0.08)",
  "R1_lo": "midpoint between the null's largest Delta_E with the modulus off by 5% and by 15%, to g (BaTiO3: 0.0377 -> 0.04)",
  "R1q": "prediction +- S to g, S = half the prediction's range over the model walls + its change with the modulus off by "
         "5% + the C44(P) change (8+8, second width, Lorentz, AO) + the largest polar-cell term + the largest AO-BO2 "
         "difference at 8+8 (BaTiO3: 0.0175 -> 0.02, R1q 0.119-0.159)",
  "R3": "1.5 x the model's largest |f_eff(6+6) - f_eff(8+8)| (all models, centres, widths, kernels), rounded up to g "
        "(BaTiO3: 0.018 -> 0.02)",
  "R4": "1.5 x the larger of the model's largest |f_eff(AO) - f_eff(BO2)| at 8+8 and Ref. DS22's |AO - BO2| (unit "
        "weights), rounded up to g (BaTiO3: 0.0075 -> 0.01)",
  "discrimination": "reported with the frozen prediction: DISCRIMINATING when the null with the modulus off by 15% stays "
                    "below R1_hi and the prediction above it, and the null with 5% below R1_lo; otherwise WEAK TEST"},
 "readings": {
  "R0": "per wall, test E's validity checks with amendments 1-2 (convergence, offset stable to 1e-4 A, domains saturated "
        "within 1%, symmetry, geometry, R0b, same DFT setup as the main cell's frames); a wall failing R0 is not read",
  "R1": "mean Delta_E of AO8 and BO8 (both R0-valid): beyond R1_hi NONLINEAR COUPLING CONFIRMED; within R1_lo NO NONLINEAR "
        "COUPLING; else AMBIGUOUS",
  "R1q": "inside R1q AGREES WITH THE BULK PREDICTION; between R1_hi and R1q NONLINEAR BUT BELOW THE PREDICTION; beyond R1q "
         "LARGER THAN PREDICTED",
  "R3": "|f_eff(6+6) - f_eff(8+8)| <= R3 per centre (size)",
  "R4": "|f_eff(AO8) - f_eff(BO8)| <= R4 (centre); from AO6/BO6 if the 8+8 pair cannot be read for R0 reasons (amendment 1)",
  "R5": "reported: f_eff of each wall against Ref. DS22's wall of the same centre; offsets against the predicted and null ones",
  "RN": "AO8 relaxed again without symmetry, exactly as test E's AO8nosym: R0's Ising check (|P_x|, |P_z| < 0.02 P0 at the "
        "wall centre) with amendment 4 (25 Nov 23:14): the sideways polarization classified at fixed reading points by its "
        "rule (DOMAINS ROTATING / WALL-LOCALISED / MIXED), the stop rules, and NOT TESTABLE IN THIS CELL when the domains "
        "rotate; R1-R4 are read from the symmetric walls",
  "PR7": "reported: -C44 lambda(P0) of the walls' domain pattern against the bulk P0 pattern (mass-weight bookkeeping)",
  "steps": "reported: the A- and B-column steps across the wall and the shortfall against the null (notes v2, Sec. 11.1)"},
 "registrations": {
  "BaTiO3": "test E's readings (23 Nov; read 26 Nov) stand. The common procedure re-reads its walls against BTO_PBEsol_main's "
            "prediction as a consistency check, not a test.",
  "KNbO3, PbTiO3": "their LDA walls at Ref. DS22's cells (22_flexo/ox/MAT/wall: AO6 since 27 Nov; BO6, AO8, BO8 if run with "
                   "the 27 Nov scripts) are read as registered on 27 Nov (p2_readings.json, p2_full_readings.json, against "
                   "ox/MAT/wall_constants.json) and listed with Ref. DS22's wall of the same centre: the LDA comparison with "
                   "Ref. DS22. The common readings above are those of the PBEsol walls of the main cells and are the ones "
                   "compared across materials.",
  "CaTiO3": "the common procedure only."},
 "DS22": {
  "source": "Dieguez & Stengel, Phys. Rev. X 12, 031002 (2022), arXiv:2201.12561: Table I (P0), Table II (xi, Eq. (10)), "
            "Table IV (f_eff of the DFT walls and of their model, unit weights)",
  "BTO": {"P0_C_m2": 0.188, "xi_A": 2.204, "AO_unit_V": -0.203, "BO2_unit_V": -0.198, "model_unit_V": -0.283},
  "KNO": {"P0_C_m2": 0.205, "xi_A": 2.303, "AO_unit_V": -0.676, "BO2_unit_V": -0.670, "model_unit_V": -0.793},
  "PTO": {"P0_C_m2": 0.578, "xi_A": 2.855, "AO_unit_V": -0.395, "BO2_unit_V": -0.400, "model_unit_V": -0.628},
  "CTO": {"P0_C_m2": 0.508, "xi_A": 2.463, "AO_unit_V": -0.409, "BO2_unit_V": -0.454, "model_unit_V": -0.681}},
 "R0_thresholds": {"R0_offset_A": 1e-4, "R0_saturation": 0.01, "R0_symmetry_A": 1e-5, "R0_symmetry_unenforced_A": 1e-4,
                   "R0_rotation": 0.02, "R0_geometry_A": 0.5, "R0b_offset_A": 1e-4, "R0_ising": 0.02},
 "walls": {"AO6": "6+6, AO centred", "BO6": "6+6, BO2 centred", "AO8": "8+8, AO centred", "BO8": "8+8, BO2 centred",
           "AO8nosym": "the AO8 wall relaxed again without symmetry, after AO8 has converged",
           "folders": "BaTiO3 22_flexo/wallE/<WALL> (test E); KNbO3, PbTiO3, CaTiO3 22_flexo/prot/<cell>/wall/<WALL> (built by the "
                      "wall job of the common procedure from the main cell's own PBEsol data)"},
}
json.dump(W, open(out, "x"), indent=1)
print(f"wrote {out} ({now})")
