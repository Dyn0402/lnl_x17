"""Concept of the LNL two-arm stand built from the n_TOF frame: the n_TOF cube on its side, on a new base.

What it does (Dylan, 7 Dec 2026: reuse the n_TOF mechanics instead of a new rolling stand):
  1. builds the two arms from the real MX17 module CAD (CEA v1.3 STEP) plus boxes for the SiPM wall and the
     liquid bars with their PMTs (sizes from planning/model3d.py, which cites their sources);
  2. builds the n_TOF cube (from the CAD of the arms since 10 Dec 2026, mechanics/ntof_frame.py: 55 mm corner posts
     679 mm over, 783 mm long, the long end upstream; the end squares are not in the CAD, so we close the frame with new
     squares on extensions of the posts at -575 and +475 mm, clear of the wall and the line's pumping branch), a base that puts the beam
     at 1.2 m, and a 30 x 30 profile holder per liquid arm (the same profile as the n_TOF liquid-cell holders);
  3. checks for clashes between the cube and the arm parts (and, for comparison, with the photo estimate of an 800 mm
     cube of 40 mm profile that we used before the CAD);
  4. writes a bill of materials priced with the unit prices of New Ingenia offer OC26-0450 (22 Jun 2026, CERN conditions);
  5. writes a STEP of the whole concept to $WORK_DATA/lnl_x17/cad/concepts (copied to EOS by hand) and PNG views.

Lab frame (mm), as planning/model3d.py: origin at the target, x right looking downstream, y up, z along the beam.
Beam position: arms on +x and -x. Cosmic position: the same arms remounted in the +y and -y slots of the cube.

Run:  ~/.venvs/cq/bin/python mechanics/stand_reuse.py   (needs cadquery; the CAD comes from $WORK_DATA/lnl_x17/cad,
      master copy /eos/experiment/ntof/data/x17/cad)
"""
import csv
import math
import os
import sys

import cadquery as cq
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ntof_frame as NF  # noqa: E402  (the frame's size: one place for this script and planning/model3d.py)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT, FIG = os.path.join(HERE, "out"), os.path.join(HERE, "figures")
CAD = os.path.join(os.environ.get("WORK_DATA", "/media/ucla/work"), "lnl_x17", "cad")
MX17_STEP = os.path.join(CAD, "mx17_module", "MX17 2026 v1.3 05 06 2026.stp")

# ---------------------------------------------------------------------------------------------- inputs
BEAM_H = 1200.0          # beam height above the floor: test_items.py "line" (~1.2 m, ask)
R_WIN = 204.0            # window face from the beam axis: n_TOF placement in Geant4 (sim2arm events3d.py geometry())
WALL_R0, WALL_T, WALL_W = NF.WALL_FRONT, NF.WALL_BACK - NF.WALL_FRONT, NF.WALL_W   # SiPM wall plane: the CAD
WALL_X = NF.WALL_ACROSS                                                            # across the arm: 569 mm
LD, LW, AC = 80.0, 550.0, 10.0                    # liquid depth, width across the arm, acrylic wall: model3d.py
PMT2 = dict(r=26.0, rb=29.0, Lg=95.0, Lb=110.0)   # 2-inch PMT with base: model3d.py PMT[2] (typical class)
N_BARS = 2                                        # baseline liq2: 2 bars along the beam, PMT at each end across the arm
HOUSING_GAP = 15.0                                # housing front to acrylic, model3d.py

# The n_TOF cube: mechanics/ntof_frame.py (the CAD of the arms; the photo estimate was 800 mm of 40 mm profile)
CUBE_S, CUBE_P, CUBE_L, CUBE_Z0 = NF.CUBE_S, NF.CUBE_P, NF.CUBE_L, NF.CUBE_Z0
PHOTO_S, PHOTO_P = 800.0, 40.0

