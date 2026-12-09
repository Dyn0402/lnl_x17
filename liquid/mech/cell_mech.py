#!/usr/bin/env python3
"""cell_mech.py -- mechanics of the LAB cell behind the SiPM wall (liquid/CELL_DESIGN.md).   (2026-12-09)

One cast-acrylic cell per arm: inner U x V x DEPTH (58 x 58 x 5 or 8 cm), a thin front window, a thicker back plate,
internal acrylic ribs along v (the PMT axis, which is the beam direction) that tie the window to the back plate.
The four arms hold the same cell in four orientations (rotations about v):
    standing  (left / right arm): the window is vertical, u is the height, the load on the window is hydrostatic
    top arm   (cell above the target, window down): the window is the floor, uniform load rho g (DEPTH + head)
    bottom arm (window up): the window is the lid, the load is the head of the reservoir only

What is computed
  1. the window (and the back plate) as a thin Kirchhoff plate on rigid line supports (the ribs), finite differences
     on a 2.5 mm grid, edges clamped or simply supported (the glued edge is between the two); validated against the
     Timoshenko coefficients for a square plate;
  2. the tension in the ribs and in their glue lines;
  3. the volume the cell takes per kPa, and from it the pressure rise per kelvin of a cell closed without an expansion
     volume;
  4. the expansion volume, the global bending of a horizontal cell, the end walls, the masses.

Linear small-deflection theory: it overestimates deflection and stress once the deflection passes about half the
thickness (membrane action is ignored), so it is conservative there.

    ~/PycharmProjects/nTof_x17/.venv/bin/python liquid/mech/cell_mech.py
        -> liquid/out/cell_mech_window.csv, cell_mech_design.csv, cell_mech_checks.csv, fig4_cell_mech.png (+ .csv)
"""
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"

# ---- materials -------------------------------------------------------------------------------------------------
G = 9.81
RHO_LAB = 860.0          # kg/m3
RHO_PMMA = 1190.0
E_SHORT = 3.2e9          # Pa, cast PMMA, short-term
E_CREEP = 1.6e9          # Pa, apparent modulus under a load held for years at 20-25 C (about half)
NU = 0.37
SIG_LONG = 5.0e6         # Pa, long-term limit for acrylic wetted by scintillator (Daya Bay, arXiv:1202.2000)
SIG_JOINT = 2.5e6        # Pa, our limit for a glued joint in long-term tension (half of the sheet's)
SIG_SHORT = 10.0e6       # Pa, short loads (handling, a pressure test)
BETA_LAB = 9.0e-4        # 1/K, volumetric (LIQUID_PLAN section 7: "about 0.1 % per K")
ALPHA_PMMA = 7.0e-5      # 1/K, linear
K_LAB = 1.3e9            # Pa, bulk modulus of an alkylbenzene (order of magnitude)

# ---- geometry (m) ------------------------------------------------------------------------------------------------
U = V = 0.580            # inner face
T_BACK, T_SIDE, T_END, T_RIB = 0.008, 0.010, 0.012, 0.004
RIB_END_GAP = 0.015      # the ribs stop short of the end walls (liquid and gas pass, light mixes before the PMT)
HEAD = 0.10              # reservoir surface above the highest point of the liquid
H = 0.0025               # grid step


def d4(n, h, clamped):
    """1D fourth difference on n interior nodes with w = 0 at both ends; ghost w(-1) = +w(1) (clamped) or -w(1)."""
    main = np.full(n, 6.0)
    main[0] = main[-1] = 7.0 if clamped else 5.0
    return sp.diags([np.ones(n - 2), -4 * np.ones(n - 1), main, -4 * np.ones(n - 1), np.ones(n - 2)],
                    [-2, -1, 0, 1, 2]) / h ** 4


def d2(n, h):
    return sp.diags([np.ones(n - 1), -2 * np.ones(n), np.ones(n - 1)], [-1, 0, 1]) / h ** 2


