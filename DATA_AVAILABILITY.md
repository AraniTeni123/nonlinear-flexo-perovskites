# Data availability

## Proposed statement for the paper

> The scripts that generate and analyse every calculation, the registration records (predictions, thresholds and
> readings, with clock times and checksums) and the processed results, including the data of every table, are available
> at https://github.com/AraniTeni123/nonlinear-flexo-perovskites (archived at Zenodo, DOI [to be added]). The complete
> Quantum ESPRESSO inputs and outputs are available on the Materials Cloud Archive (DOI [to be added]). Key archives:
> BaTiO₃ wall test, freeze of 26 November 2026 (MD5 748b74ea…); PbTiO₃ LDA AO 8+8 wall (MD5 549b28ec…).

The bracketed parts are filled in when the repository is made public and the archives get their DOIs. The last sentence
is the one already in the manuscript.

## What goes where

| Item | Where | Size |
|---|---|---|
| Code as run on the cluster, environment files | GitHub, `code/` | small |
| Registration records: verbatim readings, registration files | GitHub, `registration/`, `code/prot/*.json` | small |
| Processed results: per-cell results, wall predictions and readings, inputs, logs, final wall structures | GitHub, `results/` | tens of MB at most |
| Tables of the paper as CSV | GitHub, `results/tables/` | small |
| Raw inputs and outputs of every calculation (`results/` on the cluster in full, including `relax.out` and `scf.out`), and the frozen result archives (`results/*.tgz`) | Materials Cloud Archive | several GB |
| A citable snapshot of the GitHub repository | Zenodo (GitHub release integration) | small |

## Steps at release

1. Fill the checklist in `README.md` (authors, registration log, environment, licences).
2. Make the GitHub repository public on the day the preprint is posted, and make a release. Zenodo, linked to the GitHub
   account, then archives that release and assigns a DOI.
3. Upload the full `results/` tree and the archives to the Materials Cloud Archive (it reviews entries before publishing
   them); add both DOIs to the paper and to `README.md`.
