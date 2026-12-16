#!/usr/bin/env bash
# campaign_tau3.sh [geom ...]   (lnl_x17 lifetime/layers, run TAU3, 2026-12-16)
# The TAU3 production: per geometry the X17 at tau 0/2/4.9/10 ps, the four IPC samples, the analog 8Be gamma lines
# and the biased-conversion gamma lines.  Sizes from the TAU3t test cluster (condor_budget size, 16 Dec):
# 13 x 15k events ~ 0.6-1.1 core-h (X17, IPC; median job 50 min over the test), 14 x 300k analog gammas ~ 0.6 core-h, 13 x 15k biased gammas ~ 0.9 core-h.
# MM = max_materialize per cluster: 6 geometries x 10 clusters x 15 = 900 cores at most (cap 1000).
S=/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/tau3
GEOMS=${*:-G0 S100 S200 S500 S250n3 Sgrad}
MM=${MM:-15}
export MEM=2700
for g in $GEOMS; do
  for t in 0 2 4.9 10; do bash $S/submit_tau3.sh TAU3 X17_tau$t $g 20 15000 13 longlunch $MM; done
  bash $S/submit_tau3.sh TAU3 M1_18.15 $g 300 15000 13 longlunch $MM
  bash $S/submit_tau3.sh TAU3 E1_18.15 $g 300 15000 13 longlunch $MM
  bash $S/submit_tau3.sh TAU3 M1_15.1  $g 120 15000 13 longlunch $MM
  bash $S/submit_tau3.sh TAU3 E1_15.1  $g 120 15000 13 longlunch $MM
  bash $S/submit_tau3.sh TAU3 gam_8Be  $g 50 300000 14 longlunch $MM
  bash $S/submit_tau3.sh TAU3 epcb     $g 200 15000 13 longlunch $MM
done
