#!/usr/bin/env python3
"""analyze_gain.py -- gain curves, equal-gain voltages and checks against the measured n_TOF working points.

Inputs: new scans (gas/out/gain/frag/<label>/*.json, 150 um, Saclay pressure) and the existing nTof_x17 scans
(garfield_sim/results/<label>_Saclay_160m.json). Output: gas/out/gain/gain_summary.json, gas/figures/gain_*.png.
"""
import os, sys, json, glob
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gain_mixtures as gm

FIG = os.path.join(gm.HERE, '..', 'figures')
LABELS = {
    'Ar_CO2_97_3': 'Ar/CO$_2$ 97/3', 'Ar_CO2_95_5': 'Ar/CO$_2$ 95/5', 'Ar_CO2_93_7': 'Ar/CO$_2$ 93/7',
    'Ar_CO2_90_10': 'Ar/CO$_2$ 90/10', 'Ar_CO2_80_20': 'Ar/CO$_2$ 80/20', 'Ar_CO2_70_30': 'Ar/CO$_2$ 70/30',
    'Ar_CO2_iC4H10_93_5_2_rP040': 'Ar/CO$_2$/iC$_4$H$_{10}$ 93/5/2 (NSW)',
    'Ar_iC4H10_95_5': 'Ar/iC$_4$H$_{10}$ 95/5', 'Ar_iC4H10_90_10': 'Ar/iC$_4$H$_{10}$ 90/10',
    'Ar_iC4H10_98_2': 'Ar/iC$_4$H$_{10}$ 98/2', 'Ar_iC4H10_80_20': 'Ar/iC$_4$H$_{10}$ 80/20',
    'Ar_CF4_iC4H10_88_10_2': 'Ar/CF$_4$/iC$_4$H$_{10}$ 88/10/2',
}
# (the nTof Ar_CF4_iC4H10_88_10_2 Saclay scan is left out: it gives G ~ 30 at 440 V, far from the 470-540 V the
#  chambers ran at, so that table is not a usable gain curve)
EXIST = ['Ar_iC4H10_95_5', 'Ar_iC4H10_90_10', 'Ar_iC4H10_98_2', 'Ar_iC4H10_80_20', 'Ar_CO2_70_30',
         'Ar_CO2_iC4H10_93_5_2_rP030', 'Ar_CO2_iC4H10_93_5_2_rP040', 'Ar_CO2_iC4H10_93_5_2_rP050']
MIN_N = 100  # events for a point to enter a fit


def load_new(label):
    pts = {}
    if not os.path.isdir(os.path.join(gm.OUT, 'frag', label)):
        return load_existing(label)
    for f in glob.glob(os.path.join(gm.OUT, 'frag', label, '*.json')):
        d = json.load(open(f))
        p = pts.setdefault(d['V'], dict(g=[], att=0))
        p['g'] += d['gains']; p['att'] += d['n_att']
    return pts


def load_existing(label):
    f = os.path.join(gm.NTOF_GARFIELD, 'results', f'{label}_Saclay_160m.json')
    if not os.path.exists(f):
        return {}
    d = json.load(open(f))
    return {v: dict(g=g, att=a) for v, g, a in zip(d['voltages'], d['gain_raw'], d['n_attached'])}


def curve(pts):
    V, G, E, N, R = [], [], [], [], []
    for v in sorted(pts):
        g = np.asarray(pts[v]['g'], float)
        n = len(g) + pts[v]['att']
        if n < MIN_N or len(g) < 2:
            continue
        m = g.sum() / n                      # mean over all seed electrons (attached ones give 0)
        V.append(v); G.append(m); N.append(n)
        E.append(g.std() / np.sqrt(n) / m)   # relative error on the mean
        R.append(g.std() / g.mean())         # single-electron relative rms
    return np.array(V, float), np.array(G), np.array(E), np.array(N), np.array(R)


def fit(V, G, E):
    """ln G = a + b V + c V^2, weighted."""
    w = 1 / np.maximum(E, 0.01)
    return np.polyfit(V, np.log(G), 2, w=w)


