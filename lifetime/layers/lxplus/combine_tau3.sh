#!/usr/bin/env bash
# combine_tau3.sh [sample glob]   (lnl_x17 TAU3, 2026-12-16)
# For every finished TAU3 sample (all jobs have their sel_front table), combine_tau3.py into
# /eos/experiment/ntof/data/x17/lnl/TAU3/sel/<geom>/TAU3_<sample>_sel.npz (skips existing; delete one to redo).
# Interactive lxplus, niced; output with xrdcp.  FORCE=1 combines also incomplete samples.
E=/eos/experiment/ntof/data/x17/lnl/TAU3
X=root://eosexperiment.cern.ch
S=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/tau3
source /cvmfs/sft.cern.ch/lcg/views/LCG_106/x86_64-el9-gcc13-opt/setup.sh > /dev/null 2>&1
T=$(mktemp -d /tmp/dneff_c3.XXXX)
for D in $E/${1:-*}_*; do
  [ -f $D/RUN_INFO.txt ] || continue
  N=$(basename $D); G=${N##*_}; SMP=${N%_*}
  NJ=$(sed -n 2p $D/RUN_INFO.txt | awk '{print $1}')
  out=$E/sel/$G/TAU3_${SMP}_sel.npz
  [ -e $out ] && continue
  n=$(ls $D/sel_front 2>/dev/null | wc -l)
  [ $n = $NJ ] || [ -n "$FORCE" ] || { echo "$N: $n of $NJ"; continue; }
  mkdir -p $E/sel/$G
  nice -n 19 python3 $S/combine_tau3.py $D/sel_front -o $T/m.npz --expect $NJ $([ $SMP = epcb ] && echo --wfac) | tail -2 | sed "s|^|$N: |"
  xrdcp -s -f $T/m.npz $X/$out && rm -f $T/m.npz && echo "  -> $out"
done
rm -rf $T
