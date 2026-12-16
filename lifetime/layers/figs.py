#!/usr/bin/env python3
"""figs.py -- figures of lifetime/layers (MECHANICS.md).  Run: python3 figs.py   -> out/fig_*.png"""
import json, csv
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, Wedge
import support_map as SM, material as MT, light as LT, light_eff as LE
OUT = SM.OUT
G = json.load(open(SM.Path(__file__).parent / 'geometry_proposal.json'))
CON = {c['name']: c for c in G['concepts']}
REC = CON['S3_250']
plt.rcParams.update({'font.size': 10, 'axes.grid': False})
rng = np.random.default_rng(2)
S = SM.sample(2_000_000, 'toy'); fw = S['sel'] & (S['c1'] > .1) & (S['c2'] > .1)

# ---------------- Fig 1: cross-section to scale (r horizontal, z vertical, same scale on both axes) ----------------
fig, (a, b) = plt.subplots(2, 1, figsize=(10.5, 11), gridspec_kw=dict(height_ratios=[1.0, 0.55]))
a.set_aspect('equal'); a.set_xlim(0, 42); a.set_ylim(-3, 33)
a.set_title('(a) Overview in the diagonal plane, same scale on both axes (concept S3_250)', fontsize=10)
a.plot([0, 42], [30, 30], color='k', lw=2.0); a.text(41.5, 30.6, 'end cap, Al 0.4 mm, z = 30 mm (>= 2 cm behind the stack)', fontsize=8, ha='right')
a.add_patch(Rectangle((21, -1), 6, 3, fc='#c0392b')); a.text(27.5, -2.4, 'SiPM board (6 mm wide) on the facet, r 21-27', fontsize=8, color='#922b21')
a.add_patch(Rectangle((27, -1), 14, 3, fc='none', ec='#555', lw=0.9)); a.text(28, 2.6, 'L-bracket, 2 mm wide, r >= 27', fontsize=8, color='#444')
a.add_patch(Rectangle((20, -0.5), 3, 1.1, fc='#95a5a6')); a.text(18.5, 1.6, 'Cu clamp ring (backing)', fontsize=8, ha='right')
for L in REC['layers']:
    a.add_patch(Rectangle((0, L['z_near_mm']), 21.1, L['z_far_mm'] - L['z_near_mm'], fc='#3498db', ec='none'))
a.add_patch(Rectangle((0, 0.011), 20, 0.1, fc='#e67e22'))
for cth, col in ((0.1, '#6c3483'), (0.3, '#1e8449'), (0.64, '#d35400')):
    th = np.arccos(cth); rr = np.array([0, 42]); a.plot(rr, rr / np.tan(th), color=col, lw=0.9, ls='--', label=f'cos θ = {cth}')
a.legend(loc='center left', bbox_to_anchor=(0.0, 0.55), fontsize=8, title='lepton track from the Li', title_fontsize=8)
a.annotate('beam →', xy=(0, -2.3), fontsize=9); a.set_xlabel('radius r (mm)'); a.set_ylabel('z downstream of the lithium (mm)')
a.text(23, 11, 'stack: 3 sheets of 250 µm, z = 0.16-1.13 mm\nactive radius 15 mm\n(the sheets are the thin blue lines at the bottom)', fontsize=8, color='#1f618d')
# (b) zoom, same scale on both axes
b.set_aspect('equal'); b.set_xlim(0, 12); b.set_ylim(-0.1, 1.3)
b.set_title('(b) Zoom on the stack, same scale on both axes: Li (black), 100 µm Al (orange), three 250 µm sheets (blue), foils (violet); tracks of forward-pair leptons', fontsize=9)
b.add_patch(Rectangle((0, 0), 17, 0.011, fc='k')); b.add_patch(Rectangle((0, 0.011), 17, 0.1, fc='#e67e22'))
for L in REC['layers']:
    b.add_patch(Rectangle((0, L['z_near_mm']), 17, L['z_far_mm'] - L['z_near_mm'], fc='#5dade2', ec='#1b4f72', lw=0.4))
    for zf in (L['z_near_mm'] - 0.033, L['z_far_mm'] + 0.025): b.plot([0, 17], [zf, zf], color='#7d3c98', lw=0.8)
