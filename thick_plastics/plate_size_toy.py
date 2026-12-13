#!/usr/bin/env python3
"""plate_size_toy.py -- days to 3 sigma against the face of the thick PVT plate, from the geometric toy.

    python3 thick_plastics/plate_size_toy.py      # -> thick_plastics/out/toy_size.csv (~2 min)

AN ANALYTIC STAND-IN for the Geant4 size scan R12z (PLATE_SIZE.md section 2).  It reuses x17_facility_search
lnl/plastic_size.py (FEASIBILITY_SIM.md section 9): straight leptons from the beam spot with Highland kicks, the MM
active area, all 20 SiPM bars, and a plate face at the R12n distance (where the n_TOF bars were).  The toy's two free
numbers (T_MM, E_TH) are those fitted there to the Geant4 pair-tags.  Days scale as B/S^2 with S, B the X17 and IPC
pair-tags in 125-155 deg, anchored to the R12n Geant4 fit of the 64 x 58 x 5 cm plate (22.5 d, CELL_DESIGN 11d).
Not in the toy: the energy that leaks out of the plate's edge, cosmics, the gamma background.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
FS = Path.home() / 'PycharmProjects' / 'x17_facility_search' / 'lnl'
sys.path.insert(0, str(FS))
import plastic_size as P      # noqa: E402

D_REF = 22.5                  # R12n pvt5n, four arms, calibrated response (CELL_DESIGN.md Table 11n)
REF = (640.0, 580.0)


def main():
    cal = pd.read_csv(FS / 'out' / 'plastics' / 'calib.csv')
    T_MM, E_TH = float(cal.T_MM.iloc[0]), float(cal.E_TH_MeV.iloc[0])
    N = 2_000_000
    S = {k: P.Sample(k, N, 10 + i, T_MM) for i, k in enumerate(('X17', 'M1', 'E1'))}
    yields = pd.read_csv(FS / 'out' / 'yields.csv').set_index('scenario').loc['ATOMKI 2016 anomaly']
    alpha = pd.read_csv(FS / 'out' / 'ipc_alpha.csv').set_index(['W_MeV', 'multipole']).alpha_pair
    w_m1 = (yields.frac_18_15_res + yields.frac_17_64) * alpha[(18.15, 'M1')]
    w_e1 = yields.frac_direct * alpha[(18.15, 'E1')]
    depth = P.BIG_DEPTH

    def leg(L, U, V):
        ok = L.mm & (L.ke > E_TH) & P.sipm_ok(L, 20)
        u, v = L.at_plastic(depth)
        return ok & (np.abs(u) < U / 2) & (np.abs(v) < V / 2)

    def sb(U, V):
        r = np.random.default_rng(77)
        out = {}
        for k, s in S.items():
            m = s.mm2 & leg(s.L[0], U, V) & leg(s.L[1], U, V)
            out[k] = P.window_counts(s, m, r)
        return out['X17'], w_m1 * out['M1'] + w_e1 * out['E1']

    s0, b0 = sb(*REF)
    rows = []
    fams = {'aspect 64:58': [(640 * f, 580 * f) for f in np.arange(0.75, 1.30, 0.03125)],
            'square': [(x, x) for x in np.arange(500, 801, 20.0)],
            '64 across, v grows': [(640, v) for v in np.arange(500, 801, 20.0)],
            'u grows, 58 along': [(u, 580) for u in np.arange(500, 801, 20.0)],
            'unlimited (no plate cut)': [(1e5, 1e5)]}
    for fam, sizes in fams.items():
        for U, V in sizes:
            s, b = sb(U, V)
            rows.append(dict(family=fam, u_cm=U / 10, v_cm=V / 10, area_m2=U * V / 1e6, s_rel=s / s0, b_rel=b / b0,
                             days=D_REF * (b / b0) / (s / s0) ** 2))
    df = pd.DataFrame(rows)
    df.to_csv(HERE / 'out' / 'toy_size.csv', index=False)
    with pd.option_context('display.width', 160):
        print(df.to_string(index=False, float_format=lambda x: f'{x:.3g}'))
    # where the accepted leptons land on the plate plane (for the cone picture)
    s = S['X17']
    rows = []
    for L, Lo in ((s.L[0], s.L[1]), (s.L[1], s.L[0])):
        m = s.mm2 & (L.ke > E_TH) & (Lo.ke > E_TH) & P.sipm_ok(L, 20) & P.sipm_ok(Lo, 20)
        u, v = L.at_plastic(depth)
        rows.append(pd.DataFrame(dict(u_cm=u[m] / 10, v_cm=v[m] / 10)))
    fm = pd.concat(rows)
    q = {f'|u| < {x} cm': (fm.u_cm.abs() < x).mean() for x in (29, 32, 35, 38)}
    q.update({f'|v| < {x} cm': (fm.v_cm.abs() < x).mean() for x in (29, 32, 35, 38)})
    print(pd.Series(q))
    pd.Series(q, name='frac').to_csv(HERE / 'out' / 'toy_footprint.csv')
    e = np.arange(-45, 45.1, 1.0)
    H, _, _ = np.histogram2d(fm.u_cm, fm.v_cm, [e, e])
    np.savez_compressed(HERE / 'out' / 'toy_footmap.npz', H=H, edges=e)


if __name__ == '__main__':
    main()
