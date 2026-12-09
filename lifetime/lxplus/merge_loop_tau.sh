#!/usr/bin/env bash
# merge_loop_tau.sh   (lnl_x17 lifetime, runs TAU1 + TAU2, 2026-12-09)
# Runs merge_tau.sh every 20 min until the 40 tables exist (10 as-built: 2 targets x 5 tau; 30 cells: 3 geometries x
# 5 tau x 2 depths), up to 48 h.   setsid -f bash merge_loop_tau.sh > merge_loop_tau.log 2>&1 < /dev/null
S=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/tau
O=/eos/experiment/ntof/data/x17/lnl/target/sel_tau
for i in $(seq 1 144); do
  echo "== $(date +%F' '%T) pass $i"
  bash $S/merge_tau.sh TAU1 2>&1 | grep -v "of [0-9]* parts\|of [0-9]* tables"
  n=$(find $O -name "TAU1_*_sel.npz" | wc -l)
  echo "$n of 40 tables"
  [ $n -ge 40 ] && { echo "all merged"; break; }
  sleep 1200
done
