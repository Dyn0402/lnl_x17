# The LNL two-arm stand from the n_TOF frame

*7 December 2026. A concept, not a design. The n_TOF frame is drawn from photos, because its CAD is missing
(`CAD_INVENTORY.md` §3). Numbers marked ESTIMATE change once the frame is measured. Script: `stand_reuse.py`. The frame's
size: `ntof_frame.py`, read by the script, the 3D model of the page and the item list.*

## 1. The idea

The plan had a new stand for the LNL test: two rings on rollers, so that the arms can roll 90° about the beam between
the cosmic nights and the beam days. With the arm frames for the liquid, that line of the budget was about €6.5k.
Dylan asked whether we can reuse the n_TOF mechanics instead (7 Dec 2026).

The n_TOF frame is an aluminium profile box built around the vertical EAR2 beam. It has four arm slots, A to D, one on
each side of the beam. Each slot holds a Micromegas module on black corner brackets, with its SiPM wall behind it. The
photos of 2–22 July 2026 show it (`planning/model3d_ref/ntof_frame_*.jpg`). In Geant4 the n_TOF windows sit at 204 mm
from the beam, which is the distance the LNL plan uses. So one slot of the n_TOF frame already holds an arm exactly where
the LNL test wants it.

We therefore turn the frame on its side. The beam is then horizontal, and the four slots are left, right, top and
bottom of it. For the beam days the two arms go in the left and right slots. For the cosmic nights the same arms are
unbolted and remounted in the top and bottom slots. (Since 8 Dec 2026 the plan is instead to turn the whole frame with
the arms in it: see §5.) Nothing has to roll continuously, so the rings, the rollers and the rotation
lock are no longer needed.

![The concept in the beam and cosmic positions](figures/stand_reuse_views.png)

*Figure 1. Left: the frame on its side on two new trestles, with the arms left and right of the beam. Middle: the same,
looking down the beam. Right: the cosmic position, with the arms in the top and bottom slots. Orange: the real CEA v1.3
module CAD at the n_TOF position. Black: SiPM wall. Blue: liquid bars. Dark: PMTs. The frame is ESTIMATED at 0.8 m.*

## 2. What we know about the frame, and what we guessed

- **Arm position: known.** Window at 204 mm from the beam (sim2arm `events3d.py`, from the n_TOF Geant4 placement).
- **Outer size: ESTIMATE, 0.78–0.86 m.** In the top view (2 Jul) the chamber ring is ~51 cm across and the outer square
  looks ~1.7 times larger, which is an upper limit because the top of the frame is closer to the camera. The SiPM walls,
  62 cm wide at 31–35 cm from the beam, sit inside the frame, so it cannot be much smaller than 0.78 m. The model uses
  0.80 m.
- **Profile: ESTIMATE, ~40 mm.** The liquid-cell holders added in June are Bosch 30 × 30 (offer OC26-0450), and the
  main frame looks heavier.
- **Length along the beam: ESTIMATE, taken equal to the width.**
- **10 Dec 2026: the CAD of the four arms came, without the outer frame** (`CAD_INVENTORY.md` §2.1). It gives the box
  of SiPM wall planes: 650 mm along the beam and 690 × 690 mm across, with the walls at 306–345 mm from the beam and the
  windows at 205 mm. The file also holds two loose corner posts of the frame (55 × 55 mm, ~0.8 m along the beam). They
  sit **inside** the corners of the box, 284–339 mm from the beam, and not at ~400 mm as the 0.80 m estimate assumes. If
  the frame's posts are really there, the liquid's PMTs, which start behind the SiPM walls (≥ 374 mm), pass outside them,
  and the clash of §3 goes away. The legs and cross members are not in the file, so the frame still has to be measured.
  3D view: <https://dylan-neff.web.cern.ch/notes/ntof-apparatus-3d.html>.
- **10 Dec 2026: the mounting stock we already have.** Stephan's Bosch order of June 2026 (New Ingenia OC26-0450) holds
  23.2 m of 30 × 30 profile in 42 cut pieces (8 × 800, 16 × 600, 16 × 200, 2 × 2000 mm), 150 brackets and 10 sets of 4
  fixing brackets. It was built into the n_TOF holders of the liquid cans and plastics, with no drawing. It can be
  taken apart and recut for the LNL base and holders, which would cut the ~€1.6k of new parts in this concept. How much of
  it is free is (ask Stephan). Details: `correspondence/2026-06-22_aune_bosch_order.md`.

## 3. The one real problem: the PMTs of the liquid hit the corner posts

