#!/usr/bin/env bash
# submit_r12z.sh <run> <sample> <njobs> <nevents per sub-run> <nsub> <geom> <target> [flavour] [max_materialize]   (lnl_x17 R12, 2026-12-09; R12z copy 2026-12-13)
# R12z (13 Dec, Dylan): the size scan of the thick PVT plate.  geom pvt8z: one oversized 76 x 76 x 8 cm PVT plate per arm
# at the n_TOF distance (as pvt8n), scored front 5 cm + rear 3 cm; r12z/ill_pairs.py cuts the faces of SIZES out of it
# offline (thick_plastics/PLATE_SIZE.md in lnl_x17).  76 cm is the largest centred face that clears the neighbouring
# arms at 41 cm (x17_facility_search lnl/out/plastics/footprint.csv).  Sample X17t_m16.8: the X17 with tau = 4.9 ps.
# R12: one calorimeter cell per arm right behind the SiPM wall, in place of the small plastics and of the n_TOF liquid
# cans (lnl_x17 liquid/CELL_DESIGN.md).  Four arms, all 20 SiPM bars read.  MX17_Full_Geant branch lnl_cell.
#   geom  lab8: LAB 58 x 58 x 8 cm in cast acrylic, 4 mm window, 8 mm back, 10 mm walls, 5 ribs of 4 mm
#         pvt8: a bare PVT plate 58 x 58 x 8 cm
#         thin8: the LAB cell with a 2 mm window on 14 ribs of 2 mm (CELL_DESIGN section 4b)
#         lab8n, pvt8n (run R12n): 64 x 58 x 8 cm at the n_TOF plastics' distance (6.1-6.5 cm behind the SiPM container),
#         LAB scored at 4.5 cm, PVT at 5 cm
#         the R12 geometries are 2.5 cm behind the SiPM container and scored in two parts (front 5 cm, rear 3 cm): one run gives 5 and 8 cm
#   target dome300: the built Cu hemisphere (as L18, R11);  ogAl: the Al ogive + Cu liner (ogAl300cu12r8m4, as L12)
#   sample X17_m16.8 | M1_18.15 E1_18.15 M1_15.1 E1_15.1 | gam_8Be | epc (gam_8Be, mode sel: per-job pair tables) | cosmicdisk
# MEM=<MB> sets request_memory (default 3000).  DRY=1: write the submit file only (for condor_budget size --submit).
#   bash submit_r12.sh R12t X17_m16.8 2 2000 2 lab8 dome300 espresso        # smoke test
set -e
RUN=$1; SMP=$2; NJ=$3; NEV=$4; NSUB=$5; GEOM=$6; TGT=$7; FL=${8:-longlunch}; MM=${9:-1000}
S=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12z
EXE=/afs/cern.ch/work/d/dneff/git/x17_lnl/MX17_Full_Geant/bin/mx17_full_sim_tau_bcce414   # = cell_4a72e69 + --x17-tau
LINE_CUP="PVC:15:33:-27:-16,PVC:21:24:-165:-27,Al:20.5:40:-185:-165,SS:17.4:19.05:-620:-185,SS:31:57:-620:-585"
LINE_OG="Al:19.05:30:-68:-63,SS:17.4:19.05:-620:-68,SS:31:57:-620:-585"
BASE="--target li --film Li2O:300 --backing Al:10 --holder Al:1 --chamber CFRP:0.4:25 --dump Ta:2 --spot-sigma 2"
case $TGT in
  dome300) CFG="--shape dome --film Li:1068 --dome Cu:11:300 --dome-rim 4:5 --line $LINE_CUP"; TN=dome300 ;;
  ogAl) CFG="--shape ogive --film Li:1068 --line $LINE_OG --ogive Al:300+Cu:12 --ogive-liner-r 8 --li-mask-r 4"; TN=ogAl300cu12r8m4 ;;
  *) echo "unknown target $TGT"; exit 1 ;;
