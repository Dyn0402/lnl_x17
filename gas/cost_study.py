#!/usr/bin/env python3
"""cost_study.py -- what the Micromegas gas costs, against what it does (gas/COST_STUDY.md, 8 Dec 2026).

Three parts:
  1. Prices: the CERN store (checked on EDH on 8 Dec 2026) and the supply options built from them
     (premixed bottles, a bank of bottles, or our own mixer fed by pure gases).
  2. Performance: v, D_T and the spread of v over a water band at 1000 / 1200 V on the drift, from the Magboltz
     tables of GAS_STUDY.md (gas/out/tables, read through analyze.py).
  3. Cost against the gas volume (whole bottles plus the mixer hardware), the volumes of slot 1 and slot 2, and the
     water we expect against the flow.
Writes gas/out/cost_options.csv, gas/out/cost_perf.csv, gas/out/cost_scenarios.csv and three figures in gas/figures/.
System python3 (numpy, matplotlib).
"""
import os, sys, csv, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'magboltz'))
import analyze as A                    # noqa: E402
from mixtures import BASES, flammability  # noqa: E402

EUR_PER_CHF = 1.07          # as in the budget (planning/test_items.py: CHF 547 x 1.07)
RESIDUAL = 0.10             # a bottle is changed with ~10 % left in it (regulator inlet, a safe change-over)

# ---------------------------------------------------------------------------------------------------------------
# 1. CERN store prices, read on EDH on 8 Dec 2026 (catalogue "last updated" dates 2025-08 to 2026-09).
#    SCEM -> (what, CHF per unit, content per unit, unit of content). Pure gases in kg are converted at 15 C, 1 atm.
# ---------------------------------------------------------------------------------------------------------------
M3_PER_KG = {'co2': 0.535, 'ic4h10': 0.40, 'c2h6': 0.79}   # gas volume per kg at 15 C (real-gas densities ~1.87, ~2.5, ~1.27 kg/m3)
STORE = {
    # premixes, 50 L bottles unless said
    '61.03.05.309.8': ('Ar/CO2/iC4H10 93/5/2, 50 L, 107.5 bar', 546.77, 5.5, 'm3'),
    '61.03.05.311.8': ('Ar/CO2/iC4H10 93/5/2, bank of 12 x 50 L, 96.5 bar', 1788.00, 60.0, 'm3'),
    '61.00.05.001.2': ('Ar/CH4/CO2 93/5/2, 50 L, 150 bar', 581.74, 10.0, 'm3'),
    '61.02.05.018.7': ('Ar/CH4 95/5 (P5)', 197.20, 7.5, 'm3'),
    '61.01.05.007.6': ('Ar/CH4 90/10 (P10)', 169.03, 7.5, 'm3'),
    '61.01.05.016.5': ('Ar/CO2 93/7, class 1', 169.03, 7.5, 'm3'),
    '61.03.05.007.4': ('Ar/CO2 93/7, class 3', 271.47, 7.5, 'm3'),
    '61.00.05.006.2': ('Ar/CO2 92/8, 30 L, 300 bar (grade not given)', 48.66, 8.7, 'm3'),
    '61.00.05.004.5': ('Ar/CO2 97.5/2.5, 10 L, 200 bar', 225.37, 2.1, 'm3'),
    '61.02.05.009.8': ('Ar/CO2 90/10 (Ar 4.8, CO2 4.8)', 302.40, 7.5, 'm3'),
    '61.00.05.001.8': ('Ar/CO2 82/18 (Ar 4.6, CO2 3.0; welding grade)', 62.40, 12.0, 'm3'),
    '61.03.05.002.9': ('Ar/CO2 80/20 (Ar 4.8, CO2 4.8)', 271.47, 10.35, 'm3'),
    '61.02.05.020.3': ('Ar/iC4H10 98/2', 288.11, 5.45, 'm3'),
    # pure gases for a mixer
    '60.02.20.149.0': ('Ar 4.8, 50 L, 200 bar', 76.80, 10.6, 'm3'),
    '60.02.20.150.2': ('Ar 4.8, bank of 12 x 50 L', 622.08, 127.2, 'm3'),
    '60.04.15.105.8': ('CO2 4.8, 50 L, 30 kg', 120.00, 30.0, 'kg'),
    '60.26.80.550.2': ('iC4H10 3.5, 50 L, 24.5 kg', 371.96, 24.5, 'kg'),
    '60.26.80.535.6': ('iC4H10 3.5, 10 L, 5 kg', 253.44, 5.0, 'kg'),
    '60.36.30.600.7': ('CH4 4.5, 50 L, 12 m3', 216.21, 12.0, 'm3'),
}


