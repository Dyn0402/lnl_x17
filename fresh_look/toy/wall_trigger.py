#!/usr/bin/env python3
"""wall_trigger.py -- the SiPM-wall-only pair trigger: threshold, efficiency and rate (2026-12-04).

    python3 fresh_look/toy/wall_trigger.py   -> fresh_look/out/wall_trigger.csv, figures/wall_trigger.png

Question: with a trigger leg that is a SiPM-wall segment alone (no plastic behind it), where does the wall
threshold sit, how many leptons does it keep, and how many random two-wall coincidences do the 478 keV
photons of 7Li(p,p'gamma) make?

Inputs (all cited, none re-derived):
  - 478 keV scatters in one wall: 8.7e5 photons/s arriving x 3.5 % interaction probability at 1.10 MeV, 1 uA
    (lnl_x17/slot1_feasibility/GAMMA_478_ESTIMATE.md section 3.2; uncertainty about a factor 2);
  - the energy a lepton leaves in the wall: Geant4, E_sipm_a of x17_facility_search/lnl/sim/sel_v3
    (X17 and E1 pairs, rows with a trigger leg);
  - coincidence window +-20 ns, DREAM busy 298 us per event (daq_trigger/PLAN.md sections 2.2, 2.3).
Assumption to be measured: the light yield of a wall segment (top + bottom sum), in photoelectrons per MeV.
SCALING ESTIMATE.
"""
import csv
import math
import os
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT, FIG = HERE.parent / 'out', HERE.parent / 'figures'
SEL = Path(os.environ.get('X17_FS', Path.home() / 'PycharmProjects/x17_facility_search')) / 'lnl/sim/sel_v3'

ME = 0.511
EG = 0.4776
R_SCATTER = 8.7e5 * 0.035          # scatters per second in one wall, all 20 bars
BARS_READ = 16 / 20                # bars read today
WINDOW = 40e-9                     # +-20 ns
BUSY = 298e-6


def compton_electron_spectrum(n=200_000, seed=1):
    """Kinetic energies [MeV] of Compton electrons of a 478 keV photon (Klein-Nishina, rejection sampling)."""
    rng = np.random.default_rng(seed)
    k = EG / ME
    out = []
    while sum(map(len, out)) < n:
        c = rng.uniform(-1, 1, 4 * n)
        r = 1 / (1 + k * (1 - c))
        f = r * r * (r + 1 / r - (1 - c * c)) / 2
        keep = rng.uniform(0, 1, len(c)) < f
        out.append(EG * (1 - r[keep]))
    return np.concatenate(out)[:n]


def lepton_deposit():
    """Energy [MeV] a lepton leaves in the SiPM wall, Geant4."""
    vals = []
    for f in sorted(SEL.glob('*_sel.npz')):
        d = np.load(f)
        e = d['E_sipm_a'].ravel()
        vals.append(e[e > 0.02])
    return np.concatenate(vals)


def smear(e, pe_per_mev, rng):
    npe = rng.poisson(np.clip(e, 0, None) * pe_per_mev)
    return npe / pe_per_mev