def v_at(p, g, lo, hi):
    vs = np.linspace(lo - 40, hi + 40, 4001)
    lg = np.polyval(p, vs)
    i = np.searchsorted(lg, np.log(g))
    if i <= 0 or i >= len(vs):
        return None, True
    v = vs[i]
    return float(v), not (lo <= v <= hi)


def main():
    out = {}
    curves = {}
    for lab in list(dict.fromkeys(list(gm.NEW) + EXIST)):
        pts = load_new(lab)
        V, G, E, N, R = curve(pts)
        if len(V) < 3:
            print(f'{lab}: only {len(V)} points, skipped'); continue
        p = fit(V, G, E)
        curves[lab] = (V, G, E, p)
        res = dict(V=V.tolist(), G=G.tolist(), relerr=E.tolist(), n=N.tolist(), rms_rel=R.tolist(), fit=p.tolist())
        for g in (5e3, 1e4, 2e4, 4e4):
            v, ext = v_at(p, g, V.min(), V.max())
            if v is not None:
                slope = 2 * p[0] * v + p[1]        # d lnG / dV
                res[f'G{g:.0e}'] = dict(V=round(v, 1), extrapolated=ext, efold_V=round(1 / slope, 1),
                                        double_V=round(np.log(2) / slope, 1))
        out[lab] = res
        k = res.get('G1e+04', {})
        print(f"{lab:32s} V(G=1e4)={k.get('V')}{'*' if k.get('extrapolated') else ''}  "
              f"doubling {k.get('double_V')} V  span {V.min():.0f}-{V.max():.0f}  n_min={N.min()}")
    # equal-gain voltage relative to Ar/iC4H10 95/5 (measured n_TOF working point 480-485 V)
    ref = out.get('Ar_iC4H10_95_5')
    print('\nDelta V to Ar/iC4H10 95/5 at equal gain:')
    for lab, r in out.items():
        row = []
        for g in ('G1e+04', 'G2e+04', 'G4e+04'):
            if g in r and g in ref:
                row.append(f"{g[1:]}: {r[g]['V'] - ref[g]['V']:+6.1f}{'*' if r[g]['extrapolated'] else ' '}")
        print(f'  {lab:32s} ' + '  '.join(row))
        for g in ('G1e+04', 'G2e+04', 'G4e+04'):
            if g in r and g in ref:
                r[g]['dV_vs_ArIso95_5'] = round(r[g]['V'] - ref[g]['V'], 1)
    out['_nsw'] = nsw_calibration(out)
    out['_ntof'] = ntof_check(out)
    json.dump(out, open(os.path.join(gm.OUT, 'gain_summary.json'), 'w'), indent=1)
    plot(curves, out)


TERN = 'Ar_CO2_iC4H10_93_5_2_rP{:03d}'
NSW_DV = 55.0     # ATLAS NSW, 128 um: equal gain at 570 V (Ar/CO2 93/7) and 515 V (93/5/2) (Vogel, PoS EPS-HEP2021 757)