def m3_of(scem, comp=None):
    what, chf, q, unit = STORE[scem]
    return q if unit == 'm3' else q * M3_PER_KG[comp]


def chf_per_m3(scem, comp=None):
    return STORE[scem][1] / m3_of(scem, comp)


# Pure-gas sources for the mixer: component -> list of SCEM (the cheapest whole-bottle combination is used)
PURE = {'ar': ['60.02.20.149.0'], 'co2': ['60.04.15.105.8'], 'ic4h10': ['60.26.80.535.6', '60.26.80.550.2'],
        'ch4': ['60.36.30.600.7']}

# Mixer hardware (EUR). Filled from the 8 Dec price search (COST_STUDY.md section 5); lo / central / hi.
CAPEX = {
    # Ar + CO2: 2 Alicat MC ($1,705 each, ~EUR 3.0k), 2 two-stage regulators (~EUR 0.7k), solenoids and check valves
    # (~EUR 0.5k), fittings, mixing volume, supply and readout (~EUR 0.5-1k, est.); high = MKS GE50A (EUR 2,040 each)
    'mix2': (4500, 5000, 6000),
    # Ar + CO2 + iC4H10: 3 MFCs (~EUR 4.5k) + the above (~EUR 1.5-2.5k) + flammable-gas parts: isobutane regulator
    # (EUR 0.4-0.9k), flashback arrestor (EUR 0.15k), fixed LEL detector (EUR 0.7-1.2k), cabinet (EUR 2.1-2.4k).
    # Low = a wall bracket instead of the cabinet. Not included: LNL safety file labour, ATEX-rated parts if required.
    'mix3': (6500, 9000, 11000),
}
# what the mixer replaces in the plan: the electronic MFC upgrade (gas_mfc + gas_mfcpsu, ~EUR 1.26k)
CAPEX_CREDIT = 1260

# Supply options: key -> dict(label, gas (BASES key), kind, scem or recipe, capex key, notes)
OPTIONS = [
    dict(key='pre_iso', label='93/5/2 isobutane premix, 50 L', gas='ArCO2Iso_93_5_2', kind='premix', scem='61.03.05.309.8'),
    dict(key='bank_iso', label='93/5/2 isobutane premix, bank (CERN only)', gas='ArCO2Iso_93_5_2', kind='premix', scem='61.03.05.311.8'),
    dict(key='pre_ch4', label='Ar/CH4/CO2 93/5/2 premix', gas='ArCH4CO2_93_5_2', kind='premix', scem='61.00.05.001.2'),
    dict(key='pre_9307', label='Ar/CO2 93/7 premix (class 1)', gas='ArCO2_93_7', kind='premix', scem='61.01.05.016.5'),
    dict(key='pre_9208', label='Ar/CO2 92/8 premix, 30 L', gas='ArCO2_92_8', kind='premix', scem='61.00.05.006.2'),
    dict(key='pre_9010', label='Ar/CO2 90/10 premix', gas='ArCO2_90_10', kind='premix', scem='61.02.05.009.8'),
    dict(key='pre_8218', label='Ar/CO2 82/18 premix (welding grade)', gas='ArCO2_82_18', kind='premix', scem='61.00.05.001.8'),
    dict(key='mix_iso', label='own mixer: Ar + CO2 + iC4H10 (93/5/2)', gas='ArCO2Iso_93_5_2', kind='mix', capex='mix3'),
    dict(key='mix_ch4', label='own mixer: Ar + CO2 + CH4 (93/5/2)', gas='ArCH4CO2_93_5_2', kind='mix', capex='mix3'),
    dict(key='pre_9753', label='Ar/CO2 97.5/2.5 premix, 10 L (as 97/3)', gas='ArCO2_97_3', kind='premix', scem='61.00.05.004.5'),
    dict(key='mix_co2', label='own mixer: Ar + CO2 (97/3 shown)', gas='ArCO2_97_3', kind='mix', capex='mix2'),
]


def comps(gas):
    return dict(BASES[gas][0])


def mix_cost_chf(gas, V):
    """CHF of pure gas for V m3 of mixture, in whole bottles of the cheapest combination, with RESIDUAL left over."""
    tot = 0.0
    for c, f in comps(gas).items():
        need = V * f / 100.0 * (1 + RESIDUAL)
        best = None
        for s in PURE[c]:
            n = max(1, math.ceil(need / m3_of(s, c)))
            cost = n * STORE[s][1]
            best = cost if best is None else min(best, cost)
        tot += best
    return tot


