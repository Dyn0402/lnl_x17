#!/usr/bin/env python3
"""layers_an.py: the X17 lifetime from thin scintillator layers behind a flat Li target (run TAU3, Geant4).

lnl_x17 lifetime/layers, agent A, 16 Dec 2026.  Reads the combined TAU3 pair tables
($WORK_DATA/x17_facility_search/sel_tau3/<geom>/TAU3_<sample>_sel.npz, combine_tau3.sh on lxplus) and builds, per
geometry, number of layers N and threshold:
  - the rate of selected X17 and background pairs per live day in each decay interval (first layer with a hit),
  - the background split by source (prompt IPC, prompt EPC, conversions per volume, cosmics),
  - sigma(tau) for 15 live days with the X17 rate free, with dead and inefficient layers.

Selection (the reference fit of liquid/CELL_DESIGN.md §11, pvt5n): response 'LNL calibrated' (big plastics), level
'MM 15° + TOF', E_sum 9-16 MeV, and the signal window of shapes_nd (theta 125-160 deg, |y| < 0.6).  Forward: both
reconstructed lepton directions (Micromegas centroid about the target centre, lnl_merge c_all) have cos(theta_beam) >
COS_MIN.  Normalisation as shapes_nd.collect / lnl_nd.collect, per LIVE day (no DAQ live fraction), I = 1 uA, Li film
LI_UG ug/cm2 (587 = 11 um).

Run:  python layers_an.py [--geoms G0,S200] [--cos-min 0.17]  -> out/layers_*.csv
"""
from __future__ import annotations

import argparse
import contextlib
import functools
import io
import os
import sys
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
os.environ.setdefault('WORK_DATA', '/media/ucla/work')
sys.path.insert(0, str(REPO / 'liquid' / 'sim'))
with contextlib.redirect_stdout(io.StringIO()):
    import cell_nd as CN      # noqa: E402  (two_arm_nd, shapes_nd, lnl_geant, lnl_calo, lnl_syst)
T, SN = CN.T, CN.SN
G, C, S = T.G, T.C, SN.S

SEL = Path(os.environ.get('TAU3_SEL', Path(os.environ['WORK_DATA']) / 'x17_facility_search' / 'sel_tau3'))
OUT = HERE / 'out'
LI_UG = float(os.environ.get('LI_UG', '587'))
RESP, HW, LEVEL = 'LNL calibrated', 'big plastics', 'MM 15° + TOF'
ECUT = (9.0, 16.0)
TH_WIN, Y_WIN = SN.SIG_WIN['th'], SN.SIG_WIN['y']
COS_MIN = 0.17
DAYS = 15.0                   # live days for sigma(tau)
TAU0 = 4.9                    # ps, the sample that is reweighted (baseline, arXiv:2612.11335)
TAUS = (0.0, 2.0, 4.9, 10.0)
M_X17 = 16.8
C_MM_PS = 0.299792458         # mm per ps
#: geometry -> (number of layers, thickness um) as simulated (submit_tau3.sh)
GEOMS = {'G0': (0, 0), 'S100': (4, 100), 'S200': (4, 200), 'S500': (4, 500), 'S250n3': (3, 250), 'Sgrad': (4, 0)}
IPC = ('M1_18.15', 'E1_18.15', 'M1_15.1', 'E1_15.1')
LINES = (18.15, 17.64, 15.1, 14.6)
#: LayerTree volume codes (SteppingAction.cc VolCode)
VOL = {0: 'other', 1: 'film', 2: 'backing', 3: 'layer', 4: 'wrap', 5: 'endcap', 6: 'wall', 7: 'holder', 8: 'frame',
       9: 'vacuum', 10: 'end air', 11: 'flange', 12: 'dump', 13: 'world'}

# --------------------------------------------------------------------------------------------------------------------
# normalisation (shapes_nd.collect / lnl_nd.collect, per live day)
# --------------------------------------------------------------------------------------------------------------------
def norms(li_ug=LI_UG):
    y = SN.yields('dome300', 1100.0, 'film', li_ug)
    ng0 = y['Y_g0'] * 1e-6 / S.LR.E_CHARGE * 86400           # gamma0 per live day at 1 uA
    a = S.ALPHA
    f17, fr, fd, fg = y['frac_17_64'], y['frac_18_15_res'], y['frac_direct'], y['frac_g1_direct']
    g1r = y['Y_g1'] / y['Y_g0']
    ipc = {   # table -> list of (coefficient, anisotropy (a1, a2) or None); the 17.64 / 14.6 terms reuse the tables
        'M1_18.15': [(fr * a[(18.15, 'M1')], S.ANISO['M1_18.15']), (f17 * a[(17.64, 'M1')], S.ANISO['M1_17.64'])],
        'E1_18.15': [(fd * a[(18.15, 'E1')], S.ANISO['E1_18.15'])],
        'M1_15.1': [(g1r * (1 - f17) * (1 - fg) * a[(15.1, 'M1')], None), (g1r * f17 * (1 - fg) * a[(14.6, 'M1')], None)],
        'E1_15.1': [(g1r * (1 - f17) * fg * a[(15.1, 'E1')], None), (g1r * f17 * fg * a[(14.6, 'E1')], None)]}
    epc = {18.15: 1 - f17, 17.64: f17, 15.1: g1r * (1 - f17), 14.6: g1r * f17}
    return dict(ng0=ng0, x17=ng0 * (1 - f17) * S.R_ATOMKI, ipc=ipc, epc=epc, y=y)


