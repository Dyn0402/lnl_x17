#!/usr/bin/env python3
"""size_figs.py -- Figure 1 of PLATE_SIZE.md: days to 3 sigma against the plate face (toy, and Geant4 R12z when fitted),
and where the accepted X17 leptons land on the plate plane.

    python3 thick_plastics/size_figs.py     # -> out/fig_size.png (+ .csv)
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt     # noqa: E402
import numpy as np                  # noqa: E402
import pandas as pd                 # noqa: E402
from matplotlib.patches import Rectangle   # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'


def main():
    t = pd.read_csv(OUT / 'toy_size.csv')
    g = OUT / 'r12z_reach.csv'          # written by r12z_summary.py once the Geant4 fits exist
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.8))
    ax = axs[0]
    sty = {'aspect 64:58': ('o-', '#d95f02'), 'square': ('s-', '#1b9e77'), '64 across, v grows': ('^-', '#7570b3'),
           'u grows, 58 along': ('v-', '#e7298a')}
    for fam, (mk, c) in sty.items():
        d = t[t.family == fam]
        ax.plot(d.area_m2, d.days, mk, color=c, ms=4, label=f'toy: {fam}')
    lim = t[t.family.str.startswith('unlimited')].days.iloc[0]
    ax.axhline(lim, color='k', ls=':', lw=1)
    ax.text(0.21, lim - 1.2, f'no plate edge at all: {lim:.1f} d (toy)', fontsize=9)
    ax.plot([0.371], [22.5], 'k*', ms=14, label='Geant4 R12n, 64 × 58 × 5 cm: 22.5 d')
    if g.exists():
        r = pd.read_csv(g)
        ax.errorbar(r.area_m2, r.days, yerr=r.get('days_err', None), fmt='D', color='k', mfc='w', ms=6,
                    label='Geant4 R12z (cut-out faces)')
    ax.axvline(0.578, color='grey', ls='--', lw=1)
    ax.text(0.585, 45, 'largest centred face\nthat clears the\nneighbouring arms\n(76 × 76 cm)', fontsize=8, color='grey')
    ax.set_xlabel('plate face per arm (m²)')
    ax.set_ylabel('beam days to 3σ, four arms, 1 µA')
    ax.set_ylim(15, 52)
    ax.legend(fontsize=8.5)
    ax.set_title('(a) days against the face: the gain flattens past ~0.45 m²')
    ax = axs[1]
    z = np.load(OUT / 'toy_footmap.npz')
    H, e = z['H'], z['edges']
    ax.imshow(H.T / H.max(), origin='lower', extent=[e[0], e[-1], e[0], e[-1]], cmap='Greys')
    for (u, v, c, lab) in ((64, 58, '#d95f02', '64 × 58 (R12n)'), (70, 64, '#7570b3', '70 × 64'), (76, 76, '#1b9e77', '76 × 76')):
        ax.add_patch(Rectangle((-u / 2, -v / 2), u, v, fill=False, ec=c, lw=2, label=lab))
    ax.set_xlabel('u, across (cm)'); ax.set_ylabel('v, along the beam (cm)')
    ax.legend(fontsize=9, loc='upper right')
    ax.set_title('(b) where the accepted X17 leptons cross the plate plane\n(toy; both leptons in a Micromegas and a SiPM bar)')
    fig.tight_layout()
    fig.savefig(OUT / 'fig_size.png', dpi=130)
    t.to_csv(OUT / 'fig_size.csv', index=False)


if __name__ == '__main__':
    main()
