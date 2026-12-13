#!/usr/bin/env python3
"""r12z_summary.py -- the Geant4 size scan (run R12z) as one table, for Table 1 and Figure 1 of PLATE_SIZE.md.

    python3 thick_plastics/r12z_summary.py     # -> out/r12z_reach.csv; then python3 thick_plastics/size_figs.py

Reads liquid/out/cell_nd_reach_z1.csv (run_r12z_fits.sh) and, if present, cell_nd_reach_z1tau.csv (X17 with
tau = 4.9 ps).  Variant names pvtzKK_UxV give the face.  The toy days of the same face are added for comparison.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LIQ = HERE.parent / 'liquid' / 'out'


def main():
    r = pd.read_csv(LIQ / 'cell_nd_reach_z1.csv')
    r = r[r.variant.str.startswith('pvtz') & r.days_floor1.notna()]
    rows = []
    for v, g in r.groupby('variant'):
        uv = v.split('_')[1]
        u, vv = (float(x) for x in uv.split('x'))
        row = dict(variant=v, u_cm=u, v_cm=vv, area_m2=u * vv / 1e4)
        for resp, tag in (('LNL calibrated', ''), ('big plates, poor', '_poor')):
            for pair in ('all', 'horiz', 'vert'):
                m = g[(g.pair == pair) & (g.resp == resp)]
                if len(m):
                    row[f'days{"" if pair == "all" else "_" + pair}{tag}'] = float(m.days_floor1.iloc[0])
                    if pair == 'all':
                        row[f'ecut{tag}'] = m.ecut.iloc[0]
                        for k in ('S_win', 'Bbeam_win', 'Bcos_win', 'half_a_floor1', 'half_b_floor1'):
                            if k in m:
                                row[f'{k}{tag}'] = float(m[k].iloc[0])
        rows.append(row)
    df = pd.DataFrame(rows).sort_values('area_m2')
    if 'half_a_floor1' in df:
        df['days_err'] = (df[['half_a_floor1', 'half_b_floor1']].max(1) - df[['half_a_floor1', 'half_b_floor1']].min(1)) / 2
    ft = LIQ / 'cell_nd_reach_z1tau.csv'
    if ft.exists():
        t = pd.read_csv(ft)
        t = t[(t.pair == 'all') & (t.resp == 'LNL calibrated')].set_index('variant').days_floor1
        df['days_tau4.9'] = df.variant.map(t)
    toy = pd.read_csv(HERE / 'out' / 'toy_size.csv')
    def toy_days(u, v):
        d = np.hypot(toy.u_cm - u, toy.v_cm - v)
        return float(toy.days[d.idxmin()]) if d.min() < 1.5 else np.nan
    df['days_toy'] = [toy_days(u, v) for u, v in zip(df.u_cm, df.v_cm)]
    ref = df[df.variant.str.contains('64x58')]
    if len(ref):
        df['rel_to_64x58'] = df.days / float(ref.days.iloc[0])
    df.to_csv(HERE / 'out' / 'r12z_reach.csv', index=False)
    with pd.option_context('display.width', 200):
        print(df.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
