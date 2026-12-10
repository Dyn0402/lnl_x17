# The LNL two-arm stand from the n_TOF frame

*7 December 2026, updated 10 December 2026 (afternoon: the frame as it is). A concept, not a design. Since 10 Dec the n_TOF frame comes from the CAD of
the four arms (`CAD_INVENTORY.md` §2.1), through the table of its passive mechanics (`ntof_mechanics.py`,
`ntof_mechanics.json`). Before, it was an estimate from photos. Script: `stand_reuse.py`. The frame's size:
`ntof_frame.py`, read by the script, the 3D model of the page, the item list and the plastics toy.*

**The frame as it is (10 Dec 2026, afternoon).** Dylan set the working assumptions: the n_TOF frame comes to LNL as
it is, still assembled with its four SiPM wall planes, and all of Stephan's Bosch order comes too. He also answered how
the frame is closed: all its profiles were joined with L brackets at the corners. So the frame has its own end squares,
which the CAD lacks, and we no longer add new squares on extensions of the posts. The photos of 10 and 22 Jul 2026 show
the square at the short end, with its L brackets, and the wall's summing boards on plates just outside it. We put the
squares on the ends of the posts, in the posts' 55 mm profile (a guess). At LNL the frame's long end points
**downstream**. Upstream, the line's pumping branch hangs below the axis 43–53 cm from the target, which is where the
long end's square would be. The short end's square, at 31–36.5 cm, clears it by about 7 cm. The only new mechanics are
then the two trestles, on Al saddle blocks, for CHF ~1.2k (guessed prices). The liquid holders and the plastics' mounts
are cut from Stephan's stock. The 3D model of the item page draws all of this, the two spare wall planes included, and
the clearance check passes in both positions, with one exception. In the cosmic position the upstream trestle passes
6 mm from the housing of the 2-bar liquid and 16 mm from the acrylic of the 3-bar liquid, whose housing as drawn (a
guess) reaches 4 mm into it (§4).

**What the CAD changed (10 Dec 2026, morning).** The frame is smaller than we estimated: its corner posts are 68 cm
over, not 80 cm. The PMTs of the liquid therefore pass 44 mm outside the posts with the liquid where it was planned
(37.4 cm, 55 × 55 cm). The clash of §3 is gone, and the liquid no longer has to move out and grow.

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