NORM = norms()


# --------------------------------------------------------------------------------------------------------------------
# tables
# --------------------------------------------------------------------------------------------------------------------
KEEP = ('reco_c', 'Esum', 'E1', 'E2', 'c_all1', 'c_all2', 'ly_lay_e', 'ly1_lay', 'ly2_lay', 'ly1_vol', 'ly2_vol',
        'ly1_layer', 'ly2_layer', 'ly1_proc', 'ly2_proc', 'ly1_w', 'ly2_w', 'ly1_pdg', 'ly2_pdg', 'ly_x17_ell',
        'ly_vtx_y', 'ly_fvol', 'em_p', 'ep_p', 'em_ke', 'ep_ke', 'inv_mass', 'eventID')


def _respond_select(z, name):
    z['ngen'] = int(z['cnt_n_generated'])
    z['name'] = name
    z['Esum'] = z['E1'] + z['E2']
    C.set_response(RESP, sigma_g='auto')
    z = C.respond(z, HW, RESP, seed=zlib.crc32(name.encode()))
    sel = G.select(z, LEVEL, ECUT)
    return z, sel


def _cos_beam(c):
    c = np.asarray(c, float)
    return c[:, 1] / np.maximum(np.linalg.norm(c, axis=1), 1e-9)


def _reduce(z, sel, cos_min):
    """the rows that pass the selection, are in the signal window and are forward (cos > cos_min - 0.1, so the cut
    can be scanned), with only the columns used here."""
    th = np.asarray(z['reco_c'], float)
    E1, E2 = np.asarray(z['E1'], float), np.asarray(z['E2'], float)
    yy = np.abs(E1 - E2) / np.maximum(E1 + E2, 1e-9)
    c1, c2 = _cos_beam(z['c_all1']), _cos_beam(z['c_all2'])
    m = sel & (th >= TH_WIN[0]) & (th < TH_WIN[1]) & (yy < Y_WIN)
    n_win = int(m.sum())
    m &= np.minimum(c1, c2) > cos_min - 0.1
    r = {k: np.asarray(z[k])[m] for k in KEEP if k in z and np.ndim(z[k]) >= 1 and len(z[k]) == len(th)}
    r.update(cmin=np.minimum(c1, c2)[m], th=th[m], y=yy[m], ngen=z['ngen'], n_win=n_win)
    return r


_CACHE: dict = {}


def table(geom, sample, cos_min=COS_MIN):
    """reduced rows of one TAU3 table (None when the table is missing)."""
    key = (geom, sample)
    if key in _CACHE:
        return _CACHE[key]
    f = SEL / geom / f'TAU3_{sample}_sel.npz'
    if not f.exists():
        _CACHE[key] = None
        return None
    z = dict(np.load(f, allow_pickle=True))
    z, sel = _respond_select(z, f'TAU3/{geom}/{sample}')
    r = _reduce(z, sel, cos_min)
    r['sample'] = sample
    _CACHE[key] = r
    return r


def cosmics(cos_min=COS_MIN):
    """the R12n pvt5n cosmic chunks (the same arms and calorimeter; the target region does not matter for a muon),
    weight per live day.  A cosmic pair does not come from the target: it never crosses the layers (no hit)."""
    if 'cos' in _CACHE:
        return _CACHE['cos']
    fl = sorted((SEL / 'cosmic_pvt5n').glob('R12_cosmicdisk_any_c*_sel.npz'))
    parts, ngen = [], 0
    for f in fl:
        z = dict(np.load(f, allow_pickle=True))
        z, sel = _respond_select(z, f'TAU3cos/{f.stem}')
        parts.append(_reduce(z, sel, cos_min))
        ngen += z['ngen']
    r = {k: np.concatenate([p[k] for p in parts]) for k in ('th', 'y', 'cmin', 'Esum')}
    n_l4 = ngen * T.MU_LIVE_DISK / T.MU_LIVE_PLANE / T.COS_SCALE
    days = n_l4 * G.MU_LIVE_S / 86400
    r['w'] = np.full(len(r['th']), 1.0 / days)
    r['ngen'], r['days_mc'] = ngen, days
    _CACHE['cos'] = r
    return r


