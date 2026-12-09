#!/usr/bin/env bash
# campaign_tau.sh   (lnl_x17 lifetime, runs TAU1 + TAU2, 2026-12-09)
# Submits the X17 lifetime samples one by one into the room our cores leave under the 1,000-core cap (condor_budget
# status): a sample is submitted when >= 8 cores are free, with max_materialize = the free cores - 3 (at most its job
# count), so the campaign fills in beside R12 (which holds ~740 cores until ~10 Dec) instead of competing with it.
# Order: the proposal target first.  Every submission is <= 50 jobs of 1 core / 3 GB; sizing from the test cluster
# TAU1test (run_job_tau.sh) and from R12's X17 jobs (run_job_r12.sh, 41 min median, 1.6 GB peak).
#   setsid nohup bash campaign_tau.sh > campaign_tau.log 2>&1 < /dev/null &
S=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/tau
L=/afs/cern.ch/user/d/dneff/condor/lnl/TAU1
TAUS="0 4.9 26 2 10"
LIST=$(mktemp)
#                      geom target njobs nev/sub nsub flavour
for t in $TAUS; do echo "asb dome300 30 25000 8 longlunch $t"; done >> $LIST
for t in $TAUS; do echo "asb ogAl 30 25000 8 longlunch $t"; done >> $LIST
for g in lab8 pvt8 thin8; do for t in $TAUS; do echo "$g dome300 40 15000 13 workday $t"; done; done >> $LIST
TN() { [ $1 = ogAl ] && echo ogAl300cu12r8m4 || echo $1; }
room() { condor_budget status 2>/dev/null | awk '/^our cores now/ {print 1000 - $4 - $6}'; }
while read -r G T NJ NEV NSUB FL TAU; do
  [ -d $L/X17_m16.8_tau${TAU}_$(TN $T)_$G ] && { echo "skip $G $T $TAU (submitted)"; continue; }
  until r=$(room); [ -n "$r" ] && [ "$r" -ge 8 ]; do sleep 600; done
  MM=$((r - 3)); [ $MM -gt $NJ ] && MM=$NJ
  echo "$(date +%F' '%T) room $r: $G $T tau $TAU, max_materialize $MM"
  bash $S/submit_tau.sh TAU1 $TAU $G $T $NJ $NEV $NSUB $FL $MM 2>&1 | tail -2
  sleep 60
done < $LIST
rm -f $LIST
echo "$(date +%F' '%T) all submitted"