def nsw_calibration(out):
    """Penning r of the ternary that reproduces the NSW 55 V, at 128 um; then the ternary's voltage at 150 um."""
    res = {}
    for g in ('G1e+04', 'G2e+04'):
        ref = out.get('Ar_CO2_93_7_g128', {}).get(g)
        if not ref:
            continue
        rs, dv = [], []
        for r in (10, 20, 30, 40):
            t = out.get(TERN.format(r) + '_g128', {}).get(g)
            if t:
                rs.append(r / 100); dv.append(ref['V'] - t['V'])
        if len(rs) < 2:
            continue
        rcal = float(np.interp(NSW_DV, dv, rs))          # dv rises with r
        rs150, v150 = [], []
        for r in (5, 10, 20, 30, 40, 50):
            t = out.get(TERN.format(r), {}).get(g)
            if t:
                rs150.append(r / 100); v150.append(t['V'])
        v_t = float(np.interp(rcal, rs150, v150))
        v_937 = out['Ar_CO2_93_7'][g]['V']
        v_955 = out['Ar_iC4H10_95_5'][g]['V']
        # the same r band as the NSW number allows: +-10 V on the 55 V
        rlo, rhi = float(np.interp(NSW_DV - 10, dv, rs)), float(np.interp(NSW_DV + 10, dv, rs))
        res[g] = dict(r_dV128=dict(zip(rs, [round(x, 1) for x in dv])), r_cal=round(rcal, 3),
                      r_band=[round(rlo, 3), round(rhi, 3)],
                      V150_tern=round(v_t, 1), V150_tern_band=[round(float(np.interp(rhi, rs150, v150)), 1),
                                                                round(float(np.interp(rlo, rs150, v150)), 1)],
                      V150_93_7=v_937, dV150_93_7_minus_tern=round(v_937 - v_t, 1),
                      dV150_tern_minus_ArIso95_5=round(v_t - v_955, 1),
                      dV150_93_7_minus_ArIso95_5=round(v_937 - v_955, 1))
        print(f'NSW calibration {g}: dV128(r)={res[g]["r_dV128"]} -> r={rcal:.3f} [{rlo:.3f},{rhi:.3f}]; '
              f'150 um: ternary {v_t:.0f} V, 93/7 {v_937:.0f} V, 95/5 {v_955:.0f} V')
    return res


# n_TOF July 2026, same chambers (A, B, C; D runs 10-30 V lower), mesh set values while running (CERN, ~720 Torr)
NTOF_MEAS = {'Ar_iC4H10_95_5': (460, 490), 'Ar_iC4H10_90_10': (525, 560), 'Ar_iC4H10_80_20': (650, 700),
             'Ar_CO2_70_30': (680, 790)}


def ntof_check(out):
    res = {}
    ref = out['Ar_iC4H10_95_5']
    for lab, (lo, hi) in NTOF_MEAS.items():
        if lab not in out or 'G1e+04' not in out[lab]:
            continue
        dv = {g: round(out[lab][g]['V'] - ref[g]['V'], 1) for g in ('G1e+04', 'G2e+04') if g in out[lab]}
        res[lab] = dict(measured=[lo, hi], measured_minus_95_5=[lo - 490, hi - 460], sim_dV=dv)
        print(f'n_TOF check {lab:28s} measured {lo}-{hi} V (95/5: 460-490), sim dV vs 95/5: {dv}')
    return res


BLUE, ORANGE, AQUA, YELLOW = '#257de0', '#f47230', '#00b894', '#f2a600'
INK, INK2, GRID = '#1f1f1f', '#6b6b6b', '#e6e6e6'
ANCHOR = (460, 490)   # Ar/iC4H10 95/5 mesh set values at n_TOF, chambers A-C (July 2026)


def _style(ax):
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    for sp in ('left', 'bottom'):
        ax.spines[sp].set_color('#bdbdbd')
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(color=GRID, lw=0.8, which='major'); ax.set_axisbelow(True)


