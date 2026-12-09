"""Writes p2_wall.pbs from test E's job body (make_pbs.py of update 4, md5 dd3b525e8fb4) with explicit replacements, each
of which must occur exactly once: the wall's folder and inputs are the material's, the build and the R0b/jump steps go
through ox_wall.py (test E's scripts with the material's constants), the analysis reads the frozen bulk prediction.
Everything else -- resume rules (update 2), R0b and Newton steps (amendment 2), Newton jumps (amendment 3), stop files,
memory guard, results copy -- is test E's body unchanged."""
import hashlib
import sys

sys.path.insert(0, sys.argv[1])            # folder with make_pbs.py
import make_pbs as MP                     # noqa: E402

assert hashlib.md5(open(sys.argv[1] + "/make_pbs.py", "rb").read()).hexdigest().startswith("dd3b525e8fb4")

HEAD = """#!/bin/bash
#PBS -N p2w
#PBS -q workq
#PBS -l select=1:ncpus=20:mpiprocs=20:mem=48gb
#PBS -l walltime=36:00:00
#PBS -j oe
#PBS -o /scratch/marani/perovskite-twist/22_flexo/ox/p2_wall.out
# Part 1 supporting study (26 Nov 2026), wall stage for ONE material: qsub -v MAT=KNO (KNbO3) or MAT=PTO (PbTiO3); use
# p2_submit.sh wall MAT. The AO-centred 6+6 180-degree wall (60 atoms) at Ref. DS22's clamped cubic cell, LDA, ecutrho 720
# Ry, built and relaxed exactly as test E's AO6 (this is test E's job body; build, R0b and Newton jumps run test E's scripts
# through ox_wall.py with the material's constants): BFGS to 5e-5 eV/A, clean stops resume on resubmission, R0b solves for
# the offset change still to come and takes up to two Newton steps. Needs the bulk stage's ox/MAT/lda_ref.in (template),
# born/born.json and meta/frames_meta.json (start pattern). The analysis reads the wall against the bulk prediction frozen in
# ox/MAT/wall_constants.json (written when the bulk job's last frame finished); before that it reads nothing.
# Cost estimate (test E's AO6 in BaTiO3: 41-43 BFGS steps, 25-27 min per SCF on 20 cores): 17-22 h, plus R0b (3-7 SCFs).
# Never overwrites: results go to results/2026-11-26_ox/MAT/wall_AO6_<job>.
case "$MAT" in KNO|PTO) ;; *) echo "STOP: give the material: qsub -v MAT=KNO or MAT=PTO"; exit 1;; esac
WALL=AO6; NP=20; NK=5; MEMGB=48; MAXSEC=124200; BUILD="build --wall AO6"
"""

