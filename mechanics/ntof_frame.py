"""The n_TOF arm frame, as the LNL stand reuses it: the one place for its size (plain Python, no CAD needed).

Used by mechanics/stand_reuse.py (the CadQuery concept) and planning/model3d.py (the 3D model of the page).

The frame is an aluminium profile box with four arm slots around the beam (photos 2-22 Jul 2026,
planning/model3d_ref/ntof_frame_*.jpg). Its CAD is missing (mechanics/CAD_INVENTORY.md section 3), so the three sizes
below are ESTIMATES from the photos (mechanics/STAND_REUSE.md section 2). Replace them with the CAD or a tape measure,
then rerun planning/model3d.py and mechanics/stand_reuse.py.

10 Dec 2026: Pierfrancesco's CAD of the four arms (CAD_INVENTORY.md section 2.1) gives the box of SiPM wall planes,
650 mm along the beam and 690 x 690 mm across, but not the outer frame. It does hold two loose corner posts (55 x 55 mm,
~800 mm along the beam) INSIDE the corners of that box, 284-339 mm from the beam, not at CUBE_S / 2 = 400 mm. If the
frame's posts are really there, the PMT clash of STAND_REUSE.md section 3 goes away. The numbers below are kept until
the frame is measured (3D view: https://dylan-neff.web.cern.ch/notes/ntof-apparatus-3d.html).
"""
import math

CUBE_S = 800.0          # outer size across the beam (ESTIMATE, 780-860 mm)
CUBE_P = 40.0           # profile (ESTIMATE)
CUBE_L = 800.0          # length along the beam (ESTIMATE, taken equal to the width)
MEASURED = False        # set True once the numbers above come from the CAD or a tape measure

BASE_W = 1300.0         # trestle width: the bottom arm's PMTs (out to |x| ~ 0.56 m with 3" PMTs) pass inside the legs
BASE_P = 45.0           # trestle profile

LIQ_R0_PLAN = 374.0     # where the liquid starts in the plan: right behind the SiPM wall (planning/model3d.py)
LIQ_FACE_PLAN = 550.0   # the planned face, 55 x 55 cm (liquid/LIQUID_PLAN.md section 5)
MARGIN = 5.0            # clearance kept between a PMT and a corner post
HOLDER_Z = CUBE_L / 2 - 70.0  # liquid holder: cross bars and stand-offs at +-330 mm along the beam, between the trestles
#                               (which carry the frame at the ends of its posts) and clear of the bars and PMTs


def start_outside_posts(rc_minus_start, rb):
    """Smallest start radius of a layer whose PMTs (base radius rb, axis at start + rc_minus_start) run across the arm
    past the corner posts, so that they pass outside the posts with MARGIN."""
    return CUBE_S / 2 + rb + MARGIN - rc_minus_start


def liquid_start(depth, rb):
    """Where the liquid starts (mm from the beam): as planned, or further out if its PMTs would hit the corner posts.
    depth = liquid depth along r; the PMT axis is at the middle of the depth."""
    return max(LIQ_R0_PLAN, start_outside_posts(depth / 2, rb))


def liquid_face(r0):
    """Face (mm) that covers the same angle from the target as the planned 55 cm face at 374 mm, rounded up to 5 mm."""
    return math.ceil(LIQ_FACE_PLAN * r0 / LIQ_R0_PLAN / 5.0) * 5.0