# The n_TOF mounting stock of 30 x 30 profile (OC26-0450, Stephan, June 2026; x17_facility_search inventory "ls_holders"):
# pieces by length (mm) and brackets. Dylan, 10 Dec 2026: all of it can go to LNL; where it is now is not known (ask).
STOCK_30 = {2000: 2, 800: 8, 600: 16, 200: 16}
STOCK_ANGLE30, STOCK_FIX4 = 150, 10

# Prices: New Ingenia offer OC26-0450, 22 Jun 2026, CHF, CERN conditions (Bosch Rexroth profile)
CHF = dict(p30_per_m=12.96, cut=3.55, angle30=4.82, angle_r28=8.51, fix4=25.02)
EUR_PER_CHF = 1.07
# Not in the offer, so GUESSES: 45 x 45 profile per metre (~2.3 x the 30 x 30 price), levelling feet, base plates
GUESS = dict(p45_per_m=30.0, angle45=9.0, foot=25.0, plate=40.0)


# ---------------------------------------------------------------------------------------------- geometry helpers
def box(cx, cy, cz, sx, sy, sz):
    return cq.Workplane("XY").box(sx, sy, sz).translate((cx, cy, cz)).val()


def cyl_x(cx, cy, cz, r, L):        # cylinder along lab x
    return cq.Workplane("YZ").circle(r).extrude(L).translate((cx - L / 2, cy, cz)).val()


def arm_to_lab(shape, slot):
    """Arm frame (r outward along +x, t along y, z along the beam) to the lab, for slot +x, -x, +y or -y."""
    ang = {"+x": 0, "+y": 90, "-x": 180, "-y": 270}[slot]
    return shape.rotate((0, 0, 0), (0, 0, 1), ang)


def mx17_module():
    """The CEA v1.3 module, moved so that its window sits at r = R_WIN facing the beam (arm frame, slot +x).
    In the STEP the window is the +z face (z = 307.96) and the active-area axis is the gas-flange centre
    (x = -189.6, y = -1079.5); see MX17_Geant design/GEOMETRY_FROM_CAD.md."""
    shp = cq.importers.importStep(MX17_STEP).val()
    solids = [s for s in shp.Solids() if s.Volume() > 50.0]     # drop screws and small parts for speed
    comp = cq.Compound.makeCompound(solids)
    comp = comp.translate((189.6, 1079.5, -307.96))             # window face to z = 0, axis to the origin
    comp = comp.rotate((0, 0, 0), (0, 1, 0), -90)               # +z (window side) -> -x (towards the beam)
    return comp.translate((R_WIN, 0, 0))


def scaled_width(liq_r0):
    """Liquid face (mm) that covers the same angle from the target as the planned 550 mm face at r = 374 mm."""
    return NF.liquid_face(liq_r0)


def arm_parts(liq_r0, lw=LW):
    """Arm frame, slot +x. liq_r0 = radius where the liquid starts (model3d.py: 374 mm); lw = liquid face
    (across the arm and along the beam; 550 mm planned)."""
    LW = lw
    p = {}
    p["wall"] = box(WALL_R0 + WALL_T / 2, 0, 0, WALL_T, WALL_X, WALL_W)
    zin = LW / N_BARS
    zo = zin + 2 * AC
    rc = liq_r0 + LD / 2
    bars = [box(rc, 0, (-(N_BARS - 1) / 2 + i) * zo, LD + 2 * AC, LW + 2 * AC, zo) for i in range(N_BARS)]
    p["liquid bars"] = cq.Compound.makeCompound(bars)
    pm = []
    for i in range(N_BARS):
        zc = (-(N_BARS - 1) / 2 + i) * zo
        for sg in (-1, 1):
            t0 = sg * (LW / 2 + AC)
            d = cq.Vector(0, sg, 0)
            g = cq.Solid.makeCylinder(PMT2["r"], PMT2["Lg"], cq.Vector(rc, t0, zc), d)
            b = cq.Solid.makeCylinder(PMT2["rb"], PMT2["Lb"], cq.Vector(rc, t0 + sg * PMT2["Lg"], zc), d)
            pm += [g, b]
    p["PMTs"] = cq.Compound.makeCompound(pm)
    tend = LW / 2 + AC + PMT2["Lg"] + PMT2["Lb"]
    p["_tend"], p["_rc"], p["_rback"], p["_zspan"] = tend, rc, rc + LD / 2 + AC, N_BARS * zo
    p["_litres"] = LD * LW * LW / 1e6
    return p


