#!/usr/bin/env bash
# run_r12_fits.sh [variant ...]   (lnl_x17 liquid/CELL_DESIGN.md section 11, 2026-12-10)
# The R12 reach fits, one variant at a time, so the ucla disk holds one variant's tables (~8 GB) at once:
#   fetch the combined chunk tables from EOS -> combine_r12.py -> delete the chunks -> E_sum window scan ('all' pair,
#   11 windows) -> reach at the best window (all, horiz, vert; with the two MC halves) -> delete the merged tables.
# Every fit task is cached in liquid/out/parts/, so the last step (all variants, no table read) writes the full CSVs:
#   liquid/out/cell_nd_scan_v1.csv, liquid/out/cell_nd_reach_v1.csv.
# One worker: an 'all' task peaks at ~50 GB on the 62 GB desktop.  Takes ~1 h per variant.
# KEEP=1 keeps the merged tables.
set -e
cd "$(dirname "$0")/../.."
PY=${PY:-$HOME/PycharmProjects/nTof_x17/.venv/bin/python}
W=${WORK_DATA:-/media/ucla/work}/x17_facility_search
VARS=${*:-lab5 lab8 thin5 thin8 pvt5 pvt8}
for V in $VARS; do
  echo "=== $V $(date)"
  if [ "$(ls $W/sel_r12/$V/*.npz 2> /dev/null | wc -l)" -lt 22 ]; then
    mkdir -p $W/sel_r12_chunks
    rsync -a lxplus:/eos/experiment/ntof/data/x17/lnl/target/sel_r12/$V $W/sel_r12_chunks/
    n=$(ls $W/sel_r12_chunks/$V | wc -l)
    [ $n = 41 ] || { echo "$V: $n chunk tables, expected 41"; exit 1; }
    $PY liquid/sim/combine_r12.py $V
    rm -rf $W/sel_r12_chunks/$V
  fi
  $PY liquid/sim/cell_nd.py scan --variants $V --pairs all --coarse --tag _v1 -j 1
  $PY liquid/sim/cell_nd.py reach --variants $V --halves --tag _v1 -j 1
  [ -n "$KEEP" ] || rm -rf $W/sel_r12/$V
done
# the full tables from the cache (no fit is rerun when every variant above is done)
$PY liquid/sim/cell_nd.py scan --variants lab5 lab8 thin5 thin8 pvt5 pvt8 --pairs all --coarse --tag _v1 -j 1
$PY liquid/sim/cell_nd.py reach --variants lab5 lab8 thin5 thin8 pvt5 pvt8 --halves --tag _v1 -j 1
echo "ALLDONE $(date)"
