#!/usr/bin/env python3
"""light_eff.py -- photoelectrons and tagging efficiency of the thin sheets (MECHANICS.md section 2).
Uses light.Sheet for the collection maps and support_map for where the leptons cross.  Run: python3 light_eff.py [quick]
Outputs out/light_scenarios.csv, out/light_pe.csv, out/light_eff.csv, out/light_dark.csv"""
import sys, csv
import numpy as np
from scipy.interpolate import RegularGridInterpolator
import light as LT
import support_map as SM
OUT = SM.OUT
quick = 'quick' in sys.argv
rng = np.random.default_rng(21)
DERATE = (1.0, 0.5, 0.25)        # the 3D check against the Sr-90 disc leaves a factor 2-7 open: show what the efficiency does if the real collection is lower

SCEN = {   # name: kwargs of Sheet
    'base (foil, grease, 3 mm SiPM)': dict(),
    'no foil (bare air gap)': dict(face_foil=False, edge_foil=False),
    'rougher faces R_tir 0.995': dict(r_face=0.995),
    'smoother faces R_tir 0.9995': dict(r_face=0.9995),
    'dry SiPM contact (air gap)': dict(n_win=1.0),
    '1.3 mm SiPM facet': dict(w_f=1.3),
    '6 mm SiPM facet': dict(w_f=6.0),
}

def maps(t, kw, step=2.0, rmax=16.0, n_ph=1200):
    sh = LT.Sheet(t, A=17.0, **kw)
    xs = np.arange(-rmax, rmax + 1e-9, step)
    G = np.zeros((len(xs), len(xs), 4))
    for i, x in enumerate(xs):
        for j, y in enumerate(xs):
            G[i, j] = sh.collect(x, y, n_ph)
    return xs, G

def lookup(xs, G, x, y):
    f = RegularGridInterpolator((xs, xs), G, bounds_error=False, fill_value=None)
    pts = np.c_[np.clip(x, xs[0], xs[-1]), np.clip(y, xs[0], xs[-1])]
    return f(pts)

def pe_draw(C, edep, derate=1.0):
    """Poisson photoelectrons per SiPM, C (n,4) detected photon fraction (before PDE), edep (n,) MeV"""
    mu = edep[:, None] * LT.Y_PH_MEV * C * LT.PDE * derate
    return rng.poisson(mu)

def effs(pe):
    return dict(two_sipm_ge1=(np.sum(pe >= 1, 1) >= 2).mean(), sum_ge2=(pe.sum(1) >= 2).mean(), sum_ge3=(pe.sum(1) >= 3).mean(),
                two_sipm_ge2=(np.sum(pe >= 2, 1) >= 2).mean(), one_sipm_ge1=(np.sum(pe >= 1, 1) >= 1).mean(), mean_pe=pe.sum(1).mean())

if __name__ == '__main__':
    nL = 40000 if quick else 200000
    # lepton sample: crossings of forward pairs, plane at z = 0.5 mm (mid-stack)
    S = SM.sample(2_000_000, 'toy'); m = S['sel'] & (S['c1'] > .1) & (S['c2'] > .1)
    pe_rows, eff_rows, scen_rows = [], [], []
    for t in (0.1, 0.2, 0.25, 0.5):
        for sname, kw in SCEN.items():
            if sname != 'base (foil, grease, 3 mm SiPM)' and t == 0.5 and quick: continue
            xs, G = maps(t, kw, n_ph=600 if quick else 1200)
            scen_rows.append(dict(t_mm=t, scenario=sname, coll_centre_all4=float(G[len(xs) // 2, len(xs) // 2].sum()), coll_r8_all4=float(np.mean([G[len(xs) // 2 + 4, len(xs) // 2].sum(), G[len(xs) // 2, len(xs) // 2 + 4].sum()])),
                                  coll_mean_all4=float(G[np.hypot(*np.meshgrid(xs, xs, indexing='ij')) < 10].sum(-1).mean())))
            if sname not in ('base (foil, grease, 3 mm SiPM)', 'no foil (bare air gap)', 'dry SiPM contact (air gap)', 'rougher faces R_tir 0.995'): continue
            # leptons crossing at z = 0.5
            x, y, p, c = SM.crossings(S, m, 0.5)
            sel = rng.choice(len(x), min(nL, len(x)), replace=False)
            x, y, p, c = x[sel], y[sel], p[sel], c[sel]
            C = lookup(xs, G, x, y)
            for derate in DERATE:
                for lab, cc in (('sample (cos 0.1-0.64)', c), ('normal incidence', np.ones_like(c)), ('cos 0.34 (70 deg)', np.full_like(c, 0.342))):
                    ed = LT.moyal_dE(t / cc, p, len(c))
                    pe = pe_draw(C, ed, derate)
                    e = effs(pe)
                    eff_rows.append(dict(t_mm=t, scenario=sname, derate=derate, incidence=lab, mean_edep_keV=ed.mean() * 1e3, **{k: round(float(v), 4) for k, v in e.items()}))
    for fn, rows in (('light_scenarios.csv', scen_rows), ('light_eff.csv', eff_rows)):
        with open(OUT / fn, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in scen_rows: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print()
    for r in eff_rows:
        if r['scenario'].startswith('base'): print(r)