def cube(S=CUBE_S, P=CUBE_P, L=CUBE_L, z0=CUBE_Z0):
    """The n_TOF frame on its side: the 4 corner posts of the CAD along the beam (their middle at z0), extended at both
    ends by stubs of 45 x 45 profile to a new end square (ntof_frame.EXTENSIONS: -575 and +475 mm). The CAD has no end
    squares; why the new ones sit where they do is in ntof_frame.py. Returns members as (name, shape, length, profile)."""
    m, h, EP = [], S / 2 - P / 2, NF.EXT_P
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.append(("cube post", box(sx * h, sy * h, z0, P, P, L), L, P))
    for zp, ze in NF.EXTENSIONS:
        ls = abs(ze - zp)
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.append(("extension stub", box(sx * h, sy * h, (zp + ze) / 2, EP, EP, ls), ls, EP))
        z = ze - math.copysign(EP / 2, ze)
        for sy in (-1, 1):
            m.append(("extension end bar", box(0, sy * h, z, S - 2 * P, EP, EP), S - 2 * P, EP))
        for sx in (-1, 1):
            m.append(("extension end bar", box(sx * h, 0, z, EP, S - 2 * P, EP), S - 2 * P, EP))
    return m


def base(S=CUBE_S, L=CUBE_L):
    """A new base of 45 x 45 profile: two A-frame trestles, one under each end square of the cube, joined by floor
    rails and one diagonal per side. The space under the cube stays free, because in the cosmic position the bottom
    arm (liquid, PMTs, holder) hangs below the cube, between the trestles. NF.BASE_W wide, so that the PMTs of the
    bottom arm (out to |x| ~ 0.5 m) pass inside the legs. The beam axis ends at BEAM_H."""
    P, m = 45.0, []
    W = NF.BASE_W
    y_top = -S / 2 - P / 2                    # the top rails carry the cube's end bars
    y_floor = -BEAM_H + 40 + P / 2            # 40 mm levelling feet
    zts = NF.SUPPORT_Z                        # under the two new end squares
    Lleg = y_top - y_floor - P
    ym = (y_top + y_floor) / 2
    for zt in zts:
        m.append(("trestle top rail", box(0, y_top, zt, W, P, P), W, P))
        m.append(("trestle floor rail", box(0, y_floor, zt, W, P, P), W, P))
        for sx in (-1, 1):
            m.append(("trestle leg", box(sx * (W / 2 - P / 2), ym, zt, P, Lleg, P), Lleg, P))
            lb = math.hypot(Lleg, W / 2 - 2 * P)
            ang = math.degrees(math.atan2(W / 2 - 2 * P, Lleg))
            br = box(0, 0, 0, P, lb, P).rotate((0, 0, 0), (0, 0, 1), sx * ang)
            m.append(("trestle brace", br.translate((sx * (W / 4 - P / 2), ym, zt)), lb, P))
    Lf, zm = zts[1] - zts[0] - P, (zts[0] + zts[1]) / 2
    for sx in (-1, 1):
        m.append(("floor rail along the beam", box(sx * (W / 2 - P / 2), y_floor, zm, P, P, Lf), Lf, P))
        ld = math.hypot(Lleg, Lf)
        br = box(0, 0, 0, P, ld, P).rotate((0, 0, 0), (1, 0, 0), math.degrees(math.atan2(Lf, Lleg)))
        m.append(("side diagonal", br.translate((sx * (W / 2 - P / 2), ym, zm)), ld, P))
    return m, (W, L, y_floor)


