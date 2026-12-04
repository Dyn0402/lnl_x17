#!/usr/bin/env python3
"""optics_liquid.py -- light collection in a liquid scintillator cell: why the n_TOF cells gave so little light,
and what the 70 L of JUNO liquid gives in a better vessel.  (2026-12-04)

    python3 liquid/toy/optics_liquid.py            # -> liquid/out/optics_*.csv   (~3 min)
    python3 liquid/toy/optics_liquid.py --quick

SCALING ESTIMATE.  A photon ray-trace in a box, the same method as x17_facility_search/trigger_scint/optics_toy.py
(which models the plastic plates), extended with the wall types a liquid cell can have.

THE LIQUID.  JUNO liquid scintillator: LAB + 2.5 g/L PPO + 3 mg/L bis-MSB (JUNO, arXiv:2104.02565).
  n = 1.48 (LAB, ~430 nm), emission ~430 nm (bis-MSB), fast decay ~5 ns (LAB + PPO), rise ~1 ns.
  Light yield: we take 9 000 photons/MeV (from memory of LAB + 2-3 g/L PPO, about 0.9 of EJ-200; LAB + 0.5 g/L PPO
  is ~6 900, arXiv:2205.15046).  Not bubbled with nitrogen: about -11 % (oxygen quenching, arXiv:0904.1329).
  Bulk attenuation > 20 m at 430 nm for JUNO-grade LAB; we take 10 m (handled, stored liquid) and scan 2 m.

THE WALLS.  Each face of the box is one of
  metal  an opaque specular wall in contact with the liquid, reflectivity R per bounce (the n_TOF can: CFRP with a
         40 um Al liner, MX17_Full_Geant SimConfig.hh).  No total internal reflection is possible: every bounce costs 1-R.
  white  an opaque diffuse (Lambertian) wall in contact with the liquid, reflectivity R (PTFE, a white paint).
  tir    a clear acrylic wall (n 1.49, index-matched to LAB, so the liquid-acrylic boundary is invisible) with a
         polished outer face and an air gap: total internal reflection beyond the critical angle (42.5 deg), r_tir
         per bounce for the surface quality; inside the escape cone the photon leaves into a diffuse wrap
         (Tyvek / white paper, R_wrap) that sends it back, refracted into the escape cone.  This is how a plastic
         bar keeps its light.  Acrylic holds LAB: the JUNO vessel is an acrylic sphere.
THE READOUT.  'port': a PMT photocathode disk on a face (liquid or acrylic window against the glass: no TIR, every
  photon that reaches the disk enters); the rest of that face keeps its wall type.  'guide': a light guide over a
  whole end face, which passes min(1, A_pmt / A_end) x T_guide of what enters it (Liouville).  The n_TOF funnel is a
  'guide' with metal walls: T_guide = 0.6 (assumed, a few metal bounces; scanned).
  PMT: QE 25 %, collection 0.9; photocathode diameters 1.5" 32 mm, 2" 46 mm, 3" 70 mm.

CALIBRATION.  The raw toy is far too optimistic in absolute terms for the n_TOF hardware.  Two anchors from the n_TOF
data agree within x1.8 (K_DATA below): the plastic bar (~10 pe/MeV, FEASIBILITY_SIM.md section 14) and the fit of the
liquid cells' cosmic efficiency profile (fit_ntof_cell.py, ~1 pe/MeV).  Every pe/MeV printed here includes K_DATA, so
it is on the scale of the n_TOF detectors as they were built and run.  Comparisons between designs do not depend on it.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
C_MM_NS = 299.792458
QE = 0.25
PMTS = {'1.5"': (32.0, 0.90, 0.30), '2"': (46.0, 0.90, 0.15), '3"': (70.0, 0.85, 0.30)}
LAB = dict(n=1.48, ly=9000.0, att_mm=10_000.0, tau_r=1.0, tau_d=5.0)
PVT = dict(n=1.58, ly=10_000.0, att_mm=2500.0, tau_r=0.9, tau_d=2.1)
BAR_MEASURED_PE = 10.0      # pe/MeV of the 20 x 30 x 2 cm n_TOF bars, FEASIBILITY_SIM.md section 14


def lambert(normal_axis, sign, m, rng):
    """m unit vectors, cosine-weighted about the inward normal (axis, sign = +1 for the -face)."""
    ct = np.sqrt(rng.random(m))
    st = np.sqrt(1 - ct * ct)
    ph = rng.random(m) * 2 * np.pi
    a, b = np.cos(ph) * st, np.sin(ph) * st
    d = np.empty((m, 3))
    o = [(normal_axis + 1) % 3, (normal_axis + 2) % 3]
    d[:, normal_axis] = sign * ct
    d[:, o[0]] = a
    d[:, o[1]] = b
    return d


def trace(dims, src, n_ph, walls, readouts, med, rng, max_bounce=600):
    """Photons from src in the box [0,W]x[0,L]x[0,T] (mm).
    walls: 6 entries (faces -x,+x,-y,+y,-z,+z), each ('metal', R) | ('white', R) | ('tir', r_tir, R_wrap).
    readouts: list of (face, test(P)->bool).  Returns per readout the arrival times (ns)."""
    W, L, T = dims
    lo, hi = np.zeros(3), np.array([W, L, T], float)
    u = rng.normal(size=(n_ph, 3))
    d = u / np.linalg.norm(u, axis=1)[:, None]
    p = np.repeat(np.asarray(src, float)[None, :], n_ph, 0)
    path = np.zeros(n_ph)
    alive = np.ones(n_ph, bool)
    hits = [[] for _ in readouts]
    n = med['n']
    cos_c = np.sqrt(1 - 1 / n ** 2)               # TIR when |cos| < cos_c
    for _ in range(max_bounce):
        idx = np.flatnonzero(alive)
        if not len(idx):
            break
        P, D = p[idx], d[idx]
        with np.errstate(divide='ignore', invalid='ignore'):
            tl = np.where(D < 0, (lo - P) / D, np.inf)
            th = np.where(D > 0, (hi - P) / D, np.inf)
        t2 = np.concatenate([tl, th], 1)
        f6 = np.argmin(t2, 1)
        s = t2[np.arange(len(idx)), f6]
        axis = f6 % 3
        face = 2 * axis + (f6 >= 3)
        P = P + s[:, None] * D
        path[idx] += s
        done = rng.random(len(idx)) >= np.exp(-s / med['att_mm'])
        cosi = np.abs(D[np.arange(len(idx)), axis])
        for k, (rf, test) in enumerate(readouts):
            m = (face == rf) & ~done
            if m.any():
                ins = np.zeros(len(idx), bool)
                ins[m] = test(P[m])
                hits[k].append(path[idx][ins] * n / C_MM_NS)
                done |= ins
        newD = D.copy()
        newD[np.arange(len(idx)), axis] *= -1     # specular by default
        r = rng.random(len(idx))
        for f in range(6):
            m = (face == f) & ~done
            if not m.any():
                continue
            w = walls[f]
            ax, sgn = f // 2, (+1 if f % 2 == 0 else -1)     # inward normal sign
            mi = np.flatnonzero(m)
            if w[0] == 'metal':
                done[mi[r[mi] >= w[1]]] = True
            elif w[0] == 'white':
                ok = mi[r[mi] < w[1]]
                done[mi[r[mi] >= w[1]]] = True
                newD[ok] = lambert(ax, sgn, len(ok), rng)
            else:  # tir
                inside = cosi[mi] < cos_c
                t_ok = mi[inside & (r[mi] < w[1])]
                t_lost = mi[inside & (r[mi] >= w[1])]
                esc = mi[~inside]
                done[t_lost] = True
                back = esc[rng.random(len(esc)) < w[2]]
                done[np.setdiff1d(esc, back)] = True
                # diffuse return from the wrap, refracted into the liquid: sin(theta_liq) = sin(theta_air) / n
                da = lambert(ax, sgn, len(back), rng)
                da[:, [i for i in range(3) if i != ax]] /= n
                da[:, ax] = sgn * np.sqrt(1 - (da[:, [i for i in range(3) if i != ax]] ** 2).sum(1))
                newD[back] = da
                _ = t_ok
        p[idx], d[idx] = P, newD
        alive[idx[done]] = False
    return [(np.concatenate(h) if h else np.zeros(0)) for h in hits]


# --------------------------------------------------------------------------- #
# cells
# --------------------------------------------------------------------------- #
def disk(face, centre2, dpc):
    """Test function: points on `face` within a disk of diameter dpc centred at centre2 (the other two coords)."""
    ax = face // 2
    o = [i for i in range(3) if i != ax]

    def test(P):
        return (P[:, o[0]] - centre2[0]) ** 2 + (P[:, o[1]] - centre2[1]) ** 2 < (dpc / 2) ** 2
    return test


def whole(_face):
    return lambda P: np.ones(len(P), bool)


def cell(kind, W, L, T, pmt='2"', ends=2, wall=None, t_guide=0.85, back=0):
    """A cell description: dims (mm), walls, readouts [(face, test, factor, pmt)].
    kind: 'guide' (light guide on the +y end, and -y if ends == 2) or 'port' (a PMT disk centred on each end face)
    or 'back' (`back` PMT disks on the +z face, spread along y)."""
    dpc = PMTS[pmt][0]
    walls = [wall] * 6
    rd = []
    if kind == 'guide':
        f = min(1.0, np.pi * dpc ** 2 / 4 / (W * T)) * t_guide
        for face in [3, 2][:ends]:
            rd.append((face, whole(face), f, pmt))
    elif kind == 'port':
        for face in [3, 2][:ends]:
            rd.append((face, disk(face, (W / 2, T / 2), dpc), 0.95, pmt))
    elif kind == 'back':
        for y0 in (np.arange(back) + 0.5) * L / back:
            rd.append((5, disk(5, (W / 2, y0), dpc), 0.95, pmt))
    return dict(dims=(W, L, T), walls=walls, rd=rd)


def evaluate(c, med, rng, n_ph=3000, grid=(4, 5), zf=(0.15, 0.5, 0.85), along_only=False):
    """pe/MeV over a grid of track positions (each track = emission at the depths zf), and per-position values."""
    W, L, T = c['dims']
    xs = (np.arange(grid[0]) + 0.5) * W / grid[0]
    ys = (np.arange(grid[1]) + 0.5) * L / grid[1]
    if along_only:
        xs = np.array([W / 2])
    rows = []
    for x in xs:
        for y in ys:
            tot, times, effs = 0.0, [], []
            acc = [np.zeros(0) for _ in c['rd']]
            for z in zf:
                h = trace(c['dims'], (x, y, T * z), n_ph, c['walls'], [(f, t) for f, t, _, _ in c['rd']], med, rng)
                acc = [np.concatenate([a, b]) for a, b in zip(acc, h)]
            for (face, test, fac, pmt), hh in zip(c['rd'], acc):
                e = len(hh) / (n_ph * len(zf)) * fac * QE * PMTS[pmt][1]
                effs.append(e)
                times.append(hh)
            pe = sum(effs) * med['ly']
            rows.append(dict(x=x, y=y, pe=pe, effs=effs, times=times))
    return rows


def time_sigma(row, rd, med, E, rng, n_trial=300):
    """sigma of the mean (over PMTs) time of the k-th photoelectron (k = 5 % of Npe) at deposit E [MeV]."""
    ts = []
    for _ in range(n_trial):
        tt = []
        for e, r, (_, _, _, pmt) in zip(row['effs'], row['times'], rd):
            npe = rng.poisson(e * med['ly'] * E)
            if npe < 1 or not len(r):
                continue
            t = (rng.choice(r, npe) + rng.exponential(med['tau_d'], npe) + rng.exponential(med['tau_r'], npe)
                 + rng.normal(0, PMTS[pmt][2], npe))
            k = max(1, int(round(0.05 * npe)))
            tt.append(np.partition(t, k - 1)[k - 1] + rng.normal(0, 0.03))
        if tt:
            ts.append(np.mean(tt))
    return float(np.std(ts)) if len(ts) > 20 else np.nan


def summarise(name, c, med, rng, n_ph, note='', **extra):
    rows = evaluate(c, med, rng, n_ph=n_ph)
    pe = np.array([r['pe'] for r in rows])
    mid = rows[len(rows) // 2]
    out = dict(design=name, W_cm=c['dims'][0] / 10, L_cm=c['dims'][1] / 10, T_cm=c['dims'][2] / 10,
               litres=round(np.prod(c['dims']) / 1e6, 2), n_pmt=len(c['rd']),
               pe_per_MeV=float(pe.mean()), rms=float(pe.std() / pe.mean()), min_over_max=float(pe.min() / pe.max()),
               sigma_t_5MeV_ns=time_sigma(mid, c['rd'], med, 5.0, rng), note=note, **extra)
    return out


# --------------------------------------------------------------------------- #
# The toy's absolute scale, from the n_TOF data (raw toy pe/MeV x K = measured):
#   plastic bar 20 x 30 x 2, one 2" PMT: 10 pe/MeV measured (an upper bound on a from the MIP width), toy 322 -> 0.031
#   liquid cells A, D: 1.04 and 0.64 pe/MeV at the centre (fit_ntof_cell.py), toy 18.8 -> 0.055 and 0.034
# K = 0.04 is their geometric mean.  It carries everything the toy leaves out (PMT quantum efficiency and gain
# as operated, optical coupling, wrapping, ageing).  A well-built detector can beat it: a bench test decides.
K_DATA = 0.04


def builds():
    """(name, cell, group, extra).  Faces of 55 x 55 cm per arm: the Micromegas cone right behind the SiPM wall
    (R ~ 35 cm, slot1_feasibility/LIQUID_CELLS.md section 3)."""
    acr = ('tir', 0.98, 0.9)
    B = []
    # --- 1. the n_TOF cell, one change at a time
    B += [('n_TOF cell as built (Al liner R 0.86, funnel to 1.5")', cell('guide', 446, 446, 20, '1.5"', 1, ('metal', 0.86), 0.6), 'ntof', {}),
          ('  Al liner R 0.80', cell('guide', 446, 446, 20, '1.5"', 1, ('metal', 0.80), 0.6), 'ntof', {}),
          ('  Al liner R 0.92', cell('guide', 446, 446, 20, '1.5"', 1, ('metal', 0.92), 0.6), 'ntof', {}),
          ('  liquid attenuation 2 m instead of 10 m', cell('guide', 446, 446, 20, '1.5"', 1, ('metal', 0.86), 0.6), 'ntof', {'att': 2000.0}),
          ('step 1: 2" PMT on a fishtail guide (T 0.85)', cell('guide', 446, 446, 20, '2"', 1, ('metal', 0.86), 0.85), 'steps', {}),
          ('step 1b: white liner R 0.95 instead of Al', cell('guide', 446, 446, 20, '1.5"', 1, ('white', 0.95), 0.6), 'steps', {}),
          ('step 2: clear acrylic walls (TIR) instead of Al', cell('guide', 446, 446, 20, '1.5"', 1, acr, 0.6), 'steps', {}),
          ('step 3: acrylic + 2" fishtail', cell('guide', 450, 450, 20, '2"', 1, acr, 0.85), 'steps', {}),
          ('step 4: acrylic + 2" fishtail at both ends', cell('guide', 450, 450, 20, '2"', 2, acr, 0.85), 'steps', {})]
    # --- 2. builds on a 55 x 55 cm face (per arm); per-bar values, a lepton is in one bar
    B += [('thin: 55x55x2 acrylic, 2" both ends', cell('guide', 550, 550, 20, '2"', 2, acr), 'build', dict(T=2, bars=1, pmt_arm=2)),
          ('thin: 55x55x2 as 2 bars 27.5x55x2, 2" both ends', cell('guide', 275, 550, 20, '2"', 2, acr), 'build', dict(T=2, bars=2, pmt_arm=4)),
          ('55x55x4 acrylic, 3" both ends', cell('guide', 550, 550, 40, '3"', 2, acr), 'build', dict(T=4, bars=1, pmt_arm=2)),
          ('55x55x8 white can, 4 x 3" on the back', cell('back', 550, 550, 80, '3"', wall=('white', 0.95), back=4), 'build', dict(T=8, bars=1, pmt_arm=4)),
          ('55x55x8 white can, 9 x 3" on the back', cell('back', 550, 550, 80, '3"', wall=('white', 0.95), back=9), 'build', dict(T=8, bars=1, pmt_arm=9)),
          ('55x55x8 as 2 bars 27.5x55x8, 3" on each end window', cell('port', 275, 550, 80, '3"', 2, acr), 'build', dict(T=8, bars=2, pmt_arm=4)),
          ('55x55x8 as 2 bars, 2" (the plastics\' PMTs) on each end', cell('port', 275, 550, 80, '2"', 2, acr), 'build', dict(T=8, bars=2, pmt_arm=4)),
          ('55x55x8 as 3 bars 18.3x55x8, 3" on each end window', cell('port', 183, 550, 80, '3"', 2, acr), 'build', dict(T=8, bars=3, pmt_arm=6)),
          ('55x55x8 as 4 bars 13.75x55x8, 3" on each end window', cell('port', 137, 550, 80, '3"', 2, acr), 'build', dict(T=8, bars=4, pmt_arm=8)),
          ('55x55x8 as 4 bars, 3" via fishtail guides', cell('guide', 137, 550, 80, '3"', 2, acr), 'build', dict(T=8, bars=4, pmt_arm=8)),
          ('55x55x8 as 4 bars, DIY acrylic (r_tir 0.95), 3" ports', cell('port', 137, 550, 80, '3"', 2, ('tir', 0.95, 0.9)), 'build', dict(T=8, bars=4, pmt_arm=8)),
          ('55x55x6 as 4 bars 13.75x55x6, 3" on each end window', cell('port', 137, 550, 60, '3"', 2, acr), 'build', dict(T=6, bars=4, pmt_arm=8)),
          ('55x55x5 as 3 bars 18.3x55x5, 3" on each end window', cell('port', 183, 550, 50, '3"', 2, acr), 'build', dict(T=5, bars=3, pmt_arm=6)),
          ('55x55x5 as 3 bars, 2" on each end window', cell('port', 183, 550, 50, '2"', 2, acr), 'build', dict(T=5, bars=3, pmt_arm=6))]
    return B


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--quick', action='store_true')
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261204)
    n_ph = 800 if a.quick else 2500
    rows = []
    lab = {**LAB, 'ly': LAB['ly'] * K_DATA}
    pvt = {**PVT, 'ly': PVT['ly'] * K_DATA}

    bar = cell('guide', 200, 300, 20, '2"', ends=1, wall=('tir', 0.98, 0.85))
    r = summarise('plastic bar 20x30x2, 1 x 2" (n_TOF)', bar, pvt, rng, n_ph, group='calib',
                  note='measured: ~10 pe/MeV (upper bound on a)')
    rows.append(r)
    print(f"plastic bar: {r['pe_per_MeV']:.1f} pe/MeV at K = {K_DATA} (bar alone gives K = {10 / (r['pe_per_MeV'] / K_DATA):.3f})")
    for name, c, group, extra in builds():
        med = {**lab, 'att_mm': extra.pop('att')} if 'att' in extra else lab
        r = summarise(name, c, med, rng, n_ph, group=group, **extra)
        rows.append(r)
        print(f"{name:58s} {r['pe_per_MeV']:6.1f} pe/MeV  rms {r['rms']:.2f}  min/max {r['min_over_max']:.2f}  "
              f"sig_t(5 MeV) {r['sigma_t_5MeV_ns']*1e3:5.0f} ps  {r['litres']} L", flush=True)
    df = pd.DataFrame(rows)
    df['K'] = K_DATA
    df.to_csv(OUT / 'optics_liquid.csv', index=False, float_format='%.4g')

    # --- profile along the axis to the PMT, n_TOF cell (the shape is used by fit_ntof_cell.py)
    prof = []
    for wall in (('metal', 0.86), ('white', 0.95), ('tir', 0.98, 0.9)):
        c = cell('guide', 446, 446, 20, '1.5"', 1, wall, t_guide=0.6)
        for rr in evaluate(c, lab, rng, n_ph=n_ph, grid=(1, 9), along_only=True):
            prof.append(dict(wall=wall[0], dist_from_pmt_end_mm=446 - rr['y'], pe_per_MeV=rr['pe']))
    pd.DataFrame(prof).to_csv(OUT / 'optics_ntof_profile.csv', index=False, float_format='%.4g')


if __name__ == '__main__':
    main()
