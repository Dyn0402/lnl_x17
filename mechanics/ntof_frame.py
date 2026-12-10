"""The n_TOF arm frame, as the LNL stand reuses it: the one place for its size (plain Python, no CAD library needed).

Used by mechanics/stand_reuse.py (the CadQuery concept), planning/model3d.py (the 3D model of the page),
planning/test_items.py and slot1_feasibility/plastics_count.py.

Since 10 Dec 2026 the numbers come from Pierfrancesco's CAD of the four arms (mechanics/CAD_INVENTORY.md section 2.1),
through the table of its passive mechanics, mechanics/ntof_mechanics.json (made by mechanics/ntof_mechanics.py). Before
that they were estimates from the photos of 2-22 Jul 2026: an 800 mm cube of 40 mm profile.

What the CAD shows:
  - The four SiPM wall planes form a box round the beam. Each wall plane is 620 mm along the beam and 569 mm across,
    with its front 312 mm and its back 342 mm from the beam.
  - The frame's corner posts are square 55 x 55 mm profile, in the corners between the wall planes, 284-340 mm from the
    beam. The CAD holds one of them; the corners were square (Dylan, 10 Dec 2026), so the post is copied to all four.
  - The posts are 783 mm long and not centred on the target: they reach 475 mm to one side of it and 308 mm to the
    other. At n_TOF the long end stood on the floor.
  - The end squares that join the posts are not in the CAD. Dylan, 10 Dec 2026: all the profiles of the frame were joined
    with L brackets at the corners, and the photos of 10 and 22 Jul 2026 show the square at the short end (the top at
    n_TOF), with its L brackets and the wall's summing boards on plates outside it.
Working assumption (Dylan, 10 Dec 2026): the frame comes to LNL as it is, still assembled with its four SiPM wall planes,
and the whole of Stephan's Bosch order (OC26-0450) comes too. So the LNL stand is this frame, unchanged, on two new
trestles:
  - its own two end squares, on the ends of the posts, of the posts' profile (a guess: the size of the end squares'
    profile is not measured), joined with L brackets;
  - the long end DOWNSTREAM. Upstream of the target the LNL line's pumping branch hangs below the axis 43-53 cm away
    (photo of 26 Oct 2026, +-20 %, planning/model3d.py line_vac). A square at the long end (47.5-53 cm) would hit it, while
    the short end's square (31-36.5 cm) clears it. Downstream nothing is in the way.
  - the trestles carry the two end squares. The upstream one sits flush with the short end's square, because the bottom
    arm hangs between the trestles in the cosmic position (its liquid housing reaches about 31.5 cm along the beam).
Until 10 Dec (afternoon) the plan had new squares of 45 x 45 profile on short extensions of the posts, at -57.5 and
+47.5 cm, with the long end upstream. Knowing that the frame has its own squares, those are no longer needed.
So the frame is much tighter than the photo estimate: 680 mm across instead of 800 mm. The PMTs that run across an arm
behind the wall therefore clear the posts with the liquid where it was planned (37.4 cm), and the clash of
mechanics/STAND_REUSE.md section 3 is gone.
"""
import json
import math
from pathlib import Path

_D = json.loads((Path(__file__).resolve().parent / "ntof_mechanics.json").read_text())["derived"]

CUBE_S = 2 * _D["post_out"]                     # outer size across the beam, over the posts: 679 mm (CAD)
CUBE_P = _D["post_out"] - _D["post_in"]         # post profile: 55 mm (CAD)
CUBE_L = _D["post_y"][1] - _D["post_y"][0]      # post length along the beam: 783 mm (CAD)
LONG_END = +1                                   # +1: the posts' long end downstream at LNL (see above); -1: upstream (n_TOF file)
CUBE_Z0 = LONG_END * abs(_D["post_y"][0] + _D["post_y"][1]) / 2   # middle of the posts along the beam: +84 mm (downstream)
POST_Z = (CUBE_Z0 - CUBE_L / 2, CUBE_Z0 + CUBE_L / 2)   # the posts' ends: -308 and +475 mm
WALL_FRONT = _D["wall_front"]                   # front of the SiPM wall planes (inner plate), mm from the beam: 312 (CAD)
WALL_BACK = _D["wall_back"]                     # back of the SiPM wall planes (outer plate), mm from the beam: 342 (CAD)
WALL_W = _D["wall_y"][1] - _D["wall_y"][0]      # wall plane along the beam: 620 mm (CAD); across the arm 2 x wall_half_width
WALL_ACROSS = 2 * _D["wall_half_width"]         # 569 mm (CAD)
FRAME_OUT = max(_D["post_out"], WALL_BACK)      # what a PMT running across the arm must pass outside of
MEASURED = True                                 # from the CAD (posts and wall planes), filled in by symmetry
SOURCE = "CAD of the n_TOF arms, 10 Dec 2026; end squares with L brackets (Dylan, 10 Dec; profile size a guess)"

