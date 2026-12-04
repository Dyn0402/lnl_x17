#!/usr/bin/env python3
"""builds.py -- the candidate liquid builds: light (optics_liquid.py) x depth (depth_scan.py) -> relative beam time,
volume and PMT count.  (2026-12-04)

    ~/PycharmProjects/nTof_x17/.venv/bin/python liquid/toy/builds.py   -> liquid/out/liquid_builds.csv

SCALING ESTIMATE.  Every build has a 55 x 55 cm face per arm, right behind the SiPM wall (R ~ 35 cm), which covers
the Micromegas cone (slot1_feasibility/LIQUID_CELLS.md section 3: 1.22 relative days at 55 cm against 1.19 at
75 cm), so the builds differ only in depth and light.  days_rel: the depth_scan toy, interpolated in log(pe/MeV) and
depth, relative to 10 pe/MeV at full depth in the same geometry (two arms for slot 1, four arms for slot 2).
Volumes are the liquid inside the bars; add ~10 % for risers, expansion and filling losses.
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'

# (label, optics design name, depth cm, arms, PMTs per arm, slot)
BUILDS = [
    ('thin 55x55x2, one cell, 2" at both ends', 'thin: 55x55x2 acrylic, 2" both ends', 2, 2, 2, 1),
    ('thin 55x55x2, 2 bars, 2" at both ends', 'thin: 55x55x2 as 2 bars 27.5x55x2, 2" both ends', 2, 2, 4, 1),
    ('55x55x4, one cell, 3" at both ends', '55x55x4 acrylic, 3" both ends', 4, 2, 2, 1),
    ('55x55x8, 2 bars, the plastics\' 2" PMTs', '55x55x8 as 2 bars, 2" (the plastics\' PMTs) on each end', 8, 2, 4, 1),
    ('55x55x8, 2 bars, 3" PMTs', '55x55x8 as 2 bars 27.5x55x8, 3" on each end window', 8, 2, 4, 1),
    ('55x55x8, 3 bars, 3" PMTs', '55x55x8 as 3 bars 18.3x55x8, 3" on each end window', 8, 2, 6, 1),
    ('55x55x8, 4 bars, 3" PMTs', '55x55x8 as 4 bars 13.75x55x8, 3" on each end window', 8, 2, 8, 1),
    ('55x55x8, white can, 9 x 3" on the back', '55x55x8 white can, 9 x 3" on the back', 8, 2, 9, 1),
    ('4 arms: 55x55x5, 3 bars, 2" PMTs', '55x55x5 as 3 bars, 2" on each end window', 5, 4, 6, 2),
    ('4 arms: 55x55x5, 3 bars, 3" PMTs', '55x55x5 as 3 bars 18.3x55x5, 3" on each end window', 5, 4, 6, 2),
    ('4 arms: 55x55x8, 4 bars, 3" (+30 L liquid)', '55x55x8 as 4 bars 13.75x55x8, 3" on each end window', 8, 4, 8, 2),
]


def interp_days(tab, pe, D):
    """Bilinear in (log pe, depth) on the depth_scan grid; depth > 10 cm taken as full."""
    t = tab.copy()
    t['D'] = t.D_cm.replace(np.inf, 12.0)
    pes = np.sort(t.pe_per_MeV.unique())
    Ds = np.sort(t.D.unique())
    grid = t.pivot_table(index='pe_per_MeV', columns='D', values='days_rel').loc[pes, Ds].to_numpy()
    lp = np.log(pes)
    row = np.array([np.interp(min(D, 12.0), Ds, grid[i]) for i in range(len(pes))])
    return float(np.interp(np.log(pe), lp, row))


def main():
    o = pd.read_csv(OUT / 'optics_liquid.csv').set_index('design')
    t = pd.read_csv(OUT / 'depth_scan.csv')
    rows = []
    for label, name, D, arms, pa, slot in BUILDS:
        pe = float(o.loc[name, 'pe_per_MeV'])
        geom = 'arms4' if arms == 4 else 'arms2'
        rows.append(dict(label=label, slot=slot, arms=arms, depth_cm=D, pe_per_MeV=round(pe, 1),
                         rms_face=round(float(o.loc[name, 'rms']), 3),
                         sigma_t_5MeV_ns=round(float(o.loc[name, 'sigma_t_5MeV_ns']), 2),
                         litres=round(arms * 55 * 55 * D / 1000, 1), pmt_per_arm=pa, pmt_total=pa * arms,
                         days_rel=round(interp_days(t[t.geom == geom], pe, D), 3)))
    b = pd.DataFrame(rows)
    # the n_TOF cells as built, for reference: ~1 pe/MeV, 2 cm (acceptance not included: smaller face, 47 cm)
    for geom, arms in (('arms2', 2),):
        b.loc[len(b)] = dict(label='n_TOF cells as built (1 pe/MeV, 2 cm; face only 45 x 45)', slot=1, arms=arms,
                             depth_cm=2, pe_per_MeV=0.9, rms_face=0.38, sigma_t_5MeV_ns=np.nan, litres=8.0,
                             pmt_per_arm=1, pmt_total=2, days_rel=round(interp_days(t[t.geom == geom], 1.0, 2), 3))
    b.to_csv(OUT / 'liquid_builds.csv', index=False)
    print(b.to_string())


if __name__ == '__main__':
    main()