def plot(curves, out):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ev = lambda lab, vv: np.exp(np.polyval(curves[lab][3], vv))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 5.0), gridspec_kw=dict(width_ratios=[1.75, 1]))
    # --- A: gain against mesh voltage, 150 um
    for lab in ('Ar_CO2_97_3', 'Ar_CO2_95_5', 'Ar_CO2_90_10', 'Ar_CO2_80_20'):
        V = curves[lab][0]; vv = np.linspace(V.min(), V.max(), 100)
        ax.plot(vv, ev(lab, vv), color='#b5b5b5', lw=1.3, zorder=2)
    ax.text(537, ev('Ar_CO2_97_3', 540), '97/3, 95/5 ', fontsize=8, color=INK2, ha='right', va='center')
    ax.text(723, ev('Ar_CO2_80_20', 720), ' 80/20', fontsize=8, color=INK2, ha='left', va='center')
    lo, hi = 'Ar_CO2_iC4H10_93_5_2_rP010', 'Ar_CO2_iC4H10_93_5_2_rP030'
    series = [('Ar_iC4H10_95_5', BLUE, '-', 'Ar/iC$_4$H$_{10}$ 95/5\n(n_TOF gas)'),
              ('Ar_CO2_iC4H10_93_5_2_rP020', ORANGE, '-', 'NSW 93/5/2\n(r = 0.2, fitted to ATLAS)'),
              ('Ar_CO2_iC4H10_93_5_2_rP040', ORANGE, ':', 'NSW 93/5/2, r = 0.4\n(old guess)'),
              ('Ar_CO2_93_7', AQUA, '-', 'Ar/CO$_2$ 93/7'),
              ('Ar_CO2_70_30', YELLOW, '-', 'Ar/CO$_2$ 70/30\n(n_TOF runs 1-4)')]
    for lab, c, ls, t in series:
        V, G, E, p = curves[lab]
        sel = V >= 380
        ax.errorbar(V[sel], G[sel], yerr=G[sel] * E[sel], fmt='o', ms=3.5, color=c, mec='white', mew=0.6,
                    elinewidth=1, zorder=4)
        vv = np.linspace(V[sel].min(), V[sel].max(), 200)
        ax.plot(vv, ev(lab, vv), ls, color=c, lw=2, zorder=3)
    lbl = {'Ar_iC4H10_95_5': (412, 2.0e3, 'left'), 'Ar_CO2_iC4H10_93_5_2_rP020': (588, 2.6e4, 'left'),
           'Ar_CO2_iC4H10_93_5_2_rP040': (470, 5.0e4, 'right'), 'Ar_CO2_93_7': (668, 4.8e4, 'left'),
           'Ar_CO2_70_30': (745, 6e3, 'left')}
    for lab, c, ls, t in series:
        x, y, ha = lbl[lab]
        ax.text(x, y, t, color=INK, fontsize=8.5, ha=ha, va='center')
    ax.axhspan(1e4, 4e4, color='#f3f3f3', zorder=0)
    ax.text(795, 1.25e4, 'n_TOF working gain\n(simulated scale)', fontsize=8, color=INK2, ha='right')
    ax.set_yscale('log'); ax.set_ylim(1e3, 1.2e5); ax.set_xlim(380, 800)
    ax.set_xlabel('mesh voltage (V), 150 µm gap, 746 Torr', color=INK, fontsize=10)
    ax.set_ylabel('simulated gain (Garfield++)', color=INK, fontsize=10)
    ax.set_title('A. Gain against mesh voltage (grey: other Ar/CO$_2$ mixtures)', loc='left', fontsize=10.5, color=INK)
    _style(ax)
    # --- B: the Penning calibration of the NSW gas on the ATLAS 55 V
    cal = out['_nsw']['G1e+04']
    r = np.array([float(k) for k in cal['r_dV128']]); dv = np.array(list(cal['r_dV128'].values()))
    bx.axhspan(NSW_DV - 10, NSW_DV + 10, color='#fde3d6', zorder=0)
    bx.axhline(NSW_DV, color=ORANGE, lw=1, ls='--')
    bx.text(0.405, NSW_DV + 13, 'ATLAS NSW: 570 V vs 515 V', fontsize=8.5, color=INK, ha='right')
    bx.plot(r, dv, '-o', color=INK, ms=6, mec='white', mew=1, lw=1.6, zorder=3)
    bx.axvline(cal['r_cal'], color=INK2, lw=1, ls=':')
    bx.text(cal['r_cal'] + 0.01, -5, f"r = {cal['r_cal']:.2f}", fontsize=9, color=INK)
    bx.set_xlabel('Penning transfer probability r in 93/5/2', color=INK, fontsize=10)
    bx.set_ylabel('V(93/7) − V(93/5/2) at equal gain (V)', color=INK, fontsize=10)
    bx.set_title('B. Calibration at 128 µm (NSW gap), G = 10$^4$', loc='left', fontsize=10.5, color=INK)
    bx.set_xlim(0.05, 0.45); bx.set_ylim(-25, 160)
    _style(bx)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'gain_vs_V.png'), dpi=150)
    print('wrote', os.path.join(FIG, 'gain_vs_V.png'))
    ladder(out)