idx = np.where(fw)[0][:40]
for i in idx[:16]:
    v = S['v'][i]
    for p, aa, col in ((S['p1'][i], S['a1'][i], '#c0392b'), (S['p2'][i], S['a2'][i], '#27ae60')):
        u = p / aa
        if u[2] <= 0.05: continue
        zs = np.array([max(v[2], -0.1), 1.3]); rs = np.hypot(v[0] + (zs - v[2]) / u[2] * u[0], v[1] + (zs - v[2]) / u[2] * u[1])
        b.plot(rs, zs, color=col, lw=1.0, alpha=.85)
    b.plot([np.hypot(v[0], v[1])], [v[2]], 'k.', ms=4)
b.text(11.9, -0.07, 'black dots: X17 decay points (τ = 4.9 ps)', fontsize=8, ha='right')
b.set_xlabel('radius r (mm)'); b.set_ylabel('z (mm)')
fig.tight_layout(); fig.savefig(OUT / 'fig_cross_section.png', dpi=140); plt.close(fig)

# ---------------- Fig 2: front view ----------------
fig, ax = plt.subplots(figsize=(8.4, 8))
ax.set_aspect('equal'); R = 40
for k in range(4):
    c0 = 90 * k
    ax.add_patch(Wedge((0, 0), R, c0 - 44.4, c0 + 44.4, fc='#d6eaf8', ec='none', alpha=.55))
    ax.add_patch(Wedge((0, 0), R, c0 - 35, c0 + 35, fc='#aed6f1', ec='none', alpha=.55))
x, y, p, c = SM.crossings(S, fw, 1.035)
H, xe, ye = np.histogram2d(x, y, bins=np.linspace(-R, R, 161))
ax.imshow(np.log10(H.T + 1), extent=(-R, R, -R, R), origin='lower', cmap='Greys', alpha=.85, vmin=0, vmax=np.log10(H.max()))
A, wf = 17.0, 3.0
y1 = A - wf / np.sqrt(2); poly = [(A, -y1), (A, y1), (y1, A), (-y1, A), (-A, y1), (-A, -y1), (-y1, -A), (y1, -A)]
ax.add_patch(Polygon(poly, fc='#5dade2', ec='#1b4f72', alpha=.25, lw=1.2))
ax.add_patch(Circle((0, 0), 15, fc='none', ec='#1b4f72', ls='--'))
f = (A + y1) / np.sqrt(2)
for k in range(4):
    a_ = np.radians(45 + 90 * k); d = np.array([np.cos(a_), np.sin(a_)]); n = np.array([-d[1], d[0]])
    ax.add_patch(Polygon([tuple(d * 21.1 - n * 3), tuple(d * 21.1 + n * 3), tuple(d * 27 + n * 3), tuple(d * 27 - n * 3)], fc='#c0392b'))
    ax.add_patch(Polygon([tuple(d * 27 - n * 1.0), tuple(d * 27 + n * 1.0), tuple(d * 40 + n * 1.0), tuple(d * 40 - n * 1.0)], fc='#7f8c8d', ec='#555', lw=.8))
for azd in np.arange(-34, 35, 17):
    for arm in range(4):
        az = np.radians(90 * arm + azd)
        for cth, col in ((0.3, '#1e8449'), (0.1, '#6c3483')):
            r_ = 1.035 * np.tan(np.arccos(cth))
            ax.annotate('', xy=(r_ * np.cos(az), r_ * np.sin(az)), xytext=(0, 0), arrowprops=dict(arrowstyle='->', color=col, lw=1.0))
for cth, col in ((0.3, '#1e8449'), (0.1, '#6c3483')):
    ax.plot([], [], color=col, label=f'lepton with cos θ = {cth}: arrow ends where it crosses the last layer (z = 1.04 mm)')
