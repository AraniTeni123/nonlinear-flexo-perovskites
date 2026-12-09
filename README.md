# Polarization-dependent flexoelectric coupling in ferroelectric perovskites

Code, registration records and processed results for the paper
*Polarization-dependent flexoelectric coupling in ferroelectric perovskites and the converse flexoelectric offset of
domain walls* (authors and reference to be added).

> **Status (9 December 2026):** private working repository, to be made public when the preprint is posted.
> `code/` and the cluster part of `results/` are filled from the cluster with `tools/repo_collect.sh` (see below).
> The raw Quantum ESPRESSO inputs and outputs (several GB) go to the Materials Cloud Archive, with a DOI.

## What the paper shows

The transverse flexoelectric coupling of BaTiO₃, KNbO₃, PbTiO₃ and CaTiO₃ changes strongly with the polarization: by
0.7–1.1 V between the paraelectric and polar states, comparable to the coupling itself. The change is carried by the
off-centring of the B site. Through a sum rule, the bulk coupling predicts the elastic step across Ising 180° domain
walls with no parameter adjusted. Predictions frozen before the walls were computed agree with the walls to within 1% in
the main (PBEsol) cells.

## Layout

| Folder | Contents | Source |
|---|---|---|
| `code/` | Job scripts and analysis code as installed on the cluster: the bulk protocol, the walls, the LDA repeat cells, the checks, the environment files | cluster, `tools/repo_collect.sh collect` |
| `results/` | Processed results (per-cell protocol results, wall predictions and readings, logs, inputs), the final coordinates of every converged wall; the paper's tables as CSV in `results/tables/` | cluster collection; `tools/extract_tables.py` |
| `registration/` | The readings exactly as printed on the cluster, with their clock times | this repository |
| `analysis/` | Analyses run off the cluster on transcribed results: modulus-corrected thresholds (R1m), registered expectations, refits, the sublattice split, and the scripts that wrote the registration files | this repository |
| `tools/` | `repo_collect.sh` (cluster inventory and collection), `extract_tables.py` (manuscript tables to CSV) | this repository |

## How the results were produced

1. **Bulk coupling** (`code/prot`): `prot.py` builds every input of a cell from `protocol.json` and `materials.json`;
   `prot_worker.pbs` runs them with `pw.x`; `prot_ana.py` reads the direct and converse couplings, fits
   Δf(x) = c₂x² + c₄x⁴ over seven polar backgrounds and writes `prot_results.json`.
2. **Wall predictions**: from the bulk data alone, the prediction and thresholds of each material are frozen in
   `<cell>/wall/wall_pred.json` before any wall of that material is read (`wall_common.py`, `wall_inputs.py`, `wall_fs.py`
   for the strained cell).
3. **Walls** (`code/prot`, `code/wallE`, `code/ox`): `prot_wall.pbs` and `prot_wall.py` build and relax the 180° walls,
   certify convergence (R0b) and run `wall_read.py`, which prints the registered readings R0–R5. `p3_chain.pbs`,
   `chain_pick.py` and `chain_order.txt` schedule the walls on the cluster.
4. **Checks**: `code/checks_conv_tight` (SCF precision of KNbO₃'s converse readout); `analysis/r1m` (thresholds with the
   computed ion relaxation of C₄₄).

The job scripts use the cml cluster's paths (`P=/scratch/marani/perovskite-twist` at their top) and PBS Pro.

## Calculations

Quantum ESPRESSO 7.4.1 (`pw.x`, `ph.x`); PBEsol for the main cells, LDA for the repeat cells at the lattice constants of
Diéguez and Stengel, Phys. Rev. X 12, 031002 (2022); optimized norm-conserving pseudopotentials of the PseudoDojo standard
table; 90 Ry wave-function and 720 Ry charge-density cutoffs; 8×8×8 k-points for 5-atom cells and 1×8×8 for chains along
x. Python 3 with NumPy for the analysis (the exact environment to be recorded from the cluster before release).

## Registration and provenance

Every prediction, threshold and expected outcome was written to a timestamped file before the data it judges existed:
the registration files in `code/prot/` and each material's `wall_pred.json` carry the clock time at which they were
written, and `registration/readings/` holds the readings as printed on the cluster. Each wall job copies the scripts it
ran into its results folder, so every result can be traced to the exact code that produced it.

## Licence

Code: MIT (`LICENSE`). Data, results and documentation: CC BY 4.0 (`LICENSE-DATA`).

## Before this repository is made public

- [ ] Authors and affiliation (`CITATION.cff`, this README)
- [ ] A registration log: every freeze and reading with its clock time and MD5 checksum (`registration/`)
- [ ] Materials Cloud Archive DOI and the paper's reference (`DATA_AVAILABILITY.md`, this README)
- [ ] Python environment of the cluster (`conda list` of the environment the jobs use)
- [ ] Licences agreed with the co-authors
