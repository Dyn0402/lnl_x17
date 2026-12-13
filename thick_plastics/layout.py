#!/usr/bin/env python3
"""layout.py -- where the light guides and PMTs of the four thick PVT plates can go (PLATE_SIZE.md section 5).

    python3 thick_plastics/layout.py      # -> out/fig_layout.png (+ .csv: the clearance numbers)

Two choices for the ends that carry the PMTs:
  * the side ends (+-u: toward the neighbouring arms; Dylan's "left/right", the ends of the 64 cm axis);
  * the beam ends (+-v: upstream and downstream; Dylan's "top/bottom", the ends of the 58 cm axis).
Geometry: the plate fronts at the n_TOF distance (MX17_Full_Geant SimConfig.hh: MM face 20.40/20.45 cm, SiPM container
11 + 3.5 cm, gaps 6.1-6.5 cm, pinwheel shifts 1.55-1.73 cm), the n_TOF frame's corner posts and wall planes
(lnl_x17 mechanics/ntof_frame.py, from the CAD), and the LNL line's pumping branch as drawn in planning/model3d.py from
Pierfrancesco's photo (+-20 %, and whether the test uses this line end is to be asked).
Lab frame as planning/model3d.py: x right looking downstream, y up, z along the beam; cm.
Guide: a flat fish-tail 30 cm long (optics.py), then a 2-inch tube with base and mu-metal, 18 cm (estimate).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt          # noqa: E402
import numpy as np                       # noqa: E402
import pandas as pd                      # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle   # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
U, V, T = 64.0, 58.0, 5.0
GUIDE, PMT = 30.0, 18.0
WRAP = 0.5
# arm fronts (cm from the beam): D +x, B -x, A +y (top in the LNL frame), C -y; pinwheel shift along -u
R = {'+x': 20.40 + 14.5 + 6.5, '-x': 20.40 + 14.5 + 6.1, '+y': 20.45 + 14.5 + 6.3, '-y': 20.45 + 14.5 + 6.1}
SH = {'+x': 1.55, '-x': 1.575, '+y': 1.635, '-y': 1.73}
POST_LO, POST_HI = 28.4, 34.0           # corner posts, 55 mm square, distance of their faces from the beam
WALL_LO, WALL_HI, WALL_HALF = 31.2, 34.2, 28.45


def arm_frame(a):
    """outward normal n and tangent t (u) of an arm in the x-y plane (looking downstream)."""
    return {'+x': ((1, 0), (0, -1)), '-x': ((-1, 0), (0, 1)), '+y': ((0, 1), (1, 0)), '-y': ((0, -1), (-1, 0))}[a]


def rect(a, n0, n1, t0, t1):
    n, t = np.array(arm_frame(a)[0], float), np.array(arm_frame(a)[1], float)
    return np.array([n * n0 + t * t0, n * n1 + t * t0, n * n1 + t * t1, n * n0 + t * t1])


def boxes_side_ends():
    """the plates and, on the side ends, the guide + PMT envelopes (in the x-y plane, as rectangles)."""
    out = []
    for a in R:
        s = -SH[a]
        out.append((a, 'plate', rect(a, R[a], R[a] + T, s - U / 2 - WRAP, s + U / 2 + WRAP)))
        for sg in (+1, -1):
            e = s + sg * (U / 2 + WRAP)
            out.append((a, 'guide', rect(a, R[a], R[a] + T, min(e, e + sg * GUIDE), max(e, e + sg * GUIDE))))
            e2 = e + sg * GUIDE
            out.append((a, 'pmt', rect(a, R[a] - 0.5, R[a] + T + 0.5, min(e2, e2 + sg * PMT), max(e2, e2 + sg * PMT))))
    return out


def overlap(p, q):
    """area of the intersection of two axis-aligned rectangles given as 4 corners."""
    ax0, ax1 = p[:, 0].min(), p[:, 0].max()
    ay0, ay1 = p[:, 1].min(), p[:, 1].max()
    bx0, bx1 = q[:, 0].min(), q[:, 0].max()
    by0, by1 = q[:, 1].min(), q[:, 1].max()
    return max(0, min(ax1, bx1) - max(ax0, bx0)) * max(0, min(ay1, by1) - max(ay0, by0))


def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    fig, axs = plt.subplots(1, 3, figsize=(18, 6.3))
    # ---- (a) side ends, looking downstream ---------------------------------------------------------------------- #
    ax = axs[0]
    bx = boxes_side_ends()
    col = {'plate': '#f0a040', 'guide': '#9ecae1', 'pmt': '#555555'}
    for a, kind, p in bx:
        ax.add_patch(Polygon(p, closed=True, fc=col[kind], ec='k', lw=0.6, alpha=0.85))
    clashes = []
    for i, (a, k, p) in enumerate(bx):
        for j, (b, k2, q) in enumerate(bx):
            if j <= i or a == b or 'plate' in (k, k2) and k == k2:
                continue
            ar = overlap(p, q)
            if ar > 0:
                clashes.append((a, k, b, k2, ar, p, q))
    for a, k, b, k2, ar, p, q in clashes:
        x0 = max(p[:, 0].min(), q[:, 0].min()); x1 = min(p[:, 0].max(), q[:, 0].max())
        y0 = max(p[:, 1].min(), q[:, 1].min()); y1 = min(p[:, 1].max(), q[:, 1].max())
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='red', ec='red', alpha=0.9, zorder=5))
        rows.append(dict(option='side ends', what=f'{a} {k} x {b} {k2}', overlap_cm2=round(ar, 1)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax.add_patch(Rectangle((sx * POST_LO if sx > 0 else -POST_HI, sy * POST_LO if sy > 0 else -POST_HI),
                                   POST_HI - POST_LO, POST_HI - POST_LO, fc='k'))
    ax.add_patch(Circle((0, 0), 2, fc='k'))
    ax.set_title('(a) PMTs on the side ends (your left/right):\nthe guides of neighbouring arms cross in every corner (red)',
                 fontsize=11)
    ax.set_xlim(-95, 95); ax.set_ylim(-95, 95); ax.set_aspect('equal')
    ax.set_xlabel('x (cm), looking downstream'); ax.set_ylabel('y (cm)')
    # ---- (b) beam ends, looking downstream: the tubes sit behind the plate ends, out of the plane ------------------ #
    ax = axs[1]
    for a in R:
        s = -SH[a]
        ax.add_patch(Polygon(rect(a, R[a], R[a] + T, s - U / 2 - WRAP, s + U / 2 + WRAP), closed=True, fc=col['plate'],
                             ec='k', lw=0.6))
        n, t = np.array(arm_frame(a)[0]), np.array(arm_frame(a)[1])
        for tc in (-16, 16):
            c = n * (R[a] + T / 2) + t * (s + tc)
            ax.add_patch(Circle(c, 3.3, fc=col['pmt'], ec='k', lw=0.6, zorder=4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax.add_patch(Rectangle((sx * POST_LO if sx > 0 else -POST_HI, sy * POST_LO if sy > 0 else -POST_HI),
                                   POST_HI - POST_LO, POST_HI - POST_LO, fc='k'))
    ax.add_patch(Circle((0, 0), 2, fc='k'))
    ax.set_title('(b) PMTs on the beam ends (your top/bottom), two per end:\nthe tubes point along the beam, no crossing',
                 fontsize=11)
    ax.set_xlim(-95, 95); ax.set_ylim(-95, 95); ax.set_aspect('equal')
    ax.set_xlabel('x (cm), looking downstream')
    # corner gap between neighbouring plates
    gap = min(R.values()) - (U / 2 + WRAP + max(SH.values()))
    rows.append(dict(option='both', what='gap between a plate corner and the neighbouring plate front (cm)',
                     overlap_cm2=round(gap, 1)))
    # ---- (c) beam ends, the bottom arm seen from the side, with the line's pumping branch --------------------------- #
    ax = axs[2]
    yb0, yb1 = -(R['-y'] + T), -R['-y']
    ax.add_patch(Rectangle((-V / 2, yb0), V, T, fc=col['plate'], ec='k'))
    for sg in (-1, 1):
        z0 = sg * V / 2
        ax.add_patch(Rectangle((min(z0, z0 + sg * GUIDE), yb0), GUIDE, T, fc=col['guide'], ec='k'))
        z1 = z0 + sg * GUIDE
        ax.add_patch(Rectangle((min(z1, z1 + sg * PMT), yb0 - 0.6), PMT, T + 1.2, fc=col['pmt'], ec='k'))
    # pumping branch (planning/model3d.py, mm -> cm): tee 1 at z = -25.5, bellows at y = -16.5 to the cross at z = -48,
    # the cross and pump parts down to y ~ -38, then a pipe of r = 2 cm to the floor
    ax.add_patch(Rectangle((-48 - 2.7, -40), 5.4, 25, fc='#888888', ec='k'))
    ax.add_patch(Rectangle((-48 - 2.0, -120), 4.0, 80, fc='#bbbbbb', ec='k', ls='--'))
    ax.add_patch(Rectangle((-48, -16.5 - 2.5), 48 - 25.5, 5, fc='#bbbbbb', ec='k'))
    ax.add_patch(Rectangle((-120, -1.9), 240, 3.8, fc='#dddddd', ec='k'))
    ax.text(-47, -75, 'pump down-pipe\n(photo, ±20 %)', fontsize=9, ha='left')
    ax.set_xlim(-110, 110); ax.set_ylim(-80, 60); ax.set_aspect('equal')
    ax.set_xlabel('z along the beam (cm), beam from the left'); ax.set_ylabel('y (cm)')
    ax.set_title('(c) beam ends, bottom arm from the side: the upstream guide\nreaches the pump down-pipe at z = −48 cm '
                 '(one guide on the axis)', fontsize=11)
    # top view clearance: one guide on the axis (x = 0) vs two guides at x = +-16
    z = -48.0
    half_one = (U / 2) - (U / 2 - 2.3) * (abs(z) - V / 2) / GUIDE
    inner_two = (abs(z) - V / 2) / GUIDE * (16 - 2.3)          # inner edge of the guide that serves x = 0 ... 32
    rows.append(dict(option='beam ends', what='one guide per end: half-width of the guide at the pipe (cm); pipe r = 2',
                     overlap_cm2=round(half_one, 1)))
    rows.append(dict(option='beam ends', what='two guides per end: gap between the guides at the pipe (cm, each side)',
                     overlap_cm2=round(inner_two - 2.0, 1)))
    rows.append(dict(option='beam ends', what='outer reach of guide + PMT from the target along the beam (cm)',
                     overlap_cm2=V / 2 + GUIDE + PMT))
    rows.append(dict(option='side ends', what='outer reach of guide + PMT from the beam axis (cm)',
                     overlap_cm2=U / 2 + GUIDE + PMT))
    fig.tight_layout()
    fig.savefig(OUT / 'fig_layout.png', dpi=130)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'fig_layout.csv', index=False)
    print(df.to_string(index=False))


if __name__ == '__main__':
    main()
