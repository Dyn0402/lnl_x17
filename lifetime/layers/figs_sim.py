#!/usr/bin/env python3
"""figs_sim.py: the figures of LAYERS_SIM.md from out/layers_*.csv (run TAU3).  -> out/fig_sim_*.png"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent / 'out'
BLUE, AQUA, YEL, INK, MUT, GRID = '#2a78d6', '#1baf7a', '#eda100', '#0b0b0b', '#52514e', '#e4e3df'
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': MUT,
                     'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': MUT, 'ytick.color': MUT})
s = pd.read_csv(OUT / 'layers_sigma.csv')
s = s[(s['mode'] == 'pe_pess_ge1') & (s.cos_min == 0.17)]
CFG = [('S100', 3, '3 × 100 µm'), ('S100', 4, '4 × 100 µm'), ('S200', 3, '3 × 200 µm'), ('S200', 4, '4 × 200 µm'),
       ('S250n3', 2, '2 × 250 µm'), ('S250n3', 3, '3 × 250 µm'), ('Sgrad', 3, '100/100/250 µm'),
       ('Sgrad', 4, '100/100/250/250 µm'), ('S500', 2, '2 × 500 µm'), ('S500', 4, '4 × 500 µm')]


def row(g, n, ring, tau=4.9):
    return s[(s.geom == g) & (s.n_layers == n) & (s.ring == ring) & (s.tau == tau)].iloc[0]


# 1: counts per decay interval, 3 x 250 um
fig, ax = plt.subplots(figsize=(7.2, 4.2))
ks, labs = ['k1', 'k2', 'k3', 'none'], ['layer 1', 'layer 2', 'layer 3', 'no layer']
x = np.arange(4)
for i, (tau, c) in enumerate(((2.0, AQUA), (4.9, BLUE), (10.0, YEL))):
    r = row('S250n3', 3, 'cu', tau)
    v = [r[f's_{k}'] for k in ks]
    ax.bar(x + (i - 1) * 0.2, v, 0.18, color=c, label=f'X17, τ = {tau:g} ps')
r, ra = row('S250n3', 3, 'cu'), row('S250n3', 3, 'al')
for j, k in enumerate(ks):
    ax.plot([j - 0.36, j + 0.36], [r[f'B_{k}']] * 2, color=INK, lw=2, label='background, Cu clamp ring' if j == 0 else None)
ax.plot([3 - 0.36, 3 + 0.36], [ra.B_none] * 2, color=INK, lw=2, ls=(0, (2, 1.5)), label='background, Al clamp ring (estimate)')
ax.set_yscale('log'); ax.set_ylim(0.2, 6000); ax.set_xticks(x, labs)
ax.set_xlabel('first layer with a hit (3 × 250 µm)'); ax.set_ylabel('forward pairs per live day')
ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True); ax.legend(frameon=False, fontsize=9)
fig.tight_layout(); fig.savefig(OUT / 'fig_sim_intervals.png', dpi=160); plt.close(fig)

# 2: sigma(tau) per stack
fig, ax = plt.subplots(figsize=(7.6, 4.6))
y = np.arange(len(CFG))[::-1]
for ring, c, dy, lab, mk in (('cu', BLUE, 0.14, 'Cu clamp ring (as simulated)', 'o'),
                             ('al', YEL, -0.14, 'Al clamp ring (scaled, estimate)', 's')):
    rr = [row(g, n, ring) for g, n, _ in CFG]
    v = np.array([q.sigma_tau_cons for q in rr])
    ax.hlines(y + dy, [q.sigma_lo for q in rr], [q.sigma_hi for q in rr], color=c, lw=2)
    ax.plot(v, y + dy, mk, color=c, ms=8, mec='white', mew=1, label=lab)
ax.set_yticks(y, [c[2] for c in CFG]); ax.set_xlim(0, 1.8)
ax.set_xlabel('uncertainty on τ for τ = 4.9 ps, 15 live days (ps)')
ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
ax.set_ylim(-0.6, len(CFG) + 0.5); ax.legend(frameon=False, fontsize=9, loc='upper center', ncol=2)
fig.tight_layout(); fig.savefig(OUT / 'fig_sim_sigma.png', dpi=160); plt.close(fig)

# 3: one dead layer
d = pd.read_csv(OUT / 'layers_dead.csv')
fig, axs = plt.subplots(1, 4, figsize=(10, 3.6), sharey=True)
for ax, (g, n, t) in zip(axs, (('S250n3', 2, '2 × 250 µm'), ('S250n3', 3, '3 × 250 µm'), ('S100', 4, '4 × 100 µm'), ('Sgrad', 4, '100/100/250/250 µm'))):
    for ring, c, dx in (('cu', BLUE, -0.2), ('al', YEL, 0.2)):
        q = d[(d.geom == g) & (d.n_layers == n) & (d.ring == ring) & d.dead.notna()].sort_values('dead')
        v = [row(g, n, ring).sigma_tau_cons] + list(q.sigma_tau_cons)
        ax.bar(np.arange(n + 1) + dx, v, 0.36, color=c, label={'cu': 'Cu clamp ring', 'al': 'Al clamp ring (estimate)'}[ring])
    ax.set_xticks(range(n + 1), ['none'] + [str(k + 1) for k in range(n)]); ax.set_title(t, fontsize=10)
    ax.set_xlabel('dead layer'); ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
axs[0].set_ylabel('uncertainty on τ (ps)'); axs[1].legend(frameon=False, fontsize=8.5, loc='upper right')
fig.tight_layout(); fig.savefig(OUT / 'fig_sim_dead.png', dpi=160); plt.close(fig)
