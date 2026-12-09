#!/usr/bin/env bash
# merge_r12.sh <run> <sample> <target name> <geom> <chunk size>   (lnl_x17 R12, 2026-12-09)
# Merge the parts of one R12 sample in fixed chunks, once per depth: CAL=front (the front 5 cm of the slab) and
# CAL=full (8 cm), with wall-only legs (r12/lnl_merge_cell.py).  Interactive lxplus, one chunk at a time, xrdcp out.
#   out: $E/target/${SEL:-sel_r12}/<geom base>5 and <geom base>8, files R12_<sample>_<target>_c###_sel.npz
# A chunk is written only when all its parts exist; rerun to pick up later parts.  NPARTS=<n> is the expected total.
set -e
RUN=$1; SMP=$2; TN=$3; GEOM=$4; CS=${5:-20}
E=/eos/experiment/ntof/data/x17/lnl
R=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12
X=root://eosexperiment.cern.ch
D=$E/$RUN/${SMP}_${TN}_${GEOM}
source /cvmfs/sft.cern.ch/lcg/views/LCG_106/x86_64-el9-gcc13-opt/setup.sh > /dev/null 2>&1
T=$(mktemp -d /tmp/dneff_mc.XXXX)
xrdfs $X ls $D/parts_lnl | xargs -n1 basename | sort > $T/l
xrdfs $X ls $D/parts_time | xargs -n1 basename | sort > $T/t
comm -12 $T/l $T/t > $T/both
NP=${NPARTS:-$(wc -l < $T/both)}
nc=$(( (NP + CS - 1) / CS ))
echo "$SMP $TN $GEOM: $(wc -l < $T/both) of $NP parts; $nc chunks of $CS"
for c in $(seq 0 $((nc - 1))); do
  lo=$((c * CS + 1)); hi=$(( (c + 1) * CS < NP ? (c + 1) * CS : NP ))
  [ $(wc -l < $T/both) -ge $hi ] || continue
  sed -n "${lo},${hi}p" $T/both | sed "s|^|$D/parts_lnl/|" > $T/chunk
  for CAL in front full; do
    [ $CAL = front ] && V=${GEOM%8}5 || V=${GEOM%8}8
    out=$E/target/${SEL:-sel_r12}/$V/${RUN}_${SMP}_${TN}_c$(printf %03d $c)_sel.npz
    xrdfs $X stat $out > /dev/null 2>&1 && continue
    xrdfs $X mkdir -p $E/target/${SEL:-sel_r12}/$V
    LEG=wall CAL=$CAL ARM_PHI=0,0,0,0 nice -n 19 python3 $R/lnl_merge_cell.py $(cat $T/chunk) -o $T/m.npz | head -1
    xrdcp -s -f $T/m.npz $X/$out && rm -f $T/m.npz && echo "  chunk $c $CAL -> $out"
  done
done
rm -rf $T
