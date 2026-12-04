#!/usr/bin/env python3
"""fit_ntof_cell.py -- how many photoelectrons per MeV did the n_TOF liquid cells give?  (2026-12-04)

    ~/PycharmProjects/nTof_x17/.venv/bin/python liquid/toy/fit_ntof_cell.py   -> liquid/out/ntof_cell_fit.csv

Data: the cosmic MIP efficiency and the median amplitude of the fired pulses, in 5 cm bins along the axis to the
PMT, for the horizontal cells A and D (nTof_x17 ntof_calorimetry C4, liquid_salvage.py -> profiles.csv; MIPs
confirmed by the plastic bar and the wall in front).  The vertical cells (B, C) are left out: C lost its signal
toward its top-mounted PMT (an air bubble at the PMT is the likely cause) and B was not measured.

Model: amplitude [mV] = g x sum of npe single-pe pulses (gain spread 40 %), npe ~ Poisson(N0 x s(d) x E),
E ~ Landau (MPV 2.8 MeV, xi 0.14 MeV: a 18 mm LAB cell, cosmic angles), s(d) the light-collection profile of the
optics toy for the as-built can (Al liner R 0.86, funnel to a 1.5" PMT; liquid/out/optics_ntof_profile.csv; only its shape is used),
normalised to 1 at the cell centre.  A pulse is recorded if amplitude > the zero-suppression threshold
(A 16 mV, D 17 mV).  Free: N0 (pe/MeV at the cell centre) and g (mV per pe).  Grid search, chi2 on the efficiency
and on the median amplitude.

SCALING ESTIMATE.  The profile shape comes from the toy; a steeper real fall-off would push N0 up.
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
C4 = Path('/media/dylan/data/x17/calorimetry/c4/profiles.csv')
THR = {'A': 16.0, 'D': 17.0}
K_DATA = 0.04      # the scale the profile file was written with (optics_liquid.py)
HALF = 223.0        # slab inner half-width [mm]; the PMT end is at u = +HALF


def landau(rng, n, mpv=2.8, xi=0.14):
    # Moyal approximation of the Landau distribution, truncated at 4 x MPV
    x = rng.normal(size=n * 3)
    z = rng.chisquare(1, size=n * 3)
    lam = -np.log(z)            # Moyal: lambda with density exp(-(l + e^-l)/2)
    e = mpv + xi * (lam + 0.0)
    e = e[(e > 0.3 * mpv) & (e < 4 * mpv)][:n]
    _ = x
    return e


def predict(N0, g, s, thr, rng, n=6000):
    E = landau(rng, n)
    lam = N0 * s * E
    npe = rng.poisson(lam)
    amp = g * (npe + 0.4 * np.sqrt(npe) * rng.normal(size=len(npe)))
    fired = amp > thr
    eff = fired.mean()
    med = np.median(amp[fired]) if fired.sum() > 20 else np.nan
    return eff, med


def main():
    prof = pd.read_csv(OUT / 'optics_ntof_profile.csv')
    toy = prof[prof.wall == 'metal'].sort_values('dist_from_pmt_end_mm')
    centre = np.interp(HALF, toy.dist_from_pmt_end_mm, toy.pe_per_MeV)
    data = pd.read_csv(C4)
    rows = []
    for arm in ('A', 'D'):
        d = data[(data.arm == arm) & (data.axis == 'u') & (data.n >= 10)].copy()
        d['dist'] = HALF - d['mid']
        d['s'] = np.interp(d.dist, toy.dist_from_pmt_end_mm, toy.pe_per_MeV) / centre
        Ns, gs = np.geomspace(0.5, 60, 40), np.geomspace(0.3, 60, 50)
        chi2 = np.zeros((len(Ns), len(gs)))
        for i, N0 in enumerate(Ns):
            for j, g in enumerate(gs):
                rng = np.random.default_rng(1)
                chi = 0.0
                for _, r in d.iterrows():
                    eff, med = predict(N0, g, r.s, THR[arm], rng)
                    chi += ((eff - r.eff) / max(r.err, 0.03)) ** 2
                    if np.isfinite(r.amp_med) and np.isfinite(med):
                        chi += ((med - r.amp_med) / (0.15 * r.amp_med)) ** 2
                chi2[i, j] = chi
        i, j = np.unravel_index(np.argmin(chi2), chi2.shape)
        chi, N0, g = chi2[i, j], Ns[i], gs[j]
        prof_n = chi2.min(1)
        ok = Ns[prof_n < chi + 2.3]
        rows.append(dict(arm=arm, n_bins=len(d), chi2=round(chi, 1), N0_pe_per_MeV_centre=round(N0, 2),
                         N0_lo=round(min(ok), 2), N0_hi=round(max(ok), 2), mV_per_pe=round(g, 2),
                         face_average_pe_per_MeV=round(N0 * np.mean(toy.pe_per_MeV) / centre, 2),
                         toy_centre_raw=round(centre / K_DATA, 2),
                         K_from_this_cell=round(N0 / (centre / K_DATA), 4)))
        print(rows[-1], flush=True)
        rng = np.random.default_rng(2)
        for _, r in d.iterrows():
            e, m = predict(N0, g, r.s, THR[arm], rng)
            print(f"   u {r.mid:6.0f}  eff data {r.eff:.2f} fit {e:.2f}   amp_med data {r.amp_med:5.1f} fit {m:5.1f}")
    pd.DataFrame(rows).to_csv(OUT / 'ntof_cell_fit.csv', index=False)


if __name__ == '__main__':
    main()
