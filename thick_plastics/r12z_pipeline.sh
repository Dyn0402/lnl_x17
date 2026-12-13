#!/usr/bin/env bash
# r12z_pipeline.sh   (lnl_x17 thick_plastics/PLATE_SIZE.md section 2.3, 2026-12-13)
# Drives run R12z from the desktop to the fitted table, without a Claude session:
#   1. every 5 min: lxplus ~/condor/lnl/r12z_ramp.sh (raises the R12z clusters' max_materialize into the room under the
#      1,000-core cap, up to TARGET=200 cores; the n_TOF pass-2 feeder keeps the rest);
#   2. when every R12z job has terminated: stop if any job did not end with return value 0 (file R12Z_FAILED, lxops note);
#   3. combine on lxplus (combine_r12z_all.sh, interactive, niced, nohup) and wait for DONE;
#   4. the fits on the desktop (run_r12z_fits.sh, TAU=1 HALVES=1), then r12z_summary.py and size_figs.py.
# Run as a user service:
#   systemd-run --user --unit=r12zpipe -p MemoryMax=30G -p MemorySwapMax=0 -E HOME -E PATH -E SSH_AUTH_SOCK -E WORK_DATA \
#       bash -c 'bash ~/PycharmProjects/lnl_x17/thick_plastics/r12z_pipeline.sh > $WORK_DATA/lnl_x17/r12z_pipeline.log 2>&1'
#   journalctl --user -u r12zpipe; tail -f $WORK_DATA/lnl_x17/r12z_pipeline.log.  Rerunning resumes (each step checks).
set -u
cd "$(dirname "$0")/.."
PY=${PY:-$HOME/PycharmProjects/nTof_x17/.venv/bin/python}
S=ssh\ -o\ BatchMode=yes\ lxplus
L=/afs/cern.ch/user/d/dneff/condor/lnl/R12z
note() { $S "PATH=\$HOME/bin:\$PATH lxops note lnl/R12z '$*'" > /dev/null 2>&1 || true; echo "$(date '+%F %T') $*"; }
status() {   # prints "<jobs> <terminated> <exit0> <R12z jobs or factories still in the queue>"
  $S "tot=0; for f in $L/*/RUN_INFO.txt; do n=\$(sed -n 2p \$f | awk '{print \$1}'); tot=\$((tot+n)); done;
      t=\$(cat $L/*/logs/condor.log | grep -c '^005'); z=\$(cat $L/*/logs/condor.log | grep -c 'Normal termination (return value 0)');
      q=\$(condor_q dneff -af Iwd 2>/dev/null | grep -c condor/lnl/R12z/); q2=\$(condor_q dneff -factory -af Iwd 2>/dev/null | grep -c condor/lnl/R12z/)
      echo \$tot \$t \$z \$((q + q2))" 2>/dev/null
}
# ---- 1-2. ramp until every job has terminated ------------------------------------------------------------------------ #
while true; do
  read -r tot term ok inq <<< "$(status)"
  if [ -n "${inq:-}" ] && [ "$tot" -gt 0 ] && [ "$term" -ge "$tot" ] && [ "$inq" = 0 ]; then break; fi
  $S "TARGET=${TARGET:-200} bash ~/condor/lnl/r12z_ramp.sh" 2>&1 | tail -3
  echo "$(date '+%F %T') jobs ${tot:-?}, terminated ${term:-?}, exit 0 ${ok:-?}, in queue ${inq:-?}"
  sleep 300
done
if [ "$ok" -lt "$tot" ]; then
  note "R12z: $((tot - ok)) of $tot jobs did not end with exit 0; pipeline stopped before the combine (read the logs, backfill)"
  touch thick_plastics/out/R12Z_FAILED; exit 1
fi
note "R12z: all $tot jobs exit 0; combine starts"
# ---- 3. combine on lxplus --------------------------------------------------------------------------------------------- #
if ! $S "grep -q DONE ~/condor/lnl/comb_r12z.log" 2>/dev/null; then
  $S "nohup bash /afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12z/combine_r12z_all.sh > ~/condor/lnl/comb_r12z.log 2>&1 < /dev/null &"
  until $S "grep -q DONE ~/condor/lnl/comb_r12z.log" 2>/dev/null; do sleep 120; done
fi
note "R12z: combine done ($($S "grep -c tables ~/condor/lnl/comb_r12z.log") variants); fits start on the desktop"
# ---- 4. fits ----------------------------------------------------------------------------------------------------------- #
TAU=1 HALVES=1 bash thick_plastics/run_r12z_fits.sh
$PY thick_plastics/r12z_summary.py && $PY thick_plastics/size_figs.py
note "R12z: fits done; thick_plastics/out/r12z_reach.csv and fig_size.png updated on the desktop (write-up pending)"
echo PIPELINE_DONE
