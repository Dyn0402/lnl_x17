"""The 3D model of the two-arm test at LNL: every physical part, its size, where the size comes from, and its items.

    python3 planning/model3d.py     # needs planning/out/test_items.json (test_items.py); writes planning/out/model3d.json

The page (site/model3d.js, the "3D model" tab of lnl-test-items.html) draws what this file lists. Nothing here is a CAD
design: it is a mock-up to see how the parts fit together, how big the arms are with their PMTs, where the rack and the
gas go, and what touches what in the beam position (arms left and right) and in the cosmic position (arms above and below
the target). The stand is the n_TOF arm frame on its side, on two trestles (mechanics/STAND_REUSE.md): the arms are
remounted from the side slots to the top and bottom slots, so the page turns them by 90 degrees about the beam while the
frame stays.

Frames (mm). Lab: origin at the target, x to the right when looking downstream, y up, z along the beam (downstream).
The floor is at y = -BEAM_H. Arm parts are given once in the arm frame (r, t, z): r = distance from the beam axis along
the arm's outward normal, t = the tangential direction, z = along the beam. The page places arm B on +x and arm A on -x
(the Detector view: A left, B right, beam into the page), and turns both by 90 degrees about the beam for the cosmics.

Each group has `src`, the origin of its dimensions:
  geant  MX17_Geant shared/MX17ModuleGeometry.hh AsBuiltSpec, or the sim2arm Geant4 beam-line model;
  spec   a number written in planning/test_items.py (the item's spec) or liquid/LIQUID_PLAN.md;
  data   a standard size or a maker's datasheet (19-inch racks, NIM, 50 L cylinders, PMT classes);
  guess  nobody has the number yet: a place-holder of plausible size and position, to be replaced.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "mechanics"))
import ntof_frame as NF  # noqa: E402  (the n_TOF frame's size, shared with mechanics/stand_reuse.py)
OUT = HERE / "out"
ITEMS = json.loads((OUT / "test_items.json").read_text(encoding="utf-8"))
QTY = {it["id"]: {c: (p or {}).get("qty", 0) or 0 for c, p in it["per"].items()} for it in ITEMS["items"]}
CFGS = [c["id"] for c in ITEMS["configs"]]
LIQ = [c for c in CFGS if c.startswith("liq")]

BEAM_H = 1200.0  # beam height above the floor: test_items.py "line" spec "~1.2 m" (ask)
FLOOR = -BEAM_H

GROUPS: list[dict] = []
ROUTES: list[dict] = []


# The systems of the "Show only" buttons of the page: a part belongs to one or more. By default from its section.
SYSTEMS = [("det", "Detectors"), ("stand", "Stand"), ("beam", "Target and beam line"), ("racks", "Racks"), ("gas", "Gas"),
           ("daq", "DAQ desk")]
SYS_OF_SEC = dict(mm="det", walls="det", calo="det", mech="stand", target="beam", trig="racks", dream="racks", daq="racks",
                  power="racks", cab="racks", gas="gas", slow="gas", log="scale")


def grp(id, name, sec, items, frame, solids, *, src, dims="", note="", only=None, layer=0, clash=False, support=False,
        anchors=None, label=None, lpos=None, sys=None):
    """One clickable part.

    items    item ids of test_items.py; for an arm part a dict {"A": [...], "B": [...]} when the arms differ
    frame    "arm" (drawn on both arms, moves with them between the positions), "roll" (moves with the arms, drawn once;
             unused since the n_TOF frame replaced the rolling stand) or "lab" (fixed)
    solids   shapes (box, frame, cyl, tube, hemi, wedge) in that frame
    only     set-up ids that have this part (None: all)
    layer    explode index of an arm part (0 = the chamber, outwards)
    clash    take part in the clearance check
    support  a support: the check reports its distance from the target (test_items.py "stand": every support >= 27 cm)
    anchors  named points (frame coordinates) where cables and gas lines end
    sys      the systems it is shown with (SYSTEMS); default from the section
    """
    sys = [sys] if isinstance(sys, str) else (sys or [SYS_OF_SEC[sec]])
    GROUPS.append(dict(id=id, name=name, sec=sec, items=items, frame=frame, solids=solids, src=src, dims=dims, note=note,
                       only=only, layer=layer, clash=clash, support=support, anchors=anchors or {}, label=label, lpos=lpos,
                       sys=sys))


def box(c, s, **k):            # centre, size; arm frame: (r, t, z), lab: (x, y, z); optional rot=[rx, ry, rz] (degrees, lab axes)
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

# The gas fittings on each chamber (slow_control/GAS_PANEL.md §6.3 and §7): on the inlet an on/off valve and a filter (the
# filter on the inlet side, where its pressure drop does no harm); on the outlet a gas sensor sits directly on the chamber,
# before the outlet filter and valve, so it reads the chamber's own pressure even if the filter clogs, and with both valves
# shut it measures the chamber's pressure decay. In series (7 Dec) the sensor on A's outlet is sensor 2 (between the
# chambers) and the one on B's outlet sensor 3 (the end). Drawn on the -t edge (the M1 cards are on +t); place a guess.
GIN, GOUT = (R0 + 20, -235, -200), (R0 + 20, -235, 200)
grp("gas_chin", "Chamber gas inlet: on/off valve and filter", "gas", ["gas_valves", "gas_fit"], "arm", [
    cyl((R0 + 20, -245, -200), 3.2, 20, 1, m="steel"), box((R0 + 20, -262, -200), (26, 26, 26), m="brass"),
    box((R0 + 20 - 24, -262, -200), (30, 8, 10), m="redlever"), cyl((R0 + 20, -300, -200), 11, 46, 1, m="steel"),
    cyl((R0 + 20, -332, -200), 3.2, 18, 1, m="steel")], src="guess", layer=0, clash=True, sys=["gas", "det"],
    dims="a ¼″ valve and an inline filter on the chamber's inlet", note="As at n_TOF, where each chamber had a valve and a filter on "
    "its inlet and its outlet. Who owns them and which fitting is on the chamber (6 mm or ¼″) is still to find.",
    anchors=dict(end=(R0 + 20, -342, -200)))
grp("gas_chout", "Chamber gas outlet: gas sensor, filter and valve", "gas", ["sc_cells", "gas_valves"], "arm", [
    cyl((R0 + 20, -242, 200), 3.2, 14, 1, m="steel"), box((R0 + 20, -272, 200), (40, 46, 56), m="sensor"),
    cyl((R0 + 20, -320, 200), 11, 46, 1, m="steel"), box((R0 + 20, -356, 200), (26, 26, 26), m="brass"),
    box((R0 + 20 - 24, -356, 200), (30, 8, 10), m="redlever"), cyl((R0 + 20, -378, 200), 3.2, 18, 1, m="steel")],
    src="guess", layer=0, clash=True, sys=["gas", "det"],
    dims="our gas sensor module on the outlet (water, pressure, temperature, flow), then the filter and the valve",
    note="On A this is sensor 2, between the chambers; on B sensor 3, the end of the chain. Each reads the water its chamber adds "
         "(against the sensor before it), the chamber's pressure and the flow, so a leak between two sensors shows. Nothing may "
         "stand between the chamber and the sensor, or it no longer reads the chamber's pressure (GAS_PANEL.md §6.3).",
    anchors=dict(end=(R0 + 20, -388, 200)))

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
grp("mm_brackets", "Black brackets, chamber to wall", "mech", ["stand"], "arm", br, src="photo", layer=0, sys=["det", "stand"],
    dims="~13 cm across the bars, filling the 6.4 cm between the chamber's support plate and the wall (photo); 2 per edge (guess)",
    note="As at n_TOF: black brackets at the two edges of the wall, across the bars, hold the chamber. Their outer edges "
         "mark the width of the wall's enclosure.")

# ------------------------------------------------------------------------------------------------- the liquid bars
# liquid/LIQUID_PLAN.md and test_items.py "bars": 55 x 55 x 8 cm of liquid per arm right behind the wall, in 2 bars
# (2" PMTs) or 3 bars (3" PMTs) of clear cast PMMA, 10 mm walls (LIQUID_PLAN; 3 mm is recommended by the Geant4 study,
# HANDOFF next step 3), a PMT at each end. The long side runs across the arm (t).
# With the n_TOF frame as the stand (mechanics/STAND_REUSE.md section 3) the PMTs run past the frame's corner posts, so the
# liquid starts where its PMTs pass outside the posts (ntof_frame.liquid_start) and its face grows to cover the same
# angle as 55 cm at 37.4 cm (ntof_frame.liquid_face). Both follow the frame's size, an ESTIMATE until it is measured.
LD, AC = 80.0, 10.0
PMT = {2: dict(r=26.0, rb=29.0, Lg=95.0, Lb=110.0), 3: dict(r=38.5, rb=41.0, Lg=120.0, Lb=130.0)}  # glass, base radii and lengths
LIQ_GEO = {}


def pmt_solids(t_face, rc, zc, inch, sign, along=1):
    """A PMT with its base along the arm t axis, glass window on the face at t_face, pointing outwards (sign)."""
    p = PMT[inch]
    out = [cyl((rc, t_face + sign * p["Lg"] / 2, zc), p["r"], p["Lg"], along, m="glass"),
           cyl((rc, t_face + sign * (p["Lg"] + p["Lb"] / 2), zc), p["rb"], p["Lb"], along, m="dark")]
    return out


for cfg, nb, inch in (("liq2", 2, 2), ("liq3", 3, 3)):
    p = PMT[inch]
    r0 = NF.liquid_start(LD, p["rb"])
    LW = NF.liquid_face(r0)
    zin = LW / nb                          # inside length along the beam of one bar
    zo = zin + 2 * AC
    zs = [(-(nb - 1) / 2 + i) * zo for i in range(nb)]
    rc = r0 + LD / 2
    sol, pm = [], []
    for zc in zs:
        sol.append(box((rc, 0, zc), (LD + 2 * AC, LW + 2 * AC, zo), m="acrylic"))
        sol.append(box((rc, 0, zc), (LD, LW, zin - 2), m="liquid"))
        for sg in (-1, 1):
            pm += pmt_solids(sg * (LW / 2 + AC), rc, zc, inch, sg)
    span = nb * zo
    litres = LD * LW * LW / 1e6
    tend = LW / 2 + AC + p["Lg"] + p["Lb"]
    rback = rc + LD / 2 + AC
    LIQ_GEO[cfg] = dict(r0=r0, LW=LW, rc=rc, tend=tend, rback=rback, span=span, litres=litres)
    moved = (f"It starts at {r0 / 10:.1f} cm instead of 37.4 cm, so that its PMTs pass outside the n_TOF frame's corner posts, "
             f"and its face is {LW / 10:.1f} cm instead of 55 cm to cover the same angle (mechanics/STAND_REUSE.md §3; "
             f"{'measured frame' if NF.MEASURED else 'frame size ESTIMATED from photos'}).") if r0 > NF.LIQ_R0_PLAN else ""
    grp(f"bars_{cfg}", "Liquid calorimeter: acrylic bars", "calo", ["bars", "liquid", "fluor", "wrap", "grease"], "arm", sol,
        src="spec", layer=2, clash=True, only=[cfg],
        dims=f"{nb} bars per arm, inside {zin / 10:.1f} × {LW / 10:.1f} × 8 cm each; {LW / 10:.1f} × {LW / 10:.1f} × 8 cm = "
             f"{litres:.1f} L of liquid per arm; 10 mm acrylic",
        note="Clear walls keep the light by total internal reflection. The long side runs across the arm, a PMT at each end "
             "(liquid/LIQUID_PLAN.md §5). " + moved,
        anchors=dict(fill=(rc + LD / 2 + AC, 0, -span / 2 + 40)))
    grp(f"pmts_{cfg}", f"{inch}″ PMTs with bases", "calo", ["pmt2" if inch == 2 else "pmt3", "hv_pmt"], "arm", pm,
        src="data", layer=2, clash=True, only=[cfg],
        dims=f"{2 * nb} per arm, Ø {2 * p['rb']:.0f} mm, {p['Lg'] + p['Lb']:.0f} mm long with the base (typical {inch}″ class)",
        note=f"The PMTs stick out {(p['Lg'] + p['Lb']) / 10:.0f} cm at both ends: with them an arm is {2 * tend / 10:.0f} cm wide. "
             f"They pass {NF.MARGIN:.0f} mm outside the frame's corner posts, so each is sealed against light at its own window "
             "(black sleeve or tape) instead of inside the housing.",
        anchors=dict(sig_l=(rc, -tend, 0), sig_r=(rc, tend, 0)))
    hz = span + 40
    grp(f"housing_{cfg}", "Light-tight housing", "calo", ["housing"], "arm",
        [box((rc, 0, 0), (LD + 2 * AC + 30, LW + 2 * AC + 30, hz), m="housing")],
        src="guess", layer=2, clash=True, only=[cfg],
        dims=f"one box per arm around the bars, ~{(LD + 2 * AC + 30) / 10:.0f} × {(LW + 2 * AC + 30) / 10:.0f} × {hz / 10:.0f} cm (guess)",
        note="Around the bars only: a box that also enclosed the PMTs would hit the frame's corner posts. The PMTs are held by the "
             "holder behind (the next part), so that no PMT hangs on a glued acrylic joint.")
    # holder (mechanics/stand_reuse.py liquid_holder): 30 x 30 profile, two rails along the beam behind the housing at the
    # PMT positions, two cross bars at the frame's end squares spanning the face, four stand-offs to the corner posts
    HP = 30.0
    r_rail = rback + 15 + HP / 2
    zc_bar = NF.HOLDER_Z          # between the trestles: at the ends of the posts the trestles carry the frame (cosmic position)
    hold = [box((r_rail, sg * (tend - 80), 0), (HP, HP, 2 * zc_bar + HP), m="profile") for sg in (-1, 1)]
    hold += [box((r_rail, 0, sz * zc_bar), (HP, NF.CUBE_S + 2 * HP, HP), m="profile") for sz in (-1, 1)]
    Ls = r_rail - HP / 2 - NF.CUBE_S / 2
    hold += [box((NF.CUBE_S / 2 + Ls / 2, sg * (NF.CUBE_S / 2 - NF.CUBE_P / 2), sz * zc_bar), (Ls, HP, HP), m="profile")
             for sg in (-1, 1) for sz in (-1, 1)]
    grp(f"stand_hold_{cfg}", "Holder for the liquid (30 × 30 profile)", "mech", ["frames"], "arm", hold,
        src="guess", layer=2, only=[cfg], support=True, sys="stand",
        dims=f"2 rails along the beam {r_rail / 10:.0f} cm from the beam, 2 cross bars at ±{zc_bar / 10:.0f} cm along the beam, "
             "4 stand-offs to the corner posts; 30 × 30 Bosch profile as the n_TOF liquid-cell holders (mechanics/stand_reuse.py)",
        note="Bolted to the outside of the n_TOF frame's face; it moves with the arm between the side and the top/bottom slots. "
             "Each arm then weighs 40–45 kg, about 2.5 times the n_TOF arm (test_items.py frames).")

# test_items.py "plast": 2 per arm, 20 x 30 x 2 cm PVT with light guides; Geant4 (sim2arm events3d.py): r 414-434 mm,
# 197 mm across, 300 mm along the beam, 3 mm gap; the PMT at the outer end (Detector view). With the n_TOF frame as the
# stand their PMTs also run past the corner posts: the plastics move out until the PMTs pass outside (ntof_frame).
P0 = max(414.0, NF.start_outside_posts(10.0, 29.0))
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

# ------------------------------------------------------------------------------------------------- the stand
# The n_TOF arm frame on its side, on two new trestles (Dylan, 7 Dec 2026; mechanics/STAND_REUSE.md, mechanics/stand_reuse.py).
# The frame is an aluminium profile box with four arm slots around the beam; its size is in mechanics/ntof_frame.py,
# ESTIMATED from the photos of 2-22 Jul 2026 until its CAD arrives. It stays fixed: the arms are remounted from the side
# slots (beam days) to the top and bottom slots (cosmic nights).
S, P, L = NF.CUBE_S, NF.CUBE_P, NF.CUBE_L
h = S / 2 - P / 2
cube = [box((sx * h, sy * h, 0), (P, P, L), m="profile") for sx in (-1, 1) for sy in (-1, 1)]
for sz in (-1, 1):
    z = sz * (L / 2 - P / 2)
    cube += [box((0, sy * h, z), (S - 2 * P, P, P), m="profile") for sy in (-1, 1)]
    cube += [box((sx * h, 0, z), (P, S - 2 * P, P), m="profile") for sx in (-1, 1)]
grp("stand_frame", "n_TOF arm frame, on its side", "mech", ["stand"], "lab", cube, src="photo" if not NF.MEASURED else "spec",
    clash=True, support=True,
    dims=f"{S / 10:.0f} × {S / 10:.0f} × {L / 10:.0f} cm, {P:.0f} mm profile "
         f"({'measured' if NF.MEASURED else 'ESTIMATED from photos, 78–86 cm; CAD asked from Pierfrancesco'})",
    note="The frame that held the four arms around the vertical n_TOF beam. On its side the beam is horizontal and its four "
         "slots are left, right, above and below the target. The arms sit in the side slots for the beam days and are "
         "remounted in the top and bottom slots for the cosmic nights. The black brackets hold each chamber and wall in "
         "its slot, as at n_TOF.", label="n_TOF frame", lpos=(0, S / 2 + 120, -L / 2))
BP, BW = NF.BASE_P, NF.BASE_W
y_top, y_floor = -S / 2 - BP / 2, FLOOR + 40 + BP / 2
zt, Lleg, ym = L / 2 - P / 2, (-S / 2 - BP) - (FLOOR + 40 + BP), ((-S / 2 - BP / 2) + (FLOOR + 40 + BP / 2)) / 2
base = []
for sz in (-1, 1):
    base += [box((0, y_top, sz * zt), (BW, BP, BP), m="profile"), box((0, y_floor, sz * zt), (BW, BP, BP), m="profile")]
    for sx in (-1, 1):
        base.append(box((sx * (BW / 2 - BP / 2), ym, sz * zt), (BP, Lleg, BP), m="profile"))
        lb, ang = math.hypot(Lleg, BW / 2 - 2 * BP), math.degrees(math.atan2(BW / 2 - 2 * BP, Lleg))
        base.append(box((sx * (BW / 4 - BP / 2), ym, sz * zt), (BP, lb, BP), m="profile", rot=[0, 0, sx * ang]))
        base.append(box((sx * (BW / 2 - BP / 2), FLOOR + 20, sz * zt), (60, 40, 60), m="dark"))
Lf = 2 * zt - BP
for sx in (-1, 1):
    base.append(box((sx * (BW / 2 - BP / 2), y_floor, 0), (BP, BP, Lf), m="profile"))
    base.append(box((sx * (BW / 2 - BP / 2), ym, 0), (BP, math.hypot(Lleg, Lf), BP), m="profile",
                    rot=[math.degrees(math.atan2(Lf, Lleg)), 0, 0]))
grp("stand_base", "Two trestles under the frame", "mech", ["stand", "survey"], "lab", base, src="guess", clash=True, support=True,
    dims=f"two A-frames of {BP:.0f} × {BP:.0f} profile, {BW / 10:.0f} cm wide, under the frame's end squares; floor rails and a "
         f"diagonal on each side; levelling feet; beam at {BEAM_H / 1000:.1f} m",
    note="New, ~€1.3k with the fixings (mechanics/STAND_REUSE.md §4). The space under the frame stays open: in the cosmic "
         "position the bottom arm hangs below the frame, between the trestles. A full rectangular base clashed with it.",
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
         "(≥ ~50 cm with liquid bars). Here at 76 cm, upstream of the frame and its trestles.")
grp("fastvalve", "Fast-closing valve + vacuum sensor", "target", ["fastvalve"], "lab", [
    box((0, 0, -1500), (120, 170, 90), m="metal"), cyl((0, 140, -1500), 35, 110, 1, m="dark")], src="guess", clash=True,
    dims="position and size unknown (guess)", note="The 300 µm target wall is the vacuum wall and the beam stop.")
# γ monitor: test_items.py "gmon": a 2 cm thick BaF2 with its PMT, axis horizontal, ~20 cm from the target, fixed to the
# line and not to the arms. Here on the beam axis downstream (the only place both arm positions leave free); diameter guess.
grp("gmon", "γ-yield monitor (BaF₂ + PMT)", "target", ["gmon", "gmon_daq"], "lab", [
    cyl((0, 0, 210), 25.4, 20, 2, m="crystal"), cyl((0, 0, 290), 28, 140, 2, m="dark")], src="guess", clash=True,
    dims="BaF₂ 2 cm thick (Ø 5 cm guess), 20 cm downstream on the beam axis (place guess)",
    note="Normalises every pair rate. It must stay in place when the arms are moved, so it is fixed to the floor, not to the arms.",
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
        src=src, clash=True, dims=dims or f"{nU} U, {W / 10:.0f} × {D / 10:.0f} × {H / 10:.0f} cm", note=note, label=label, sys="racks",
        anchors=dict(top=(front + 40, FLOOR + H + 40, cz), front=(front - 30, FLOOR + H * 0.65, cz),
                     back=(cx + D / 2, FLOOR + H - 100, cz), side=(cx, FLOOR + H * 0.6, cz + W / 2), **(anchors or {})))

    def unit(id, name, sec, items, u0, nu, *, src="data", dims="", note="", only=None, m="module", depth=500, panel="panel",
             cards=None, anchors=None, face=None, sys=None):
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
        grp(id, name, sec, items, "lab", sol, src=src, dims=dims, note=note, only=only, sys=sys or "racks",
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

# The main rack beside it: digitizers, network, HV and the rest of the NIM modules. Size and contents a guess. The DAQ PC is
# not in it: it sits on its own desk a few metres away (DAQ desk below), as at n_TOF (Dylan, 7 Dec).
RX, RZ = 1650.0, 0.0
ru = cabinet("rack", "Rack next to the stand", "trig", ["rack", "mains", "ground"], RX, RZ, 32, src="guess",
             note="With the racks within ~3 m, n_TOF's 16 ns cables reach the detectors, and only a network cable and the "
                  "digitizer's optical link go to the DAQ desk. Size and contents a guess.", label="Rack")
FRONT = ru.front
ru("ups", "UPS for the PC", "daq", ["ups"], 0, 2, dims="2 U", face=dict(t="ups"), note="Optional upgrade.")
ru("pdu", "Switched power distribution", "daq", ["pdu"], 2, 2, dims="2 × 1 U, NETIO PowerPDU class", face=dict(t="pdu", n="PDU (NETIO)"),
   note="Optional upgrade: power-cycles the N1081B servers remotely.")
ru("vme", "VME crate with the V1742 digitizer", "daq", ["vme", "dig", "dig_link"], 4, 6,
   dims="CAEN VME8004B (6 U assumed) with a 32-channel V1742", face=dict(t="vme"), note="Only for a VME digitizer; four desktop units otherwise.",
   anchors=dict(fibre=-150))
ru("switch", "Network switch", "daq", ["switch", "eth"], 14, 1, dims="1 U, ≥ 16 ports", anchors=dict(net=0), face=dict(t="switch"),
   sys=["racks", "daq"], note="Every network device of the set-up plugs in here; one cable goes on to the DAQ PC on its desk.")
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
# The gas system of the test (Dylan, 7 Dec 2026; test_items.py section 9): bottle - regulator on the bottle (LNL) - 6 mm
# low-permeation tube - analog flow controller (CEA) - gas sensor 1 - relief bubbler on a tee - chamber A - gas sensor 2 (on A's outlet) - chamber B -
# gas sensor 3 (on B's outlet) - oil bubbler (CEA) - exhaust. The flow controller, sensor 1 and the bubbler are free-standing,
# so they stand on a table next to the bottles. 50 L cylinders: Ø 230 mm, ~1.6 m with the valve (standard size;
# test_items.py gas_run). The table, the bottle stand and their place are guesses, on the side of arm A, away from the racks.
GX, GZ = -1700.0, -1700.0
nbot = {c: QTY["gas_run"][c] for c in CFGS}
BOT = [(GX - 150, FLOOR + 1560, GZ - 350 + i * 260) for i in range(3)]   # bottle valve outlets
for n in sorted(set(nbot.values())):
    sol = []
    for i in range(n):
        zc = GZ - 350 + i * 260
        sol += [cyl((GX - 150, FLOOR + 740, zc), 115, 1480, 1, m="bottle", f=dict(t="bottle")), cyl((GX - 150, FLOOR + 1530, zc), 30, 100, 1, m="metal"),
                cyl((GX - 150, FLOOR + 1560, zc + 45), 14, 40, 2, m="brass")]
    grp(f"bottles_{n}", "Premix bottles, Ar/CO₂/iC₄H₁₀ 93/5/2", "gas", ["gas_run"], "lab", sol, src="data",
        only=[c for c in CFGS if nbot[c] == n], clash=True,
        dims=f"{n} × 50 L at 107.5 bar (5.5 m³ each), Ø 23 cm × 1.6 m with the valve",
        note="One in use and one to change to; a third only in the high estimate. Non-flammable.", label="Gas bottles")
grp("gas_site", "Bottle stand and restraint", "gas", ["gas_site"], "lab", [
    box((GX - 300, FLOOR + 800, GZ - 220), (30, 1600, 900), m="profile"),
    box((GX - 150, FLOOR + 1200, GZ - 220), (330, 30, 880), m="chain"), box((GX - 150, FLOOR + 600, GZ - 220), (330, 30, 880), m="chain")],
    src="guess", clash=True, dims="chain bracket for 2–3 bottles (place guess)")
# the regulators sit on the bottle valves: a body, an outlet to 6 mm tube and the two dials (bottle and outlet pressure)
reg = []
for i in range(2):
    bx, by, bz = BOT[i]
    reg += [cyl((bx, by, bz + 110), 32, 70, 2, m="metal"), cyl((bx, by - 45, bz + 110), 8, 40, 1, m="brass"),
            cyl((bx + 34, by + 40, bz + 95), 22, 14, 0, m="gauge", f=dict(t="gauge", n="0–250 bar")),
            cyl((bx + 34, by + 40, bz + 135), 18, 14, 0, m="gauge", f=dict(t="gauge", n="bar"))]
grp("gas_reg", "Pressure regulators on the bottles (from LNL)", "gas", ["gas_reg"], "lab", reg, src="guess",
    dims="two-stage, on each bottle valve; outlet ~1–2 bar to 6 mm tube (size a guess)",
    note="Borrowed from LNL (to ask). When the bottle in use is empty, the line moves to the other bottle's regulator. "
         "A two-inlet change-over regulator, which swaps bottles with the gas flowing, is an upgrade (not drawn).")
# the exhaust point: a vent to the hall extraction, labelled
VENT = (GX - 250, FLOOR + 1950, -1100.0)
grp("gas_vent", "Gas exhaust: vent to the hall extraction", "gas", ["gas_site"], "lab", [
    cyl(VENT, 60, 300, 0, m="metal"), box((VENT[0] - 160, VENT[1], VENT[2]), (20, 260, 260), m="profile")], src="guess",
    dims="a vent to the hall extraction (place guess)", note="Where the gas leaves the set-up, after the oil bubbler. Part of the "
    "gas safety file (task L2); LNL says where it may go.", label="Gas exhaust", lpos=(VENT[0], VENT[1] + 220, VENT[2]),
    anchors=dict(vent=(VENT[0] + 150, VENT[1], VENT[2])))

# The table: ~1.2 × 0.6 m at 75 cm, its long side along the beam, next to the bottles (test_items.py gas_table).
TX, TZ, TH = -1600.0, -900.0, 750.0
TY = FLOOR + TH                 # the table top
grp("gas_table", "Gas table", "gas", ["gas_table"], "lab",
    [box((TX, TY - 15, TZ), (600, 30, 1200), m="desk")]
    + [box((TX + sx * 270, FLOOR + (TH - 30) / 2, TZ + sz * 570), (40, TH - 30, 40), m="profile") for sx in (-1, 1) for sz in (-1, 1)],
    src="guess", clash=True, dims="a lab table ~1.2 × 0.6 m at 75 cm (guess; to ask LNL)",
    note="The flow controller, the first gas sensor and the bubbler are free-standing, so they stand on a table instead of a panel. "
         "The table is borrowed from LNL (to ask).", label="Gas table", lpos=(TX, TY + 520, TZ))
FZ, SZ, BZ = TZ - 380, TZ - 60, TZ + 330    # along the table: flow controller, sensor 1, bubbler
FX = TX + 120                               # the side of the table facing the stand
grp("gas_flow", "Analog flow controller (from CEA Saclay)", "gas", ["gas_flow"], "lab", [
    box((FX, TY + 10, FZ), (140, 20, 140), m="dark"), box((FX - 40, TY + 170, FZ), (20, 320, 110), m="panel"),
    cyl((FX, TY + 190, FZ), 13, 250, 1, m="glass2"), cyl((FX, TY + 120, FZ), 6, 14, 1, m="float"),
    cyl((FX + 25, TY + 50, FZ), 11, 30, 0, m="knob"), cyl((FX, TY + 40, FZ - 50), 4, 40, 2, m="brass"), cyl((FX, TY + 330, FZ + 50), 4, 40, 2, m="brass")],
    src="guess", dims="needle valve and flowmeter on a stand, ~14 × 35 cm (guess)",
    note="Sets the total flow, which goes through both chambers in series; read by eye. An electronic mass-flow controller is an "
         "upgrade (not drawn).", anchors=dict(inp=(FX, TY + 40, FZ - 70), out=(FX, TY + 330, FZ + 70)))
grp("gas_s1", "Gas sensor 1: the gas going in", "slow", ["sc_cells"], "lab", [box((FX, TY + 40, SZ), (60, 60, 90), m="sensor")],
    src="spec", sys="gas", dims="our gas sensor module, ~6 × 6 × 9 cm (size a guess): water, pressure, temperature, flow",
    note="The reference of the water measurement: sensor 2 minus this one is the water that chamber A adds.",
    anchors=dict(out=(FX, TY + 40, SZ + 55)))
grp("gas_bubbler", "Oil bubbler on the exhaust (from CEA Saclay)", "gas", ["gas_bubbler"], "lab", [
    box((FX, TY + 8, BZ), (120, 16, 120), m="dark"), cyl((FX, TY + 140, BZ), 40, 250, 1, m="glass2"), cyl((FX, TY + 70, BZ), 32, 110, 1, m="oil"),
    cyl((FX, TY + 280, BZ - 25), 4, 40, 1, m="brass"), cyl((FX, TY + 280, BZ + 25), 4, 40, 1, m="brass")],
    src="guess", dims="a glass oil bubbler on a foot, ~Ø 8 × 25 cm (guess)",
    note="Holds a few hPa of overpressure in the chambers (its dip tube 2–3 cm under the oil) and stops air from diffusing back. "
         "The gas leaves it for the exhaust. Its dip is shallower than the relief bubbler's, so in normal running all the gas comes out here.",
    label="Exhaust bubbler",
    anchors=dict(inp=(FX, TY + 300, BZ - 25), out=(FX, TY + 300, BZ + 25)))
# The relief bubbler (test_items.py gas_relief): a tee on the supply line after sensor 1; its side branch climbs and dips into a
# glass pot of oil. The dip tube ends ~16 cm under the oil surface (two red marks on the glass), so the gas only bubbles out
# here once the line is ~13 hPa above the hall (oil ~0.86 g/cm³: ~1.2 cm per hPa); the exhaust bubbler's dip is 2-3 cm, so
# in normal running the gas goes through the chambers. The pot's outlet joins the exhaust to the vent. Sizes are guesses.
LX, LZ = TX - 150, SZ + 120          # the pot, on the back of the table; the tee is on the supply line at the same z
OIL0, DIP = TY + 216, TY + 56        # oil surface and the end of the dip tube
grp("gas_relief", "Relief bubbler on the supply line", "gas", ["gas_relief"], "lab", [
    box((LX, TY + 8, LZ), (110, 16, 110), m="dark"), cyl((LX, TY + 176, LZ), 42, 320, 1, m="glass2"),
    cyl((LX, (TY + 16 + OIL0) / 2, LZ), 36, OIL0 - TY - 16, 1, m="oil"), cyl((LX, TY + 343, LZ), 44, 14, 1, m="dark"),
    cyl((LX, (DIP + TY + 380) / 2, LZ), 4, TY + 380 - DIP, 1, m="steel"), cyl((LX, TY + 370, LZ + 26), 4, 40, 1, m="brass"),
    box((LX + 46, OIL0, LZ), (4, 4, 30), m="redlever"), box((LX + 46, DIP, LZ), (4, 4, 30), m="redlever"),
    box((FX, TY + 40, LZ), (18, 18, 18), m="brass")],
    src="guess", dims="a glass pot ~Ø 8 × 32 cm with ~18 cm of oil; the dip tube ends 16 cm under the surface (red marks): opens at ~13 hPa",
    note="How it works: the supply line has a tee (the brass block on the line), and the side branch dips into the oil. In normal running the "
         "line is only a few hPa above the hall (set by the exhaust bubbler, whose dip is 2–3 cm), which cannot push the oil 16 cm down the "
         "tube, so no gas goes this way. If a valve after the chambers is shut by mistake, the pressure rises until it pushes the oil out of "
         "the dip tube; the gas then bubbles up through the oil and leaves by the outlet to the exhaust. The windows therefore never see more "
         "than ~13 hPa. In series one relief on the supply protects both chambers. The dip depth is set from the windows' limit (to ask CEA).",
    label="Relief bubbler", anchors=dict(tee=(FX, TY + 40, LZ + 10), out=(LX, TY + 392, LZ + 26)))
# the short 6 mm tube on the table: flow controller -> sensor 1 -> the tee, and the tee's branch up and into the dip tube
grp("gas_pipes", "Tube and fittings on the table", "gas", ["gas_fit", "gas_tube"], "lab", [
    cyl((FX, TY + 330, FZ + 75), 3.2, 30, 2, m="gasin"), cyl((FX, TY + 190, FZ + 90), 3.2, 280, 1, m="gasin"),
    cyl((FX, TY + 40, (FZ + 90 + SZ - 45) / 2), 3.2, SZ - 45 - FZ - 90, 2, m="gasin"),
    box((FX, TY + 40, FZ + 90), (14, 14, 14), m="brass"), box((FX, TY + 330, FZ + 90), (14, 14, 14), m="brass"), box((FX, TY + 40, SZ - 45), (14, 14, 14), m="brass"),
    cyl((FX, TY + 40, (SZ + 45 + LZ) / 2), 3.2, LZ - SZ - 45, 2, m="gasin"),
    cyl(((FX + LX + 80) / 2, TY + 40, LZ), 3.2, FX - LX - 80, 0, m="gasin"), cyl((LX + 80, TY + 220, LZ), 3.2, 360, 1, m="gasin"),
    cyl((LX + 40, TY + 400, LZ), 3.2, 80, 0, m="gasin"), cyl((LX, TY + 390, LZ), 3.2, 20, 1, m="gasin"),
    box((LX + 80, TY + 40, LZ), (14, 14, 14), m="brass"), box((LX + 80, TY + 400, LZ), (14, 14, 14), m="brass"), box((LX, TY + 400, LZ), (14, 14, 14), m="brass")],
    src="guess", dims="6 mm low-permeation tube with brass compression nuts",
    note="Every line of the test is 6 mm low-permeation tube (Dylan, 7 Dec 2026); the gas sensors take it directly.")
grp("gas_leak", "Leak-test kit", "gas", ["gas_leak"], "lab",
    [cyl((TX - 180, TY + 100, TZ + 520), 33, 200, 1, m="can"), cyl((TX - 180, TY + 215, TZ + 520), 10, 30, 1, m="redlever")],
    src="guess", sys="gas", dims="a spray can on the table", note="Leaks were the problem of the May 2026 test.")
grp("sc_hall", "Hall temperature, humidity and pressure", "slow", ["sc_hall"], "lab",
    [box((RX - 100, FLOOR + 100 + 32 * U + 70, RZ + 150), (80, 60, 80), m="sensor")], src="guess", dims="a small sensor box on the rack (place guess)", sys="racks")
# The chamber PT100s (sc_pt100) are optional since 7 Dec and not drawn, like the gas upgrades.

# ------------------------------------------------------------------------------------------------- the DAQ desk
# As at n_TOF, the DAQ PC is not in the rack: it sits on its own desk a few metres away, with its monitors and keyboard, and
# one network cable joins it to the rack's switch (Dylan, 7 Dec). The digitizer's optical link (A4818) runs alongside.
# Place, desk and screens are guesses: the desk is test_items.py daq_desk (to ask LNL).
DKX, DKZ = 2900.0, 2600.0     # centre of the desk top; the shifter sits on its -z side, looking downstream at the screens
DH = 750.0
desk = [box((DKX, FLOOR + DH - 15, DKZ), (1600, 30, 800), m="desk")]
desk += [box((DKX + sx * 760, FLOOR + (DH - 30) / 2, DKZ + sz * 360), (40, DH - 30, 40), m="profile") for sx in (-1, 1) for sz in (-1, 1)]
for i, sx in enumerate((-1, 1)):     # two 24-inch monitors on stands, screens facing the shifter (-z)
    mx = DKX + sx * 285
    desk += [box((mx, FLOOR + DH + 5, DKZ + 230), (230, 10, 180), m="dark"), box((mx, FLOOR + DH + 80, DKZ + 260), (60, 150, 25), m="dark"),
             box((mx, FLOOR + DH + 330, DKZ + 240), (545, 330, 22), m="screen", f=dict(t="screen", n=("dream", "trig")[i], side="-z"))]
desk += [box((DKX - 40, FLOOR + DH + 10, DKZ - 170), (440, 20, 140), m="dark", f=dict(t="kbd", side="+y")),
         box((DKX + 260, FLOOR + DH + 15, DKZ - 170), (60, 30, 100), m="dark"),
         box((DKX - 520, FLOOR + DH + 5, DKZ - 100), (210, 10, 297), m="paper")]           # the run sheet
chair = [box((DKX, FLOOR + 470, DKZ - 750), (480, 60, 480), m="seat"), box((DKX, FLOOR + 800, DKZ - 1000), (460, 520, 50), m="seat"),
         cyl((DKX, FLOOR + 250, DKZ - 750), 25, 380, 1, m="metal"), cyl((DKX, FLOOR + 40, DKZ - 750), 300, 30, 1, m="dark"),
         box((DKX, FLOOR + 560, DKZ - 980), (40, 200, 30), m="metal")]
grp("desk", "DAQ desk: table, monitors, keyboard and chair", "dream", ["daq_desk"], "lab", desk + chair, src="guess", sys="daq",
    dims="a 1.6 × 0.8 m table at 75 cm, two 24″ monitors, keyboard and mouse, a chair (guess)",
    note="Where the shifter works: DREAM's and the trigger's run control, the online plots and the logbook. To ask LNL "
         "whether there is a desk at the line end or whether the PC goes to a control room.", label="DAQ desk",
    lpos=(DKX, FLOOR + 1600, DKZ + 200))
grp("pc", "DAQ PC (DREAM and run control)", "dream", ["pc"], "lab", [
    box((DKX + 600, FLOOR + 235, DKZ - 60), (210, 450, 470), m="tower", f=dict(t="tower", side="-z"))], src="guess", sys="daq",
    dims="a tower under the desk, ~21 × 45 × 47 cm (CEA's MX17 PC; size a guess)",
    note="Runs DREAM and the run control, as at n_TOF. Its 10 GbE card (TP-Link TX401) takes the network cable from the "
         "rack's switch; its own port goes to the LNL network.",
    anchors=dict(net=(DKX + 600, FLOOR + 380, DKZ + 180), fibre=(DKX + 560, FLOOR + 300, DKZ + 180),
                 lnl=(DKX + 650, FLOOR + 420, DKZ + 180)))
grp("lnl_socket", "LNL network socket", "daq", ["eth"], "lab", [
    box((DKX + 820, FLOOR + 300, DKZ + 420), (60, 80, 30), m="panel", f=dict(t="socket", side="-z"))], src="guess", sys="daq",
    dims="a wall or floor socket near the desk (guess)", note="How a PC is registered on the LNL network is to be asked.",
    anchors=dict(p=(DKX + 820, FLOOR + 300, DKZ + 400)))

# The trays: a retention tray under each arm (test_items.py trays), on the floor between the two trestles. In the beam
# position each arm stands over one; in the cosmic position the lower arm drips straight onto the target.
grp("trays", "Retention trays under the arms", "calo", ["trays", "spill"], "lab",
    [box((sx * 275, FLOOR + 60, 0), (520, 100, 660), m="tray") for sx in (-1, 1)], src="guess", only=LIQ, clash=True, sys="stand",
    dims="2 × ~52 × 66 × 10 cm, ~34 L each, on the floor between the trestles (guess)",
    note="A leak would drip onto the target, the lower arm and the electronics.")

# ------------------------------------------------------------------------------------------------- scale
grp("person", "A person, 1.75 m", "log", [], "lab", [dict(k="person", c=[-900, FLOOR, 1500], h=1750)], src="data", sys="scale",
    dims="for scale", note="Standing 1.5 m downstream of the target.")

# ------------------------------------------------------------------------------------------------- cables and gas lines
# A route goes from a lab point or an anchor to another, through lab way-points; the page redraws it when the arms move
# between the positions. Radius from the number of cables (LEMO 00 ~3 mm, SHV ~5 mm, the FEU cables flat, ~10 mm per pair, guess).


def route(id, name, sec, items, a, b, via, rad, *, m="cable", only=None, note="", dims="", sys=("racks", "det")):
    """sys: the route is drawn when all these systems are shown (a LEMO bundle needs both the racks and the detectors)."""
    ROUTES.append(dict(id=id, name=name, sec=sec, items=items, a=a, b=b, via=via, rad=rad, m=m, only=only, note=note, dims=dims,
                       sys=[sys] if isinstance(sys, str) else list(sys)))


ct = ITEMS["cable_totals"]
lemo16 = {c: next((x["used"] for x in ct[c] if x.get("item") == "lemo16"), 0) for c in CFGS}
TRAY_Y = 450.0    # cables leave the rack top and hang from a cable tray above the stand (guess)
for arm in ("A", "B"):
    route(f"lemo_{arm}", f"LEMO 16 ns cables to arm {arm}", "cab", ["lemo16", "lemo5", "bnc_lemo", "mcx"],
          ("lab", "rack", "top"), ("arm", arm, "walls", "sig_dn"), [(1100, TRAY_Y, 0), (0, TRAY_Y + 150, 520)], 9,
          dims="half of the detector-to-rack LEMO cables (3.2 m each)",
          note="Every cable length assumes the rack within ~3 m of the stand. The arms move between the side and the top/bottom slots, so the bundle needs slack.")
    route(f"shv_{arm}", f"SHV cables to arm {arm}", "power", ["shv_mm", "shv_pmt", "wall_bias_cab"],
          ("lab", "rack", "front"), ("arm", arm, "mm", "hv"), [(1100, TRAY_Y - 100, -100), (0, TRAY_Y + 100, 480)], 6)
    route(f"feu_{arm}", f"FEU ↔ M1 cables, arm {arm}", "dream", ["feu_cab"],
          ("lab", "feu_crate", "cab"), ("arm", arm, "m1", "out_t"),
          [(900, -400, 300)] if arm == "B" else [(900, -750, 300), (0, -820, 150)], 8,
          note="From the FEU front panels in the DREAM rack to the M1 cards, as at n_TOF (blue flat cables in the photo).")
# The gas in series (7 Dec): bottle 1's regulator -> flow controller; sensor 1 -> A; A's outlet sensor -> B; B's outlet
# sensor -> bubbler; bubbler -> exhaust. Fresh gas blue (also A -> B, which still feeds B), exhaust yellow.
bx, by, bz = BOT[0]
route("gas_feed", "Gas from the bottle to the flow controller", "gas", ["gas_tube"], ("lab", None, (bx, by - 65, bz + 110)),
      ("lab", "gas_flow", "inp"), [(bx + 150, FLOOR + 1100, bz + 400), (FX - 100, TY + 60, FZ - 250)], 4, m="gas", sys="gas",
      note="6 mm low-permeation tube from the regulator of the bottle in use. To change a bottle, this end moves to the other regulator.")
route("gasin_A", "Gas supply to chamber A", "gas", ["gas_tube"], ("lab", "gas_relief", "tee"), ("arm", "A", "gas_chin", "end"),
      [(FX + 150, TY + 40, SZ + 200), (TX + 450, FLOOR + 300, -500), (-900, -300, -450), (-500, 500, -300)], 4, m="gas", sys="gas",
      note="From the relief bubbler's tee on the table to chamber A's inlet valve. The tube leaves slack at the stand: the arm moves between slots.")
route("gas_relief_ex", "Relief bubbler outlet to the exhaust", "gas", ["gas_tube"], ("lab", "gas_relief", "out"), ("lab", "gas_vent", "vent"),
      [(LX, TY + 600, LZ - 100)], 3, m="gasret", sys="gas",
      note="Carries gas only when the relief opens; it joins the exhaust to the vent.")
route("gas_AB", "Gas from chamber A to chamber B (in series)", "gas", ["gas_tube"], ("arm", "A", "gas_chout", "end"), ("arm", "B", "gas_chin", "end"),
      [(-500, 500, 300), (-950, -200, 350), (-300, -1050, 0), (450, -700, -300)], 4, m="gas", sys="gas",
      note="The chambers are fed in series (Dylan, 7 Dec 2026): A's outlet, through sensor 2, feeds B. Parallel feeds are an upgrade.")
route("gasout_B", "Gas return from chamber B", "gas", ["gas_tube"], ("arm", "B", "gas_chout", "end"), ("lab", "gas_bubbler", "inp"),
      [(450, -800, 450), (0, -1050, 700), (-1100, -1000, 0), (FX + 150, TY + 300, BZ - 150)], 4, m="gasret", sys="gas",
      note="From sensor 3 on B's outlet back to the bubbler on the table.")
route("gas_ex", "Gas exhaust to the vent", "gas", ["gas_tube", "gas_site"], ("lab", "gas_bubbler", "out"), ("lab", "gas_vent", "vent"),
      [(FX, TY + 450, BZ + 100), (VENT[0] + 300, VENT[1] - 300, VENT[2])], 4, m="gasret", sys="gas",
      note="After the bubbler the gas goes to the hall extraction.")
route("dream_net", "DREAM network to the switch", "dream", ["tcm_links", "eth"], ("lab", "dream_net", "net"),
      ("lab", "switch", "net"), [(1200, -560, 330)], 5, m="net", sys="racks")
route("trig_xrack", "LEMO between the two racks (trigger)", "cab", ["lemo5", "lemo2"], ("lab", None, (1250, -800, 460)),
      ("lab", None, (1250, -300, 200)), [(1190, -560, 330)], 7, sys="racks",
      note="With the N1081Bs in the DREAM rack and the FIFOs, timer and digitizer in the other, the trigger inputs and "
           "outputs cross between the racks: the racks should stand side by side.")
route("net", "Network cable: switch to the DAQ PC", "daq", ["eth"], ("lab", "switch", "net"), ("lab", "pc", "net"),
      [(1180, FLOOR + 400, 150), (1150, FLOOR + 15, 330), (1150, FLOOR + 15, 1150), (2300, FLOOR + 15, 1400),
       (DKX + 600, FLOOR + 15, DKZ + 450)], 5, m="net", sys="daq",
      dims="~6 m of Cat6a on the floor, under a cable cover (length from the guessed desk place)",
      note="The only link between the set-up and the desk: DREAM data, the trigger servers, the HV and the logger all reach the "
           "PC through the switch. At n_TOF the PC also sat away from the set-up.")
route("fibre", "Digitizer optical link to the DAQ PC", "daq", ["dig_link"], ("lab", "vme", "fibre"), ("lab", "pc", "fibre"),
      [(1180, FLOOR + 300, -150), (1130, FLOOR + 15, 300), (1130, FLOOR + 15, 1170), (2280, FLOOR + 15, 1430),
       (DKX + 560, FLOOR + 15, DKZ + 450)], 3, m="fibre", sys="daq",
      note="The A4818 optical link from the V1742 to the PC. USB from desktop digitizers would reach only a few metres, so with "
           "the PC on a desk the link is optical (or a small PC stays in the rack).")
route("lnlnet", "PC to the LNL network", "daq", ["eth"], ("lab", "pc", "lnl"), ("lab", "lnl_socket", "p"),
      [(DKX + 700, FLOOR + 300, DKZ + 300)], 4, m="net", sys="daq")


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
             groups=GROUPS, routes=ROUTES, coverage=cov, systems=SYSTEMS,
             desk=[DKX, FLOOR + DH, DKZ], panel=[TX, TY + 200, TZ],
             sources=dict(geant="Geant4 as-built geometry (MX17_Geant) or the Geant4 beam-line model",
                          spec="a number in the item list or the liquid plan", data="a standard size or a datasheet",
                          guess="no number yet: a place-holder"))
    (OUT / "model3d.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    for c in CFGS:
        print(f"{c}: {len(cov[c]['drawn'])} items drawn, {len(cov[c]['missing'])} not drawn: {', '.join(cov[c]['missing'])}")
    print(f"{len(GROUPS)} groups, {len(ROUTES)} routes -> out/model3d.json")


if __name__ == "__main__":
    main()