# --------------------------------------------------------------------------------------------------------------------
# weights per row (events per live day)
# --------------------------------------------------------------------------------------------------------------------
def kcos(r):
    pm = np.sqrt(r['em_ke'] ** 2 + 2 * r['em_ke'] * S.ME)[:, None] * r['em_p']
    pp = np.sqrt(r['ep_ke'] ** 2 + 2 * r['ep_ke'] * S.ME)[:, None] * r['ep_p']
    k = pm + pp
    return k, k[:, 1] / np.maximum(np.linalg.norm(k, axis=1), 1e-9)


def w_ipc(r):
    _, cc = kcos(r)
    P1, P2 = cc, 0.5 * (3 * cc ** 2 - 1)
    w = np.zeros(len(cc))
    for c, an in NORM['ipc'][r['sample']]:
        w += NORM['ng0'] * c / r['ngen'] * (1.0 if an is None else 1 + an[0] * P1 + an[1] * P2)
    return w


def bias_weight(r):
    """the occurrence-biasing weight of a row: the weight of the leg that comes from a conversion (proc 1), else of
    leg 1.  Both legs of one conversion carry the same weight."""
    w1, w2 = r['ly1_w'].astype(float), r['ly2_w'].astype(float)
    return np.where(r['ly1_proc'] == 1, w1, np.where(r['ly2_proc'] == 1, w2, w1))


#: Share of the ANALOG gamma sample in the estimate of each conversion volume (17 Dec 2026).  The analog (gam_8Be) and
#: the biased (epcb) sample are two unbiased estimates of the same rate: rate = A x analog + (1 - A) x biased is
#: unbiased for any A fixed beforehand.  A is set per volume from the errors of a LOOSE comparison (every pair with
#: E1, E2 > 1 and E_sum > 6 MeV, forward: the two samples agree in every volume), never from the rows in the signal
#: window.  Pooling by generated photons (A = 0.84 everywhere, the first version) gave one analog conversion in a layer
#: 12-23 events per day.  The volumes outside the stack are analog only: the biased photons convert in the layers
#: first (x200 = 3 mm of PVT) and the few that get through carry weights of up to 1000.
A_ANALOG = {'layer': 0.05, 'wrap': 0.05, 'backing': 0.25, 'endcap': 0.1, 'wall': 0.1}      # every other volume: 1


def analog_share(r):
    vol = np.array([str(x).rstrip('0123') for x in source(r)])
    return np.array([A_ANALOG.get(v, 1.0) for v in vol])


def w_epc(r):
    """per-line weights (events per live day) of one gamma table, with the analog / biased share of its volume."""
    nline = r['ngen'] / len(LINES)
    w = np.zeros(len(r['th']))
    for L, c in NORM['epc'].items():
        w[np.isclose(r['inv_mass'], L, atol=1e-3)] = NORM['ng0'] * c / nline
    a = analog_share(r)
    return w * bias_weight(r) * (1 - a) if r['sample'] == 'epcb' else w * a


def proper_time(r):
    """X17 proper decay time [ps] from the lab decay length and the truth pair momentum (beta gamma = p / m)."""
    k, _ = kcos(r)
    bg = np.linalg.norm(k, axis=1) / M_X17
    return r['ly_x17_ell'] / np.maximum(bg * C_MM_PS, 1e-12)


def rw_tau(t, tau, tau0=TAU0):
    """weight that turns a tau0 sample into tau (exponential proper-time density), and its derivative d/dtau."""
    w = (tau0 / tau) * np.exp(-t / tau + t / tau0)
    return w, w * (t / tau ** 2 - 1.0 / tau)


# --------------------------------------------------------------------------------------------------------------------
# layer hits and decay intervals
# --------------------------------------------------------------------------------------------------------------------
def first_hit(h, skip=()):
    """interval index: the first live layer that fired (0 .. nl-1), nl = no hit.  skip: dead layers (left out of
    the counting, so their interval merges with the next one)."""
    nl = h.shape[1]
    live = [k for k in range(nl) if k not in skip]
    out = np.full(len(h), nl)
    for k in reversed(live):
        out[h[:, k]] = k
    return out