esac
case $GEOM in
  lab8) DET="--no-ls --sipm-readout 20 0 --cal-cell 58 58 8 --cal-walls 4 8 10 --cal-ribs 5 4 --cal-split 5 --plastic-gap 2.5" ;;
  thin8) DET="--no-ls --sipm-readout 20 0 --cal-cell 58 58 8 --cal-walls 2 8 10 --cal-ribs 14 2 --cal-split 5 --plastic-gap 2.5" ;;
  pvt8) DET="--no-ls --sipm-readout 20 0 --big-plastic 58 58 8 --cal-split 5 --plastic-gap 2.5" ;;
  # R12n (11 Dec, Dylan): at the n_TOF plastics' distance (the measured per-arm gaps of SimConfig, 6.1-6.5 cm behind the
  # SiPM container; no --plastic-gap).  Face 64 (u) x 58 (v, along the beam) cm: 64 cm keeps R12's angle across, and the
  # v side mirrors the Micromegas' active area (39.9 x 36.0 cm, the passivated bands are along v): 64 x 36.0/39.9 = 58.
  # LAB scored front 4.5 cm (four cells of 64 x 58 x 4.5 = 66.8 L fit the 70 L) + rear 3.5 cm; PVT front 5 + rear 3.
  # 6 ribs keep the rib spacing of the 58 cm cell (9.1 cm against 9.7 cm).
  lab8n) DET="--no-ls --sipm-readout 20 0 --cal-cell 64 58 8 --cal-walls 4 8 10 --cal-ribs 6 4 --cal-split 4.5" ;;
  pvt8n) DET="--no-ls --sipm-readout 20 0 --big-plastic 64 58 8 --cal-split 5" ;;
  pvt8z) DET="--no-ls --sipm-readout 20 0 --big-plastic 76 76 8 --cal-split 5" ;;
  *) echo "unknown geom $GEOM"; exit 1 ;;
esac
MODE=parts
case $SMP in
  X17_m*) GEN="--energy 18.15 --mass ${SMP#X17_m} --ipc 0"; PFX=pairs ;;
  X17t_m*) GEN="--energy 18.15 --mass ${SMP#X17t_m} --ipc 0 --x17-tau 4.9"; PFX=pairs ;;
  M1_*|E1_*) GEN="--energy ${SMP#*_} --ipc 1 --ipc-multipole ${SMP%%_*}"; PFX=pairs ;;
  gam_8Be) GEN="--gamma-lines 18.15:1,17.64:1,15.1:1,14.6:1"; PFX=gammas ;;
  epc) GEN="--gamma-lines 18.15:1,17.64:1,15.1:1,14.6:1"; PFX=gammas; MODE=sel ;;
  cosmicdisk) GEN="--cosmic-disk 900"; PFX=cosmics; TN=any; CFG="--shape dome --film Li:1068 --dome Cu:11:300 --dome-rim 4:5 --line $LINE_CUP" ;;
  *) echo "unknown $SMP"; exit 1 ;;
esac
NAME=${SMP}_${TN}_${GEOM}
D=/eos/experiment/ntof/data/x17/lnl/$RUN/$NAME
L=/afs/cern.ch/user/d/dneff/condor/lnl/$RUN/$NAME
mkdir -p $L/logs
printf '%s\n%s\n' "$EXE" "$BASE $GEN $CFG $DET" > $L/args.txt
printf '%s\n%s x %s x %s %s (mode %s)\nargs: %s\n' "$RUN/$NAME" "$NJ" "$NSUB" "$NEV" "$PFX" "$MODE" "$(sed -n 2p $L/args.txt)" > $L/RUN_INFO.txt
mkdir -p $D && cp $L/RUN_INFO.txt $D/RUN_INFO.txt
python3 - "$NJ" "$NEV" "$D" "$RUN/$NAME" > $L/jobs.txt <<'PY'
import sys, random, zlib
nj, nev, d, nm = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
r = random.Random(zlib.crc32(nm.encode()))
for i in range(nj):
    print(f"job{i:04d} {r.randint(1, 2**31 - 1000)} {nev} {d}")
PY
cat > $L/jobs.sub <<SUB
executable = $S/run_job_r12z.sh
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