def main():
    rng = np.random.default_rng(2)
    ec = compton_electron_spectrum()
    el = lepton_deposit()
    print(f'Compton electrons: > 100 keV {np.mean(ec > 0.1):.2f}, > 250 keV {np.mean(ec > 0.25):.2f}, '
          f'> 300 keV {np.mean(ec > 0.30):.3f}; edge {ec.max():.3f} MeV')
    q = np.percentile(el, [5, 16, 50, 84])
    print(f'lepton deposit in the wall: {len(el)} legs, 5 % {q[0]:.2f}, 16 % {q[1]:.2f}, median {q[2]:.2f}, '
          f'84 % {q[3]:.2f} MeV')
    thr = np.arange(0.15, 0.61, 0.01)
    rows = []
    curves = {}
    for npe in (20, 50, 150, 1e6):
        ecs, els = smear(ec, npe, rng), smear(el, npe, rng)
        f478 = np.array([np.mean(ecs > t) for t in thr])
        eff = np.array([np.mean(els > t) for t in thr])
        single = R_SCATTER * BARS_READ * f478
        randoms = single * single * WINDOW
        curves[npe] = (f478, eff, single, randoms)
        for t, a, b, s, r in zip(thr, f478, eff, single, randoms):
            rows.append((npe if npe < 1e5 else 'ideal', round(float(t), 2), a, b, b * b, s, r, 1 / (1 + r * BUSY)))
    OUT.mkdir(exist_ok=True)
    with open(OUT / 'wall_trigger.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['pe per MeV', 'threshold [MeV]', 'fraction of 478 keV scatters above', 'lepton leg efficiency',
                    'pair efficiency', '478 keV singles per wall [Hz]', 'random two-wall pairs [Hz]',
                    'DREAM live fraction from the randoms alone'])
        for r in rows:
            w.writerow([f'{v:.4g}' if isinstance(v, float) else v for v in r])
    for npe in curves:
        f478, eff, single, randoms = curves[npe]
        for t in (0.25, 0.30, 0.35, 0.40, 0.45):
            i = int(round((t - 0.15) / 0.01))
            print(f'pe/MeV {npe:>9}: T = {t:.2f} MeV  singles {single[i]:8.0f} Hz/wall  randoms {randoms[i]:8.3g} Hz  '
                  f'leg eff {eff[i]:.3f}  pair eff {eff[i] ** 2:.3f}')

    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, ax = plt.subplots(1, 3, figsize=(14.5, 4.4))
    cols = {20: '#D55E00', 50: '#E69F00', 150: '#0072B2', 1e6: '#444444'}
    lab = {20: '20 pe/MeV', 50: '50 pe/MeV', 150: '150 pe/MeV', 1e6: 'ideal'}
    b = np.linspace(0, 1.5, 151)
    ax[0].hist(ec, b, weights=np.full(len(ec), 1 / len(ec)), color='#D55E00', alpha=0.55,
               label='478 keV Compton electrons')
    ax[0].hist(el, b, weights=np.full(len(el), 1 / len(el)), color='#0072B2', alpha=0.55,
               label='leptons of a pair (Geant4)')
    ax[0].axvline(0.311, color='#444444', lw=1, ls='--')
    ax[0].text(0.32, ax[0].get_ylim()[1] * 0.9, 'Compton edge\n0.311 MeV', fontsize=9, color='#444444')
    ax[0].set(xlabel='energy left in the 3 mm wall [MeV]', ylabel='fraction per 10 keV',
              title='What the wall sees (no resolution)')
    ax[0].legend(frameon=False, fontsize=9, loc='center right')
    for npe in curves:
        f478, eff, single, randoms = curves[npe]
        ax[1].plot(thr, 100 * eff ** 2, color=cols[npe], label=lab[npe])
        ax[2].semilogy(thr, np.maximum(randoms, 1e-4), color=cols[npe], label=lab[npe])
    ax[1].set(xlabel='wall threshold [MeV]', ylabel='pairs kept [%]', ylim=(0, 102),
              title='Pair efficiency of the threshold')
    ax[1].legend(frameon=False, fontsize=9, title='segment light yield')
    ax[2].axhline(100, color='#444444', lw=1, ls=':')
    ax[2].text(0.16, 130, 'planned trigger rate at 1 µA, about 100 Hz', fontsize=9, color='#444444')
    ax[2].axhline(0.06, color='#009E73', lw=1, ls=':')
    ax[2].text(0.16, 0.075, 'real pairs in two walls, about 0.06 Hz', fontsize=9, color='#009E73')
    ax[2].set(xlabel='wall threshold [MeV]', ylabel='random two-wall coincidences [Hz]', ylim=(1e-4, 1e3),
              title='Randoms from the 478 keV line')
    for a in ax[1:]:
        a.axvspan(0.311, 0.45, color='#009E73', alpha=0.08)
        a.grid(alpha=0.3)
    fig.suptitle('SiPM-wall-only pair trigger: one threshold between the Compton edge and the lepton peak '
                 '(estimate; 1.10 MeV, 1 µA, 16 bars read, ±20 ns)', x=0.01, ha='left', fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / 'wall_trigger.png', dpi=140)


if __name__ == '__main__':
    main()
