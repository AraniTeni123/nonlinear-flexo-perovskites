# analysis/

Analyses run off the cluster, on readings transcribed verbatim from the cluster's output (the transcriptions are in
`registration/readings/`), and the scripts that wrote the registration files. They are kept as run, except that two working-folder
paths now point into this repository; their inputs are next to them or in `registration/readings/`.

| File | What it computed |
|---|---|
| `r1m/r1m_compute.py` | The modulus-corrected wall thresholds R1m (amendment 2 of 2 December 2026) from the frozen threshold parts and the measured stress level b_m; checks first that the frozen R1 thresholds are reproduced. Inputs `r1m_inputs_2026-12-02.json`, output `r1m_thresholds_2026-12-02.json`, rule `r1m_amendment_2.json`. Imports `wall_common.py` (in `code/prot/` once collected) |
| `bulk/smallx_2026-12-03.py` | The expectation registered on 28 November (how Δf/x² changes from x = 0.12 to 0.37) and the small-x curvature, from the per-background couplings; output next to it |
| `bulk/pto_refit_2026-12-01.py` | A post-hoc refit of PbTiO₃'s couplings (planned before it was run); output next to it |
| `bulk/f2_theory_2026-12-01.py` | An estimate of f₂ from a bond-rotation term with literature inputs only (Ghosez et al., Phys. Rev. B 60, 836 (1999)) |
| `bulk/check_ao8_2026-12-02.py` | An independent recomputation of the LDA PbTiO₃ AO 8+8 wall reading from the raw `pw.x` output, with its own parser |
| `sublattice_split/p2_split.py` | Where the polarization dependence sits, by sublattice (the B-site share), from stored outputs; its readings were registered in `p2_split_readings.json` before it existed |
| `registration_generators/make_protocol.py` | Wrote `protocol.json`, `materials.json` and `protocol_readings.json` with the clock time; refuses to overwrite |
| `registration_generators/make_wall_procedure.py` | Wrote `wall_procedure.json` (the common wall procedure) with the clock time |
| `registration_generators/make_fsw_registration.py` | Wrote `fs_wall_readings.json` (the strained PbTiO₃ walls) before any code of that package |
| `registration_generators/make_p2_wall.py` | Wrote the LDA repeat cells' wall job from the BaTiO₃ wall test's job, by explicit replacements |