def solve_plate(a, b, q, clamped, fixed=None, h=H):
    """D * biharmonic(w) = q on a x b, w = 0 on the edges and on `fixed` (bool mask). Returns per unit D:
    w*D [N m], the moment fields Mx, My, Mxy [N] (independent of D), and the reaction pressure on `fixed` [Pa]."""
    nx, ny = int(round(a / h)) - 1, int(round(b / h)) - 1
    Ix, Iy = sp.identity(nx), sp.identity(ny)
    K = (sp.kron(d4(nx, h, clamped), Iy) + 2 * sp.kron(d2(nx, h), d2(ny, h)) + sp.kron(Ix, d4(ny, h, clamped))).tocsr()
    f = np.broadcast_to(q, (nx, ny)).astype(float).ravel()
    w = np.zeros(nx * ny)
    free = np.ones(nx * ny, bool) if fixed is None else ~fixed.ravel()
    w[free] = spl.spsolve(K[free][:, free].tocsc(), f[free])
    react = (K @ w - f).reshape(nx, ny)                      # Pa on the constrained nodes (support pulls the plate back)
    W = np.zeros((nx + 4, ny + 4))                            # one boundary ring (w = 0) and one ghost ring
    W[2:-2, 2:-2] = w.reshape(nx, ny)
    sgn = 1.0 if clamped else -1.0
    W[0, :], W[-1, :] = sgn * W[2, :], sgn * W[-3, :]
    W[:, 0], W[:, -1] = sgn * W[:, 2], sgn * W[:, -3]
    C = W[1:-1, 1:-1]
    wxx = (W[2:, 1:-1] - 2 * C + W[:-2, 1:-1]) / h ** 2
    wyy = (W[1:-1, 2:] - 2 * C + W[1:-1, :-2]) / h ** 2
    wxy = (W[2:, 2:] - W[2:, :-2] - W[:-2, 2:] + W[:-2, :-2]) / (4 * h ** 2)
    return dict(w=C, Mx=-(wxx + NU * wyy), My=-(wyy + NU * wxx), Mxy=-(1 - NU) * wxy, react=react, h=h, nx=nx, ny=ny)


def rib_mask(nx, ny, n_ribs, h=H):
    """Ribs along y (v), equally spaced in x (u), T_RIB wide, stopping RIB_END_GAP short of the end walls."""
    m = np.zeros((nx, ny), bool)
    x = (np.arange(nx) + 1) * h
    y = (np.arange(ny) + 1) * h
    for k in range(1, n_ribs + 1):
        xc = k * U / (n_ribs + 1)
        m[np.ix_(np.abs(x - xc) <= T_RIB / 2 + 1e-9, (y >= RIB_END_GAP) & (y <= V - RIB_END_GAP))] = True
    return m


def load(kind, nx, depth, head=HEAD, h=H):
    """Pressure on the window [Pa]; x = u is the height in the standing orientation."""
    x = (np.arange(nx) + 1) * h
    if kind == "standing":
        return (RHO_LAB * G * (head + U - x))[:, None]
    if kind == "top":                                         # window is the floor
        return np.full((nx, 1), RHO_LAB * G * (head + depth))
    if kind == "bottom":                                      # window is the lid
        return np.full((nx, 1), RHO_LAB * G * head)
    if kind == "unit":
        return np.ones((nx, 1))
    raise ValueError(kind)


def stresses(s, t):
    """Surface stresses [Pa] for thickness t: largest principal stress and von Mises."""
    k = 6.0 / t ** 2
    sx, sy, sxy = k * s["Mx"], k * s["My"], k * s["Mxy"]
    c, r = (sx + sy) / 2, np.hypot((sx - sy) / 2, sxy)
    p1 = np.maximum(np.abs(c + r), np.abs(c - r))
    vm = np.sqrt(sx ** 2 - sx * sy + sy ** 2 + 3 * sxy ** 2)
    return p1, vm


def plate_D(E, t):
    return E * t ** 3 / (12 * (1 - NU ** 2))


