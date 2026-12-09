#!/usr/bin/env bash
# run_job_tau.sh <tag> <seed> <nevents per sub-run> <eos sample dir> <prefix> <argfile> <nsub>
# (lnl_x17 lifetime, runs TAU1/TAU2, 2026-12-09)
# The as-built four arms (as L18, l15/run_job.sh), but NSUB Geant4 sub-runs per job (seeds seed, seed+1, ...), each
# reduced on its own with the same reducers as L18 (analysis/lnl_reduce.py, lnl_time.py): one L18 job of 100k events
# peaked at 6 GB in the reduction, sub-runs of 25k keep a job under 3 GB.  Parts to EOS with eosio (checksummed);
# the ROOT file of each sub-run is deleted before the next one starts.
set -eo pipefail
TAG=$1; SEED=$2; NEV=$3; D=$4; PFX=$5; AF=$6; NSUB=${7:-1}
G=/afs/cern.ch/work/d/dneff/git/x17_lnl/MX17_Full_Geant
A=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis
EXE=$(sed -n 1p $AF)
ARGS=$(sed -n 2p $AF)
LCG=/cvmfs/sft.cern.ch/lcg/views/LCG_106/x86_64-el9-gcc13-opt/setup.sh
EOSIO=/afs/cern.ch/user/d/dneff/bin/eosio
cd "${_CONDOR_SCRATCH_DIR:-$PWD}"
echo "node $(hostname) tag $TAG seed $SEED n $NSUB x $NEV $(date)"
mkdir -p parts_lnl parts_time
: > job.log
for k in $(seq 0 $((NSUB - 1))); do
  P=${PFX}_${TAG}s$k
  ( set +u; source $G/scripts/setup_lxplus.sh > /dev/null 2>&1
    $EXE -t 1 -n $NEV -o ./$P -s $((SEED + k)) $ARGS > $P.log 2>&1 )
  grep -q "Run Summary" $P.log || { echo "sim $k did not finish"; tail -30 $P.log; exit 1; }
  if grep -q "Overlap is detected" $P.log; then echo "geometry overlap"; grep -A6 "Overlap is detected" $P.log | head -30; exit 1; fi
  grep -q "x17_tau=" $P.log || { echo "binary without --x17-tau"; exit 1; }
  echo "sub-run $k: $(ls -la ${P}_t0.root | awk '{print $5}') bytes $(date +%T)"
  ( set +u; source $LCG > /dev/null 2>&1
    python3 $A/lnl_reduce.py ${P}_t0.root -o parts_lnl/${P}_t0.npz
    python3 $A/lnl_time.py ${P}_t0.root -o parts_time/${P}_t0.npz )
  rm -f ${P}_t0.root
  { echo "== sub-run $k"; head -60 $P.log; echo ...; tail -25 $P.log; } >> job.log
  rm -f $P.log
  $EOSIO out parts_lnl/${P}_t0.npz $D/parts_lnl/${P}_t0.npz
  $EOSIO out parts_time/${P}_t0.npz $D/parts_time/${P}_t0.npz
done
$EOSIO out job.log $D/logs/${PFX}_$TAG.log
rm -rf parts_lnl parts_time job.log
echo "done $(date)"
