#!/usr/bin/env python3
"""support_map.py -- where do the leptons of X17 pairs cross the planes of the layer stack? (lifetime/layers/MECHANICS.md section 3)

Kinematics only, same generator as toy/veto_toy.py (8Be 1.10 MeV: E = 18.21 MeV, m = 16.8 MeV), plus
  * a Gaussian beam spot sigma = 2 mm in x and y (BRIEF section 4),
  * the X17 flight to its decay point (tau = 4.9 ps, L = 0.61 mm mean),
  * straight lepton tracks (no scattering, no field).
Samples (pair selected = |cos|<.64 both, p>3 MeV both, both in an arm azimuth window):
  fwd   both leptons cos>0.1 (the 'forward pairs' of the lifetime method)
  any   every selected pair; every lepton with cos>0 crosses the stack (this is what the ordinary m_ee search sees)
Azimuth window: 'toy' = +-35 deg around each arm axis (veto_toy.py), 'mm' = +-44.4 deg (MM active area half-width 199.7 mm at 204 mm,
lnl_x17 liquid/sim/lxplus/r12z/lnl_merge_cell.py).  Arm axes at 0, 90, 180, 270 deg; the diagonals are at 45 deg.
Writes out/support_*.csv.  Run: python3 support_map.py
"""
import numpy as np
from pathlib import Path
OUT = Path(__file__).resolve().parent / 'out'; OUT.mkdir(exist_ok=True)
rng = np.random.default_rng(11)
ME, C = .511, 0.299792458
E, M, TAU, SIG = 18.21, 16.8, 4.9, 2.0

def gen(n):
    g = E / M; b = np.sqrt(1 - 1 / g**2)
    def iso(k):
        c = rng.uniform(-1, 1, k); p = rng.uniform(0, 2 * np.pi, k); s = np.sqrt(1 - c * c)
        return np.c_[s * np.cos(p), s * np.sin(p), c]
    d = iso(n); k = iso(n); e = M / 2; q = np.sqrt(e * e - ME**2)
    outp = []
    for s in (1, -1):
        p = s * q * k; pl = (p * d).sum(1); outp.append(p + (((g - 1) * pl + g * b * e)[:, None]) * d)
    return d, outp[0], outp[1], g * b

def sample(n=4_000_000, window='toy'):
    d, p1, p2, bg = gen(n)
    a1, a2 = np.linalg.norm(p1, axis=1), np.linalg.norm(p2, axis=1); c1, c2 = p1[:, 2] / a1, p2[:, 2] / a2
    half = np.radians(35 if window == 'toy' else 44.4)
    dev = lambda p: np.abs((np.arctan2(p[:, 1], p[:, 0]) + np.pi / 4) % (np.pi / 2) - np.pi / 4)   # angle from the nearest arm axis
    sel = (abs(c1) < .64) & (abs(c2) < .64) & (a1 > 3) & (a2 > 3) & (dev(p1) < half) & (dev(p2) < half)
    s = rng.exponential(size=n) * bg * C * TAU                      # flight length, mm
    x0, y0 = rng.normal(0, SIG, n), rng.normal(0, SIG, n)
    v = np.c_[x0, y0, np.zeros(n)] + s[:, None] * d                 # decay vertex
    return dict(p1=p1, p2=p2, a1=a1, a2=a2, c1=c1, c2=c2, sel=sel, v=v, d=d)

def crossings(S, mask, z):
    """positions (x, y), |p|, cos where leptons of the masked pairs cross the plane z (vertex upstream of the plane, lepton going forward)."""
    xs, ys, ps, cs = [], [], [], []
    for p, a, c in ((S['p1'], S['a1'], S['c1']), (S['p2'], S['a2'], S['c2'])):
        m = mask & (c > 0.02) & (S['v'][:, 2] < z)
        u = p[m] / a[m, None]; t = (z - S['v'][m, 2]) / u[:, 2]
        xs.append(S['v'][m, 0] + t * u[:, 0]); ys.append(S['v'][m, 1] + t * u[:, 1]); ps.append(a[m]); cs.append(c[m])
    return np.concatenate(xs), np.concatenate(ys), np.concatenate(ps), np.concatenate(cs)

def diag_dev(x, y):   # angle from the nearest 45-degree diagonal, degrees (0 on the diagonal, 45 on an arm axis)
    return np.degrees(np.abs((np.arctan2(y, x)) % (np.pi / 2) - np.pi / 4)) * -1 + 45 if False else 45 - np.degrees(np.abs(((np.arctan2(y, x) + np.pi / 4) % (np.pi / 2)) - np.pi / 4))

if __name__ == '__main__':
    Z = [0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.5, 1.8]
    rows = []
    for window in ('toy', 'mm'):
        S = sample(window=window)
        for name, mask in (('fwd', S['sel'] & (S['c1'] > .1) & (S['c2'] > .1)), ('fwd17', S['sel'] & (S['c1'] > .17) & (S['c2'] > .17)), ('any', S['sel'])):
            print(window, name, 'pairs', mask.sum(), 'of selected', S['sel'].sum())
            for z in Z:
                x, y, p, c = crossings(S, mask, z); r = np.hypot(x, y)
                if len(r) == 0: continue
                rows.append(dict(window=window, sample=name, z_mm=z, n=len(r), r50=np.percentile(r, 50), r90=np.percentile(r, 90),
                                 r95=np.percentile(r, 95), r99=np.percentile(r, 99), r999=np.percentile(r, 99.9),
                                 frac_r_gt_12=(r > 12).mean(), frac_r_gt_20=(r > 20).mean(), frac_r_gt_26=(r > 26).mean(),
                                 mean_cos=c.mean(), frac_cos_lt_01=(c < .1).mean()))
    import csv
    with open(OUT / 'support_radii.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows:
        if r['window'] == 'toy' and r['sample'] in ('fwd', 'any') and r['z_mm'] in (0.4, 1.0, 1.8):
            print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
