#!/usr/bin/env python3
"""tau_shape.py -- what the X17 lifetime does to the selected pairs, before any fit (lnl_x17 lifetime, runs TAU1 +
TAU2, 2026-12-10).

Reads the merged X17 tables of every lifetime ($WORK_DATA/x17_facility_search/sel_tau/<setup>/TAU1_X17_tau<t>_*_sel.npz,
fetched by run_tau_fits.sh) and writes, per set-up and tau:
  - the pair acceptance: selected pairs (cnt_n_ok2) per generated X17, all arm pairs and the horizontal pair (0, 1);
  - where the selected X17 decayed, from the decay vertex V and the hemisphere (dome300: centre (0, -11, 0) mm,
    R = 11 mm, Cu 300 um outside the Li film): inside the hemisphere, in the Li + Cu wall, beyond the Cu;
  - the peak shape of the selected pairs: the reconstructed opening angle (reco_c) minus the true one (theta), as the
    half-width of the central 68 %, and the deposited energy sum E1 + E2 (median, and the fraction above 13 MeV, the
    lower edge of the reference E_sum window), all without detector response.
No response, no background: these are the raw Geant4 numbers behind the fits of run_tau_fits.sh.
Writes lifetime/out/tau_shape.csv and lifetime/out/tau_shape.png.

    python3 lifetime/tau_shape.py
"""
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
T = Path(os.environ.get('WORK_DATA', '/media/ucla/work')) / 'x17_facility_search' / 'sel_tau'
OUT = ROOT / 'lifetime' / 'out'
OUT.mkdir(exist_ok=True)
#: set-ups: asb = the as-built four arms (L18 layout); lab8/pvt8/thin8 = the R12 cells, 8 cm scored (TAU2)
SETUPS = ['asb_dome300', 'asb_ogAl300cu12r8m4', 'lab8', 'pvt8', 'thin8']
DOME_C = np.array([0.0, -11.0, 0.0])      # dome300 hemisphere centre [mm] (fitted from the tau = 0 vertices: R 10.99)
R_LI, R_CU = 10.98, 11.0 + 0.30           # the Li film lines the inside; the Cu wall ends 300 um further out


def h68(x):
    lo, hi = np.percentile(x, [16, 84])
    return 0.5 * (hi - lo)


rows = []
for s in SETUPS:
    for f in sorted((T / s).glob('TAU1_X17_tau*_sel.npz')):
        tau = float(re.search(r'_tau([0-9.]+)_', f.name).group(1))
        z = np.load(f)
        n = int(z['cnt_n_generated'])
        hz = (z['a1'] == 0) & (z['a2'] == 1)
        d = z['reco_c'] - z['theta']
        es = z['E1'] + z['E2']
        r = dict(setup=s, tau_ps=tau, n_gen=n, acc_all=int(z['cnt_n_ok2']) / n, acc_horiz=hz.sum() / n,
                 n_horiz=int(hz.sum()), dth_h68=h68(d[hz]), dth_h68_all=h68(d), esum_med=np.median(es[hz]),
                 f_esum13=(es[hz] > 13).mean(), theta_true_med=np.median(z['theta'][hz]))
        if 'dome300' in f.name:
            rr = np.linalg.norm(z['V'].astype(float) - DOME_C, axis=1)
            for k, m in (('inside', rr < R_LI - 0.01), ('wall', (rr >= R_LI - 0.01) & (rr <= R_CU)), ('beyond', rr > R_CU)):
                r[f'sel_{k}'] = (m & hz).sum() / hz.sum()
                r[f'dth_h68_{k}'] = h68(d[m & hz]) if (m & hz).sum() > 100 else np.nan
                r[f'esum_med_{k}'] = np.median(es[m & hz]) if (m & hz).sum() > 100 else np.nan
        rows.append(r)
if not rows:
    raise SystemExit(f'no tables in {T}: run lifetime/run_tau_fits.sh first')
d = pd.DataFrame(rows).sort_values(['setup', 'tau_ps'])
for c in ('acc_all', 'acc_horiz', 'dth_h68', 'esum_med'):
    d[f'{c}_rel'] = d[c] / d.groupby('setup')[c].transform(lambda x: x.iloc[0])
d.to_csv(OUT / 'tau_shape.csv', index=False)
with pd.option_context('display.width', 250, 'display.max_columns', 40, 'display.float_format', '{:.4g}'.format):
    print(d.to_string(index=False))

import matplotlib                      # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt        # noqa: E402

fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
for s, g in d.groupby('setup', sort=False):
    ax[0].plot(g.tau_ps, g.acc_horiz_rel, 'o-', label=s)
    ax[1].plot(g.tau_ps, g.dth_h68, 'o-', label=s)
    ax[2].plot(g.tau_ps, g.esum_med, 'o-', label=s)
ax[0].set_ylabel('horizontal-pair acceptance / acceptance at τ = 0')
ax[1].set_ylabel('reco − true opening angle, 68 % half-width [°]')
ax[2].set_ylabel('median deposited E1 + E2 [MeV] (no response)')
for a in ax:
    a.set_xlabel('X17 lifetime τ [ps]')
    a.axvline(4.9, color='0.6', ls=':')
    a.grid(alpha=0.3)
ax[0].legend(fontsize=8)
fig.suptitle('X17 at 18.15 MeV, m = 16.8 MeV: selected pairs of the horizontal arms vs lifetime (TAU1 + TAU2, same seeds)')
fig.tight_layout()
fig.savefig(OUT / 'tau_shape.png', dpi=120)
print(f'-> {OUT / "tau_shape.csv"}, {OUT / "tau_shape.png"}')
