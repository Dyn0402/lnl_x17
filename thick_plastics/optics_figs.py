#!/usr/bin/env python3
"""optics_figs.py -- Figure 3 of PLATE_SIZE.md from the optics.py outputs (out/optics_map_*.csv, out/optics_summary.csv).

    python3 thick_plastics/optics_figs.py     # -> out/fig_optics.png (+ .csv)
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt     # noqa: E402
import numpy as np                  # noqa: E402
import pandas as pd                 # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
YQ = 10_000 * 0.25

LABELS = {
    'base_v_2in': 'baseline: beam ends, 1 × 2″ per end',
    'base_u_2in': 'side ends, 1 × 2″ per end',
    'v_2x2in': 'beam ends, 2 × 2″ per end',
    'u_2x2in': 'side ends, 2 × 2″ per end',
    'v_3x2in': 'beam ends, 3 × 2″ per end',
    'v_3in': 'beam ends, 1 × 3″ per end',
    'v_5in': 'beam ends, 1 × 5″ per end',
    'v_2x3in': 'beam ends, 2 × 3″ per end',
    'v_direct_1x2in': 'no guide, 1 × 2″ on each end face',
    'v_direct_3x2in': 'no guide, 3 × 2″ on each end face',
    'v_direct_6x2in': 'no guide, 6 × 2″ on each end face',
    'v_2in_diff': 'diffuse wrap (Tyvek) instead of Al mylar',
    'v_2in_black': 'black wrap (no reflector)',
    'v_2in_L15': 'guide 15 cm long',
    'v_2in_L45': 'guide 45 cm long',
    'v_2in_gatt150': 'guide attenuation 150 cm',
    'v_2in_gatt600': 'guide attenuation 600 cm',
    'v_2in_att200': 'plate attenuation 200 cm (aged)',
    'v_2in_tir9995': 'surfaces 0.9995 per reflection',
    'v_2in_tir995': 'surfaces 0.995 per reflection',
    'v_2in_tir99': 'surfaces 0.99 per reflection (poor polish)',
    'v_2in_70x70': '70 × 70 cm plate',
    'v_2in_76x69': '76 × 69 cm plate',
}


def main():
    s = pd.read_csv(OUT / 'optics_summary.csv')
    m = pd.read_csv(OUT / 'optics_map_base_v_2in.csv')
    fig, axs = plt.subplots(1, 3, figsize=(21, 6.8), gridspec_kw=dict(width_ratios=[1.1, 1, 1.3]))
    # (a) the map of the sum of the two ends
    ax = axs[0]
    m['pe'] = (m.eff0 + m.eff1) * YQ
    pv = m.pivot(index='v', columns='u', values='pe')
    im = ax.imshow(pv.values, origin='lower', extent=[m.u.min() - 3.9, m.u.max() + 3.9, m.v.min() - 3.5, m.v.max() + 3.5],
                   cmap='viridis', aspect='equal')
    for (i, v) in enumerate(pv.index):
        for (j, u) in enumerate(pv.columns):
            ax.text(u, v, f'{pv.values[i, j]:.0f}', ha='center', va='center', fontsize=7, color='w')
    plt.colorbar(im, ax=ax, label='photoelectrons per MeV, both ends')
    ax.set_xlabel('u, across (cm)'); ax.set_ylabel('v, along the beam (cm); tubes at v = ±29 + guide')
    ax.set_title('(a) 64 × 58 × 5 cm, one 2″ per beam end,\nfish-tails: light from each point (mid-depth)')
    # (b) each end along the centre line
    ax = axs[1]
    c = m[np.isclose(m.u, 0) | (np.abs(m.u) < 4)].groupby('v')[['eff0', 'eff1']].mean() * YQ
    ax.plot(c.index, c.eff0, 'o-', label='downstream tube (v = +29 end)')
    ax.plot(c.index, c.eff1, 's-', label='upstream tube (v = −29 end)')
    ax.plot(c.index, c.eff0 + c.eff1, 'k^-', label='sum')
    ax.plot(c.index, 2 * np.sqrt(c.eff0 * c.eff1), 'k:', label='2 × geometric mean')
    ax.set_ylim(0, None)
    ax.set_xlabel('v of the light source (cm)'); ax.set_ylabel('photoelectrons per MeV')
    ax.legend(fontsize=9)
    ax.set_title('(b) from one end to the other (centre line):\nno fall-off from one end to the other')
    # (c) photoelectrons per MeV per configuration
    ax = axs[2]
    order = [k for k in LABELS if k in set(s.name)]
    ss = s.set_index('name').loc[order]
    pf = OUT / 'optics_pessimistic.csv'
    if pf.exists():           # pessimistic surfaces and attenuation (R_tir 0.99, R_wrap 0.90, 200 / 150 cm)
        p = pd.read_csv(pf).set_index('name')
        for k, lab in (('fish 1x2in pess', 'PESSIMISTIC: beam ends, 1 × 2″ per end'),
                       ('fish 2x2in pess', 'PESSIMISTIC: beam ends, 2 × 2″ per end'),
                       ('direct 1x2in pess', 'PESSIMISTIC: no guide, 1 × 2″ per end'),
                       ('direct 3x2in pess', 'PESSIMISTIC: no guide, 3 × 2″ per end')):
            if k in p.index:
                ss.loc[k] = p.loc[k]
                LABELS[k] = lab
                order.append(k)
    y = np.arange(len(order))[::-1]
    ax.barh(y, ss.pe_per_MeV, color=['#d95f02' if k == 'base_v_2in' else ('#999999' if 'pess' in k else '#7570b3')
                                      for k in order])
    ax.set_xscale('log'); ax.set_xlim(5, 2000)
    ax.errorbar(ss.pe_per_MeV, y, xerr=[ss.pe_per_MeV - ss.pe_min, ss.pe_max - ss.pe_per_MeV], fmt='none', ecolor='k',
                lw=0.8, capsize=2)
    ax.set_yticks(y); ax.set_yticklabels([LABELS[k] for k in order], fontsize=8.5)
    ax.axvline(25, color='g', ls='--'); ax.text(26, y[-1] - 0.6, 'fit "calibrated"\n25 pe/MeV', color='g', fontsize=8)
    ax.axvline(8.2, color='r', ls='--'); ax.text(5.5, y[-1] - 0.6, 'fit "poor"\n8 pe/MeV', color='r', fontsize=8)
    ax.set_xlabel('photoelectrons per MeV, both ends (bar: face average; line: lowest to highest point)')
    ax.set_title('(c) every configuration (ray tracer, estimate)')
    fig.tight_layout()
    fig.savefig(OUT / 'fig_optics.png', dpi=130)
    ss.reset_index().to_csv(OUT / 'fig_optics.csv', index=False)


if __name__ == '__main__':
    main()
