#!/usr/bin/env bash
# run_job_tau3.sh <tag> <seed> <nevents per sub-run> <eos sample dir> <prefix> <argfile> <nsub> <mode>
# (lnl_x17 lifetime/layers, run TAU3, 2026-12-16; from r12/run_job_r12.sh)
# NSUB Geant4 sub-runs (seeds seed, seed+1, ...) of the lnl_layers binary; each sub-run reduced on its own:
#   lnl_reduce.py + lnl_time.py (as R12) and ly_reduce.py (the layer truth, parts_ly).
#   mode parts: the three parts of every sub-run to $D/parts_{lnl,time,ly}, and one pair table per job
#               ($D/sel_front: LEG=wall CAL=front, the 5 cm PVT plate pvt5n; singles kept)
#   mode sel:   the conversion runs: one pair table per job (DROP_SG=1, no singles); parts only for the first
#               KEEP_PARTS jobs
# Everything in the scratch dir, out with eosio (checksummed); ROOT deleted after each sub-run.
set -eo pipefail
TAG=$1; SEED=$2; NEV=$3; D=$4; PFX=$5; AF=$6; NSUB=${7:-1}; MODE=${8:-parts}
G=/afs/cern.ch/work/d/dneff/git/x17_lnl/MX17_Full_Geant_layers
A=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/tau3
EXE=$(sed -n 1p $AF)
ARGS=$(sed -n 2p $AF)
LCG=/cvmfs/sft.cern.ch/lcg/views/LCG_106/x86_64-el9-gcc13-opt/setup.sh
EOSIO=/afs/cern.ch/user/d/dneff/bin/eosio
cd "${_CONDOR_SCRATCH_DIR:-$PWD}"
echo "node $(hostname) tag $TAG seed $SEED n $NSUB x $NEV mode $MODE $(date)"
mkdir -p parts_lnl parts_time parts_ly sel_front
: > job.log
for k in $(seq 0 $((NSUB - 1))); do
  P=${PFX}_${TAG}s$k
  ( set +u; source $G/scripts/setup_lxplus.sh > /dev/null 2>&1
    $EXE -t 1 -n $NEV -o ./$P -s $((SEED + k)) $ARGS > $P.log 2>&1 )
  grep -q "Run Summary" $P.log || { echo "sim $k did not finish"; tail -30 $P.log; exit 1; }
  if grep -q "Overlap is detected" $P.log; then echo "geometry overlap"; grep -A6 "Overlap is detected" $P.log | head -30; exit 1; fi
  [ $k = 0 ] && grep -n "TAU3 layers\|layer .:\|foil .:\|end cap\|Backing\|Holder\|Chamber\|conversion biased\|Scintillator scored" $P.log | head -24
  echo "sub-run $k: $(ls -la ${P}_t0.root | awk '{print $5}') bytes $(date +%T)"
  ( set +u; source $LCG > /dev/null 2>&1
    python3 $A/lnl_reduce.py ${P}_t0.root -o parts_lnl/${P}_t0.npz
    python3 $A/lnl_time.py ${P}_t0.root -o parts_time/${P}_t0.npz
    python3 $A/ly_reduce.py ${P}_t0.root -o parts_ly/${P}_t0.npz )
  rm -f ${P}_t0.root
  { echo "== sub-run $k"; head -80 $P.log; echo ...; tail -25 $P.log; } >> job.log
  rm -f $P.log
done
# one pair table per job (front 5 cm of the plate = pvt5n, wall-only legs), from the local parts
SG=""; [ $MODE = sel ] && SG=1
( set +u; source $LCG > /dev/null 2>&1
  NEED_LY=1 LEG=wall CAL=front DROP_SG=$SG ARM_PHI=0,0,0,0 python3 $A/lnl_merge_layers.py parts_lnl/*.npz \
    -o sel_front/${PFX}_${TAG}_sel.npz | head -1 )
$EOSIO out sel_front/${PFX}_${TAG}_sel.npz $D/sel_front/${PFX}_${TAG}_sel.npz
n=$((10#${TAG#job}))
if [ $MODE = parts ] || [ $n -lt ${KEEP_PARTS:-10} ]; then
  for f in parts_lnl/*.npz; do
    b=$(basename $f)
    for s in parts_lnl parts_time parts_ly; do $EOSIO out $s/$b $D/$s/$b; done
  done
fi
$EOSIO out job.log $D/logs/${PFX}_$TAG.log
rm -rf parts_lnl parts_time parts_ly sel_front job.log
echo "done $(date)"