ax.set_xlim(-R, R); ax.set_ylim(-R, R)
ax.set_title('Front view looking down the beam, concept S3_250. Blue wedges: arm azimuth ±35° (toy)\nand ±44.4° (MM active area). Grey: density of forward-pair leptons at the last layer', fontsize=9)
ax.text(11, 33.5, 'SiPM boards (red) and\nbrackets (grey) in the\ndiagonal gaps', color='#922b21', fontsize=8)
ax.text(-39, -39, 'dashed: active radius 15 mm; octagon: sheet (square half-side 17 mm, 3 mm SiPM facets)', fontsize=8)
ax.legend(loc='upper left', fontsize=7)
ax.set_xlabel('x (mm)'); ax.set_ylabel('y (mm)')
fig.tight_layout(); fig.savefig(OUT / 'fig_front_view.png', dpi=140); plt.close(fig)

# ---------------- Fig 3: material ----------------
V, U, P = [], [], []
for p_, a_, c_ in ((S['p1'], S['a1'], S['c1']), (S['p2'], S['a2'], S['c2'])):
    m = fw & (c_ > 0.0); V.append(S['v'][m]); U.append(p_[m] / a_[m, None]); P.append(a_[m])
V, U, P = map(np.concatenate, (V, U, P))
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for name, col in (('S4_100', '#7d3c98'), ('S3_200', '#2980b9'), ('S3_250', '#16a085'), ('S4_200', '#d4ac0d'), ('S2_500', '#e67e22'), ('S3_500', '#c0392b')):
    xb, xp, xf = MT.concept_x(CON[name], V, U, CON[name]['layer_shape']['active_radius_mm'])
    xt = np.sort((xb + xp + xf) * 100); ax[0].plot(xt, 1 - np.arange(len(xt)) / len(xt), label=name, color=col)
xb, xp, xf = MT.concept_x(CON['S3_250'], V, U, 15.0)
xt = np.sort(xb * 100); ax[0].plot(xt, 1 - np.arange(len(xt)) / len(xt), 'k--', label='Al 100 µm backing alone')
ax[0].set_xscale('log'); ax[0].set_xlim(0.03, 8); ax[0].set_ylim(0, 1.02); ax[0].set_xlabel('x / X0 crossed by one forward lepton (%)'); ax[0].set_ylabel('fraction of leptons above x')
ax[0].set_title('Material seen by forward-pair leptons', fontsize=9); ax[0].legend(fontsize=8); ax[0].grid(alpha=.3)
rows = list(csv.DictReader(open(OUT / 'material.csv')))
nm = ['S4_100', 'S3_200', 'S3_250', 'S4_200', 'S2_500', 'S3_500']
for k, r in enumerate([r for n in nm for r in rows if r['concept'] == n and r['sample'] == 'fwd']):
    ax[1].bar(k - 0.2, float(r['theta0_med_crossing_deg']), 0.4, color='#5dade2')
for k, r in enumerate([r for n in nm for r in rows if r['concept'] == n and r['sample'] == 'any']):
    ax[1].bar(k + 0.2, float(r['theta0_med_crossing_deg']), 0.4, color='#e59866')
ax[1].set_xticks(range(len(nm))); ax[1].set_xticklabels(nm, rotation=20); ax[1].set_ylabel('Highland θ0 per lepton, projected (deg), median')
ax[1].set_title('Median Highland θ0 (blue: forward pairs; orange: all selected pairs)', fontsize=9); ax[1].grid(axis='y', alpha=.3)
fig.tight_layout(); fig.savefig(OUT / 'fig_material.png', dpi=140); plt.close(fig)

