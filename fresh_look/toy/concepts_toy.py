#!/usr/bin/env python3
"""concepts_toy.py -- one toy for every detector concept of the fresh look (2026-12-04).

    python3 fresh_look/toy/concepts_toy.py            # -> fresh_look/out/concepts.csv (+ spectra)

A SCALING ESTIMATE, not a simulation.  It puts very different detector concepts for
7Li(p,e+e-)8Be on one footing with four numbers per concept:

  acc      fraction of X17 pairs accepted and reconstructed
  sig_m    resolution of the reconstructed pair mass (half of the central 68 % width)
  S/B      X17 over IPC inside the central 68 % of the X17 peak
  days     beam days of 24 h at 1 uA to 3 sigma at R(ATOMKI), statistics only,
           background shape known (sum of s^2/b over the bins of the observable)

What is in it
  * pairs: X17 (m = 16.8 at W = 18.15 MeV) and Born M1/E1 internal pairs with the generator
    kinematics of x17_facility_search/lnl/plastic_size.py (MX17_Full_Geant X17PrimaryGenerator),
    for the ground-state transition (W = 18.15) and for gamma_1 (W = 15.1, the 3 MeV state
    taken as sharp);
  * rates per uA: x17_facility_search/lnl/ESTIMATES.md section 1, ATOMKI conditions
    (Li2O 300 ug/cm2, 1.10 MeV): gamma_0 1.85e3 /s (47 % M1 resonance, 52 % E1 direct),
    gamma_1 3.85e3 /s, alpha_IPC 3.5e-3 (M1) and 4.4e-3 (E1), R(ATOMKI) = 5.8e-6;
  * a concept = an acceptance shape, an efficiency factor, a multiple-scattering angle per
    lepton, and a way to measure the lepton energies (none, calorimeter, magnetic field).

What is not in it: external pair conversion, cosmic rays, accidentals, trigger thresholds,
pattern recognition.  The efficiency factors of the MX17 rows are the Geant4 ones
(x17_facility_search/lnl/FEASIBILITY_SIM.md sections 3 and 9), so those rows are anchors.
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
X17FS = Path.home() / 'PycharmProjects' / 'x17_facility_search'
sys.path.insert(0, str(X17FS / 'lnl'))
import plastic_size as ps  # noqa: E402  (generators and the surveyed arm geometry)

ME = ps.ME
W0, W1, MX = 18.15, 15.10, 16.8

# --- rates per uA (ESTIMATES.md section 1) --------------------------------- #
G0_PER_S, G1_PER_S = 1.85e3, 3.85e3
F_M1 = 0.47 / 0.99                    # resonance share of gamma_0; the rest is direct E1
ALPHA = {'M1': 3.5e-3, 'E1': 4.4e-3}
R_ATOMKI = 5.8e-6
DAY = 86400.0
X17_PER_DAY = G0_PER_S * R_ATOMKI * DAY


def ipc_per_day(kind: str, line: int) -> float:
    g = G0_PER_S if line == 0 else G1_PER_S
    f = F_M1 if kind == 'M1' else 1 - F_M1
    return g * f * ALPHA[kind] * DAY


# --------------------------------------------------------------------------- #
# generators
# --------------------------------------------------------------------------- #
def gen_ipc_weighted(rng, n, kind, W, m_lo=1.5):
    """Born IPC with the pair mass drawn uniformly in [m_lo, W] and weighted.

    The weight is normalised so that sum(w)/n is the fraction of all pairs of this
    transition with M > m_lo.  Angular part and boost as plastic_size.gen_ipc.
    """
    x = np.linspace(math.log(2 * ME * (1 + 1e-9)), math.log(W * (1 - 1e-12)), 40000)
    M = np.exp(x)
    k = np.sqrt(np.maximum(0, W * W - M * M))
    b2 = np.maximum(0, 1 - 4 * ME * ME / (M * M))
    nT = k * k if kind == 'M1' else 2 * W * W + 0 * k
    nL = 0 * k if kind == 'M1' else M * M
    iT = 2 * M * M * (8 / 3 + (1 - b2) * 4 / 3)
    iL = 2 * M * M * (2 - b2 * 2 / 3)
    f = (nT * iT + nL * iL) / M ** 4 * k * np.sqrt(b2) * 2 * M * M      # per d ln M
    norm = np.trapezoid(f, x)
    Ms = rng.uniform(m_lo, W * (1 - 1e-9), n)
    wt = np.interp(np.log(Ms), x, f) / norm / Ms * (W - m_lo)            # pdf(M) * range
    ks = np.sqrt(W * W - Ms * Ms)
    bs2 = 1 - 4 * ME * ME / (Ms * Ms)
    gmax = np.maximum(ps._born(kind, ks, Ms, W, bs2, 0.0), ps._born(kind, ks, Ms, W, bs2, 1.0))
    cs = np.empty(n)
    todo = np.arange(n)
    while len(todo):
        c = rng.uniform(-1, 1, len(todo))
        ok = rng.uniform(0, 1, len(todo)) * gmax[todo] <= ps._born(kind, ks[todo], Ms[todo], W, bs2[todo], c)
        cs[todo[ok]] = c[ok]
        todo = todo[~ok]
    kd = ps.iso(rng, n)
    ref = np.where(np.abs(kd[:, 0:1]) < 0.9, [[1, 0, 0]], [[0, 1, 0]])
    e1 = np.cross(kd, ref)
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    e2 = np.cross(kd, e1)
    ph = rng.uniform(0, 2 * np.pi, n)
    sn = np.sqrt(1 - cs * cs)
    d = cs[:, None] * kd + sn[:, None] * (np.cos(ph)[:, None] * e1 + np.sin(ph)[:, None] * e2)
    Ee = Ms / 2
    pe = np.sqrt(np.maximum(0, Ee * Ee - ME * ME))
    b = (ks / W)[:, None] * kd
    E1, p1 = ps.boost(Ee, -pe[:, None] * d, b)
    E2, p2 = ps.boost(Ee, pe[:, None] * d, b)
    return E1 - ME, p1, E2 - ME, p2, wt, Ms


def gen_x17(rng, n):
    k1, p1, k2, p2 = ps.gen_x17(rng, n, m=MX, W=W0)
    return k1, p1, k2, p2, np.ones(n), np.full(n, MX)


# --------------------------------------------------------------------------- #
# concepts
# --------------------------------------------------------------------------- #
@dataclass
class Concept:
    key: str
    label: str
    family: str                 # 'ours', 'ours+', 'new', 'other'
    geom: str                   # 'arms4', 'arms2', 'arms4close', 'barrel'
    eff: float = 1.0            # efficiency on top of the geometry (trigger, cuts)
    th0_deg: float = 3.3        # plane-projected scattering angle per lepton at 8.6 MeV/c
    energy: str = 'none'        # 'none', 'calo', 'mag'
    res: tuple = ()             # calo: (a [sqrt(MeV)], b, tail fraction); mag: (sigma_p/p,)
    cmax: float = 0.85          # barrel: |cos(theta to the beam)| below this
    dist: float = 204.0         # arms: Micromegas window face from the beam axis [mm]
    pt_min: float = 0.0         # barrel in a solenoid: transverse momentum needed to reach the trigger layer [MeV/c]
    ke_min: float = 2.0         # MeV, both leptons
    same_arm: bool = False      # count pairs with both leptons in one arm
    note: str = ''
    anchor_days: float | None = None   # Geant4 days to 3 sigma, if a study exists
    out: dict = field(default_factory=dict)


# Scattering per lepton: Highland at 8.6 MeV/c gives 1.4 deg for 0.05 % X0, 2.1 deg for 0.1 %,
# 2.7 deg for 0.16 % (0.4 mm CFRP), 5.4 deg for 0.5 %.  3.3 deg reproduces the Geant4
# sigma68 = 4.6 deg of the opening angle of the MX17 arms (FEASIBILITY_SIM.md section 10).
# Efficiency factors of the MX17 rows (Geant4, FEASIBILITY_SIM.md sections 3 and 9, X17 m = 16.7):
#   both leptons in the Micromegas, different arms 38.8 %; pair-tag as built 3.3 %, big plastics 23.2 %;
#   a lepton that crosses a Micromegas also crosses the 20-bar SiPM wall in 83 % of the cases (0.69 per pair);
#   E_sum window 54 % / 83 %; Micromegas 15 deg + TOF 60 % / 67 %.
WALL2 = 0.83 ** 2
CONCEPTS = [
    # ---- what exists -------------------------------------------------------------------------
    Concept('mx2_asbuilt', 'Two arms, as built (slot 1 plan)', 'ours', 'arms2',
            eff=0.008 / 0.12, energy='calo', res=(0.60, 0.08, 0.5),
            note='0.8 % of X17 pairs after the small-plastic trigger, 12 % geometric (SAME_ARM.md section 7)',
            anchor_days=260.0),
    Concept('mx2_wall', 'Two arms, SiPM-wall trigger, angle only', 'ours', 'arms2',
            eff=WALL2 * 0.67, energy='none',
            note='the trigger leg is a SiPM bar alone (no small plastic behind it); no energy sum'),
    Concept('mx2_close', 'Two arms at 12 cm, SiPM-wall trigger, angle only', 'ours', 'arms2',
            eff=WALL2 * 0.67, energy='none', dist=120.0, th0_deg=3.3,
            note='as above with the arms moved in from 20.4 to 12 cm'),
    Concept('mx4_asbuilt', 'Four arms, as built', 'ours', 'arms4',
            eff=0.033 / 0.388 * 0.54 * 0.60, energy='calo', res=(0.60, 0.08, 0.5),
            note='pair-tag 3.3 %, E_sum window 54 %, MM 15 deg + TOF 60 %',
            anchor_days=17.0),
    Concept('mx4_wall', 'Four arms, SiPM-wall trigger, angle only', 'ours', 'arms4',
            eff=WALL2 * 0.67, energy='none',
            note='no purchase; needs C and D re-bulked'),
    # ---- what exists plus a purchase or a loan ------------------------------------------------
    Concept('mx4_big', 'Four arms + big plastics (slot 2 plan)', 'ours+', 'arms4',
            eff=0.232 / 0.388 * 0.83 * 0.67, energy='calo', res=(0.32, 0.04, 0.3),
            note='pair-tag 23.2 %, E_sum 83 %, MM 15 deg + TOF 67 %; plastic a = 0.32 sqrt(MeV)',
            anchor_days=1.0),
    Concept('mx4_crystal', 'Four arms + crystal walls on loan', 'ours+', 'arms4',
            eff=WALL2 * 0.83 * 0.67, energy='calo', res=(0.12, 0.02, 0.2),
            note='BGO or BaF2 blocks in the Micromegas shadow, 4 % at 8.5 MeV'),
    Concept('mx4_field', 'Four arms in a 0.1 T field (existing chambers)', 'ours+', 'arms4',
            eff=WALL2 * 0.67, energy='mag', res=(0.20,),
            note='momentum from vertex + hit + segment direction over a 3 cm drift gap: 18-66 % (est_field.csv)'),
    # ---- new detectors -------------------------------------------------------------------------
    Concept('deep_tpc_field', 'Deep-drift TPCs on our readout planes, 0.2-0.3 T', 'new', 'arms4',
            eff=0.80, th0_deg=3.0, energy='mag', res=(0.04,),
            note='new 20 cm field cages on the 40 x 36 cm Micromegas planes, DREAM kept; needs a magnet'),
    Concept('ball_tracker', 'Crystal ball + thin tracker, no field', 'new', 'barrel',
            eff=0.80, th0_deg=2.5, energy='calo', res=(0.12, 0.02, 0.2), cmax=0.85,
            note='BaF2 or BGO ball (n_TOF TAC, MEDEA class) around a small low-mass tracker'),
    Concept('tpc_field', 'Cylindrical He TPC in a 0.25 T solenoid', 'new', 'barrel',
            eff=0.80, th0_deg=1.5, energy='mag', res=(0.015,), cmax=0.8, pt_min=5.6,
            note='Melbourne class: target on the axis, 50 um Mylar wall, He-based gas, trigger layer at 15 cm '
                 '(a lepton needs p_T > 0.15 B R = 5.6 MeV/c to reach it)'),
    Concept('si_solenoid', 'Thin silicon barrel in a 0.3 T solenoid', 'new', 'barrel',
            eff=0.85, th0_deg=1.8, energy='mag', res=(0.025,), cmax=0.85, pt_min=4.5,
            note='Mu3e / ITS3 class: 0.05-0.1 % X0 per layer, outer layer at 10 cm; 2-3 % in momentum '
                 '(research/02 section 2.4)'),
    # ---- others, for scale -----------------------------------------------------------------------
    Concept('telescopes', 'Ring of six small telescopes (ATOMKI class)', 'other', 'ring',
            eff=0.8, th0_deg=3.0, energy='calo', res=(0.32, 0.04, 0.3),
            note='six 8 x 8 cm telescopes at 10 cm, perpendicular to the beam'),
]


# --------------------------------------------------------------------------- #
# detector response
# --------------------------------------------------------------------------- #
def arm_of(d, half_u, half_v, dist):
    """Index of the arm a direction enters (4 planar arms around the beam, which is y), or -1."""
    dw = d @ ps.W_HAT.T
    arm = np.argmax(dw, 1)
    w, u = ps.W_HAT[arm], ps.U_HAT[arm]
    cw = (d * w).sum(1)
    t = dist / np.where(cw > 1e-6, cw, 1e-6)
    P = t[:, None] * d
    ok = (cw > 1e-6) & (np.abs((P * u).sum(1)) < half_u) & (np.abs(P[:, 1]) < half_v)
    return np.where(ok, arm, -1)


def ring_of(d, n_tel=6, half=40.0, dist=100.0):
    """Index of the telescope hit: n_tel square faces at `dist`, normals perpendicular to the beam."""
    hit = np.full(len(d), -1)
    for i in range(n_tel):
        a = 2 * math.pi * i / n_tel
        w = np.array([math.cos(a), 0.0, math.sin(a)])
        u = np.array([-math.sin(a), 0.0, math.cos(a)])
        cw = d @ w
        t = dist / np.where(cw > 1e-6, cw, 1e-6)
        P = t[:, None] * d
        ok = (cw > 1e-6) & (np.abs(P @ u) < half) & (np.abs(P[:, 1]) < half)
        hit = np.where(ok, i, hit)
    return hit


def accept(c: Concept, k1, p1, k2, p2):
    d1 = p1 / np.linalg.norm(p1, axis=1, keepdims=True)
    d2 = p2 / np.linalg.norm(p2, axis=1, keepdims=True)
    ok = (k1 > c.ke_min) & (k2 > c.ke_min)
    if c.geom in ('arms4', 'arms2'):
        a1 = arm_of(d1, ps.MM_HU, ps.MM_HV, c.dist + ps.MM_DW)
        a2 = arm_of(d2, ps.MM_HU, ps.MM_HV, c.dist + ps.MM_DW)
        ok &= (a1 >= 0) & (a2 >= 0)
        if c.geom == 'arms2':
            ok &= (a1 < 2) & (a2 < 2)
        if not c.same_arm:
            ok &= a1 != a2
    elif c.geom == 'ring':
        a1, a2 = ring_of(d1), ring_of(d2)
        ok &= (a1 >= 0) & (a2 >= 0) & (a1 != a2)
    else:  # barrel around the beam (y)
        ok &= (np.abs(d1[:, 1]) < c.cmax) & (np.abs(d2[:, 1]) < c.cmax)
        if c.pt_min > 0:
            pt1 = np.hypot(p1[:, 0], p1[:, 2])
            pt2 = np.hypot(p2[:, 0], p2[:, 2])
            ok &= (pt1 > c.pt_min) & (pt2 > c.pt_min)
    return ok


def measure(c: Concept, rng, k1, p1, k2, p2):
    """Reconstructed opening angle [deg], pair mass [MeV] and energy sum [MeV]."""
    out = []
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
        E = k + ME
        if c.energy == 'calo':
            a_, b_, tail = c.res
            Em = k + rng.normal(0, 1, len(k)) * np.sqrt(a_ * a_ * k + (b_ * k) ** 2)
            lost = rng.uniform(0, 1, len(k)) < tail          # leakage, backscatter, dead layers
            Em = np.where(lost, Em * rng.uniform(0.5, 1.0, len(k)), Em) + ME
        elif c.energy == 'mag':
            Em = np.sqrt((pm * (1 + rng.normal(0, 1, len(k)) * c.res[0])) ** 2 + ME * ME)
        else:
            Em = np.full(len(k), np.nan)
        out.append((dm, Em, E))
    (d1, E1, _), (d2, E2, _) = out
    cos = np.clip((d1 * d2).sum(1), -1, 1)
    theta = np.degrees(np.arccos(cos))
    if c.energy == 'none':
        nan = np.full(len(theta), np.nan)
        return theta, {'con': nan, 'free': nan}, nan
    esum = E1 + E2
    # (a) the energy sum is known (W) once the transition is selected: use the measured
    #     energies only for the asymmetry y, m^2 = W^2 (1 - y^2)(1 - cos)/2
    y = (E1 - E2) / np.maximum(esum, 1e-6)
    m_con = W0 * np.sqrt(np.clip((1 - y * y) * (1 - cos) / 2, 0, None))
    # (b) the pair mass from the two measured four-vectors
    pp1 = np.sqrt(np.maximum(E1 * E1 - ME * ME, 0))
    pp2 = np.sqrt(np.maximum(E2 * E2 - ME * ME, 0))
    m_free = np.sqrt(np.clip(2 * ME * ME + 2 * (E1 * E2 - pp1 * pp2 * cos), 0, None))
    return theta, {'con': m_con, 'free': m_free}, esum


def _respond(c: Concept, samples, seed):
    """Accept and measure every sample once."""
    rng = np.random.default_rng(seed)
    obs = {}
    for name, (k1, p1, k2, p2, w, _m, per_day) in samples.items():
        ok = accept(c, k1, p1, k2, p2)
        th, m, es = measure(c, rng, k1[ok], p1[ok], k2[ok], p2[ok])
        obs[name] = dict(theta=th, m_con=m['con'], m_free=m['free'], esum=es,
                         w=w[ok] * per_day * c.eff / len(k1))
    return obs


def _score(c: Concept, obs, var, qlo):
    x = obs['X17']
    acc = x['w'].sum() / X17_PER_DAY
    if var == 'theta':
        lo, hi, nb = 60.0, 180.0, 120
        cut = {k: np.ones(len(v['theta']), bool) for k, v in obs.items()}
    else:
        lo, hi, nb = 8.0, 20.0, 240
        # energy-sum window: from the quantile qlo of the X17 energy sum to its 97 % quantile
        q = np.quantile(x['esum'], [qlo, 0.97])
        cut = {k: (v['esum'] > q[0]) & (v['esum'] < q[1]) for k, v in obs.items()}
    edges = np.linspace(lo, hi, nb + 1)
    hist = {k: np.histogram(v[var][cut[k]], edges, weights=v['w'][cut[k]])[0] for k, v in obs.items()}
    nmc = sum(np.histogram(v[var][cut[k]], edges)[0] for k, v in obs.items() if k != 'X17')
    s = hist['X17']
    b = sum(h for k, h in hist.items() if k != 'X17')
    good = nmc >= 25                      # bins with too few Monte Carlo pairs are not counted
    z2 = float(np.sum(s[good] ** 2 / b[good]))
    q16, q50, q84 = np.quantile(x[var][cut['X17']], [0.16, 0.5, 0.84])

    def inwin(v, k):
        sel = cut[k] & (v[var] > q16) & (v[var] < q84)
        return v['w'][sel].sum()
    s68 = inwin(x, 'X17')
    b68 = sum(inwin(v, k) for k, v in obs.items() if k != 'X17')
    out = dict(acc=acc, x17_per_day=float(s.sum()), ipc_per_day=float(b.sum()),
               obs=var, esum_qlo=qlo if var != 'theta' else np.nan,
               peak=q50, sig=(q84 - q16) / 2, s_over_b=s68 / b68 if b68 else np.nan,
               z_per_sqrt_day=math.sqrt(z2), days_3sigma=9 / z2 if z2 else np.inf)
    return out, edges, hist


def evaluate(c: Concept, samples, seed=1):
    """Fill c.out with acc, sig_m, S/B, days; return the spectra for the figures.

    With energies, the pair mass is computed both with the energy sum fixed to W (m_con) and
    from the four-vectors (m_free), and the lower edge of the energy-sum window is scanned.
    The choice with the largest significance is kept.
    """
    obs = _respond(c, samples, seed)
    if c.energy == 'none':
        trials = [('theta', 0.0)]
    else:
        trials = [(m, q) for m in ('m_con', 'm_free') for q in (0.05, 0.15, 0.30, 0.45)]
    best = max((_score(c, obs, var, q) for var, q in trials), key=lambda r: r[0]['z_per_sqrt_day'])
    c.out = best[0]
    return best[1], best[2]


def main():
    rng = np.random.default_rng(20261204)
    n = 3_000_000
    samples = {'X17': (*gen_x17(rng, 400_000), X17_PER_DAY)}
    for line, W in ((0, W0), (1, W1)):
        for kind in ('M1', 'E1'):
            samples[f'{kind}_g{line}'] = (*gen_ipc_weighted(rng, n, kind, W), ipc_per_day(kind, line))
    OUT.mkdir(exist_ok=True)
    rows, spectra = [], []
    for c in CONCEPTS:
        edges, hist = evaluate(c, samples)
        rows.append(dict(key=c.key, label=c.label, family=c.family, geom=c.geom, energy=c.energy,
                         th0_deg=c.th0_deg, eff=round(c.eff, 4), **c.out,
                         geant4_days=c.anchor_days, note=c.note))
        df = pd.DataFrame({'lo': edges[:-1], 'hi': edges[1:], **hist})
        df.insert(0, 'key', c.key)
        spectra.append(df)
    tab = pd.DataFrame(rows)
    # The toy has no external conversions, cosmic rays or thresholds.  Its days are therefore used
    # as ratios to the big-plastics row, whose Geant4 value (3D fit, calibrated) is 1.0 d.
    ref = float(tab.loc[tab.key == 'mx4_big', 'days_3sigma'].iloc[0])
    tab['days_rel_big'] = tab.days_3sigma / ref
    tab.to_csv(OUT / 'concepts.csv', index=False, float_format='%.4g')
    pd.concat(spectra).to_csv(OUT / 'concept_spectra.csv', index=False, float_format='%.5g')
    pd.set_option('display.width', 250)
    print(f'X17 into 4pi: {X17_PER_DAY:.0f} /day/uA; IPC gamma_0: '
          f'{ipc_per_day("M1", 0) + ipc_per_day("E1", 0):.3g} /day, gamma_1: '
          f'{ipc_per_day("M1", 1) + ipc_per_day("E1", 1):.3g} /day')
    print(tab[['key', 'acc', 'x17_per_day', 'ipc_per_day', 'obs', 'esum_qlo', 'peak', 'sig', 's_over_b',
               'days_3sigma', 'days_rel_big', 'geant4_days']].to_string(index=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
