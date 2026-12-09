#!/usr/bin/env bash
# merge_tau.sh [run]   (lnl_x17 lifetime, runs TAU1 + TAU2, 2026-12-09)
# Merges every finished X17 lifetime sample into the tables the fits read, in $E/target/sel_tau/:
#   asb_<target>/<run>_X17_tau<tau>_<target>_sel.npz   as-built four arms: lnl_merge_rot.py over all parts
#                                                        (ARM_PHI=0,0,0,0, as the L18 chunks of merge_chunks.sh)
#   <variant>/<run>_X17_tau<tau>_dome300_sel.npz          R12 cells: combine_sel.py over the per-job tables; variant as R12
#                                                        (lab5 = front 5 cm, lab8 = full 8 cm; pvt5/pvt8; thin5/thin8)
# A sample is merged only when every job has its output; existing tables are skipped (delete one to redo it).
# Interactive lxplus, niced; output with xrdcp.
RUN=${1:-TAU1}
E=/eos/experiment/ntof/data/x17/lnl
X=root://eosexperiment.cern.ch
L15=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/l15
R12=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12
source /cvmfs/sft.cern.ch/lcg/views/LCG_106/x86_64-el9-gcc13-opt/setup.sh > /dev/null 2>&1
T=$(mktemp -d /tmp/dneff_mt.XXXX)
for D in $E/$RUN/X17_m16.8_tau*; do
  [ -d $D ] || continue
  N=$(basename $D)                                   # X17_m16.8_tau4.9_dome300_asb
  G=${N##*_}; rest=${N%_*}; TN=${rest##*_}; TAU=${rest#X17_m16.8_tau}; TAU=${TAU%_*}
  NJ=$(sed -n 2p $D/RUN_INFO.txt | awk '{print $1}'); NSUB=$(sed -n 2p $D/RUN_INFO.txt | awk '{print $3}')
  if [ $G = asb ]; then
    out=$E/target/sel_tau/asb_$TN/${RUN}_X17_tau${TAU}_${TN}_sel.npz
    [ -e $out ] && continue
    nl=$(ls $D/parts_lnl 2>/dev/null | wc -l); nt=$(ls $D/parts_time 2>/dev/null | wc -l)
    [ $nl = $((NJ * NSUB)) ] && [ $nt = $nl ] || { echo "$N: $nl of $((NJ * NSUB)) parts"; continue; }
    mkdir -p $(dirname $out)
    ARM_PHI=0,0,0,0 nice -n 19 python3 $L15/lnl_merge_rot.py $D/parts_lnl/*.npz -o $T/m.npz | tail -1 | sed "s|^|$N: |"
    xrdcp -s -f $T/m.npz $X/$out && rm -f $T/m.npz && echo "  -> $out"
  else
    for CAL in front full; do
      [ $CAL = front ] && V=${G%8}5 || V=${G%8}8
      out=$E/target/sel_tau/$V/${RUN}_X17_tau${TAU}_${TN}_sel.npz
      [ -e $out ] && continue
      n=$(ls $D/sel_$CAL 2>/dev/null | wc -l)
      [ $n = $NJ ] || { echo "$N $CAL: $n of $NJ tables"; continue; }
      mkdir -p $(dirname $out)
      nice -n 19 python3 $R12/combine_sel.py $D/sel_$CAL -o $T/m --expect $NJ | tail -1 | sed "s|^|$N $CAL: |"
      xrdcp -s -f $T/m_sel.npz $X/$out && rm -f $T/m_sel.npz && echo "  -> $out"
    done
  fi
done
rm -rf $T
