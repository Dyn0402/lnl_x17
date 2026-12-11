#!/usr/bin/env bash
# combine_r12_all.sh <geom> <target name> [out dir name]   (lnl_x17 R12, 2026-12-09)
# Concatenate the per-job pair tables of every sample of one geometry into the tables the fit reads
# ($E/target/<out dir>/<variant>/, variant = lab5 / lab8 from geom lab8, and so on).  Light (I/O only): interactive
# lxplus, niced.  Safe to rerun while the campaign runs (it takes what exists): use another out dir for a partial look.
set -e
GEOM=$1; TN=$2; SEL=${3:-sel_r12}; RUN=${RUN:-R12}   # RUN=R12n for lab8n / pvt8n (variants lab5n, lab8n, ...)
E=/eos/experiment/ntof/data/x17/lnl
A=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12
source /cvmfs/sft.cern.ch/lcg/views/LCG_106/x86_64-el9-gcc13-opt/setup.sh > /dev/null 2>&1
T=$(mktemp -d /tmp/dneff_cb.XXXX)
for CAL in front full; do
  B=${GEOM%n}; SUF=${GEOM#$B}           # lab8n -> lab8 + n
  FV=5; [ $GEOM = lab8n ] && FV=45       # R12n's LAB cell is scored at 4.5 cm: variant lab45n
  [ $CAL = front ] && V=${B%8}$FV$SUF || V=${B%8}8$SUF
  O=$E/target/$SEL/$V; mkdir -p $O
  while read -r SMP NJ CH DN PF; do
    D=$E/$RUN/${DN}_${GEOM}/sel_$CAL
    [ -d $D ] || { echo "$D: not there yet"; continue; }
    rm -f $T/*.npz
    if [ $CH = 0 ]; then nice -n 19 python3 $A/combine_sel.py $D -o $T/$PF --expect $NJ
    else nice -n 19 python3 $A/combine_sel.py $D -o $T/$PF --chunk $CH --expect $NJ; fi
    rm -f $O/${PF}_c*_sel.npz $O/${PF}_sel.npz
    cp $T/*.npz $O/
  done <<LIST
X17_m16.8  20   0   X17_m16.8_$TN  R12_X17_m16.8_${TN}_c000
M1_18.15   600  100 M1_18.15_$TN   R12_M1_18.15_$TN
E1_18.15   600  100 E1_18.15_$TN   R12_E1_18.15_$TN
M1_15.1    400  100 M1_15.1_$TN    R12_M1_15.1_$TN
E1_15.1    400  100 E1_15.1_$TN    R12_E1_15.1_$TN
gam_8Be    400  100 gam_8Be_$TN    R12_gam_8Be_$TN
cosmicdisk 750  50  cosmicdisk_any R12_cosmicdisk_any
epc        ${NEPC:-2100} 0 epc_$TN R12epc_gam_8Be_$TN
LIST
done
rm -rf $T
ls $E/target/$SEL/$V | wc -l
