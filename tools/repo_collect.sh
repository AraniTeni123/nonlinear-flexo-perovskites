#!/bin/bash
# repo_collect.sh (7 Dec 2026): gathers, for the paper's repository, the code as installed on the cml cluster, the
# registration files and the small result files. Quantum ESPRESSO outputs, restart data and archives are left out: they go
# to the Materials Cloud Archive. Listing and copying only: nothing is computed and nothing in the project tree is changed.
#
#   bash repo_collect.sh inventory                 what would be collected, group by group, with sizes; changes nothing
#   bash repo_collect.sh collect [RESULTS_DIR ...] copies into $P/repo_stage_<stamp>/ and packs $P/repo_stage_<stamp>.tgz
#
# Groups:
#   code     the top level (not subfolders) of 22_flexo, prot, ox, wallE and checks/conv_tight, plus onfree.sh and
#            qe_env.sh: *.py *.pbs *.sh *.json *.txt *.md *.in of at most 1 MB, not backups or older versions
#            (*.before_* *superseded* *.bak *.orig *~) and not logs or outputs (*.log *.out *.err).
#   results  each RESULTS_DIR given (relative to $P; default: results/2026-11-28_prot results/2026-11-26_ox): every file
#            of at most MAXKB (default 1024 KB), except QE outputs (relax.out* scf.out* *.out), restart and wavefunction
#            data (anything under out/ or *.save/, *.wfc* *.dat *.hub*), pseudopotentials (*.upf *.UPF) and archives
#            (*.tgz *.tar *.gz *.zip).
#   walls    the final coordinates of every converged wall (a DONE file in prot/<cell>/wall/<WALL>/ or ox/<MAT>/wall/<WALL>/),
#            cut from its last relax.out piece between 'Begin final coordinates' and 'End final coordinates'.
#   archives name, size and date of every results/*.tgz (the archives themselves go to the Materials Cloud Archive).
# The stage also holds SOURCES.tsv (staged path, source path, bytes, modification time) and MD5SUMS of every staged file.
# The inventory lists every results/ folder, so that the RESULTS_DIR list can be chosen from it.
set -u
P=${REPO_ROOT:-/scratch/marani/perovskite-twist}; F=$P/22_flexo; MAXKB=${MAXKB:-1024}
MODE=${1:-inventory}; shift 2>/dev/null
CODEDIRS="22_flexo 22_flexo/prot 22_flexo/ox 22_flexo/wallE 22_flexo/checks/conv_tight"
ENVFILES="onfree.sh 19_twist/twist_r2/qe_env.sh"
DEFAULT_RESULTS="results/2026-11-28_prot results/2026-11-26_ox"
cd $P || { echo "STOP: $P not found"; exit 1; }

code_files () {   # code_files DIR: the code files of DIR's top level, one per line
  find "$1" -maxdepth 1 -type f -size -$((1024 + 1))k \( -name '*.py' -o -name '*.pbs' -o -name '*.sh' -o -name '*.json' \
    -o -name '*.txt' -o -name '*.md' -o -name '*.in' \) ! -name '*.before_*' ! -name '*superseded*' ! -name '*.bak' \
    ! -name '*.orig' ! -name '*~' ! -name '*.log' ! -name '*.out' ! -name '*.err' 2>/dev/null | sort
}
result_files () {   # result_files DIR: the small result files under DIR, one per line
  find "$1" -type f -size -$((MAXKB + 1))k ! -path '*/out/*' ! -path '*.save/*' ! -name 'relax.out*' ! -name 'scf.out*' \
    ! -name '*.out' ! -name '*.wfc*' ! -name '*.dat' ! -name '*.hub*' ! -name '*.upf' ! -name '*.UPF' ! -name '*.tgz' \
    ! -name '*.tar' ! -name '*.gz' ! -name '*.zip' 2>/dev/null | sort
}
wall_dirs () {    # converged wall folders
  for d in 22_flexo/prot/*/wall/* 22_flexo/ox/*/wall/*; do [ -d "$d" ] && [ -f "$d/DONE" ] && echo "$d"; done
}
bytes () { awk '{s += $1} END {printf "%.1f MB", s / 1048576}'; }
sizes () { while IFS= read -r f; do stat -c %s "$f"; done; }

case $MODE in
inventory)
  echo "== code (top level of each folder; files of at most 1 MB)"
  for d in $CODEDIRS; do
    n=$(code_files $d | wc -l); s=$(code_files $d | sizes | bytes)
    nb=$(find $d -maxdepth 1 -type f \( -name '*.before_*' -o -name '*superseded*' -o -name '*.bak' -o -name '*.orig' \) 2>/dev/null | wc -l)
    printf '   %-30s %5d files, %s (older versions left out: %d)\n' "$d" "$n" "$s" "$nb"
  done
  for f in $ENVFILES; do [ -f $f ] && printf '   %-30s present\n' "$f" || printf '   %-30s MISSING\n' "$f"; done
  echo "== results/ folders (all of them; the collected part: files of at most ${MAXKB} KB, outputs and data left out)"
  for d in results/*/; do
    d=${d%/}; t=$(du -s --block-size=1M "$d" 2>/dev/null | cut -f1); n=$(find "$d" -type f 2>/dev/null | wc -l)
    k=$(result_files "$d" | wc -l); ks=$(result_files "$d" | sizes | bytes)
    printf '   %-44s %7s MB in %6d files; collected %6d files, %s; newest %s\n' "$d" "$t" "$n" "$k" "$ks" \
      "$(find "$d" -type f -printf '%TY-%Tm-%Td\n' 2>/dev/null | sort | tail -n 1)"
  done
  echo "== results/ archives (listed only)"
  ls -l --time-style=+%Y-%m-%d results/*.tgz 2>/dev/null | awk '{printf "   %-56s %9.1f MB  %s\n", $7, $5 / 1048576, $6}'
  echo "== converged walls (final coordinates would be cut from the last relax.out piece)"
  wall_dirs | while read -r d; do l=$(ls -v $d/relax.out.* 2>/dev/null | tail -n 1)
    if [ -z "$l" ]; then printf '   %-40s no relax.out piece\n' "$d"; continue; fi
    printf '   %-40s last piece %-14s %s, final coordinates blocks: %s\n' "$d" "${l##*/}" \
      "$(stat -c %s "$l" | bytes)" "$(grep -c 'Begin final coordinates' "$l")"; done
  echo "== nothing was changed. To collect: bash repo_collect.sh collect [RESULTS_DIR ...] (default: $DEFAULT_RESULTS)"
  ;;