# ---------------- Fig 4: light ----------------
fig, ax = plt.subplots(1, 3, figsize=(14, 4.2))
xs100, G100 = LE.maps(0.1, {}, n_ph=800); xs250, G250 = LE.maps(0.25, {}, n_ph=800); xs500, G500 = LE.maps(0.5, {}, n_ph=800)
Cc = {t: (xs, Gm) for t, (xs, Gm) in {0.1: (xs100, G100), 0.25: (xs250, G250), 0.5: (xs500, G500)}.items()}
x, y, p, c = SM.crossings(S, fw, 0.6); sel = rng.choice(len(x), 60000, replace=False); x, y, p, c = x[sel], y[sel], p[sel], c[sel]
thr = np.arange(1, 11)
for t, col in ((0.1, '#7d3c98'), (0.25, '#16a085'), (0.5, '#c0392b')):
    xs, Gm = Cc[t]; C = LE.lookup(xs, Gm, x, y)
    for der, ls in ((1.0, '-'), (0.25, ':')):
        ed = LT.moyal_dE(t / np.ones_like(c), p, len(c))      # normal incidence: the weakest signal
        pe = LE.pe_draw(C, ed, der); ax[0].plot(thr, [(pe.sum(1) >= n).mean() for n in thr], color=col, ls=ls, label=f'{int(t * 1000)} µm, collection ×{der}')
        ed = LT.moyal_dE(t / c, p, len(c)); pe = LE.pe_draw(C, ed, der); ax[1].plot(thr, [(pe.sum(1) >= n).mean() for n in thr], color=col, ls=ls)
        ed = LT.moyal_dE(t / np.ones_like(c), p, len(c)); pe = LE.pe_draw(C, ed, der); ax[2].plot(thr, [(np.sum(pe >= 1, 1) >= 2).mean() if n == 1 else (np.sum(pe >= n, 1) >= 2).mean() for n in thr], color=col, ls=ls)
ax[0].set_title('Normal incidence (weakest signal)\nefficiency of: summed p.e. of 4 SiPMs ≥ n'); ax[1].set_title('Lepton as in the forward sample (cos 0.1-0.64)\nsum of 4 SiPMs ≥ n')
ax[2].set_title('Normal incidence: at least 2 of 4 SiPMs\nwith ≥ n p.e. each')
for a_ in ax: a_.set_xlabel('threshold n (p.e.)'); a_.set_ylabel('efficiency'); a_.set_ylim(0, 1.02); a_.grid(alpha=.3)
ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(OUT / 'fig_light.png', dpi=140); plt.close(fig)

# ---------------- Fig 5: tolerance and heat ----------------
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
sens = list(csv.DictReader(open(OUT / 'env_tau_sens.csv')))
for tau, col in (('2.0', '#2980b9'), ('4.9', '#c0392b'), ('10.0', '#27ae60')):
    r = [q for q in sens if abs(float(q['tau_true_ps']) - float(tau)) < 1e-6]
    ax[0].plot([float(q['common_offset_um']) for q in r], [float(q['bias_percent']) for q in r], 'o-', color=col, label=f'τ = {tau} ps')
ax[0].set_xlabel('common error of all layer depths (µm)'); ax[0].set_ylabel('bias of the fitted τ (%)'); ax[0].legend(); ax[0].grid(alpha=.3)
ax[0].set_title('Position tolerance (kinematic toy, forward pairs)')
heat = list(csv.DictReader(open(OUT / 'env_heat.csv')))
for nm_, col in (('Al 6061 100 um', '#2980b9'), ('Cu 35 um', '#e67e22'), ('Ti 65 um', '#c0392b')):
    r = [q for q in heat if q['backing'] == nm_]
    ax[1].plot([float(q['current_uA']) for q in r], [float(q['dT_centre_K']) for q in r], 'o-', color=col, label=nm_)
ax[1].axhline(60, color='k', ls='--'); ax[1].text(0.5, 65, 'PVT softening ~ 60-70 °C above 20 °C ambient is the limit', fontsize=7)
ax[1].set_yscale('log'); ax[1].set_xlabel('beam current (µA)'); ax[1].set_ylabel('backing temperature rise at the spot (K)'); ax[1].legend(); ax[1].grid(alpha=.3)
ax[1].set_title('Heat path: backing clamped at r = 20 mm')
fig.tight_layout(); fig.savefig(OUT / 'fig_tolerance_heat.png', dpi=140); plt.close(fig)
print('done')
