#!/usr/bin/env python3
"""
cell_nd.py -- the reference reach fit (x17_facility_search lnl/target/shapes/shapes_nd.py, through sim2arm/two_arm_nd.py)
on the R12 tables: one calorimeter cell per arm right behind the SiPM wall, wall-only PAIR legs, all 20 SiPM bars
(lnl_x17 liquid/CELL_DESIGN.md section 11, 2026-12-09).

Variants (one Geant4 run per slab, scored in a front 5 cm and a rear 3 cm part):
    lab5, lab8   LAB in the cast-acrylic cell of CELL_DESIGN Table 1 (4 mm window, 5 ribs), 5 and 8 cm deep
    thin5, thin8 the same cell with a 2 mm window on 14 ribs (CELL_DESIGN Table 3b)
    pvt5, pvt8   a bare PVT plate of the same face, 5 and 8 cm

The tables are read as the fit's 'big plastics' hardware (det 'bigP': arm energy = SiPM wall + slab, responses
'LNL calibrated' a = 0.20 sqrt(MeV), c = 5 % and 'big plates, poor' a = 0.35, c = 15 %).  The E_sum window is scanned,
since the window of the 75 x 75 x 5 cm plates (13-18 MeV) is not the best one behind an acrylic window.

Tables: $WORK_DATA/x17_facility_search/sel_r12/<variant>/R12_<sample>_<target>_bigP_sel.npz (combine_r12.py),
        R12epc_gam_8Be_<target>_bigP_sel.npz (the high-statistics gamma run, pair rows only),
        R12_cosmicdisk_any_c*_sel.npz (chunks).

    ~/PycharmProjects/nTof_x17/.venv/bin/python liquid/sim/cell_nd.py reach --variants lab5 lab8 pvt5 pvt8 -j 4 --tag _v1
    ... cell_nd.py scan --variants lab5 --pairs all         # E_sum window scan
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

os.environ.setdefault('WORK_DATA', '/media/ucla/work')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'sim2arm'))

import numpy as np            # noqa: E402
import pandas as pd           # noqa: E402

import two_arm_nd as T        # noqa: E402

SN, G, N = T.SN, T.G, T.N
W = Path(os.environ.get('R12_SEL', Path(os.environ['WORK_DATA']) / 'x17_facility_search' / 'sel_r12'))
OUT = HERE.parent / 'out'
VARIANTS = ['lab5', 'lab8', 'thin5', 'thin8', 'pvt5', 'pvt8']
RESPS = ['LNL calibrated', 'big plates, poor']
LEVEL = 'MM 15° + TOF'
WINDOWS = [(lo, hi) for lo in (9, 10, 11, 12, 13, 14) for hi in (16, 17, 18, 19, 20, 22) if hi - lo >= 4]
#: --coarse (10 Dec): 11 windows; one window fit on the R12 'all' event list takes ~1 min, and the days change by ~1 %
#: between neighbouring windows of the fine grid (lab5: 9-16 45.7 d, 9-17 45.6 d, 9-18 45.2 d)
WINDOWS_COARSE = [(lo, hi) for lo in (9, 11, 13) for hi in (16, 18, 20, 22) if hi - lo >= 4]
#: the window used when none is given (set from the scan; see CELL_DESIGN section 11)
BEST = {}
_STATE = {'variant': None, 'halves': False}
_FILES0 = SN.files
_LOAD_T = T.load_cos
#: memory (10 Dec 2026): the R12 tables hold 36 M rows per variant (80x L18 per generated event) and one 'all' task
#: needed > 53 GB.  Rows below RECO_MIN never reach the fit: the templates use reco_c >= 90 deg (the KDE reads rows
#: from 70 deg), and the +-15 % angle-resolution variation (lnl_nd.kvary) moves a row at reco_c < 50 deg to < 58 deg.
#: Dropping them changes which random draws (MM smearing, TOF) each kept row gets, not the physics.
RECO_MIN = float(os.environ.get('CELL_RECO_MIN', '50'))


def _rows(z):
    """z without the rows of reco_c < RECO_MIN (per-row arrays only; cnt_* and the singles sg_* keep their length)."""
    if 'reco_c' not in z:
        return z
    m = np.asarray(z['reco_c']) >= RECO_MIN
    n = len(m)
    return {k: (v[m] if isinstance(v, np.ndarray) and v.ndim >= 1 and len(v) == n and not k.startswith('cnt_') else v)
            for k, v in z.items()}


def combine_cell(zs):
    """two_arm_nd.combine_pair with the RECO_MIN row cut applied to each table first."""
    return T.combine_common([_rows(T.cut(z, T.PAIR)) for z in zs])


def files_cell(cfg, kind, det):
    """the R12 tables of the current variant; the high-statistics gamma table is added to the EPC pair component
    (not when the singles are read: their rows must match the standard gamma table's n_generated).
    TA_X17_TABLE (two_arm_nd.py; X17 lifetime run TAU2, 2026-12-09) replaces the X17 table; '{variant}' in it is the
    current variant, e.g. $WORK_DATA/x17_facility_search/sel_tau/{variant}/TAU1_X17_tau4.9_dome300_sel.npz."""
    if kind == 'x17' and T.X17_TABLE:
        f = Path(T.X17_TABLE.format(variant=_STATE['variant']))
        if not f.exists():
            raise FileNotFoundError(f)
        return [f]
    fl = _FILES0(cfg, kind, det)
    if det == 'bigP' and kind == 'epc' and not T._IN_SINGLES[0]:
        f = W / _STATE['variant'] / f'R12epc_gam_8Be_{SN.mc_tag(cfg)}_bigP_sel.npz'
        if f.exists() and not os.environ.get('NO_EPC_X'):
            fl = fl + [f]
    return fl


def load_cell(run, sample, hw):
    """cosmics: the R12 disk sample of this variant (chunks), cut to the pair, n_generated in L4 units."""
    if run == 'L4' and sample == 'cosmic' and hw == 'big plastics':
        fl = sorted((W / _STATE['variant']).glob('R12_cosmicdisk_any_c*_sel.npz'))
        if not fl:
            raise FileNotFoundError(f'no cosmic chunks in {W / _STATE["variant"]}')
        zs = []
        for f in fl:
            zs.append(_rows(T.cut(dict(np.load(f, allow_pickle=True)), T.PAIR)))     # memory: RECO_MIN
        z = T._COMBINE0(zs)
        z['cnt_n_generated'] = np.array(int(round(int(z['cnt_n_generated']) * T.MU_LIVE_DISK / T.MU_LIVE_PLANE / T.COS_SCALE)))
        z['ngen'] = int(z['cnt_n_generated'])
        z['name'] = fl[0].stem
        z['Esum'] = z['E1'] + z['E2']
        # the measured arm energies (two_arm_nd leaves the as-built cosmics ideal; a muon through a 5-8 cm slab sits
        # at the top edge of the E_sum window, so here the resolution matters)
        name = T.C._STATE['resp']
        if name != 'ideal':
            z = T.C.respond(z, hw, name, seed=12)
        return z
    return _LOAD_T(run, sample, hw)


def setup(variant, pair):
    T.set_pair(pair)
    G._combine = combine_cell
    _STATE['variant'] = variant
    SN.RUN_DIR['R12'] = W / variant
    for mc in ('dome300', 'ogAl300cu12r8m4'):
        SN.RUNS[mc] = ['R12']
    SN.files = files_cell
    G.singles = T.singles_own
    G._load = load_cell
    G._CACHE.clear()
    G._SEG.clear()
    SN._TAB.clear()


def _window_row(ev, an, ec, base):
    """the fit and the counts of one E_sum window ec on the event list ev."""
    _, _, names, out = SN.templates(ev, an, SN.REF_STRUCT)
    d_raw = SN.days_from(out, names)
    d_fl = SN.days_from(out, names, mu_floor=SN.mu_floor_of(ev, an, SN.FLOOR))
    mn = SN.mode_numbers(ev, ec)
    rc = SN.raw_counts(ev, an)
    try:
        cnt = SN.counting(ev, ec)
    except Exception:      # noqa: BLE001
        cnt = {}
    comp = {}
    v = ev['v0']
    win = (v['th'] >= SN.SIG_WIN['th'][0]) & (v['th'] < SN.SIG_WIN['th'][1]) & (v['y'] < SN.SIG_WIN['y']) \
        & (v['E'] > ec[0]) & (v['E'] < ec[1])
    for c in np.unique(ev['comp']):
        m = win & (ev['comp'] == c)
        comp[f'win_{c}'] = float(ev['w'][m].sum())
        comp[f'nmc_{c}'] = int(len(np.unique(ev['uid'][m])))
    if _STATE['halves']:      # MC statistics: two random halves of the MC (signal and background), as shapes_nd mcstat
        half = np.random.default_rng(5).random(ev['uid'].max() + 1)[ev['uid']] < 0.5
        for lab, m in (('half_a', half), ('half_b', ~half)):
            comp[lab + '_floor1'] = SN.days_floor(SN.reweighted(ev, np.where(m, 2.0, 0.0)), an, SN.REF_STRUCT, SN.FLOOR)
    return dict(base, ecut=f'{ec[0]:g}-{ec[1]:g}', days_floor1=d_fl, days_raw=d_raw, S_fitout=out['S'],
                B_fitout=out['B'], **mn, **rc, **{f'cnt_{k}': v_ for k, v_ in cnt.items()}, **comp,
                g0_per_day=ev['meta']['g0_per_day'])


def task(args):
    """one event list per (variant, config, pair, response, level), fitted in every E_sum window of wins.
    The event list covers E_sum (min(lo) - 4, max(hi)), as shapes_nd's scan over WIN_GRID: loading and collecting
    the R12 tables is most of the time (~4 min, ~50 GB for 'all') and does not depend on the window."""
    variant, cfg, pair, resp, level, wins = args
    t0 = time.time()
    base = dict(variant=variant, config=cfg, pair=pair, resp=resp, level=level, li_ug=T.LI_UG or 1068.0, I_uA=T.I_UA)
    rows = []
    try:
        setup(variant, pair)
        SN.register_levels()
        er = (min(SN.ERANGE[0], min(w[0] for w in wins) - 4.0), max(SN.ERANGE[1], max(w[1] for w in wins)))
        ev = SN.collect(cfg, 'bigP', 1100.0, resp, level=level, I_uA=T.I_UA, live=SN.LIVE_S2, erange=er, li_ug=T.LI_UG)
        print(f'{variant} {pair} {resp}: event list {len(ev["w"]):,} rows, erange {er}, {time.time() - t0:.0f}s', flush=True)
    except Exception as e:     # noqa: BLE001
        import traceback
        traceback.print_exc()
        return [dict(base, ecut=f'{lo:g}-{hi:g}', error=repr(e)) for lo, hi in wins]
    for ec in wins:
        t1 = time.time()
        try:
            r = _window_row(ev, N.analyses(ec)[SN.REF_AN], ec, base)
        except Exception as e:     # noqa: BLE001
            import traceback
            traceback.print_exc()
            r = dict(base, ecut=f'{ec[0]:g}-{ec[1]:g}', error=repr(e))
        rows.append(r)
        print(f"{variant:5s} {cfg:16s} {pair:6s} {resp:18s} {r['ecut']:6s}: floor {r.get('days_floor1', np.nan):.3g} d raw "
              f"{r.get('days_raw', np.nan):.3g}  S/d {r.get('S_win', np.nan):.3g} Bbeam {r.get('Bbeam_win', np.nan):.3g} "
              f"Bcos {r.get('Bcos_win', np.nan):.3g} ({r.get('n_mc_cos_win', -1)} MC)  {time.time() - t1:.0f}s", flush=True)
    SN._drop_tables()
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('what', choices=['reach', 'scan'])
    ap.add_argument('--variants', nargs='+', default=VARIANTS)
    ap.add_argument('--cfgs', nargs='+', default=['dome300'])
    ap.add_argument('--pairs', nargs='+', default=['all', 'horiz', 'vert'])
    ap.add_argument('--resps', nargs='+', default=RESPS)
    ap.add_argument('--level', default=LEVEL)
    ap.add_argument('--win', nargs=2, type=float, default=None, help='E_sum window for reach (default: BEST or 12 18)')
    ap.add_argument('--tag', default='')
    ap.add_argument('-j', type=int, default=3)
    ap.add_argument('--coarse', action='store_true', help='scan: the 11-window grid WINDOWS_COARSE')
    ap.add_argument('--halves', action='store_true', help='reach: also fit two random halves of the MC (statistics test)')
    a = ap.parse_args()
    _STATE['halves'] = a.halves
    if a.what == 'scan':
        tasks = [(v, c, p, r, a.level, tuple(WINDOWS)) for v in a.variants for c in a.cfgs for p in a.pairs for r in a.resps]
        if a.coarse:
            tasks = [t[:5] + (tuple(WINDOWS_COARSE),) for t in tasks]
    else:
        best = {}
        f = OUT / f'cell_nd_scan{a.tag}.csv'
        if a.win is None and f.exists():      # the scan's best window per (variant, config, pair, response)
            s = pd.read_csv(f).dropna(subset=['days_floor1'])
            for k, g in s.groupby(['variant', 'config', 'pair', 'resp']):
                lo, hi = g.loc[g.days_floor1.idxmin(), 'ecut'].split('-')
                best[k] = (float(lo), float(hi))
        tasks = []
        for v in a.variants:
            for c in a.cfgs:
                for p in a.pairs:
                    for r in a.resps:
                        w = tuple(a.win) if a.win else best.get((v, c, p, r), best.get((v, c, 'all', r), (12.0, 18.0)))
                        tasks.append((v, c, p, r, a.level, (w,)))
    print(f'{len(tasks)} tasks', flush=True)
    pdir = OUT / 'parts' / f'cell_{a.what}{a.tag}{"_halves" if a.halves else ""}'
    pdir.mkdir(parents=True, exist_ok=True)
    fn = T.Resumable(task, pdir)
    if a.j > 1:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(a.j, maxtasksperchild=1) as pool:
            rows = pool.map(fn, tasks, chunksize=1)
    else:
        rows = [fn(t) for t in tasks]
    df = pd.DataFrame([x for r in rows for x in (r if isinstance(r, list) else [r])])
    f = OUT / f'cell_nd_{a.what}{a.tag}.csv'
    df.to_csv(f, index=False)
    print('->', f)


if __name__ == '__main__':
    main()
