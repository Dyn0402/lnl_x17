#!/usr/bin/env bash
# run_job_r12.sh <tag> <seed> <nevents per sub-run> <eos sample dir> <prefix> <argfile> <nsub> <mode>   (lnl_x17 R12, 2026-12-09)
# R12: the calorimeter cell behind the SiPM wall (liquid/CELL_DESIGN.md).  NSUB Geant4 sub-runs of <nevents> each
# (seeds seed, seed+1, ...); each sub-run is reduced on its own, because the reduction reads the whole ROOT file.
#   mode parts: one part per sub-run to $D/parts_lnl and $D/parts_time (merged later by merge_r12.sh)
#   mode sel:   the high-statistics gamma run (external conversions): one pair table per job and per depth
#               ($D/sel_front, $D/sel_full; wall-only legs, no singles); the parts only for the first KEEP_PARTS jobs
# Everything in the scratch dir, out with eosio (checksummed); ROOT deleted after each sub-run.
set -eo pipefail
# R12z (13 Dec): the per-job tables are made per cut-out face of r12z/ill_pairs.py SIZES (ZS), front 5 cm only.
ZS=${ZS:-$(seq 0 13)}
TAG=$1; SEED=$2; NEV=$3; D=$4; PFX=$5; AF=$6; NSUB=${7:-1}; MODE=${8:-parts}
G=/afs/cern.ch/work/d/dneff/git/x17_lnl/MX17_Full_Geant
A=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12z
EXE=$(sed -n 1p $AF)
ARGS=$(sed -n 2p $AF)
LCG=/cvmfs/sft.cern.ch/lcg/views/LCG_106/x86_64-el9-gcc13-opt/setup.sh
EOSIO=/afs/cern.ch/user/d/dneff/bin/eosio
cd "${_CONDOR_SCRATCH_DIR:-$PWD}"
echo "node $(hostname) tag $TAG seed $SEED n $NSUB x $NEV mode $MODE $(date)"
mkdir -p parts_lnl parts_time
: > job.log
for k in $(seq 0 $((NSUB - 1))); do
  P=${PFX}_${TAG}s$k
  ( set +u; source $G/scripts/setup_lxplus.sh > /dev/null 2>&1
    $EXE -t 1 -n $NEV -o ./$P -s $((SEED + k)) $ARGS > $P.log 2>&1 )
  grep -q "Run Summary" $P.log || { echo "sim $k did not finish"; tail -30 $P.log; exit 1; }
  if grep -q "Overlap is detected" $P.log; then echo "geometry overlap"; grep -A6 "Overlap is detected" $P.log | head -30; exit 1; fi
  [ $k = 0 ] && grep -n "Big plastic\|big plastic\|Calorimeter cell\|Scintillator scored\|Arm . front face\|SiPM bars" $P.log | head -12
  echo "sub-run $k: $(ls -la ${P}_t0.root | awk '{print $5}') bytes $(date +%T)"
  ( set +u; source $LCG > /dev/null 2>&1
    python3 $A/lnl_reduce.py ${P}_t0.root -o parts_lnl/${P}_t0.npz | tail -2
    python3 $A/lnl_time.py ${P}_t0.root -o parts_time/${P}_t0.npz
    if [ $MODE = sel ]; then python3 $A/lnl_first.py ${P}_t0.root parts_lnl/${P}_t0.npz | cut -c1-200; fi )
  rm -f ${P}_t0.root
  { echo "== sub-run $k"; head -60 $P.log; echo ...; tail -25 $P.log; } >> job.log
  rm -f $P.log
  if [ $MODE = parts ]; then
    $EOSIO out parts_lnl/${P}_t0.npz $D/parts_lnl/${P}_t0.npz
    $EOSIO out parts_time/${P}_t0.npz $D/parts_time/${P}_t0.npz
  fi
done
if [ $MODE = sel ]; then
  for Z in $ZS; do                      # R12z: one table per cut-out face (front 5 cm)
    mkdir -p sel_z$Z
    ( set +u; source $LCG > /dev/null 2>&1
      SZ=$Z LEG=wall CAL=front DROP_SG=1 ARM_PHI=0,0,0,0 python3 $A/lnl_merge_cell.py parts_lnl/*.npz -o sel_z$Z/${PFX}_${TAG}_sel.npz | head -1 )
    $EOSIO out sel_z$Z/${PFX}_${TAG}_sel.npz $D/sel_z$Z/${PFX}_${TAG}_sel.npz
  done
  n=$((10#${TAG#job}))
  if [ $n -lt ${KEEP_PARTS:-20} ]; then
    for f in parts_lnl/*.npz; do
      $EOSIO out $f $D/parts_lnl/$(basename $f)
      $EOSIO out parts_time/$(basename $f) $D/parts_time/$(basename $f)
    done
  fi
fi
if [ $MODE = parts ]; then
  # one pair table per job and per depth as well (wall-only legs, singles kept), so that the merge stage is a
  # concatenation (the merge of one job's parts takes ~5 s and 250 MB).  eosio out removed the local parts, so they
  # are staged back in.  Guarded: the parts are the product the sizing test covered, and a failure here must not fail
  # the job (backfill_sel_r12.sh makes the missing tables from the parts on EOS).
  for s in parts_lnl parts_time; do
    for k in $(seq 0 $((NSUB - 1))); do
      [ -s $s/${PFX}_${TAG}s${k}_t0.npz ] || $EOSIO in $D/$s/${PFX}_${TAG}s${k}_t0.npz $s/${PFX}_${TAG}s${k}_t0.npz > /dev/null 2>&1 || true
    done
  done
  for Z in $ZS; do                      # R12z: one table per cut-out face (front 5 cm)
    mkdir -p sel_z$Z
    if [ $(ls parts_lnl | wc -l) = $NSUB ] && [ $(ls parts_time | wc -l) = $NSUB ] && ( set +u; source $LCG > /dev/null 2>&1
         SZ=$Z LEG=wall CAL=front ARM_PHI=0,0,0,0 python3 $A/lnl_merge_cell.py parts_lnl/*.npz -o sel_z$Z/${PFX}_${TAG}_sel.npz > sel_z$Z.log 2>&1 ) \
       && $EOSIO out sel_z$Z/${PFX}_${TAG}_sel.npz $D/sel_z$Z/${PFX}_${TAG}_sel.npz; then
      head -1 sel_z$Z.log | sed "s|^|sel_z$Z: |"
    else
      echo "WARN per-job table sel_z$Z failed"; tail -5 sel_z$Z.log 2> /dev/null
    fi
    rm -f sel_z$Z.log
  done
fi
$EOSIO out job.log $D/logs/${PFX}_$TAG.log
rm -rf parts_lnl parts_time sel_z* job.log
echo "done $(date)"
