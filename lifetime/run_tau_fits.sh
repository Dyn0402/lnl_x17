#!/usr/bin/env bash
# run_tau_fits.sh [-j N]   (lnl_x17 lifetime, runs TAU1 + TAU2, 2026-12-09)
# The reach fits with the X17 table of each lifetime (TA_X17_TABLE), everything else as the proposal's reference:
#   1. fetch the merged tables (lxplus merge_loop_tau.sh -> EOS target/sel_tau) to $WORK_DATA/x17_facility_search/sel_tau
#   2. as-built four arms, dome300: run_l19.sh's reach row (horiz, 11 µm, L19 external conversions) per tau, tags _tau<t>_dome300
#   3. as-built four arms, ogAl300cu12r8m4 (R10's configuration), per tau, tags _tau<t>_ogAl
#   4. the R12 cells (cell_nd.py; needs R12's own tables in sel_r12 first, liquid/CELL_DESIGN.md section 11), tags _tau<t>
#   5. lifetime/tau_summary.py: one table of days to 3 sigma and selected signal vs tau -> lifetime/out/tau_reach.csv
# Compare lifetimes within these samples only (same seeds at every tau): the X17 template statistics alone move the
# days by ~10 % against the proposal's L10 + L18 X17 (9 Dec: 213 d with L18 only vs 241 d).
set -e
J=${1:-6}
cd "$(dirname "$0")/.."
PY=${PY:-$HOME/PycharmProjects/nTof_x17/.venv/bin/python}
export WORK_DATA=${WORK_DATA:-/media/ucla/work} OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
T=$WORK_DATA/x17_facility_search/sel_tau
mkdir -p $T
# fetch with xrootd (the FUSE view of a freshly xrdcp'd file can be stale on the lxplus node: rsync saw it "vanish")
X=root://eosexperiment.cern.ch; R=/eos/experiment/ntof/data/x17/lnl/target/sel_tau
for d in $(ssh lxplus "xrdfs $X ls $R"); do
  for f in $(ssh lxplus "xrdfs $X ls $d" | grep "/TAU1_.*_sel.npz$"); do
    l=$T/${f#$R/}; [ -s $l ] && continue
    mkdir -p $(dirname $l); ssh lxplus "xrdcp -s $X/$f -" > $l.part && mv $l.part $l && echo "fetched ${f#$R/}"
  done
done
TAUS="0 2 4.9 10 26"
for tau in $TAUS; do
  f=$T/asb_dome300/TAU1_X17_tau${tau}_dome300_sel.npz
  [ -e $f ] || { echo "not merged yet: $f"; continue; }
  TA_X17_TABLE=$f TA_EPC_RUN=L19 LI_UG=587 $PY sim2arm/two_arm_nd.py reach --pairs horiz \
    --resps 'LNL calibrated' 'LNL calibrated, LS off' --levels 'MM 15° + TOF' --mcs direct transplant -j $J \
    --tag _tau${tau}_dome300 | grep -v "^  pointing"
done
for tau in $TAUS; do
  f=$T/asb_ogAl300cu12r8m4/TAU1_X17_tau${tau}_ogAl300cu12r8m4_sel.npz
  [ -e $f ] || { echo "not merged yet: $f"; continue; }
  TA_CFG=ogAl300cu12r8m4 TA_X17_TABLE=$f LI_UG=587 $PY sim2arm/two_arm_nd.py reach --pairs horiz \
    --resps 'LNL calibrated' 'LNL calibrated, LS off' --levels 'MM 15° + TOF' --mcs direct -j $J \
    --tag _tau${tau}_ogAl | grep -v "^  pointing"
done
if ls $WORK_DATA/x17_facility_search/sel_r12/lab8/R12_M1_18.15_dome300_bigP_sel.npz > /dev/null 2>&1; then
  for tau in $TAUS; do
    ls $T/lab8/TAU1_X17_tau${tau}_dome300_sel.npz > /dev/null 2>&1 || { echo "cells: tau $tau not merged yet"; continue; }
    # one E_sum window for every tau (CELL_WIN: set it to the best window of R12's own scan, CELL_DESIGN section 11)
    TA_X17_TABLE="$T/{variant}/TAU1_X17_tau${tau}_dome300_sel.npz" $PY liquid/sim/cell_nd.py reach \
      --variants lab5 lab8 pvt5 pvt8 thin5 thin8 --pairs horiz all --win ${CELL_WIN:-12 18} -j $J --tag _tau${tau} \
      | grep -v "^  pointing"
  done
else
  echo "cells: R12's own tables are not in sel_r12 yet (combine_r12.py, CELL_DESIGN section 11)"
fi
$PY lifetime/tau_summary.py
