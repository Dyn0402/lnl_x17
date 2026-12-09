#!/usr/bin/env bash
# backfill_sel_r12.sh <run dir name, e.g. R12> <lines per job> [DRY=1]   (lnl_x17 R12, 2026-12-09)
# List the finished parts-mode jobs of the run that have no per-job pair table yet (every sub-run part present in
# parts_lnl and parts_time, no table in sel_front or sel_full) and submit backfill_job_r12.sh over the list.
# Interactive lxplus (listing only).  Rerun it after the campaign: it lists only what is still missing.
set -e
RUN=$1; PER=${2:-200}
E=/eos/experiment/ntof/data/x17/lnl/$RUN
S=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12
L=/afs/cern.ch/user/d/dneff/condor/lnl/$RUN/backfill_$(date +%m%d_%H%M)
mkdir -p $L/logs
: > $L/list.txt
for D in $E/*_*; do
  n=$(basename $D)
  case $n in epc_*) continue ;; X17_*|M1_*|E1_*) PFX=pairs; NSUB=13 ;; gam_*) PFX=gammas; NSUB=7 ;; cosmicdisk_*) PFX=cosmics; NSUB=8 ;; *) continue ;; esac
  [ -d $D/parts_lnl ] || continue
  comm -12 <(ls $D/parts_lnl | sort) <(ls $D/parts_time | sort) | sed "s/s[0-9]*_t0.npz//" | sort | uniq -c | awk -v n=$NSUB '$1 == n {print $2}' | sed "s/^${PFX}_//" > $L/done.tmp
  comm -12 <(ls $D/sel_front 2> /dev/null | sort) <(ls $D/sel_full 2> /dev/null | sort) | sed "s/^${PFX}_//; s/_sel.npz//" | sort > $L/have.tmp
  comm -23 $L/done.tmp $L/have.tmp | awk -v d=$D -v p=$PFX -v n=$NSUB '{print d, p, $1, n}' >> $L/list.txt
  echo "$n: $(wc -l < $L/done.tmp) complete, $(wc -l < $L/have.tmp) with tables"
done
rm -f $L/done.tmp $L/have.tmp
N=$(wc -l < $L/list.txt)
echo "$N job tables to make -> $L/list.txt"
[ $N -gt 0 ] || exit 0
seq 1 $PER $N | awk -v p=$PER -v n=$N '{e = $1 + p - 1; if (e > n) e = n; print $1, e}' > $L/jobs.txt
cat > $L/jobs.sub <<SUB
executable = $S/backfill_job_r12.sh
arguments  = $L/list.txt \$(l0) \$(l1)
output     = $L/logs/bf_\$(l0).out
error      = $L/logs/bf_\$(l0).err
log        = $L/logs/condor.log
+JobFlavour = "longlunch"
request_cpus = 1
request_memory = 2000
requirements = (OpSysAndVer =?= "AlmaLinux9")
should_transfer_files = NO
max_retries = 1
queue l0,l1 from $L/jobs.txt
SUB
echo "$(wc -l < $L/jobs.txt) jobs: $L/jobs.sub"
[ -n "$DRY" ] && exit 0
cd $L && condor_submit jobs.sub | tail -2