*Figure 1. Left: the frame on its side on two new trestles, with the arms left and right of the beam (the two spare wall planes are not drawn here; the page's 3D model has them). Middle: the same,
looking down the beam. Right: the cosmic position, with the arms in the top and bottom slots. Orange: the real CEA v1.3
module CAD at the n_TOF position. Black: SiPM wall. Blue: liquid bars. Dark: PMTs. The frame is from the CAD (posts) and
Dylan's description (its own end squares, joined with L brackets).*

## 2. What we know about the frame

- **Arm position: known.** Window at 204 mm from the beam in Geant4 (sim2arm `events3d.py`, from the n_TOF placement),
  205 mm in the CAD.
- **10 Dec 2026: the CAD of the four arms** (`CAD_INVENTORY.md` §2.1). It holds the four chambers, the four SiPM wall
  planes and one loose body with the frame's corner posts. We took the passive mechanics out of it into one table,
  `ntof_mechanics.json` (248 boxes, 40.6 kg of aluminium), filled in by symmetry where the file is incomplete (Dylan,
  10 Dec: "the same on all sides"; "the corners were square"). The numbers the stand needs are these:
  - Each SiPM wall plane is 620 mm along the beam and 569 mm across. Its front (the inner plate) is 312 mm from the
    beam and its back (the outer plate) 342 mm.
  - The corner posts are square 55 × 55 mm profile, in the corners between the wall planes, 284–340 mm from the beam.
    The file has one square post; we put it at all four corners. (The file also has an 87 × 77 mm angle piece round the
    outside of another corner, which we leave out.)
  - The posts are 783 mm long, and not centred on the target: they reach 475 mm upstream and 308 mm downstream of it.
    At n_TOF the long end stood on the floor. On its side at LNL the long end can face either way; since 10 Dec
    (afternoon) it points downstream (§4).
  - **The end squares are not in the CAD, but the frame has them:** all its profiles were joined with L brackets at the
    corners (Dylan, 10 Dec 2026). At the short end the CAD's wall planes reach 2 mm past the posts' end (310 mm against
    308 mm); at n_TOF the square sat there, so the walls end at the square. The square's profile is not known (we take
    the posts' 55 mm, ask).
- **Before the CAD** we estimated the frame from the photos of 2–22 July: 0.78–0.86 m outer size, ~40 mm profile, as
  long as it is wide. The CAD shows that the "outer square" in the photos is the box of wall planes and posts, 0.68 m.
  3D view of the CAD: <https://dylan-neff.web.cern.ch/notes/ntof-apparatus-3d.html>.
- **The mounting stock we already have.** Stephan's Bosch order of June 2026 (New Ingenia OC26-0450) holds 23.2 m of
  30 × 30 profile in 42 cut pieces (8 × 800, 16 × 600, 16 × 200, 2 × 2000 mm), 150 brackets and 10 sets of 4 fixing
  brackets. It was built into the n_TOF holders of the liquid cans and plastics, with no drawing. Dylan, 10 Dec 2026:
  all of it can go to LNL; where it is now is not known, probably taken apart; the nuts are not known. The two liquid
  holders of §4 can be cut from it. Details: `correspondence/2026-06-22_aune_bosch_order.md`.

## 3. The PMTs of the liquid and the corner posts: no clash with the CAD frame

The planned liquid is two acrylic bars per arm, 55 × 55 × 8 cm in total, starting at 37.4 cm from the beam, with a 2″
PMT at each end across the arm (`planning/model3d.py`, `liquid/LIQUID_PLAN.md`). With the frame on its side, the bars
sit behind the opening of the frame's face. The PMTs stick out 20 cm at each end, so they run past the frame's corner
posts, and they must pass outside them.

![Cross-section at the target](figures/stand_reuse_section.png)

*Figure 2. Cross-section at the target, looking down the beam. Left: the frame from the CAD; the PMTs (dark) pass 44 mm
outside the corner posts (red) with the liquid where it is planned. Right: our photo estimate of the frame, 0.80 m with
40 mm posts, for comparison; there the PMTs overlapped the posts by 15 mm.*

With the photo estimate the PMTs hit the posts by 5 to 45 mm. For this reason, from 7 to 10 Dec, the plan moved the
liquid out by 1 to 5 cm and enlarged its face to keep the same angle (58 × 58 cm with 2″ PMTs, 60 × 60 cm with 3″, for a
0.8 m frame). With the CAD that is no longer needed. The posts' outer face is at 340 mm and the wall planes' back at
342 mm. A PMT axis at 41.4 cm (the middle of the 8 cm liquid) with a 29 mm base radius passes 44 mm outside them; with
the 3″ PMTs of the 3-bar build (41 mm base radius) it passes 32 mm outside. So both builds keep the planned 55 × 55 cm
face at 37.4 cm, 24.2 L per arm. The small plastics keep their n_TOF depth (41.4 cm) too.

The housing still encloses the bars only, and each PMT is sealed against light at its own window. A box round the PMTs
would reach past the posts' outer face.

## 4. The parts to build, and what they cost

The frame is reused as it is, with its posts, its end squares, its four wall planes and the chamber brackets. We build
only:

1. **Nothing on the frame.** The frame keeps its own end squares, on the ends of the posts, joined with L brackets
   (Dylan, 10 Dec 2026). Which way it points along the beam is set by what is around it:
   - Upstream, in Pierfrancesco's photo of the line (26 Oct 2026, ±20 %), the pumping branch hangs below the beam axis
     43–53 cm from the target: a tee, a pump cross and the pipe down to the pump. A square at the posts' long end
     (47.5–53 cm) would run into it. The short end's square (31–36.5 cm) passes ~7 cm from the pump cross on the model.
     For this reason the long end points **downstream**, where nothing is in the way, and the short end upstream.
   - The grey cabinet beside the line starts ~55 cm upstream, so it no longer touches the frame (17.5 cm clear).
   - The bottom wall's summing boards sit just outside the short end's square, ~3 cm above the pumping branch on the
     model. This is the tightest point at the line (ask for a measure of the line).
   - Until the afternoon of 10 Dec the plan had new 45 × 45 squares on extensions of the posts, at −57.5 and +47.5 cm,
     with the long end upstream. Knowing that the frame has its own squares, that is no longer needed.
2. **A base: two A-frame trestles of 45 × 45 profile**, one under each end square of the frame (34 cm upstream and
   50 cm downstream of the target), joined at the floor and braced on each side. It puts the beam at 1.2 m. The space
   under the frame stays open. This matters in the cosmic position: the bottom arm, with its liquid and PMTs, hangs below
   the frame between the trestles. The trestles are 1.3 m wide, so that the PMTs of the bottom arm (out to ±0.56 m with
   3″ PMTs) pass inside the legs. Two details follow from the frame's short end:
   - The upstream trestle sits flush with the outer face of the short end's square, as far from the bottom arm as the
     square allows. In the cosmic position it passes 6 mm from the 2-bar liquid's housing and 16 mm from the 3-bar
     liquid's acrylic. The housing of the 3-bar liquid, as drawn (2 cm longer than the bars, a guess), reaches 4 mm
     into it, so that housing must stay within 1 cm of the bars at that end. The small plastics clear it by ~12 cm.
   - The frame rests on two Al saddle blocks (30 mm) on each trestle, under its two lower corners. A rail right under
     the short end's square would hit the summing boards of the bottom wall plane, which sit just outside the square.
3. **A holder per liquid arm, of 30 × 30 profile from the n_TOF stock**, as the n_TOF liquid-cell holders: two rails
   along the beam behind the housing, two cross bars that span the frame's face, and four short stand-offs to the
   corner posts. The cross bars and the stand-offs sit 23 cm upstream and downstream of the target, where the stand-offs
   still reach the posts (the short end is at 31 cm). Every member fits in a piece of the stock (rails from the 600 mm
   pieces, cross bars from the 800 mm, stand-offs from the 200 mm), and 32 of the 150 brackets are used. A 30 × 30 rail
   sags roughly 1 mm under its 22 kg (hand estimate). This is fine for a calorimeter, and 45 × 45 is the fallback.
4. **The mounts of the small plastics**, from the same stock. They are not designed yet; the item list counts ~€25 per
   arm of screws and nuts.

The clash check (`stand_reuse.py`, on the real solids, solid by solid) finds no overlap between the frame, the module,
the wall, the liquid and its PMTs, and none between the bottom arm and the trestles in the cosmic position. (Until
10 Dec the check intersected whole compounds, which can miss an overlap. It did miss the trestle under the short end.)

The prices of the 30 × 30 profile, the cuts and the brackets come from New Ingenia offer OC26-0450 (22 Jun 2026, CERN
conditions): CHF 12.96 per metre, CHF 3.55 per cut, CHF 4.82 per bracket set. The 45 × 45 profile, its brackets, the
feet and the plates are not in that offer, so they are guesses.

| part | members | CHF | source |
|---|---|---|---|
| Trestles: rails, legs, braces, floor rails, side diagonals (45 × 45) | 16, 15 m | ~515 | guess (CHF 30/m) |
| Liquid holders, two arms (30 × 30) | 16, 6.1 m | 0 (~200 new) | n_TOF stock (OC26-0450 prices) |
| Brackets 30 × 30, fixing brackets | | 0 (~190 new) | n_TOF stock (OC26-0450 prices) |
| Brackets 45 × 45 | 32 | ~290 | guess |
| Feet, Al plates (saddle blocks, slot adapters) | | ~340 | guess |
| Packing and delivery | | 67 | OC26-0450 |
| **Total** | | **~1,210 (~€1,300); ~1,600 if the stock were not there** | `out/stand_reuse_bom.csv` |

In `planning/test_items.py` this becomes €1.3k for the stand (€0.8–3.5k), €50 per liquid holder and €50 for the
plastics' mounts. The high end covers building a new profile frame with machined chamber brackets, in case the n_TOF
frame cannot come after all. Even that remains far below the ring concept, because the expensive part of the ring
concept was the rolling mechanism, not the profile. With the frame's own squares the budget falls by €550 (liquid)
or €800 (plastics) against the plan of the morning of 10 Dec.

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
- **Material near the target.** The frame's corner posts run along the beam at 40–48 cm from it (284–340 mm on each
  axis), in the corners between the arms and outside their acceptance. The frame's own end squares are at 31–36.5 cm
  upstream and 47.5–53 cm downstream. All respect the "every support ≥ 27 cm from the target" rule. Since 10 Dec they are in Geant4: the option
  `--mechanics data/geometry/ntof_mechanics_g4.csv` of MX17_Full_Geant (main and lnl_cell) places the wall plates, the
  bar frames, the corner brackets and the four posts from the CAD table, 38–41 kg of aluminium. For X17 and IPC pairs
  (3000 events, n_TOF and LNL targets) the hit counts agree with and without them within the statistics. The neutron
  and gamma backgrounds with them are not run yet (task R3). The end squares and the trestles are not in it, and the
  table has the n_TOF orientation (long end upstream); at LNL the long end points downstream.