def validate():
    """Square plate, uniform load, nu = 0.3 (Timoshenko & Woinowsky-Krieger, tables 8 and 35)."""
    global NU
    nu0, NU = NU, 0.3
    a, q, rows = 0.4, 1000.0, []
    s = solve_plate(a, a, np.full((1, 1), q), clamped=False, h=0.004)
    rows.append(("simply supported, w_max D / (q a^4)", s["w"].max() / (q * a ** 4), 0.00406))
    rows.append(("simply supported, M_max / (q a^2)", s["Mx"].max() / (q * a ** 2), 0.0479))
    s = solve_plate(a, a, np.full((1, 1), q), clamped=True, h=0.004)
    rows.append(("clamped, w_max D / (q a^4)", s["w"].max() / (q * a ** 4), 0.00126))
    rows.append(("clamped, |M| at edge centre / (q a^2)", np.abs(s["Mx"]).max() / (q * a ** 2), 0.0513))
    rows.append(("clamped, M at centre / (q a^2)", s["Mx"][s["nx"] // 2 + 1, s["ny"] // 2 + 1] / (q * a ** 2), 0.0231))
    NU = nu0
    return rows


def window_scan(depths=(0.05, 0.08)):
    """Every (ribs, edge, orientation): the moment field is independent of thickness, so stress goes as 1/t^2 and
    deflection as 1/(E t^3). One solve per support layout and load."""
    rows, sols = [], {}
    for n_ribs in (0, 2, 3, 4, 5, 6):
        for clamped in (True, False):
            nx, ny = int(round(U / H)) - 1, int(round(V / H)) - 1
            fixed = rib_mask(nx, ny, n_ribs) if n_ribs else None
            for kind in ("standing", "top", "bottom"):
                for depth in (depths if kind == "top" else depths[:1]):
                    s = solve_plate(U, V, load(kind, nx, depth), clamped, fixed)
                    sols[(n_ribs, clamped, kind, depth)] = s
                    # rib line load: reaction pressure summed across the rib width [N/m]
                    line = 0.0
                    if n_ribs:
                        x = (np.arange(nx) + 1) * H
                        for k in range(1, n_ribs + 1):
                            sel = np.abs(x - k * U / (n_ribs + 1)) <= T_RIB / 2 + 1e-9
                            ln = -(s["react"][sel, :].sum(axis=0)) * H           # N/m along the rib
                            mid = ln[int(0.1 * ny):int(0.9 * ny)]
                            line = max(line, mid.max())
                            s.setdefault("rib_end_peak", 0.0)
                            s["rib_end_peak"] = max(s["rib_end_peak"], ln.max())
                    for t in (0.002, 0.0023, 0.003, 0.0032, 0.004, 0.005, 0.006, 0.008, 0.010):
                        p1, vm = stresses(s, t)
                        rows.append(dict(
                            n_ribs=n_ribs, bay_mm=round(1e3 * U / (n_ribs + 1), 1), edge="clamped" if clamped else "simple",
                            orientation=kind, depth_cm=100 * depth if kind == "top" else np.nan, t_mm=1e3 * t,
                            p_max_kPa=float(load(kind, nx, depth).max()) / 1e3,
                            sigma_max_MPa=p1.max() / 1e6, von_mises_MPa=vm.max() / 1e6,
                            w_short_mm=1e3 * np.abs(s["w"]).max() / plate_D(E_SHORT, t),
                            w_creep_mm=1e3 * np.abs(s["w"]).max() / plate_D(E_CREEP, t),
                            vol_per_kPa_mL=1e6 * 1e3 * solve_unit_volume(sols, n_ribs, clamped, fixed) / plate_D(E_SHORT, t),
                            rib_line_N_per_m=line, rib_end_peak_N_per_m=s.get("rib_end_peak", 0.0),
                            rib_tension_MPa=line / T_RIB / 1e6, rib_end_tension_MPa=s.get("rib_end_peak", 0.0) / T_RIB / 1e6))
    return rows, sols


_UNIT = {}


def solve_unit_volume(sols, n_ribs, clamped, fixed):
    """Volume swept by the plate per Pa of uniform pressure, times D [m3 N m / Pa]."""
    key = (n_ribs, clamped)
    if key not in _UNIT:
        nx = int(round(U / H)) - 1
        s = solve_plate(U, V, load("unit", nx, 0), clamped, fixed)
        _UNIT[key] = s["w"].sum() * H * H
    return _UNIT[key]


def design_table(rows, n_ribs, t_win, depth):
    """The numbers of one design, worst of clamped and simply supported edges."""
    import pandas as pd
    df = pd.DataFrame(rows)
    out = []
    for part, t in (("window", t_win), ("back plate", T_BACK)):
        for kind in ("standing", "top", "bottom"):
            d = df[(df.n_ribs == n_ribs) & (df.orientation == kind) & (np.isclose(df.t_mm, 1e3 * t))]
            if kind == "top":
                d = d[np.isclose(d.depth_cm, 100 * depth)]
            if part == "back plate" and kind != "standing":
                continue          # lying flat, the back plate rests on its support (bottom arm) or carries only the head (top arm)
            w = d.loc[d.sigma_max_MPa.idxmax()]
            out.append(dict(part=part, t_mm=1e3 * t, orientation=kind, p_max_kPa=w.p_max_kPa,
                            sigma_max_MPa=d.sigma_max_MPa.max(), margin_to_5MPa=SIG_LONG / 1e6 / d.sigma_max_MPa.max(),
                            w_short_mm=d.w_short_mm.max(), w_creep_mm=d.w_creep_mm.max(),
                            w_over_t=d.w_creep_mm.max() / (1e3 * t), rib_line_N_per_m=d.rib_line_N_per_m.max(),
                            rib_tension_MPa=d.rib_tension_MPa.max(), rib_end_tension_MPa=d.rib_end_tension_MPa.max(),
                            vol_per_kPa_mL=d.vol_per_kPa_mL.max()))
    return out


def checks(rows, n_ribs, t_win, depth):
    """Everything that is not the plate solve: expansion, a closed cell, global bending, end walls, masses."""
    import pandas as pd
    df = pd.DataFrame(rows)
    sel = (df.n_ribs == n_ribs) & (df.orientation == "standing")
    # the stiffer edge (clamped) gives the smaller volume per kPa, so the larger pressure rise: conservative
    comp_w = float(df[sel & np.isclose(df.t_mm, 1e3 * t_win)].vol_per_kPa_mL.min())            # mL per kPa, short-term E
    comp_b = float(df[sel & np.isclose(df.t_mm, 1e3 * T_BACK)].vol_per_kPa_mL.min())
    vol = U * V * depth
    ribs_vol = n_ribs * T_RIB * (V - 2 * RIB_END_GAP) * depth
    liq = vol - ribs_vol
    beta_net = BETA_LAB - 3 * ALPHA_PMMA
    dv_per_k = liq * beta_net * 1e6                                                                # mL per K
    comp = comp_w + comp_b + 1e6 * 1e3 * liq / K_LAB                                               # mL per kPa
    sig_std = float(df[sel & np.isclose(df.t_mm, 1e3 * t_win)].sigma_max_MPa.max())            # worst edge condition
    p_std = float(df[sel & np.isclose(df.t_mm, 1e3 * t_win)].p_max_kPa.iloc[0])
    # stress per kPa of uniform extra pressure: scale the "bottom" case (uniform load rho g HEAD)
    selb = (df.n_ribs == n_ribs) & (df.orientation == "bottom") & np.isclose(df.t_mm, 1e3 * t_win)
    sig_per_kpa = float((df[selb].sigma_max_MPa / df[selb].p_max_kPa).max())
    m_acr = RHO_PMMA * (U * V * (t_win + T_BACK) + 2 * (U + 2 * T_END) * depth * T_SIDE + 2 * V * depth * T_END + ribs_vol)
    m_liq = RHO_LAB * liq
    # horizontal cell hung by two opposite edges: a box section, the two skins as flanges
    Wtot = (m_acr + m_liq) * G
    Mb = Wtot * U / 8
    hc = depth + (t_win + T_BACK) / 2
    I = V * t_win * T_BACK / (t_win + T_BACK) * hc ** 2
    y_win = hc * T_BACK / (t_win + T_BACK) + t_win / 2
    sig_glob = Mb * y_win / I
    # end wall (PMT window wall): strip of span = depth, clamped at the two skins, full bottom pressure
    p_bot = RHO_LAB * G * (HEAD + U)
    sig_end = p_bot * depth ** 2 / (2 * T_END ** 2)
    out = [
        ("liquid volume", liq * 1e3, "L"),
        ("mass of liquid", m_liq, "kg"),
        ("mass of acrylic", m_acr, "kg"),
        ("net expansion of the liquid against the cell", dv_per_k, "mL per K"),
        ("expansion volume for +-15 K", 2 * 15 * dv_per_k, "mL"),
        ("volume the cell takes per kPa (window + back plate + liquid compression)", comp, "mL per kPa"),
        ("pressure rise of a cell closed without expansion volume", dv_per_k / comp, "kPa per K"),
        ("window stress per kPa of extra pressure", sig_per_kpa, "MPa per kPa"),
        ("temperature rise that brings the closed standing cell to 5 MPa",
         (SIG_LONG / 1e6 - sig_std) / sig_per_kpa / (dv_per_k / comp), "K"),
        ("temperature rise that brings the closed standing cell to 10 MPa",
         (SIG_SHORT / 1e6 - sig_std) / sig_per_kpa / (dv_per_k / comp), "K"),
        ("pressure for 5 MPa in the window (uniform)", SIG_LONG / 1e6 / sig_per_kpa, "kPa"),
        ("pressure for 10 MPa in the window (uniform)", SIG_SHORT / 1e6 / sig_per_kpa, "kPa"),
        ("design pressure at the bottom of the standing cell", p_std, "kPa"),
        ("pneumatic test pressure (1.25 x)", 1.25 * p_std, "kPa"),
        ("pneumatic test pressure as a water column", 1.25 * p_std * 1e3 / (1000 * G) * 100, "cm of water"),
        ("global bending, horizontal cell hung by two edges: window stress", sig_glob / 1e6, "MPa"),
        ("end wall (12 mm) at the bottom pressure", sig_end / 1e6, "MPa"),
        ("standing cell at 2 g (transport, filled): window stress", 2 * sig_std, "MPa"),
    ]
    return out


def figure(rows, sols, n_ribs, t_win):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
    RAMP = ["#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
    ORANGE = "#f47230"
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                         "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.8})
    df = pd.DataFrame(rows)
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
    # (a) deflection map of the chosen window, standing
    s = sols[(n_ribs, True, "standing", 0.05)]
    w = 1e3 * s["w"] / plate_D(E_CREEP, t_win)
    im = ax[0].imshow(w.T, origin="lower", extent=(0, 100 * U, 0, 100 * V), cmap="Blues", aspect="equal")
    ax[0].grid(False)
    for k in range(1, n_ribs + 1):
        ax[0].plot([100 * k * U / (n_ribs + 1)] * 2, [100 * RIB_END_GAP, 100 * (V - RIB_END_GAP)], color=ORANGE, lw=1.5)
    fig.colorbar(im, ax=ax[0], label="outward deflection after creep [mm]", shrink=0.85)
    ax[0].set_xlabel("u [cm] (height when the cell stands; the bottom is at 0)")
    ax[0].set_ylabel("v [cm] (beam direction, PMT axis)")
    ax[0].set_title(f"Window {1e3 * t_win:.0f} mm, {n_ribs} ribs, standing", loc="left", fontweight="bold")
    # (b) stress vs bay width for each thickness, standing, worst edge
    d = df[(df.orientation == "standing") & (df.n_ribs > 0)]
    for t, col in zip((2, 3, 4, 5, 6), RAMP[1:]):
        g = d[np.isclose(d.t_mm, t)].groupby("bay_mm").sigma_max_MPa.max()
        ax[1].plot(g.index, g.values, "o-", color=col, label=f"{t} mm")
        ax[1].annotate(f"{t} mm", (g.index[-1], g.values[-1]), xytext=(6, 0), textcoords="offset points", color=col, va="center")
    ax[1].axhline(SIG_LONG / 1e6, color=ORANGE, lw=1.5)
    ax[1].annotate("long-term limit 5 MPa", (85, SIG_LONG / 1e6), xytext=(0, 5), textcoords="offset points", color=ORANGE)
    ax[1].set_yscale("log")
    ax[1].set_ylim(0.3, 40)
    ax[1].set_xlim(75, 215)
    ax[1].set_xlabel("distance between ribs [mm]")
    ax[1].set_ylabel("largest stress in the window [MPa]")
    ax[1].set_title("Standing cell, full of liquid", loc="left", fontweight="bold")
    # (c) deflection after creep
    for t, col in zip((2, 3, 4, 5, 6), RAMP[1:]):
        g = d[np.isclose(d.t_mm, t)].groupby("bay_mm").w_creep_mm.max()
        ax[2].plot(g.index, g.values, "o-", color=col)
        ax[2].annotate(f"{t} mm", (g.index[-1], g.values[-1]), xytext=(6, 0), textcoords="offset points", color=col, va="center")
    ax[2].set_yscale("log")
    ax[2].set_xlim(75, 215)
    ax[2].set_xlabel("distance between ribs [mm]")
    ax[2].set_ylabel("largest deflection after creep [mm]")
    ax[2].set_title("Bulge of the window", loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig(OUT / "fig4_cell_mech.png", dpi=150)
    d.groupby(["t_mm", "bay_mm"])[["sigma_max_MPa", "w_creep_mm"]].max().reset_index().to_csv(OUT / "fig4_cell_mech.csv", index=False)


def main():
    import pandas as pd
    OUT.mkdir(exist_ok=True)
    print("== validation: square plate, uniform load, nu = 0.3 (Timoshenko)")
    for name, got, ref in validate():
        print(f"  {name:42s} {got:.5f}   reference {ref:.5f}   ratio {got / ref:.3f}")
    rows, sols = window_scan()
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "cell_mech_window.csv", index=False, float_format="%.4g")
    print("\n== standing cell: largest window stress [MPa] (worst of clamped / simply supported edges)")
    d = df[df.orientation == "standing"]
    print(d.pivot_table(index="t_mm", columns="n_ribs", values="sigma_max_MPa", aggfunc="max").round(2).to_string())
    print("\n== standing cell: largest deflection after creep [mm]")
    print(d.pivot_table(index="t_mm", columns="n_ribs", values="w_creep_mm", aggfunc="max").round(2).to_string())
    print("\n== largest rib tension [MPa], mid-length / at the rib ends, standing")
    print(d.pivot_table(index="n_ribs", values=["rib_line_N_per_m", "rib_tension_MPa", "rib_end_tension_MPa"], aggfunc="max").round(3).to_string())
    allrows, allchecks = [], []
    for n_ribs, t_win in ((5, 0.004), (5, 0.0032), (6, 0.003), (6, 0.0023), (4, 0.004), (5, 0.003)):
        for depth in (0.05, 0.08):
            for r in design_table(rows, n_ribs, t_win, depth):
                allrows.append(dict(n_ribs=n_ribs, t_win_mm=1e3 * t_win, depth_cm=100 * depth, **r))
            for name, val, unit in checks(rows, n_ribs, t_win, depth):
                allchecks.append(dict(n_ribs=n_ribs, t_win_mm=1e3 * t_win, depth_cm=100 * depth, quantity=name, value=val, unit=unit))
    dd = pd.DataFrame(allrows)
    dd.to_csv(OUT / "cell_mech_design.csv", index=False, float_format="%.4g")
    dc = pd.DataFrame(allchecks)
    dc.to_csv(OUT / "cell_mech_checks.csv", index=False, float_format="%.4g")
    pd.set_option("display.width", 250)
    for (nr, tw), g in dd.groupby(["n_ribs", "t_win_mm"]):
        print(f"\n== design: {nr} ribs, window {tw:.1f} mm")
        print(g.drop(columns=["n_ribs", "t_win_mm"]).round(3).to_string(index=False))
    for (nr, tw, dp), g in dc.groupby(["n_ribs", "t_win_mm", "depth_cm"]):
        print(f"\n== checks: {nr} ribs, window {tw:.1f} mm, depth {dp:.0f} cm")
        for _, r in g.iterrows():
            print(f"  {r.quantity:75s} {r.value:9.3g} {r.unit}")
    figure(rows, sols, 5, 0.004)
    print("\n-> out/cell_mech_window.csv, cell_mech_design.csv, cell_mech_checks.csv, fig4_cell_mech.png")


if __name__ == "__main__":
    main()