def source(r):
    """background source of a row: the birth volume of the secondary leg (proc != 0) that is deepest, or 'prompt'."""
    src = np.full(len(r['th']), 'prompt', dtype=object)
    for a in ('ly1', 'ly2'):
        sec = r[f'{a}_proc'] != 0
        v = r[f'{a}_vol']
        name = np.array([VOL.get(int(x), 'other') for x in v], dtype=object)
        lay = r[f'{a}_layer']
        name = np.where((v == 3) | (v == 4), [f'{n}{int(k)}' for n, k in zip(name, lay)], name)
        src = np.where(sec & (src == 'prompt'), name, src)
    return src


# --------------------------------------------------------------------------------------------------------------------
# Fisher sigma(tau) with the rate free
# --------------------------------------------------------------------------------------------------------------------
def sigma_tau(s, ds, B, kappa=1.0):
    """s, ds: expected X17 counts per interval and d/dtau; B: background counts.  The background in each interval is
    measured in an off-window sideband kappa times as large: variance s + B (1 + 1/kappa) (kappa = 1: the toy's
    s + 2B).  The X17 rate is free: sigma = 1/sqrt(A - b^2/c)."""
    v = np.maximum(s + B * (1 + 1 / kappa), 1e-12)
    A, b, c = (ds * ds / v).sum(), (s * ds / v).sum(), (s * s / v).sum()
    d = A - b * b / c
    return 1 / np.sqrt(d) if d > 0 else np.inf


def binned(k, w, nb):
    return np.bincount(k, weights=w, minlength=nb)[:nb]


# --------------------------------------------------------------------------------------------------------------------
# hit models
# --------------------------------------------------------------------------------------------------------------------
#: light (agent B, MECHANICS.md section 2 and the coordinator's note of 16 Dec): photoelectrons per keV deposited, all
#: four SiPMs together, in the model.  100 um: 10 p.e. for the 13.6 keV of a normal-incidence lepton; 250 um: 41 p.e.
#: for ~34 keV; 200 and 500 um from light_scenarios.csv (10 photons/keV x collection x PDE 0.40).  ESTIMATES: the real
#: collection may be up to 4 times lower ('pess' = model / 4).
PE_PER_KEV = {100: 0.74, 200: 1.05, 250: 1.20, 500: 1.40}
MODELS = {'model': 1.0, 'pess': 0.25}


def hits_pe(lay_e, thick_um, scale, rule, rng):
    """layer fires: >= 1 p.e. (rule 'ge1') or >= 2 p.e. (rule 'ge2') in at least 2 of its 4 SiPMs; each SiPM sees a
    Poisson number with mean (deposit x p.e./keV x scale) / 4."""
    e = np.asarray(lay_e, float)
    mu = e * np.array([PE_PER_KEV[t] for t in thick_um])[None, :] * scale / 4.0
    n = rng.poisson(np.repeat(mu[:, :, None], 4, axis=2))
    k = 1 if rule == 'ge1' else 2
    return (n >= k).sum(axis=2) >= 2


def layer_hits(lay_e, mode, thick_um, rng):
    """mode: ('thr', keV) or ('pe', scale_name, rule)."""
    if mode[0] == 'thr':
        return np.asarray(lay_e, float) > mode[1]
    return hits_pe(lay_e, thick_um, MODELS[mode[1]], mode[2], rng)


def mode_name(mode):
    return f'thr{mode[1]:g}keV' if mode[0] == 'thr' else f'pe_{mode[1]}_{mode[2]}'


# --------------------------------------------------------------------------------------------------------------------
# one geometry: rows with weights, components and intervals
# --------------------------------------------------------------------------------------------------------------------
THICK = {'S100': [100] * 4, 'S200': [200] * 4, 'S500': [500] * 4, 'S250n3': [250] * 3, 'S500n2': [500] * 2,
         'Sgrad': [100, 100, 250, 250]}


