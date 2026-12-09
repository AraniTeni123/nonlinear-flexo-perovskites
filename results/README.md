# results/

- `tables/`: the paper's tables as CSV, written by `tools/extract_tables.py` from the manuscript source, with captions
  and footnotes in `tables/README.md`.
- Result folders copied from the cluster's `results/` by `tools/repo_collect.sh collect` (for example
  `2026-11-28_prot/<cell>/` for the protocol and its walls, `2026-11-26_ox/<material>/` for the LDA repeat cells): every
  file of at most 1 MB except Quantum ESPRESSO outputs, restart and wavefunction data, pseudopotentials and archives.
  Each wall folder `wall_<WALL>_<job>/` holds that job's inputs, log, readings and a copy of the scripts it ran.
- `walls/`: the final coordinates of every converged wall, cut from its last `relax.out` piece.

The full outputs (`relax.out*`, `scf.out*`) and the result archives are on the Materials Cloud Archive (see
`../DATA_AVAILABILITY.md`).
