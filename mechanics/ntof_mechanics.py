"""The passive mechanics of the n_TOF arms, from Pierfrancesco's CAD, as one table for planning and Geant4.

    python3 mechanics/ntof_mechanics.py [mesh.npz]     # -> mechanics/ntof_mechanics.json + mechanics/out/ntof_mechanics_g4.csv

Source: the STEP of the four arms received 10 Dec 2026 (mechanics/CAD_INVENTORY.md section 2.1), meshed by
mechanics/ntof_apparatus_mesh.py into $WORK_DATA/lnl_x17/cad/ntof_apparatus/apparatus_mesh.npz. Only the generated JSON is
needed to use the table (ntof_mechanics.load()); the mesh is needed only to regenerate it.

Frame: the Geant4 frame of MX17_Full_Geant (GEOMETRY_COORDINATE_CONVENTION.md), in mm. The beam is +Y, the origin is the
target. Arm D is +X, B is -X, A is +Z, C is -Z. The STEP maps onto it by a pure rotation:
    X = z_STEP - z0,  Y = x_STEP - x0,  Z = y_STEP - y0.
x0 is where the window centres, the drift centres and the scintillator-bar centres of the four chambers all sit along the
beam (they agree to 0.1 mm), and y0, z0 centre the four Mylar windows. The STEP then has the windows at 205.0 mm and the
chambers slid tangentially by 15 mm in the same sense as the measured pinwheel (SimConfig mm_pinwheel_shift_cm), which
fixes the rotation. The feet of the corner posts are at -Y, the floor at EAR2, as they should be.

What is in the table (all aluminium, as far as we know (ask); each part a box with the density scaled so that the mass is
the CAD's, fill = CAD volume / box volume):
  plate_in   the inner plate of each SiPM wall plane (piastra1, 2 mm): a frame round a large window, as 4 strips
  plate_out  the outer plate (piastra2, 2 mm), full
  wallbar    the bar frame of each wall plane (Staffa7, Staffa8, Staffa9, piastrino1)
  bracket    the corner brackets that hold the chambers and join the walls (Staffa5, Staffa6)
  post       the four corner posts, 55 x 55 mm slotted profile, 783 mm along the beam
Left out: the SiPM boards and their holders, cables and screws (small, and not aluminium), the chambers and the
scintillator bars (Geant4 has its own), and the unnamed angle piece at one corner (see below).

Made symmetric (Dylan, 10 Dec 2026: "fill in what's missing such that it's the same on all sides"; "the corners were
square"):
  - the +X wall plane lacks its outer plate and one side bar in the file: copied from the -X wall plane, turned by 180
    degrees about the beam;
  - the file has a square post at one corner and an 87 x 77 mm angle piece round the outside of another: we put the square
    post at all four corners and leave the angle piece out.
Each part says whether it is "cad" or "filled".

Alignment to the measured set-up (option, used for Geant4): the wall-plane parts of each arm are moved radially so that
the front of the inner plate lands on the measured front of the SiPM wall (SimConfig: window + 11.0 cm = 314.0 mm on the
X arms, 314.5 mm on the Z arms; the CAD has 311.8 and 312.1 mm). The brackets and posts are not moved.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
JSON = HERE / "ntof_mechanics.json"
G4CSV = HERE / "out" / "ntof_mechanics_g4.csv"
AL_DENSITY = 2.699     # g/cm3 (G4_Al)
CLEAR = 0.15           # mm taken off each face of every box: parts that touch in the CAD must not overlap in Geant4

# measured set-up (MX17_Full_Geant include/SimConfig.hh, 10 Dec 2026): window distance + SiPM wall front from the window
SIM_WINDOW = {"X": 204.0, "Z": 204.5}
SIM_SIPM_FRONT = 110.0


def load(aligned=False):
    """The table: dict(meta=..., derived=..., parts=[...]). Each part: name, kind, side (+X/-X/+Z/-Z/corner), src (cad /
    filled), fill, lo, hi (mm, Geant4 frame; aligned=True gives the positions moved onto the measured SiPM wall front)."""
    t = json.loads(JSON.read_text())
    key = "lo_al" if aligned else "lo"
    for p in t["parts"]:
        p["lo"], p["hi"] = (p["lo_al"], p["hi_al"]) if aligned else (p["lo"], p["hi"])
    return t


# ---------------------------------------------------------------------------------------------------- extraction
def extract(npz):
    import numpy as np
    d = np.load(npz)
    pos, idx, offs = d["pos"], d["idx"], d["offs"]
    paths = [json.loads(s) for s in d["paths"]]

    def mesh(k):
        P = pos[offs[k][0]:offs[k + 1][0]].astype(float)
        I = idx[offs[k][1]:offs[k + 1][1]].reshape(-1, 3)
        return P, I

    def volume(P, I):
        a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]
        return float(abs(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6))

    # the frame: STEP -> Geant4
    win = [mesh(k)[0] for k, p in enumerate(paths) if p[-1] == "Mylar window"]
    x0 = float(np.mean([(P[:, 0].min() + P[:, 0].max()) / 2 for P in win]))
    zs = [P[:, 2].mean() for P in win if np.ptp(P[:, 2]) < 1]
    ys = [P[:, 1].mean() for P in win if np.ptp(P[:, 1]) < 1]
    z0, y0 = float(np.mean(zs)), float(np.mean(ys))

    def to_g4(P):
        return np.stack([P[:, 2] - z0, P[:, 0] - x0, P[:, 1] - y0], axis=1)

    parts = []

    def add(name, kind, lo, hi, vol, src="cad"):
        lo, hi = np.asarray(lo, float) + CLEAR, np.asarray(hi, float) - CLEAR   # parts that touch in the CAD must not overlap
        c = (lo + hi) / 2
        if kind in ("post", "bracket"):
            side = "corner"
        else:
            side = ("+X" if c[0] > 0 else "-X") if abs(c[0]) > abs(c[2]) else ("+Z" if c[2] > 0 else "-Z")
        bv = float(np.prod(hi - lo))
        parts.append(dict(name=name, kind=kind, side=side, src=src, fill=round(min(1.0, vol / bv), 3),
                          lo=[round(v, 2) for v in lo], hi=[round(v, 2) for v in hi], mass_g=round(vol / 1e3 * AL_DENSITY, 1)))

    KIND = {"piastra2": "plate_out", "Staffa7": "wallbar", "Staffa8": "wallbar", "Staffa9": "wallbar",
            "piastrino1": "wallbar", "Staffa5": "bracket", "Staffa6": "bracket"}
    post = None
    for k, p in enumerate(paths):
        leaf = p[-1].split(" Rev")[0]
        if not p[0].startswith("X17"):
            # the loose body: the square post (two pieces at +X+Z) and the angle piece (at -X+Z), split by position
            P, I = mesh(k)
            G = to_g4(P)[I]
            c = G.mean(1)
            sel = c[:, 0] > 0
            T = G[sel]
            lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
            a, b, cc = T[:, 0], T[:, 1], T[:, 2]
            vol = float(abs(np.einsum("ij,ij->i", a, np.cross(b, cc)).sum() / 6))
            post = (lo, hi, vol)
            continue
        if leaf == "piastra1":
            P, I = mesh(k)
            G = to_g4(P)
            lo, hi = G.min(0), G.max(0)
            vol = volume(P, I)
            ax = int(np.argmin(hi - lo))                     # the plate's normal: X or Z
            tang = 2 if ax == 0 else 0
            # the window: from the CAD outline (mechanics/ntof_mechanics.py history: 2 mm raster of the plate face)
            # the strips: along the beam (Y) the plate keeps WY at each end, across (tang) WT on each side
            wy0, wy1, wt0, wt1 = _window(P, I, to_g4, ax, tang)
            strips = [((lo[1], wy0), (lo[tang], hi[tang])), ((wy1, hi[1]), (lo[tang], hi[tang])),
                      ((wy0, wy1), (lo[tang], wt0)), ((wy0, wy1), (wt1, hi[tang]))]
            area = sum((s[0][1] - s[0][0]) * (s[1][1] - s[1][0]) for s in strips)
            for (ya, yb), (ta, tb) in strips:
                l, h = lo.copy(), hi.copy()
                l[1], h[1], l[tang], h[tang] = ya, yb, ta, tb
                add("piastra1 (strip)", "plate_in", l, h, vol * (yb - ya) * (tb - ta) / area)
            continue
        if leaf == "Staffa5":
            # an L-shaped plate with a hole: as the rectangles of its outline (10 mm raster), so that the box does not
            # fill the notch where the chamber's corner sits
            P, I = mesh(k)
            G = to_g4(P)
            lo, hi = G.min(0), G.max(0)
            vol = volume(P, I)
            ax = int(np.argmin(hi - lo))
            a, b = [i for i in range(3) if i != ax]
            rects = _rects(_raster(G, I, ax, a, b, 5.0))
            area = sum((r[1] - r[0]) * (r[3] - r[2]) for r in rects)
            for a0, a1, b0, b1 in rects:
                l, h = lo.copy(), hi.copy()
                l[a], h[a], l[b], h[b] = a0, a1, b0, b1
                add(leaf, "bracket", l, h, vol * (a1 - a0) * (b1 - b0) / area)
            continue
        if leaf in KIND:
            P, I = mesh(k)
            G = to_g4(P)
            add(leaf, KIND[leaf], G.min(0), G.max(0), volume(P, I))

    # symmetric fill: the +X wall plane, from the -X one turned by 180 degrees about the beam
    def rot180(p):
        lo, hi = p["lo"], p["hi"]
        return [-hi[0], lo[1], -hi[2]], [-lo[0], hi[1], -lo[2]]

    have = [(p["name"], np.add(p["lo"], p["hi"]) / 2) for p in parts if p["side"] == "+X"]
    for p in [q for q in parts if q["side"] == "-X"]:
        lo, hi = rot180(p)
        c = (np.array(lo) + np.array(hi)) / 2
        if not any(n == p["name"] and np.abs(c - hc).max() < 5 for n, hc in have):
            vol = p["fill"] * np.prod(np.subtract(hi, lo))
            add(p["name"], p["kind"], lo, hi, vol, src="filled")
    # corner posts: the CAD's square post at all four corners
    lo, hi, vol = post
    for sx in (1, -1):
        for sz in (1, -1):
            l, h = lo.copy(), hi.copy()
            l[0], h[0] = sorted((sx * lo[0], sx * hi[0]))
            l[2], h[2] = sorted((sz * lo[2], sz * hi[2]))
            add("corner post 55 x 55", "post", l, h, vol, src="cad" if (sx, sz) == (1, 1) else "filled")

    # Staffa7 + Staffa8 are two angle bars that interlock into one closed section at each end of a wall plane: one box
    ends = [p for p in parts if p["name"] in ("Staffa7", "Staffa8")]
    for p7 in [p for p in ends if p["name"] == "Staffa7"]:
        c7 = np.add(p7["lo"], p7["hi"]) / 2
        p8 = min((p for p in ends if p["name"] == "Staffa8" and p["side"] == p7["side"]),
                 key=lambda q: np.abs(np.add(q["lo"], q["hi"]) / 2 - c7).sum())
        lo, hi = np.minimum(p7["lo"], p8["lo"]), np.maximum(p7["hi"], p8["hi"])
        mass = p7["mass_g"] + p8["mass_g"]
        src = "filled" if "filled" in (p7["src"], p8["src"]) else "cad"
        parts.remove(p7)
        parts.remove(p8)
        ends.remove(p8)
        add("Staffa7+8 (end bar)", "wallbar", lo + CLEAR, hi - CLEAR, mass / AL_DENSITY * 1e3, src=src)
    # the corner brackets reach into the corner posts' square (the posts were drawn apart from the assembly): cut the
    # post's square out of each bracket rectangle (the real bracket is notched round the post (ask))
    pin, pout = posts_sq = (post[0][0] - CLEAR, post[1][0] + CLEAR)
    for p in [q for q in parts if q["name"] == "Staffa5"]:
        lo, hi = np.array(p["lo"]), np.array(p["hi"])
        pieces, changed = [(lo, hi)], False
        for sx in (1, -1):
            for sz in (1, -1):
                q0 = np.array([min(sx * pin, sx * pout), -1e9, min(sz * pin, sz * pout)])
                q1 = np.array([max(sx * pin, sx * pout), 1e9, max(sz * pin, sz * pout)])
                nxt = []
                for l, h in pieces:
                    if not (np.minimum(h, q1) > np.maximum(l, q0)).all():
                        nxt.append((l, h))
                        continue
                    changed = True
                    # split along X: the part outside the square's X range, then the rest outside its Z range
                    if l[0] < q0[0]:
                        nxt.append((l.copy(), np.array([q0[0], h[1], h[2]])))
                    if h[0] > q1[0]:
                        nxt.append((np.array([q1[0], l[1], l[2]]), h.copy()))
                    xl, xh = max(l[0], q0[0]), min(h[0], q1[0])
                    if l[2] < q0[2]:
                        nxt.append((np.array([xl, l[1], l[2]]), np.array([xh, h[1], q0[2]])))
                    if h[2] > q1[2]:
                        nxt.append((np.array([xl, l[1], q1[2]]), np.array([xh, h[1], h[2]])))
                pieces = nxt
        if not changed:
            continue
        parts.remove(p)
        dens = p["fill"]
        for l, h in pieces:
            add("Staffa5 (notched round the post)", "bracket", l + CLEAR, h - CLEAR, dens * np.prod(h - l), src=p["src"])

    # alignment onto the measured SiPM wall front
    front = {}
    for s in ("+X", "-X", "+Z", "-Z"):
        ax = 0 if "X" in s else 2
        pl = [p for p in parts if p["kind"] == "plate_in" and p["side"] == s]
        front[s] = min(abs(p["lo"][ax]) if s[0] == "+" else abs(p["hi"][ax]) for p in pl)
    shift = {s: round(SIM_WINDOW[s[1]] + SIM_SIPM_FRONT - front[s], 2) for s in front}
    for p in parts:
        lo, hi = list(p["lo"]), list(p["hi"])
        if p["side"] in shift:
            ax = 0 if "X" in p["side"] else 2
            dv = shift[p["side"]] * (1 if p["side"][0] == "+" else -1)
            lo[ax] += dv
            hi[ax] += dv
        p["lo_al"], p["hi_al"] = [round(v, 2) for v in lo], [round(v, 2) for v in hi]

    # derived numbers for the planning models (CAD frame, not aligned)
    walls = [p for p in parts if p["side"] in shift]
    pp = [p for p in parts if p["kind"] == "post"]
    outer = max(max(abs(p["lo"][0 if "X" in p["side"] else 2]), abs(p["hi"][0 if "X" in p["side"] else 2])) for p in walls)
    derived = dict(
        wall_front=round(float(np.mean(list(front.values()))), 1),
        wall_back=round(outer, 1),
        wall_half_width=round(max(max(abs(p["lo"][2 if "X" in p["side"] else 0]), abs(p["hi"][2 if "X" in p["side"] else 0]))
                                  for p in walls if p["kind"] == "plate_out"), 1),
        wall_y=[round(min(p["lo"][1] for p in walls), 1), round(max(p["hi"][1] for p in walls), 1)],
        post_in=round(float(pp[0]["lo"][0]), 1), post_out=round(float(pp[0]["hi"][0]), 1),
        post_y=[round(float(pp[0]["lo"][1]), 1), round(float(pp[0]["hi"][1]), 1)],
        post_fill=pp[0]["fill"],
        window=205.0,
        mass_kg=round(sum(p["mass_g"] for p in parts) / 1e3, 1),
        mass_kg_by_kind={k: round(sum(p["mass_g"] for p in parts if p["kind"] == k) / 1e3, 2)
                         for k in ("plate_in", "plate_out", "wallbar", "bracket", "post")},
    )
    meta = dict(source="X17 x4 22 07 25_2025-10-21.step (Pierfrancesco, Shapr3D export 10 Dec 2026)",
                frame="Geant4 MX17_Full_Geant: mm, beam +Y, origin at the target, D=+X B=-X A=+Z C=-Z",
                step_to_g4=dict(x0=round(x0, 2), y0=round(y0, 2), z0=round(z0, 2),
                                rule="X = z_STEP - z0, Y = x_STEP - x0, Z = y_STEP - y0"),
                align_shift_mm=shift, material="aluminium (ask), density scaled by fill",
                symmetric="Dylan, 10 Dec 2026: same on all sides; square posts at all four corners")
    JSON.write_text(json.dumps(dict(meta=meta, derived=derived, parts=parts), indent=1))
    print(f"{len(parts)} parts ({sum(p['src'] == 'filled' for p in parts)} filled), {derived['mass_kg']} kg; shift {shift}")
    print(json.dumps(derived, indent=1))
    write_g4_csv()


def _window(P, I, to_g4, ax, tang, g=2.0):
    """The window of the inner plate: the empty rectangle round the plate's centre, from a 2 mm raster of its face."""
    import numpy as np
    G = to_g4(P)
    T = G[I]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    nn = np.linalg.norm(n, axis=1)
    lo, hi = G.min(0), G.max(0)
    face = (np.abs(n[:, ax]) > 0.99 * nn) & (np.abs(T[:, :, ax].mean(1) - lo[ax]) < 0.01)
    a, b = 1, tang
    nx, ny = int((hi[a] - lo[a]) / g) + 1, int((hi[b] - lo[b]) / g) + 1
    xs, ys = lo[a] + g * (np.arange(nx) + 0.5), lo[b] + g * (np.arange(ny) + 0.5)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    M = np.zeros_like(X, bool)
    for t in T[face]:
        p0, p1, p2 = t[0][[a, b]], t[1][[a, b]], t[2][[a, b]]
        v0, v1 = p1 - p0, p2 - p0
        den = v0[0] * v1[1] - v0[1] * v1[0]
        if abs(den) < 1e-9:
            continue
        i0, i1 = int((min(p0[0], p1[0], p2[0]) - lo[a]) / g), int((max(p0[0], p1[0], p2[0]) - lo[a]) / g) + 1
        j0, j1 = int((min(p0[1], p1[1], p2[1]) - lo[b]) / g), int((max(p0[1], p1[1], p2[1]) - lo[b]) / g) + 1
        sx, sy = X[i0:i1, j0:j1] - p0[0], Y[i0:i1, j0:j1] - p0[1]
        u = (sx * v1[1] - sy * v1[0]) / den
        v = (sy * v0[0] - sx * v0[1]) / den
        M[i0:i1, j0:j1] |= (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9)
    ic, jc = nx // 2, ny // 2
    assert not M[ic, jc], "the plate is not open at its centre"
    i0 = ic
    while i0 > 0 and not M[i0 - 1, jc]:
        i0 -= 1
    i1 = ic
    while i1 < nx - 1 and not M[i1 + 1, jc]:
        i1 += 1
    j0 = jc
    while j0 > 0 and not M[ic, j0 - 1]:
        j0 -= 1
    j1 = jc
    while j1 < ny - 1 and not M[ic, j1 + 1]:
        j1 += 1
    return xs[i0] - g / 2, xs[i1] + g / 2, ys[j0] - g / 2, ys[j1] + g / 2


