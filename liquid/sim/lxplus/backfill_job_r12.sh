#!/usr/bin/env bash
# backfill_job_r12.sh <list file> <first line> <last line>   (lnl_x17 R12, 2026-12-09)
# The per-job pair tables (sel_front, sel_full) of R12 jobs that ran before run_job_r12.sh made them in the job
# (the jobs started before 9 Dec 21:49).  Each list line: <eos sample dir> <prefix> <tag> <nsub>.  For each line the
# job stages the parts in (eosio, checksummed), merges them with wall-only legs for both depths, stages the two tables
# out and cleans up.  A line whose parts are incomplete is reported and counted; the job fails at the end if any
# line failed, after doing all the others.
set -o pipefail
LIST=$1; L0=$2; L1=$3
A=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12
LCG=/cvmfs/sft.cern.ch/lcg/views/LCG_106/x86_64-el9-gcc13-opt/setup.sh
EOSIO=/afs/cern.ch/user/d/dneff/bin/eosio
cd "${_CONDOR_SCRATCH_DIR:-$PWD}"
echo "node $(hostname) lines $L0-$L1 of $LIST $(date)"
set +u; source $LCG > /dev/null 2>&1
bad=0; n=0
while read -r D PFX TAG NSUB; do
  rm -rf parts_lnl parts_time sel_front sel_full; mkdir -p parts_lnl parts_time sel_front sel_full
  ok=1
  for s in parts_lnl parts_time; do
    for k in $(seq 0 $((NSUB - 1))); do
      $EOSIO in $D/$s/${PFX}_${TAG}s${k}_t0.npz $s/${PFX}_${TAG}s${k}_t0.npz > /dev/null 2>&1 || ok=0
    done
  done
  if [ $ok = 1 ]; then
    for CAL in front full; do
      LEG=wall CAL=$CAL ARM_PHI=0,0,0,0 python3 $A/lnl_merge_cell.py parts_lnl/*.npz -o sel_$CAL/${PFX}_${TAG}_sel.npz > m.log 2>&1 \
        && $EOSIO out sel_$CAL/${PFX}_${TAG}_sel.npz $D/sel_$CAL/${PFX}_${TAG}_sel.npz || { ok=0; tail -3 m.log; }
    done
  fi
  n=$((n + 1))
  [ $ok = 1 ] || { bad=$((bad + 1)); echo "FAILED $D $TAG"; }
done < <(sed -n "${L0},${L1}p" $LIST)
rm -rf parts_lnl parts_time sel_front sel_full m.log
echo "done: $n lines, $bad failed $(date)"
[ $bad = 0 ]