The planned liquid is two acrylic bars per arm, 55 × 55 × 8 cm in total, starting at 37.4 cm from the beam, with a 2″
PMT at each end across the arm (`planning/model3d.py`, `liquid/LIQUID_PLAN.md`). With the frame on its side, the bars
sit in the opening of the frame's face and clear it. However, the PMTs stick out 20 cm at each end, and they run right
through the frame's corner posts.

![Cross-section at the target](figures/stand_reuse_section.png)

*Figure 2. Cross-section at the target, looking down the beam. Left: the liquid where it is planned; the PMTs (dark)
overlap the corner posts (red) by 15 mm. Right: the liquid moved out to 39.4 cm; the PMTs pass outside the posts.*

The overlap is 5 to 45 mm, depending on the real size of the frame. The table shows how far out the liquid must start
for its PMTs to pass outside the posts, with a 5 mm margin.

| frame size (ESTIMATE) | overlap with the liquid as planned | liquid must start at | face that keeps the same angle | liquid per arm |
|---|---|---|---|---|
| 0.78 m | 5 mm | 38.4 cm | 56.5 cm | 25.5 L |
| 0.80 m | 15 mm | 39.4 cm | 58.0 cm | 26.9 L |
| 0.82 m | 25 mm | 40.4 cm | 59.5 cm | 28.3 L |
| 0.86 m | 45 mm | 42.4 cm | 62.5 cm | 31.2 L |

Moving the liquid out has a cost in acceptance if the face stays 55 cm. We estimated it with straight tracks from the
target, counting the tracks that cross the Micromegas active area and then the liquid face. At 37.4 cm, 91 % of the
Micromegas tracks reach the liquid. At 39.4 cm it is 84 %, and at 42.4 cm it is 76 %. A pair needs both legs, so moving
the liquid out by 2 cm costs roughly 13 % of the pairs, and by 5 cm roughly 30 %. This is too much to accept.

For this reason we enlarge the face as we move it out, so that it covers the same angle from the target. For a 0.8 m
frame the face becomes 58 × 58 cm instead of 55 × 55 cm. This takes 2.7 L more liquid per arm, so 54 L for two arms,
which the 70 L of JUNO liquid covers. The PMTs and the acrylic do not change. The housing now encloses the bars only,
since a box around the PMTs would hit the posts. Each PMT is sealed against light at its own window instead. This should
be checked in sim2arm (`leg_layout.py`) once the frame size is known.

The 3″ PMTs of the 3-bar build are wider (base radius 41 mm against 29 mm). For a 0.8 m frame that build starts at
40.6 cm with a 60 × 60 cm face, 28.8 L per arm. The liquid then becomes tight. With 2 bars per arm, the two arms, the
risers and an extra prototype bar take about 68 L of the 70 L (`planning/test_items.py`, item "liquid"). With 3 bars it
is about 63 L.

Other fixes exist, but they cost more: a 90° light guide that turns each PMT outwards before the post, or new corner
posts further out.

## 4. The parts to build, and what they cost

The cube itself is reused. We build only:

1. **A base: two A-frame trestles of 45 × 45 profile**, one under each end square of the frame, joined at the floor and
   braced on each side. It puts the beam at 1.2 m. The space under the frame stays open. This matters in the cosmic
   position: the bottom arm, with its liquid and PMTs, hangs below the frame between the trestles. A first version with
   a full rectangular base clashed with that arm. The trestles are 1.3 m wide, so that the PMTs of the bottom arm
   (out to ±0.56 m with 3″ PMTs) pass inside the legs.
2. **A holder per liquid arm, of 30 × 30 profile**, as the n_TOF liquid-cell holders: two rails along the beam behind
   the housing, two cross bars that span the frame's face, and four short stand-offs to the corner posts. The cross
   bars and the stand-offs sit 33 cm upstream and downstream of the target, inside the trestles. At the ends of the
   posts the trestles carry the frame, and in the cosmic position the bottom arm's holder would land on them. A 30 × 30
   rail sags roughly 1 mm under its 22 kg (hand estimate). This is fine for a calorimeter, and 45 × 45 is the fallback.

The clash check (`stand_reuse.py`, on the real solids) finds no overlap between the frame, the module, the wall, the
moved liquid and its PMTs, and none between the bottom arm and the trestles in the cosmic position.

