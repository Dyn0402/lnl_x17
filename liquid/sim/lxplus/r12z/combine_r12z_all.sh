#!/usr/bin/env bash
# combine_r12z_all.sh [face index ...]   (lnl_x17 R12z, 2026-12-13; from combine_r12_all.sh)
# Concatenate the per-job pair tables of every R12z sample into the tables the fit reads, one variant per cut-out face
# of r12z/ill_pairs.py SIZES: $E/target/sel_r12z/pvtz<kk>_<U>x<V>/ (front 5 cm of the oversized 76 x 76 x 8 cm plate).
# Light (I/O only): interactive lxplus, niced.  Safe to rerun while the campaign runs (it takes what exists).
set -e
ZS=${*:-$(seq 0 13)}
GEOM=pvt8z; TN=dome300; RUN=R12z; SEL=${SEL:-sel_r12z}
E=/eos/experiment/ntof/data/x17/lnl
A=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12z
source /cvmfs/sft.cern.ch/lcg/views/LCG_106/x86_64-el9-gcc13-opt/setup.sh > /dev/null 2>&1
SIZES=(52x47 56x51 60x54 64x58 68x62 72x65 76x69 58x58 64x64 70x70 76x76 64x70 64x76 76x58)
T=$(mktemp -d /tmp/dneff_cbz.XXXX)
for Z in $ZS; do
  V=pvtz$(printf %02d $Z)_${SIZES[$Z]}
  O=$E/target/$SEL/$V; mkdir -p $O
  echo "== $V $(date +%T)"
  while read -r SMP NJ CH DN PF; do
    D=$E/$RUN/${DN}_${GEOM}/sel_z$Z
    [ -d $D ] || { echo "$D: not there yet"; continue; }
    rm -f $T/*.npz
    if [ $CH = 0 ]; then nice -n 19 python3 $A/combine_sel.py $D -o $T/$PF --expect $NJ
    else nice -n 19 python3 $A/combine_sel.py $D -o $T/$PF --chunk $CH --expect $NJ; fi
    rm -f $O/${PF}_c*_sel.npz $O/${PF}_sel.npz
    cp $T/*.npz $O/
  done <<LIST
X17_m16.8  20   0   X17_m16.8_$TN  R12_X17_m16.8_${TN}_c000
X17t_m16.8 20   0   X17t_m16.8_$TN R12_X17t_m16.8_${TN}_c000
M1_18.15   600  100 M1_18.15_$TN   R12_M1_18.15_$TN
E1_18.15   600  100 E1_18.15_$TN   R12_E1_18.15_$TN
M1_15.1    400  100 M1_15.1_$TN    R12_M1_15.1_$TN
E1_15.1    400  100 E1_15.1_$TN    R12_E1_15.1_$TN
gam_8Be    400  100 gam_8Be_$TN    R12_gam_8Be_$TN
cosmicdisk 750  50  cosmicdisk_any R12_cosmicdisk_any
epc        ${NEPC:-2100} 0 epc_$TN R12epc_gam_8Be_$TN
LIST
  echo "$V: $(ls $O | wc -l) tables"
done
rm -rf $T
echo DONE
