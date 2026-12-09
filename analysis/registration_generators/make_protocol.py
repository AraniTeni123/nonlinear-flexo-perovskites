#!/usr/bin/env python3
"""Writes pkg/protocol.json, pkg/materials.json and pkg/protocol_readings.json (the common protocol, its per-material
parameters and its bulk readings) with the time read from the clock. Run once; refuses to overwrite."""
import json
import os
import subprocess
import sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pkg")
STAMP = subprocess.run(["date", "-u", "-d", "+5 hours 30 minutes", "+%Y-%m-%d %H:%M IST"], capture_output=True, text=True).stdout.strip()
for f in ("protocol.json", "materials.json", "protocol_readings.json"):
    if os.path.exists(os.path.join(OUT, f)):
        sys.exit(f"{f} exists: never overwritten")

X7 = [0.0, 0.12, 0.25, 0.37, 0.5, 0.75, 1.0]
BG = {"Z0": 0.0, "X012": 0.12, "X025": 0.25, "X037": 0.37, "H": 0.5, "Q": 0.75, "F": 1.0}
G8 = [4.0e-4, 6.5e-4, 9.0e-4, 1.3e-3]

protocol = {
    "name": "Common protocol, part 1 and supporting study: one definition for every material, functional and cell",
    "written": f"{STAMP}, from the clock, before any calculation under this protocol (asked 27 Nov 23:24 and 23:37 IST: "
               "'every methodology should be same... do it that way'; 'all materials should be treated the same... maintain a "
               "homogeneity, build your scripts accordingly')",
    "principle": [
        "Every material (BaTiO3, KNbO3, PbTiO3, CaTiO3) has a main cell and one or more repeat cells in the other functional. "
        "Every main cell gets the full bulk protocol and the wall protocol; every repeat cell gets the repeat protocol. "
        "Nothing is material-specific except the parameters in materials.json.",
        "The definitions are BaTiO3's (notes v2 and the BaTiO3 scripts named under 'sources'), in their final form: dense grid "
        "(ecutrho 720 Ry) everywhere and DFT-relaxed backgrounds. BaTiO3's 360 Ry frames and their per-atom grid correction "
        "are not part of the protocol (they were the grid artifact, not the method); the 720 Ry grid cells check, for every "
        "material, that no grid part is left.",
        "x = P/P0, with P0 the polarization of the DFT polar minimum of the clamped cubic cell (free relaxation in the 4mm "
        "subspace) and P from the cell's own DFPT Born charges.",
        "A frame computed earlier is used only if this protocol's writer regenerates its input byte for byte from the same "
        "background (gate G3); otherwise it is recomputed.",
        "Readings are fixed in protocol_readings.json (bulk) and wall_procedure.json (walls) before the data they read exist.",
    ],
    "x7": X7,
    "backgrounds": BG,
    "harmonic": {"Ph": 1.0, "Ph050": 0.5,
                 "rule": "the unstable eigenvector of the cubic-point Hessian (the soft mode e) scaled so that P = x P0; not relaxed"},
    "strained": {"S075": 0.75, "S100": 1.0,
                 "rule": "fixed-P minimum at x P0 in the tetragonally strained cell: eps_par = Q11 P^2 along P, eps_perp = Q12 P^2 "
                         "normal to it, Q11 and Q12 of the material's Landau model (materials.json), P = x P0 (BaTiO3: Li, Cross & "
                         "Chen 2005, Q11 0.10, Q12 -0.034 m^4/C^2, as in the strained-frame study of 25 Nov)"},
    "g8": G8,
    "g_rule": "direct frames at chain length N use g = g8 x (8/N)^2: the same displacement amplitude at every N (BaTiO3's N = 6, 10 "
              "frames and the oxides' N = 12 frames); +g levels only (the -g frame is the +g frame shifted by half the chain)",
    "dft": {"ecutrho_Ry": 720, "other_lines": "the cell's reference N = 8 input (namelists, pseudopotentials, smearing, conv_thr); "
            "nat set to 5N; K_POINTS of the reference (1 x 8 x 8 for chains)",
            "cells": {"k": "8 8 8", "verbosity": "high", "conv_thr": 1e-11},
            "relax_tol_eVA": 1e-4},
    "main": {
        "backgrounds": list(BG) + ["Ph", "Ph050", "S075", "S100"],
        "direct": {"8": list(BG) + ["Ph", "Ph050"], "6": ["Z0", "H", "F"], "10": ["Z0", "H", "F"], "12": ["Z0", "H", "F"],
                   "16": ["Z0", "F"]},
        "direct_source": "BaTiO3's frame inventory (feff_dft/frames_meta.json): N = 8 on P0, Ps012, Ps025, Ps037, Ps050, Ps075, Ps, Ph, "
                         "Ph050; N = 6, 10, 12 on P0, Ps050, Ps; N = 16 on P0, Ps. The protocol's plan step compares this list with "
                         "the stored BaTiO3 inventory on the cluster and prints any difference.",
        "testD": {"bgs": ["H", "Q", "F"], "axes": ["x", "z"], "N": 8,
                  "rule": "the relaxed y pattern turned by the cubic four-fold rotation that takes y to x (y to z); wave u_y = A sin kx "
                          "and readout unchanged (p1_tensor.py)"},
        "strain_frames": {"bgs": ["S075", "S100"], "N": 8, "clamped_partners": {"S075": "Q", "S100": "F"}},
        "converse": [
            {"label": "e025", "pattern": "fixed", "Pm": 0.25, "N": [8, 12, 16]},
            {"label": "w025", "pattern": "relaxed", "Pm": 0.25, "N": [8]},
            {"label": "w050", "pattern": "relaxed", "Pm": 0.5, "N": [8]},
            {"label": "w075", "pattern": "relaxed", "Pm": 0.75, "N": [8]},
            {"label": "w100", "pattern": "relaxed", "Pm": 1.0, "N": [8, 12]}],
        "converse_rule": "no acoustic wave; P(x) = Pm P0 sin kx; every atom displaced by the pattern at its own x: the fixed soft "
                         "mode e scaled to P(x) ('e'), or the relaxed pattern U(P(x)) from an odd cubic spline through the seven "
                         "relaxed backgrounds ('w'); readout f_tex = 4 y_A1 / (k^2 Pm P0) (flexo_converse.py)",
        "cells": {
            "labels": ["c0d", "t1d", "t2d", "t3d", "e0125d", "e025d", "e025ds", "a100d", "a100ds"],
            "defs": {"c0d": "cubic cell", "t1d": "cubic, rigid translation h/8 along y", "t2d": "h/4", "t3d": "3h/8",
                     "e0125d": "fixed soft mode at 0.125 P0", "e025d": "fixed soft mode at 0.25 P0",
                     "e025ds": "e025d translated by h/2", "a100d": "relaxed pattern at P0 (F)", "a100ds": "a100d translated by h/2"},
            "rule": "5-atom cells, h the y grid step of the 720 Ry dense grid; raw net force F_net,y (force contributions printed "
                    "before the mean is removed) (eggbox_cells.py)"},
        "hiP": "backgrounds above x = 1 only where the material's temperature map needs them (materials.json hiP_x), N = 8, g8",
        "walls": {
            "set": ["AO6", "BO6", "AO8", "BO8", "AO8nosym"],
            "procedure": "test E: wallE_build.py (tanh start on the relaxed bulk pattern, no offset put in, symmetry checked, "
                         "ecutrho 720, BFGS), wallE_resume.py, wallE_amend2.py, amendments 1-4; per-wall analysis wallE_analysis.py "
                         "through the material's context; AO8nosym only after AO8 has converged",
            "readings": "wall_procedure.json, frozen before any wall of a material's common set is read",
            "blind": "per-wall numbers are not printed until the material's set is frozen (as test E, frozen 26 Nov 01:14)"},
        "temperature": {
            "applies": "main cells of materials with a ferroelectric Landau model (materials.json landau)",
            "mapping": "f(T) = f(P_s(T)); absolute mapping x = P_s(T)/P0 (primary, no extrapolation beyond the computed "
                       "backgrounds); relative mapping x = P_s(T)/P_s(T_low) (reported); unit weights for T*, mass weights for "
                       "the convention readings; N = 8 and long wavelength"},
    },
    "repeat": {
        "backgrounds": list(BG),
        "direct": {"8": list(BG)},
        "rule": "the other functional; BaTiO3: the two LDA cells of Ref. DS22 (3.935 and 3.90352 A); KNbO3, PbTiO3, CaTiO3: PBEsol "
                "at the cell's own relaxed cubic lattice constant (five-point E(V)), as BaTiO3's PBEsol cell (3.984 A). DFPT Born "
                "charges in each cell. Long-wavelength factors are those of the material's main cell (as BaTiO3's LDA repeat used "
                "its PBEsol factor)."},
    "sources": {
        "direct frames, couplings": "notes v2 Sec. 'Measuring f with frozen waves', 'The same term in the direct frames'; p1_path.py v2 "
                                    "(14f4efcc) frame writer; feff_dft/frames_meta.json inventory",
        "seven backgrounds, shape": "notes v2 Sec. nl (f2, f4 from the seven N = 8 backgrounds); p2_full.py even_mean (BaTiO3's "
                                    "pattern_split.py spline)",
        "dispersion": "notes v2 Fig. directN (f(0) = -0.663 + 3.71/N^2, Delta f(P_s) = 0.773 - 3.32/N^2)",
        "converse": "notes v2 Secs. converse, agree, relaxed-pattern waves; flexo_converse.py",
        "grid cells": "notes v2 Sec. egg, Table cells; eggbox_cells.py",
        "test D": "p1_tensor.py v2 (64eb3feb), testD_readings.json",
        "strain": "p1_path.py v2 relax --eps-par/--eps-perp; strain_readings.json (Li-Cross-Chen Q11, Q12)",
        "repeat cells": "p1_lda.py v2 (3d0ac2d4), lda_readings.json",
        "walls": "test E (README_testE.txt, wallE_constants.json, amendments 1-4)",
        "post-analysis readings": "post_readings.json (PR1-PR7)",
    },
}