@functools.lru_cache(maxsize=None)
def background_rows(geom, cos_min=COS_MIN):
    """every background row of a geometry in the forward signal window: dict of arrays (w, comp, src, lay_e, legs,
    eventID) and the per-component mean weight (for the limits where a bin has no MC event)."""
    parts = []
    for smp in IPC:
        r = table(geom, smp, cos_min)
        if r is None:
            continue
        parts.append((r, w_ipc(r), 'ipc'))
    ra, rb = table(geom, 'gam_8Be', cos_min), table(geom, 'epcb', cos_min)
    if (ra is None) != (rb is None):
        raise FileNotFoundError(f'{geom}: the analog / biased shares need both gamma tables')
    for r in (ra, rb):
        if r is not None:
            parts.append((r, w_epc(r), 'epc'))
    out = {k: [] for k in ('w', 'comp', 'src', 'cmin', 'lay_e', 'l1', 'l2', 'mask_vol', 'eventID', 'sample')}
    for r, w, comp in parts:
        n = len(r['th'])
        out['w'].append(w)
        out['comp'].append(np.full(n, comp, dtype=object))
        out['src'].append(source(r))
        out['cmin'].append(r['cmin'])
        out['lay_e'].append(r['ly_lay_e'] if 'ly_lay_e' in r else np.zeros((n, 0)))
        out['l1'].append(r['ly1_lay'] if 'ly1_lay' in r else np.zeros((n, 0)))
        out['l2'].append(r['ly2_lay'] if 'ly2_lay' in r else np.zeros((n, 0)))
        out['mask_vol'].append(np.c_[r['ly1_proc'], r['ly1_vol'], r['ly1_layer'], r['ly2_proc'], r['ly2_vol'],
                                     r['ly2_layer']])
        out['eventID'].append(r['eventID'])
        out['sample'].append(np.full(n, r['sample'], dtype=object))
    return {k: np.concatenate(v) for k, v in out.items()}


def _emul(mv, n_use, n_sim, back_only=True):
    """emulate_mask on the packed (proc, vol, layer) x 2 columns.  back_only: foil j follows layer j (submit_tau3.sh
    uses --layer-wrap Mylar:8:back), so a stack of n_use layers keeps foils 0 .. n_use-1."""
    if n_use >= n_sim:
        return np.ones(len(mv), bool)
    bad = np.zeros(len(mv), bool)
    fmax = n_use - 1 if back_only else n_use
    for o in (0, 3):
        sec = mv[:, o] != 0
        bad |= sec & (mv[:, o + 1] == 3) & (mv[:, o + 2] >= n_use)
        bad |= sec & (mv[:, o + 1] == 4) & (mv[:, o + 2] > fmax)
    return ~bad


def x17_rows(geom, tau, cos_min=COS_MIN):
    r = table(geom, f'X17_tau{tau:g}', cos_min)
    if r is None:
        return None
    r = dict(r)
    r['w'] = np.full(len(r['th']), NORM['x17'] / r['ngen'])
    if tau > 0:
        r['t'] = proper_time(r)
    return r


# --------------------------------------------------------------------------------------------------------------------
# decay intervals and sigma(tau)
# --------------------------------------------------------------------------------------------------------------------
LIM90 = 2.3                   # 90 % CL upper limit on a Poisson mean with 0 events


def _w_eff(w):
    w = np.asarray(w, float)
    return float((w * w).sum() / w.sum()) if w.sum() > 0 else 0.0


def intervals(lay_e, n_use, mode, thick, rng, dead=(), eff=None):
    """first live layer with a hit (0 .. n_use-1), n_use = no hit."""
    e = np.asarray(lay_e, float)[:, :n_use]
    h = layer_hits(e, mode, thick[:n_use], rng)
    if eff is not None:
        h &= rng.random(h.shape) < eff
    for k in dead:
        h[:, k] = False
    return first_hit(h, skip=dead)


#: Conversions in the Cu clamp ring (r = 20-26 mm) and in the detector material ('other') never cross the stack: they all
#: sit in the 'no hit' interval and do not depend on the layers.  Each stack has only ~2-5 full-weight MC rows of them, so
#: the five stacks are averaged (they share their seeds, so this is less than five independent samples).
RING_SRC = ('holder', 'other')
#: what the ring could be: 'cu' as simulated; 'al' the same ring in Al, conversions scaled with the radiation lengths
#: (X0 = 14.35 mm Cu, 88.97 mm Al: ESTIMATE, no simulation); 'none' no ring conversions (the limit).
RINGS = {'cu': 1.0, 'al': 14.35 / 88.97, 'none': 0.0}


def ring_rows(cos_min=COS_MIN):
    gs = [g for g in GEOMS if GEOMS[g][0]]
    w, sc, ev = [], [], []
    for g in gs:
        B = background_rows(g, cos_min)
        m = np.isin(B['src'].astype(str), RING_SRC) & (B['comp'] == 'epc') & (B['cmin'] > cos_min)
        w.append(B['w'][m] / len(gs)); sc.append(B['src'][m]); ev.append(B['eventID'][m])
    return np.concatenate(w), np.concatenate(sc), np.concatenate(ev)