def _raster(G, I, ax, a, b, g):
    """Covered cells (g mm) of a plate's face that faces -ax, in the (a, b) plane: (mask, a edges, b edges)."""
    import numpy as np
    T = G[I]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    nn = np.linalg.norm(n, axis=1)
    lo, hi = G.min(0), G.max(0)
    face = (np.abs(n[:, ax]) > 0.99 * nn) & (np.abs(T[:, :, ax].mean(1) - lo[ax]) < 0.01)
    na, nb = int(np.ceil((hi[a] - lo[a]) / g)), int(np.ceil((hi[b] - lo[b]) / g))
    ea, eb = lo[a] + g * np.arange(na + 1), lo[b] + g * np.arange(nb + 1)
    ea[-1], eb[-1] = hi[a], hi[b]
    X, Y = np.meshgrid((ea[:-1] + ea[1:]) / 2, (eb[:-1] + eb[1:]) / 2, indexing="ij")
    M = np.zeros_like(X, bool)
    for t in T[face]:
        p0, p1, p2 = t[0][[a, b]], t[1][[a, b]], t[2][[a, b]]
        v0, v1 = p1 - p0, p2 - p0
        den = v0[0] * v1[1] - v0[1] * v1[0]
        if abs(den) < 1e-9:
            continue
        sx, sy = X - p0[0], Y - p0[1]
        u = (sx * v1[1] - sy * v1[0]) / den
        v = (sy * v0[0] - sx * v0[1]) / den
        M |= (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9)
    return M, ea, eb