def mix_marginal_chf_per_m3(gas):
    """CHF per m3 of mixture at large volume (the 50 L bottles)."""
    return sum(f / 100.0 * min(chf_per_m3(s, c) for s in PURE[c][-1:]) for c, f in comps(gas).items())


def option_cost_eur(o, V, capex_pt=1, credit=True):
    """EUR for V m3 through option o: whole bottles (+ the mixer hardware, less the MFC upgrade it replaces)."""
    if V <= 0:
        return 0.0
    if o['kind'] == 'premix':
        cap = m3_of(o['scem'])
        n = math.ceil(V * (1 + RESIDUAL) / cap)
        return n * STORE[o['scem']][1] * EUR_PER_CHF
    hw = CAPEX[o['capex']][capex_pt] - (CAPEX_CREDIT if credit else 0)
    return mix_cost_chf(o['gas'], V) * EUR_PER_CHF + hw


def option_per_m3_chf(o):
    return chf_per_m3(o['scem']) if o['kind'] == 'premix' else mix_marginal_chf_per_m3(o['gas'])


# ---------------------------------------------------------------------------------------------------------------
# 2. Performance from the Magboltz tables (same conventions as voltage_plots.py: mesh at ground, E = V / gap)
# ---------------------------------------------------------------------------------------------------------------
GAP_MID_CM = 0.5 * (2.80 + 3.13)
VOLTS = (700.0, 1000.0, 1200.0)
W_REF = 0.25                       # % water at which v and D_T are quoted (middle of the 0.1-0.5 % band)
BANDS_W = [(0.1, 0.5), (0.5, 1.0)]
PERF_GASES = ['ArCO2Iso_93_5_2', 'ArCO2Iso_96.5_2_1.5', 'ArCO2Iso_94_4_2', 'ArCH4CO2_93_5_2', 'ArCH4CO2_94_4_2',
              'ArCO2_97_3', 'ArCO2_95_5', 'ArCO2_93_7', 'ArCO2_92_8', 'ArCO2_90_10', 'ArCO2_82_18', 'ArCO2_80_20']


def load_curves():
    C = {}
    for k, d in A.load().items():
        if d.get('o2_ppm', 0) or 'T' in k.split('__')[1]:
            continue
        C[k] = A.curves(d, e_max=600.0)
        C[k]['_w'] = d['water_pct']; C[k]['_b'] = d['base']
    return C


def perf(C, gas, V):
    ws = sorted(c['_w'] for c in C.values() if c['_b'] == gas)
    if not ws:
        return None
    E = V / GAP_MID_CM
    v = np.array([A.at(C[f'{gas}__w{w:g}'], 'v', E) for w in ws])
    dT = np.array([A.at(C[f'{gas}__w{w:g}'], 'dT', E) for w in ws]) * 1e4
    out = dict(gas=gas, V=V, E=round(E, 1), v=float(np.interp(W_REF, ws, v)), dT=float(np.interp(W_REF, ws, dT)),
               n_water=len(ws))
    for lo, hi in BANDS_W:
        vv = np.interp(np.linspace(lo, hi, 21), ws, v)
        out[f'spread_{lo:g}_{hi:g}'] = float((vv.max() - vv.min()) / vv.mean() * 100)
    out['t_drift_ns'] = 31300.0 / out['v']   # ns across B's 31.3 mm gap
    return out


# ---------------------------------------------------------------------------------------------------------------
# 3. Volumes (m3). Slot 1 from planning/test_items.py gas_run; slot 2 an estimate (four chambers in parallel).
# ---------------------------------------------------------------------------------------------------------------
SCEN = [
    # name, central, lo, hi, basis
    ('slot 1: LNL run', 5.3, 3.8, 8.4, '4-10 L/h (central 6) x ~770 h at LNL + 0.7 m3 flush (test_items.py gas_run)'),
    ('slot 1: CEA bench (gas check M5 + cosmic bench)', 5.5, 4.0, 8.0, 'the 1 bottle of the budget; ~6 L/h x 6-8 weeks'),
    ('slot 2: CEA preparation, 4 chambers', 12.0, 6.0, 18.0, 'estimate: 12 L/h x 500-1500 h'),
    ('slot 2: LNL run, 4 chambers', 29.0, 18.0, 44.0, 'estimate: 4 x 3-5 L/h (16 central) x 1500-2200 h (install, cosmics, 23-80 beam days as built)'),
]