def evaluate(geom, n_use, mode, cos_min=COS_MIN, taus=(2.0, 4.9, 10.0), dead=(), eff=None, half=None, seed=7,
             ring='cu', n_boot=0):
    """per-interval X17 and background per live day and sigma(tau) for DAYS live days.  Each tau uses its own X17
    sample (a 4.9 ps sample reweighted to 10 ps has an infinite weight variance).  half: 0 / 1 uses only the MC events
    of that eventID parity (weights x2).  n_boot: 16-84 % range of sigma(tau) from the background MC statistics."""
    n_sim = GEOMS[geom][0]
    thick = THICK[geom]
    nb = n_use + 1
    rng = np.random.default_rng(seed)
    f2 = 2.0 if half is not None else 1.0
    B = background_rows(geom, cos_min)
    cos_r = cosmics(cos_min)
    hb = (B['eventID'] % 2 == half) if half is not None else np.ones(len(B['w']), bool)
    own = ~(np.isin(B['src'].astype(str), RING_SRC) & (B['comp'] == 'epc'))
    mb = (B['cmin'] > cos_min) & _emul(B['mask_vol'], n_use, n_sim) & hb & own
    kb = intervals(B['lay_e'][mb], n_use, mode, thick, rng, dead, eff)
    wb = B['w'][mb] * f2
    comp, src, evb = B['comp'][mb], B['src'][mb], B['eventID'][mb]
    wr, sr, evr = ring_rows(cos_min)
    if half is not None:
        q = evr % 2 == half
        wr, sr, evr = wr[q] * 2, sr[q], evr[q]
    wr = wr * np.where(sr == 'holder', RINGS[ring], 1.0)
    wc = cos_r['w'][cos_r['cmin'] > cos_min]
    Bk = {}
    for c in ('ipc', 'epc'):
        m = comp == c
        Bk[c] = binned(kb[m], wb[m], nb)
        Bk['n_' + c] = np.bincount(kb[m], minlength=nb)[:nb]
        Bk['weff_' + c] = _w_eff(wb[m])
    Bk['ring'] = np.r_[np.zeros(n_use), wr.sum()]
    Bk['n_ring'] = np.r_[np.zeros(n_use, int), int((wr > 0.1 * wr.max()).sum()) if wr.size and wr.max() > 0 else 0]
    Bk['cos'] = np.r_[np.zeros(n_use), wc.sum()]
    Bk['n_cos'] = np.r_[np.zeros(n_use, int), len(wc)]
    Bk['weff_cos'] = float(cos_r['w'][0])
    btot = Bk['ipc'] + Bk['epc'] + Bk['cos'] + Bk['ring']
    # conservative: a component with no MC event in a bin counts as its 90 % CL limit there (never let empty bins
    # drive the result); the dead layers' bins are empty by construction and stay 0
    lim = np.zeros(nb)
    live_bins = np.array([k not in dead for k in range(n_use)] + [True])
    for c in ('ipc', 'epc'):
        lim += np.where((Bk['n_' + c] == 0) & live_bins, LIM90 * Bk['weff_' + c], 0.0)
    lim[-1] += LIM90 * Bk['weff_cos'] if Bk['n_cos'][-1] == 0 else 0.0
    bcons = btot + lim
    boots = []
    if n_boot:          # Poisson weights per generated event
        rb = np.random.default_rng(99)
        ub, ib = np.unique(evb, return_inverse=True)
        ur, ir = np.unique(evr, return_inverse=True)
        for _ in range(n_boot):
            boots.append(binned(kb, wb * rb.poisson(1.0, len(ub))[ib], nb)
                         + np.r_[np.zeros(n_use), (wr * rb.poisson(1.0, len(ur))[ir]).sum()] + Bk['cos'] + lim)
    rows = []
    srcs = sorted(set(src))
    for tau in taus:
        X = x17_rows(geom, tau, cos_min)
        hx = (X['eventID'] % 2 == half) if half is not None else np.ones(len(X['th']), bool)
        mx = (X['cmin'] > cos_min) & hx
        kx = intervals(X['ly_lay_e'][mx], n_use, mode, thick, rng, dead, eff)
        wx, t = X['w'][mx] * f2, X['t'][mx]
        s = binned(kx, wx, nb)
        ds = binned(kx, wx * (t / tau ** 2 - 1.0 / tau), nb)
        row = dict(geom=geom, n_layers=n_use, mode=mode_name(mode), cos_min=cos_min, ring=ring, tau=tau,
                   dead=','.join(map(str, dead)), eff=eff if eff is not None else 1.0,
                   half='' if half is None else half, S_fwd_per_day=float(s.sum()),
                   sigma_tau=sigma_tau(DAYS * s, DAYS * ds, DAYS * btot),
                   sigma_tau_cons=sigma_tau(DAYS * s, DAYS * ds, DAYS * bcons),
                   sigma_tau_nobkg=sigma_tau(DAYS * s, DAYS * ds, 0 * btot))
        if boots:
            q = np.percentile([sigma_tau(DAYS * s, DAYS * ds, DAYS * b) for b in boots], [16, 84])
            row.update(sigma_lo=q[0], sigma_hi=q[1])
        for k in range(nb):
            lab = f'k{k + 1}' if k < n_use else 'none'
            row[f's_{lab}'] = s[k]
            row[f'B_{lab}'] = btot[k]
            row[f'Bcons_{lab}'] = bcons[k]
            for c in ('ipc', 'epc', 'ring', 'cos'):
                row[f'B{c}_{lab}'] = Bk[c][k]
                row[f'n{c}_{lab}'] = int(Bk['n_' + c][k])
            for sname in srcs:
                m = (src == sname) & (kb == k)
                if m.any():
                    row[f'src_{sname}_{lab}'] = float(wb[m].sum())
        rows.append(row)
    return rows