materials = {
    "written": f"{STAMP}, from the clock",
    "note": "Per-material, per-cell parameters of the common protocol. One definition per quantity.",
    "masses_source": "standard atomic weights (IUPAC)",
    "DS22": "Dieguez & Stengel, Phys. Rev. X 12, 031002 (2022), arXiv:2201.12561, Tables I, IV, V (LDA, clamped cubic cells)",
    "materials": {
        "BTO": {"name": "BaTiO3", "A": "Ba", "B": "Ti", "mass": {"Ba": 137.327, "Ti": 47.867, "O": 15.999},
                "valence": {"Ba": 10, "Ti": 12, "O": 6},
                "landau": {"name": "Li, Cross & Chen 2005 (stress-free, eighth order)", "Tc_C": 125.0, "Q11": 0.10, "Q12": -0.034},
                "hiP_x": [],
                "cells": {
                    "BTO_PBEsol_main": {"functional": "PBEsol", "kind": "main", "a_A": 3.984, "pseudo_dir": "PBEsol set of the dense frames",
                                        "existing": "part 1 frames sit on the machine-learned path (most at 360 Ry with the grid "
                                                    "correction): recomputed on DFT-relaxed backgrounds; reused only where G3 passes",
                                        "walls": "test E (25-26 Nov): built, relaxed and certified as the wall protocol; its registered readings "
                                                 "stand, and the common wall analysis re-reads it as a consistency check (not a test)"},
                    "BTO_LDA_A": {"functional": "LDA", "kind": "repeat", "a_A": 3.935, "pseudo_dir": "pseudos_lda",
                                  "DS22": {"P0_C_m2": 0.188, "Delta_V": {"unit": 0.083, "mass": 0.090}}},
                    "BTO_LDA_B": {"functional": "LDA", "kind": "repeat", "a_A": 3.90352, "pseudo_dir": "pseudos_lda",
                                  "DS22": {"P0_C_m2": 0.078, "Delta_V": {"unit": 0.009, "mass": 0.015}}}}},
        "KNO": {"name": "KNbO3", "A": "K", "B": "Nb", "mass": {"K": 39.0983, "Nb": 92.90637, "O": 15.999},
                "valence": {"K": 9, "Nb": 13, "O": 6},
                "landau": {"name": "Liang et al. 2009, 'A phenomenological thermodynamic potential for potassium niobate' (Appl. Phys. Lett.), tetragonal phase 225 C - Tc",
                           "Tc_C": 435.0, "Q11": 0.12, "Q12": -0.053},
                "hiP_x": [1.2, 1.4, 1.6],
                "cells": {
                    "KNO_LDA_main": {"functional": "LDA", "kind": "main", "a_A": 3.947, "pseudo_dir": "pseudos_lda",
                                     "DS22": {"P0_C_m2": 0.205, "C44_GPa": 96.1, "Delta_V": {"unit": 0.120, "mass": 0.125},
                                              "feff_V": {"unit": {"AO": -0.676, "BO2": -0.670, "model": -0.793},
                                                         "mass": {"AO": -1.93, "BO2": -1.92, "model": -2.05}}},
                                     "existing": "22_flexo/ox/KNO (bulk 53946, low-P in worker 53993): reused through gate G3"},
                    "KNO_PBEsol_own": {"functional": "PBEsol", "kind": "repeat", "a_A": "own a0 (E(V))", "pseudo_dir": "pseudos_pbesol"}}},
        "PTO": {"name": "PbTiO3", "A": "Pb", "B": "Ti", "mass": {"Pb": 207.2, "Ti": 47.867, "O": 15.999},
                "valence": {"Pb": 14, "Ti": 12, "O": 6},
                "landau": {"name": "Haun, Furman, Jang, McKinstry & Cross 1987 (J. Appl. Phys. 62, 3331)", "Tc_C": 492.5,
                           "Q11": 0.089, "Q12": -0.026},
                "hiP_x": [1.15, 1.3, 1.45],
                "cells": {
                    "PTO_LDA_main": {"functional": "LDA", "kind": "main", "a_A": 3.879, "pseudo_dir": "pseudos_lda",
                                     "DS22": {"P0_C_m2": 0.578, "C44_GPa": 101.0, "Delta_V": {"unit": 0.231, "mass": 0.235},
                                              "feff_V": {"unit": {"AO": -0.395, "BO2": -0.400, "model": -0.628},
                                                         "mass": {"AO": -2.63, "BO2": -2.64, "model": -2.87}}},
                                     "existing": "22_flexo/ox/PTO (bulk 53947, low-P in worker 53993): reused through gate G3"},
                    "PTO_PBEsol_own": {"functional": "PBEsol", "kind": "repeat", "a_A": "own a0 (E(V))", "pseudo_dir": "pseudos_pbesol"}}},
        "CTO": {"name": "CaTiO3", "A": "Ca", "B": "Ti", "mass": {"Ca": 40.078, "Ti": 47.867, "O": 15.999},
                "valence": {"Ca": 10, "Ti": 12, "O": 6},
                "landau": None,
                "landau_note": "no ferroelectric phase, hence no Landau model: no temperature map, and the strained backgrounds need "
                               "electrostrictive coefficients from another source (open; S075/S100 are not generated until set)",
                "hiP_x": [],
                "cells": {
                    "CTO_LDA_main": {"functional": "LDA", "kind": "main", "a_A": 3.799, "pseudo_dir": "pseudos_lda",
                                     "DS22": {"P0_C_m2": 0.508, "C44_GPa": 102.0, "Delta_V": {"unit": 0.2495, "mass": 0.25},
                                              "feff_V": {"unit": {"AO": -0.409, "BO2": -0.454, "model": -0.681},
                                                         "mass": {"AO": -1.53, "BO2": -1.57, "model": -1.80}}},
                                     "existing": "22_flexo/ox/CTO once p2_cto_submit.sh has run: reused through gate G3"},
                    "CTO_PBEsol_own": {"functional": "PBEsol", "kind": "repeat", "a_A": "own a0 (E(V))", "pseudo_dir": "pseudos_pbesol"}}},
    },
}