def _rects(r):
    """Cover the covered cells by rectangles: runs along a in each row of b, then equal runs of consecutive rows merged."""
    M, ea, eb = r
    runs = {}
    for j in range(M.shape[1]):
        i = 0
        while i < M.shape[0]:
            if M[i, j]:
                k = i
                while k + 1 < M.shape[0] and M[k + 1, j]:
                    k += 1
                runs.setdefault(j, []).append((i, k))
                i = k + 1
            else:
                i += 1
    out, open_ = [], {}
    for j in range(M.shape[1] + 1):
        cur = set(runs.get(j, []))
        for run in list(open_):
            if run not in cur:
                j0 = open_.pop(run)
                out.append((ea[run[0]], ea[run[1] + 1], eb[j0], eb[j]))
        for run in cur:
            open_.setdefault(run, j)
    return out


def write_g4_csv(path=G4CSV):
    """The table for MX17_Full_Geant --mechanics: one box per line, aligned onto the measured SiPM wall front."""
    t = load(aligned=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        f.write("# n_TOF arm mechanics from the CAD (lnl_x17 mechanics/ntof_mechanics.py); Geant4 frame, mm; "
                "aluminium with density x fill; src cad|filled\n")
        w = csv.writer(f)
        w.writerow(["name", "kind", "side", "src", "fill", "cx", "cy", "cz", "hx", "hy", "hz"])
        for i, p in enumerate(t["parts"]):
            c = [(a + b) / 2 for a, b in zip(p["lo"], p["hi"])]
            h = [(b - a) / 2 for a, b in zip(p["lo"], p["hi"])]
            w.writerow([f"{p['kind']}_{i:03d}", p["kind"], p["side"], p["src"], p["fill"]] + [f"{v:.2f}" for v in c + h])
    print(f"wrote {path}")


if __name__ == "__main__":
    npz = Path(sys.argv[1]) if len(sys.argv) > 1 else \
        Path(os.environ.get("WORK_DATA", "")) / "lnl_x17/cad/ntof_apparatus/apparatus_mesh.npz"
    extract(npz)
