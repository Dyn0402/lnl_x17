#!/usr/bin/env python3
"""cell_layout.py -- drawings of the LAB cell for liquid/CELL_DESIGN.md.   (2026-12-09)

Three panels: the cell seen from the target (ribs, end walls, PMTs, ports); the cross-section in the three
orientations of the four arms with the place of the high port; the filling loop.  Schematic, to scale in panel (a)
and in the cross-sections' outline, not in the fittings.

    python3 liquid/mech/cell_layout.py   -> liquid/out/fig5_cell_layout.png (+ .csv with the dimensions drawn)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "out"
INK, INK2 = "#191919", "#666666"
LIQ, ACR, PMT, PORT, GAS = "#cfe4fb", "#8fa3b8", "#444444", "#f47230", "#00b894"
U = V = 58.0            # inner face, cm
D = 5.0                 # inner depth drawn
WIN, BACK, SIDE, END, RIB, GAP = 0.4, 0.8, 1.0, 1.2, 0.4, 1.5
NRIB = 5
PMT_D, PMT_L = 5.1, 16.0


def face(ax):
    ax.add_patch(Rectangle((-U / 2 - SIDE, -V / 2 - END), U + 2 * SIDE, V + 2 * END, fc=ACR, ec=INK, lw=1))
    ax.add_patch(Rectangle((-U / 2, -V / 2), U, V, fc=LIQ, ec=INK, lw=0.8))
    for k in range(1, NRIB + 1):
        x = -U / 2 + k * U / (NRIB + 1)
        ax.add_patch(Rectangle((x - RIB / 2, -V / 2 + GAP), RIB, V - 2 * GAP, fc=ACR, ec="none"))
    for s in (-1, 1):
        y0 = s * (V / 2 + END)
        ax.add_patch(Rectangle((-PMT_D / 2, min(y0, y0 + s * PMT_L)), PMT_D, PMT_L, fc=PMT, ec=INK))
        if s > 0:
            ax.text(PMT_D / 2 + 1.5, y0 + s * PMT_L / 2 + 3, 'PMT 2", dry, on the\npolished end wall', va="center", fontsize=8.5, color=INK)
    for x, lab, ha in ((U / 2 - 1.2, "port A", "left"), (-U / 2 + 1.2, "port B", "right")):
        ax.add_patch(Circle((x, V / 2 + END + 1.0), 1.0, fc=PORT, ec=INK, zorder=5))
        ax.text(x, V / 2 + END + 3.0, lab, ha="center", fontsize=8.5, color=PORT, fontweight="bold")
    ax.annotate("", (-U / 2, -V / 2 - 19), (U / 2, -V / 2 - 19), arrowprops=dict(arrowstyle="<->", color=INK2))
    ax.text(0, -V / 2 - 21.5, "u: 58 cm inside (the height when the cell stands)", ha="center", va="top", fontsize=8.5, color=INK2)
    ax.annotate("", (-U / 2 - 5, -V / 2), (-U / 2 - 5, V / 2), arrowprops=dict(arrowstyle="<->", color=INK2))
    ax.text(-U / 2 - 6.5, 0, "v: 58 cm inside (the beam direction)", rotation=90, va="center", ha="right", fontsize=8.5, color=INK2)
    ax.text(-U / 2 + U / (NRIB + 1) / 2, -4, "liquid", ha="center", fontsize=8.5, color="#1757ac")
    ax.annotate("5 ribs, 4 mm,\nwindow to back plate", (-U / 2 + 2 * U / (NRIB + 1), 12), (2, 22), fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax.annotate("ribs stop 15 mm\nbefore the end wall", (U / 2 - U / (NRIB + 1), -V / 2 + GAP / 2), (6, -V / 2 + 9), fontsize=8.5,
                color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    ax.set_xlim(-50, 50)
    ax.set_ylim(-56, 56)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("(a) The cell seen from the target", loc="left", fontweight="bold", fontsize=11)


def section(ax, x0, y0, rot, label, note):
    """cross-section normal to v, looking along the beam.  rot 0: standing, window to the left; 1: top arm, window
    down; 2: bottom arm, window up.  Local (u, w): u across (58), w depth (window at w = 0)."""
    def tr(u, w):
        if rot == 0:      # u up, w to the right
            return x0 + w, y0 + u
        if rot == 1:      # window down: w up, u to the right
            return x0 + u, y0 + w
        return x0 + u, y0 - w          # window up: w down

    def rect(u0, u1, w0, w1, **kw):
        p = [tr(u0, w0), tr(u1, w0), tr(u1, w1), tr(u0, w1)]
        ax.add_patch(Polygon(p, closed=True, **kw))
    rect(-U / 2 - SIDE, U / 2 + SIDE, -WIN, D + BACK, fc=ACR, ec=INK, lw=0.8)
    rect(-U / 2, U / 2, 0, D, fc=LIQ, ec="none")
    for k in range(1, NRIB + 1):
        u = -U / 2 + k * U / (NRIB + 1)
        rect(u - RIB / 2, u + RIB / 2, 0, D, fc=ACR, ec="none")
    # window marker
    a, b = tr(-U / 2, -WIN - 0.9), tr(U / 2, -WIN - 0.9)
    ax.plot([a[0], b[0]], [a[1], b[1]], color="#1757ac", lw=2.5, solid_capstyle="butt")
    # ports: A at (u = +U/2, back side), B at (u = -U/2, window side)
    pa, pb = tr(U / 2 - 1.2, D - 1.2), tr(-U / 2 + 1.2, 1.2)
    hi, lo = (pa, pb) if pa[1] > pb[1] else (pb, pa)
    for p, nm in ((pa, "A"), (pb, "B")):
        ax.add_patch(Circle(p, 1.1, fc=PORT, ec=INK, zorder=5))
        ax.text(p[0] + (2.4 if rot == 0 else 0), p[1] + (0 if rot == 0 else (3.0 if p is hi else -3.2)), nm, ha="center", va="center",
                fontsize=8.5, color=PORT, fontweight="bold")
    # reservoir above the high port
    rx, ry = hi[0] + (7 if rot == 0 else 0), hi[1] + 9
    ax.plot([hi[0], hi[0], rx], [hi[1], ry - 2.5, ry - 2.5] if rot == 0 else [hi[1], ry - 2.5, ry - 2.5], color=INK, lw=1)
    ax.add_patch(Rectangle((rx - 3, ry - 2.5), 6, 7, fc="white", ec=INK, lw=1, zorder=4))
    ax.add_patch(Rectangle((rx - 3, ry - 2.5), 6, 2.6, fc=LIQ, ec="none", zorder=5))
    ax.text(rx + 4, ry + 1, "reservoir", fontsize=8, color=INK, va="center")
    ax.text(x0 + (D / 2 if rot == 0 else 0), y0 - (U / 2 + 8 if rot == 0 else (11 if rot == 1 else D + 12)), label, ha="center",
            fontsize=9.5, fontweight="bold", color=INK)
    ax.text(x0 + (D / 2 if rot == 0 else 0), y0 - (U / 2 + 12.5 if rot == 0 else (15.5 if rot == 1 else D + 16.5)), note, ha="center",
            fontsize=8.5, color=INK2, va="top")


def sections(ax):
    section(ax, -62, 6, 0, "standing (left or right arm)", "window load 0.8 to 5.7 kPa\nhigh port A, low port B")
    section(ax, 5, 30, 1, "top arm (window down)", "window load 1.3 kPa (5 cm), 1.5 kPa (8 cm)\nhigh port A, low port B")
    section(ax, 5, -18, 2, "bottom arm (window up)", "window load 0.8 kPa\nhigh port B, low port A")
    ax.plot([], [], color="#1757ac", lw=2.5, label="front window, 4 mm (faces the target)")
    ax.legend(loc="lower left", frameon=False, fontsize=8.5)
    ax.set_xlim(-80, 50)
    ax.set_ylim(-56, 56)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("(b) Cross-section in the three orientations (looking along the beam)", loc="left", fontweight="bold", fontsize=11)


def loop(ax):
    # cell standing
    ax.add_patch(Rectangle((0, 0), 12, 58, fc=LIQ, ec=INK, lw=1.2))
    ax.text(6, 26, "cell", ha="center", fontsize=10, color="#1757ac")
    A, B = (10.5, 58), (1.5, 0)
    for p, nm in ((A, "A"), (B, "B")):
        ax.add_patch(Circle(p, 1.3, fc=PORT, ec=INK, zorder=5))
        ax.text(p[0] - 3.2, p[1] + (3 if nm == "A" else -3.4), nm, color=PORT, fontweight="bold", fontsize=9)
    # reservoir: bottom outlet to the high port, always open
    R = (10.5, 68)
    ax.plot([A[0], A[0]], [A[1], R[1]], color="#1757ac", lw=2)
    ax.add_patch(Rectangle((R[0] - 6, R[1]), 12, 14, fc="white", ec=INK, lw=1.2))
    ax.add_patch(Rectangle((R[0] - 6, R[1]), 12, 5, fc=LIQ, ec="none"))
    ax.text(R[0] + 8, R[1] + 4, "reservoir, 1 L, glass or PFA,\non the high port, no valve:\nit takes the expansion", fontsize=8.5, color=INK, va="center")
    ax.plot([R[0], R[0], 30], [R[1] + 14, 92, 92], color=GAS, lw=2)
    ax.add_patch(Polygon([(30, 87), (46, 85), (48, 97), (32, 100)], closed=True, fc="#e6f7f2", ec=GAS, lw=1.2))
    ax.text(39, 92.5, "N₂ bag", ha="center", va="center", fontsize=8.5, color=INK)
    # header bottle (only while filling) -> V1 -> dry-break coupling -> low port
    Hd = (72, 60)
    ax.add_patch(Rectangle((Hd[0] - 7, Hd[1]), 14, 16, fc="white", ec=INK, lw=1.2, ls="--"))
    ax.add_patch(Rectangle((Hd[0] - 7, Hd[1]), 14, 9, fc=LIQ, ec="none"))
    ax.text(Hd[0] + 4, Hd[1] + 19, "header bottle, only while filling,\n≤ 30 cm above the top of the cell", ha="center", fontsize=8.5, color=INK)
    ax.plot([Hd[0], Hd[0], B[0], B[0]], [Hd[1], -9, -9, B[1]], color="#1757ac", lw=2)
    ax.add_patch(Polygon([(Hd[0] - 1.6, 24), (Hd[0] + 1.6, 24), (Hd[0] - 1.6, 28.5), (Hd[0] + 1.6, 28.5)], closed=True, fc="white", ec=INK, zorder=6))
    ax.text(Hd[0] + 3.5, 26, "fill valve V1", fontsize=8.5, va="center", color=INK)
    ax.add_patch(Rectangle((22, -10.6), 5, 3.2, fc="white", ec=INK, zorder=6))
    ax.text(24.5, -14.5, "dry-break coupling:\nthe header is taken away after filling", fontsize=8.5, color=INK, ha="left", va="top")
    ax.text(30, -6.5, "liquid enters at the bottom", fontsize=8.5, color="#1757ac")
    ax.annotate("gas leaves at the top,\nthrough the reservoir", (A[0], 63.5), (20, 50), fontsize=8.5, color=GAS,
                arrowprops=dict(arrowstyle="->", color=GAS))
    ax.text(26, 30, "Pressure in the cell is set by\nthe height of the liquid above it.\nNo pump and no gas bottle\nis ever connected to the cell.", fontsize=9, color=INK,
            bbox=dict(fc="#fff4ec", ec=PORT, lw=0.8, boxstyle="round,pad=0.5"))
    ax.set_xlim(-8, 100)
    ax.set_ylim(-30, 108)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("(c) Filling and expansion (not to scale)", loc="left", fontweight="bold", fontsize=11)


def main():
    fig, ax = plt.subplots(1, 3, figsize=(17, 6.4), gridspec_kw=dict(width_ratios=[1, 1.25, 1.05]))
    face(ax[0])
    sections(ax[1])
    loop(ax[2])
    fig.tight_layout()
    fig.savefig(OUT / "fig5_cell_layout.png", dpi=140)
    (OUT / "fig5_cell_layout.csv").write_text(
        "quantity,value_cm\ninner_u,58\ninner_v,58\ninner_depth,5 (or 8)\nwindow,0.4\nback_plate,0.8\nside_walls,1.0\n"
        "end_walls,1.2\nribs,5 x 0.4\nrib_end_gap,1.5\npmt_diameter,5.1\n")
    print("->", OUT / "fig5_cell_layout.png")


if __name__ == "__main__":
    main()
