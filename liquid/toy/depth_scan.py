#!/usr/bin/env python3
"""depth_scan.py -- how deep must the liquid be, and how much light does it need?  (2026-12-04)

    ~/PycharmProjects/nTof_x17/.venv/bin/python liquid/toy/depth_scan.py      -> liquid/out/depth_scan.csv  (~10 min)

SCALING ESTIMATE.  The fresh-look toy (fresh_look/toy/concepts_toy.py: X17 and internal pairs of the 18.15 and
15.1 MeV lines, the Micromegas cone of each arm, the pair mass from angle and energies, days to 3 sigma) with the
energy response replaced by a liquid layer of depth D behind each arm:

  * each lepton crosses the layer on a straight line at its angle to the arm normal (path D / cos);
  * it stops if its range is shorter than the path.  Range = CSDA range in water (ESTAR, per g/cm2; LAB has the
    same Z/A, 0.56) at the LAB density 0.86, times a detour factor drawn in [0.85, 1.0] (straggling, scattering);
    otherwise it leaves with the energy that matches the remaining range, and only the difference is deposited;
  * bremsstrahlung escapes: a fraction 0.0035 x T of its energy (the radiation yield of water) is lost;
  * dead layers and backscatter (Micromegas windows, SiPM wall, edges): 15 % of the leptons lose 0-50 % (the
    fresh-look "tail", kept lower here because the depth leakage is now explicit);
  * resolution: sigma = sqrt(a^2 E + (b E)^2) on the deposit, a = 1/sqrt(pe/MeV), b = 3 % (a cosmic-map
    correction of the light non-uniformity, with the Micromegas giving the position).

The days are relative to the reference row (10 pe/MeV, infinite depth): the toy has internal pairs only (no
cosmics, no external conversions), so only the ratios mean something.  Geometries: 'arms4' (slot 2) and 'arms2'
(slot 1, two opposite arms).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
sys.path.insert(0, str(HERE.parents[1] / 'fresh_look' / 'toy'))
import concepts_toy as ct  # noqa: E402

ps = ct.ps
RHO = 0.86
# ESTAR CSDA range of electrons in water [g/cm2] (from memory of the NIST table; LAB has the same Z/A)
T_TAB = np.array([0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.5, 15.0, 17.5, 20.0])
R_TAB = np.array([0.0, 0.174, 0.437, 0.979, 1.514, 2.037, 2.550, 3.052, 4.030, 4.975, 6.121, 7.219, 8.282, 9.320])
DEPTH = {'D_cm': np.inf}
DEAD_TAIL = 0.15
B_CONST = 0.03


def range_cm(T):
    return np.interp(T, T_TAB, R_TAB) / RHO


def t_of_range(R_cm):
    return np.interp(R_cm * RHO, R_TAB, T_TAB)


def deposit(rng, k, cosw, D_cm):
    """Energy deposited by leptons of kinetic energy k entering a layer of depth D_cm at cos(angle) cosw."""
    k = np.asarray(k, float)
    f = rng.uniform(0.85, 1.0, len(k))
    Reff = range_cm(k) * f
    path = D_cm / np.clip(cosw, 0.2, 1.0)
    rem = np.clip(Reff - path, 0, None)
    escaping = rem > 0
    e = np.where(escaping, k - t_of_range(rem / f), k)
    e = np.clip(e, 0, k)
    e *= 1 - 0.0035 * e
    return e, escaping


def measure_liquid(c, rng, k1, p1, k2, p2):
    """As ct.measure, with the liquid-depth deposit in place of the generic calorimeter."""
    out = []
    a_, b_, _tail = c.res
    for k, p in ((k1, p1), (k2, p2)):
        pm = np.linalg.norm(p, axis=1)
        d = p / pm[:, None]
        th0 = np.radians(c.th0_deg) * 8.6 / np.maximum(pm, 0.5)
        ref = np.where(np.abs(d[:, 0:1]) < 0.9, [[1, 0, 0]], [[0, 1, 0]])
        e1 = np.cross(d, ref)
        e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
        e2 = np.cross(d, e1)
        a, b = rng.normal(0, 1, (2, len(d))) * th0
        dm = d + a[:, None] * e1 + b[:, None] * e2
        dm /= np.linalg.norm(dm, axis=1, keepdims=True)
        cosw = (d @ ps.W_HAT.T).max(1)
        dep, _ = deposit(rng, k, cosw, DEPTH['D_cm'])
        lost = rng.uniform(0, 1, len(k)) < DEAD_TAIL
        dep = np.where(lost, dep * rng.uniform(0.5, 1.0, len(k)), dep)
        Em = dep + rng.normal(0, 1, len(k)) * np.sqrt(a_ * a_ * np.maximum(dep, 0) + (b_ * dep) ** 2) + ct.ME
        out.append((dm, Em, k + ct.ME))
    (d1, E1, _), (d2, E2, _) = out
    cos = np.clip((d1 * d2).sum(1), -1, 1)
    theta = np.degrees(np.arccos(cos))
    esum = E1 + E2
    y = (E1 - E2) / np.maximum(esum, 1e-6)
    m_con = ct.W0 * np.sqrt(np.clip((1 - y * y) * (1 - cos) / 2, 0, None))
    pp1 = np.sqrt(np.maximum(E1 * E1 - ct.ME ** 2, 0))
    pp2 = np.sqrt(np.maximum(E2 * E2 - ct.ME ** 2, 0))
    m_free = np.sqrt(np.clip(2 * ct.ME ** 2 + 2 * (E1 * E2 - pp1 * pp2 * cos), 0, None))
    return theta, {'con': m_con, 'free': m_free}, esum


def containment_table(rng):
    """Mean deposited fraction and fraction of X17 leptons that leave the layer, per depth (four arms)."""
    k1, p1, k2, p2, _, _ = ct.gen_x17(rng, 200_000)
    c = ct.Concept('t', '', 'ours+', 'arms4')
    ok = ct.accept(c, k1, p1, k2, p2)
    k = np.concatenate([k1[ok], k2[ok]])
    p = np.concatenate([p1[ok], p2[ok]])
    cosw = ((p / np.linalg.norm(p, axis=1, keepdims=True)) @ ps.W_HAT.T).max(1)
    rows = []
    for D in (1, 2, 3, 4, 5, 6, 8, 10, 12, 15):
        e, esc = deposit(rng, k, cosw, D)
        rows.append(dict(D_cm=D, mean_frac=float(e.sum() / k.sum()), frac_escaping=float(esc.mean()),
                         frac_below_80pct=float((e < 0.8 * k).mean()), median_dep_MeV=float(np.median(e)),
                         median_T_MeV=float(np.median(k)), median_cos=float(np.median(cosw))))
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261204)
    cont = containment_table(rng)
    cont.to_csv(OUT / 'containment.csv', index=False, float_format='%.4g')
    print(cont.to_string(), flush=True)

    ct.measure = measure_liquid
    n = 2_000_000
    samples = {'X17': (*ct.gen_x17(rng, 300_000), ct.X17_PER_DAY)}
    for line, W in ((0, ct.W0), (1, ct.W1)):
        for kind in ('M1', 'E1'):
            samples[f'{kind}_g{line}'] = (*ct.gen_ipc_weighted(rng, n, kind, W), ct.ipc_per_day(kind, line))
    eff = 0.232 / 0.388 * 0.83 * 0.67
    rows = []
    for geom in ('arms4', 'arms2'):
        for pe in (1, 3, 5, 10, 20, 40):
            for D in (2, 3, 4, 5, 6, 8, 10, 1000):
                DEPTH['D_cm'] = D
                c = ct.Concept(f'{geom}_pe{pe}_D{D}', '', 'ours+', geom, eff=eff, energy='calo',
                               res=(1 / np.sqrt(pe), B_CONST, 0.0))
                ct.evaluate(c, samples)
                rows.append(dict(geom=geom, pe_per_MeV=pe, D_cm=D if D < 1000 else np.inf, **c.out))
                print(geom, pe, D, round(c.out['sig'], 3), round(c.out['days_3sigma'], 3), flush=True)
    tab = pd.DataFrame(rows)
    for geom in ('arms4', 'arms2'):
        m = tab.geom == geom
        ref = float(tab[m & (tab.pe_per_MeV == 10) & np.isinf(tab.D_cm)].days_3sigma.iloc[0])
        tab.loc[m, 'days_rel'] = tab[m].days_3sigma / ref
    tab.to_csv(OUT / 'depth_scan.csv', index=False, float_format='%.4g')


if __name__ == '__main__':
    main()
