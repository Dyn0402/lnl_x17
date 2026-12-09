#!/usr/bin/env python3
"""cell_mech_thin.py -- thinner front windows on more ribs (lnl_x17 liquid/CELL_DESIGN.md section 4b, 2026-12-09).

The R12 smoke test showed that the 4 mm window and the ribs take about 2.7 MeV of the pair's energy sum.  The window
stress goes as (rib spacing / thickness)^2, so a thinner window needs proportionally closer ribs.  Same plate solver as
cell_mech.py, on a 1.25 mm grid, ribs as line supports on the nearest grid line; standing full cell, worst of clamped
and simply supported edges.

    python liquid/mech/cell_mech_thin.py  ->  liquid/out/cell_mech_thin.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cell_mech as M      # noqa: E402

H = 0.00125
#: (ribs, nominal window mm, thinnest sheet mm, rib mm)
DESIGNS = [(5, 4.0, 3.2, 4.0), (6, 3.0, 2.3, 4.0), (8, 3.0, 2.3, 3.0), (8, 2.5, 1.9, 3.0), (11, 2.0, 1.4, 2.0),
           (14, 2.0, 1.4, 2.0), (14, 1.5, 1.0, 2.0), (19, 1.5, 1.0, 1.5), (19, 1.0, 0.7, 1.5)]


def solve(n_ribs, clamped):
    nx, ny = int(round(M.U / H)) - 1, int(round(M.V / H)) - 1
    x, y = (np.arange(nx) + 1) * H, (np.arange(ny) + 1) * H
    fixed = np.zeros((nx, ny), bool)
    lines = [int(np.argmin(np.abs(x - k * M.U / (n_ribs + 1)))) for k in range(1, n_ribs + 1)]
    for i in lines:
        fixed[i, (y >= M.RIB_END_GAP) & (y <= M.V - M.RIB_END_GAP)] = True
    s = M.solve_plate(M.U, M.V, M.load("standing", nx, 0.05, h=H), clamped, fixed, h=H)
    ln = np.array([-(s["react"][i, :]) * H for i in lines])           # N/m along each rib
    return s, float(ln[:, int(0.1 * ny):int(0.9 * ny)].max()), float(ln.max())


def main():
    rows, cache = [], {}
    for n, t, tmin, trib in DESIGNS:
        if n not in cache:
            cache[n] = [solve(n, c) for c in (True, False)]
        r = dict(n_ribs=n, bay_mm=round(1e3 * M.U / (n + 1), 1), t_nominal_mm=t, t_min_mm=tmin, rib_mm=trib,
                 rib_area_pct=100 * n * trib * 1e-3 / M.U)
        for lab, tt in (("nominal", t), ("min", tmin)):
            sig = max(M.stresses(s, tt * 1e-3)[0].max() for s, _, _ in cache[n]) / 1e6
            wc = max(np.abs(s["w"]).max() for s, _, _ in cache[n]) / M.plate_D(M.E_CREEP, tt * 1e-3) * 1e3
            r[f"sigma_{lab}_MPa"], r[f"w_creep_{lab}_mm"] = sig, wc
            r[f"margin_{lab}"] = M.SIG_LONG / 1e6 / sig
        line, peak = max(c[1] for c in cache[n]), max(c[2] for c in cache[n])
        r.update(rib_line_N_per_m=line, rib_tension_MPa=line / (trib * 1e-3) / 1e6, rib_end_tension_MPa=peak / (trib * 1e-3) / 1e6)
        # dead acrylic in front of and inside the liquid, as an energy loss per lepton at normal incidence (1.19 g/cm3, 1.95 MeV cm2/g)
        r["window_MeV_per_lepton"] = 0.1 * t * 1.19 * 1.95
        rows.append(r)
        print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    out = Path(__file__).resolve().parent.parent / "out" / "cell_mech_thin.csv"
    pd.DataFrame(rows).to_csv(out, index=False, float_format="%.3f")
    print("->", out)


if __name__ == "__main__":
    main()
