#!/usr/bin/env python3
"""layers_search.py: days to 3 sigma for the ordinary X17 search with and without the layer stack (run TAU3).

lnl_x17 lifetime/layers, agent A, 16 Dec 2026.  The reference fit of liquid/sim/cell_nd.py (shapes_nd machinery:
theta x |y| templates, the reference structure, the background-MC floor, response 'LNL calibrated', level
'MM 15° + TOF', all pairs) on the TAU3 tables of one geometry.  cell_nd reads a variant directory with R12 names;
this script builds those directories under $WORK_DATA/x17_facility_search/sel_tau3/search/ (symbolic links, and
filtered copies for the no-hit samples) and writes its results here, in out/ (not in liquid/out).

  python layers_search.py build            # variant directories
  python layers_search.py reach [--halves] [--variants tau3_G0 ...]

Variants: tau3_<geom> (every pair), tau3_<geom>_nohit (only forward pairs with no hit in any layer, the "late decay"
sample; hard threshold NOHIT_KEV).  The X17 table is the tau = 4.9 ps sample; tau3_<geom>_t0 uses the prompt one.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

import layers_an as L

CN, T, SN = L.CN, L.T, L.SN
SEARCH = L.SEL / 'search'
NOHIT_KEV = 30.0
SAMPLES = {'X17_m16.8': 'X17_tau4.9', 'M1_18.15': 'M1_18.15', 'E1_18.15': 'E1_18.15', 'M1_15.1': 'M1_15.1',
           'E1_15.1': 'E1_15.1', 'gam_8Be': 'gam_8Be'}


def _link(src, dst):
    if dst.is_symlink() or dst.exists():
        dst.unlink()
    os.symlink(src, dst)


def _epc_tables(g):
    """the analog and the biased gamma table with '_wfac' in BOTH (two_arm_nd.combine_common keeps only the columns
    that every table has: with the weight in the biased table alone it was dropped, and the biased conversions counted
    at full weight).  cell_nd pools the two by generated photons (weight c / (Na + Nb)), so the per-volume shares of
    layers_an.w_epc become _wfac = A (Na + Nb) / Na for the analog and (1 - A) (Na + Nb) / Nb x bias weight."""
    d = L.SEL / 'epcw' / g
    fa, fb = d / 'TAU3_gam_8Be_sel.npz', d / 'TAU3_epcb_sel.npz'
    d.mkdir(parents=True, exist_ok=True)
    za = dict(np.load(L.SEL / g / fa.name, allow_pickle=True))
    zb = dict(np.load(L.SEL / g / fb.name, allow_pickle=True))
    na, nb = int(za['cnt_n_generated']), int(zb['cnt_n_generated'])
    for z, f, biased in ((za, fa, False), (zb, fb, True)):
        z['th'] = z['reco_c']
        a = L.analog_share(z)
        z['_wfac'] = (1 - a) * (na + nb) / nb * L.bias_weight(z) if biased else a * (na + nb) / na
        del z['th']
        np.savez(f, **z)
    return fa, fb


def _nohit_rows(z, n_layers, cos_min=L.COS_MIN):
    c1, c2 = L._cos_beam(z['c_all1']), L._cos_beam(z['c_all2'])
    m = (np.minimum(c1, c2) > cos_min)
    if n_layers and 'ly_lay_e' in z:
        m &= ~(np.asarray(z['ly_lay_e'], float)[:, :n_layers] > NOHIT_KEV).any(axis=1)
    return m


def _filtered(src, dst, n_layers, cosmic=False):
    z = dict(np.load(src, allow_pickle=True))
    m = _nohit_rows(z, 0 if cosmic else n_layers)
    n = len(m)
    out = {k: (v[m] if isinstance(v, np.ndarray) and v.ndim >= 1 and len(v) == n and not k.startswith(('cnt_', 'sg_'))
               else v) for k, v in z.items()}
    np.savez(dst, **out)
    return int(m.sum()), n


def build(geoms):
    for g in geoms:
        n_layers = L.GEOMS[g][0]
        gd = L.SEL / g
        if not (gd / 'TAU3_X17_tau4.9_sel.npz').exists():
            print(g, 'not combined yet')
            continue
        fa, fb = _epc_tables(g)
        src = lambda t3: fa if t3 == 'gam_8Be' else gd / f'TAU3_{t3}_sel.npz'     # noqa: E731
        for var, x17 in ((f'tau3_{g}', 'X17_tau4.9'), (f'tau3_{g}_t0', 'X17_tau0')):
            d = SEARCH / var
            d.mkdir(parents=True, exist_ok=True)
            for r12, t3 in SAMPLES.items():
                t3 = x17 if r12.startswith('X17') else t3
                _link(src(t3), d / f'R12_{r12}_dome300_bigP_sel.npz')
            _link(fb, d / 'R12epc_gam_8Be_dome300_bigP_sel.npz')
            for f in sorted((L.SEL / 'cosmic_pvt5n').glob('R12_cosmicdisk_any_c*_sel.npz')):
                _link(f, d / f.name)
        if n_layers:
            d = SEARCH / f'tau3_{g}_nohit'
            d.mkdir(parents=True, exist_ok=True)
            for r12, t3 in SAMPLES.items():
                k, n = _filtered(src(t3), d / f'R12_{r12}_dome300_bigP_sel.npz', n_layers)
                print(f'{g} nohit {t3}: {k} of {n} rows')
            k, n = _filtered(fb, d / 'R12epc_gam_8Be_dome300_bigP_sel.npz', n_layers)
            print(f'{g} nohit epcb: {k} of {n} rows')
            for f in sorted((L.SEL / 'cosmic_pvt5n').glob('R12_cosmicdisk_any_c*_sel.npz')):
                _filtered(f, d / f.name, 0, cosmic=True)


def reach(variants, halves, win=(9.0, 16.0)):
    CN.W = SEARCH
    T.LI_UG = L.LI_UG
    CN._STATE['halves'] = halves
    rows = []
    for v in variants:
        t0 = time.time()
        r = CN.task((v, 'dome300', 'all', L.RESP, L.LEVEL, (win,)))
        for x in (r if isinstance(r, list) else [r]):
            x['minutes'] = (time.time() - t0) / 60
            rows.append(x)
            print(v, {k: x.get(k) for k in ('days_floor1', 'days_raw', 'S_win', 'Bbeam_win', 'Bcos_win',
                                            'half_a_floor1', 'half_b_floor1')}, flush=True)
    return rows


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('what', choices=['build', 'reach'])
    ap.add_argument('--geoms', nargs='+', default=list(L.GEOMS))
    ap.add_argument('--variants', nargs='+', default=None)
    ap.add_argument('--halves', action='store_true')
    ap.add_argument('--tag', default='')
    a = ap.parse_args()
    if a.what == 'build':
        build(a.geoms)
        sys.exit(0)
    vs = a.variants or [f'tau3_{g}' for g in a.geoms] + [f'tau3_{g}_nohit' for g in a.geoms if L.GEOMS[g][0]]
    df = pd.DataFrame(reach(vs, a.halves))
    f = L.OUT / f'layers_search{a.tag}{"_halves" if a.halves else ""}.csv'
    df.to_csv(f, index=False)
    print('->', f)
