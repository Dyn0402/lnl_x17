#!/usr/bin/env python3
"""make_figures.py -- the figures of fresh_look/FRESH_LOOK.md from the toy tables.

    python3 fresh_look/toy/make_figures.py      # -> fresh_look/figures/*.png

Reads fresh_look/out/concepts.csv, concept_spectra.csv and est_*.csv (concepts_toy.py,
estimates.py).  Every figure shows SCALING ESTIMATES; the panels say so.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Wedge  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out'
FIG = HERE.parent / 'figures'

INK, MUTED, GRID = '#1b1b1b', '#6b6b6b', '#d9d9d9'
COL = {'ours': '#0072B2', 'ours+': '#009E73', 'new': '#D55E00', 'other': '#7f7f7f'}
FAM = {'ours': 'what we have', 'ours+': 'what we have + a loan or a purchase',
       'new': 'a new detector', 'other': 'for scale'}
SHORT = {
    'mx2_asbuilt': 'two arms\nas built', 'mx2_wall': 'two arms\nwall trigger',
    'mx2_close': 'two arms at 12 cm\nwall trigger', 'mx4_asbuilt': 'four arms\nas built',
    'mx4_wall': 'four arms\nwall trigger', 'mx4_big': 'four arms\n+ big plastics',
    'mx4_crystal': 'four arms\n+ crystal walls', 'mx4_field': 'four arms\nin 0.1 T',
    'deep_tpc_field': 'deep-drift TPCs\nin 0.2-0.3 T', 'ball_tracker': 'crystal ball\n+ thin tracker',
    'tpc_field': 'He TPC\nin a solenoid', 'si_solenoid': 'thin Si barrel\nin a solenoid',
    'telescopes': 'ring of six\ntelescopes',
}


def style():
    plt.rcParams.update({
        'font.size': 10, 'axes.edgecolor': MUTED, 'axes.linewidth': 0.7, 'axes.labelcolor': INK,
        'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.grid': True, 'grid.color': GRID,
        'grid.linewidth': 0.5, 'axes.axisbelow': True, 'figure.dpi': 150, 'savefig.dpi': 200,
        'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False,
    })


def read(name):
    with open(OUT / name) as f:
        return list(csv.DictReader(f))


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return float('nan')


# --------------------------------------------------------------------------- #
ORDER = ['mx2_asbuilt', 'mx2_wall', 'mx2_close', 'mx4_asbuilt', 'mx4_wall', 'mx4_big', 'mx4_crystal',
         'mx4_field', 'deep_tpc_field', 'ball_tracker', 'tpc_field', 'si_solenoid', 'telescopes']


def fig_landscape(rows):
    """Acceptance against S/B, one numbered marker per concept, marker area grows as 1/days."""
    by = {r['key']: r for r in rows}
    fig, (ax, key) = plt.subplots(1, 2, figsize=(10.0, 5.4), gridspec_kw={'width_ratios': [1.75, 1]})
    for i, k in enumerate(ORDER, 1):
        r = by[k]
        acc, sb, rel = 100 * fnum(r['acc']), 100 * fnum(r['s_over_b']), fnum(r['days_rel_big'])
        size = 170 + 520 * min(1.0, 0.3 / math.sqrt(rel))
        ax.scatter(acc, sb, s=size, color=COL[r['family']], alpha=0.9, edgecolor='white', linewidth=1.0, zorder=3)
        ax.text(acc, sb, str(i), ha='center', va='center', fontsize=8.5, color='white', fontweight='bold',
                zorder=4)
        key.text(0.02, 0.955 - 0.068 * (i - 1), f'{i}', fontsize=8.5, color='white', fontweight='bold',
                 ha='center', va='center', transform=key.transAxes,
                 bbox=dict(boxstyle='circle,pad=0.25', fc=COL[r['family']], ec='none'))
        key.text(0.09, 0.955 - 0.068 * (i - 1), SHORT[k].replace('\n', ' '), fontsize=8.6, color=INK,
                 va='center', transform=key.transAxes)
    key.axis('off')
    for j, (fam, name) in enumerate(FAM.items()):
        key.text(0.02, 0.055 - 0.0 + 0.0 - 0.045 * j + 0.03, '■', color=COL[fam], fontsize=9,
                 transform=key.transAxes, va='center', ha='center')
        key.text(0.09, 0.085 - 0.045 * j, name, fontsize=8, color=MUTED, transform=key.transAxes, va='center')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlim(0.6, 100)
    ax.set_ylim(1.2, 100)
    ax.set_xlabel('X17 pairs accepted and reconstructed [% of all X17 pairs]')
    ax.set_ylabel('X17 / internal pairs inside the X17 peak [%]')
    ax.axhspan(1.2, 6, color='#f3f3f3', zorder=0)
    ax.text(0.65, 5.2, 'below 6 %: a 2 % error on the background shape\nis a third of the signal or more',
            fontsize=7.8, color=MUTED, va='top')
    ax.set_title('Acceptance and signal purity of each concept', fontsize=11, color=INK, loc='left')
    ax.text(0.99, 0.02, 'scaling estimate (toy), 1 µA, 1.10 MeV, internal pairs only\nlarger marker = less beam'
            ' time to 3σ', transform=ax.transAxes, ha='right', va='bottom', fontsize=7.5, color=MUTED)
    fig.tight_layout()
    fig.savefig(FIG / 'concept_landscape.png')
    plt.close(fig)


def fig_days(rows):
    """Beam time to 3 sigma relative to the slot-2 plan, and S/B, as two bar panels."""
    rows = sorted(rows, key=lambda r: -fnum(r['days_rel_big']))
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.4, 5.4), sharey=True)
    yy = range(len(rows))
    lab = [SHORT[r['key']].replace('\n', ' ') for r in rows]
    cols = [COL[r['family']] for r in rows]
    rel = [fnum(r['days_rel_big']) for r in rows]
    a.barh(yy, rel, color=cols, height=0.62)
    a.set_xscale('log')
    a.set_xlim(0.008, 60)
    a.axvline(1, color=MUTED, lw=0.8, ls='--')
    for y, v in zip(yy, rel):
        a.text(v * 1.15, y, f'×{v:.2g}', va='center', fontsize=8, color=INK)
    a.set_yticks(list(yy))
    a.set_yticklabels(lab, fontsize=8.5, color=INK)
    a.set_xlabel('beam time to 3σ, relative to four arms + big plastics')
    a.grid(axis='y', visible=False)
    sb = [100 * fnum(r['s_over_b']) for r in rows]
    b.barh(yy, sb, color=cols, height=0.62)
    b.set_xscale('log')
    b.set_xlim(1, 1200)
    for y, v, r in zip(yy, sb, rows):
        sig = fnum(r['sig'])
        unit = '°' if r['obs'] == 'theta' else ' MeV'
        b.text(v * 1.12, y, f'{v:.0f} %   (peak ±{sig:.2g}{unit})', va='center', fontsize=8, color=INK)
    b.set_xlabel('X17 / internal pairs inside the X17 peak [%]')
    b.grid(axis='y', visible=False)
    a.set_ylim(-0.6, len(rows) - 0.4)
    handles = [Rectangle((0, 0), 1, 1, fc=COL[f]) for f in FAM]
    fig.legend(handles, list(FAM.values()), loc='lower center', ncol=4, fontsize=8.2, frameon=False)
    fig.suptitle('Statistics and purity of each concept (scaling estimate, internal pairs only)', fontsize=11,
                 color=INK, x=0.02, ha='left')
    fig.subplots_adjust(left=0.235, right=0.985, top=0.92, bottom=0.17, wspace=0.06)
    fig.savefig(FIG / 'concept_days_purity.png')
    plt.close(fig)


def fig_spectra(spec, rows):
    """The pair-mass (or angle) spectrum in one beam day for six concepts."""
    keys = ['mx2_wall', 'mx4_big', 'mx4_crystal', 'deep_tpc_field', 'ball_tracker', 'si_solenoid']
    by = {r['key']: r for r in rows}
    fig, axs = plt.subplots(2, 3, figsize=(10.2, 5.6))
    for ax, key in zip(axs.flat, keys):
        rr = [r for r in spec if r['key'] == key]
        lo = [fnum(r['lo']) for r in rr]
        hi = [fnum(r['hi']) for r in rr]
        x = [(a + b) / 2 for a, b in zip(lo, hi)]
        s = [fnum(r['X17']) for r in rr]
        g0 = [fnum(r['M1_g0']) + fnum(r['E1_g0']) for r in rr]
        g1 = [fnum(r['M1_g1']) + fnum(r['E1_g1']) for r in rr]
        tot = [a + b for a, b in zip(g0, g1)]
        ax.step(x, tot, where='mid', color=MUTED, lw=1.0, label='internal pairs')
        ax.step(x, [t + 10 * v for t, v in zip(tot, s)], where='mid', color='#D55E00', lw=1.1,
                label='+ X17 × 10')
        ax.fill_between(x, g1, step='mid', color='#cfe3f1', lw=0, label='of which to the 3 MeV state')
        is_theta = by[key]['obs'] == 'theta'
        ax.set_xlim((90, 180) if is_theta else (12, 19))
        sel = [t + 10 * v for xx, t, v in zip(x, tot, s) if (xx > 100 if is_theta else xx > 13)]
        ax.set_ylim(0, 1.12 * max(sel) if sel else 1)
        ax.set_title(SHORT[key].replace('\n', ' '), fontsize=9.5, color=INK, loc='left')
        ax.set_xlabel('opening angle [deg]' if is_theta else 'pair mass [MeV]', fontsize=9)
        ax.tick_params(labelsize=8)
        ax.text(0.97, 0.95, f"S/B {100 * fnum(by[key]['s_over_b']):.0f} %", transform=ax.transAxes, ha='right',
                va='top', fontsize=8.5, color=INK)
    hh, ll = axs[0, 0].get_legend_handles_labels()
    fig.legend(hh, ll, loc='lower center', ncol=3, fontsize=8.5, frameon=False)
    axs[0, 0].set_ylabel('pairs per bin per beam day')
    axs[1, 0].set_ylabel('pairs per bin per beam day')
    fig.suptitle('One day at 1 µA as each concept would see it (toy; the X17 is drawn ten times too strong)',
                 fontsize=11, color=INK, x=0.02, ha='left')
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(FIG / 'concept_spectra.png')
    plt.close(fig)


# --------------------------------------------------------------------------- #
def _pair(ax, a1=70, a2=-70, r=0.6):
    for a in (a1, a2):
        ax.plot([0, r * math.cos(math.radians(a))], [0, r * math.sin(math.radians(a))], color='#D55E00',
                lw=0.9, zorder=4)


def _arc(ax, a0, rr, sgn, length):
    """A track from the origin, initial direction a0 [deg], radius rr, bending to the left for sgn = +1."""
    t0 = math.radians(a0)
    cx, cy = -sgn * rr * math.sin(t0), sgn * rr * math.cos(t0)
    phi0 = math.atan2(-cy, -cx)
    n = 60
    xs = [cx + rr * math.cos(phi0 + sgn * length / rr * i / n) for i in range(n + 1)]
    ys = [cy + rr * math.sin(phi0 + sgn * length / rr * i / n) for i in range(n + 1)]
    ax.plot(xs, ys, color='#D55E00', lw=0.9, zorder=4)


def fig_sketches():
    """Six layouts drawn to a common scale: a cut through the target, perpendicular to the beam."""
    fig, axs = plt.subplots(2, 3, figsize=(10.2, 7.2))
    for ax in axs.flat:
        ax.set_aspect('equal')
        ax.set_xlim(-0.72, 0.72)
        ax.set_ylim(-0.72, 0.72)
        ax.axis('off')
        ax.add_patch(Circle((0, 0), 0.025, fill=False, ec=MUTED, lw=0.8))
        ax.plot([0], [0], marker='o', ms=3, color='#D55E00', zorder=5)
    blue, green, orange, grey = '#0072B2', '#009E73', '#E69F00', '#9a9a9a'

    def arms(ax, n, dist=0.204, wall=True, plastic=None, crystal=False, deep=False):
        angs = [0, 180] if n == 2 else [0, 90, 180, 270]
        for a in angs:
            t = matplotlib.transforms.Affine2D().rotate_deg(a) + ax.transData
            depth = 0.20 if deep else 0.03
            ax.add_patch(Rectangle((dist, -0.20), depth, 0.40, fc=blue, ec='none', alpha=0.85, transform=t))
            back = dist + depth + 0.02
            if wall:
                ax.add_patch(Rectangle((dist + 0.11, -0.25), 0.03, 0.50, fc=green, ec='none', alpha=0.85,
                                       transform=t))
                back = dist + 0.16
            if plastic == 'small':
                ax.add_patch(Rectangle((back + 0.03, -0.15), 0.02, 0.30, fc=orange, ec='none', transform=t))
            if plastic == 'big':
                ax.add_patch(Rectangle((back + 0.02, -0.39), 0.05, 0.78, fc=orange, ec='none', transform=t))
            if crystal:
                ax.add_patch(Rectangle((back + 0.02, -0.30), 0.20, 0.60, fc='#CC79A7', ec='none', alpha=0.85,
                                       transform=t))

    ax = axs[0, 0]
    arms(ax, 2, plastic='small')
    _pair(ax, 22, 160)
    ax.set_title('1. Two arms as built (slot 1)\nacceptance 0.8 %', fontsize=9.5, loc='left', color=INK)
    ax = axs[0, 1]
    arms(ax, 2, dist=0.12)
    _pair(ax, 35, 172)
    ax.set_title('2. Arms moved in, SiPM-wall trigger\nno purchase, about ×10 the pairs', fontsize=9.5,
                 loc='left', color=INK)
    ax = axs[0, 2]
    arms(ax, 4, plastic='big')
    _pair(ax, 30, 168)
    ax.set_title('3. Four arms + big plastics (slot 2)\nor crystal walls on loan', fontsize=9.5, loc='left',
                 color=INK)
    ax = axs[1, 0]
    arms(ax, 4, wall=False, deep=True)
    ax.add_patch(Circle((0, 0), 0.62, fill=False, ec=grey, lw=5, alpha=0.6))
    ax.text(0.0, 0.69, 'coil', ha='center', fontsize=8, color=MUTED)
    _arc(ax, 25, 0.40, +1, 0.42)
    _arc(ax, 165, 0.40, -1, 0.42)
    ax.set_title('4. Deep-drift TPCs on our readout planes\nin a 0.2-0.3 T field', fontsize=9.5, loc='left',
                 color=INK)
    ax = axs[1, 1]
    ax.add_patch(Wedge((0, 0), 0.48, 0, 360, width=0.20, fc='#CC79A7', ec='white', lw=0.5, alpha=0.85))
    for a in range(0, 360, 20):
        ax.plot([0.28 * math.cos(math.radians(a)), 0.48 * math.cos(math.radians(a))],
                [0.28 * math.sin(math.radians(a)), 0.48 * math.sin(math.radians(a))], color='white', lw=0.6)
    ax.add_patch(Wedge((0, 0), 0.26, 0, 360, width=0.18, fc=blue, ec='none', alpha=0.35))
    _pair(ax, 40, 178, r=0.30)
    ax.set_title('5. Crystal ball + thin tracker\nno field, full energy', fontsize=9.5, loc='left', color=INK)
    ax = axs[1, 2]
    ax.add_patch(Circle((0, 0), 0.62, fill=False, ec=grey, lw=5, alpha=0.6))
    for r in (0.06, 0.09, 0.30, 0.34):
        ax.add_patch(Circle((0, 0), r, fill=False, ec=blue, lw=1.2))
    _arc(ax, 30, 0.19, +1, 0.44)
    _arc(ax, 170, 0.19, -1, 0.44)
    ax.text(0.0, 0.69, 'solenoid', ha='center', fontsize=8, color=MUTED)
    ax.set_title('6. Thin silicon or helium TPC in a solenoid\nthe no-budget detector', fontsize=9.5,
                 loc='left', color=INK)
    handles = [Rectangle((0, 0), 1, 1, fc=c) for c in (blue, green, orange, '#CC79A7')]
    fig.legend(handles, ['gas tracker (Micromegas TPC)', 'SiPM bar wall', 'plastic scintillator', 'crystals'],
               loc='lower center', ncol=4, fontsize=8.5, frameon=False)
    fig.suptitle('Layouts, cut through the target perpendicular to the beam (each panel is 1.44 m wide)',
                 fontsize=11, color=INK, x=0.02, ha='left')
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    fig.savefig(FIG / 'concept_sketches.png')
    plt.close(fig)


def fig_inverse():
    """The recoil-momentum picture of the inverse-kinematics idea."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 4.0), gridspec_kw={'width_ratios': [1.25, 1]})
    a.set_aspect('equal')
    a.axis('off')
    a.set_xlim(-0.2, 10.4)
    a.set_ylim(-2.2, 2.4)
    a.add_patch(FancyArrowPatch((0, 0), (2.6, 0), arrowstyle='-|>', mutation_scale=10, color=INK, lw=1.2))
    a.text(1.2, 0.22, '$^7$Li, 7.7 MeV', ha='center', fontsize=9)
    a.add_patch(Rectangle((2.7, -0.7), 0.25, 1.4, fc='#cfe3f1', ec=MUTED, lw=0.6))
    a.text(2.82, 0.95, 'H$_2$ jet', ha='center', fontsize=8.5, color=MUTED)
    for ang, col in ((3.3, MUTED), (-3.3, MUTED), (1.25, '#D55E00'), (-1.25, '#D55E00')):
        a.plot([2.95, 9.2], [0, 6.25 * math.tan(math.radians(ang * 4))], color=col, lw=0.9,
               ls='--' if col == MUTED else '-')
    a.text(9.3, 1.55, '$^8$Be after a γ:\n±57 mrad', fontsize=8.5, color=MUTED, va='center')
    a.text(9.3, -0.1, 'after an X17:\n±22 mrad', fontsize=8.5, color='#D55E00', va='center')
    a.plot([2.95, 5.0], [0, 1.25], color='#0072B2', lw=0.9)
    a.plot([2.95, 4.6], [0, -1.1], color='#0072B2', lw=0.9)
    a.text(4.3, 1.5, 'e$^+$e$^-$ (optional tag)', fontsize=8.5, color='#0072B2')
    a.text(0.0, -2.1, 'The $^8$Be ground state is seen as two α particles 92 keV apart.\n'
           'Angles are drawn four times too large.', fontsize=8.5, color=MUTED)
    a.set_title('Inverse kinematics: the recoil carries the mass of what was emitted', fontsize=10.5,
                loc='left', color=INK)

    # recoil momentum in the 8Be* frame against the mass of the emitted object
    w = 18.15
    ms = [i * 0.05 for i in range(0, 363)]
    b.plot(ms, [math.sqrt(max(w * w - m * m, 0)) for m in ms], color=INK, lw=1.2)
    b.axvline(16.8, color='#D55E00', lw=0.9)
    b.plot([0], [w], 'o', color=MUTED)
    b.plot([16.8], [math.sqrt(w * w - 16.8 ** 2)], 'o', color='#D55E00')
    b.annotate('γ: 18.15 MeV/c', (0, w), xytext=(1.2, 16.2), fontsize=8.5, color=MUTED)
    b.annotate('X17: 6.9 MeV/c', (16.8, 6.87), xytext=(9.2, 5.2), fontsize=8.5, color='#D55E00')
    b.set_xlabel('mass of the emitted object or pair [MeV]')
    b.set_ylabel('recoil momentum of the $^8$Be [MeV/c]')
    b.set_xlim(0, 18.5)
    b.set_ylim(0, 20)
    b.text(0.03, 0.05, 'recoil momentum of 316 MeV/c in the laboratory:\n0.5 MeV/c is 0.16 %',
           transform=b.transAxes, fontsize=8, color=MUTED)
    fig.tight_layout()
    fig.savefig(FIG / 'inverse_kinematics.png')
    plt.close(fig)


def main():
    style()
    FIG.mkdir(exist_ok=True)
    rows = read('concepts.csv')
    fig_landscape(rows)
    fig_days(rows)
    fig_spectra(read('concept_spectra.csv'), rows)
    fig_sketches()
    fig_inverse()
    print('figures ->', FIG)


if __name__ == '__main__':
    main()