def liquid_holder(arm, S=CUBE_S):
    """Per liquid arm, 30 x 30 profile (as the n_TOF liquid-cell holders): two rails along the beam behind the
    housing, two cross bars spanning the frame's face, and four stand-offs to the corner posts. The cross bars and the
    stand-offs sit at +-NF.HOLDER_Z along the beam, between the trestles: at the ends of its posts the frame rests on the
    trestles, and in the cosmic position the bottom arm's holder must not land there. Arm frame, slot +x."""
    P, m = 30.0, []
    r_rail = arm["_rback"] + 15 + P / 2
    zh = NF.HOLDER_Z
    L_rail = 2 * zh + P
    for sg in (-1, 1):
        m.append(("holder rail", box(r_rail, sg * (arm["_tend"] - 80), 0, P, P, L_rail), L_rail, P))
    span = S + 2 * P
    for sz in (-1, 1):
        m.append(("holder cross bar", box(r_rail, 0, sz * zh, P, span, P), span, P))
        Ls = r_rail - P / 2 - S / 2
        if Ls > 5:
            for sg in (-1, 1):
                m.append(("holder stand-off", box(S / 2 + Ls / 2, sg * (S / 2 - CUBE_P / 2), sz * zh, Ls, P, P), Ls, P))
    return m


# ---------------------------------------------------------------------------------------------- clash check
def overlap(a, b):
    """Overlap volume of two shapes, solid by solid (an intersection of two compounds can miss overlaps: it reported 0
    for a trestle rail through the liquid on 10 Dec 2026)."""
    tot = 0.0
    for x in a.Solids():
        bx = x.BoundingBox()
        for y in b.Solids():
            by = y.BoundingBox()
            if bx.xmax < by.xmin or by.xmax < bx.xmin or bx.ymax < by.ymin or by.ymax < bx.ymin or \
               bx.zmax < by.zmin or by.zmax < bx.zmin:
                continue
            try:
                tot += x.intersect(y).Volume()
            except Exception:
                return float("nan")
    return tot


def pmt_post_clearance(S, P, liq_r0, wall_back=NF.WALL_BACK):
    """Radial clearance (mm) between the PMT bases and the cube's corner posts, + = clear.
    The PMTs run across the arm from |t| = LW/2 + AC to tend, past the posts at |t| in [S/2 - P, S/2] whenever
    tend > S/2 - P. They clear the posts if they pass outside them (rc - rb >= S/2) or inside (rc + rb <= S/2 - P)."""
    rc = liq_r0 + LD / 2
    tend = LW / 2 + AC + PMT2["Lg"] + PMT2["Lb"]
    if tend < S / 2 - P:
        return float("inf")
    return max(rc - PMT2["rb"] - max(S / 2, wall_back), (S / 2 - P) - (rc + PMT2["rb"]))


def liq_r0_needed(S, wall_back=NF.WALL_BACK):
    """Smallest liquid start radius with the PMTs passing outside the corner posts and the wall plane, 5 mm margin."""
    return max(S / 2, wall_back) + PMT2["rb"] + 5 - LD / 2


# ---------------------------------------------------------------------------------------------- bill of materials
def from_stock(members):
    """Which 30 x 30 members can be cut from the n_TOF stock: each takes the shortest free piece at least as long."""
    free = sorted(l for l, n in STOCK_30.items() for _ in range(n))
    ok = []
    for name, _, L, P in sorted(members, key=lambda m: -m[2]):
        if P != 30.0:
            continue
        fit = [l for l in free if l >= L]
        if not fit:
            return False
        free.remove(min(fit))
        ok.append(name)
    return True


