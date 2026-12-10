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
  - The posts are 783 mm long and not centred on the target: they reach 475 mm upstream and 308 mm downstream of it. At
    n_TOF the long end stood on the floor. On its side at LNL the long end can face either way; we keep it upstream.
  - The end squares that join the posts are not in the CAD (ask Pierfrancesco). We close the frame with new squares of
    45 x 45 profile on short extensions of the posts, at -575 and +475 mm (EXTENSIONS below).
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
CUBE_Z0 = (_D["post_y"][0] + _D["post_y"][1]) / 2   # middle of the posts along the beam, from the target: -84 mm (upstream)
WALL_FRONT = _D["wall_front"]                   # front of the SiPM wall planes (inner plate), mm from the beam: 312 (CAD)
WALL_BACK = _D["wall_back"]                     # back of the SiPM wall planes (outer plate), mm from the beam: 342 (CAD)
WALL_W = _D["wall_y"][1] - _D["wall_y"][0]      # wall plane along the beam: 620 mm (CAD); across the arm 2 x wall_half_width
WALL_ACROSS = 2 * _D["wall_half_width"]         # 569 mm (CAD)
FRAME_OUT = max(_D["post_out"], WALL_BACK)      # what a PMT running across the arm must pass outside of
MEASURED = True                                 # from the CAD (posts and wall planes), filled in by symmetry
SOURCE = "CAD of the n_TOF arms, 10 Dec 2026 (end squares not in it)"

BASE_W = 1300.0         # trestle width: the bottom arm's PMTs (out to |x| ~ 0.56 m with 3" PMTs) pass inside the legs
BASE_P = 45.0           # trestle profile

# The CAD's posts run from 475 mm upstream to 308 mm downstream of the target, and their end squares are not in it. We
# close the frame with new squares of 45 x 45 profile on short extensions (stubs) of the posts, one at each end:
#  - downstream at EXT_END = 475 mm: a square at the posts' end (308 mm) would cut through the wall planes (to 310 mm),
#    a trestle there would sit under the bottom arm's liquid in the cosmic position (it reaches 295 mm), and the wall's
#    summing boards and their LEMO Ts reach ~42 cm past the end of the bars (planning/model3d.py);
#  - upstream at EXT_UP = -575 mm: the LNL line's pumping branch (tee, pump cross and the pipe down to the pump) hangs
#    below the beam axis 43-53 cm upstream (photo of 26 Oct 2026, +-20 %, model3d.py line_vac), right where a square
#    at the posts' long end (420-475 mm) and its trestle would be. Past it, at 53-57.5 cm, they clear it.
# The trestles carry these two squares. A plan of ours, not in the CAD; it depends on the line (ask LNL).
EXT_P = 45.0
EXT_END = 475.0
EXT_UP = -575.0
EXTENSIONS = ((CUBE_Z0 - CUBE_L / 2, EXT_UP), (CUBE_Z0 + CUBE_L / 2, EXT_END))   # (post end, new square's outer face)
SUPPORT_Z = (EXT_UP + EXT_P / 2, EXT_END - EXT_P / 2)   # where the two trestles carry the frame: -552, +452

LIQ_R0_PLAN = 374.0     # where the liquid starts in the plan: right behind the SiPM wall (planning/model3d.py)
PLAST_R0_NTOF = 414.0   # the n_TOF small plastics' front (slot1_feasibility/plastics_count.py R_PLAST)
LIQ_FACE_PLAN = 550.0   # the planned face, 55 x 55 cm (liquid/LIQUID_PLAN.md section 5)
MARGIN = 5.0            # clearance kept between a PMT and a corner post or the wall plane
# liquid holder: its cross bars along the beam at +-HOLDER_Z, symmetric about the target, where the stand-offs can
# reach the posts (the short end is 308 mm downstream) and clear of the trestles
HOLDER_Z = CUBE_Z0 + CUBE_L / 2 - 75.0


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
    for rb in (29.0, 41.0):
        r0 = liquid_start(80.0, rb)
        print(f"PMT base r {rb}: liquid starts {r0:.1f} mm, face {liquid_face(r0):.0f} mm; plastics at {plastics_start(20.0, rb):.1f}")
