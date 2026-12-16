#!/usr/bin/env python3
"""tracer3d.py -- a full 3D photon tracer for a scintillator disc with diffuse (Tyvek) wrapping and one SiPM window on the rim.
Used only to CHECK the light model against a published disc (arXiv:2005.02620: 3 cm diameter, 4 mm thick plastic disc, Tyvek wrap, one
Hamamatsu S12575-015P SiPM glued to the rim, Sr-90 beta source: 23-34 photoelectrons, Table 1) and to check light.py on a thin sheet.
Physics as in light.py: Fresnel/total internal reflection with n = 1.58, escaping light returns from the Tyvek with probability R_tyvek
(Lambertian, then refracted back into the plastic).  Run: python3 tracer3d.py"""
import numpy as np
from light import fresnel, N_PVT, N_EPOXY, Y_PH_MEV, ATT_MM
rng = np.random.default_rng(9)


def trace_disc(px, py, pz, R=15.0, h=2.0, r_tir=0.999, r_tyvek=0.93, win=(3.0, 3.0), n=20000, tyvek=True, att=ATT_MM, n_win=N_EPOXY):
    """detected probability (before PDE) for isotropic photons from (px, py, pz); SiPM window centred at angle 0 on the rim, width win[0] (y), height win[1] (z)"""
    u = rng.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]
    p = np.tile([px, py, pz], (n, 1)).astype(float)
    w = np.ones(n); det = 0.0
    alive = np.arange(n)
    for _ in range(3000):
        if len(alive) == 0: break
        pp, uu = p[alive], u[alive]
        a = (uu[:, :2]**2).sum(1); b = (pp[:, :2] * uu[:, :2]).sum(1); c = (pp[:, :2]**2).sum(1) - R * R
        with np.errstate(divide='ignore', invalid='ignore'):
            sc = (-b + np.sqrt(np.maximum(b * b - a * c, 0))) / a
            sz = np.where(uu[:, 2] > 0, (h - pp[:, 2]) / uu[:, 2], (-h - pp[:, 2]) / uu[:, 2])
        sc = np.where(a > 1e-12, sc, np.inf)
        s = np.minimum(sc, sz); on_side = sc < sz
        s = np.maximum(s, 1e-9)
        pn = pp + s[:, None] * uu
        wa = w[alive] * np.exp(-s / att)
        nrm = np.zeros_like(pn)
        nrm[on_side, :2] = pn[on_side, :2] / R
        nrm[~on_side, 2] = np.sign(uu[~on_side, 2])
        cosa = (uu * nrm).sum(1)
        # SiPM window
        win_hit = on_side & (pn[:, 0] > 0) & (np.abs(pn[:, 1]) < win[0] / 2) & (np.abs(pn[:, 2]) < win[1] / 2)
        if win_hit.any():
            tr = 1 - fresnel(cosa[win_hit], N_PVT, n_win)
            det += (wa[win_hit] * tr).sum(); wa[win_hit] *= (1 - tr)
        oth = ~win_hit
        rf = fresnel(cosa[oth], N_PVT, 1.0)
        tir = rf >= 1
        keep = np.where(tir, r_tir, rf)
        if tyvek:
            # escaping fraction returns diffusely: Lambertian in air, refracted into the plastic (weight (1-rf) * r_tyvek * (1-Fresnel back in))
            esc = (1 - rf) * (~tir)
            keep_diff = esc * r_tyvek * 0.9
        else:
            keep_diff = 0 * rf
        # split the photon: specular part continues with weight keep; diffuse part is approximated by re-emitting with probability weight (one photon per step: choose)
        wsp = wa[oth] * keep; wdf = wa[oth] * keep_diff
        # choose the branch with probability proportional to the weights, keep the total (importance-neutral)
        tot = wsp + wdf
        pick_diff = rng.uniform(size=len(tot)) * np.maximum(tot, 1e-30) < wdf
        newu = uu[oth] - 2 * cosa[oth][:, None] * nrm[oth]                     # specular
        if pick_diff.any():
            nd = -nrm[oth][pick_diff]                                            # inward normal
            sin_a = np.sqrt(rng.uniform(size=pick_diff.sum()))                  # Lambertian in air
            sin_p = sin_a / N_PVT; cos_p = np.sqrt(1 - sin_p**2)
            ph = rng.uniform(0, 2 * np.pi, pick_diff.sum())
            t1 = np.cross(nd, np.array([1.0, 0.31, 0.17])); t1 /= np.linalg.norm(t1, axis=1)[:, None]; t2 = np.cross(nd, t1)
            newu[pick_diff] = cos_p[:, None] * nd + sin_p[:, None] * (np.cos(ph)[:, None] * t1 + np.sin(ph)[:, None] * t2)
        p[alive[oth]] = pn[oth]; u[alive[oth]] = newu
        w[alive[oth]] = tot
        w[alive[win_hit]] = wa[win_hit]
        alive = alive[oth & (wa > 1e-3) if False else (oth)][tot > 1e-3]
    return det / n


if __name__ == '__main__':
    print('3D tracer, 30 mm x 4 mm disc, Tyvek, one 3x3 mm SiPM on the rim (arXiv:2005.02620)')
    import csv
    rows = []
    for coupling, nw in (('grease (n 1.5)', N_EPOXY), ('dry contact (air gap)', 1.0)):
        for rt in (0.995, 0.999):
            cs = []
            for lab, (x, y) in (('centre', (0, 0)), ('half radius far', (-7, 0)), ('half radius near', (7, 0)), ('edge far', (-13, 0)), ('edge side', (0, 13))):
                c = np.mean([trace_disc(x + rng.normal(0, .6), y + rng.normal(0, .6), z, r_tir=rt, n=5000, n_win=nw) for z in (-1.5, -0.5, 0.5, 1.5)])
                cs.append(c)
            cm = float(np.mean(cs))
            for edep in (0.4, 0.6, 0.9):
                for pde in (0.25, 0.35):
                    rows.append(dict(coupling=coupling, r_tir=rt, collection_mean=cm, collection_centre=cs[0], collection_min=min(cs), collection_max=max(cs), E_dep_MeV=edep, PDE=pde, pe=edep * Y_PH_MEV * cm * pde))
            print(f'  {coupling:24s} r_tir={rt}: collection mean {cm * 100:.2f} % (centre {cs[0] * 100:.2f}, range {min(cs) * 100:.2f}-{max(cs) * 100:.2f}) -> {0.6 * Y_PH_MEV * cm * 0.30:.0f} p.e. for 0.6 MeV, PDE 0.30')
    from pathlib import Path
    with open(Path(__file__).parent / 'out' / 'light_validation_disc.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
