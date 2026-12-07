"""The 3D model of the two-arm test at LNL: every physical part, its size, where the size comes from, and its items.

    python3 planning/model3d.py     # needs planning/out/test_items.json (test_items.py); writes planning/out/model3d.json

The page (site/model3d.js, the "3D model" tab of lnl-test-items.html) draws what this file lists. Nothing here is a CAD
design: it is a mock-up to see how the parts fit together, how big the arms are with their PMTs, where the rack and the
gas go, and what touches what when the stand rolls from the beam position (arms left and right) to the cosmic position
(arms above and below the target).

Frames (mm). Lab: origin at the target, x to the right when looking downstream, y up, z along the beam (downstream).
The floor is at y = -BEAM_H. Arm parts are given once in the arm frame (r, t, z): r = distance from the beam axis along
the arm's outward normal, t = the tangential direction, z = along the beam. The page places arm B on +x and arm A on -x
(the Detector view: A left, B right, beam into the page), and rolls both about the beam.

Each group has `src`, the origin of its dimensions:
  geant  MX17_Geant shared/MX17ModuleGeometry.hh AsBuiltSpec, or the sim2arm Geant4 beam-line model;
  spec   a number written in planning/test_items.py (the item's spec) or liquid/LIQUID_PLAN.md;
  data   a standard size or a maker's datasheet (19-inch racks, NIM, 50 L cylinders, PMT classes);
  guess  nobody has the number yet: a place-holder of plausible size and position, to be replaced.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
ITEMS = json.loads((OUT / "test_items.json").read_text(encoding="utf-8"))
QTY = {it["id"]: {c: (p or {}).get("qty", 0) or 0 for c, p in it["per"].items()} for it in ITEMS["items"]}
CFGS = [c["id"] for c in ITEMS["configs"]]
LIQ = [c for c in CFGS if c.startswith("liq")]

BEAM_H = 1200.0  # beam height above the floor: test_items.py "line" spec "~1.2 m" (ask)
FLOOR = -BEAM_H

GROUPS: list[dict] = []
ROUTES: list[dict] = []


def grp(id, name, sec, items, frame, solids, *, src, dims="", note="", only=None, layer=0, clash=False, support=False,
        anchors=None, label=None, lpos=None):
    """One clickable part.

    items    item ids of test_items.py; for an arm part a dict {"A": [...], "B": [...]} when the arms differ
    frame    "arm" (drawn on both arms, rolls with the stand), "roll" (the rolling part of the stand, drawn once) or "lab"
    solids   shapes (box, frame, cyl, tube, hemi, wedge) in that frame
    only     set-up ids that have this part (None: all)
    layer    explode index of an arm part (0 = the chamber, outwards)
    clash    take part in the clearance check
    support  a support: the check reports its distance from the target (test_items.py "stand": every support >= 27 cm)
    anchors  named points (frame coordinates) where cables and gas lines end
    """
    GROUPS.append(dict(id=id, name=name, sec=sec, items=items, frame=frame, solids=solids, src=src, dims=dims, note=note,
                       only=only, layer=layer, clash=clash, support=support, anchors=anchors or {}, label=label, lpos=lpos))


def box(c, s, **k):            # centre, size; arm frame: (r, t, z), lab: (x, y, z)
    return dict(k="box", c=list(c), s=list(s), **k)


def frame_(c, outer, ap, th, **k):  # a square ring in the arm (t, z) plane, thickness th along r
    return dict(k="frame", c=list(c), o=list(outer), a=list(ap), th=th, **k)


def cyl(c, r, L, ax, **k):     # ax: 0, 1, 2 = first, second, third coordinate of the frame
    return dict(k="cyl", c=list(c), r=r, L=L, ax=ax, **k)


def tube(c, ri, ro, L, ax, **k):
    return dict(k="tube", c=list(c), ri=ri, ro=ro, L=L, ax=ax, **k)


def wedge(c0, c1, w0, w1, th, **k):  # a light guide from a (th x w0) face at c0 to a (th x w1) face at c1 along the arm t axis
    return dict(k="wedge", c0=list(c0), c1=list(c1), w0=w0, w1=w1, th=th, **k)


# Look of a solid (the page maps these): m = glass | metal | pcb | scint | liquid | acrylic | dark | plastic | ghost | mesh
# ------------------------------------------------------------------------------------------------- the Micromegas
# MX17_Geant shared/MX17ModuleGeometry.hh, AsBuiltSpec: window 440 on a 5 mm flange (aperture 400.2), 30 mm drift in a
# 440 Al gas frame (aperture 410), readout board 470 x 470 x 1.7 offset +15 mm, Al support plate 8 mm 440 x 466
# (aperture 402); four M1 cards 41 x 160 x 1.6 flat on the board edge, two per connector edge at +-100 mm.
# The window face sits at r = 204 mm (test_items.py "stand": faces at +-204 mm from the beam).
R0 = 204.0
grp("mm", "Micromegas chamber", "mm", {"A": ["mmA", "win"], "B": ["mmB", "mmB_fix", "win"]}, "arm", [
    box((R0 + 0.3, 0, 0), (0.6, 440, 440), m="window"),
    frame_((R0 + 2.5, 0, 0), (440, 440), (400.2, 400.2), 5, m="metal"),
    frame_((R0 + 20, 0, 0), (440, 440), (410, 410), 30, m="metal"),
    box((R0 + 20, 0, 0), (30, 406, 406), m="gas"),
    box((R0 + 35.85, 15, 15), (1.7, 470, 470), m="pcb"),
    box((R0 + 39.2, 0, 0), (5, 440, 432), m="foam"),
    frame_((R0 + 45.7, 0, 0), (440, 466), (402, 402), 8, m="metal"),
], src="geant", layer=0, clash=True,
    dims="active 40 × 36 cm, window 44 × 44 cm at 204 mm from the beam; 30 mm drift; board 47 × 47 cm; 5 cm deep with the support plate",
    note="Window, drift frame, readout board and support plate as in the Geant4 as-built model. The mesh is at ground; "
         "the drift and the resistive strips take one HV channel each.",
    anchors=dict(gas_in=(R0 + 20, -235, -200), gas_out=(R0 + 20, -235, 200), hv=(R0 + 40, -240, 0), pt100=(R0 + 46, 0, -233)),
    label="Micromegas")

cards = []
for zc in (-100, 100):   # +t connector edge
    cards.append(box((R0 + 34.2, 239.9, zc), (1.6, 41, 160), m="pcb2"))
for tc in (-100, 100):   # +z connector edge
    cards.append(box((R0 + 34.2, tc, 239.9), (1.6, 160, 41), m="pcb2"))
grp("m1", "M1 multiplexing cards", "mm", {"A": ["m1_cern"], "B": ["m1_ital", "m1_new"]}, "arm", cards, src="geant", layer=0,
    dims="4 per chamber, 41 × 160 mm, flat on two edges of the readout board",
    note="Two per connector edge (X and Y). Which edges face up or down on the stand is not decided; here the X cards "
         "point away from the other arm's side and the Y cards downstream.",
    anchors=dict(out_t=(R0 + 40, 262, 0), out_z=(R0 + 40, 0, 262)))

# ------------------------------------------------------------------------------------------------- the SiPM walls
# Measured at n_TOF (MX17_Full_Geant include/SimConfig.hh and GEOMETRY_COORDINATE_CONVENTION.md §5, survey of 17 Jul
# 2026, all four walls): the front of the SiPM enclosure is 11.0 cm behind the mylar and the enclosure is 3.5 cm deep,
# so it fills r = 314-349 mm here. It is 62 cm long along the bars, with the 3 mm bars centred in it (20 bars of
# 25 x 500 mm, 16 read). The width across the bars is not written down anywhere. From Dylan's photo looking along the
# n_TOF beam (2 Jul 2026, planning/model3d_ref/ntof_arms_along_beam_20260702.jpg) the black brackets, which mark the
# width of the black-taped enclosure, span ~62 cm across the bars (900 px at ~14.5 px/cm, scaled from the 46.6 cm
# chamber support plate next to them; +-3 cm for the perspective). So the wall takes a 62 x 62 x 3.5 cm box with the
# bars in the middle, 6 cm of margin on every side of the bar array, and nothing else may sit in it. The SiPM cables
# leave at the two ends of the bars, into the boards (INFN note of 9 May 2026, MX17_Documentation/sipm_wall).
W0, WD = 314.0, 35.0           # measured
W_U, W_V = 620.0, 620.0        # across the bars (photo) and along the bars (measured)
W_BAR = 25.0
wall = [box((W0 + WD / 2, 0, 0), (WD, W_U, W_V), m="tape")]
for i in range(20):
    wall.append(box((W0 + WD / 2, (-9.5 + i) * W_BAR, 0), (3, W_BAR - 0.6, 500), m="scint"))
for zc in (-262, 262):
    wall.append(box((W0 + WD / 2, 0, zc), (12, 20 * W_BAR, 20), m="pcb2"))
grp("walls", "SiPM wall", "walls", ["walls", "wall_dark"], "arm", wall, src="geant", layer=1, clash=True,
    dims="black-taped enclosure 62 × 62 × 3.5 cm, its front 11.0 cm behind the mylar (r = 31.4–34.9 cm; depth and length "
         "measured, width from a photo); 20 bars 3 × 25 × 500 mm centred in it, 6 cm from each edge",
    note="The bars run along the beam. The trigger and the time of flight between the arms. The enclosure is 12 cm wider "
         "and 12 cm longer than the 50 × 50 cm bar array, with the bars in the middle: that is the space the wall needs.",
    anchors=dict(sig_up=(W0 + WD / 2, 0, -330), sig_dn=(W0 + WD / 2, 0, 330), bias=(W0 + WD / 2, -200, -330)))
tw = []
for sz in (-1, 1):   # the boards in towers at the two ends of the bars (place and size a guess)
    tw.append(box((W0 + WD / 2, 0, sz * (W_V / 2 + 3)), (WD, W_U - 40, 6), m="metal"))
    for tc in (-160, 160):
        tw.append(box((W0 + WD / 2, tc, sz * (W_V / 2 + 6 + 55)), (30, 100, 110), m="pcb2"))
grp("wall_boards", "Wall interface and SiPM-power boards", "walls", ["wall_boards", "wall_support"], "arm", tw, src="guess",
    layer=1, clash=True, dims="an aluminium plate at each end of the bars with two towers of boards (~10 × 11 cm each, guess)",
    note="INFN note of 9 May 2026: 4 towers of 5 boards (LEMO interface and SiPM power) on aluminium plates at the two "
         "ends of the bars; the SiPM cables come out there. Where they go on the LNL stand is not decided. They are drawn "
         "just past the bar ends, within the wall's depth, so they add ~12 cm along the beam at each end.")
# Black brackets between the chamber's support plate and the wall (photo of 2 Jul: one at each end across the bars,
# ~13 cm long, their outer edges flush with the enclosure). The number along the beam and their length are not measured.
R_MMB = R0 + 49.7
br = [box(((R_MMB + W0) / 2, sg * (W_U / 2 - 65), sz * 180), (W0 - R_MMB, 130, 30), m="bracket") for sg in (-1, 1) for sz in (-1, 1)]
grp("mm_brackets", "Black brackets, chamber to wall", "mech", ["stand"], "arm", br, src="photo", layer=0,
    dims="~13 cm across the bars, filling the 6.4 cm between the chamber's support plate and the wall (photo); 2 per edge (guess)",
    note="As at n_TOF: black brackets at the two edges of the wall, across the bars, hold the chamber. Their outer edges "
         "mark the width of the wall's enclosure.")

# ------------------------------------------------------------------------------------------------- the liquid bars
# liquid/LIQUID_PLAN.md and test_items.py "bars": 55 x 55 x 8 cm of liquid per arm right behind the wall, in 2 bars
# (inside 27.5 x 55 x 8 cm) or 3 bars (18.3 x 55 x 8 cm) of clear cast PMMA, 10 mm walls (LIQUID_PLAN; 3 mm is
# recommended by the Geant4 study, HANDOFF next step 3), a PMT at each end. The long side runs across the arm (t).
LD, LW, AC = 80.0, 550.0, 10.0
L_IN0 = W0 + WD + 15 + AC   # the light-tight housing's front (15 mm before the acrylic) touches the wall's back (r = 34.9 cm):
#                             the liquid starts at r = 37.4 cm (sim2arm leg_layout.py: "right behind the SiPM wall (~37 cm)")
PMT = {2: dict(r=26.0, rb=29.0, Lg=95.0, Lb=110.0), 3: dict(r=38.5, rb=41.0, Lg=120.0, Lb=130.0)}  # glass, base radii and lengths


def pmt_solids(t_face, rc, zc, inch, sign, along=1):
    """A PMT with its base along the arm t axis, glass window on the face at t_face, pointing outwards (sign)."""
    p = PMT[inch]
    out = [cyl((rc, t_face + sign * p["Lg"] / 2, zc), p["r"], p["Lg"], along, m="glass"),
           cyl((rc, t_face + sign * (p["Lg"] + p["Lb"] / 2), zc), p["rb"], p["Lb"], along, m="dark")]
    return out


for cfg, nb, inch in (("liq2", 2, 2), ("liq3", 3, 3)):
    zin = LW / nb                          # inside length along the beam of one bar
    zo = zin + 2 * AC
    zs = [(-(nb - 1) / 2 + i) * zo for i in range(nb)]
    rc = L_IN0 + LD / 2
    sol, pm = [], []
    for zc in zs:
        sol.append(box((rc, 0, zc), (LD + 2 * AC, LW + 2 * AC, zo), m="acrylic"))
        sol.append(box((rc, 0, zc), (LD, LW, zin - 2), m="liquid"))
        for sg in (-1, 1):
            pm += pmt_solids(sg * (LW / 2 + AC), rc, zc, inch, sg)
    span = nb * zo
    grp(f"bars_{cfg}", "Liquid calorimeter: acrylic bars", "calo", ["bars", "liquid", "fluor", "wrap", "grease"], "arm", sol,
        src="spec", layer=2, clash=True, only=[cfg],
        dims=f"{nb} bars per arm, inside {zin / 10:.1f} × 55 × 8 cm each; 55 × 55 × 8 cm = 24 L of liquid per arm; 10 mm acrylic",
        note="Clear walls keep the light by total internal reflection. The long side runs across the arm, a PMT at each end "
             "(liquid/LIQUID_PLAN.md §5). The liquid starts at r = 37.4 cm: its housing touches the back of the SiPM wall.",
        anchors=dict(fill=(rc + LD / 2 + AC, 0, -span / 2 + 40)))
    p = PMT[inch]
    tend = LW / 2 + AC + p["Lg"] + p["Lb"]
    grp(f"pmts_{cfg}", f"{inch}″ PMTs with bases", "calo", ["pmt2" if inch == 2 else "pmt3", "hv_pmt"], "arm", pm,
        src="data", layer=2, clash=True, only=[cfg],
        dims=f"{2 * nb} per arm, Ø {2 * p['rb']:.0f} mm, {p['Lg'] + p['Lb']:.0f} mm long with the base (typical {inch}″ class)",
        note=f"The PMTs stick out {(p['Lg'] + p['Lb']) / 10:.0f} cm at both ends: with them an arm is {2 * tend / 10:.0f} cm wide.",
        anchors=dict(sig_l=(rc, -tend, 0), sig_r=(rc, tend, 0)))
    hz = span + 40
    grp(f"housing_{cfg}", "Light-tight housing", "calo", ["housing"], "arm",
        [box((rc, 0, 0), (LD + 2 * AC + 30, 2 * tend + 40, hz), m="housing")],
        src="guess", layer=2, clash=True, only=[cfg],
        dims=f"one box per arm, ~{(LD + 2 * AC + 30) / 10:.0f} × {(2 * tend + 40) / 10:.0f} × {hz / 10:.0f} cm (guess)",
        note="It also carries the PMTs, so that no PMT hangs on a glued acrylic joint.")
    grp(f"frames_{cfg}", "Arm frame for the liquid", "mech", ["frames"], "arm", [
        box((rc + LD / 2 + AC + 40, sg * (tend - 60), 0), (40, 40, hz + 120), m="profile") for sg in (-1, 1)] + [
        box((rc + LD / 2 + AC + 40, 0, sz * (hz / 2 + 40)), (40, 2 * tend - 80, 40), m="profile") for sz in (-1, 1)],
        src="guess", layer=2, only=[cfg], support=True,
        dims="40 × 40 mm aluminium profiles behind the housing (guess); carries ~33 kg of liquid and acrylic + the PMTs",
        note="Each arm then weighs 40–45 kg, about 2.5 times the n_TOF arm (test_items.py frames).")

# ------------------------------------------------------------------------------------------------- the small plastics
# test_items.py "plast": 2 per arm, 20 x 30 x 2 cm PVT with light guides; Geant4 (sim2arm events3d.py): r 414-434 mm,
# 197 mm across, 300 mm along the beam, 3 mm gap; the PMT at the outer end (Detector view).
P0 = 414.0
pl, pp = [], []
for sg in (-1, 1):
    tc = sg * (1.5 + 98.5)
    pl.append(box((P0 + 10, tc, 0), (20, 197, 300), m="scint"))
    t1 = sg * 200.0
    pl.append(wedge((P0 + 10, t1, 0), (P0 + 10, t1 + sg * 110, 0), 300, 52, 20, m="acrylic"))
    pp += pmt_solids(t1 + sg * 110, P0 + 10, 0, 2, sg)
grp("plast", "Small plastic scintillators", "calo", ["plast", "plast_mount"], "arm", pl, src="geant", layer=2, clash=True,
    only=["plast"], dims="2 per arm, 20 × 30 × 2 cm PVT, a fish-tail light guide to one PMT each",
    note="Trigger leg and energy behind the walls, as at n_TOF.")
grp("pmts_plast", "2″ PMTs with bases", "calo", ["pmt2", "hv_pmt"], "arm", pp, src="data", layer=2, clash=True, only=["plast"],
    dims="1 per plastic, Ø 58 mm, 205 mm long with the base (typical 2″ class)",
    anchors=dict(sig_l=(P0 + 10, -520, 0), sig_r=(P0 + 10, 520, 0)))

# ------------------------------------------------------------------------------------------------- the stand (a concept)
# test_items.py "stand": arms at +-204 mm, rolls 90 deg about the beam, every support >= 27 cm from the target, a rotation
# lock and a lifting point. Nobody has designed it; this is one way to do it, sized to clear the widest arm (the liquid
# with 3" PMTs): two rings around the beam on rollers, rails between the rings carrying the arms.
RING_Z, RING_RI, RING_RO = 470.0, 690.0, 750.0
roll = [tube((0, 0, sz * RING_Z), RING_RI, RING_RO, 50, 2, m="profile") for sz in (-1, 1)]
BACK_R, BACK_T, POST_T, POST_Z = 565.0, 460.0, 330.0, 345.0   # behind the liquid frames (r ≤ 524), outside the wall (|t|, |z| ≤ 310)


def arm_xy(ang, r_, t_):
    a = math.radians(ang)
    return r_ * math.cos(a) - t_ * math.sin(a), r_ * math.sin(a) + t_ * math.cos(a)


for ang in (0, 180):    # behind each arm: a back frame of rails tied to both rings, and four posts down to the chamber
    bx, by = arm_xy(ang, BACK_R, 0)
    for sg in (-1, 1):
        x, y = arm_xy(ang, BACK_R, sg * BACK_T)
        roll.append(box((x, y, 0), (40, 40, 2 * RING_Z + 50), m="profile"))
    for sz in (-1, 1):
        roll.append(box((bx, by, sz * RING_Z), (40 if ang % 180 == 0 else 2 * BACK_T + 40, 2 * BACK_T + 40 if ang % 180 == 0 else 40, 40), m="profile"))
        for sg in (-1, 1):
            r_mid = (R0 + 50 + BACK_R) / 2
            x, y = arm_xy(ang, r_mid, sg * POST_T)
            L = BACK_R - R0 - 50
            roll.append(box((x, y, sz * POST_Z), (L, 30, 30), m="profile"))
            x2, y2 = arm_xy(ang, R0 + 50, sg * (POST_T - 40))
            roll.append(box((x2, y2, sz * (POST_Z - 50)), (16, 110, 130), m="metal"))
grp("stand_roll", "Two-arm stand: rolling part", "mech", ["stand"], "roll", roll, src="guess", support=True,
    dims=f"two rings Ø {2 * RING_RO / 10:.0f} cm at ±{RING_Z / 10:.0f} cm from the target; per arm a back frame of 40 × 40 mm rails at {BACK_R / 10:.0f} cm "
         f"and four posts down to the chamber (concept)",
    note="A concept only, to see the space it needs: the arms on rails between two rings that roll on four rollers, "
         "turned by hand by 90° between the beam position and the cosmic position, with a lock in each.")
base = [box((sx * 520, FLOOR + 30, 0), (60, 60, 2 * RING_Z + 260), m="profile") for sx in (-1, 1)]
base += [box((0, FLOOR + 30, sz * (RING_Z + 60)), (1100, 60, 60), m="profile") for sz in (-1, 1)]
yr = -math.sqrt((RING_RO + 45) ** 2 - 330 ** 2)
for sx in (-1, 1):
    for sz in (-1, 1):
        base.append(box((sx * 330, (FLOOR + 60 + yr - 45) / 2, sz * RING_Z), (50, yr - 45 - FLOOR - 60, 50), m="profile"))
        base.append(cyl((sx * 330, yr, sz * RING_Z), 45, 60, 2, m="dark"))
grp("stand_base", "Two-arm stand: base and rollers", "mech", ["stand", "survey"], "lab", base, src="guess", support=True,
    dims="~1.1 × 1.2 m on the floor (concept)", note="The fixed part: a floor frame, four posts and the rollers.",
    label="Stand")

# ------------------------------------------------------------------------------------------------- target and beam line
# sim2arm/events3d.py LINE['dome300'] (the Geant4 beam line, Geant4 y = our z): PVC flange r 15-33 at -27..-16, the grey
# PVC tube r 21-24 from -165 to -27, an Al flange r 20.5-40 at -185..-165, the SS pipe r 17.4-19.05 to -620 and a SS
# flange r 31-57 at -620..-585. test_items.py "holder": Cu hemisphere R 11 mm, 300 um.
line = [tube((0, 0, -21.5), 15, 33, 11, 2, m="plastic"), tube((0, 0, -96), 21, 24, 138, 2, m="plastic"),
        tube((0, 0, -175), 20.5, 40, 20, 2, m="metal"), tube((0, 0, -402.5), 17.4, 19.05, 435, 2, m="metal"),
        tube((0, 0, -602.5), 31, 57, 35, 2, m="metal")]
grp("beamline", "Beam pipe end (Geant4 model)", "target", ["line", "current"], "lab", line, src="geant", clash=True,
    dims="SS pipe Ø 38 mm, grey PVC tube Ø 48 mm, flanges up to Ø 114 mm; the last 62 cm",
    note="The last 62 cm of the line as in the Geant4 model. Which CN line (−15°, 0° or +15°), its floor space "
         "(~1.5 × 1.5 m) and the beam height (~1.2 m) are to be asked.", label="Beam", lpos=(0, 90, -1100))
grp("line_up", "CN beam line, upstream (to ask)", "target", ["line"], "lab", [
    tube((0, 0, -1950), 17.4, 19.05, 2600, 2, m="ghostmetal"),
    box((0, FLOOR + 1, -200), (1500, 2, 1500), m="floorzone")], src="guess",
    dims="the line upstream of the model, and the ~1.5 × 1.5 m floor area asked for", note="Drawn faint: nothing is known yet.")
grp("holder", "Cu hemisphere target holder + Li film", "target", ["holder", "films", "backings", "transfer"], "lab",
    [dict(k="hemi", c=[0, 0, 0], r=11, th=0.3, m="copper")], src="spec", clash=True,
    dims="R 11 mm, 300 µm Cu; the Li film on the inside", note="Backing, beam stop and current pick-up in one.", label="Target",
    lpos=(0, -110, 0))
grp("pipe_stand", "Beam-pipe support, moved upstream", "target", ["pipe_stand"], "lab", [
    box((0, (FLOOR + 10 - 19) / 2 - 30, -760), (50, -FLOOR - 19 - 60, 50), m="profile"),
    box((0, -45, -760), (110, 30, 70), m="metal"), box((0, FLOOR + 6, -760), (300, 12, 300), m="metal")],
    src="guess", clash=True, support=True, dims="a column to the pipe 76 cm upstream of the target (guess)",
    note="On the photographed line the pipe's floor stand goes through the lower arm; it must sit ≥ 27 cm upstream "
         "(≥ ~50 cm with liquid bars). Here at 76 cm, just outside the stand's ring and base.")
grp("fastvalve", "Fast-closing valve + vacuum sensor", "target", ["fastvalve"], "lab", [
    box((0, 0, -1500), (120, 170, 90), m="metal"), cyl((0, 140, -1500), 35, 110, 1, m="dark")], src="guess", clash=True,
    dims="position and size unknown (guess)", note="The 300 µm target wall is the vacuum wall and the beam stop.")
# γ monitor: test_items.py "gmon": a 2 cm thick BaF2 with its PMT, axis horizontal, ~20 cm from the target, fixed to the
# line and not to the arms. Here on the beam axis downstream (the only place both arm positions leave free); diameter guess.
grp("gmon", "γ-yield monitor (BaF₂ + PMT)", "target", ["gmon", "gmon_daq"], "lab", [
    cyl((0, 0, 210), 25.4, 20, 2, m="crystal"), cyl((0, 0, 290), 28, 140, 2, m="dark")], src="guess", clash=True,
    dims="BaF₂ 2 cm thick (Ø 5 cm guess), 20 cm downstream on the beam axis (place guess)",
    note="Normalises every pair rate. It must stay in place when the stand rolls, so it is fixed to the floor, not to the arms.",
    anchors=dict(sig=(0, 0, 360)), label="γ monitor", lpos=(0, 150, 330))
grp("gmon_mount", "Mount for the γ monitor", "target", ["gmon_mount"], "lab", [
    cyl((0, 0, 560), 15, 400, 2, m="profile"), box((0, (FLOOR + 6) / 2 - 10, 760), (40, -FLOOR - 30, 40), m="profile"),
    box((0, FLOOR + 6, 760), (250, 12, 250), m="metal")], src="guess", clash=True, support=True,
    dims="a rod along the beam axis to a floor post 76 cm downstream (guess)")

# ------------------------------------------------------------------------------------------------- the racks
# Two racks side by side beside arm B (the DREAM rack downstream), fronts facing the stand (-x) ~50 cm from its rings, as at n_TOF where the DREAM rack stood right next to
# the stand with the FEU cables going from its front into the arms (photos of 29 June and 1 July 2026, Dylan, 7 Dec:
# planning/model3d_ref/). 1 U = 44.45 mm; a NIM bin has 12 slots of 34.4 mm and 222 mm (5 U) high modules.
U = 44.45
SLOT = 34.4


def cabinet(id, name, sec, items, cx, cz, nU, *, W=600.0, D=800.0, base=100.0, src="data", dims="", note="", label=None,
            anchors=None):
    """A 19-inch cabinet centred at (cx, cz), front facing -x; returns a function that places units in it."""
    H = base + nU * U + 40
    front = cx - D / 2
    grp(id, name, sec, items, "lab", [
        box((cx, FLOOR + H / 2, cz - W / 2 + 15), (D, H, 30), m="rackside"),
        box((cx, FLOOR + H / 2, cz + W / 2 - 15), (D, H, 30), m="rackside"),
        box((cx + D / 2 - 10, FLOOR + H / 2, cz), (20, H, W), m="rackside"),
        box((cx, FLOOR + H - 20, cz), (D, 40, W), m="rackside"),
        box((cx, FLOOR + base / 2 + 20, cz), (D, base - 40, W), m="rackside")]
        + [cyl((cx + sx * (D / 2 - 60), FLOOR + 30, cz + sz * (W / 2 - 60)), 30, 30, 2, m="dark") for sx in (-1, 1) for sz in (-1, 1)],
        src=src, clash=True, dims=dims or f"{nU} U, {W / 10:.0f} × {D / 10:.0f} × {H / 10:.0f} cm", note=note, label=label,
        anchors=dict(top=(front + 40, FLOOR + H + 40, cz), front=(front - 30, FLOOR + H * 0.65, cz),
                     back=(cx + D / 2, FLOOR + H - 100, cz), side=(cx, FLOOR + H * 0.6, cz + W / 2), **(anchors or {})))

    def unit(id, name, sec, items, u0, nu, *, src="data", dims="", note="", only=None, m="module", depth=500, panel="panel",
             cards=None, anchors=None, face=None):
        """A unit from U u0 (0 = the lowest) nu U high; cards = [(slot width in mm, material)] drawn on its front;
        face = the front panel drawn by the page (FACE in site/model3d.js: screens, knobs, connectors, its name)."""
        y = FLOOR + base + (u0 + nu / 2) * U
        sol = [box((front + depth / 2 + 5, y, cz), (depth, nu * U - 3, 482), m=m)]
        if cards:   # from the far left as seen from the front (+z lab = the viewer's left when facing +x)
            zc = cz + 225.0
            for n, (w, cm_) in enumerate(cards):
                if cm_ == "tcm":   # a bare board on its edge, no front panel
                    sol.append(box((front + 20 + 120, y, zc - w / 2), (240, nu * U - 30, 1.6), m="pcb"))
                    sol.append(box((front + 14, y + nu * U / 2 - 40, zc - w / 2), (12, 30, 14), m="dark"))
                else:
                    sol.append(box((front + 4, y, zc - w / 2), (8, nu * U - 14, w - 1.5), m=cm_, f=dict(t=cm_, n=str(n + 1))))
                zc -= w
            sol.append(box((front + 1, y, cz), (2, nu * U - 3, 482), m="ghostmetal"))
        else:
            sol.append(box((front + 2, y, cz), (4, nu * U - 3, 482), m=panel, **({"f": face} if face else {})))
        grp(id, name, sec, items, "lab", sol, src=src, dims=dims, note=note, only=only,
            anchors={k: (front - 20, y, cz + v) for k, v in (anchors or {}).items()})
        return y
    unit.front, unit.y = front, (lambda u: FLOOR + base + u * U)
    return unit


# The DREAM rack: from n_TOF photos (29 Jun, 1 Jul 2026). Bottom to top: the Delta LV (~2 U), the NIM bin with its red
# supply and fan tray below it (~2 U + 5 U), the network card (1 U) and the FEU crate (~7 U) at the very top (Dylan, 7 Dec). The
# cabinet (~60 × 80 × 100 cm on castors) is scaled from the photo using the 19-inch width; heights to +-1 U.
DX, DZ = 1650.0, 660.0
du = cabinet("dream_rack", "DREAM rack (as at n_TOF)", "dream", [], DX, DZ, 20, src="photo",
             dims="~20 U cabinet on castors, ~60 × 80 × 103 cm (scaled from the n_TOF photos)",
             note="The small mobile cabinet that held DREAM at n_TOF, next to the stand. Bottom to top: LV, NIM bin with the "
                  "N1081Bs, the network card, the FEU crate. Whose cabinet it is and whether it travels to LNL is to be asked; "
                  "it is not in the item list.", label="DREAM rack")
du("lv", "DREAM low-voltage supply", "power", ["lv", "lv_cab"], 0, 2, src="photo",
   dims="Delta Elektronika SM3545-D, 0–35 V / 45 A at 5.4 V; ~2 U in the photo", m="module", panel="lvpanel", face=dict(t="lv", n="SM 35-45"))
du("nim_psu", "NIM bin supply and fan tray", "trig", ["nimbin"], 2.5, 2, src="photo", dims="~2 U, red front (photo)", panel="nimpsu", face=dict(t="nimpsu"),
   note="The power supply and fans under the NIM bin, as in the n_TOF photo.")

FEU_U0 = 13.0   # the FEU crate at the very top of the 20 U cabinet (Dylan, 7 Dec)
du("dream_net", "DREAM network card", "dream", [], FEU_U0 - 1, 1, src="photo", dims="1 U (place from Dylan, 7 Dec; size a guess)",
   panel="netpanel", face=dict(t="net"), note="Just under the FEU crate. Not in the item list yet: is it a separate unit, or the card with the "
        "network ports inside the FEU crate (photo)?", anchors=dict(net=0))
feu_cards = [(30, "feu")] * 4 + [(30, "tcm")]
du("feu_crate", "DREAM: FEU crate with 4 FEUs and the TCM", "dream",
   ["feu", "feu_spare", "tcm", "tcm_links", "feu_crate", "busy"], FEU_U0, 7, src="photo",
   dims="~7 U crate (photo; at n_TOF it held 8 FEUs); the 4 FEUs from the left, the TCM (a bare board) next to them, "
        "the other slots empty", cards=feu_cards, depth=300,
   note="The FEU front panels carry the M1 cable connectors, so the FEU cables leave from the front of the rack, towards the "
        "arms, as in the photo. The orange card in the n_TOF photo is an FEU without its cover; the spare FEU is kept "
        "out of the crate.", anchors=dict(cab=165))

# The main rack beside it: digitizers, PC, network, HV and the rest of the NIM modules. Size and contents a guess.
RX, RZ = 1650.0, 0.0
ru = cabinet("rack", "Rack next to the stand", "trig", ["rack", "mains", "ground"], RX, RZ, 32, src="guess",
             note="With the racks within ~3 m, n_TOF's 16 ns cables reach the detectors and only network cables go to the "
                  "control room. Size and contents a guess.", label="Rack")
FRONT = ru.front
ru("ups", "UPS for the PC", "daq", ["ups"], 0, 2, dims="2 U", face=dict(t="ups"), note="Optional upgrade.")
ru("pdu", "Switched power distribution", "daq", ["pdu"], 2, 2, dims="2 × 1 U, NETIO PowerPDU class", face=dict(t="pdu", n="PDU (NETIO)"),
   note="Optional upgrade: power-cycles the N1081B servers remotely.")
ru("vme", "VME crate with the V1742 digitizer", "daq", ["vme", "dig", "dig_link"], 4, 6,
   dims="CAEN VME8004B (6 U assumed) with a 32-channel V1742", face=dict(t="vme"), note="Only for a VME digitizer; four desktop units otherwise.")
ru("pc", "DAQ PC", "dream", ["pc"], 10, 4, dims="4 U (CEA's MX17 PC; a tower on a shelf if it is not rack-mounted)", face=dict(t="pc"))
ru("switch", "Network switch", "daq", ["switch", "eth"], 14, 1, dims="1 U, ≥ 16 ports", anchors=dict(net=0), face=dict(t="switch"))
ru("shelf", "Shelf: SiPM bias, current integrator, sensor logger", "walls", ["wall_bias", "current", "sc_logger"], 15, 3,
   src="guess", dims="3 U shelf", m="shelf", face=dict(t="shelf", n="SiPM bias|Current integrator|Sensor logger"))

# NIM modules. The DREAM rack's bin holds the N1081Bs (Dylan, 7 Dec); the main rack's bin the timer, the FIFOs and, if the
# HV comes as CAEN N1470 NIM modules (4 channels, 2 slots), the HV. A bin that cannot hold its modules gets a red extra bin.


def nim_bin(cfg, unit, u0, mods, gid, title):
    slots, b, s = [], 0, 0
    for it, nm, w in mods:
        if s + w > 12:
            b, s = b + 1, 0
        slots.append((it, nm, w, b, s))
        s += w
    used = sum(m[2] for m in mods)
    bins = []
    front = unit.front
    cz = DZ if unit is du else RZ
    for i in range(b + 1):
        y = unit.y(u0 + i * 6 + 2.5)
        bins.append(box((front + 142, y, cz), (260, 5 * U + 4, 486), m="bin" if i == 0 else "binover"))
    grp(gid, title, "trig", ["nimbin"], "lab", bins, src="data", only=[cfg],
        dims=f"12 slots, 5 U; {used} slots in use{' — more than one bin holds: the red bin is the overflow' if b else ''}")
    by = {}
    for it, nm, w, bi, s in slots:
        y = unit.y(u0 + bi * 6 + 2.5)
        zc = cz - 6 * SLOT + (s + w / 2) * SLOT
        by.setdefault(it, (nm, []))[1].append(box((front + 125, y, zc), (245, 222, w * SLOT - 2), m="nim" if not it.startswith("hv") else "nimhv",
                                                  f=dict(t=nm.lower())))
    return by


def nim_parts():
    names = dict(n1081="CAEN N1081B logic units", timer="Dual timer N93B", fifo="Linear fan-in/fan-outs 428F",
                 hv_mm="HV for the Micromegas (as N1470)", hv_pmt="HV for the PMTs (as N1470)")
    secs = dict(n1081="trig", timer="trig", fifo="trig", hv_mm="power", hv_pmt="power")
    items = dict(n1081=["n1081", "n1081_spare", "lemo2", "lemo1"], timer=["timer"], fifo=["fifo", "split", "lemo_t", "term"],
                 hv_mm=["hv_mm"], hv_pmt=["hv_pmt"])
    for cfg in CFGS:
        nhv = (math.ceil(QTY["hv_mm"][cfg] / 4), math.ceil(QTY["hv_pmt"][cfg] / 4))
        by = nim_bin(cfg, du, 4.5, [("n1081", "N1081B", 2)] * QTY["n1081"][cfg], f"nimbin_d_{cfg}", "NIM bin of the DREAM rack (N1081Bs)")
        by2 = nim_bin(cfg, ru, 19, [("timer", "N93B", 1)] * QTY["timer"][cfg] + [("fifo", "428F", 1)] * QTY["fifo"][cfg]
                      + [("hv_mm", "N1470", 2)] * nhv[0] + [("hv_pmt", "N1470", 2)] * nhv[1], f"nimbin_r_{cfg}",
                      "NIM bin of the main rack (timer, FIFOs, HV)")
        GROUPS[-1]["note"] = (f"{QTY['timer'][cfg]} N93B, {QTY['fifo'][cfg]} 428F FIFOs and, if the HV comes as NIM modules, "
                              f"{nhv[0]} + {nhv[1]} N1470 (4 channels, 2 slots each). The item list counts "
                              f"{QTY['nimbin'][cfg]} bins in all (one per rack); the HV may come as a CAEN mainframe instead. The DREAM rack's bin "
                              f"has {12 - 2 * QTY['n1081'][cfg]} free slots.")
        for it, (nm, sol) in {**by, **by2}.items():
            grp(f"nim_{it}_{cfg}", names[it], secs[it], items[it], "lab", sol, src="data", only=[cfg],
                dims=f"{len(sol)} × {nm}, NIM, 222 mm high",
                note="The HV channels may come as a CAEN mainframe instead (LNL pool, to ask)." if it.startswith("hv") else "")


nim_parts()

# ------------------------------------------------------------------------------------------------- the gas
# 50 L cylinders: Ø 230 mm, ~1.6 m with the valve (standard size; test_items.py gas_run, 2 bottles). The panel, the
# bottle stand and their place are guesses, on the side of arm A, away from the rack.
GX, GZ = -1700.0, -1700.0
nbot = {c: QTY["gas_run"][c] for c in CFGS}
for n in sorted(set(nbot.values())):
    sol = []
    for i in range(n):
        zc = GZ - 350 + i * 260
        sol += [cyl((GX - 150, FLOOR + 740, zc), 115, 1480, 1, m="bottle", f=dict(t="bottle")), cyl((GX - 150, FLOOR + 1530, zc), 30, 100, 1, m="metal")]
    grp(f"bottles_{n}", "Premix bottles, Ar/CO₂/iC₄H₁₀ 93/5/2", "gas", ["gas_run"], "lab", sol, src="data",
        only=[c for c in CFGS if nbot[c] == n], clash=True,
        dims=f"{n} × 50 L at 107.5 bar (5.5 m³ each), Ø 23 cm × 1.6 m with the valve",
        note="One in use and one on the change-over side. Non-flammable.", anchors=dict(out=(GX - 150, FLOOR + 1580, GZ - 350)),
        label="Gas")
grp("gas_site", "Bottle stand, restraint and exhaust point", "gas", ["gas_site"], "lab", [
    box((GX - 300, FLOOR + 800, GZ - 220), (30, 1600, 900), m="profile"),
    box((GX - 150, FLOOR + 1200, GZ - 220), (330, 30, 880), m="chain"), box((GX - 150, FLOOR + 600, GZ - 220), (330, 30, 880), m="chain"),
    cyl((GX - 300, FLOOR + 2300, -1900), 60, 300, 0, m="metal")], src="guess", clash=True,
    dims="chain bracket for 2–3 bottles; a vent to the hall extraction (place guess)",
    anchors=dict(vent=(GX - 150, FLOOR + 2300, -1900)))
PX, PZ = GX + 60, -900.0     # the panel, facing +x (the stand)
panel = [box((PX, FLOOR + 1300, PZ), (20, 900, 700), m="panelboard", f=dict(t="gaspanel", side="+x")),
         box((PX, FLOOR + 425, PZ - 300), (40, 850, 40), m="profile"), box((PX, FLOOR + 425, PZ + 300), (40, 850, 40), m="profile")]
grp("gas_panel", "Gas panel", "gas", ["gas_bypass", "gas_valves", "gas_fit", "gas_leak"], "lab", panel, src="guess", clash=True,
    dims="~70 × 90 cm board on legs (guess)", note="Bottles → regulators → dryer → mass-flow controller → one rotameter per chamber → chambers → bubbler → vent.",
    anchors=dict(inA=(PX + 15, FLOOR + 1000, PZ - 200), inB=(PX + 15, FLOOR + 1000, PZ - 120),
                 outA=(PX + 15, FLOOR + 900, PZ + 150), outB=(PX + 15, FLOOR + 900, PZ + 230), hp=(PX + 15, FLOOR + 1650, PZ - 250),
                 ex=(PX + 15, FLOOR + 1700, PZ + 200)))


def onpanel(id, name, items, sol, dims, note="", src="data"):
    grp(id, name, "gas" if not id.startswith("sc") else "slow", items, "lab", sol, src=src, dims=dims, note=note)


onpanel("gas_reg", "Two-stage regulators (change-over pair)", ["gas_reg", "gas_gauge"],
        [cyl((PX + 50, FLOOR + 1620, PZ + dz), 32, 70, 0, m="metal") for dz in (-250, -130)]
        + [cyl((PX + 30, FLOOR + 1690, PZ + dz), 28, 25, 0, m="gauge") for dz in (-250, -130)],
        "two regulators with their gauges", note="Inlet W21.8 × 1/14″ LH (DIN 477 No. 1), as on the CERN-store bottle.")
onpanel("gas_dryer", "Molecular-sieve dryer, 3A", ["gas_dryer"], [cyl((PX + 45, FLOOR + 1420, PZ - 10), 35, 280, 1, m="metal")],
        "a cartridge ~Ø 7 × 28 cm (guess)", src="guess")
onpanel("gas_mfc", "Mass-flow controller", ["gas_mfc", "sc_flow"], [box((PX + 50, FLOOR + 1480, PZ + 170), (70, 120, 110), m="module")],
        "0–200 mL/min, ~11 × 12 cm (red-y class)")
onpanel("gas_rota", "Needle valves and rotameters", ["gas_rota"],
        [cyl((PX + 35, FLOOR + 1180, PZ - 220 + 90 * i), 14, 200, 1, m="glass") for i in range(3)], "3 × 0–10 L/h, 20 cm tubes")
onpanel("gas_bubbler", "Bubblers (inlet relief, exhaust oil)", ["gas_bubbler"],
        [cyl((PX + 55, FLOOR + 1000, PZ + 160 + 90 * i), 40, 200, 1, m="glass") for i in range(2)], "2 × Ø 8 × 20 cm (guess)", src="guess")
onpanel("sc_cells", "Gas cells: water and pressure", ["sc_cells", "sc_o2", "sc_ref"],
        [box((PX + 40, FLOOR + 1060, PZ - 230), (50, 50, 70), m="sensor"), box((PX + 40, FLOOR + 1060, PZ - 130), (50, 50, 70), m="sensor")],
        "SHT85 + BMP585 in a ¼″ stainless cell; inlet cell and O₂ cell on the panel, one more on each chamber outlet")
grp("sc_hall", "Hall temperature, humidity and pressure", "slow", ["sc_hall"], "lab",
    [box((RX - 100, FLOOR + 100 + 32 * U + 70, RZ + 150), (80, 60, 80), m="sensor")], src="guess", dims="a small sensor box on the rack (place guess)")
grp("sc_pt100", "Chamber temperature (PT100)", "slow", ["sc_pt100"], "arm",
    [box((R0 + 46, 0, -238), (14, 40, 14), m="sensor")], src="guess", layer=0, dims="one probe on each chamber's frame")

# The trays: a retention tray under each arm (test_items.py trays). In the beam position the arms are side by side, so
# the tray sits on the floor under each; in the cosmic position the lower arm drips straight onto the target.
grp("trays", "Retention trays under the arms", "calo", ["trays", "spill"], "lab",
    [box((sx * 650, FLOOR + 40, 0), (600, 80, 1000), m="tray") for sx in (-1, 1)], src="guess", only=LIQ, clash=True,
    dims="2 × ~60 × 100 × 8 cm, 24 L each (guess)", note="A leak would drip onto the target, the lower arm and the electronics.")

# ------------------------------------------------------------------------------------------------- scale
grp("person", "A person, 1.75 m", "log", [], "lab", [dict(k="person", c=[-900, FLOOR, 1500], h=1750)], src="data",
    dims="for scale", note="Standing 1.5 m downstream of the target.")

# ------------------------------------------------------------------------------------------------- cables and gas lines
# A route goes from a lab point or an anchor to another, through lab way-points; the page redraws it when the stand
# rolls. Radius from the number of cables (LEMO 00 ~3 mm, SHV ~5 mm, the FEU cables flat, ~10 mm per pair, guess).


def route(id, name, sec, items, a, b, via, rad, *, m="cable", only=None, note="", dims=""):
    ROUTES.append(dict(id=id, name=name, sec=sec, items=items, a=a, b=b, via=via, rad=rad, m=m, only=only, note=note, dims=dims))


ct = ITEMS["cable_totals"]
lemo16 = {c: next((x["used"] for x in ct[c] if x.get("item") == "lemo16"), 0) for c in CFGS}
TRAY_Y = 450.0    # cables leave the rack top and hang from a cable tray above the stand (guess)
for arm in ("A", "B"):
    route(f"lemo_{arm}", f"LEMO 16 ns cables to arm {arm}", "cab", ["lemo16", "lemo5", "bnc_lemo", "mcx"],
          ("lab", "rack", "top"), ("arm", arm, "walls", "sig_dn"), [(1100, TRAY_Y, 0), (0, TRAY_Y + 150, 520)], 9,
          dims="half of the detector-to-rack LEMO cables (3.2 m each)",
          note="Every cable length assumes the rack within ~3 m of the stand. The arms roll, so the bundle needs slack.")
    route(f"shv_{arm}", f"SHV cables to arm {arm}", "power", ["shv_mm", "shv_pmt", "wall_bias_cab"],
          ("lab", "rack", "front"), ("arm", arm, "mm", "hv"), [(1100, TRAY_Y - 100, -100), (0, TRAY_Y + 100, 480)], 6)
    route(f"feu_{arm}", f"FEU ↔ M1 cables, arm {arm}", "dream", ["feu_cab"],
          ("lab", "feu_crate", "cab"), ("arm", arm, "m1", "out_t"),
          [(900, -400, 300)] if arm == "B" else [(900, -750, 300), (0, -820, 150)], 8,
          note="From the FEU front panels in the DREAM rack to the M1 cards, as at n_TOF (blue flat cables in the photo).")
    route(f"gasin_{arm}", f"Gas supply to chamber {arm}", "gas", ["gas_tube", "gas_valves"],
          ("lab", "gas_panel", f"in{arm}"), ("arm", arm, "mm", "gas_in"), [(-1100, -300, -900), (0, -900, -560)], 4, m="gas")
    route(f"gasout_{arm}", f"Gas return from chamber {arm}", "gas", ["gas_tube", "sc_cells"],
          ("lab", "gas_panel", f"out{arm}"), ("arm", arm, "mm", "gas_out"), [(-1100, -400, -700), (0, -950, 600)], 4, m="gasret")
route("gas_hp", "Bottle to regulator", "gas", ["gas_cu"], ("lab", None, (GX - 150, FLOOR + 1580, GZ - 350)),
      ("lab", "gas_panel", "hp"), [(GX - 60, FLOOR + 1700, GZ)], 4, m="copper")
route("gas_ex", "Exhaust to the vent", "gas", ["gas_cu", "gas_site"], ("lab", "gas_panel", "ex"), ("lab", "gas_site", "vent"),
      [(PX + 20, FLOOR + 2100, PZ + 300)], 4, m="copper")
route("dream_net", "DREAM network to the switch", "dream", ["tcm_links", "eth"], ("lab", "dream_net", "net"),
      ("lab", "switch", "net"), [(1200, -560, 330)], 5, m="net")
route("trig_xrack", "LEMO between the two racks (trigger)", "cab", ["lemo5", "lemo2"], ("lab", None, (1250, -800, 460)),
      ("lab", None, (1250, -300, 200)), [(1190, -560, 330)], 7,
      note="With the N1081Bs in the DREAM rack and the FIFOs, timer and digitizer in the other, the trigger inputs and "
           "outputs cross between the racks: the racks should stand side by side.")
route("net", "Network to the control room", "daq", ["eth", "dig_link"], ("lab", "rack", "back"), ("lab", None, (2800, FLOOR + 2400, -1500)),
      [(2300, FLOOR + 2000, -300)], 5, m="net")


def coverage() -> dict:
    """Items drawn in the model, per set-up, and those that are not (cables in boxes, consumables, bench, travel...)."""
    drawn = set()
    for g in GROUPS + ROUTES:
        its = g["items"]
        for v in (its.values() if isinstance(its, dict) else [its]):
            drawn.update(v)
    out = {}
    for c in CFGS:
        act = [it["id"] for it in ITEMS["items"] if it["per"].get(c)]
        out[c] = dict(drawn=[i for i in act if i in drawn], missing=[i for i in act if i not in drawn])
    return out


def main() -> None:
    ids = {it["id"] for it in ITEMS["items"]}
    for g in GROUPS + ROUTES:
        its = g["items"]
        for v in (its.values() if isinstance(its, dict) else [its]):
            bad = [i for i in v if i not in ids]
            assert not bad, f"{g['id']}: unknown items {bad}"
    cov = coverage()
    d = dict(frame="lab: x right looking downstream, y up, z along the beam; mm; origin at the target", beam_h=BEAM_H,
             groups=GROUPS, routes=ROUTES, coverage=cov,
             sources=dict(geant="Geant4 as-built geometry (MX17_Geant) or the Geant4 beam-line model",
                          spec="a number in the item list or the liquid plan", data="a standard size or a datasheet",
                          guess="no number yet: a place-holder"))
    (OUT / "model3d.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    for c in CFGS:
        print(f"{c}: {len(cov[c]['drawn'])} items drawn, {len(cov[c]['missing'])} not drawn: {', '.join(cov[c]['missing'])}")
    print(f"{len(GROUPS)} groups, {len(ROUTES)} routes -> out/model3d.json")


if __name__ == "__main__":
    main()
