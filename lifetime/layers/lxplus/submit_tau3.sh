#!/usr/bin/env bash
# submit_tau3.sh <run> <sample> <geom> <njobs> <nevents per sub-run> <nsub> [flavour] [max_materialize]
# (lnl_x17 lifetime/layers, run TAU3, 2026-12-16)
# Thin scintillator layers behind a flat Li target (MX17_Full_Geant branch lnl_layers).  Target (all geometries):
# Li 11 um (587 ug/cm2) on Al 100 um (r = 26 mm), Cu clamp ring 1 mm at r = 20-26 mm behind it, CFRP chamber
# 0.4 mm at r = 40 mm, Al 0.4 mm end cap at y = 30 mm with air behind, no beam dump.  Arms: R12n pvt8n
# (64 x 58 x 8 cm PVT plate, front 5 cm scored apart = pvt5n).  Layers (agent B's geometry_proposal.json):
# EJ-212 (PVT) discs r = 18 mm; agent B's MECHANICS.md (16 Dec): an 8 um aluminised PET foil (r = 19.9 mm) BEHIND
# each sheet, 50 um gaps (sheet far faces from the Li front: S100 0.26/0.47/0.68/0.89 mm, S250n3 0.41/0.77/1.13 mm).
#   geom   G0 (no layers) | S100 | S200 | S500 (4 layers of 100/200/500 um) | S500n2 (2 layers of 500 um) | S250n3 (3 x 250 um, agent B's S3_250) | Sgrad (100/100/250/250 um)
#   sample X17_tau<ps> | M1_18.15 E1_18.15 M1_15.1 E1_15.1 | gam_8Be (analog, singles) | epcb (biased conversions)
# Seeds depend on (run, sample) and not on the geometry or tau: every geometry and lifetime sees the same
# generated events (Geant4 MT reseeds each event from the master), so differences between geometries are
# correlated.  MEM=<MB> request_memory (default 3000).  DRY=1: write the submit file only.
#   bash submit_tau3.sh TAU3t X17_tau4.9 S200 2 2000 1 espresso
set -e
RUN=$1; SMP=$2; GEOM=$3; NJ=$4; NEV=$5; NSUB=$6; FL=${7:-longlunch}; MM=${8:-1000}
S=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/tau3
EXE=${EXE:-$(ls -t /afs/cern.ch/work/d/dneff/git/x17_lnl/MX17_Full_Geant_layers/bin/mx17_full_sim_layers_* | head -1)}
BASE="--target li --film Li:587 --backing Al:100 --holder Cu:1 --holder-r 20:26 --chamber CFRP:0.4:40 --dump none --spot-sigma 2 --layer-endcap Al:0.4:30"
DET="--no-ls --sipm-readout 20 0 --big-plastic 64 58 8 --cal-split 5"
# wrapping and gaps of agent B (MECHANICS.md, 16 Dec): 8 um aluminised PET behind each sheet, 50 um gaps
LAY="--layer-mat PVT --layer-r 18 --layer-wrap Mylar:8:back --layer-wrap-r 19.9 --layer-gap 50"
BIAS="backing:100,endcap:50,wall:50,holder:5"
case $GEOM in
  G0) GL="" ;;
  S100) GL="--layers 4:100 $LAY"; BIAS="$BIAS,layers:200,wrap:200" ;;
  S200) GL="--layers 4:200 $LAY"; BIAS="$BIAS,layers:200,wrap:200" ;;
  S500) GL="--layers 4:500 $LAY"; BIAS="$BIAS,layers:200,wrap:200" ;;
  S250n3) GL="--layers 3:250 $LAY"; BIAS="$BIAS,layers:200,wrap:200" ;;
  S500n2) GL="--layers 2:500 $LAY"; BIAS="$BIAS,layers:200,wrap:200" ;;
  Sgrad) GL="--layers 100,100,250,250 $LAY"; BIAS="$BIAS,layers:200,wrap:200" ;;
  *) echo "unknown geom $GEOM"; exit 1 ;;
esac
MODE=parts; KEY=$SMP
case $SMP in
  X17_tau*) GEN="--energy 18.15 --mass 16.8 --ipc 0 --x17-tau ${SMP#X17_tau}"; PFX=pairs; KEY=X17 ;;
  M1_*|E1_*) GEN="--energy ${SMP#*_} --ipc 1 --ipc-multipole ${SMP%%_*}"; PFX=pairs ;;
  gam_8Be) GEN="--gamma-lines 18.15:1,17.64:1,15.1:1,14.6:1"; PFX=gammas ;;
  epcb) GEN="--gamma-lines 18.15:1,17.64:1,15.1:1,14.6:1 --conv-bias $BIAS"; PFX=gammas; MODE=sel ;;
  *) echo "unknown $SMP"; exit 1 ;;
esac
NAME=${SMP}_${GEOM}
SUBD=$NAME; [ $RUN = TAU3 ] || SUBD=$RUN/$NAME           # test runs in TAU3/<run>/
D=/eos/experiment/ntof/data/x17/lnl/TAU3/$SUBD
L=/afs/cern.ch/user/d/dneff/condor/lnl/TAU3/$SUBD
mkdir -p $L/logs
printf '%s\n%s\n' "$EXE" "$BASE $GEN $GL $DET" > $L/args.txt
printf '%s\n%s x %s x %s %s (mode %s)\nargs: %s\n' "$RUN/$NAME" "$NJ" "$NSUB" "$NEV" "$PFX" "$MODE" "$(sed -n 2p $L/args.txt)" > $L/RUN_INFO.txt
mkdir -p $D && cp $L/RUN_INFO.txt $D/RUN_INFO.txt
python3 - "$NJ" "$NEV" "$D" "${RUN%t}/$KEY" > $L/jobs.txt <<'PY'
import sys, random, zlib
nj, nev, d, key = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
r = random.Random(zlib.crc32(key.encode()))        # same seeds for every geometry (and every tau)
for i in range(nj):
    print(f"job{i:04d} {r.randint(1, 2**31 - 1000)} {nev} {d}")
PY
cat > $L/jobs.sub <<SUB
executable = $S/run_job_tau3.sh
arguments  = \$(tag) \$(seed) \$(nev) \$(dir) $PFX $L/args.txt $NSUB $MODE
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
