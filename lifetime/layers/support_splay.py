#!/usr/bin/env python3
"""support_splay.py -- the readout must separate the SiPMs of the layers: a 3 mm SiPM is wider than the 0.36 mm layer pitch, so the lug of each
layer is bent out of the plane (z) in the diagonal gap until the SiPM boards are ~3.5 mm apart (MECHANICS.md section 3.5).
Fraction of leptons that cross the splay volume (3 mm wide, a = 21..40 mm, z up to z_top) and the boards (a = 38..46 mm).  Run: python3 support_splay.py"""
import numpy as np, csv
import support_map as SM, support_hits as SH
rows = []
for window in ('toy', 'mm'):
    S = SM.sample(1_500_000, window)
    for name, mask in (('fwd', S['sel'] & (S['c1'] > .1) & (S['c2'] > .1)), ('any', S['sel'])):
        V, U, P = SH.lepton_set(S, mask)
        for lab, (a1, a2, hw, z1, z2) in {
            'lug splay 3 mm wide, a=21..40, z 0..4 (3 layers fan to 3.5 mm pitch: 3 layers span 0-7?)': (21, 40, 1.5, 0.0, 7.5),
            'SiPM boards for 3 layers, 6 mm wide, a=38..46, z 0..9': (38, 46, 3.0, 0.0, 9.0),
            'SiPM boards for 4 layers, 6 mm wide, a=38..46, z 0..12': (38, 46, 3.0, 0.0, 12.0),
            'brackets 2 mm wide, a=21..46, z -1..13': (21, 46, 1.0, -1.0, 13.0)}.items():
            f = SH.hits_diag_box(V, U, a1, a2, hw, z1, z2).mean() * 100
            rows.append(dict(window=window, sample=name, support=lab, percent_of_leptons=round(float(f), 4)))
            print(rows[-1])
with open(SM.OUT / 'support_splay.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