def closure(geom, n_use, mode, cos_min=COS_MIN):
    """X17 per interval from the reweighted tau0 sample against the directly simulated tau samples (shared seeds)."""
    out = []
    X0 = x17_rows(geom, TAU0, cos_min)
    rng = np.random.default_rng(3)
    thick = THICK[geom]
    m0 = X0['cmin'] > cos_min
    k0 = intervals(X0['ly_lay_e'][m0], n_use, mode, thick, rng)
    for tau in (2.0,):          # 10 ps: infinite weight variance, not a test
        Xt = x17_rows(geom, tau, cos_min)
        if Xt is None:
            continue
        mt = Xt['cmin'] > cos_min
        kt = intervals(Xt['ly_lay_e'][mt], n_use, mode, thick, rng)
        w_rw, _ = rw_tau(X0['t'][m0], tau)
        a = binned(k0, X0['w'][m0] * w_rw, n_use + 1)
        b = binned(kt, Xt['w'][mt], n_use + 1)
        nb_ = np.bincount(kt, minlength=n_use + 1)
        for k in range(n_use + 1):
            out.append(dict(geom=geom, n_layers=n_use, mode=mode_name(mode), tau=tau, interval=k + 1,
                            reweighted=a[k], direct=b[k], n_direct=int(nb_[k]),
                            pull=(a[k] - b[k]) / max(np.hypot(np.sqrt(nb_[k]) * Xt['w'][0], np.sqrt(
                                binned(k0, (X0['w'][m0] * w_rw) ** 2, n_use + 1)[k])), 1e-30)))
    return out


def prompt_miss(geom, mode, cos_min=COS_MIN, n_shuffle=200, seed=11):
    """fraction of forward prompt pairs in the signal window with no hit in layers 1..j: directly (events) and by
    pairing the two legs' deposits independently (n_shuffle shuffles; resolves ~1 / (n_shuffle n)).  Prompt pairs:
    the IPC rows whose two legs are primaries, and the X17 tau = 0 sample."""
    rng = np.random.default_rng(seed)
    thick = THICK[geom]
    n_sim = GEOMS[geom][0]
    out = []
    B = background_rows(geom, cos_min)
    mv = B['mask_vol']
    m = (B['comp'] == 'ipc') & (B['cmin'] > cos_min) & (mv[:, 0] == 0) & (mv[:, 3] == 0)
    X0 = x17_rows(geom, 0.0, cos_min)
    sets = [('ipc', B['lay_e'][m], B['l1'][m], B['l2'][m], B['w'][m])]
    if X0 is not None:
        mx = X0['cmin'] > cos_min
        sets.append(('x17_tau0', X0['ly_lay_e'][mx], X0['ly1_lay'][mx], X0['ly2_lay'][mx], X0['w'][mx]))
    for name, le, l1, l2, w in sets:
        n = len(w)
        h = layer_hits(le, mode, thick, rng)
        row = dict(geom=geom, mode=mode_name(mode), sample=name, n_mc=n)
        for j in range(1, n_sim + 1):
            miss = ~h[:, :j].any(axis=1)
            row[f'miss_1to{j}'] = float(w[miss].sum() / w.sum())
            row[f'nmiss_1to{j}'] = int(miss.sum())
        # leg pairing: sum of the two legs' family deposits per layer, legs paired at random
        cnt = np.zeros(n_sim)
        for _ in range(n_shuffle):
            p = rng.permutation(n)
            e = l1 + l2[p]
            hh = layer_hits(e, mode, thick, rng)
            for j in range(1, n_sim + 1):
                cnt[j - 1] += (~hh[:, :j].any(axis=1)).sum()
        for j in range(1, n_sim + 1):
            row[f'miss_pair_1to{j}'] = cnt[j - 1] / (n_shuffle * n)
            row[f'npair_1to{j}'] = int(cnt[j - 1])
        out.append(row)
    return out