REPL = [
    ("P=/scratch/marani/perovskite-twist; F=$P/22_flexo; W=$P/19_twist; E=$F/wallE; ME=${PBS_JOBID%%.*}; T0=$(date +%s)\n",
     "P=/scratch/marani/perovskite-twist; F=$P/22_flexo; W=$P/19_twist; E=$F/wallE; ME=${PBS_JOBID%%.*}; T0=$(date +%s)\n"
     "X=$F/ox; D=$X/$MAT\n"),
    ("TPL=$P/14_bulk_recompute/train_000/scf.in; META=$F/feff_dft/frames_meta.json; FRAMEOUT=$F/direct720/N08_P0_g+1.30e-03/scf.out\n",
     "TPL=$D/lda_ref.in; META=$D/meta/frames_meta.json; FRAMEOUT=$D/frames/N08_Z0_g+1.30e-03/scf.out\n"),
    ("for f in $E/wallE_build.py $E/wallE_analysis.py $E/wallE_constants.json $E/wallE_resume.py $E/wallE_amend2.py $E/wallE_amendment_2.json $E/wallE_amendment_3.json $TPL $META; do\n",
     "for f in $E/wallE_build.py $E/wallE_analysis.py $E/wallE_resume.py $E/wallE_amend2.py $E/wallE_amendment_1.json $E/wallE_amendment_2.json $E/wallE_amendment_3.json $X/ox_wall.py $X/oxide_ctx.py $X/oxides.json $X/p2_readings.json $D/born/born.json $TPL $META; do\n"),
    ("RUN=$E/$WALL; mkdir -p $RUN && cd $RUN || exit 1\n", "RUN=$D/wall/$WALL; mkdir -p $RUN && cd $RUN || exit 1\n"),
    ('echo "== $(date \'+%m-%d %H:%M\') wallE $WALL on $(hostname), job $ME, $NP MPI x -nk $NK, max_seconds $MAXSEC"\n',
     'echo "== $(date \'+%m-%d %H:%M\') p2 wall $MAT $WALL on $(hostname), job $ME, $NP MPI x -nk $NK, max_seconds $MAXSEC"\n'),
    ('echo "   md5: build $(md5sum $E/wallE_build.py | cut -c1-12), analysis $(md5sum $E/wallE_analysis.py | cut -c1-12), constants $(md5sum $E/wallE_constants.json | cut -c1-12), ',
     'echo "   md5: ox_wall $(md5sum $X/ox_wall.py | cut -c1-12), oxide_ctx $(md5sum $X/oxide_ctx.py | cut -c1-12), oxides $(md5sum $X/oxides.json | cut -c1-12), build $(md5sum $E/wallE_build.py | cut -c1-12), analysis $(md5sum $E/wallE_analysis.py | cut -c1-12), '),
    ("export OMP_NUM_THREADS=1 PYTHONPATH=$E:$F:$W:$PYTHONPATH; }\n", "export OMP_NUM_THREADS=1 PYTHONPATH=$X:$E:$F:$W:$PYTHONPATH WALLE_DIR=$E; }\n"),
    ('A2 () { python -u $E/wallE_amend2.py "$@"; }\n', 'A2 () { python -u $X/ox_wall.py --mat $MAT a2 "$@"; }\n'),
    ('python -c "import bto_common, flexo_converse, eggbox_cells, r5b_common, scipy" || { echo "STOP: python modules not importable (PYTHONPATH $E:$F:$W)"; exit 1; }\n',
     'python -c "import bto_common, flexo_converse, eggbox_cells, r5b_common, scipy, oxide_ctx" || { echo "STOP: python modules not importable (PYTHONPATH $X:$E:$F:$W)"; exit 1; }\n'),
    ("  python -u $E/wallE_build.py $BUILD --out $RUN --maxsec $MAXSEC --template $TPL --meta $META || exit 1\n",
     "  python -u $X/ox_wall.py --mat $MAT $BUILD --out $RUN --maxsec $MAXSEC --template $TPL --meta $META || exit 1\n"),
    ("python -u $E/wallE_analysis.py analyze --root $E --constants $E/wallE_constants.json --frame-out $FRAMEOUT 2>&1 | tee $RUN/analysis_$ME.txt\n",
     "python -u $X/ox_wall.py --mat $MAT analyze --run $RUN --constants $D/wall_constants.json --frame-out $FRAMEOUT 2>&1 | tee $RUN/analysis_$ME.txt\n"),
    ("R=$P/results/2026-11-23_testE/${WALL}_$ME; mkdir -p $R\n", "R=$P/results/2026-11-26_ox/$MAT/wall_${WALL}_$ME; mkdir -p $R\n"),
    ("cp -p $E/wallE_build.py $E/wallE_analysis.py $E/wallE_constants.json $E/wallE_resume.py $E/wallE_amend2.py $E/wallE_amendment_*.json $R/ 2>/dev/null\n",
     "cp -p $E/wallE_build.py $E/wallE_analysis.py $E/wallE_resume.py $E/wallE_amend2.py $E/wallE_amendment_*.json $X/ox_wall.py $X/oxide_ctx.py $X/oxides.json $X/p2_readings.json $X/p2_wall.pbs $D/wall_constants.json $RUN/wall_readings_*.json $R/ 2>/dev/null\n"),
    ('echo "== $(date \'+%m-%d %H:%M\') wallE $WALL job done; results in $R"\n',
     'echo "== $(date \'+%m-%d %H:%M\') p2 wall $MAT $WALL job done; results in $R"\n'),
]

body = MP.BODY
for a, b in REPL:
    n = body.count(a)
    if n != 1:
        sys.exit(f"replacement source found {n} times:\n{a}")
    body = body.replace(a, b)
for bad in ("wallE_constants.json", "14_bulk_recompute", "feff_dft", "direct720/", "2026-11-23_testE"):
    if bad in body:
        sys.exit(f"left in the body: {bad}")
open(sys.argv[2], "w").write(HEAD + body)
print(f"wrote {sys.argv[2]}: test E body with {len(REPL)} replacements")