readings = {
    "name": "Common protocol: bulk readings (every cell of every material; walls in wall_procedure.json)",
    "written": f"{STAMP}, from the clock, before any calculation under the common protocol",
    "rule_for_thresholds": "Where BaTiO3's readings used an absolute threshold in V, the common reading uses the same fraction of the "
                           "cell's own scale (|Delta f_e(x=1; N=8)|, unit weights), so that BaTiO3's own thresholds are reproduced for "
                           "BaTiO3; fractions are given with the BaTiO3 value they reproduce.",
    "gates": [
        "G1 frame writer: before any input is written, the five stored BaTiO3 dense inputs (direct720/N08_P0_g+4.00e-04, "
        "N08_Ps_g+4.00e-04, N08_Ps_g+1.30e-03; direct720m/N08_Ps050_g+9.00e-04, N08_Ps075_g+6.50e-04) come out with the same "
        "text and every number within 1e-6 A (as p1_path.py v2).",
        "G2 backgrounds: every relaxed background at its x (|P/P0 - x| <= 1e-9 of the fixed-P constraint; the free minimum F "
        "defines P0), residual <= 1e-4 eV/A; harmonic and rotated backgrounds checked against their definitions to 1e-9 A.",
        "G3 reuse: a frame from an earlier run is used only if the protocol writer regenerates its input byte for byte; a frame "
        "that fails is recomputed under a new label, never overwritten.",
        "G4 fits: standard error of every f_e <= 0.01 V (test D's CHECK fit).",
        "G5 couplings: every number entering a reading is recomputed by an independent route in the analysis (the projection of "
        "the stored slopes against the sum over sublattices) to 1e-9 V.",
    ],
    "thr": {
        "B1_strong": 0.30, "B1_weak": 0.10,
        "B2_holds": 0.01, "B2_approx": 0.03,
        "B3_agree": 0.01, "B3_approx": 0.03,
        "B4_same": 0.05, "B4_similar": 0.15,
        "B5_agree": 0.10, "B5_approx": 0.25,
        "B6_none": 0.002, "B6_small": 0.01,
        "B8_same": 0.049, "B8_weak": 0.140,
        "B9_intrinsic": 0.10, "B9_partly": 0.30,
        "B10_free5": 0.05, "B10_free10": 0.10,
        "B12_rel": 0.12, "B12_floor_V": 0.005,
        "B13_match_V": 0.002, "B13_small_V": 0.003,
        "T3_free5": 0.05, "T3_free10": 0.10,
        "T5_margin_C": 5.0,
    },
    "readings": {
        "B1": "Shape and P-dependence (all cells; seven backgrounds, N = 8, unit weights): Delta f_e(x) = c2 x^2 + c4 x^4 by least "
              "squares through x = 0; f2 = c2/P0^2, f4 = c4/P0^4 (SI) with standard errors. |Delta f_e(1)|/|f_e(0)| >= 0.30: COUPLING "
              "STRONGLY P-DEPENDENT; >= 0.10: WEAKLY; else NO P-DEPENDENCE; with the sign of Delta f_e(1) f_e(0) (as RB1). Mass-weight "
              "values reported.",
        "B2": "Dispersion (main cells; direct frames, unit weights): f_e(0; N) for N = 6, 8, 10, 12, 16, Delta f_e(1; N) for the same N "
              "and Delta f_e(0.5; N) for N = 6, 8, 10, 12, each fitted by f_inf + C/N^2. Largest residual <= 1% of |Delta f_e(1; 8)|: "
              "C/N^2 DISPERSION HOLDS; <= 3%: HOLDS APPROXIMATELY; else NOT C/N^2. Reported: f_e(0; inf), Delta f_e(1; inf), the "
              "long-wavelength factors LWb = f_e(0; inf)/f_e(0; 8) and LWn = Delta f_e(1; inf)/Delta f_e(1; 8), C44(k -> 0); for "
              "KNbO3 and PbTiO3 also the frozen two-point (N = 8, 12) factors and the change. (BaTiO3 after the grid correction: "
              "0.2% and 0.35%.)",
        "B3": "Converse calibration (main cells): f_tex(e025) at N = 8, 12, 16 against the local prediction f_e(0; N) + (1/pi) "
              "int_0^{2 pi} Delta f_e(0.25 sin t; N) cos^2 t dt, with f_e(0; N) from the B2 fit and Delta f_e(x; N) = Delta f_e(x; 8) "
              "x Delta f_e(1; N)/Delta f_e(1; 8). Largest |difference| <= 1% of |Delta f_e(1; 8)|: READOUTS AGREE; <= 3%: AGREE "
              "APPROXIMATELY; else READOUTS DISAGREE. (BaTiO3: < 0.001 V, 0.14%.)",
        "B4": "Converse dispersion (main cells): C of f_inf + C/N^2 through the three e025 values against C of f_e(0; N) (B2): "
              "|C_conv/C_dir - 1| <= 5%: SAME DISPERSION; <= 15%: SIMILAR; else DIFFERENT. (BaTiO3: 3.73 against 3.71.)",
        "B5": "Relaxed-pattern waves (main cells, N = 8): f_r(x) = f_r0 + a x^2 + b x^4 solved exactly from w050, w075, w100 through "
              "the converse relation; W_relaxed = a/3 + b/5, against the tangent re-projection W_t = mean of Delta f_t over [0, 1] "
              "(even spline through the seven backgrounds): |W_relaxed/W_t - 1| <= 10%: TWO ROUTES AGREE; <= 25%: AGREE "
              "APPROXIMATELY; else DISAGREE. Reported: W_fixed (the same for f_e), W_relaxed/W_fixed (BaTiO3 1.17), w025 - e025, "
              "w100 at N = 12 against N = 8. (BaTiO3: 0.326 against 0.344 V, 5%.)",
        "B6": "Grid (main cells, 720 Ry cells): grid force = net force of t1d, t2d, t3d (pure grid) and (F - F_s)/2 of the pairs "
              "e025d/e025ds and a100d/a100ds; coupling error at N = 16 = 256 |B|, B = -kappa/(2 pi^2 a), kappa the grid force of "
              "a100d per unit P0 (and of e025d per 0.25 P0, the larger used). <= 0.2% of |Delta f_e(1; 8)|: NO GRID PART; <= 1%: "
              "SMALL GRID PART (size printed); else GRID PART PRESENT (B2-B5 then not interpreted). (BaTiO3 at 720 Ry: about 0.1%.)",
        "B7": "Harmonic backgrounds (main cells, reported): f_e and f_t at Ph and Ph050 against F and H; Delta f_e(F) - Delta f_e(Ph) "
              "(the part carried by the change of pattern shape).",
        "B8": "Direction (main cells, test D): Delta f_e(x = 1) with P along x and along z against along y: |difference| <= 4.9% of "
              "Delta f_e,y: SAME AS ALONG y; <= 14.0%: WEAKLY DIRECTION-DEPENDENT; else DIRECTION-DEPENDENT; Delta f_e,dir <= 0: NO "
              "OR REVERSED P-DEPENDENCE (BaTiO3's 0.035 and 0.10 V of 0.7118 V). D2 shapes reported. CHECK: P along z, "
              "quadrature/in-phase <= 1e-3.",
        "B9": "Strain share (main cells with Landau Q11, Q12; S075 and S100 against Q and F): |change of Delta f| / Delta f_e(x) for f_e "
              "and f_t in unit and mass weights at x = 0.75 and 1. Every share <= 0.10: NONLINEARITY IS INTRINSIC; largest <= 0.30: "
              "PARTLY ELECTROSTRICTIVE; else LARGELY ELECTROSTRICTIVE (PR1). Where the material has a T*: its change within 5 C: "
              "STRAIN MOVES T* BY AT MOST 5 C, else STRAIN MOVES T* (as S1).",
        "B10": "Convention (all cells): r = |mass - unit|/unit of Delta f_e(1) (fixed pattern) and of Delta f_t(1) (relaxed path): "
               "<= 5%: CONVENTION-FREE TO 5%; <= 10%: TO 10%; else CONVENTION-DEPENDENT (PR2, PR3).",
        "B11": "Sign change in mass weights (all cells): f_e and f_t on the seven backgrounds in mass weights. No sign change: T* IS A "
               "UNIT-WEIGHT STATEMENT; else SIGN CHANGE ALSO IN MASS WEIGHTS (PR4).",
        "B12": "Against Ref. DS22's walls (cells at DS22's lattice constants: BTO_LDA_A, BTO_LDA_B, KNO/PTO/CTO_LDA_main): "
               "Delta_nl(X) = (1/2) mean of the integrand f(t; s(x) - s(0)) over [0, X], X = P0(DS22)/P0, by the even spline "
               "through the seven backgrounds (beyond x = 1 flagged), at N = 8 and long wavelength (x LWn of the material's main "
               "cell), against their [unit, mass] Delta: tolerance max(12% of theirs, 0.005 V): overlapping: AGREES WITH THEIR "
               "WALLS; wholly below: BELOW THEIR WALLS; wholly above: ABOVE THEIR WALLS. Delta_nl/P0(DS22)^2 reported against "
               "theirs. (Reproduces LA 0.01 V, LB 0.005 V and RB2/L3 12%.)",
        "B13": "Their convention spread (same cells): our Delta_nl(mass) - Delta_nl(unit) against theirs, in every such cell of the "
               "material: all within 0.002 V: THEIR SPREAD IS THE P-DEPENDENT MODULUS; ours below 0.003 V in all and not the first: "
               "THEIR SPREAD IS NOT FROM THE COUPLING; else PARTLY (PR6).",
        "B14": "Sublattice split (all cells, reported): Delta f_e(x) split relative to the O cage into A, B, cage (convention-free) "
               "and acoustic parts; kappa = c2/beta^2 and kappa_BO (B site and cage only), with d_B = beta x + beta3 x^3 from the "
               "seven backgrounds (p2_split.py definitions). The cross-material readings S1-S4 (p2_split_readings.json) and CT1-CT3 "
               "(p2_readings_cto.json) are evaluated on the protocol data of every material as registered; they are re-read here, "
               "not re-registered.",
        "X1": "Functional (repeat against main, reported): Delta f_e(x), f2, f4 and Delta_nl at equal x and at equal P in both "
              "functionals.",
        "T1": "Temperature (main cells with a Landau model): sign change of f in the absolute-mapping window, unit weights, N = 8 and "
              "long wavelength, fixed pattern and relaxed path: T* per variant, or NO SIGN CHANGE IN THE WINDOW.",
        "T2": "Relative mapping (reported).",
        "T3": "Jump at a first-order Tc: Delta f(x_c) in unit and mass weights: <= 5%: CONVENTION-FREE TO 5%; <= 10%: TO 10%; else "
              "CONVENTION-DEPENDENT.",
        "T4": "Mass weights inside the window: no sign change: T* IS A UNIT-WEIGHT STATEMENT; else SIGN CHANGE ALSO IN MASS WEIGHTS.",
        "T5": "Where a T* exists: margin = Tc - largest T* over the variants: >= 5 C: SIGN CHANGE BELOW Tc IN EVERY VARIANT; 0-5 C: "
              "BELOW Tc BUT WITHIN 5 C; a variant without a crossing below Tc: NOT ROBUST (PR5).",
    },
    "expectation": "Not a reading. From BaTiO3: B2 HOLDS, B3 AGREE, B4 SAME, B5 AGREE, B6 NO GRID PART in every main cell; B8 "
                   "DIRECTION-DEPENDENT; B9 INTRINSIC for f_e; B10 CONVENTION-FREE TO 5% for f_e and CONVENTION-DEPENDENT for f_t; "
                   "B11 UNIT-WEIGHT STATEMENT. For PbTiO3, whose pattern changes most along the path, W_relaxed/W_fixed the largest.",
}

os.makedirs(OUT, exist_ok=True)
for name, obj in (("protocol.json", protocol), ("materials.json", materials), ("protocol_readings.json", readings)):
    json.dump(obj, open(os.path.join(OUT, name), "w"), indent=1)
    print(f"wrote {name} ({STAMP})")