def resolution(geom, cos_min=None):
    """opening-angle resolution and E_sum of the selected X17 (tau0 sample): reco - truth opening angle."""
    r = table(geom, f'X17_tau{TAU0:g}', -1.0)
    out = []
    if r is None:
        return out
    a = np.degrees(np.arccos(np.clip((r['em_p'] * r['ep_p']).sum(1), -1, 1)))
    d = r['th'] - a
    for lab, m in (('all', np.ones(len(d), bool)), ('forward', r['cmin'] > COS_MIN)):
        q = np.percentile(d[m], [16, 50, 84])
        out.append(dict(geom=geom, pairs=lab, n=int(m.sum()), dth_median=q[1], dth_68=(q[2] - q[0]) / 2,
                        dth_rms=float(np.sqrt(np.mean(d[m] ** 2))), Esum_mean=float(r['Esum'][m].mean())))
    return out


def azimuth(geom, cos_min=COS_MIN):
    """azimuth of the leptons of selected forward X17 pairs about the beam, folded to the nearest arm axis (truth
    direction at the target and the Micromegas centroid)."""
    r = table(geom, f'X17_tau{TAU0:g}', cos_min)
    m = r['cmin'] > cos_min
    out = {}
    for lab, vs in (('truth', (r['em_p'][m], r['ep_p'][m])),):
        phi = np.concatenate([np.degrees(np.arctan2(v[:, 2], v[:, 0])) for v in vs])
        out[lab] = np.abs((phi + 45.0) % 90.0 - 45.0)      # 0 = on an arm axis, 45 = diagonal
    return out


THRS = (10.0, 20.0, 30.0, 50.0, 75.0, 100.0)
PE_MODES = (('pe', 'model', 'ge1'), ('pe', 'pess', 'ge1'), ('pe', 'model', 'ge2'), ('pe', 'pess', 'ge2'))
BASE_MODE = ('pe', 'pess', 'ge1')       # the baseline hit: >= 1 p.e. in 2 of 4 SiPMs, light 4 x below the model


def run(geoms, out=OUT, tag=''):
    out.mkdir(exist_ok=True)
    sig, dead, halves, clo, miss, res, azi = [], [], [], [], [], [], []
    for g in geoms:
        if x17_rows(g, TAU0) is None:
            print(g, 'no X17 table: skipped', flush=True)
            continue
        res += resolution(g)
        a = azimuth(g)['truth']
        h, e = np.histogram(a, bins=np.arange(0, 46, 1.0))
        azi += [dict(geom=g, phi_lo=lo, frac=c / len(a)) for lo, c in zip(e[:-1], h)]
        n_sim = GEOMS[g][0]
        if n_sim == 0:
            continue
        for n in range(2, n_sim + 1):
            for mode in [('thr', t) for t in THRS] + list(PE_MODES):
                sig += evaluate(g, n, mode, n_boot=300 if mode == BASE_MODE else 0)
            for rg in ('al', 'none'):
                sig += evaluate(g, n, BASE_MODE, ring=rg, n_boot=300)
            for cm in (0.10, 0.25):
                sig += evaluate(g, n, BASE_MODE, cos_min=cm)
            for rg in ('cu', 'al'):
                for k in range(n):
                    dead += evaluate(g, n, BASE_MODE, dead=(k,), taus=(TAU0,), ring=rg)
            for eff in (0.9999, 0.999, 0.99):
                dead += evaluate(g, n, BASE_MODE, eff=eff, taus=(TAU0,))
            for hh in (0, 1):
                halves += evaluate(g, n, BASE_MODE, half=hh, taus=(TAU0,))
            clo += closure(g, n, BASE_MODE)
        for mode in [('thr', t) for t in THRS] + list(PE_MODES):
            miss += prompt_miss(g, mode)
        print(g, 'done', flush=True)
    for name, rows in (('sigma', sig), ('dead', dead), ('halves', halves), ('closure', clo), ('prompt_miss', miss),
                       ('resolution', res), ('azimuth', azi)):
        if rows:
            f = out / f'layers_{name}{tag}.csv'
            pd.DataFrame(rows).to_csv(f, index=False)
            print('->', f)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--geoms', nargs='+', default=list(GEOMS))
    ap.add_argument('--tag', default='')
    ap.add_argument('--info', action='store_true')
    a = ap.parse_args()
    print(f"LI_UG {LI_UG:g}: gamma0 {NORM['ng0']:.3e} / live day, X17 produced (R_ATOMKI) {NORM['x17']:.3e} / live day")
    if not a.info:
        run(a.geoms, tag=a.tag)
