#!/usr/bin/env bash
# campaign_r12z.sh (R12z copy, 13 Dec: + X17t_m16.8, the X17 with tau = 4.9 ps)
# was campaign_r12.sh <geom> <target> <cores for this geometry> [epc jobs]   (lnl_x17 R12, 2026-12-09)
# Every sample of one (geometry, target): the statistics of R11 + R11b for the pair samples, R11's gamma table (it
# carries the singles for the accidentals), the high-statistics gamma run for the external conversions (mode sel,
# 4.8 M gammas per job) and the cosmic disk (per geometry, target-independent: skipped with COSMIC=0).
# The cores are shared out as max_materialize, so the sum over the submissions is what the condor budget shim counts.
# Sub-run sizes are those of the sizing test R12s2 (peak memory 2.6 GB at 1 CPU, in a cosmic job; the cosmic sub-runs
# are therefore cut from the tested 60 k to 40 k muons).  Slow nodes take twice the median time: X17 and epc use workday.
set -e
# RUN=<name> (default R12) sets the run directory (R12n: the n_TOF-distance geometries lab8n, pvt8n)
GEOM=$1; TGT=$2; CORES=${3:-240}; NEPC=${4:-2100}
S=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12z
mm() { echo $(( CORES * $1 / 100 > 2 ? CORES * $1 / 100 : 2 )); }
#          sample     jobs  nev/sub nsub flavour   share of the cores [%]
while read -r SMP NJ NEV NSUB FL SH; do
  [ "$SMP" = cosmicdisk ] && [ "${COSMIC:-1}" = 0 ] && continue
  [ "$SMP" = epc ] && NJ=$NEPC
  [ "$NJ" -gt 0 ] || continue
  bash $S/submit_r12z.sh ${RUN:-R12z} $SMP $NJ $NEV $NSUB $GEOM $TGT $FL $(mm $SH)
done <<LIST
X17_m16.8   20   15000 13 workday   2
X17t_m16.8  20   15000 13 workday   2
M1_18.15   600   15000 13 longlunch 15
E1_18.15   600   15000 13 longlunch 15
M1_15.1    400   15000 13 longlunch 10
E1_15.1    400   15000 13 longlunch 10
gam_8Be    400  300000  7 longlunch 6
cosmicdisk 750   40000  8 longlunch 8
epc       2100  300000 16 workday   34
LIST
