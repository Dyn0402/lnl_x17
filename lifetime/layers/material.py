#!/usr/bin/env python3
"""material.py -- the radiation lengths the leptons cross in each concept (MECHANICS.md section 3.4).
Straight tracks from support_map.sample(); every plane is a slab, a lepton counts the plastic only inside the active radius.
X0 values (PDG/Eljen-class, cm): PVT 42.5, Al 8.897, Cu 1.436, Ti 3.560, Mylar 28.7, Li 155, Be 35.3.
Highland: theta0 = 13.6/(p) sqrt(x)(1+0.038 ln x) (beta=1, p in MeV), planar projection.  Run: python3 material.py"""
import json, csv
import numpy as np
import support_map as SM
X0 = dict(PVT=42.5, Al=8.897, Cu=1.436, Ti=3.560, Mylar=28.7, Li=155.0)

def highland(x, p):
    x = np.maximum(x, 1e-9); return 13.6 / p * np.sqrt(x) * (1 + 0.038 * np.log(x))

def concept_x(c, V, U, ractive):
    """x/X0 per lepton, split into backing, plastic, foil"""
    uz = U[:, 2]
    def slab(z1, z2, radius=None):
        s1 = (z1 - V[:, 2]) / uz; s2 = (z2 - V[:, 2]) / uz
        s1c = np.maximum(s1, 0); s2c = np.maximum(s2, 0)
        path = (s2c - s1c)                      # mm along the track inside the slab (infinite radius)
        if radius is not None:
            r1 = np.hypot(V[:, 0] + s1c * U[:, 0], V[:, 1] + s1c * U[:, 1]); r2 = np.hypot(V[:, 0] + s2c * U[:, 0], V[:, 1] + s2c * U[:, 1])
            f = np.clip((radius - r1) / np.maximum(r2 - r1, 1e-9), 0, 1); f = np.where(r1 > radius, 0, np.where(r2 <= radius, 1, f))
            path = path * f
        return path / 10.0                      # cm
    b = c['backing']; xb = slab(b['z_near_mm'], b['z_far_mm'], b['radius_mm']) / X0[b['material']]
    xp = sum(slab(L['z_near_mm'], L['z_far_mm'], ractive) for L in c['layers']) / X0['PVT']
    fo = c['wrapping']['thickness_mm']; ag = c['wrapping']['air_gap_each_side_mm']
    xf = 0
    for L in c['layers']:
        z0 = L['z_far_mm'] + ag
        xf = xf + slab(z0, z0 + fo, ractive)
    xf = xf / X0['Mylar']
    return xb, xp, xf

if __name__ == '__main__':
    G = json.load(open(SM.Path(__file__).parent / 'geometry_proposal.json'))
    S = SM.sample(1_500_000, 'toy')
    rows = []
    for name, mask in (('fwd', S['sel'] & (S['c1'] > .1) & (S['c2'] > .1)), ('any', S['sel'])):
        V, U, P = [], [], []
        for p, a, c in ((S['p1'], S['a1'], S['c1']), (S['p2'], S['a2'], S['c2'])):
            m = mask & (c > 0.0)
            V.append(S['v'][m]); U.append(p[m] / a[m, None]); P.append(a[m])
        V, U, P = np.concatenate(V), np.concatenate(U), np.concatenate(P)
        for c in G['concepts']:
            ract = c['layer_shape']['active_radius_mm']
            xb, xp, xf = concept_x(c, V, U, ract)
            xt = xb + xp + xf
            th = highland(xt, P) * 180 / np.pi
            cr = xt > 0
            rows.append(dict(sample=name, concept=c['name'], r_active=ract, x_back_mean=xb.mean() * 100, x_plastic_mean=xp.mean() * 100,
                             x_foil_mean=xf.mean() * 100, x_tot_mean=xt.mean() * 100, x_tot_med_crossing=np.median(xt[cr]) * 100, x_tot_p90=np.percentile(xt, 90) * 100,
                             frac_crossing=cr.mean() * 100,
                             frac_gt1pct=(xt > .01).mean() * 100, frac_gt3pct=(xt > .03).mean() * 100,
                             theta0_med_crossing_deg=np.median(th[cr]), theta0_p90_deg=np.percentile(th,90), n=len(xt)))
    with open(SM.OUT / 'material.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