def bom(members, stock=False):
    rows = {}
    for name, _, L, P in members:
        k = (name, P)
        r = rows.setdefault(k, dict(item=name, profile=f"{P:.0f} x {P:.0f}", n=0, length_mm=0.0))
        r["n"] += 1
        r["length_mm"] += L
    out = []
    for r in rows.values():
        if r["profile"] == "30 x 30" and stock:
            chf, src = 0, "n_TOF stock (OC26-0450 pieces)"
        elif r["profile"] == "30 x 30":
            chf, src = r["length_mm"] / 1000 * CHF["p30_per_m"] + r["n"] * CHF["cut"], "OC26-0450"
        else:
            chf, src = r["length_mm"] / 1000 * GUESS["p45_per_m"] + r["n"] * CHF["cut"], "guess (45 x 45 not quoted)"
        out.append(dict(r, length_m=round(r["length_mm"] / 1000, 2), chf=round(chf), src=src))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(FIG, exist_ok=True)

    # ---- 1. clearance of the PMTs with the liquid where planned (r0 = 374 mm): the CAD frame and the old photo estimate
    print("PMT clearance with the liquid where planned (r0 = 374 mm):")
    for lbl, S, P in (("CAD", CUBE_S, CUBE_P), ("photo estimate (before 10 Dec)", PHOTO_S, PHOTO_P)):
        print(f"  {lbl}: cube {S:.0f} mm, {P:.0f} mm posts: clearance {pmt_post_clearance(S, P, 374.0):+.0f} mm, "
              f"the liquid may start from r = {liq_r0_needed(S):.0f} mm")
    liq_r0 = max(374.0, liq_r0_needed(CUBE_S))

    # ---- 2. parts
    arm = arm_parts(liq_r0, scaled_width(liq_r0))
    arm374 = arm_parts(374.0)
    mod = mx17_module()
    cube_m = cube()
    base_m, (W, D, y_floor) = base()
    hold_m = liquid_holder(arm)

    # ---- 3. clash check on the real solids (slot +x), cube at the estimate
    cube_c = cq.Compound.makeCompound([s for _, s, _, _ in cube_m])
    checks = []
    for label, a in ((("planned r0 = 374", arm374),) if liq_r0 == 374.0 else
                     (("planned r0 = 374", arm374), (f"moved r0 = {liq_r0:.0f}", arm))):
        for part in ("wall", "liquid bars", "PMTs"):
            v = overlap(a[part], cube_c)
            checks.append((label, part, v))
    bb = mod.BoundingBox()          # the module is a compound of ~70 solids: a bounding-box test is enough here
    gap = (CUBE_S / 2 - CUBE_P) - max(abs(bb.xmax), abs(bb.ymin), abs(bb.ymax))
    checks.append(("module", "MX17 module", 0.0 if gap > 0 else float("nan")))
    print(f"MX17 module: outermost point {max(abs(bb.xmax), abs(bb.ymin), abs(bb.ymax)):.0f} mm from the axis, "
          f"{gap:.0f} mm inside the cube's posts")
    base_c = cq.Compound.makeCompound([s for _, s, _, _ in base_m])
    for part in ("liquid bars", "PMTs"):
        checks.append(("cosmic, bottom arm", part + " vs base", overlap(arm_to_lab(arm[part], "-y"), base_c)))
    hold_c = cq.Compound.makeCompound([arm_to_lab(s, "-y") for _, s, _, _ in hold_m])
    checks.append(("cosmic, bottom arm", "holder vs base", overlap(hold_c, base_c)))
    print("\nOverlap (mm^3; 0 = no clash), with the cube unless stated:")
    for c in checks:
        print(f"  {c[0]:18s} {c[1]:12s} {c[2]:12.0f}")

    # ---- 4. bill of materials (beam position: two liquid arms)
    ext_m = [m for m in cube_m if m[0].startswith("extension")]   # the short-end extension is new; the cube is reused
    members = base_m + ext_m + hold_m + hold_m           # one holder per arm
    stock = from_stock(hold_m + hold_m)
    n_joints_30 = 2 * len(hold_m)                         # two angle brackets per 30 x 30 member end
    stock = stock and 2 * n_joints_30 <= STOCK_ANGLE30 and 4 <= STOCK_FIX4
    rows = bom(members, stock)
    new30 = sum(r["chf"] for r in bom(hold_m + hold_m) if r["profile"] == "30 x 30") + \
        round(2 * n_joints_30 * CHF["angle30"]) + round(4 * CHF["fix4"])
    n_joints_45 = 2 * len(base_m) + 2 * len(ext_m)
    S0 = "n_TOF stock" if stock else "OC26-0450"
    extra = [
        dict(item="angle brackets 30 x 30 (sets)", profile="", n=2 * n_joints_30, length_m="",
             chf=0 if stock else round(2 * n_joints_30 * CHF["angle30"]), src=S0),
        dict(item="angle brackets 45 x 45 (sets)", profile="", n=n_joints_45, length_m="", chf=round(n_joints_45 * GUESS["angle45"]), src="guess"),
        dict(item="fixing brackets M6 (sets of 4), holders to cube", profile="", n=4, length_m="",
             chf=0 if stock else round(4 * CHF["fix4"]), src=S0),
        dict(item="levelling feet", profile="", n=4, length_m="", chf=round(4 * GUESS["foot"]), src="guess"),
        dict(item="Al plates: cube to base, arm-slot adapters", profile="", n=6, length_m="", chf=round(6 * GUESS["plate"]), src="guess"),
        dict(item="packing and delivery", profile="", n=1, length_m="", chf=67, src="OC26-0450"),
    ]
    rows += extra
    tot = sum(r["chf"] for r in rows)
    with open(os.path.join(OUT, "stand_reuse_bom.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["item", "profile", "n", "length_m", "chf", "src"], extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
        w.writerow(dict(item="TOTAL (CHF)", chf=tot))
        w.writerow(dict(item="TOTAL (EUR)", chf=round(tot * EUR_PER_CHF)))
        if stock:
            w.writerow(dict(item="TOTAL (CHF) if the n_TOF stock is not found", chf=tot + new30))
    print(f"\nBOM: {len(members)} profile members, CHF {tot} (~EUR {tot * EUR_PER_CHF:.0f}); the cube itself is reused (CHF 0)"
          + (f"; the 30 x 30 holders come from the n_TOF stock (CHF {new30} if it is not found)" if stock else ""))
    for r in rows:
        print(f"  {r['item']:48s} {r['profile']:8s} n={r['n']:<3} {str(r['length_m']):>6} m  CHF {r['chf']:>5}  {r['src']}")

    # ---- 5. STEP of the concept (beam position) and the cosmic position. The module goes in as its three plates
    #         (window flange, gas frame, readout + support), not the full CEA solid: that keeps the file at a few MB
    #         (with the full module it was ~300 MB). The full module is in the CEA STEP itself.
    mod_light = cq.Compound.makeCompound([
        box(R_WIN + 2.5, 0, 0, 5, 440, 440), box(R_WIN + 20, 0, 0, 30, 440, 440), box(R_WIN + 45.7, 0, 0, 16.4, 470, 470)])
    step_dir = os.path.join(CAD, "concepts")
    os.makedirs(step_dir, exist_ok=True)
    for pos, slots in (("beam", ("+x", "-x")), ("cosmic", ("+y", "-y"))):
        asm = cq.Assembly(name=f"lnl_stand_{pos}")
        for nm, s, _, _ in cube_m:
            asm.add(s, color=cq.Color(0.75, 0.75, 0.78))
        for nm, s, _, _ in base_m:
            asm.add(s, color=cq.Color(0.55, 0.55, 0.6))
        for slot in slots:
            asm.add(arm_to_lab(mod_light, slot), name=f"MX17 {slot}", color=cq.Color(0.8, 0.6, 0.2))
            asm.add(arm_to_lab(arm["wall"], slot), name=f"wall {slot}", color=cq.Color(0.15, 0.15, 0.15))
            asm.add(arm_to_lab(arm["liquid bars"], slot), name=f"liquid {slot}", color=cq.Color(0.5, 0.8, 0.95))
            asm.add(arm_to_lab(arm["PMTs"], slot), name=f"PMTs {slot}", color=cq.Color(0.2, 0.2, 0.3))
            for nm, s, _, _ in hold_m:
                asm.add(arm_to_lab(s, slot), color=cq.Color(0.65, 0.7, 0.75))
        asm.export(os.path.join(step_dir, f"lnl_stand_{pos}.step"))
    print("STEP written:", os.path.join(step_dir, "lnl_stand_beam.step"), os.path.join(step_dir, "lnl_stand_cosmic.step"))

    # ---- 6. figures
    render(cube_m, base_m, hold_m, arm, mod, (W, D, y_floor), liq_r0)


def tri(shape, tol=2.0):
    v, f = shape.tessellate(tol, 0.5)
    V = np.array([p.toTuple() for p in v])
    return [V[list(t)] for t in f]


def render(cube_m, base_m, hold_m, arm, mod, foot, liq_r0):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    col = dict(cube=(0.72, 0.74, 0.78), base=(0.5, 0.52, 0.56), mod=(0.85, 0.62, 0.25), wall=(0.12, 0.12, 0.12),
               liq=(0.45, 0.75, 0.95), pmt=(0.25, 0.25, 0.35), hold=(0.55, 0.65, 0.72), pipe=(0.6, 0.6, 0.6))
    mod_t = tri(mod, 3.0)
    pipe = cq.Workplane("XY").circle(19.05).circle(17.4).extrude(900).translate((0, 0, -900)).val()
    dome = cq.Workplane("XY").sphere(11.0).val()

    def scene(slots):
        items = [(tri(s), col["cube"]) for _, s, _, _ in cube_m] + [(tri(s), col["base"]) for _, s, _, _ in base_m]
        items += [(tri(pipe), col["pipe"]), (tri(dome), (0.8, 0.45, 0.2))]
        for slot in slots:
            ang = {"+x": 0, "+y": 90, "-x": 180, "-y": 270}[slot]
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
            items.append(([t @ R.T for t in mod_t], col["mod"]))
            for key, cc in (("wall", "wall"), ("liquid bars", "liq"), ("PMTs", "pmt")):
                items.append((tri(arm_to_lab(arm[key], slot)), col[cc]))
            items += [(tri(arm_to_lab(sh, slot)), col["hold"]) for _, sh, _, _ in hold_m]
        return items

    def draw(ax, items, elev, azim, lim):
        L = np.array([0.3, 0.8, 0.5])
        L /= np.linalg.norm(L)
        TT, FC = [], []
        for T, c in items:            # one collection, so that matplotlib depth-sorts across parts
            T = np.array(T)
            n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
            n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
            sh = 0.45 + 0.55 * np.abs(n @ L)
            TT.append(T[:, :, [2, 0, 1]])
            FC.append(np.c_[np.outer(sh, c), np.ones(len(sh))])
        ax.add_collection3d(Poly3DCollection(np.concatenate(TT), facecolors=np.concatenate(FC), edgecolor="none"))
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(-BEAM_H, 2 * lim - BEAM_H)
        ax.set_box_aspect((1, 1, 1)); ax.view_init(elev, azim); ax.set_axis_off()

    beam, cosmic = scene(("+x", "-x")), scene(("+y", "-y"))
    fig = plt.figure(figsize=(15, 5.6), dpi=120)
    for i, (items, el, az, ttl) in enumerate([
            (beam, 22, -60, "Beam position: arms left and right of the beam"),
            (beam, 0, 180, "Looking down the beam (beam position)"),
            (cosmic, 0, 180, "Cosmic position: the same arms in the top and bottom slots")]):
        ax = fig.add_subplot(1, 3, i + 1, projection="3d")
        draw(ax, items, el, az, 900)
        ax.set_title(ttl, fontsize=10)
    fig.suptitle(f"n_TOF cube on its side (CAD: {CUBE_S:.0f} mm over the posts, {CUBE_P:.0f} mm profile) on a new base, beam at "
                 f"{BEAM_H / 1000:.1f} m; liquid {scaled_width(liq_r0) / 10:.0f} x {scaled_width(liq_r0) / 10:.0f} cm from r = {liq_r0:.0f} mm", fontsize=11)
    fig.tight_layout()
    p = os.path.join(FIG, "stand_reuse_views.png")
    fig.savefig(p)
    print("figure:", p)

    # cross-section across the beam at z = 0 (2D), beam position, showing the PMT / corner-post clash
    import matplotlib.patches as mp
    fig, axs = plt.subplots(1, 2, figsize=(12, 6), dpi=120)
    for ax, r0, lw, S, P, ttl in (
            (axs[0], liq_r0, scaled_width(liq_r0), CUBE_S, CUBE_P,
             f"CAD frame ({CUBE_S:.0f} mm, {CUBE_P:.0f} mm posts): liquid where planned, PMTs pass "
             f"{pmt_post_clearance(CUBE_S, CUBE_P, liq_r0):.0f} mm outside"),
            (axs[1], 374.0, LW, PHOTO_S, PHOTO_P, "Our photo estimate before the CAD (800 mm, 40 mm): PMTs hit the posts")):
        h = S / 2
        CP = P
        for sx in (-1, 1):
            for sy in (-1, 1):
                ax.add_patch(mp.Rectangle((sx * h - (CP if sx > 0 else 0), sy * h - (CP if sy > 0 else 0)), CP, CP,
                                          facecolor=(0.85, 0.2, 0.2, 0.75), edgecolor="k", zorder=5))
        ax.add_patch(mp.Rectangle((-h, -h), 2 * h, 2 * h, fill=False, ls=":", color="0.6"))
        for sg in (-1, 1):
            x0 = sg * R_WIN
            ax.add_patch(mp.Rectangle((min(x0, x0 + sg * 50), -235), 50, 470, color=col["mod"]))
            ax.add_patch(mp.Rectangle((min(sg * WALL_R0, sg * (WALL_R0 + WALL_T)), -WALL_X / 2), WALL_T, WALL_X, color=col["wall"]))
            ax.add_patch(mp.Rectangle((min(sg * (r0 - AC), sg * (r0 + LD + AC)), -(lw / 2 + AC)), LD + 2 * AC, lw + 2 * AC, color=col["liq"]))
            rc = r0 + LD / 2
            for st in (-1, 1):
                t0 = st * (lw / 2 + AC)
                ax.add_patch(mp.Rectangle((sg * rc - PMT2["r"], min(t0, t0 + st * PMT2["Lg"])), 2 * PMT2["r"], PMT2["Lg"], color="0.35"))
                tb = t0 + st * PMT2["Lg"]
                ax.add_patch(mp.Rectangle((sg * rc - PMT2["rb"], min(tb, tb + st * PMT2["Lb"])), 2 * PMT2["rb"], PMT2["Lb"], color=col["pmt"]))
        ax.plot(0, 0, "o", color=(0.8, 0.45, 0.2))
        ax.set_xlim(-620, 620); ax.set_ylim(-620, 620); ax.set_aspect("equal")
        ax.set_xlabel("x (mm), across the beam"); ax.set_ylabel("y (mm), up")
        ax.set_title(ttl, fontsize=10)
        ax.grid(alpha=0.3)
    fig.suptitle("Cross-section at the target, beam into the page. Red squares: the cube's corner posts", fontsize=10)
    fig.tight_layout()
    p = os.path.join(FIG, "stand_reuse_section.png")
    fig.savefig(p)
    print("figure:", p)


if __name__ == "__main__":
    sys.exit(main())