BASE_W = 1300.0         # trestle width: the bottom arm's PMTs (out to |x| ~ 0.56 m with 3" PMTs) pass inside the legs
BASE_P = 45.0           # trestle profile

# The frame's own end squares (Dylan, 10 Dec 2026: all profiles joined with L brackets at the corners): on the ends of
# the posts, the same footprint as the posts. Their profile is not measured: we take the posts' 55 mm (guess, ask).
# The CAD's wall planes reach 1.9 mm past the posts' short end (309.8 against 307.9 mm); at n_TOF the square sat there,
# so the walls end at the square in reality, and the model starts the square at the walls' end.
END_P = CUBE_P
WALL_END = max(_D["wall_y"][1], 310.0)          # the walls' end: CAD 309.8 mm, the measured enclosure 620 mm long (model3d.py)
_E0 = lambda z: max(abs(z), WALL_END + 1.0)       # 1 mm past the walls' end: the walls end at the square (contact, not overlap)
END_SQUARES = tuple((sg * _E0(z), sg * (_E0(z) + END_P))      # (inner face, outer face), mm from the target
                    for z, sg in ((POST_Z[0], -1), (POST_Z[1], 1)))
L_BRACKET = 45.0        # an L bracket in each inner corner of an end square (size a guess, Bosch die-cast class)
# Where the two trestles carry the frame: under the short end's square, flush with its outer face (the bottom arm hangs
# between the trestles in the cosmic position), and under the middle of the long end's square.
SUPPORT_Z = tuple(sorted((END_SQUARES[0][1] + math.copysign(BASE_P / 2, -END_SQUARES[0][1]),
                          (END_SQUARES[1][0] + END_SQUARES[1][1]) / 2)))
# The trestles' top rails sit SADDLE below the frame, on two Al saddle blocks under the frame's lower corners. A rail right
# under the short end's square would hit the wall's summing boards, which sit on plates just outside that square (photo of
# 10 Jul 2026), on the bottom slot's wall plane (cosmic position: an arm's wall).
SADDLE = 30.0
# Before 10 Dec (afternoon): new 45 x 45 squares on extensions of the posts at -575 and +475 mm, long end upstream.
EXTENSIONS = ()

LIQ_R0_PLAN = 374.0     # where the liquid starts in the plan: right behind the SiPM wall (planning/model3d.py)
PLAST_R0_NTOF = 414.0   # the n_TOF small plastics' front (slot1_feasibility/plastics_count.py R_PLAST)
LIQ_FACE_PLAN = 550.0   # the planned face, 55 x 55 cm (liquid/LIQUID_PLAN.md section 5)
MARGIN = 5.0            # clearance kept between a PMT and a corner post or the wall plane
# liquid holder: its cross bars along the beam at +-HOLDER_Z, symmetric about the target, where the stand-offs can
# reach the posts (the short end is 308 mm from the target) and clear of the trestles
HOLDER_Z = min(abs(z) for z in POST_Z) - 75.0


def start_outside_posts(rc_minus_start, rb):
    """Smallest start radius of a layer whose PMTs (base radius rb, axis at start + rc_minus_start) run across the arm
    past the corner posts and behind the wall plane, so that they pass outside both with MARGIN."""
    return FRAME_OUT + rb + MARGIN - rc_minus_start


def liquid_start(depth, rb):
    """Where the liquid starts (mm from the beam): as planned, or further out if its PMTs would hit the corner posts.
    depth = liquid depth along r; the PMT axis is at the middle of the depth."""
    return max(LIQ_R0_PLAN, start_outside_posts(depth / 2, rb))


def plastics_start(thick, rb):
    """Where the small plastics start: at their n_TOF depth (41.4 cm), or further out if their PMTs, running across the
    arm, would hit the posts (they do not with the frame from the CAD; 42.4 cm with the photo estimate)."""
    return max(PLAST_R0_NTOF, start_outside_posts(thick / 2, rb))


def liquid_face(r0):
    """Face (mm) that covers the same angle from the target as the planned 55 cm face at 374 mm, rounded up to 5 mm."""
    return math.ceil(LIQ_FACE_PLAN * r0 / LIQ_R0_PLAN / 5.0) * 5.0


if __name__ == "__main__":
    print(f"frame {CUBE_S:.1f} x {CUBE_S:.1f} x {CUBE_L:.0f} mm, {CUBE_P:.1f} mm posts, middle at {CUBE_Z0:+.1f} mm; "
          f"wall back {WALL_BACK} mm; holder bars at +-{HOLDER_Z:.0f} mm")
    print(f"end squares {END_SQUARES}, trestles at {SUPPORT_Z}")
    for rb in (29.0, 41.0):
        r0 = liquid_start(80.0, rb)
        print(f"PMT base r {rb}: liquid starts {r0:.1f} mm, face {liquid_face(r0):.0f} mm; plastics at {plastics_start(20.0, rb):.1f}")