The prices of the 30 × 30 profile, the cuts and the brackets come from New Ingenia offer OC26-0450 (22 Jun 2026, CERN
conditions): CHF 12.96 per metre, CHF 3.55 per cut, CHF 4.82 per bracket set. The 45 × 45 profile, its brackets, the
feet and the plates are not in that offer, so they are guesses.

| part | members | CHF | source |
|---|---|---|---|
| Trestles: rails, legs, braces, floor rails, side diagonals (45 × 45) | 16, 15 m | ~500 | guess (CHF 30/m) |
| Liquid holders, two arms (30 × 30) | 16, 7.0 m | ~150 | OC26-0450 |
| Brackets 30 × 30, fixing brackets | | ~180 | OC26-0450 |
| Brackets 45 × 45 | | ~290 | guess |
| Feet, Al plates (frame to base, slot adapters) | | ~340 | guess |
| Packing and delivery | | 67 | OC26-0450 |
| **Total** | | **~1,520 (~€1,630)** | `out/stand_reuse_bom.csv` |

In `planning/test_items.py` this becomes €1.3k for the stand (€0.8–3k) and €200 per liquid holder (€150–600). The
high end covers building a new profile frame with machined chamber brackets, in case the n_TOF frame cannot come. Even
that remains far below the ring concept, because the expensive part of the ring concept was the rolling mechanism, not
the profile.

## 5. What it changes elsewhere

- **The roll.** The plan asked for a stand that rolls 90°. Since 8 Dec 2026 the plan is to turn the whole frame by 90°
  about the beam with the arms in it (Dylan: probably how we would actually do it). The arms then stay bolted in their
  slots, and the cables and gas lines stay connected. The frame's cross-section is square, so it sits on the trestles
  the same way after a quarter turn. The load to turn is the frame and both arms, roughly 100 kg with the liquid (the
  frame's own mass is a guess). We still need a way to lift and turn it: a crane or hoist in the hall, or a turning jig
  on the trestles (ask LNL). The fallback is the first idea: unbolt the arms and remount them in the other two slots,
  which takes perhaps half a day and two people. Either way, we plan one survey per orientation. The gas lines and the
  cables must be long enough, with some slack, to follow the quarter turn.
- **Overhead load.** In the cosmic week the top arm, 40–45 kg with the liquid, sits on the frame above the target.
  LNL's rules for overhead loads and seismic anchoring are still to ask (already in `test_items.py`).
- **Material near the target.** The frame's corner posts run along the beam at ~54 cm from it, between the arms and
  outside their acceptance. The end squares are ≥ 36 cm upstream and downstream. Both respect the "every support ≥ 27 cm
  from the target" rule. They still go into the Geant4 geometry (task R3).
- **The 3D model.** Since 7 Dec `planning/model3d.py` draws this concept. Since 8 Dec the trestles are fixed parts,
  and the page's "Cosmic position" turns the frame and the arms together by 90°. Its clearance check finds every arm part at least 5 mm from the frame and the trestles in both positions, for
  all three set-ups. The closest parts are the PMTs passing the corner posts (5–8 mm, the margin we chose) and the
  housing of the bottom 3-bar arm above a trestle rail (8 mm).
- **The plastics.** In the small-plastics set-up the plastics' PMTs also run past the corner posts. The plastics
  therefore start at 42.4 cm instead of 41.4 cm.

## 6. What would settle it

1. **The frame drawing**, or a tape measure: outer size, profile, length along the beam, the bracket positions.
   Pierfrancesco's WeTransfer of 30 Mar 2026 probably had it (`CAD_INVENTORY.md` §3).
2. **Whether the frame can come to LNL**: who owns it (INFN Roma?) and whether it is still assembled at EAR2.
3. **sim2arm with the moved, larger liquid**, to confirm that the acceptance is kept.
4. **LNL's rules** for overhead loads and anchoring.

## 7. How to rerun

```bash
~/.venvs/cq/bin/python mechanics/stand_reuse.py
```

It needs CadQuery (`python3 -m venv ~/.venvs/cq && ~/.venvs/cq/bin/pip install cadquery`) and the CAD in
`$WORK_DATA/lnl_x17/cad` (from EOS `/eos/experiment/ntof/data/x17/cad`). The frame size is in `ntof_frame.py`. Set
`MEASURED = True` there once the numbers come from the CAD or a tape measure, then rerun this script,
`planning/test_items.py`, `planning/model3d.py` and `site/build_page.py`. It writes the clash table and the parts list to the terminal, `out/stand_reuse_bom.csv`, the figures, and the
two STEP files to `$WORK_DATA/lnl_x17/cad/concepts/`. Copy those to EOS by hand.
