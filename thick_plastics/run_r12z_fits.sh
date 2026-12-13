#!/usr/bin/env bash
# run_r12z_fits.sh [variant ...]   (lnl_x17 thick_plastics/PLATE_SIZE.md section 2, 2026-12-13; from liquid/sim/run_r12_fits.sh)
# The R12z reach fits, one cut-out face at a time, so the ucla disk holds one variant's tables at once:
#   fetch the chunk tables from EOS (target/sel_r12z/<variant>) -> liquid/sim/combine_r12.py -> $W/sel_r12/<variant>
#   (+ the X17 tau = 4.9 ps table as it is) -> E_sum window scan
#   ('all' pair, 11 windows) -> reach at the best window (all, horiz, vert; MC halves only with HALVES=1)
#   -> with TAU=1 also the reach with the X17 of tau = 4.9 ps (TA_X17_TABLE, tag _v1tau) -> delete the tables.
# Fits are cached in liquid/out/parts/, so rerunning resumes.  Run as a user service with a memory cap:
#   systemd-run --user --unit=r12zfits -p MemoryMax=30G -p MemorySwapMax=0 -E HOME -E PATH -E SSH_AUTH_SOCK -E WORK_DATA \
#       bash -c 'bash ~/PycharmProjects/lnl_x17/thick_plastics/run_r12z_fits.sh > $WORK_DATA/lnl_x17/r12z_fits.log 2>&1'
set -e
cd "$(dirname "$0")/.."
PY=${PY:-$HOME/PycharmProjects/nTof_x17/.venv/bin/python}
W=${WORK_DATA:-/media/ucla/work}/x17_facility_search
ALL="pvtz03_64x58 pvtz08_64x64 pvtz05_72x65 pvtz09_70x70 pvtz10_76x76 pvtz01_56x51 pvtz06_76x69 pvtz04_68x62 pvtz07_58x58 pvtz00_52x47 pvtz02_60x54 pvtz11_64x70 pvtz12_64x76 pvtz13_76x58"
VARS=${*:-$ALL}
for V in $VARS; do
  echo "=== $V $(date)"
  if [ "$(ls $W/sel_r12/$V/*.npz 2> /dev/null | wc -l)" -lt 22 ]; then
    mkdir -p $W/sel_r12_chunks
    rsync -a lxplus:/eos/experiment/ntof/data/x17/lnl/target/sel_r12z/$V $W/sel_r12_chunks/
    n=$(ls $W/sel_r12_chunks/$V | wc -l)
    [ $n = 42 ] || { echo "$V: $n chunk tables, expected 42"; exit 1; }
    $PY liquid/sim/combine_r12.py $V
    cp $W/sel_r12_chunks/$V/R12_X17t_m16.8_dome300_c000_sel.npz $W/sel_r12/$V/
    rm -rf $W/sel_r12_chunks/$V
  fi
  n=$(ls $W/sel_r12/$V | wc -l); echo "$V: $n tables"
  $PY liquid/sim/cell_nd.py scan --variants $V --pairs all --coarse --tag _z1 -j 1
  H=; [ -n "$HALVES" ] && H=--halves
  $PY liquid/sim/cell_nd.py reach --variants $V $H --tag _z1 -j 1
  if [ -n "$TAU" ]; then
    TA_X17_TABLE="$W/sel_r12/{variant}/R12_X17t_m16.8_dome300_c000_sel.npz" \
      $PY liquid/sim/cell_nd.py reach --variants $V --pairs all --tag _z1tau -j 1 --win $(python3 - "$V" <<'PY'
import sys, pandas as pd
s = pd.read_csv('liquid/out/cell_nd_scan_z1.csv').dropna(subset=['days_floor1'])
g = s[(s.variant == sys.argv[1]) & (s.resp == 'LNL calibrated')]
print(*g.loc[g.days_floor1.idxmin(), 'ecut'].split('-'))
PY
)
  fi
  [ -n "$KEEP" ] || rm -rf $W/sel_r12/$V
done
$PY liquid/sim/cell_nd.py scan --variants $ALL --pairs all --coarse --tag _z1 -j 1 || true
$PY liquid/sim/cell_nd.py reach --variants $ALL --tag _z1 -j 1 || true
echo "ALLDONE $(date)"
