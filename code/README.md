# code/

Filled from the cluster by `tools/repo_collect.sh collect`: the top level of each code folder as installed when the
results were produced, older versions left out (the installers kept them aside as `<name>.before_<package>_<time>`).

| Folder here | Cluster folder | Contents |
|---|---|---|
| `22_flexo/` | `22_flexo/` | First-phase BaTiO₃ scripts and shared modules (`p1_path.py`, `p1_lda.py`, `p1_tensor.py`, `flexo_converse.py`, `eggbox_cells.py`, `bto_common.py`, …) |
| `prot/` | `22_flexo/prot/` | The common protocol for all materials: input builder, worker, analysis, wall predictions, wall jobs and readings, chain scheduling, registration files (`protocol.json`, `materials.json`, `landau.json`, `protocol_readings.json`, `modulus_readings.json`, `wall_procedure.json`, `fs_wall_readings.json`) |
| `ox/` | `22_flexo/ox/` | The LDA repeat cells at the lattice constants of Diéguez and Stengel and their walls |
| `wallE/` | `22_flexo/wallE/` | The BaTiO₃ wall test (test E) and its amendments, reused by the other materials' walls |
| `checks_conv_tight/` | `22_flexo/checks/conv_tight/` | SCF-precision check of KNbO₃'s converse readout |
| `env/` | `onfree.sh`, `19_twist/twist_r2/qe_env.sh` | Node selection for submissions and the Quantum ESPRESSO environment |

`SOURCES.tsv` and `MD5SUMS` of the collection, kept in `registration/collection/`, give the source path, size, date and
checksum of every file.
