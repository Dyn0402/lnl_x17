#!/usr/bin/env python3
"""make_figures.py -- figures of liquid/LIQUID_PLAN.md from the CSVs in liquid/out.  (2026-12-04)

    ~/PycharmProjects/nTof_x17/.venv/bin/python liquid/toy/make_figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import fit_ntof_cell as F  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'
RAMP = ['#9dc8f7', '#6aabf1', '#338ced', '#2370cd', '#1757ac', '#0e3d7e']   # ordinal blue, light -> dark
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'axes.axisbelow': True, 'grid.color': GRID, 'grid.linewidth': 0.8, 'lines.linewidth': 2})


def fig_ntof():
    data = pd.read_csv(F.C4)
    fit = pd.read_csv(OUT / 'ntof_cell_fit.csv').set_index('arm')
    prof = pd.read_csv(OUT / 'optics_ntof_profile.csv')
    toy = prof[prof.wall == 'metal'].sort_values('dist_from_pmt_end_mm')
    centre = np.interp(F.HALF, toy.dist_from_pmt_end_mm, toy.pe_per_MeV)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for arm, col in (('A', BLUE), ('D', ORANGE)):
        d = data[(data.arm == arm) & (data.axis == 'u') & (data.n >= 10)]
        dist = F.HALF - d['mid']
        ax[0].errorbar(dist / 10, d.eff, d.err, fmt='o', ms=6, color=col, label=f'cell {arm}, data (cosmic MIPs)')
        xs = np.linspace(10, 430, 60)
        s = np.interp(xs, toy.dist_from_pmt_end_mm, toy.pe_per_MeV) / centre
        rng = np.random.default_rng(3)
        pr = [F.predict(fit.loc[arm, 'N0_pe_per_MeV_centre'], fit.loc[arm, 'mV_per_pe'], si, F.THR[arm], rng)[0]
              for si in s]
        ax[0].plot(xs / 10, pr, color=col, alpha=0.8,
                   label=f'cell {arm}, fit: {fit.loc[arm, "N0_pe_per_MeV_centre"]:.1f} pe/MeV at the centre')
    ax[0].set_xlabel('distance from the PMT end of the cell [cm]')
    ax[0].set_ylabel('MIP efficiency above the 16-17 mV threshold')
    ax[0].set_ylim(0, 1.05)
    ax[0].legend(frameon=False, fontsize=8.5, loc='upper right')
    ax[0].set_title('n_TOF liquid cells: ~1 photoelectron per MeV', color=INK, fontsize=11, loc='left')

    o = pd.read_csv(OUT / 'optics_liquid.csv')
    rows = o[o.group.isin(['ntof', 'steps'])]
    rows = rows[~rows.design.str.startswith('  ')]
    lab = [r.replace('n_TOF cell as built (Al liner R 0.86, funnel to 1.5")', 'n_TOF cell as built') for r in rows.design]
    y = np.arange(len(rows))[::-1]
    ax[1].barh(y, rows.pe_per_MeV, color=[INK2] + [BLUE] * (len(rows) - 1), height=0.6)
    for yi, v in zip(y, rows.pe_per_MeV):
        ax[1].text(v + 0.1, yi, f'{v:.1f}', va='center', color=INK, fontsize=9)
    ax[1].set_yticks(y, lab, fontsize=8.5)
    ax[1].set_xlabel('pe/MeV, face average (toy, on the n_TOF scale)')
    ax[1].grid(axis='y', visible=False)
    ax[1].set_title('Same 45 x 45 x 2 cm cell, one change at a time', color=INK, fontsize=11, loc='left')
    fig.tight_layout()
    fig.savefig(OUT / 'fig1_ntof_diagnosis.png', dpi=150)


def fig_depth():
    t = pd.read_csv(OUT / 'depth_scan.csv')
    c = pd.read_csv(OUT / 'containment.csv')
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    ax[0].plot(c.D_cm, c.mean_frac, color=BLUE, marker='o', ms=5, label='mean deposited fraction')
    ax[0].plot(c.D_cm, 1 - c.frac_escaping, color=ORANGE, marker='o', ms=5, label='fraction of leptons that stop')
    ax[0].axvline(2, color=INK2, lw=1, ls=':')
    ax[0].text(2.15, 0.08, 'n_TOF cells (2 cm)', color=INK2, fontsize=8.5)
    ax[0].set_xlabel('liquid depth [cm]')
    ax[0].set_ylabel('X17 leptons (four arms)')
    ax[0].set_ylim(0, 1.05)
    ax[0].set_xlim(0, 12.5)
    ax[0].legend(frameon=False, fontsize=8.5, loc='lower right')
    ax[0].set_title('Depth needed to stop the leptons', color=INK, fontsize=11, loc='left')
    g = t[t.geom == 'arms4']
    for col, pe in zip(RAMP, sorted(g.pe_per_MeV.unique())):
        s = g[g.pe_per_MeV == pe].copy()
        s['D'] = s.D_cm.replace(np.inf, 14)
        ax[1].plot(s.D, s.days_rel, color=col, marker='o', ms=4)
        dy = {10: 0.1, 20: 0.06, 40: -0.1}.get(pe, 0.0)
        ax[1].text(14.3, s.days_rel.iloc[-1] + dy, f'{pe:g} pe/MeV', color=INK, fontsize=8.5, va='center')
    ax[1].set_xticks([2, 4, 6, 8, 10, 14], ['2', '4', '6', '8', '10', 'full'])
    ax[1].set_xlim(1.5, 16.5)
    ax[1].set_xlabel('liquid depth [cm]')
    ax[1].set_ylabel('beam days to 3σ, relative to 10 pe/MeV, full depth')
    ax[1].set_title('Beam time against depth and light (toy, four arms)', color=INK, fontsize=11, loc='left')
    fig.tight_layout()
    fig.savefig(OUT / 'fig2_depth_light.png', dpi=150)


def fig_builds():
    b = pd.read_csv(OUT / 'liquid_builds.csv')
    b = b[b.slot == 1].reset_index(drop=True)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    y = np.arange(len(b))[::-1]
    ax[0].barh(y, b.pe_per_MeV, color=BLUE, height=0.6)
    for yi, v, n in zip(y, b.pe_per_MeV, b.pmt_total):
        ax[0].text(v + 0.3, yi, f'{v:.0f}  ({n} PMTs)', va='center', fontsize=8.5, color=INK)
    ax[0].set_yticks(y, b.label, fontsize=8.5)
    ax[0].set_xlabel('pe/MeV per bar (n_TOF scale)')
    ax[0].grid(axis='y', visible=False)
    ax[0].set_xlim(0, 38)
    ax[1].barh(y, b.days_rel, color=ORANGE, height=0.6)
    for yi, v in zip(y, b.days_rel):
        ax[1].text(v + 0.01, yi, f'x {v:.2f}', va='center', fontsize=8.5, color=INK)
    ax[1].set_xlabel('beam days to 3σ, relative (toy, two arms)')
    ax[1].grid(axis='y', visible=False)
    ax[1].set_xlim(0, max(b.days_rel) * 1.25)
    fig.suptitle('Slot 1 builds of 55 x 55 cm per arm, right behind the SiPM wall', x=0.01, ha='left',
                 color=INK, fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT / 'fig3_builds.png', dpi=150)


if __name__ == '__main__':
    fig_ntof()
    fig_depth()
    if (OUT / 'liquid_builds.csv').exists():
        fig_builds()
