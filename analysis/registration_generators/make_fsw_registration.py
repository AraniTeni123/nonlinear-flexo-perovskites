#!/usr/bin/env python3
"""Writes fs_wall_readings.json (installed as 22_flexo/prot/fs_wall_readings.json): the registration of the strained PbTiO3 walls, stamped from the clock (IST)
at the moment it is written. Refuses to overwrite. Run once, before any code of the package (3 Dec 2026)."""
import datetime
import json
import os
import sys
from zoneinfo import ZoneInfo

OUT = sys.argv[1] if len(sys.argv) > 1 else "fs_wall_readings.json"
now = datetime.datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M IST")

R = {
 "name": "Strained PbTiO3 walls (cell PTO_PBEsol_fs): the AO-centred 8+8 wall with the wall symmetry and the same wall relaxed "
         "without symmetry -- procedure, frozen-prediction rule, readings, stop rule and expectations",
 "written": f"{now}, from the clock, before any code of this package, before any strained wall exists and before the strained "
            "prediction is computed",
 "approved": "user 12:35 IST 3 Dec 2026, 'do this', on: 'The strained-PbTiO3 wall package: the symmetric and no-symmetry walls in "
             "the strained cell. I'll build and dry-run it so it's ready before the decisive walls finish.'",
 "basis": [
  "fs_readings.json (registered 14:03 IST 1 Dec 2026), decision rule: ROT PTO_PBEsol_fs STABLE -> 'the strained symmetric AO8 wall "
  "and the strained no-symmetry AO8 wall (which replaces the clamped PbTiO3 no-symmetry wall), after the decisive walls'",
  "reading ROT (user's paste, 11:21 IST 2 Dec 2026): PTO_PBEsol_fs STABLE (+0.941 eV/A^2); BTO_PBEsol_main UNSTABLE (-3.357), so the "
  "gate's validation passed; the clamped KNO_PBEsol_main (-4.167) and PTO_PBEsol_main (-0.562) UNSTABLE",
  "wallE_amendment_4.json (v): 'a 0 K test of the Ising premise needs a cell in which the tetragonal state is stable against "
  "rotation'; the strained cell is that cell",
  "wall_procedure.json (frozen 02:02 IST 28 Nov 2026): R0-R5 and RN of the main cells; nothing of it changes here"
 ],
 "state_at_writing": "no strained wall built or run; the strained prediction not computed; PTO_PBEsol_main's prediction frozen "
                     "2026-12-02 03:53:19 IST; its PBEsol AO8 wall (job 54088) not converged and not read (only steps and total "
                     "forces seen); the LDA PbTiO3 AO8 wall read 19:09 IST 2 Dec (Delta_E +0.1815 V, 1.00 x its prediction)",
 "literature_seen_before_writing": [
  "Chege, Bastogne, Gomez-Ortiz, Sifuna, Amolo, Ghosez, Junquera, arXiv:2505.08436 (2025): PBEsol (SIESTA, checked with ABINIT), "
  "PbO-centred 180-degree walls of PbTiO3 in a 20x1x1 cell: a Bloch component condenses at 0 K on the Ising/Neel walls (peak "
  "0.35 C/m^2 at SrTiO3 strain, 0.42 at DyScO3 strain); Bloch energy gain 3.4 mJ/m^2 fully relaxed and 2.2 mJ/m^2 at the bulk "
  "tetragonal lattice (a 3.871 A, c/a 1.090); a Neel component lowers the energy by about 5 mJ/m^2; they state that the "
  "flexoelectric tensor of the wall's space group forbids a strain-gradient coupling to the Bloch component",
  "Rychetsky, Klic, Schranz, arXiv:2512.15498 (2025): PBEsol (VASP) Ising and Bloch 180-degree walls of PbTiO3 (P_S 0.86, P_B "
  "0.26 C/m^2); longitudinal wall elongation 0.39 A (Ising) and 0.42 A (Bloch), dominated by gradient electrostriction; no "
  "acoustic offset, no polarization-dependent flexoelectric coupling"
 ],
 "cell": {
  "id": "PTO_PBEsol_fs",
  "lattice": "diag(a_perp, a_par, a_perp) from its meta/frames_meta.json 'lattice' (= its F background's cell): x and z (a_perp) "
             "across P, y (a_par) along P",
  "WF1": "a_perp = a0 (1 + eps_perp), a_par = a0 (1 + eps_par), with a0 PTO_PBEsol_main's E(V) a0 and eps from prot.fs_strain "
         "(S100's strain), to 1e-12 A; else STOP",
  "born": "PTO_PBEsol_main's DFPT Born charges (as the strained cell's frames); P = Z.u / Omega with Omega = a_perp^2 a_par",
  "reference_input": "PTO_PBEsol_main's ref.in (its PBEsol files; 720 Ry as the frames)",
  "wall_box": "16 a_perp along x (the wall normal) x a_par along y (P) x a_perp along z; ideal sites ((c + f_x) a_perp, f_y a_par, "
              "f_z a_perp) in test E's atom order (A, B, Oz, Oy, Ox per cell)"
 },
 "walls": {
  "AO8": "test E's AO-centred 8+8 wall (wallE_build's start: the cell's own seven-background pattern U(P) on the tanh profile, xi "
         "0.4 a, symmetric to 1e-9 A; ox_wallx's closest-pair floor 1.5 A) in the strained box; relaxed and certified as the main "
         "cells' walls (test E's amendments 1-3: BFGS to 2e-6 Ry/bohr at 720 Ry; R0b's conjugate-gradient solve with up to two "
         "Newton steps; a Newton jump on request). R0b's preconditioner: Ref. DS22's C44 of PbTiO3, as for the main cell's walls "
         "(it sets only the speed of the solve)",
  "AO8nosym": "started only once AO8 is certified (its last relax piece converged and its R0b PASS): AO8's final structure plus "
              "test E's kicks (uniform in +-0.003 A on x and z of every atom, y unchanged, numpy default_rng(20261123): exactly "
              "wallE_build.py nosym), nosym = .true., otherwise AO8's input; no R0b (its solve needs the wall's symmetry, as for "
              "test E's AO8nosym); no Newton jump",
  "not_built": "no BO2-centred and no 6+6 strained walls"
 },
 "prediction": {
  "when": "frozen by the strained wall job before it builds AO8 (wall_fs.py freeze); written once, never overwritten; nothing of "
          "a strained wall is read before it exists",
  "model": "wall_common.py unchanged (the continuum model and the threshold rules of wall_procedure.json)",
  "inputs_from_the_strained_cell": "as wall_inputs.py takes them for a main cell, from the strained cell's own seven backgrounds "
                                   "and N = 8 frames: x; the turning/nonlinear split (bil, nl) from each background's du/dP "
                                   "and slopes; soft mode, P_eta, P_s; the seven P and U; the F pattern's coupling f_dom; s0; "
                                   "f_soft(N = 8); the fixed-mode c2, c4 (its B1); P0 = its P0'",
  "inputs_from_the_main_cell": "KF, KC, LWB, LWN copied from PTO_PBEsol_main's frozen wall_inputs.json (fs_readings.json: "
                               "'long-wavelength factor that of the main cell')",
  "C44": "long-wavelength C44 at P0' and at P = 0: the strained cell's N = 8 C44 at F and at Z0 times PTO_PBEsol_main's "
         "C44(k->0)/C44(N = 8) at F and at Z0 (its B2 C44_F_inf and C44_0_inf over its direct:N8:F and direct:N8:Z0 C44)",
  "F_SOFT": "LWB x f_e(Z0; N = 8) of the strained cell (the main cell's own F_SOFT, B2's f0_inf, is LWB x its f_e(Z0; N = 8) "
            "by B2's definition of LWB)",
  "a_and_widths": "a = a_perp (the spacing along the wall normal, in which the widths are counted); xi_min = Ref. DS22's PbTiO3 "
                  "half-width 2.855 A x 0.578 / P0' / a_perp, to 0.05 a (the main cells' rule with the strained P0 and spacing)",
  "DS22_AO_BO2": "Ref. DS22's |AO - BO2| of PbTiO3, as for the main cell (enters R4's rule only; R4 is not read here)",
  "gates": "STOP, nothing frozen, if: WF1 fails; WF2 PTO_PBEsol_main's frozen inputs differ from what its prot_results.json gives "
           "by wall_inputs.py's own expressions (LWB, LWN, KF, KC, C44_P0_Pa, C44_0_Pa, to 1e-9 relative); W-G1 (turning + "
           "nonlinear = f_t on every background, 1e-12 V) or W-G2 (the F pattern's Z.u/Omega = its P, 1e-9 e/A^2) fails on the "
           "strained cell; its seven N = 8 couplings or B1 are missing (WAITING); PTO_PBEsol_main's prediction is not frozen "
           "(WAITING)",
  "files": "prot/PTO_PBEsol_fs/wall/wall_inputs.json, wall_pred.json, wall_constants_common.json (wall_constants.json's schema, "
           "as for the main cells)"
 },
 "readings": {
  "R0-fs": "validity of each wall: test E's R0 with amendments 1-2 and wall_procedure.json's R0 thresholds, computed in the "
           "strained geometry (strained ideal sites and box; local-cell P with Omega = a_perp^2 a_par; the symmetry operations "
           "with the strained box); 'same DFT setup' against the strained cell's own N = 8 Z0 frame output. For AO8nosym every "
           "R0 check except symmetry and R0b; its Ising check is the reading RN",
  "RS1": "verdict, AO8 alone (the strained cell has no BO8; said with the reading): Delta_E of the strained AO8 wall against the "
         "strained thresholds (wall_common's rules on the strained inputs): >= RS1_hi NONLINEAR COUPLING CONFIRMED (strained "
         "cell); <= RS1_lo NO NONLINEAR COUPLING; else AMBIGUOUS. A negative prediction is read mirrored, as wall_read.py does",
  "RS1q": "inside the band AGREES WITH THE STRAINED BULK PREDICTION; between RS1_hi and the band NONLINEAR BUT BELOW THE "
          "PREDICTION; above the band LARGER THAN PREDICTED",
  "RS2": "reported: the strain effect on the wall, Delta_E(strained AO8) - Delta_E(clamped PBEsol AO8, its newest read_<n>.json "
         "with R0 valid) against the difference of the two frozen predictions; both offsets (A) and the wall domains' P against "
         "each cell's P0; WAITING until both walls are read",
  "RN-side": "the fixed reading points of the no-symmetry run (amendment 4's procedure, with its lesson): at the first check at "
             "or after every 12th force block (12, 24, 36, ...; complete force blocks counted over relax.out.1, .2, ... in "
             "order), at the latest structure whose forces exist (a positions block and the force block after it in the same "
             "output): P_x and P_z of every AO-centred local cell (unit weights; the main cell's Born charges for x and z as in "
             "wallE_analysis.sideways_P; Omega = a_perp^2 a_par), in % of P0'; per cell and component, whether the force pushes "
             "it further (sign of sum w Z F against the sign of P). Each component is classified on its own (amendment 4's rule "
             "took one maximum over both components, so a uniform tilt and a local patch could not be told apart): DOMAINS "
             "ROTATING if in >= 4 of the 6 domain-centre cells (3-5, 11-13) the force pushes it further, its largest "
             "domain-centre value is at least half its largest value within 1.5 cells of a wall (cells 15, 0, 1, 7, 8, 9), and "
             "that domain-centre value is at least 2% of P0' (R0's Ising bar); WALL-LOCALISED if its largest value within 1.5 "
             "cells of a wall is at least 3x its largest domain-centre value and >= 4 of the 6 domain-centre cells are pushed "
             "back; else MIXED. Overall: DOMAINS ROTATING if either component reads so; WALL-LOCALISED if one does and neither "
             "rotates; else MIXED",
  "stop_rule": "DOMAINS ROTATING at a reading point -> the job writes the stop file (pw.x stops cleanly), records NOSYM_STOP_<k>, "
               "and RN reads NOT TESTABLE IN THIS CELL (the strained cell's STABLE rotation check did not carry over to the wall "
               "cell: flagged against the gate). WALL-LOCALISED or MIXED -> the run continues to convergence. A reader error "
               "also stops the run cleanly, with a STOP line (the cause first)",
  "RN": "verdict, at convergence, with every other R0 check of the no-symmetry wall passed: the largest |P_x|, |P_z| within 1.5 "
        "cells of a wall <= 0.02 P0' -> ISING WALL (the Ising premise of the symmetric walls holds for PbTiO3 in a "
        "rotation-stable cell); otherwise, with every domain-centre value <= 0.02 P0', NON-ISING WALL, reported as its Bloch "
        "(P_z) and Neel (P_x) parts at each wall in % of P0'; otherwise NOT TESTABLE IN THIS CELL (the domains themselves carry "
        "sideways polarization)",
  "RN2": "reported: Delta_E and the offset of the no-symmetry wall against the symmetric strained AO8 (the change on releasing "
         "the symmetry), whatever RN reads, once both walls pass their R0 checks (Ising excepted)",
  "meaning_for_the_main_readings": "R1-R4 of the main cells are readings of walls held to the Ising symmetry (test E's walls and "
                                   "the common procedure's, as registered); RN and RN2 say whether PbTiO3's 180-degree wall is "
                                   "Ising in a rotation-stable cell and how much releasing the symmetry changes Delta_E there. "
                                   "Both go into the paper; no main reading, prediction or threshold changes"
 },
 "expectations": {
  "E-S1": "RS1q AGREES (the clamped LDA PbTiO3 AO8 wall read 1.00 x its prediction)",
  "E-N1": "RN NON-ISING, with a Bloch part (P_z) at the walls (Chege et al. 2025, PBEsol: a Bloch gain at the bulk tetragonal "
          "lattice and fully relaxed); then the RN-side readings show WALL-LOCALISED before convergence. Not confident: their "
          "cell has c/a 1.090 and 10-cell domains, ours c/a 1.041 and 8-cell domains, P0' 0.831 against their 0.96 C/m^2",
  "E-N2": "|Delta_E(no symmetry) - Delta_E(symmetric)| <= 10% of Delta_E(symmetric): to first order a Bloch part does not couple to "
          "the y shear (Chege et al.'s symmetry statement); Rychetsky et al. find 8% between Ising and Bloch walls for the "
          "longitudinal elongation. Not confident"
 },
 "order": "chain_order.txt: 'pwall PTO_PBEsol_fs AO8' and 'pwall PTO_PBEsol_fs AO8nosym' right after 'pwall CTO_PBEsol_main BO8' "
          "(after the decisive walls, before the LDA PbTiO3 BO8 continuation); the no-symmetry wall is passed over until AO8 is "
          "certified. Job names p3_wFsAO8 and p3_wFsAO8n (within qstat's 10 characters; distinct from the main cell's p3_wPTOAO8)",
 "unchanged": "every main-cell wall, prediction, threshold and reading (R0-R5, R1m, RN as registered); the protocol and its "
              "worker; the LDA walls; the clamped no-symmetry walls (as on 30 Nov: last, not chained; for PbTiO3 replaced by the "
              "strained one, per fs_readings.json); the job scripts' behaviour for the main cells",
 "code": "listed by md5 in the package's MD5SUMS and README when it is packed, generated from the files"
}
if os.path.exists(OUT):
    sys.exit(f"STOP: {OUT} exists (never overwritten)")
json.dump(R, open(OUT, "x"), indent=1)
print(f"wrote {OUT} ({now})")