def ladder(out):
    """Predicted mesh voltage on our chambers at the n_TOF working gain: 95/5 set value + simulated equal-gain shift."""
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    g = 'G2e+04'
    ref = out['Ar_iC4H10_95_5'][g]['V']
    cal = out['_nsw'][g]
    rows = [('Ar/iC$_4$H$_{10}$ 95/5', 0.0, None, BLUE, (460, 490)),
            ('Ar/iC$_4$H$_{10}$ 90/10', out['Ar_iC4H10_90_10'][g]['V'] - ref, None, BLUE, (525, 560)),
            ('Ar/iC$_4$H$_{10}$ 80/20', out['Ar_iC4H10_80_20']['G1e+04']['V'] - out['Ar_iC4H10_95_5']['G1e+04']['V'],
             None, BLUE, (650, 700)),
            ('NSW 93/5/2 (r = 0.21, fitted)', cal['V150_tern'] - ref,
             (cal['V150_tern_band'][0] - ref, cal['V150_tern_band'][1] - ref), ORANGE, None),
            ('NSW 93/5/2 (r = 0.4, old guess)', out['Ar_CO2_iC4H10_93_5_2_rP040'][g]['V'] - ref, None, '#f9b591', None),
            ('Ar/CO$_2$ 97/3', out['Ar_CO2_97_3'][g]['V'] - ref, None, AQUA, None),
            ('Ar/CO$_2$ 93/7', out['Ar_CO2_93_7'][g]['V'] - ref, None, AQUA, None),
            ('Ar/CO$_2$ 90/10', out['Ar_CO2_90_10'][g]['V'] - ref, None, AQUA, None),
            ('Ar/CO$_2$ 80/20', out['Ar_CO2_80_20'][g]['V'] - ref, None, AQUA, None),
            ('Ar/CO$_2$ 70/30', out['Ar_CO2_70_30']['G1e+04']['V'] - out['Ar_iC4H10_95_5']['G1e+04']['V'],
             None, AQUA, (680, 790))]
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    a0, a1 = ANCHOR
    for i, (name, dv, band, c, meas) in enumerate(rows):
        y = len(rows) - 1 - i
        lo, hi = a0 + dv, a1 + dv
        if band:
            lo, hi = a0 + band[0], a1 + band[1]
        ax.plot([lo, hi], [y, y], color=c, lw=7, solid_capstyle='round', alpha=0.9, zorder=3)
        if hi > 740:
            ax.text(lo - 8, y, f'{lo:.0f}–{hi:.0f} V', va='center', ha='right', fontsize=8.5, color=INK)
        else:
            ax.text(hi + 8, y, f'{lo:.0f}–{hi:.0f} V', va='center', fontsize=8.5, color=INK)
        if meas:
            ax.plot(meas, [y - 0.28] * 2, color=INK, lw=2, zorder=4)
            ax.plot(meas, [y - 0.28] * 2, '|', color=INK, ms=7, zorder=4)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=9, color=INK)
    ax.axvline(790, color=INK2, lw=1, ls='--')
    ax.text(788, len(rows) - 0.6, 'highest mesh voltage\nheld at n_TOF (790 V, 70/30)', fontsize=8, color=INK2,
            ha='right', va='top')
    ax.plot([], [], color=INK, lw=2, label='measured at n_TOF, July 2026 (set values, chambers A–C)')
    ax.plot([], [], color='#9c9c9c', lw=7, label='predicted: 95/5 working point + simulated equal-gain shift')
    ax.legend(loc='upper center', bbox_to_anchor=(0.45, -0.13), ncol=2, fontsize=8, frameon=False)
    ax.set_xlim(430, 830)
    ax.set_xlabel('mesh voltage for the n_TOF working gain (V), 150 µm gap', fontsize=10, color=INK)
    ax.set_title('Mesh voltage our chambers need in each gas', loc='left', fontsize=10.5, color=INK)
    _style(ax); ax.grid(axis='y', visible=False)
    fig.tight_layout(); fig.savefig(os.path.join(FIG, 'gain_ladder.png'), dpi=150)
    print('wrote', os.path.join(FIG, 'gain_ladder.png'))


if __name__ == '__main__':
    main()
