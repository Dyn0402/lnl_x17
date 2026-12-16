"""The 3D model of the Test Run at LNL: every physical part, its size, where the size comes from, and its items.

    python3 planning/model3d.py     # needs planning/out/test_items.json (test_items.py); writes planning/out/model3d.json

The page (site/model3d.js, the "3D model" tab of lnl-run-plan.html) draws what this file lists. Nothing here is a CAD
design: it is a mock-up to see how the parts fit together, how big the arms are with their PMTs, where the rack and the
gas go, and what touches what in the beam position (arms left and right) and in the cosmic position (arms above and below
the target). The stand is the n_TOF arm frame on its side, on two trestles (mechanics/STAND_REUSE.md). Between the two
positions the whole frame turns by 90 degrees about the beam with the arms in it (Dylan, 8 Dec 2026), so the page turns
the frame and the arms together while the trestles stay.

Frames (mm). Lab: origin at the target, x to the right when looking downstream, y up, z along the beam (downstream).
The floor is at y = -BEAM_H. Arm parts are given once in the arm frame (r, t, z): r = distance from the beam axis along
the arm's outward normal, t = the tangential direction, z = along the beam. The page places arm B on +x and arm A on -x
(the Detector view: A left, B right, beam into the page), and turns both by 90 degrees about the beam for the cosmics.

Each group has `src`, the origin of its dimensions:
  geant  MX17_Geant shared/MX17ModuleGeometry.hh AsBuiltSpec, or the sim2arm Geant4 beam-line model;
  spec   a number written in planning/test_items.py (the item's spec) or liquid/LIQUID_PLAN.md;
  data   a standard size or a maker's datasheet (19-inch racks, NIM, 50 L cylinders, PMT classes);
  guess  nobody has the number yet: a place-holder of plausible size and position, to be replaced.
  cad    the CEA CAD of the Micromegas module (v1.3 STEP), drawn as its own mesh (planning/mx17_cad_mesh.py).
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
           ("daq", "DAQ desk"), ("hall", "Hall (photo)")]
SYS_OF_SEC = dict(mm="det", walls="det", calo="det", mech="stand", target="beam", trig="racks", dream="racks", daq="racks",
                  power="racks", cab="racks", gas="gas", slow="gas", log="scale")


def grp(id, name, sec, items, frame, solids, *, src, dims="", note="", only=None, layer=0, clash=False, support=False,
        anchors=None, label=None, lpos=None, sys=None, cad=False):
    """One clickable part.

    items    item ids of test_items.py; for an arm part a dict {"A": [...], "B": [...]} when the arms differ
    frame    "arm" (drawn on both arms, moves with them between the positions), "roll" (moves with the arms, drawn once:
             the n_TOF frame, which turns with the arms) or "lab" (fixed)
    solids   shapes (box, frame, cyl, tube, hemi, wedge) in that frame
    only     set-up ids that have this part (None: all)
    layer    explode index of an arm part (0 = the chamber, outwards)
    clash    take part in the clearance check
    support  a support: the check reports its distance from the target (test_items.py "stand": every support >= 27 cm)
    anchors  named points (frame coordinates) where cables and gas lines end
    sys      the systems it is shown with (SYSTEMS); default from the section
    cad      the page draws the CEA CAD mesh of this group (planning/mx17_cad_mesh.py) in place of its solids
    """
    sys = [sys] if isinstance(sys, str) else (sys or [SYS_OF_SEC[sec]])
    GROUPS.append(dict(id=id, name=name, sec=sec, items=items, frame=frame, solids=solids, src=src, dims=dims, note=note,
                       only=only, layer=layer, clash=clash, support=support, anchors=anchors or {}, label=label, lpos=lpos,
                       sys=sys, cad=cad))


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


# Look of a solid (the page maps these): m = glass | metal | alu | pcb | scint | liquid | acrylic | dark | plastic | ghost | mesh ...
# ------------------------------------------------------------------------------------------------- the Micromegas
# From the CEA CAD of the module (v1.3 STEP, 5 Jun 2026; MX17_Geant design/GEOMETRY_FROM_CAD.md; Dylan, budget notes of
# 7 Dec: "add the rest of the MMs ... an aluminium plate on the back that makes the support"). The page draws the CAD itself
# (planning/mx17_cad_mesh.py -> site/assets/mx17_module.bin, groups with cad=True); the boxes below carry the same
# numbers, for the clearance check and in case the mesh cannot be loaded. Depth dr behind the window face (r = R0 + dr):
#   Mylar 60 um 440 x 440 (dr 0-0.06), window flange Al 440, aperture 400.2, 5 mm (0.06-5.06), Kapton cathode 406 (5.06),
#   gas frame Al 440, aperture 410, 30 mm = the drift gap (5.11-35.11) with the 4 field-cage PCBs inside its aperture,
#   readout board 470 x 470 x 1.7 (35.01-36.71), Rohacell 5 mm 470 (36.71-41.71), support plate Al 470 x 470 x 8 with a
#   402 x 402 window (41.71-49.71). The three 470 mm plates are offset by -15 mm in t and z from the active axis; the
#   support plate's window is centred on it. The support plate is what holds the chamber: the frame screws into it (32 M4)
#   and it bolts to the black brackets of the n_TOF frame. Around the frame on the board: 4 M1 cards (41 x 180 x 6.6) on
#   the -t and -z edges on their Samtec GFZ connectors, the printed SHV box with 2 SHV connectors at the (-t, -z) corner,
#   the gas ports on the two sides of the frame along the beam, 4 survey targets at the corners (turned by 180 degrees on
# the stand, MM_FLIP below).
# As in mechanics/stand_reuse.py, the module's x runs along the beam (z) and its y across the arm (t); which edge faces
# up on the LNL stand is not decided. The window face sits at r = 204 mm (test_items.py "stand": faces at +-204 mm).
R0 = 204.0
OFF = -15.0                    # centre of the 470 mm plates (t and z) from the active axis
PL0, PL1, AP = OFF - 235.0, OFF + 235.0, 201.0    # the plates span -250..220; the support plate's window +-201


def plate_with_window(dr, th, m):
    """The 470 mm support plate (centred at OFF) with its 402 mm window centred on the axis, as four boxes."""
    c = R0 + dr + th / 2
    return [box((c, (PL0 - AP) / 2, OFF), (th, -AP - PL0, 470), m=m), box((c, (AP + PL1) / 2, OFF), (th, PL1 - AP, 470), m=m),
            box((c, 0, (PL0 - AP) / 2), (th, 2 * AP, -AP - PL0), m=m), box((c, 0, (AP + PL1) / 2), (th, 2 * AP, PL1 - AP), m=m)]


mm_sol = [
    box((R0 + 0.3, 0, 0), (0.6, 440, 440), m="window"),
    frame_((R0 + 2.56, 0, 0), (440, 440), (400.2, 400.2), 5, m="alu"),
    box((R0 + 5.08, 0, 0), (0.05, 406, 406), m="kapton"),
    frame_((R0 + 20.11, 0, 0), (440, 440), (410, 410), 30, m="alu"),
    box((R0 + 20.11, 0, 0), (30, 406, 406), m="gas"),
    box((R0 + 19.31, -204.1, 0.8), (31.6, 1.6, 408.4), m="pcb"), box((R0 + 19.31, 204.2, -0.8), (31.6, 1.6, 408.4), m="pcb"),
    box((R0 + 19.31, 0.8, 204.2), (31.6, 408.4, 1.6), m="pcb"), box((R0 + 19.31, -0.8, -204.2), (31.6, 408.4, 1.6), m="pcb"),
    box((R0 + 35.86, OFF, OFF), (1.7, 470, 470), m="pcb"),
    box((R0 + 39.21, OFF, OFF), (5, 470, 470), m="foam"),
    *plate_with_window(41.71, 8, "alu"),
    box((R0 + 27.61, -227.5, -239.2), (19, 49, 81.6), m="print"), box((R0 + 17.11, -226.5, -239.2), (2, 47, 81.6), m="print"),
    cyl((R0 + 27.11, -234.0, -278.4), 7.25, 46.2, 2, m="steel"), cyl((R0 + 27.11, -217.0, -278.4), 7.25, 46.2, 2, m="steel"),
    box((R0 + 17.11, 15, -227), (13, 13, 14), m="steel"), box((R0 + 18.11, -120, 227), (13, 13, 14), m="steel"),
] + [cyl((R0 + 10.21, t, z), 2, 45, 0, m="steel") for t, z in ((-137.5, -214), (137.5, 214), (-214, 137.5), (214, -137.5))]
grp("mm", "Micromegas chamber", "mm", {"A": ["mmA", "win"], "B": ["mmB", "mmB_fix", "win"]}, "arm", mm_sol, src="cad", layer=0, clash=True,
    dims="active 40 × 36 cm; window 44 × 44 cm at 204 mm from the beam; 30 mm drift; readout board and Al support plate 47 × 47 cm; "
         "5.0 cm deep from the window to the back of the support plate (CEA CAD v1.3)",
    note="Drawn from the CEA CAD of the module (v1.3, June 2026): the 60 µm Mylar window, aluminised (mirror-like on the photo along the n_TOF beam, 2 Jul 2026), glued on a 5 mm Al flange, the 30 mm Al gas frame "
         "with the field-cage boards, the readout board, 5 mm of Rohacell and the 8 mm aluminium support plate at the back, "
         "with its 40 × 40 cm window. In the CAD the Rohacell's screw holes are 30 mm off the screws, so one row fell inside the active area; here they "
         "are drawn on the screws. The support plate holds the chamber: the frame screws into it, and it bolts to the black "
         "brackets of the stand. The printed SHV box (2 SHV connectors) sits at one corner, the gas inlet on the "
         "downstream side of the frame and the outlet on the upstream side, 12 cm off the line (each chamber is mounted turned by "
         "180° in its plane, so that the upstream fitting clears the line's pumping branch). The mesh is at ground; the drift and the resistive strips take one HV "
         "channel each. Which edge faces up on the LNL stand is not decided.",
    anchors=dict(gas_in=(R0 + 17, 15, -234), gas_out=(R0 + 18, -120, 234), hv=(R0 + 27, -226, -305), pt100=(R0 + 46, 0, -255)),
    label="Micromegas", cad=True)

cards = [box((R0 + 30.16, t, -242.5), (6.6, 180, 41), m="pcb2") for t in (-90.0, 93.1)]
cards += [box((R0 + 30.16, -242.5, z), (6.6, 41, 180), m="pcb2") for z in (-90.0, 93.2)]
cards += [box((R0 + 34.29, -233.0, -85.0), (4.2, 14, 50.1), m="dark"), box((R0 + 34.29, -229.0, 105.3), (4.2, 14.3, 50.2), m="dark"),
          box((R0 + 34.29, -95.0, -233.0), (4.2, 50.1, 14), m="dark"), box((R0 + 34.29, 88.1, -233.0), (4.2, 50.1, 14), m="dark")]
grp("m1", "M1 multiplexing cards", "mm", {"A": ["m1_cern"], "B": ["m1_ital", "m1_new"]}, "arm", cards, src="cad", layer=0,
    dims="4 per chamber, 41 × 180 × 6.6 mm, flat on two edges of the readout board on Samtec GFZ connectors (CEA CAD)",
    note="Two per connector edge (X and Y), outside the gas frame, on the same two edges as the SHV box. With the chamber turned "
         "by 180° on the stand (for the gas fittings), they are on the +t and +z edges.",
    anchors=dict(out_t=(R0 + 30, -268, 0), out_z=(R0 + 30, 0, -268)), cad=True)

# The gas fittings on each chamber (slow_control/GAS_PANEL.md §6.3 and §7; Dylan, 8 Dec: "the inlet gas is just a tube with a
# plastic filter and plastic on/off switch. Same on the other side, though with sensor"; white plastic on the photo along the
# n_TOF beam of 2 Jul): on the inlet a short tube, a plastic inline filter and a plastic on/off valve; on the outlet a gas sensor sits directly on the chamber,
# before the outlet filter and valve, so it reads the chamber's own pressure even if the filter clogs, and with both valves
# shut it measures the chamber's pressure decay. In series (7 Dec) the sensor on A's outlet is sensor 2 (between the
# chambers) and the one on B's outlet sensor 3 (the end). The CAD has a gas port on each side of the frame along the beam
# (z = -234 mm, t = +15 and z = +234, t = -120; which one is the inlet is a guess), so the fittings run along the beam from
# there, through the open end squares of the n_TOF frame. Written in the CAD's orientation; turned with the chamber below.
GR_I, GR_O = R0 + 17.1, R0 + 18.1
grp("gas_chin", "Chamber gas inlet: tube, plastic filter and plastic on/off valve", "gas", ["gas_valves", "gas_fit"], "arm", [
    cyl((GR_I, 15, -249), 3.0, 30, 2, m="gasin"), cyl((GR_I, 15, -279), 9, 30, 2, m="pfit"), cyl((GR_I, 15, -279), 6.5, 34, 2, m="pfit2"),
    cyl((GR_I, 15, -301), 3.0, 14, 2, m="gasin"), box((GR_I, 15, -318), (16, 16, 20), m="pfit"),
    box((GR_I - 14, 15, -318), (12, 6, 22), m="pfit2"), cyl((GR_I, 15, -337), 3.0, 18, 2, m="gasin")], src="photo", layer=0, clash=True, sys=["gas", "det"],
    dims="a short 6 mm tube, a white plastic inline filter (~Ø 18 × 30 mm) and a white plastic on/off valve on the chamber's inlet, on the downstream "
         "side of the frame (sizes a guess)",
    note="Dylan, 8 Dec: the inlet is just a tube with a plastic filter and a plastic on/off valve, as at n_TOF (white plastic fittings on the photo "
         "along the beam, 2 Jul 2026). The lines to it are the new aluminium-barrier tube. Who owns the fittings is still to find.",
    anchors=dict(end=(GR_I, 15, -346)))
grp("gas_chout", "Chamber gas outlet: gas sensor, plastic filter and plastic valve", "gas", ["sc_cells", "gas_valves"], "arm", [
    cyl((GR_O, -120, 241), 3.0, 14, 2, m="gasex"), box((GR_O, -120, 271), (40, 56, 46), m="sensor"),
    cyl((GR_O, -120, 300), 3.0, 12, 2, m="gasex"), cyl((GR_O, -120, 321), 9, 30, 2, m="pfit"), cyl((GR_O, -120, 321), 6.5, 34, 2, m="pfit2"),
    box((GR_O, -120, 352), (16, 16, 20), m="pfit"), box((GR_O - 14, -120, 352), (12, 6, 22), m="pfit2"),
    cyl((GR_O, -120, 373), 3.0, 22, 2, m="gasex")],
    src="photo", layer=0, clash=True, sys=["gas", "det"],
    dims="our gas sensor module on the outlet (water, pressure, temperature, flow), then the same white plastic filter and on/off valve as the inlet, "
         "on the upstream side of the frame",
    note="On A this is sensor 2, between the chambers; on B sensor 3, the end of the chain. Each reads the water its chamber adds "
         "(against the sensor before it), the chamber's pressure and the flow, so a leak between two sensors shows. Nothing may "
         "stand between the chamber and the sensor, or it no longer reads the chamber's pressure (GAS_PANEL.md §6.3).",
    anchors=dict(end=(GR_O, -120, 387)))

# The coordinates above are the CAD's (module x along the beam, y across, as in mechanics/stand_reuse.py). On the LNL stand
# each chamber is mounted turned by 180 degrees in its own plane (t, z -> -t, -z; MM_FLIP): the CAD's inlet port is then on
# the downstream side of the frame, and the upstream port sits 12 cm to the side of the line. Unturned, the upstream gas
# fittings run 1.5 cm off the line's vertical plane, and in the cosmic position the lower arm's inlet valve hits the
# photographed bellows and the upper arm's comes within 1 cm of the gate-valve actuator (the clearance check). The M1
# cards and the SHV box then sit on the +t and +z edges. The page turns the CAD mesh the same way (model3d.json mm_flip).
MM_FLIP = True
if MM_FLIP:
    for g in GROUPS:
        if g["id"] in ("mm", "m1", "gas_chin", "gas_chout"):
            for so in g["solids"]:
                so["c"][1], so["c"][2] = -so["c"][1], -so["c"][2]
            g["anchors"] = {k: (v[0], -v[1], -v[2]) for k, v in g["anchors"].items()}

# The 16 MEC8 outputs of the M1 cards (8 X on the cards along one edge, 8 Y along the other), in the turned chamber's frame,
# each with a point 5 cm out of it, and the corner where the FEU cables of a chamber break out of their bundle (Dylan, budget
# notes of 8 Dec: "bundle them as they go to the detector then break out into the 16 separate plugs per detector").
XB = R0 + 34.0
MEC8 = [((XB, tc + o, 266.0), (XB + 10, tc + o, 316.0)) for tc in (90.0, -93.1) for o in (-67.5, -22.5, 22.5, 67.5)] \
    + [((XB, 266.0, zc + o), (XB + 10, 316.0, zc + o)) for zc in (-90.0, 93.2) for o in (-67.5, -22.5, 22.5, 67.5)]
_m1 = next(g for g in GROUPS if g["id"] == "m1")
for i, (q, v) in enumerate(MEC8):
    _m1["anchors"][f"mec{i}"], _m1["anchors"][f"mecv{i}"] = q, v
_m1["anchors"]["brk"] = (R0 + 60, 420.0, 420.0)

# ------------------------------------------------------------------------------------------------- the SiPM walls
# Measured at n_TOF (MX17_Full_Geant include/SimConfig.hh and GEOMETRY_COORDINATE_CONVENTION.md §5, survey of 17 Jul
# 2026, all four walls): the front of the SiPM enclosure is 11.0 cm behind the mylar and the enclosure is 3.5 cm deep,
# so it fills r = 314-349 mm here. It is 62 cm long along the bars, with the 3 mm bars centred in it (20 bars of
# 25 x 500 mm; 16 read at n_TOF, all 20 at LNL). The width across the bars comes from the CAD of the n_TOF arms
# (10 Dec 2026, mechanics/ntof_frame.py WALL_ACROSS): the wall plane is 56.9 cm across, between the corner posts. Before
# the CAD we read ~62 cm from Dylan's photo along the beam (planning/model3d_ref/ntof_arms_along_beam_20260702.jpg),
# which the CAD does not confirm. So the wall takes a 56.9 x 62 x 3.5 cm box with the bars in the middle, and nothing
# else may sit in it. The SiPM cables
# leave at the two ends of the bars, into the boards (INFN note of 9 May 2026, MX17_Documentation/sipm_wall).
W0, WD = 314.0, 35.0           # measured
W_U, W_V = NF.WALL_ACROSS, 620.0   # across the bars (CAD, 569 mm) and along the bars (measured; the CAD agrees)
W_BAR = 25.0
wall = [box((W0 + WD / 2, 0, 0), (WD, W_U, W_V), m="tape")]
for i in range(20):
    wall.append(box((W0 + WD / 2, (-9.5 + i) * W_BAR, 0), (3, W_BAR - 0.6, 500), m="scint"))
for zc in (-262, 262):
    wall.append(box((W0 + WD / 2, 0, zc), (12, 20 * W_BAR, 20), m="pcb2"))
grp("walls", "SiPM wall", "walls", ["walls"], "arm", wall, src="geant", layer=1, clash=True,
    dims=f"black-taped enclosure {W_U / 10:.1f} × 62 × 3.5 cm, its front 11.0 cm behind the mylar (r = 31.4–34.9 cm; depth "
         "and length measured, width from the CAD of the arms); 20 bars 3 × 25 × 500 mm centred in it",
    note="The bars run along the beam. The trigger and the time of flight between the arms. The enclosure is 7 cm wider "
         "and 12 cm longer than the 50 × 50 cm bar array, with the bars in the middle: that is the space the wall needs. "
         "In the CAD it is an aluminium plate in front (a frame round a window) and a full plate behind, on a bar frame.",
    anchors=dict(sig_up=(W0 + WD, 0, -425), sig_dn=(W0 + WD, 0, 425), bias=(W0 + WD / 2, -200, -330)))
# The summing boards as photographed at n_TOF (Dylan's photos of 17 Jul 2026, planning/model3d_ref/ntof_sipm_board*_20260717.jpg;
# test_items.py wall_boards): INFN Milano
# "SiPM gamma-flash recovery" boards, ~12 x 8 cm, flat on an aluminium plate past each end of the bars, facing out of the
# arm. Their inputs (the blue micro-coax from the SiPMs) are on the edge towards the bars, the LEMO outputs on the far edge,
# each with a LEMO T on it (Dylan, 8 Dec: "put the lemo splitters on the detectors themselves"). At LNL all 20 bars are
# read: 2 boards at each end, 3 outputs per board, 5 of the 6 used. The plate's size and the board positions are read from
# the photos (+-30 %).
B_W, B_H, B_Z = 120.0, 80.0, W_V / 2 + 44          # board across the bars (t), along them (z), centre just past the enclosure's end
B_T = (-70.0, 70.0)                                 # board centres across the bars
B_R = NF.CUBE_S / 2 + 2 + 4 + 1.5                   # the boards' middle: on a 4 mm plate 2 mm outside the frame's end square
                                                    # (photo of 10 Jul 2026, the frame's short end seen from above: the boards sit
                                                    # on plates outside the square's profile). Before 10 Dec: within the wall's depth.
OUT_DT = (-35.0, -5.0, 25.0)                        # OUT1-OUT3 along the board's far edge
tw, tees_w, T_OUT = [], [], []          # T_OUT: the two outputs of each T (for the detail view)
for sz in (-1, 1):
    tw.append(box((B_R - 4, 0, sz * B_Z), (4, 2 * B_W + 70, B_H + 30), m="metal"))
    for tc in B_T:
        tw.append(box((B_R, tc, sz * B_Z), (3, B_W, B_H), m="pcb2"))
        for k, dt in enumerate(OUT_DT):
            if tc > 0 and k == 2:
                continue                            # the 6th output of an end is spare
            zc = sz * (B_Z + B_H / 2 + 5)
            tees_w += [cyl((B_R + 6, tc + dt, zc), 3.5, 10, 2, m="steel"), cyl((B_R + 6, tc + dt, zc + sz * 7), 3.5, 20, 1, m="steel")]
            T_OUT.append(((B_R + 6, tc + dt - 10, zc + sz * 7), (B_R + 6, tc + dt + 10, zc + sz * 7)))
grp("wall_boards", "Wall summing boards (2 at each end of the bars)", "walls", ["wall_boards", "wall_support"], "arm", tw, src="photo",
    layer=1, clash=True, dims="2 boards ~12 × 8 cm on an aluminium plate past each end of the bars, facing out of the arm, just outside the frame's end square (photos of 10 and 17 Jul 2026, ±30 %)",
    note="INFN Milano \"SiPM gamma-flash recovery\" boards, as at n_TOF: each sums 12 bar ends into 3 LEMO outputs of 4 bars. With 2 boards at "
         "each end all 20 bars are read: 5 outputs per end, 10 per wall. The blue micro-coax from the SiPMs come in on the edge towards the bars.")
grp("wall_tees", "LEMO Ts on the wall's board outputs", "cab", ["lemo_t"], "arm", tees_w, src="photo", layer=1, clash=False, sys=["det", "racks"],
    dims="one T on each of the 10 outputs", note="As at n_TOF, the splitters sit on the detector: each output leaves as two 16 ns LEMO cables, "
    "one to the digitizer and one to the 428F (Dylan, 8 Dec).")
# The black 3D-printed holders of the chambers, from the CAD of the n_TOF arms (mechanics/ntof_mechanics.json, parts
# "Staffa5" and "Staffa6", 10 Dec 2026). They are not blocks along the chamber's edges (as drawn here before 10 Dec,
# from the photo of 2 Jul) but flat plates in the two end planes of the box of wall planes, across the beam: at each of
# the four corners and at each end, one 10 mm L-shaped plate ("Staffa5", notched round the corner post) that takes the
# corners of the support plates of the two chambers meeting there, and a 4.7 mm plate on its inside ("Staffa6"). That
# is 16 plates, 2.9 kg. The photos along the n_TOF beam (2 Jul 2026, planning/model3d_ref/ntof_arms_along_beam_20260702.jpg,
# and the top view of 10 Jul) show the same black L-shaped plates at the four corners. They are corner pieces of the frame,
# shared by two neighbouring slots, so they are drawn once, in the frame (roll), in all four corners.
_MECH = json.loads((HERE.parent / "mechanics" / "ntof_mechanics.json").read_text())["parts"]


def cad_box(p, m):
    """A box of the CAD table (Geant4 frame of the n_TOF arms: beam +Y) in the lab frame of the LNL stand, beam position.
    The frame lies on its side with its long end downstream (ntof_frame.LONG_END): x = X, y = Z, z = -Y. This turn puts
    the chambers' support plates of the CAD at z = -220..+250 mm, where the model's turned chambers have theirs (MM_FLIP)."""
    lo, hi = p["lo_al"], p["hi_al"]
    return box(((lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2, -(lo[1] + hi[1]) / 2),
               (hi[0] - lo[0], hi[2] - lo[2], hi[1] - lo[1]), m=m)


hold = [cad_box(p, "bracket") for p in _MECH if p["kind"] == "bracket"]
_hz = sorted({round(-(p["lo_al"][1] + p["hi_al"][1]) / 2) for p in _MECH if p["kind"] == "bracket" and p["name"].startswith("Staffa5")})
grp("mm_brackets", "Black printed holders of the chambers (corner plates)", "mech", ["stand"], "roll", hold, src="cad",
    sys=["det", "stand"],
    dims=f"16 plates, 2.9 kg: at each corner and each end a 10 mm L-shaped plate (~13 × 19 cm, notched round the corner post) "
         f"and a 4.7 mm plate on its inside, in the planes across the beam at z = {_hz[0] / 10:+.1f} and {_hz[-1] / 10:+.1f} cm "
         "(CAD of the n_TOF arms, 10 Dec 2026)",
    note="As at n_TOF: the chambers' 8 mm support plates rest at their four corners on black 3D-printed plates, which bolt to the "
         "frame and to the wall planes. Each corner plate takes the corners of the two chambers that meet there, so all 16 stay "
         "in the frame even with two slots empty. The CAD's chambers are an earlier version than the v1.3 module drawn here; "
         "their support plates sit 15 mm to the side of the model's (the CAD's windows are 15 mm off the beam axis across the "
         "arm), so the drawn holders are 15 mm off the model's plate corners across the arm. The photos along the beam (2 Jul) "
         "and from above (10 Jul) show the same black corner plates.")

# ------------------------------------------------------------------------------------------------- the liquid bars
# PLACEHOLDER (Dylan, 10 Dec 2026: "Not sure yet, let's just do a placeholder for now"): bars or the sealed cell of
# liquid/CELL_DESIGN.md (PMTs along the beam) is not decided. The bars below hold the place, volume and depth.
# liquid/LIQUID_PLAN.md and test_items.py "bars": 55 x 55 x 8 cm of liquid per arm right behind the wall, in 2 bars
# (2" PMTs) or 3 bars (3" PMTs) of clear cast PMMA, 10 mm walls (LIQUID_PLAN; 3 mm is recommended by the Geant4 study,
# HANDOFF next step 3), a PMT at each end. The long side runs across the arm (t).
# With the n_TOF frame as the stand (mechanics/STAND_REUSE.md section 3) the PMTs run past the frame's corner posts. The
# liquid starts where its PMTs pass outside the posts (ntof_frame.liquid_start) and its face keeps the angle of 55 cm at
# 37.4 cm (ntof_frame.liquid_face). With the frame from the CAD (10 Dec 2026) that is where the liquid was planned.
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
    grp(f"bars_{cfg}", "Liquid calorimeter, PLACEHOLDER: acrylic bars", "calo", ["bars", "liquid", "fluor", "wrap", "grease"], "arm", sol,
        src="spec", layer=2, clash=True, only=[cfg],
        dims=f"{nb} bars per arm, inside {zin / 10:.1f} × {LW / 10:.1f} × 8 cm each; {LW / 10:.1f} × {LW / 10:.1f} × 8 cm = "
             f"{litres:.1f} L of liquid per arm; 10 mm acrylic",
        note="A placeholder (Dylan, 10 Dec 2026: not sure yet). Whether the liquid comes as bars (liquid/LIQUID_PLAN.md §5, "
             "drawn here) or as one sealed cell per arm with its PMTs along the beam (liquid/CELL_DESIGN.md) is not decided; the "
             "volume, the depth and the place behind the wall are what this drawing holds. Clear walls keep the light by total "
             "internal reflection. The long side runs across the arm, a PMT at each end. " + moved,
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

# test_items.py "plast": the n_TOF small plastics, 20 x 30 x 2 cm PVT, each with a fish-tail light guide and one 2" PMT on
# a 20 cm (short) edge (Dylan, 7 Dec 2026). At n_TOF there were 2 per arm, 20 cm across and 30 cm along the beam, side
# by side (MX17_Full_Geant SimConfig backscint_*), so the guides pointed along the beam. Here the bars are turned by 90
# degrees, 30 cm across the arm and 20 cm along the beam, so that the guides and PMTs leave sideways: along the beam the
# PMTs would reach +-47 cm (2 x 2: +-62 cm) and, in the cosmic position, hit the trestles' top rails at +-36 cm. Sideways
# they pass outside the frame's corner posts, as the liquid's do. With the frame from the CAD the plastics stay at their
# n_TOF depth, r = 414 mm (ntof_frame.plastics_start; 424 mm with the photo estimate of the frame).
# 4 per arm (all 8 plastics, Dylan 7 Dec) are a 2 x 2, each column's guides outwards; 3 or 2 per arm one column with the
# guides alternating. The guide length (110 mm) is a guess. slot1_feasibility/PLASTICS_COUNT.md compares the layouts.
NPA = int(max(QTY["plast"].values()) // 2)
P0 = NF.plastics_start(20.0, 29.0)
PU, PV, PG, LG = 300.0, 200.0, 3.0, 110.0       # across, along the beam, gap, light-guide length
ncol = 2 if NPA == 4 else 1
nrow = NPA // ncol
pl, pp = [], []
for j in range(ncol):
    tc = (j - (ncol - 1) / 2) * (PU + PG)
    for i in range(nrow):
        zc = (i - (nrow - 1) / 2) * (PV + PG)
        sg = (1 if tc > 0 else -1) if ncol == 2 else (1 if i % 2 == 0 else -1)
        pl.append(box((P0 + 10, tc, zc), (20, PU, PV), m="scint"))
        t1 = tc + sg * PU / 2
        pl.append(wedge((P0 + 10, t1, zc), (P0 + 10, t1 + sg * LG, zc), PV, 52, 20, m="acrylic"))
        pp += pmt_solids(t1 + sg * LG, P0 + 10, zc, 2, sg)
TEND = ncol * PU / 2 + (PG / 2 if ncol == 2 else 0) + LG + PMT[2]["Lg"] + PMT[2]["Lb"]
grp("plast", "Small plastic scintillators", "calo", ["plast", "plast_mount"], "arm", pl, src="spec", layer=2, clash=True,
    only=["plast"], dims=f"{NPA} per arm, 20 × 30 × 2 cm PVT turned 30 cm across the arm; "
                         f"{ncol * PU / 10 + (PG / 10 if ncol == 2 else 0):.1f} × {nrow * PV / 10 + (nrow - 1) * PG / 10:.1f} cm per arm; "
                         "a fish-tail light guide to one PMT on each 20 cm edge",
    note="The energy behind the walls and the SINGLE leg. The light guide and the PMT sit on a short (20 cm) edge of each bar "
         "(Dylan, 7 Dec). At n_TOF the bars ran 30 cm along the beam with the guides along the beam; here they are turned so "
         "that the PMTs leave sideways past the frame's corner posts and the lower arm still fits between the trestles in the "
         "cosmic position. With 4 per arm the toy gives ×3.0 the pairs with an energy on both legs of n_TOF's 2 per arm "
         "(slot1_feasibility/PLASTICS_COUNT.md).")
grp("pmts_plast", "2″ PMTs with bases", "calo", ["pmt2", "hv_pmt"], "arm", pp, src="data", layer=2, clash=True, only=["plast"],
    dims=f"1 per plastic ({2 * NPA} in all), Ø 58 mm, 205 mm long with the base (typical 2″ class)",
    anchors=dict(sig_l=(P0 + 10, -TEND, 0), sig_r=(P0 + 10, TEND, 0)))

# ------------------------------------------------------------------------------------------------- the stand
# The n_TOF arm frame on its side, on two new trestles (Dylan, 7 Dec 2026; mechanics/STAND_REUSE.md, mechanics/stand_reuse.py).
# Working assumption (Dylan, 10 Dec 2026): the frame comes to LNL as it is, still assembled with its four SiPM wall planes,
# and all of Stephan's Bosch order (OC26-0450) comes too. Its size is in mechanics/ntof_frame.py, from the CAD of the arms
# (10 Dec 2026): four 55 mm corner posts 679 mm over, 783 mm long. The CAD has no end squares, but the frame has them:
# all its profiles were joined with L brackets at the corners (Dylan, 10 Dec; photos of 10 and 22 Jul 2026). The squares
# sit on the ends of the posts; their profile is a guess (the posts' 55 mm). The long end points downstream, so that the
# short end's square clears the line's pumping branch upstream (ntof_frame.py). Between the beam days and the cosmic nights
# the whole frame turns by 90 degrees about the beam with the arms in it (Dylan, budget notes of 8 Dec 2026): its
# cross-section is square, so it sits on the trestles the same way after a quarter turn.
S, P, L, Z0 = NF.CUBE_S, NF.CUBE_P, NF.CUBE_L, NF.CUBE_Z0
EP = NF.END_P
h = S / 2 - P / 2
cube = [box((sx * h, sy * h, Z0), (P, P, L), m="profile") for sx in (-1, 1) for sy in (-1, 1)]
LB = NF.L_BRACKET
for zi, zo in NF.END_SQUARES:   # the frame's own end squares, on the ends of the posts, L brackets in their inner corners
    z = (zi + zo) / 2
    cube += [box((0, sy * h, z), (S - 2 * P, EP, EP), m="profile") for sy in (-1, 1)]
    cube += [box((sx * h, 0, z), (EP, S - 2 * P, EP), m="profile") for sx in (-1, 1)]
    cube += [box((sx * (S / 2 - P - LB / 2), sy * (S / 2 - P - LB / 2), z), (LB, LB, EP - 10), m="metal")
             for sx in (-1, 1) for sy in (-1, 1)]
zs_in, zs_out = NF.END_SQUARES[0]
zl_in, zl_out = NF.END_SQUARES[1]
grp("stand_frame", "n_TOF arm frame, on its side", "mech", ["stand"], "roll", cube, src="photo" if not NF.MEASURED else "cad",
    clash=True, support=True,
    dims=f"{S / 10:.1f} × {S / 10:.1f} cm over the posts, {P:.0f} mm posts {L / 10:.1f} cm long (CAD of the arms, 10 Dec 2026), "
         f"from {(Z0 - L / 2) / 10:.1f} to {(Z0 + L / 2) / 10:+.1f} cm along the beam (long end downstream); its own end squares "
         f"at {zs_in / 10:.1f} to {zs_out / 10:.1f} cm and {zl_in / 10:+.1f} to {zl_out / 10:+.1f} cm, joined with L brackets "
         f"(the squares' {EP:.0f} mm profile is a guess)",
    note="The frame that held the four arms around the vertical n_TOF beam, brought as it is, still assembled with its four "
         "SiPM wall planes (working assumption, Dylan 10 Dec 2026). On its side the beam is horizontal and its four slots are "
         "left, right, above and below the target. The arms sit in two opposite slots; the other two keep their wall planes. "
         "Between the beam days and the cosmic nights the whole frame turns by 90° about the beam with the arms, cables and gas "
         "lines on it (Dylan, 8 Dec), so the arms are not unbolted. The square frame sits on the trestles the same way after a "
         "quarter turn. How it is lifted and turned (a crane or hoist in the hall, or a turning jig) is still to ask (ask). "
         "The CAD has the four posts (one drawn, copied to the other corners) but not the end squares: all the profiles were "
         "joined with L brackets at the corners (Dylan, 10 Dec), and the photos of 10 and 22 Jul show the square at the "
         "short end. The long end points downstream: upstream, the line's pumping branch hangs below the axis 43–53 cm from "
         "the target (photo), where a square at the long end would be; the short end's square, at 31–36.5 cm, clears it.",
    label="n_TOF frame", lpos=(0, S / 2 + 120, zs_out))
# The two slots without an arm (above and below the target in the beam position). Dylan, 10 Dec 2026: "we'll probably
# remove those walls but keep mechanics if possible. Otherwise leave them and don't read out". So these slots keep the
# mechanics of their wall planes, from the CAD (the inner plate round its window, the outer plate and the bar frame of the
# +-Z planes, mechanics/ntof_mechanics.json), and lose the scintillator bars, the SiPMs and the summing boards. The wall
# planes are part of the box: the corner posts and the chambers' holders bolt to them, so they stay. If the bars cannot be
# taken out without opening the box, the walls stay whole and are not read out; they then weigh ~1-2 kg more each (the bars
# alone 0.8 kg) and carry their summing boards 5 cm further out (drawn before 10 Dec; 1 cm from the trestles in the cosmic position).


spare = [cad_box(p, "alu") for p in _MECH if p["kind"] in ("plate_in", "plate_out", "wallbar") and p["side"] in ("+Z", "-Z")]
_spare_kg = sum(p["mass_g"] for p in _MECH if p["kind"] in ("plate_in", "plate_out", "wallbar") and p["side"] in ("+Z", "-Z")) / 1e3
grp("walls_spare", "Empty wall planes of the two spare slots (bars out, mechanics kept)", "mech", ["stand"], "roll", spare, src="cad",
    clash=True,
    dims=f"2 wall planes without bars: inner plate round its window, outer plate and bar frame, {_spare_kg:.1f} kg in all "
         "(CAD of the n_TOF arms); 31.2–34.2 cm from the beam",
    note="Dylan, 10 Dec 2026: the two walls of the spare slots will probably be taken out, keeping their mechanics if possible; "
         "otherwise they stay whole and are not read out. Drawn here as the first case: the wall planes stay in the box (the "
         "corner posts and the chambers' holders bolt to them), without their scintillator bars, SiPMs and summing boards. "
         "Above and below the target in the beam position, left and right in the cosmic position.")
BP, BW = NF.BASE_P, NF.BASE_W
y_rail = -S / 2 - NF.SADDLE      # top face of the trestles' top rails: SADDLE below the frame, on two saddle blocks
y_top, y_floor = y_rail - BP / 2, FLOOR + 40 + BP / 2
Lleg, ym = (y_rail - BP) - (FLOOR + 40 + BP), (y_top + y_floor) / 2
base = []
for zt in NF.SUPPORT_Z:          # under the frame's two end squares
    base += [box((0, y_top, zt), (BW, BP, BP), m="profile"), box((0, y_floor, zt), (BW, BP, BP), m="profile")]
    base += [box((sx * h, -S / 2 - NF.SADDLE / 2, zt), (P, NF.SADDLE, BP), m="metal") for sx in (-1, 1)]
    for sx in (-1, 1):
        base.append(box((sx * (BW / 2 - BP / 2), ym, zt), (BP, Lleg, BP), m="profile"))
        lb, ang = math.hypot(Lleg, BW / 2 - 2 * BP), math.degrees(math.atan2(BW / 2 - 2 * BP, Lleg))
        base.append(box((sx * (BW / 4 - BP / 2), ym, zt), (BP, lb, BP), m="profile", rot=[0, 0, sx * ang]))
        base.append(box((sx * (BW / 2 - BP / 2), FLOOR + 20, zt), (60, 40, 60), m="dark"))
Lf, zm = NF.SUPPORT_Z[1] - NF.SUPPORT_Z[0] - BP, sum(NF.SUPPORT_Z) / 2
for sx in (-1, 1):
    base.append(box((sx * (BW / 2 - BP / 2), y_floor, zm), (BP, BP, Lf), m="profile"))
    base.append(box((sx * (BW / 2 - BP / 2), ym, zm), (BP, math.hypot(Lleg, Lf), BP), m="profile",
                    rot=[math.degrees(math.atan2(Lf, Lleg)), 0, 0]))
grp("stand_base", "Two trestles under the frame", "mech", ["stand", "survey"], "lab", base, src="guess", clash=True, support=True,
    dims=f"two A-frames of {BP:.0f} × {BP:.0f} profile, {BW / 10:.0f} cm wide, under the frame's end squares at "
         f"{NF.SUPPORT_Z[0] / 10:.1f} and {NF.SUPPORT_Z[1] / 10:+.1f} cm, the frame on two {NF.SADDLE:.0f} mm Al saddle blocks per trestle; "
         f"floor rails and a diagonal on each side; levelling feet; "
         f"beam at {BEAM_H / 1000:.1f} m",
    note="New: the only new mechanics of the stand (mechanics/STAND_REUSE.md §4). The space under the frame stays open: in the "
         "cosmic position the bottom arm hangs below the frame, between the trestles. A full rectangular base clashed with it. "
         "The upstream trestle sits flush with the outer face of the frame's short-end square, as far from the bottom arm as "
         "the pumping branch allows. The frame rests on Al saddle blocks under its two lower corners, so that the top rails "
         "pass under the summing boards of the bottom wall, which sit just outside the short-end square.",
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
# The line as photographed (Pierfrancesco's photo of 26 Oct 2026, x17_facility_search/lnl/pictures/
# LNL_beam_with_li_cu_hemi_target.png; read in lnl/target/TARGET_OPTIONS.md §18: the DN40 tube is 31 px for 38.1 mm, so
# ~1.23 mm/px at the line, +-20 %). Upstream of the Li: the grey tube and its KF clamp (the Geant4 model above), then a tee
# down at 24-27 cm whose elbow and bellows run back ~15-17 cm below the axis to a pump cross at 46-50 cm, which also
# hangs from a second tee of the line and goes on down to the pump; between the two tees a VAT gate valve, its actuator
# 21 cm up; the DN63 CF flange pair at 58-62 cm. Diameters from the DN40 / KF40 standards; the bellows and the black
# parts under the cross scaled from the photo. Below the photo's edge the pump is not seen.
PH_T1, PH_T2, PH_V = -255.0, -480.0, -375.0   # tee 1, tee 2 and the gate valve, along the beam (mm)
YB = -165.0                                     # the bellows' axis below the beam axis
grp("line_vac", "Pumping branch: tees, bellows, pump cross (photo)", "target", ["line"], "lab", [
    cyl((0, -70, PH_T1), 19.05, 140, 1, m="steel"), tube((0, -105, PH_T1), 19.05, 32, 18, 1, m="dark"),
    cyl((0, -140, PH_T1 - 5), 22, 45, 1, m="steel"), cyl((0, YB, (PH_T1 - 10 + PH_T2 + 55) / 2), 25, PH_T1 - 10 - PH_T2 - 55, 2, m="bellows"),
    tube((0, YB, PH_T2 + 60), 24, 40, 16, 2, m="alu"),
    cyl((0, -60, PH_T2), 19.05, 120, 1, m="steel"), tube((0, -112, PH_T2), 19.05, 40, 16, 1, m="alu"),
    cyl((0, -200, PH_T2), 27, 170, 1, m="steel"), cyl((0, YB, PH_T2 + 35), 22, 45, 2, m="steel"),
    tube((0, -290, PH_T2), 27, 48, 14, 1, m="alu"), cyl((0, -318, PH_T2), 44, 26, 1, m="dark"), cyl((0, -360, PH_T2), 38, 40, 1, m="dark"),
    cyl((0, (-385 + FLOOR) / 2, PH_T2), 20, -385 - FLOOR, 1, m="ghostmetal")],
    src="photo", clash=True,
    dims="a DN40 tee 25 cm upstream of the Li with an elbow and bellows ~16 cm below the axis to a pump cross 48 cm upstream; "
         "the cross hangs from a second tee and goes on down to the pump (below the photo's edge, drawn faint)",
    note="As on Pierfrancesco's photo of the LNL line (26 Oct 2026), scaled from the 38 mm tube (±20 %). The bellows passes "
         "~4 cm from the gas fittings of the lower arm in the cosmic position. Whether the test uses this line end, and where "
         "its pump stands, is to be asked.")
grp("line_valve", "VAT gate valve on the line (photo)", "target", ["line"], "lab", [
    box((0, 5, PH_V), (64, 90, 52), m="steel"), box((0, 5, PH_V), (66, 60, 20), m="vatlabel"),
    box((0, 100, PH_V), (30, 100, 30), m="steel"), cyl((0, 180, PH_V), 22, 65, 1, m="dark"),
    tube((0, 0, PH_V + 45), 19.05, 40, 16, 2, m="alu"), tube((0, 0, PH_V - 45), 19.05, 40, 16, 2, m="alu")],
    src="photo", clash=True, dims="DN40 gate valve 35–40 cm upstream of the Li, its pneumatic actuator to 21 cm above the axis",
    note="Between the two tees, as photographed. It closes the line; the fast-closing valve for a broken target window is a "
         "separate item.")
grp("line_air", "Forced-air line to the Cu cup (photo)", "target", ["holder"], "lab", [
    cyl((12, -45, -320), 3, 560, 2, m="copper"), cyl((12, -30, -40), 3, 30, 1, m="copper"),
    cyl((12, -15, -28), 3, 25, 2, m="copper")],
    src="photo", dims="a Ø 6 mm copper tube ~4.5 cm under the pipe, curling up to the cup",
    note="The photo shows a thin copper line under the pipe that curls up to the Cu cup. It is most likely the forced air that "
         "cools the dome from outside (Pierfrancesco, 23 Oct: \"the dome is cooled by forced air outside\"). Where its supply "
         "comes from is to be asked.")
grp("line_stand_photo", "The pipe's floor stand where it was photographed", "target", ["pipe_stand"], "lab", [
    box((0, (FLOOR - 40) / 2, -175), (40, -FLOOR - 40, 40), m="ghostred")], src="photo",
    dims="a 40 mm profile post from the floor to the KF clamp, 17 cm upstream of the Li (photo)",
    note="Drawn faint red: where the stand is on the photo, it goes through the lower arm. The plan moves it ≥ 27 cm upstream "
         "(the pipe support part, at 76 cm). Pierfrancesco thought it may only be dangling (26 Oct).")

# The hall around the photographed line. The beam comes from the right of the photo, so the camera looks towards -x (arm A's
# side). Beyond the line: open tiled floor, a covered cable trench running away from the line at about the target's z, and a
# painted block wall with conduits. Distances from the sizes of a chair (~4 m), a trolley (~3-5 m) and the wall's block
# courses (~4-6 m), with a phone camera's ~69 degree field of view: rough, +-30-50 %. On the camera's side a grey cabinet
# stands ~0.5 m from the line, ~0.6-1.0 m upstream. All drawn faint, in their own "Hall (photo)" system.
WALL_X = -4500.0
grp("hall_wall", "Back wall of the hall (photo, ±40 %)", "target", [], "lab", [
    box((WALL_X - 100, FLOOR + 1750, -500), (200, 3500, 8000), m="hallwall"),
    cyl((WALL_X + 40, FLOOR + 2350, -500), 25, 8000, 2, m="conduit"), cyl((WALL_X + 40, FLOOR + 2250, -500), 25, 8000, 2, m="conduit")],
    src="photo", sys="hall", dims=f"a painted block wall ~{-WALL_X / 1000:.1f} m from the line on arm A's side (±40 %)",
    note="Behind the line on the photo: a painted block wall with grey conduits, a cable tray and a CCTV camera. Its distance is "
         "estimated from the sizes of the chair and the trolley in front of it, so it is only a rough guide. Ask Pierfrancesco "
         "for a floor plan of the hall with the line end, or for a photo from the other side.", label="Hall wall (photo)",
    lpos=(WALL_X + 200, FLOOR + 2800, -500))
grp("hall_trench", "Covered cable trench in the floor (photo)", "target", [], "lab", [
    box(((WALL_X - 500) / 2, FLOOR + 1, 90), (-WALL_X - 500, 3, 370), m="trench")], src="photo", sys="hall",
    dims="~37 cm wide, from under the line to the wall, near the target's z (±0.3 m)",
    note="A strip of steel floor plates on the photo, running away from the line. It may be where cables can cross the floor.")
grp("hall_cab", "Grey cabinet next to the line (photo)", "target", [], "lab", [
    box((550, FLOOR + 575, -850), (500, 1150, 600), m="cabinet"), box((550, FLOOR + 1165, -850), (520, 30, 620), m="tray")],
    src="photo", sys="hall", clash=True, dims="~50 × 60 × 115 cm on the camera's side, ~0.6–1.0 m upstream (photo, place ±0.3 m)",
    note="A grey metal cabinet with a slotted cable duct on top, at the right edge of the photo, close to the camera. It stands "
         "on arm B's side of the line, upstream of the frame.")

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
   dims="Delta Elektronika SM 15-100, 0–15 V / 100 A at 5.4 V; ~2 U (the n_TOF photo shows the rented SM 35-45)", m="module", panel="lvpanel", face=dict(t="lv", n="SM 15-100"))
du("nim_psu", "NIM bin supply and fan tray", "trig", ["nimbin_dream"], 2.5, 2, src="photo", dims="~2 U, red front (photo)", panel="nimpsu", face=dict(t="nimpsu"),
   note="The power supply and fans under the NIM bin, as in the n_TOF photo.")

FEU_U0 = 13.0   # the FEU crate at the very top of the 20 U cabinet (Dylan, 7 Dec)
du("dream_net", "DREAM network card", "dream", ["dream_netcard", "dream_netcab"], FEU_U0 - 1, 1, src="photo", dims="1 U (place from Dylan, 7 Dec; size a guess)",
   panel="netpanel", face=dict(t="net"), note="Just under the FEU crate. The 4 FEUs and the TCM plug into it with the rack's own cables (Dylan, 8 Dec).",
   anchors=dict(net=0))
feu_cards = [(30, "feu")] * 4 + [(30, "tcm")]
du("feu_crate", "DREAM: FEU crate with 4 FEUs and the TCM", "dream",
   ["feu", "feu_spare", "tcm", "tcm_links", "feu_crate", "busy"], FEU_U0, 7, src="photo",
   dims="~7 U crate (photo; at n_TOF it held 8 FEUs); the 4 FEUs from the left, the TCM (a bare board) next to them, "
        "the other slots empty", cards=feu_cards, depth=300,
   note="The FEU front panels carry the M1 cable connectors, 16 each in two columns of 8 (photo of 29 Jun 2026: 8 FEUs and the "
        "orange TCM at n_TOF), so the FEU cables leave from the front of the rack, towards the arms. A chamber plane uses 8 of an "
        "FEU's 16 connectors. The spare FEU is kept out of the crate.", anchors=dict(cab=165))
FEU_CARDS = [so for so in GROUPS[-1]["solids"] if so.get("m") == "feu"]          # FEU 1-4, from the left


def feu_socket(card, row, col):
    """Lab point just in front of socket (row 0-7, column 0-1) of an FEU card (face on -x, rows from the top, as the page's FEU face)."""
    (cx, cy, cz_), (_, hc, _) = card["c"], card["s"]
    return (cx - card["s"][0] / 2 - 2, cy + hc / 2 - (51 + 28 * row), cz_ + (6 if col else -6))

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
ru("switch", "Network switch", "daq", ["switch", "eth"], 14, 1, dims="GiGaPlus S25-0802T, 10 ports (8 × 2.5 GbE + 2 × 10 GbE), a desktop unit on the shelf", anchors=dict(net=0), face=dict(t="switch"),
   sys=["racks", "daq"], note="Every network device of the set-up plugs in here; one cable goes on to the DAQ PC on its desk.")
ru("shelf", "Shelf: SiPM bias, current integrator, sensor logger", "walls", ["wall_bias", "current", "sc_logger"], 15, 3,
   src="guess", dims="3 U shelf", m="shelf", face=dict(t="shelf", n="SiPM bias|Current integrator|Sensor logger"))

# NIM modules. The DREAM rack's bin holds the N1081Bs (Dylan, 7 Dec); the main rack's bin the timer, the FIFOs and, if the
# HV comes as CAEN N1470 NIM modules (4 channels, 2 slots), the HV. A bin that cannot hold its modules gets a red extra bin.


def nim_bin(cfg, unit, u0, mods, gid, title, items):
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
    grp(gid, title, "trig", items, "lab", bins, src="data", only=[cfg],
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
        by = nim_bin(cfg, du, 4.5, [("n1081", "N1081B", 2)] * QTY["n1081"][cfg], f"nimbin_d_{cfg}", "NIM bin of the DREAM rack (N1081Bs)", ["nimbin_dream"])
        by2 = nim_bin(cfg, ru, 19, [("timer", "N93B", 1)] * QTY["timer"][cfg] + [("fifo", "428F", 1)] * QTY["fifo"][cfg]
                      + [("hv_mm", "N1470", 2)] * nhv[0] + [("hv_pmt", "N1470", 2)] * nhv[1], f"nimbin_r_{cfg}",
                      "NIM bin of the main rack (timer, FIFOs, HV)", ["nimbin"])
        GROUPS[-1]["note"] = (f"{QTY['timer'][cfg]} N93B, {QTY['fifo'][cfg]} 428F FIFOs and, if the HV comes as NIM modules, "
                              f"{nhv[0]} + {nhv[1]} N1470 (4 channels, 2 slots each). This bin is rented; the "
                              f"DREAM rack has its own (Dylan, 8 Dec). The HV may come as a CAEN mainframe instead. The DREAM rack's bin "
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
# The pure argon bottle (Dylan, 16 Dec 2026; test_items.py gas_ar): one more 50 L cylinder in the same stand, on the far side
# from the table, with its own regulator. Grey body and a dark-green shoulder band (argon's colour code, EN 1089-3), so it
# reads apart from the premix bottles.
AR = (GX - 150, FLOOR + 1560, GZ - 610)
grp("bottle_ar", "Pure argon bottle (flushing and utility)", "gas", ["gas_ar"], "lab", [
    cyl((AR[0], FLOOR + 740, AR[2]), 115, 1480, 1, m="bottlear", f=dict(t="bottle")), cyl((AR[0], FLOOR + 1400, AR[2]), 117, 120, 1, m="argon"),
    cyl((AR[0], FLOOR + 1530, AR[2]), 30, 100, 1, m="metal"), cyl((AR[0], FLOOR + 1560, AR[2] + 45), 14, 40, 2, m="brass"),
    cyl((AR[0], AR[1], AR[2] + 110), 32, 70, 2, m="metal"), cyl((AR[0], AR[1] - 45, AR[2] + 110), 8, 40, 1, m="brass"),
    cyl((AR[0] + 34, AR[1] + 40, AR[2] + 95), 22, 14, 0, m="gauge", f=dict(t="gauge", n="0–250 bar"))],
    src="data", clash=True, dims="50 L at 200 bar (10.6 m³), Ø 23 cm × 1.6 m with the valve; its regulator on top (size a guess)",
    note="To flush the chambers and the lines before the premix goes in, and for other uses at the line (Dylan, 16 Dec). "
         "It connects in place of a premix bottle.", label="Argon")
grp("gas_site", "Bottle stand and restraint", "gas", ["gas_site"], "lab", [
    box((GX - 300, FLOOR + 800, GZ - 350), (30, 1600, 1160), m="profile"),
    box((GX - 150, FLOOR + 1200, GZ - 350), (330, 30, 1140), m="chain"), box((GX - 150, FLOOR + 600, GZ - 350), (330, 30, 1140), m="chain")],
    src="guess", clash=True, dims="chain bracket for 3–4 bottles: the premix and the pure argon (place guess)")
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
grp("pc", "DAQ PC (DREAM and run control)", "dream", ["pc", "nic"], "lab", [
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
# Semi-transparent and out of the way (Dylan, 7 Dec): 2.6 m downstream, 1.5 m beyond arm A's side; the "Person" box hides him.
grp("person", "A person, 1.75 m", "log", [], "lab", [dict(k="person", c=[-1500, FLOOR, 2600], h=1750)], src="data", sys="scale",
    dims="for scale", note="Standing 2.6 m downstream of the target and 1.5 m to the side of arm A, drawn see-through.")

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
    route(f"lemo_{arm}", f"LEMO 16 ns cables to arm {arm}", "cab", ["lemo16", "lemo_t", "bnc_lemo", "mcx"],
          ("lab", "rack", "top"), ("arm", arm, "walls", "sig_dn"), [(1100, TRAY_Y, 0), (0, TRAY_Y + 150, 520)], 9,
          dims="half of the detector-to-rack LEMO cables (3.2 m each)",
          note="Every cable length assumes the rack within ~3 m of the stand. The arms move between the side and the top/bottom slots, so the bundle needs slack.")
    route(f"shv_{arm}", f"SHV cables to arm {arm}", "power", ["shv_mm", "shv_pmt", "wall_bias_cab"],
          ("lab", "rack", "front"), ("arm", arm, "mm", "hv"), [(1100, TRAY_Y - 100, -100), (0, TRAY_Y + 100, 480)], 6)
    cards = FEU_CARDS[0:2] if arm == "A" else FEU_CARDS[2:4]          # FEU X and FEU Y of the arm's chamber
    tz = sum(c["c"][2] for c in cards) / 2
    trunk_a = (cards[0]["c"][0] - 160, cards[0]["c"][1] - 60, tz)       # where the 16 cables of the arm join, in front of the crate
    fan = []
    for j, card in enumerate(cards):                                    # at the rack: one plug per used socket
        for k in range(8):
            s0 = feu_socket(card, k, 0)
            fan.append([("lab", None, s0), ("lab", None, (s0[0] - 45, s0[1], s0[2])), ("lab", None, trunk_a)])
    for i in range(16):                                                 # at the chamber: one cable to each MEC8 output
        fan.append([("arm", arm, "m1", "brk"), ("arm", arm, "m1", f"mecv{i}"), ("arm", arm, "m1", f"mec{i}")])
    route(f"feu_{arm}", f"FEU ↔ M1 cables, arm {arm} (16)", "dream", ["feu_cab"],
          ("lab", None, trunk_a), ("arm", arm, "m1", "brk"),
          [(900, -400, 300)] if arm == "B" else [(900, -750, 300), (0, -820, 150)], 8, m="feu",
          note="From the FEU front panels in the DREAM rack to the M1 cards, as at n_TOF (blue flat cables in the photo): the 16 cables "
               "of a chamber leave 8 sockets of each of its two FEUs, run as one bundle, and break out at the chamber's corner into "
               "one cable per MEC8 output.")
    ROUTES[-1]["fan"], ROUTES[-1]["fan_rad"] = fan, 2.2
# The gas in series (7 Dec): bottle 1's regulator -> flow controller; sensor 1 -> A; A's outlet sensor -> B; B's outlet
# sensor -> bubbler; bubbler -> exhaust. Fresh gas blue (also A -> B, which still feeds B), exhaust yellow.
bx, by, bz = BOT[0]
route("gas_feed", "Gas from the bottle to the flow controller", "gas", ["gas_tube"], ("lab", None, (bx, by - 65, bz + 110)),
      ("lab", "gas_flow", "inp"), [(bx + 150, FLOOR + 1100, bz + 400), (FX - 100, TY + 60, FZ - 250)], 4, m="gas", sys="gas",
      note="6 mm low-permeation tube from the regulator of the bottle in use. To change a bottle, this end moves to the other regulator.")
route("gasin_A", "Gas supply to chamber A", "gas", ["gas_tube"], ("lab", "gas_relief", "tee"), ("arm", "A", "gas_chin", "end"),
      [(FX + 150, TY + 40, SZ + 200), (TX + 450, FLOOR + 300, -500), (-900, -300, 300), (-500, 300, 480)], 4, m="gas", sys="gas",
      note="From the relief bubbler's tee on the table to chamber A's inlet valve. The tube leaves slack at the stand: the arm moves between slots.")
route("gas_relief_ex", "Relief bubbler outlet to the exhaust", "gas", ["gas_tube"], ("lab", "gas_relief", "out"), ("lab", "gas_vent", "vent"),
      [(LX, TY + 600, LZ - 100)], 3, m="gasex", sys="gas",
      note="Carries gas only when the relief opens; it joins the exhaust to the vent.")
route("gas_AB", "Gas from chamber A to chamber B (in series)", "gas", ["gas_tube"], ("arm", "A", "gas_chout", "end"), ("arm", "B", "gas_chin", "end"),
      [(-450, -300, -520), (-300, -1050, -250), (450, -1000, 300), (450, -300, 500)], 4, m="gas", sys="gas",
      note="The chambers are fed in series (Dylan, 7 Dec 2026): A's outlet, through sensor 2, feeds B. Parallel feeds are an upgrade.")
route("gasout_B", "Gas return from chamber B", "gas", ["gas_tube"], ("arm", "B", "gas_chout", "end"), ("lab", "gas_bubbler", "inp"),
      [(450, -500, -520), (0, -1050, -650), (-1100, -1000, -700), (FX + 150, TY + 300, BZ - 150)], 4, m="gasex", sys="gas",
      note="From sensor 3 on B's outlet back to the bubbler on the table.")
route("gas_ex", "Gas exhaust to the vent", "gas", ["gas_tube", "gas_site"], ("lab", "gas_bubbler", "out"), ("lab", "gas_vent", "vent"),
      [(FX, TY + 450, BZ + 100), (VENT[0] + 300, VENT[1] - 300, VENT[2])], 4, m="gasex", sys="gas",
      note="After the bubbler the gas goes to the hall extraction.")
route("dream_net", "DREAM network to the switch", "dream", ["switch"], ("lab", "dream_net", "net"),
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


# ------------------------------------------------------------------------------------------------- detector details
# Each detector on its own, with every connector and cable from the detector to the module it plugs into at the rack
# (Dylan, budget notes of 8 Dec: "for each detector in the 3D, a standalone version with full detail ... HV connection and
# the BNC connection ... BNC to LEMO adapter ... split to DAQ and logic routes ... make sure we're accounting"). The page
# shows one at a time ("Detector on its own"); the counts per detector, and the check against the item list, are
# test_items.py CHAINS. Drawn in the frame of arm B (x = r outwards from the beam, y = t, z along the beam): the camera
# looks from +x, the outside of the arm, and the rack end (modules facing +x) sits to the right, along +z. Cables to the
# rack are drawn short: the LEMO runs are 3.2 m and the SHV runs ~10 m. Connector sizes are standard (SHV, BNC, LEMO 00);
# the positions on the PMT bases are a guess; the bases have an SHV input and a BNC output (Dylan, 8 Dec).
DETAILS: list[dict] = []
CHAIN_IDS = {c["id"] for c in ITEMS["chains"]}


def detail(id, name, only, note, look=(1.0, 0.45, 0.55)):
    assert id in CHAIN_IDS, id
    d = dict(id=id, name=name, only=only, note=note, look=list(look), parts=[], labels=[])
    DETAILS.append(d)
    return d


def dpart(d, pid, name, sec, items, solids, *, src="guess", dims="", note="", cad=None):
    d["parts"].append(dict(id=f"d_{d['id']}_{pid}", name=name, sec=sec, items=items, frame="detail", det=d["id"], solids=solids,
                           src=src, dims=dims, note=note, only=d["only"], layer=0, clash=False, support=False, anchors={},
                           label=None, lpos=None, sys=["det"], cad=False, cadOf=cad))


def wire(pts, r, m):
    return dict(k="wire", pts=[[float(v) for v in q] for q in pts], r=r, m=m)


def dlabel(d, text, pos):
    d["labels"].append(dict(t=text, p=[float(v) for v in pos]))


def copy_solids(gid, dx=0.0):
    import copy
    g = next(x for x in GROUPS if x["id"] == gid)
    out = copy.deepcopy(g["solids"])
    for so in out:
        for key in ("c", "c0", "c1"):
            if key in so:
                so[key][0] += dx
    return out


def mod(c, slots, face, n=""):
    """A NIM module standing at the rack end, its front panel at x = c[0] + 122 facing +x (towards the camera)."""
    return box((c[0], c[1], c[2]), (245, 222, slots * SLOT - 2), m="nim" if face != "n1470" else "nimhv", f=dict(t=face, side="+x", n=n))


def path(a, b, out=70.0, via=()):
    """A cable from a to b: out of a along +x, through the via points, into b from +x."""
    return [a, (a[0] + out, a[1], a[2]), *via, (b[0] + out, b[1], b[2]), b]


def rack_end(d, z0, nin, *, split="fifo", hv="n1470", hv_items=("hv_pmt",), y0=0.0, sum428=False):
    """The modules at the rack for nin PMT signals: an HV module, a 428F (or LEMO Ts), a digitizer and an N1081B.
    Returns the input points: hv[i], sig[i] (front-panel points), and draws the two copies of each signal."""
    xf = 2.0                                   # just in front of the front panels
    zh, zf, zn, zd = z0, z0 + 60, z0 + (180 if sum428 else 120), z0 + 300
    if hv:
        dpart(d, "hvmod", "HV channels (as a CAEN N1470)", "power", list(hv_items), [mod((-122, y0 + 120, zh), 2, hv)], src="data",
              dims="NIM, 4 channels, SHV outputs; the HV may come as an LNL mainframe instead")
    hvp = [(xf, y0 + 120 + 111 - 80 - 32 * i, zh) for i in range(nin)]
    dig = box((-80, y0 - 160, zd), (160, 44, 160), m="module", f=dict(t="dig", side="+x", n="DIGITIZER"))
    dpart(d, "dig", "Digitizer (a desktop unit as drawn, or a V1742)", "daq", ["dig"], [dig], src="data",
          dims="CAEN DT5730-class, 8 inputs (MCX); or a V1742 in the VME crate")
    dpart(d, "n1081", "N1081B logic unit: the OR of the arm (one section)", "trig", ["n1081"], [mod((-122, y0 + 120, zn), 2, "n1081b")], src="data")
    sig, cp1, cp2 = [], [], []
    if split == "det":                          # split at the detector (BNC T on the base): two cables arrive per PMT
        pairs, mcx = [], []
        for i in range(nin):
            di = (2.0, y0 - 160 + 12 - 8 * (i % 4), zd - 60 + 16 * i)
            ni = (xf, y0 + 120 + 60 - 16 * i, zn - 6)
            pairs.append((di, ni))
            mcx.append(wire([(di[0] + 25, di[1], di[2]), (di[0] + 10, di[1], di[2]), di], 1.4, "adapter"))
        dpart(d, "mcx", "LEMO → MCX adapter cables at the digitizer inputs", "cab", ["mcx"], mcx, src="spec", note="Only if the digitizer has MCX inputs.")
        dlabel(d, "copy 1 → digitizer", (80, y0 - 110, zd)); dlabel(d, "copy 2 → N1081B OR", (80, y0 + 250, zn + 60))
        if hv:
            dlabel(d, "HV channel", (40, y0 + 250, zh - 20))
        return hvp, pairs
    if split == "fifo":
        dpart(d, "fifo", "Linear fan-in/fan-out 428F: one section per PMT", "trig", ["fifo"], [mod((-122, y0 + 120, zf), 1, "428f")], src="data",
              dims="NIM, 4 sections; a section takes one PMT and gives copies on its outputs",
              note="The PMTs are split by the fan-out, not by a T: the T halved the plastic amplitude at n_TOF and was replaced by a FIFO "
                   "on 17 Jul 2026. Unused outputs take a 50 Ω terminator.")
        for i in range(nin):
            yt = y0 + 120 + 111 - 26 - 50 * i
            sig.append((xf, yt, zf - 6)); cp1.append((xf, yt - 14, zf + 6)); cp2.append((xf, yt - 28, zf - 6))
        dlabel(d, "428F fan-out", (40, y0 + 270, zf))
    else:                                       # a LEMO T on the cable end (the wall ends, the γ monitor)
        tees = []
        for i in range(nin):
            c = (30, y0 + 200 - 30 * i, zf)
            tees += [cyl(c, 4.5, 22, 2, m="steel"), cyl((c[0] - 10, c[1], c[2]), 3.5, 20, 0, m="steel")]
            sig.append((c[0] + 12, c[1], c[2])); cp1.append((c[0], c[1], c[2] + 12)); cp2.append((c[0], c[1], c[2] - 12))
        dpart(d, "tee", "LEMO T connectors at the rack", "cab", ["lemo_t"], tees, src="data", dims="one input, two outputs; n_TOF's")
        dlabel(d, "LEMO T" + ("s" if nin > 1 else ""), (60, y0 + 240, zf - 40))
    w5, w2, mcx = [], [], []
    for i in range(nin):
        di = (2.0, y0 - 160 + 12 - 8 * (i % 4), zd - 60 + 16 * i)
        w5.append(wire(path(cp1[i], di, 40 + 6 * i, [(60 + 6 * i, cp1[i][1] - 40, zd - 40)]), 1.6, "lemo"))
        mcx.append(wire([(di[0] + 25, di[1], di[2]), (di[0] + 10, di[1], di[2]), di], 1.4, "adapter"))
        ni = (xf, y0 + 120 + 85 - 26 * i, zn - 60 - 6) if sum428 else (xf, y0 + 120 + 60 - 16 * i, zn - 6)
        w2.append(wire(path(cp2[i], ni, 30 + 5 * i, [(40 + 5 * i, (cp2[i][1] + ni[1]) / 2, (zf + zn) / 2)]), 1.6, "lemo"))
    dpart(d, "lemo5", "LEMO 00, 5 ns (1 m): copy 1 to the digitizer", "cab", ["lemo5"], w5, src="spec")
    dpart(d, "mcx", "LEMO → MCX adapter cables at the digitizer inputs", "cab", ["mcx"], mcx, src="spec", note="Only if the digitizer has MCX inputs.")
    if sum428:
        dpart(d, "fifo", "428F fan-in: sums the two ends of each segment (one unit per wall)", "trig", ["fifo"],
              [mod((-122, y0 + 120, zn - 60), 1, "428f")], src="data")
        w2 += [wire(path((xf, y0 + 120 + 70 - 50 * j, zn - 54), (xf, y0 + 120 + 60 - 16 * j, zn - 6), 30 + 6 * j), 1.6, "lemo") for j in range(4)]
        dlabel(d, "428F: segment sums", (60, y0 + 300, zn - 60))
    dpart(d, "lemo2", "LEMO 00, 2 ns (40 cm): copy 2 to the trigger logic" + (", and the 4 segment sums to the N1081B" if sum428 else ""),
          "cab", ["lemo2"], w2, src="spec")
    dlabel(d, "copy 1 → digitizer", (80, y0 - 110, zd))
    dlabel(d, "copy 2 → " + ("428F" if sum428 else "N1081B OR"), (80, y0 + 330 if sum428 else y0 + 250, zn + 60))
    if hv:
        dlabel(d, "HV channel", (40, y0 + 250, zh - 20))
    return hvp, sig


def pmt_end(d, k, top, sg, *, inch=2, gmon=False):
    """The connectors on the end of PMT k's base (top = the centre of the base's end face), pointing along y with sign sg:
    an SHV socket (HV in) and a BNC socket (anode out), a BNC -> LEMO adapter on the BNC. Returns the cable ends."""
    x, y, z = top
    shv_c, bnc_c = (x + 10, y + sg * 12, z - 13), (x - 10, y + sg * 12, z + 13)
    con = [cyl(shv_c, 6.5, 24, 1, m="steel"), cyl((x + 10, y + sg * 25, z - 13), 4.2, 3, 1, m="print"),
           cyl(bnc_c, 5.5, 24, 1, m="steel")]
    tee = [cyl((x - 10, y + sg * 31, z + 13), 5.5, 14, 1, m="steel"), cyl((x - 10, y + sg * 40, z + 13), 5.5, 34, 2, m="steel")]
    ad = []
    for e in (-1, 1):       # an adapter on each output of the T, pointing along the beam
        ad += [cyl((x - 10, y + sg * 40, z + 13 + e * 31), 4.8, 24, 2, m="adapter"), cyl((x - 10, y + sg * 40, z + 13 + e * 49), 3.2, 14, 2, m="dark")]
    nm = "γ monitor" if gmon else f"PMT {k + 1}"
    dpart(d, f"base{k}", f"{nm}: base connectors (SHV in, BNC out)", "calo", ["gmon" if gmon else ("pmt2" if inch == 2 else "pmt3")], con, src="guess",
          dims="SHV socket Ø 13 mm and BNC socket Ø 11 mm on the end of the base (Dylan, 8 Dec; their places on the base a guess)")
    if gmon:
        ad = [cyl((x - 10, y + sg * 36, z + 13), 4.8, 24, 1, m="adapter"), cyl((x - 10, y + sg * 54, z + 13), 3.2, 14, 1, m="dark")]
    else:
        dpart(d, f"bnct{k}", f"{nm}: BNC T on the base (the split, at the detector)", "cab", ["bnc_t"], tee, src="data",
              dims="BNC T, one plug and two sockets", note="Dylan, 8 Dec: the PMTs are split at the detector, as at n_TOF.")
    dpart(d, f"adapt{k}", f"{nm}: BNC → LEMO adapter" + ("" if gmon else "s on the T's two outputs"), "cab", ["bnc_lemo"], ad, src="data",
          dims="BNC plug to LEMO 00 socket, ~35 mm", note="Borrowed from n_TOF's small parts, as used there on the PMT bases.")
    if gmon:
        return (x + 10, y + sg * 26, z - 13), (x - 10, y + sg * 62, z + 13)
    return (x + 10, y + sg * 26, z - 13), ((x - 10, y + sg * 40, z + 13 - 57), (x - 10, y + sg * 40, z + 13 + 57))


def pmt_cables(d, k, shv_end, sig_end, hv_in, sig_in, sg, zmid, *, gmon=False):
    nm = "γ monitor" if gmon else f"PMT {k + 1}"
    lift = sg * (90 + 12 * k)
    hvw = [shv_end, (shv_end[0], shv_end[1] + lift, shv_end[2]), (shv_end[0] + 90 + 8 * k, shv_end[1] + lift, zmid - 60),
           (hv_in[0] + 60 + 8 * k, hv_in[1], hv_in[2]), hv_in]
    dpart(d, f"shv{k}", f"{nm}: SHV cable to the HV channel (~10 m, drawn short)", "power", ["shv_pmt"], [wire(hvw, 2.8, "hvcable")], src="spec")
    if gmon:
        sgw = [sig_end, (sig_end[0], sig_end[1] + lift, sig_end[2]), (sig_end[0] + 110 + 8 * k, sig_end[1] + lift, zmid),
               (sig_in[0] + 70 + 8 * k, sig_in[1], sig_in[2]), sig_in]
        dpart(d, f"l16_{k}", f"{nm}: LEMO 00, 16 ns (3.2 m, drawn short) to the rack", "cab", ["lemo16"], [wire(sgw, 1.7, "lemo")], src="spec")
        return
    ws = []
    for j, (a, b) in enumerate(zip(sig_end, sig_in)):     # copy 1 to the digitizer, copy 2 to the N1081B OR
        out = (a[0], a[1], a[2] + (-30 if j == 0 else 30))
        ws.append(wire([a, out, (a[0] + 60 + 8 * k + 20 * j, a[1] + lift, zmid + 40 * j), (b[0] + 70 + 8 * k + 10 * j, b[1], b[2]), b], 1.7, "lemo"))
    dpart(d, f"l16_{k}", f"{nm}: two LEMO 00 cables, 16 ns (3.2 m, drawn short): to the digitizer and to the N1081B OR", "cab", ["lemo16"], ws, src="spec")


# --- one small plastic with its PMT (as on arm B in the beam position: the guide and PMT leave along t, here up)
d = detail("plast", "Small plastic with its PMT", ["plast"],
           "One of the small plastics behind a wall, with its PMT and every connection to the rack: the HV comes in on an SHV "
           "cable, and the anode is split at the detector by a BNC T on the base (as at n_TOF): a BNC → LEMO adapter on each "
           "of its outputs takes one copy on a 16 ns LEMO cable to the digitizer and the other to the N1081B OR of the arm.")
dpart(d, "bar", "Plastic scintillator 20 × 30 × 2 cm with its fish-tail light guide", "calo", ["plast"],
      [box((0, 0, 0), (20, 300, 200), m="scint"), wedge((0, 150, 0), (0, 260, 0), 200, 52, 20, m="acrylic")], src="spec",
      dims="20 × 30 × 2 cm PVT; light guide ~11 cm (guess) to the 2″ PMT on the 20 cm edge")
dpart(d, "pmt", "2″ PMT with its base", "calo", ["pmt2"], pmt_solids(260, 0, 0, 2, 1), src="data", dims="Ø 58 mm, 205 mm with the base (typical 2″ class)")
hvp, sigp = rack_end(d, 650, 1, split="det", y0=300)
e_hv, e_sig = pmt_end(d, 0, (0, 465, 0), 1)
pmt_cables(d, 0, e_hv, e_sig, hvp[0], sigp[0], 1, 450)
dlabel(d, "SHV (HV in)", (40, 470, -90)); dlabel(d, "BNC T + 2 BNC → LEMO adapters", (-40, 540, 110))
dlabel(d, "LEMO 16 ns, 3.2 m", (140, 650, 420)); dlabel(d, "SHV, ~10 m", (120, 520, 300))

# --- a liquid bar with its two PMTs, for each liquid set-up
for cfg, inch in (("liq2", 2), ("liq3", 3)):
    G = LIQ_GEO[cfg]
    pm = PMT[inch]
    LW, zo = G["LW"], G["span"] / (2 if cfg == "liq2" else 3)
    d = detail(cfg, f"Liquid bar with its two {inch}″ PMTs", [cfg],
               f"One acrylic bar of the liquid calorimeter ({'2' if cfg == 'liq2' else '3'} per arm) with a PMT at each end and every "
               "connection to the rack. Each PMT has its own SHV cable and its own signal chain: a BNC T on the base splits it at "
               "the detector, and two BNC → LEMO adapters and two 16 ns LEMO cables take the copies to the digitizer and the N1081B OR.")
    dpart(d, "bar", "Acrylic bar filled with liquid scintillator", "calo", ["bars", "liquid"],
          [box((0, 0, 0), (LD + 2 * AC, LW + 2 * AC, zo), m="acrylic"), box((0, 0, 0), (LD, LW, zo - 2 * AC - 2), m="liquid")], src="spec",
          dims=f"inside 8 × {LW / 10:.0f} × {(zo - 2 * AC) / 10:.1f} cm, 10 mm acrylic walls")
    dpart(d, "pmt", f"{inch}″ PMTs with their bases", "calo", ["pmt2" if inch == 2 else "pmt3"],
          pmt_solids(LW / 2 + AC, 0, 0, inch, 1) + pmt_solids(-(LW / 2 + AC), 0, 0, inch, -1), src="data",
          dims=f"Ø {2 * pm['rb']:.0f} mm, {pm['Lg'] + pm['Lb']:.0f} mm with the base")
    yend = LW / 2 + AC + pm["Lg"] + pm["Lb"]
    hvp, sigp = rack_end(d, 700, 2, split="det", y0=0)
    for k, sg in ((0, 1), (1, -1)):
        e_hv, e_sig = pmt_end(d, k, (0, sg * yend, 0), sg, inch=inch)
        pmt_cables(d, k, e_hv, e_sig, hvp[k], sigp[k], sg, 480)
    dlabel(d, "PMT 1: SHV in, BNC out", (60, yend + 60, -40)); dlabel(d, "PMT 2: SHV in, BNC out", (60, -yend - 60, -40))

# --- the γ monitor (its pulse is large, so a LEMO T splits it, as the wall ends)
d = detail("gmon", "γ monitor", None,
           "The γ-yield monitor (a BaF₂ crystal on its PMT) and its connections. Its PMT is wired as the others, but its large "
           "pulse is split by a LEMO T at the rack: one copy to the digitizer (or a self-triggered unit), one to an N1081B scaler.")
dpart(d, "det", "γ monitor: BaF₂ crystal on its PMT", "target", ["gmon"],
      [cyl((0, 0, 0), 45, 20, 1, m="crystal")] + pmt_solids(10, 0, 0, 2, 1), src="guess", dims="Pierfrancesco's BaF₂, 2 cm thick (size of the crystal a guess)")
hvp, sigp = rack_end(d, 600, 1, split="t", y0=250)
e_hv, e_sig = pmt_end(d, 0, (0, 215, 0), 1, gmon=True)
pmt_cables(d, 0, e_hv, e_sig, hvp[0], sigp[0], 1, 400, gmon=True)

# --- a SiPM wall: 10 LEMO outputs (5 segments x the two ends of the bars), each split by a T on its board (Dylan, 8 Dec)
d = detail("wall", "SiPM wall", None,
           "One SiPM wall with its boards: all 20 bars are read, summed by 4 into 5 segments at each end of the bars by two "
           "boards per end, so 10 LEMO outputs per wall. A LEMO T sits on each output, on the board, as at n_TOF: one 16 ns "
           "cable goes to the digitizer and one to a 428F section that sums the two ends of a segment for the wall OR "
           "(5 of the N1081B section's 6 inputs). A bias cable feeds the boards.", look=(1.0, 0.5, 0.25))
xw = W0 + WD / 2
dpart(d, "wall", "SiPM wall: 20 bars, all read", "walls", ["walls"], copy_solids("walls"), src="geant",
      dims="62 × 62 × 3.5 cm enclosure; 20 bars 3 × 25 × 500 mm along the beam")
dpart(d, "boards", "Summing boards, 2 at each end of the bars (10 LEMO outputs)", "walls", ["wall_boards"], copy_solids("wall_boards"), src="photo",
      dims="~12 × 8 cm each on an aluminium plate (photos of 17 Jul 2026)", note="3 outputs per board of 4 bars each: 5 of an end's 6 are used.")
dpart(d, "tees", "LEMO T on each output (10), on the boards", "cab", ["lemo_t"], copy_solids("wall_tees"), src="photo", dims="one input, two outputs; n_TOF's")
ZR, y0, xf = 1000.0, 150.0, 2.0
zf, zn, zd = ZR + 60, ZR + 200, ZR + 340
f428 = [mod((-122, y0 + 120, zf + SLOT * u), 1, "428f") for u in range(2)]
dpart(d, "fifo", "428F fan-ins: 5 sections sum the two ends of each segment", "trig", ["fifo"], f428, src="data",
      dims="NIM, 4 sections each: the wall takes 5 sections, over two units")
dpart(d, "n1081", "N1081B logic unit: the wall OR (one section, 5 of its 6 inputs)", "trig", ["n1081"], [mod((-122, y0 + 120, zn), 2, "n1081b")], src="data")
digs = [box((-80, y0 - 160 - 60 * u, zd), (160, 44, 160), m="module", f=dict(t="dig", side="+x", n="DIGITIZER")) for u in range(2)]
dpart(d, "dig", "Digitizer inputs (10 per wall: two 8-channel desktop units as drawn)", "daq", ["dig"], digs, src="data",
      dims="CAEN DT5730-class, 8 inputs (MCX) each; 40 channels for the test")
dpart(d, "bias", "SiPM bias supply (both walls)", "walls", ["wall_bias"], [box((-80, -350, ZR), (160, 80, 220), m="module", f=dict(t="bias", side="+x", n="SiPM BIAS 54 V"))],
      src="guess", dims="~54 V, ~0.2 mA per wall (INFN Roma's supply, to ask)")
dpart(d, "biascab", "Bias cable, supply to the wall's boards", "walls", ["wall_bias_cab"],
      [wire([(2, -350, ZR - 60), (80, -350, ZR - 100), (120, -420, 300), (B_R + 60, -260, -B_Z), (B_R + 3, -200, -B_Z)], 2.5, "hvcable")], src="guess")
# the outputs in segment order: end (z < 0 first), then t; segment j has its two ends in outputs j (z < 0) and 5 + j (z > 0)
outs = sorted(T_OUT, key=lambda o: (o[0][2] > 0, o[0][1]))
c1, c2, mcx, sums = [], [], [], []
for i, (o1, o2) in enumerate(outs):
    j, e = i % 5, i // 5                                 # segment, end
    di = (xf, y0 - 160 - 60 * (i // 8), zd - 63 + 18 * (i % 8))
    fi = (xf, y0 + 120 + 111 - 26 - 50 * (j % 4) - 14 * e, zf + SLOT * (j // 4) - 6)
    zt = o1[2]
    c1.append(wire(path(o1, di, 60 + 5 * i, [(420 + 8 * i, o1[1] - 30, zt + (40 if zt > 0 else -40)), (300 - 6 * i, -60 - 6 * i, 650 + 10 * i)]), 1.6, "lemo"))
    c2.append(wire(path(o2, fi, 40 + 5 * i, [(440 + 8 * i, o2[1] + 30, zt + (60 if zt > 0 else -60)), (320 - 6 * i, 420 + 6 * i, 650 + 10 * i)]), 1.6, "lemo"))
    mcx.append(wire([(di[0] + 25, di[1], di[2]), (di[0] + 10, di[1], di[2]), di], 1.4, "adapter"))
for j in range(5):
    so = (xf, y0 + 120 + 111 - 26 - 50 * (j % 4) - 28, zf + SLOT * (j // 4) + 6)
    ni = (xf, y0 + 120 + 85 - 28 * j, zn - 6)
    sums.append(wire(path(so, ni, 30 + 6 * j), 1.6, "lemo"))
dpart(d, "l16a", "LEMO 00, 16 ns (3.2 m, drawn short): copy 1 of each output to the digitizer (10)", "cab", ["lemo16"], c1, src="spec",
      note="All 40 cables of the two walls the same length.")
dpart(d, "l16b", "LEMO 00, 16 ns (3.2 m, drawn short): copy 2 of each output to the 428F (10)", "cab", ["lemo16"], c2, src="spec",
      note="The top and bottom ends of a segment go into one 428F section.")
dpart(d, "mcx", "LEMO → MCX adapter cables at the digitizer inputs", "cab", ["mcx"], mcx, src="spec", note="Only if the digitizer has MCX inputs.")
dpart(d, "lemo2", "LEMO 00, 2 ns (40 cm): the 5 segment sums to the N1081B wall OR", "cab", ["lemo2"], sums, src="spec")
dlabel(d, "10 outputs, a T on each", (B_R + 80, 200, B_Z + 140)); dlabel(d, "bias in", (B_R + 60, -240, -B_Z - 60))
dlabel(d, "copy 1 → digitizer", (80, y0 - 260, zd)); dlabel(d, "copy 2 → 428F: segment sums", (80, y0 + 330, zf))
dlabel(d, "N1081B wall OR", (80, y0 + 300, zn + 40))

# --- a Micromegas chamber: 2 SHV, 16 FEU cables to 2 FEUs, TCM and network links, LV, gas
d = detail("mm", "Micromegas chamber", None,
           "One chamber as on arm B (turned by 180° in its plane), seen from behind: the SHV box takes two SHV cables (drift and "
           "resistive strips; the mesh is at ground), the 4 M1 cards give 16 MEC8 outputs to two FEUs (X and Y), and each FEU "
           "has an Ethernet link to the TCM, a network cable to the DREAM network card and a low-voltage cable, all on the DREAM rack.", look=(1.0, 0.35, 0.45))
dpart(d, "ch", "Micromegas chamber (CEA CAD v1.3)", "mm", ["mmA", "mmB"], copy_solids("mm"), src="cad", cad="mm",
      dims="window 44 × 44 cm, support plate 47 × 47 cm, 5 cm deep")
dpart(d, "m1", "M1 multiplexing cards (4)", "mm", ["m1_cern", "m1_ital"], copy_solids("m1"), src="cad", cad="m1")
dpart(d, "gas", "Gas inlet and outlet fittings", "gas", ["gas_valves", "sc_cells"], copy_solids("gas_chin") + copy_solids("gas_chout"), src="guess")
hv_mod = box((-122 + 260, 120, 760), (245, 222, 2 * SLOT - 2), m="nimhv", f=dict(t="n1470", side="+x"))
dpart(d, "hvmod", "HV channels: drift (negative) and resistive strips (positive)", "power", ["hv_mm"], [hv_mod], src="data",
      dims="as drawn an N1470; the plan is a 4-channel CAEN unit with both polarities (DT1471ET class) or LNL's mainframe")
sx = (R0 + 27.11, 234.0, 302.0)
dpart(d, "shv", "SHV cables: drift and resistive strips (~10 m, drawn short)", "power", ["shv_mm"],
      [wire([(sx[0], ty, sx[2]), (sx[0], ty, sx[2] + 60), (sx[0] + 150 + 20 * j, 260 + 20 * j, 500), (262 + 60, 200 - 32 * j, 760), (262, 200 - 32 * j, 760)], 2.8, "hvcable")
       for j, ty in enumerate((234.0, 217.0))], src="spec")
FX0 = 300.0
feus = [box((FX0, 0, 960 + 40 * j), (240, 280, 30), m="feu", f=dict(t="feu", side="+x", n=n)) for j, n in enumerate(("X", "Y"))]
dpart(d, "feu", "FEUs: one per plane (X and Y)", "dream", ["feu"], feus, src="photo",
      dims="512 channels each; 16 connectors in two columns of 8, of which one plane of a chamber uses 8")
fc = []
for plane, (j, starts) in enumerate(((0, [(XB, tc + o, 266.0) for tc in (90.0, -93.1) for o in (-67.5, -22.5, 22.5, 67.5)]),
                                     (1, [(XB, 266.0, zc + o) for zc in (-90.0, 93.2) for o in (-67.5, -22.5, 22.5, 67.5)]))):
    for i, a in enumerate(starts):
        b = (FX0 + 122, 140 - 51 - 28 * i, 960 + 40 * j - 6)
        fc.append(wire([a, (a[0] + 40, a[1], a[2] + 20 if j == 0 else a[2]), (a[0] + 120 + 4 * i, a[1] * 0.5 + 60 * j, 650 + 10 * i),
                        (b[0] + 60, b[1], b[2]), b], 2.2, "feucable"))
dpart(d, "feucab", "FEU ↔ M1 cables, MEC8, 1.5 m (16 per chamber)", "dream", ["feu_cab"], fc, src="spec",
      note="8 X cables from the cards on one edge, 8 Y cables from the other. The FEUs must sit within 1.5 m of the chamber.")
tcm = box((FX0, -40, 1090), (240, 200, 4), m="pcb")
dpart(d, "tcm", "TCM (trigger and clock module)", "dream", ["tcm"], [tcm], src="photo", dims="a bare board in the FEU crate")
sw = box((FX0 - 120, -260, 1010), (240, 44, 220), m="module", f=dict(t="net", side="+x"))
lvb = box((FX0 - 120, -360, 1010), (240, 88, 220), m="lvpanel", f=dict(t="lv", side="+x"))
dpart(d, "sw", "DREAM network card (rack unit)", "dream", ["dream_netcard"], [sw], src="photo")
dpart(d, "lv", "DREAM low-voltage supply", "power", ["lv"], [lvb], src="data")
eth, net, lvc = [], [], []
for j in range(2):
    a = (FX0 + 122, -118, 960 + 40 * j)
    eth.append(wire([a, (a[0] + 40, a[1], a[2]), (a[0] + 40, -60, 1090), (FX0 + 122, -60 + 10 * j, 1090)], 2.0, "ethcable"))
    net.append(wire([(a[0], a[1] + 8, a[2] + 6), (a[0] + 60, a[1] + 8, a[2] + 6), (a[0] + 60, -250, 1010 - 30 + 20 * j), (FX0 + 2, -250, 1010 - 30 + 20 * j)], 2.0, "ethcable"))
    lvc.append(wire([(a[0], 128, a[2]), (a[0] + 80, 128, a[2]), (a[0] + 90, -330, 1060), (FX0 + 2, -350 + 10 * j, 1060)], 2.4, "lvcable"))
dpart(d, "tcml", "TCM ↔ FEU links (Ethernet)", "dream", ["tcm_links"], eth, src="spec", note="Plain Ethernet cables; they come with the FEUs.")
dpart(d, "eth", "Network cables, FEU to the DREAM network card", "dream", ["dream_netcab"], net, src="spec", note="Inside the DREAM rack; they come with it.")
dpart(d, "lvcab", "Low-voltage cables, supply to the FEUs", "power", ["lv_cab"], lvc, src="spec")
dlabel(d, "SHV box: drift, strips", (sx[0] + 40, 300, sx[2] + 60)); dlabel(d, "mesh at ground: no cable", (R0 + 60, -180, -260))
dlabel(d, "16 MEC8 outputs", (XB + 60, 300, -60)); dlabel(d, "FEU X, FEU Y", (FX0 + 160, 180, 980))
dlabel(d, "TCM", (FX0 + 170, 70, 1090)); dlabel(d, "network card", (FX0 + 40, -230, 1130)); dlabel(d, "LV", (FX0 + 40, -330, 1130))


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
    for g in GROUPS + ROUTES + [p for d in DETAILS for p in d["parts"]]:
        its = g["items"]
        for v in (its.values() if isinstance(its, dict) else [its]):
            bad = [i for i in v if i not in ids]
            assert not bad, f"{g['id']}: unknown items {bad}"
    cov = coverage()
    d = dict(frame="lab: x right looking downstream, y up, z along the beam; mm; origin at the target", beam_h=BEAM_H,
             groups=GROUPS, routes=ROUTES, details=DETAILS, coverage=cov, systems=SYSTEMS,
             desk=[DKX, FLOOR + DH, DKZ], panel=[TX, TY + 200, TZ], mm_r0=R0, mm_flip=MM_FLIP,
             cad=json.loads((OUT / "mx17_mesh.json").read_text(encoding="utf-8")) if (OUT / "mx17_mesh.json").exists() else None,
             sources=dict(geant="Geant4 as-built geometry (MX17_Geant) or the Geant4 beam-line model",
                          spec="a number in the item list or the liquid plan", data="a standard size or a datasheet",
                          guess="no number yet: a place-holder", cad="the CEA CAD of the module"))
    (OUT / "model3d.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    for c in CFGS:
        print(f"{c}: {len(cov[c]['drawn'])} items drawn, {len(cov[c]['missing'])} not drawn: {', '.join(cov[c]['missing'])}")
    print(f"{len(GROUPS)} groups, {len(ROUTES)} routes -> out/model3d.json")


if __name__ == "__main__":
    main()