collect)
  RES=${*:-$DEFAULT_RESULTS}
  for r in $RES; do [ -d "$r" ] || { echo "STOP: $r is not a folder under $P"; exit 1; }; done
  STAMP=$(date +%Y%m%d_%H%M); S=$P/repo_stage_$STAMP
  [ -e $S ] || [ -e $S.tgz ] && { echo "STOP: $S already exists"; exit 1; }
  mkdir -p $S/code $S/results $S/walls || exit 1
  printf 'staged\tsource\tbytes\tmodified\n' > $S/SOURCES.tsv
  put () {   # put SRC DEST(relative to the stage)
    mkdir -p "$S/$(dirname "$2")" && cp -p "$1" "$S/$2" \
      && printf '%s\t%s\t%s\t%s\n' "$2" "$P/$1" "$(stat -c %s "$1")" "$(date -r "$1" '+%Y-%m-%d %H:%M')" >> $S/SOURCES.tsv
  }
  for d in $CODEDIRS; do g=$(echo $d | sed 's#^22_flexo/##; s#^22_flexo$#22_flexo#; s#/#_#g')
    code_files $d | while IFS= read -r f; do put "$f" "code/$g/${f##*/}"; done; done
  for f in $ENVFILES; do [ -f $f ] && put "$f" "code/env/${f##*/}"; done
  for r in $RES; do result_files "$r" | while IFS= read -r f; do put "$f" "$f"; done; done
  wall_dirs | while read -r d; do l=$(ls -v $d/relax.out.* 2>/dev/null | tail -n 1); [ -n "$l" ] || continue
    n=$(echo "$d" | sed 's#^22_flexo/##; s#/wall/#_#; s#/#_#g')
    awk '/Begin final coordinates/{f=1} f{print} /End final coordinates/{f=0}' "$l" > "$S/walls/${n}_final_coordinates.txt"
    printf '%s\t%s\t%s\t%s\n' "walls/${n}_final_coordinates.txt" "$P/$l (final coordinates block)" \
      "$(stat -c %s $S/walls/${n}_final_coordinates.txt)" "$(date -r "$l" '+%Y-%m-%d %H:%M')" >> $S/SOURCES.tsv
  done
  ls -l --time-style=+%Y-%m-%d results/*.tgz 2>/dev/null | awk '{print $7 "\t" $5 "\t" $6}' > $S/archives_on_cluster.tsv
  ( cd $S && find . -type f ! -name MD5SUMS -print0 | sort -z | xargs -0 md5sum > MD5SUMS )
  tar -czf $S.tgz -C $P repo_stage_$STAMP || { echo "STOP: tar failed"; exit 1; }
  echo "staged $(($(wc -l < $S/SOURCES.tsv) - 1)) files in $S"
  echo "   code $(find $S/code -type f | wc -l), results $(find $S/results -type f | wc -l), walls $(find $S/walls -type f | wc -l)"
  echo "archive: $S.tgz, $(stat -c %s $S.tgz) bytes, md5 $(md5sum < $S.tgz | cut -c1-32)"
  ;;
*) echo "usage: bash repo_collect.sh inventory | collect [RESULTS_DIR ...]"; exit 1;;
esac
