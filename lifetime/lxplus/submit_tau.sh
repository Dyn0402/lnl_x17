#!/usr/bin/env bash
# submit_tau.sh <run> <tau_ps> <geom> <target> <njobs> <nevents per sub-run> <nsub> [flavour] [max_materialize]
# (lnl_x17 lifetime/X17_LIFETIME_PLAN.md, runs TAU1/TAU2, 2026-12-09)
# X17 signal samples with the X17 lifetime (MX17_Full_Geant --x17-tau, branch x17_tau = lnl_cell + the lifetime).
# Only the X17 sample changes with the lifetime: the backgrounds (IPC, gamma, EPC, cosmics) are prompt and are taken
# from L18 / L13 / R12.  The seeds depend on (run, geom, target) and NOT on tau: every tau of one geometry uses the same
# seeds, so the X17 kinematics are identical event by event and only the decay vertex moves.
#   geom   asb: the as-built four arms (as L18; job script tau/run_job_tau.sh: L18's reducers, nsub sub-runs per job)
#          lab8 | pvt8 | thin8: the R12 calorimeter cells (as R12; job script r12/run_job_r12.sh, mode parts)
#   target dome300: the built Cu hemisphere (the proposal target);  ogAl: Al ogive + Cu liner (ogAl300cu12r8m4)
# MEM=<MB> sets request_memory (default 3000).  DRY=1: write the submit file only (for condor_budget size --submit).
#   bash submit_tau.sh TAU1t 4.9 asb dome300 2 2000 1 espresso        # smoke test
set -e
RUN=$1; TAU=$2; GEOM=$3; TGT=$4; NJ=$5; NEV=$6; NSUB=$7; FL=${8:-workday}; MM=${9:-1000}
AN=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis
EXE=/afs/cern.ch/work/d/dneff/git/x17_lnl/MX17_Full_Geant/bin/mx17_full_sim_tau_bcce414
LINE_CUP="PVC:15:33:-27:-16,PVC:21:24:-165:-27,Al:20.5:40:-185:-165,SS:17.4:19.05:-620:-185,SS:31:57:-620:-585"
LINE_OG="Al:19.05:30:-68:-63,SS:17.4:19.05:-620:-68,SS:31:57:-620:-585"
BASE="--target li --film Li2O:300 --backing Al:10 --holder Al:1 --chamber CFRP:0.4:25 --dump Ta:2 --spot-sigma 2"
GEN="--energy 18.15 --mass 16.8 --ipc 0 --x17-tau $TAU"
case $TGT in
  dome300) CFG="--shape dome --film Li:1068 --dome Cu:11:300 --dome-rim 4:5 --line $LINE_CUP"; TN=dome300 ;;
  ogAl) CFG="--shape ogive --film Li:1068 --line $LINE_OG --ogive Al:300+Cu:12 --ogive-liner-r 8 --li-mask-r 4"; TN=ogAl300cu12r8m4 ;;
  *) echo "unknown target $TGT"; exit 1 ;;
esac
case $GEOM in
  asb) DET=""; JOB=$AN/tau/run_job_tau.sh ;;
  lab8) DET="--no-ls --sipm-readout 20 0 --cal-cell 58 58 8 --cal-walls 4 8 10 --cal-ribs 5 4 --cal-split 5 --plastic-gap 2.5"; JOB=$AN/r12/run_job_r12.sh ;;
  thin8) DET="--no-ls --sipm-readout 20 0 --cal-cell 58 58 8 --cal-walls 2 8 10 --cal-ribs 14 2 --cal-split 5 --plastic-gap 2.5"; JOB=$AN/r12/run_job_r12.sh ;;
  pvt8) DET="--no-ls --sipm-readout 20 0 --big-plastic 58 58 8 --cal-split 5 --plastic-gap 2.5"; JOB=$AN/r12/run_job_r12.sh ;;
  *) echo "unknown geom $GEOM"; exit 1 ;;
esac
PFX=pairs
NAME=X17_m16.8_tau${TAU}_${TN}_${GEOM}
D=/eos/experiment/ntof/data/x17/lnl/$RUN/$NAME
L=/afs/cern.ch/user/d/dneff/condor/lnl/$RUN/$NAME
mkdir -p $L/logs
printf '%s\n%s\n' "$EXE" "$BASE $GEN $CFG $DET" > $L/args.txt
printf '%s\n%s x %s x %s %s\nargs: %s\n' "$RUN/$NAME" "$NJ" "$NSUB" "$NEV" "$PFX" "$(sed -n 2p $L/args.txt)" > $L/RUN_INFO.txt
mkdir -p $D && cp $L/RUN_INFO.txt $D/RUN_INFO.txt
python3 - "$NJ" "$NEV" "$D" "${RUN%t}/${GEOM}_${TN}" > $L/jobs.txt <<'PY'
import sys, random, zlib
nj, nev, d, key = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
r = random.Random(zlib.crc32(key.encode()))          # same seeds for every tau of this geometry and target
for i in range(nj):
    print(f"job{i:04d} {r.randint(1, 2**31 - 1000)} {nev} {d}")
PY
if [ $GEOM = asb ]; then ARGS="\$(tag) \$(seed) \$(nev) \$(dir) $PFX $L/args.txt $NSUB"
else ARGS="\$(tag) \$(seed) \$(nev) \$(dir) $PFX $L/args.txt $NSUB parts"; fi
cat > $L/jobs.sub <<SUB
executable = $JOB
arguments  = $ARGS
output     = $L/logs/\$(tag).out
error      = $L/logs/\$(tag).err
log        = $L/logs/condor.log
+JobFlavour = "$FL"
request_cpus = 1
request_memory = ${MEM:-3000}
requirements = (OpSysAndVer =?= "AlmaLinux9")
should_transfer_files = NO
max_retries = 2
max_materialize = $MM
queue tag,seed,nev,dir from $L/jobs.txt
SUB
[ -n "$DRY" ] && { echo "$L/jobs.sub"; exit 0; }
cd $L
condor_submit $L/jobs.sub | tail -1