- **The spare walls.** The frame comes with its four SiPM wall planes, so the two slots without an arm keep theirs:
  above and below the target on the beam days. Read out, they would see the cosmic muons that cross the target
  region vertically (to decide; the item list counts only the arms' two walls).
- **The 3D model.** Since 7 Dec `planning/model3d.py` draws this concept. Since the afternoon of 10 Dec it draws the
  frame as it is: its own end squares with an L bracket in each inner corner, the long end downstream, the two spare
  wall planes, the summing boards just outside the short end's square, and the trestles on saddle blocks. Since 8 Dec the trestles are fixed parts,
  and the page's "Cosmic position" turns the frame and the arms together by 90°. Since 10 Dec it draws the frame from
  the CAD, the extension and the trestles under the two end squares, and the SiPM wall 56.9 cm across (CAD) instead of
  62 cm (photo).
- **The plastics.** In the small-plastics set-up the plastics' PMTs also run past the corner posts. With the CAD frame
  they clear them at the n_TOF depth (41.4 cm); with the photo estimate they had to start at 42.4 cm.

## 6. What would settle it

1. **The profile of the end squares** (55 mm as the posts?) and **the frame's mass** with its four wall planes, for the
   90° turn and the trestles (ask Pierfrancesco).
2. **A measure of the line upstream of the target**: on the model the short end passes ~7 cm from the pump cross and
   the bottom wall's boards ~3 cm from the pumping branch, from a photo good to ±20 %.
3. **The owner's agreement** that the frame can come (INFN Roma?). We now assume it comes as it is.
4. **Where the Bosch stock is**, so that the holders can be cut (ask Stephan). We now assume all of it comes.
5. **LNL's rules** for overhead loads and anchoring, and how the frame is lifted and turned.

## 7. How to rerun

```bash
~/.venvs/cq/bin/python mechanics/stand_reuse.py
```

It needs CadQuery (`python3 -m venv ~/.venvs/cq && ~/.venvs/cq/bin/pip install cadquery`) and the CAD in
`$WORK_DATA/lnl_x17/cad` (from EOS `/eos/experiment/ntof/data/x17/cad`). The frame size is in `ntof_frame.py`, which
reads `ntof_mechanics.json`. That table is made from the CAD by `python3 mechanics/ntof_mechanics.py` (it needs the mesh
dump of `ntof_apparatus_mesh.py`). After a change, rerun this script, `planning/test_items.py`, `planning/model3d.py`,
`slot1_feasibility/plastics_count.py` (it needs pandas), `planning/reach_cost.py` and `site/build_page.py`. It writes the clash table and the parts list to the terminal, `out/stand_reuse_bom.csv`, the figures, and the
two STEP files to `$WORK_DATA/lnl_x17/cad/concepts/`. Copy those to EOS by hand.