def main():
    os.makedirs(A.FIG, exist_ok=True)
    C = load_curves()

    # --- options table
    rows = []
    for o in OPTIONS:
        g = comps(o['gas']); l, r, ok = flammability(BASES[o['gas']][0])
        flam_on_site = o['kind'] == 'mix' and any(k in g for k in ('ic4h10', 'ch4'))
        rows.append(dict(key=o['key'], label=o['label'], gas=o['gas'], chf_per_m3=round(option_per_m3_chf(o), 1),
                         eur_per_m3=round(option_per_m3_chf(o) * EUR_PER_CHF, 1),
                         mixture_non_flammable=ok, flammable_bottle_on_site=flam_on_site,
                         capex_eur=CAPEX[o['capex']][1] if o['kind'] == 'mix' else 0))
    with open(os.path.join(A.OUT, 'cost_options.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f"{r['label']:45s} CHF {r['chf_per_m3']:6.1f}/m3  EUR {r['eur_per_m3']:6.1f}/m3  capex {r['capex_eur']}")

    # --- performance table
    P = []
    for g in PERF_GASES:
        for V in VOLTS:
            p = perf(C, g, V)
            if p:
                P.append(p)
    with open(os.path.join(A.OUT, 'cost_perf.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(P[0])); w.writeheader()
        for p in P:
            w.writerow({k: (round(v, 2) if isinstance(v, float) else v) for k, v in p.items()})
    print('\nperformance at 0.25 % water (mid gap):')
    for p in P:
        print(f"{p['gas']:22s} {p['V']:5.0f} V  v {p['v']:5.1f}  D_T {p['dT']:4.0f}  spread 0.1-0.5 {p['spread_0.1_0.5']:5.1f} %"
              f"  0.5-1 {p['spread_0.5_1']:5.1f} %  t_drift {p['t_drift_ns']:5.0f} ns  (n_w {p['n_water']})")

    # --- scenarios
    vol = {'slot 1': sum(s[1] for s in SCEN[:2]), 'slot 1 lo': sum(s[2] for s in SCEN[:2]), 'slot 1 hi': sum(s[3] for s in SCEN[:2])}
    vol['slots 1+2'] = sum(s[1] for s in SCEN); vol['slots 1+2 lo'] = sum(s[2] for s in SCEN); vol['slots 1+2 hi'] = sum(s[3] for s in SCEN)
    print('\nvolumes (m3):', {k: round(v, 1) for k, v in vol.items()})
    S = []
    for o in OPTIONS:
        d = dict(option=o['label'])
        for k in ('slot 1', 'slots 1+2', 'slots 1+2 hi'):
            d[k] = round(option_cost_eur(o, vol[k]))
        S.append(d)
    with open(os.path.join(A.OUT, 'cost_scenarios.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(S[0])); w.writeheader(); w.writerows(S)
    print('\nEUR by scenario (bottles + mixer hardware - MFC upgrade credit):')
    for d in S:
        print(f"{d['option']:45s} slot1 {d['slot 1']:7d}  1+2 {d['slots 1+2']:7d}  1+2 hi {d['slots 1+2 hi']:7d}")
    # break-even volume of each mixer against each premix
    print('\nbreak-even volume (m3), mixer vs premix:')
    Vs = np.arange(1, 400.5, 0.5)
    for m in [o for o in OPTIONS if o['kind'] == 'mix']:
        for p in [o for o in OPTIONS if o['kind'] == 'premix']:
            cm = np.array([option_cost_eur(m, v) for v in Vs]); cp = np.array([option_cost_eur(p, v) for v in Vs])
            idx = np.where(cm < cp)[0]
            # the first volume from which the mixer stays cheaper
            be = next((Vs[i] for i in idx if np.all(cm[i:] <= cp[i:] + 1e-9)), None)
            print(f"  {m['label']:42s} vs {p['label']:42s}: {be if be else '> 400'}")
    figures(C, P, vol)


# ---------------------------------------------------------------------------------------------------------------
# figures
# ---------------------------------------------------------------------------------------------------------------
# reference palette (dataviz skill), categorical slots in fixed order
PAL = ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647']
FAM = {'ArCO2Iso': ('Ar/CO₂/iC₄H₁₀', PAL[1]), 'ArCH4CO2': ('Ar/CH₄/CO₂', PAL[0]), 'ArCO2_': ('Ar/CO₂', PAL[2])}
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'


def fam(g):
    for p, v in FAM.items():
        if g.startswith(p):
            return v
    return ('other', '#999999')


def short(g):
    return g.split('_', 1)[1].replace('_', '/')


def style(ax):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color('#bbbbbb')
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)


NAME = {'pre_iso': 'iC₄H₁₀ 93/5/2', 'bank_iso': 'bank', 'pre_ch4': 'CH₄ 93/5/2', 'pre_9307': '93/7',
        'pre_9208': '92/8', 'pre_9010': '90/10', 'pre_8218': '82/18', 'pre_9753': '97.5/2.5 (10 L)',
        'mix_iso': 'iC₄H₁₀ 93/5/2 mixed', 'mix_ch4': 'CH₄ 93/5/2 mixed', 'mix_co2': '97/3 mixed'}
# label offsets in points (dx, dy); per (key, V) where the two panels differ
OFFS = {'mix_ch4': (7, 3), 'mix_co2': (7, -10), ('mix_co2', 1200.0): (7, 3), ('mix_ch4', 1200.0): (7, -10),
        'pre_9307': (-7, 4), ('pre_9010', 1000.0): (7, -10), 'pre_9753': (-7, -10), 'pre_ch4': (7, -3),
        'pre_iso': (0, -12), 'bank_iso': (0, 7), 'mix_iso': (0, 7), ('mix_iso', 1200.0): (0, -12)}


def figures(C, P, vol):
    # (1) cost per m3 against the stability and the diffusion, at 1000 V and 1200 V
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.0))
    pts = [o for o in OPTIONS]
    Pk = {(p['gas'], p['V']): p for p in P}
    for ax, V in zip(axs, (1000.0, 1200.0)):
        style(ax)
        for o in pts:
            p = Pk.get((o['gas'], V))
            if not p:
                continue
            name, col = fam(o['gas'])
            x = option_per_m3_chf(o) * EUR_PER_CHF
            mk = {'premix': 'o', 'mix': 's'}[o['kind']]
            if o['key'] == 'bank_iso':
                mk = 'D'
            ax.scatter(x, p['spread_0.1_0.5'], s=70, marker=mk, color=col, edgecolor='white', lw=1.5, zorder=3)
            txt = NAME[o['key']]
            dx, dy = OFFS.get((o['key'], V), OFFS.get(o['key'], (7, -3)))
            ax.annotate(f"{txt} · D_T {p['dT']:.0f}", (x, p['spread_0.1_0.5']), xytext=(dx, dy), textcoords='offset points',
                        fontsize=7, color=INK, ha='right' if dx < 0 else 'center' if dx == 0 else 'left')
        ax.set_xscale('log'); ax.set_xlim(3, 300)
        ax.set_xticks([5, 10, 20, 50, 100, 200]); ax.set_xticklabels(['5', '10', '20', '50', '100', '200'])
        ax.set_ylim(0, 40)
        ax.set_xlabel('gas cost (€ per m³; mixer: pure gases only, no hardware)', fontsize=9, color=INK)
        ax.set_title(f'{V:.0f} V on the drift (E ≈ {V / GAP_MID_CM:.0f} V/cm)', fontsize=10, loc='left', color=INK)
    axs[0].set_ylabel('spread of v over 0.1–0.5 % water (%)', fontsize=9, color=INK)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker='o', ls='', color=c, markersize=8, label=n) for n, c in FAM.values()]
    h += [Line2D([], [], marker='o', ls='', color='#999', markersize=8, label='premixed bottle'),
          Line2D([], [], marker='D', ls='', color='#999', markersize=7, label='bank of 12 bottles'),
          Line2D([], [], marker='s', ls='', color='#999', markersize=8, label='own mixer')]
    fig.legend(handles=h, fontsize=8, frameon=False, loc='lower center', ncol=6)
    fig.suptitle('Gas cost against drift-velocity stability (labels: D_T in µm/√cm at 0.25 % water)', fontsize=11, x=0.01,
                 ha='left', color=INK)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95)); fig.savefig(os.path.join(A.FIG, 'cost_vs_stability.png'), dpi=130); plt.close(fig)

    # (2) cumulative cost against the volume used
    fig, ax = plt.subplots(figsize=(10.5, 5.4)); style(ax)
    Vs = np.linspace(0.01, 100, 2000)
    show = ['pre_iso', 'pre_ch4', 'bank_iso', 'pre_9208', 'mix_iso', 'mix_co2']
    cols = dict(zip(show, [PAL[1], PAL[0], PAL[3], PAL[2], PAL[6], PAL[4]]))
    for k in show:
        o = next(o for o in OPTIONS if o['key'] == k)
        y = np.array([option_cost_eur(o, v) for v in Vs]) / 1e3
        ax.plot(Vs, y, color=cols[k], lw=2, drawstyle='steps-post', label=o['label'])
        if o['kind'] == 'mix':
            lo = np.array([option_cost_eur(o, v, 0) for v in Vs]) / 1e3; hi = np.array([option_cost_eur(o, v, 2) for v in Vs]) / 1e3
            ax.fill_between(Vs, lo, hi, color=cols[k], alpha=0.12, lw=0, step='post')
    for k, lab in (('slot 1', 'slot 1'), ('slots 1+2', 'slots 1 + 2')):
        ax.axvspan(vol[k + ' lo'], vol[k + ' hi'], color='#f0f0f0', zorder=0)
        ax.axvline(vol[k], color='#aaaaaa', lw=1, ls='--', zorder=1)
        ax.text(vol[k], ax.get_ylim()[1] if False else 0.2, f' {lab}\n {vol[k]:.0f} m³', fontsize=8, color=INK2, va='bottom')
    ax.set_xlim(0, 100); ax.set_ylim(0, None)
    ax.set_xlabel('gas used (m³)', fontsize=9, color=INK); ax.set_ylabel('cost (k€): whole bottles + mixer hardware', fontsize=9, color=INK)
    ax.legend(fontsize=8, frameon=False, loc='upper left')
    ax.set_title('What each supply costs against the gas used (CERN store prices, 8 Dec 2026; bands: mixer hardware low–high)',
                 fontsize=10, loc='left', color=INK)
    fig.tight_layout(); fig.savefig(os.path.join(A.FIG, 'cost_vs_volume.png'), dpi=130); plt.close(fig)

    # (3) water at B's outlet against the flow, and the gas cost of a month at that flow (two panels, no shared y)
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.6))
    F = np.linspace(2, 40, 200)
    ax = axs[0]; style(ax)
    for K, lab, col in ((6000, 'bare 60 µm mylar windows (≈ n_TOF)', PAL[7]), (600, 'aluminised windows, ×10 better (est.)', PAL[0])):
        ax.plot(F, 2 * K / F / 1e4, color=col, lw=2, label=lab)
    ax.axhline(0.5, color='#aaaaaa', lw=1, ls='--'); ax.text(39, 0.52, 'design limit 0.5 %', ha='right', fontsize=8, color=INK2)
    ax.axhline(0.1, color='#aaaaaa', lw=1, ls=':'); ax.text(39, 0.12, '"dry" 0.1 %', ha='right', fontsize=8, color=INK2)
    ax.set_yscale('log'); ax.set_ylim(0.005, 2); ax.set_xlim(2, 40)
    ax.set_xlabel('total flow through A then B (L/h)', fontsize=9, color=INK); ax.set_ylabel("water at B's outlet (%)", fontsize=9, color=INK)
    ax.legend(fontsize=8, frameon=False, loc='upper right', bbox_to_anchor=(1, 0.9)); ax.set_title('Water falls as 1 / flow (two chambers in series)', fontsize=10, loc='left', color=INK)
    ax = axs[1]; style(ax)
    for k in ('pre_iso', 'pre_ch4', 'pre_9208', 'mix_iso'):
        o = next(o for o in OPTIONS if o['key'] == k)
        ax.plot(F, F * 720 / 1e3 * option_per_m3_chf(o) * EUR_PER_CHF, lw=2, color=cols[k], label=o['label'])
    ax.set_xlim(2, 40); ax.set_ylim(0, None)
    ax.set_xlabel('total flow (L/h)', fontsize=9, color=INK); ax.set_ylabel('gas cost per 30 days (€)', fontsize=9, color=INK)
    ax.legend(fontsize=8, frameon=False, loc='upper left'); ax.set_title('…and the gas a month costs at that flow', fontsize=10, loc='left', color=INK)
    fig.tight_layout(); fig.savefig(os.path.join(A.FIG, 'flow_water_cost.png'), dpi=130); plt.close(fig)
    print('wrote figures/cost_vs_stability.png, cost_vs_volume.png, flow_water_cost.png')


if __name__ == '__main__':
    main()
