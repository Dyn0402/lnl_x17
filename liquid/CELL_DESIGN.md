# The LAB cell for four arms: mechanics, filling and the Geant4 check

2026-12-09, at Dylan's request. The options study (`x17_facility_search/trigger_scint/SCINT_OPTIONS.md`) recommended
one liquid cell per arm behind the SiPM wall. Dylan asked for three follow-ups:

1. plan for the four-detector set-up from the start, and do not build something for two arms that has to change later;
2. do the mechanical calculations, to make sure that the cell can work without breaking;
3. make sure that the cell can be filled, and the PMTs mounted, without losing any liquid.

He also asked for a Geant4 run to replace the scaling estimate. Section 11 holds that run (R12, fitted on 11 Dec), its
repeat at the n_TOF distance (R12n, fitted on 13 Dec, §11d), and the baseline chosen from them: a LAB cell or a 5 cm
PVT plate per arm (§11c).

**Status.** Sections 2 to 8 are calculations and a design proposal. Nothing has been built or tested, and no
engineer has checked the numbers. The plate calculation is a linear finite-difference model that we validated against
textbook cases. The material limits are taken from the literature. Code: `liquid/mech/cell_mech.py` (numbers) and
`liquid/mech/cell_layout.py` (drawings). Outputs: `liquid/out/cell_mech_*.csv`.

## 0. Summary

1. **One cell design serves all four arms.** The cell is a cast-acrylic box with an inner volume of 58 × 58 cm and
   5 cm (or 8 cm) depth. The PMTs sit on the two end walls that face upstream and downstream. With this choice the PMT
   axis is horizontal on every arm, and the four arms differ only by a rotation of the cell about the beam direction.
2. **A thin window cannot span 58 cm. Five internal ribs solve this.** A 4 mm window without ribs would see 26 MPa
   when the cell stands full, against a long-term limit of 5 MPa. With five acrylic ribs that tie the window to the
   back plate, the largest stress is 2.2 MPa and the window bulges by 0.25 mm. Even at the thinnest allowed sheet
   (3.2 mm) the stress is 3.4 MPa.
3. **The standing cell sets the design.** The window of a standing cell (left and right arms) carries up to 5.7 kPa.
   The window of the top arm carries 1.3 to 1.5 kPa, and the window of the bottom arm 0.8 kPa.
4. **The cell must never be closed off from its expansion volume.** The liquid expands by 11 mL per kelvin (5 cm
   cell) more than the acrylic box. A full cell with all valves closed gains 5.5 kPa per kelvin. It would pass the
   long-term stress limit after a warming of 1.3 K and reach 10 MPa after 3.5 K. For this reason the reservoir is
   connected to the high port without any valve.
5. **Filling loses no liquid if the cell is a closed loop that is filled by gravity.** The liquid enters at the low
   port from a header bottle. The gas leaves at the high port through the reservoir into a nitrogen bag. The header
   bottle is never more than 30 cm above the cell, so the pressure in the cell cannot exceed 7.4 kPa even if the vent
   is blocked. The window reaches 5 MPa only at 12 kPa.
6. **The PMTs never touch the liquid.** Each PMT is pressed against the outside of a polished acrylic end wall. A PMT
   can be mounted, removed or exchanged at any time with the cell full.
7. **The 70 L fill four cells of 5 cm with about 3 L to spare** (16.3 L per cell, plus the reservoirs and lines).
   Four cells of 8 cm need 104 L.
8. **A full cell can be turned with the frame if it holds no gas and has a sealed bellows instead of an open reservoir**
   (section 7a, added 10 Dec). The window then carries at most 2.5 kPa in any orientation and during the turn.
9. **Geant4 (run R12, 11 Dec): a bare PVT plate beats every LAB cell** (section 11). Four arms need 19 days to 3σ with
   a 5 cm PVT plate, 27.5 to 31 days with an 8 cm LAB cell and about 37 days with a 5 cm LAB cell. The window takes
   about 2.7 MeV of the pair's energy. **The baseline (Dylan, 11 Dec) is one calorimeter per arm: either this LAB cell
   (option A, ~€9k for four arms, from the 70 L) or a 5 cm PVT plate (option B).** The TNE raw-plate quote decides
   (§11c).
10. **Geant4 at the n_TOF distance (run R12n, 13 Dec): the gap between the two options grows** (section 11d). With the
   calorimeter 6.1 to 6.5 cm behind the SiPM container and a face of 64 × 58 cm, four arms need **22.5 days with the
   5 cm PVT plate** and **47.9 days with the 4.5 cm LAB cell**, the deepest cell that the 70 L allow. The 8 cm LAB cell
   needs 32.3 days and the 8 cm PVT plate 20.8 days. The 4.5 cm LAB cell is the only calorimeter that lost much
   reach. It keeps about 2,600 cosmic muons in the E_sum window, against 36 for the 8 cm cell. Option B now saves
   about 25 beam days, for €7k to €21k more (§11c).

Figure 5 shows the cell, its three orientations and the filling loop.

![cell layout](out/fig5_cell_layout.png)

*Figure 5. (a) The cell seen from the target: the liquid, the five ribs, the two end walls with one PMT each and the
two ports. (b) The cross-section of the cell in the three orientations of the four arms, seen along the beam. The blue
line marks the thin front window, which always faces the target. The reservoir sits on the port that is highest in
that orientation. (c) The filling loop for a standing cell.*

## 1. Four arms, one cell

The four arms sit left, right, above and below the target. The beam is horizontal. Each arm has a Micromegas chamber,
then the SiPM wall, then the cell. The cell's thin window faces the target.

We call u the direction across the cell face that is perpendicular to the beam, v the direction along the beam, and w
the depth. The PMTs sit on the two end walls at the ends of v. This means the following.

- **The PMT axis is the beam direction on every arm.** The PMTs point upstream and downstream. They do not collide
  with the neighbouring arms (LIQUID_PLAN §7 item 7 raised this for bars across the beam).
- **The end walls are vertical on every arm.** A bubble rises to the highest long edge of the cell and never to a PMT
  window. At n_TOF the cell with its PMT on top appears to have had a bubble at the PMT (LIQUID_PLAN §2).
- **The four arms are the same cell rotated about v.** We call the three resulting orientations *standing* (left and
  right arms: the window is vertical and u is the height), *top arm* (the cell is above the target and the window is
  its floor) and *bottom arm* (the cell is below the target and the window is its lid). The left and the right arm
  both use the standing orientation with the same side up. The cell is turned by half a turn about the vertical axis
  between the two.

Since slot 1 uses two of these four arms, we build the slot-1 cells to this design. Nothing has to change for slot 2.

## 2. The proposed cell

*Table 1. Dimensions of the proposed cell. All parts are cast acrylic (PMMA).*

| part | size | comment |
|---|---|---|
| inner volume | 58 × 58 × 5 cm (16.3 L of liquid) or × 8 cm (26.0 L) | the face covers the shadow of the SiPM wall |
| front window | 4 mm nominal | faces the target; the only wall the leptons cross |
| back plate | 8 mm | |
| side walls (the two walls parallel to v) | 10 mm | |
| end walls (PMT windows) | 12 mm, both faces polished | one or two 2" PMTs on each |
| ribs | 5 ribs, 4 mm thick, full depth, along v | glued to the window and to the back plate; they stop 15 mm before each end wall |
| ports | 2, at opposite corners of one end wall | port A next to the back plate, port B next to the window |
| mass | 7.0 kg of acrylic + 14.0 kg of liquid (5 cm); 8.3 + 22.4 kg (8 cm) | |

- **The ribs run along v, which is the direction of the light.** The light travels to the PMTs along the ribs.
  Acrylic and LAB have nearly the same refractive index (1.49 and 1.48), so a rib reflects almost no light. The ribs
  are dead material for the leptons. They cover 3.4 % of the face. The Geant4 run of section 11 includes them.
- **The ribs stop 15 mm before the end walls.** The gap lets the liquid and the gas pass from one channel to the
  next, and it lets the light spread before the PMT.
- **The outer faces carry a diffuse reflector behind an air gap, then a black wrap** (LIQUID_PLAN §7).

## 3. The loads

The pressure on a wall is the weight of the liquid column above the point, up to the free surface in the reservoir.
We take the reservoir surface 10 cm above the highest point of the liquid, and a liquid density of 0.86 g/cm³.

*Table 2. Pressure on the front window in each orientation.*

| orientation | arms | pressure on the window |
|---|---|---|
| standing | left, right | 0.8 kPa at the top to 5.7 kPa at the bottom |
| top arm (window down) | above the target | 1.3 kPa (5 cm cell), 1.5 kPa (8 cm cell), uniform |
| bottom arm (window up) | below the target | 0.8 kPa, uniform |

The standing cell sets the design, since its window carries four times the load of the other two.

## 4. The window

**Material limits.** Acrylic that is wetted by liquid scintillator crazes if it is stressed for a long time. Daya Bay
limited the long-term stress of its acrylic vessels to 5 MPa (arXiv:1202.2000). We use 5 MPa for the sheet and half
of that, 2.5 MPa, for a glued joint under tension. For a load of minutes (a pressure test, handling) we use 10 MPa.
Acrylic also creeps. Under a load held for years its apparent stiffness falls to about half (we use 1.6 GPa in place
of 3.2 GPa), so the long-term deflection is twice the first deflection.

**Method.** We treat the window as a thin elastic plate. The ribs are rigid line supports, and the edges are either
clamped or simply supported. The real glued edge is between the two, and we quote the worse of the two. We solve the
plate equation by finite differences on a 2.5 mm grid. For a square plate under uniform load the solver reproduces the
textbook deflection and bending moments (Timoshenko) to better than 1 %, both simply supported and clamped. The model
is linear, so it overestimates the stress once the deflection exceeds about half the thickness.

*Table 3. Largest stress [MPa] and largest deflection after creep [mm] in the window of a standing, full cell.*

| window | no ribs | 3 ribs | 4 ribs | 5 ribs | 6 ribs |
|---|---|---|---|---|---|
| 3 mm | 46 MPa | 7.1 MPa, 3.8 mm | 5.6 MPa, 1.3 mm | 3.8 MPa, 0.6 mm | 2.5 MPa, 0.4 mm |
| **4 mm** | 26 MPa | 4.0 MPa, 1.6 mm | 3.1 MPa, 0.5 mm | **2.2 MPa, 0.25 mm** | 1.4 MPa, 0.2 mm |
| 5 mm | 17 MPa | 2.5 MPa, 0.8 mm | 2.0 MPa, 0.3 mm | 1.4 MPa, 0.13 mm | 0.9 MPa, 0.1 mm |
| 10 mm | 4.2 MPa, 10 mm | | | | |

![mechanics](out/fig4_cell_mech.png)

*Figure 4. Left: the outward deflection of the 4 mm window with five ribs (orange lines) in a standing, full cell,
after creep. The bottom of the cell is at u = 0. Centre: the largest stress in the window as a function of the
distance between ribs, for five window thicknesses. The orange line is the long-term limit. Right: the largest
deflection after creep.*

Table 3 and Figure 4 show the following.

- **Without ribs no thin window works.** Even the 10 mm window of the earlier plan is at 4.2 MPa and bulges by 1 cm
  after creep. The n_TOF cans bulged by 1.3 cm.
- **With five ribs the 4 mm window is at 2.2 MPa.** This is a factor 2.3 below the limit. The window bulges by
  0.25 mm, which does not matter for the energy measurement.
- **The thickness tolerance of cast sheet is large.** Cast acrylic sheet is typically sold with a tolerance of about
  ±(0.4 + 0.1 t) mm (**to be checked** on the supplier's data sheet). A nominal 4 mm sheet can therefore be 3.2 mm
  thick, and a nominal 3 mm sheet 2.3 mm. At 3.2 mm with five ribs the stress is 3.4 MPa, still a factor 1.5 below the
  limit. This is why we choose 4 mm nominal and five ribs.
- **A 3 mm window needs six ribs and a measured sheet.** With six ribs it is at 2.5 MPa, but at 4.3 MPa if the sheet
  is 2.3 mm. The scaling estimate gives 3 to 4 % fewer beam days for 3 mm than for 4 mm (SCINT_OPTIONS Table 4). We do
  not think this is worth the smaller margin.
- **On the top and bottom arms the same window is at 0.3 to 0.6 MPa.**

### 4b. A thinner window on more ribs (added 9 Dec, after the first Geant4 test)

The first Geant4 test of the cell (section 11) showed that the acrylic in front of and inside the liquid is not a small
effect. A lepton loses about 0.9 MeV in a 4 mm acrylic window, and this energy is not measured. We therefore asked how
thin the window can be.

The window stress depends on the ratio of the rib spacing to the window thickness. A thinner window therefore needs
ribs that are closer together. Table 3b gives the result of the same plate calculation on a finer grid (1.25 mm), with
each rib as a line support. On this grid the reference design (5 ribs, 4 mm) is at 1.9 MPa, against 2.2 MPa in
Table 3, where each rib is a clamped strip 4 mm wide. The real rib is between the two.

*Table 3b. Thinner windows on more ribs: the largest window stress in a standing, full cell at the nominal thickness
and at the thinnest sheet that the tolerance allows, the bulge after creep, the face area covered by ribs, and the
energy that a lepton loses in the window at normal incidence (`liquid/out/cell_mech_thin.csv`).*

| ribs (thickness) | rib spacing | window, nominal (thinnest) | stress, nominal (thinnest) | bulge after creep | face covered by ribs | lost in the window |
|---|---|---|---|---|---|---|
| 5 (4 mm) | 97 mm | 4 mm (3.2) | 1.9 MPa (3.0) | 0.3 mm | 3.4 % | 0.93 MeV |
| 6 (4 mm) | 83 mm | 3 mm (2.3) | 2.5 MPa (4.3) | 0.4 mm | 4.1 % | 0.70 MeV |
| **8 (3 mm)** | 64 mm | **3 mm (2.3)** | **1.6 MPa (2.6)** | 0.2 mm | 4.1 % | 0.70 MeV |
| 8 (3 mm) | 64 mm | 2.5 mm (1.9) | 2.2 MPa (3.9) | 0.3 mm | 4.1 % | 0.58 MeV |
| 11 (2 mm) | 48 mm | 2 mm (1.4) | 2.6 MPa (5.2) | 0.2 mm | 3.8 % | 0.46 MeV |
| 14 (2 mm) | 39 mm | 2 mm (1.4) | 2.0 MPa (4.2) | 0.1 mm | 4.8 % | 0.46 MeV |
| 19 (1.5 mm) | 29 mm | 1.5 mm (1.0) | 2.6 MPa (5.9) | 0.05 mm | 4.9 % | 0.35 MeV |

- **A 3 mm window on 8 ribs has a larger margin than the 4 mm window on 5 ribs** (1.6 MPa against 1.9 MPa), and it
  saves a quarter of the loss in the window. It costs three more ribs to glue.
- **A 2 mm window needs 14 ribs and a measured sheet.** At the nominal 2 mm the stress is 2.0 MPa. A sheet at the
  lower tolerance (1.4 mm) is at 4.2 MPa, so every sheet has to be measured and a sheet below about 1.8 mm rejected.
  Cast acrylic is not commonly sold below 2 mm.
- **The rib tension stays at 0.12 to 0.15 MPa** along the rib. At the two ends of a rib the line-support model gives
  1.0 to 1.5 MPa. This value depends on the grid, since the end of a line support is a singular point. It says that
  the rib ends need a glue fillet and a rounded end, and that a finite-element check should look there first.
- The Geant4 run simulates the 4 mm window on 5 ribs and the 2 mm window on 14 ribs. Section 11 gives what the
  thinner window is worth in beam days.

## 5. Ribs, joints and the other walls

- **The ribs are in tension.** The liquid pushes the window and the back plate apart, and the ribs hold them
  together. A rib carries 550 N per metre of its length, which is a stress of 0.14 MPa in a 4 mm rib and in its glue
  lines. Near the two ends of a rib the stress rises to 0.5 MPa. Both are well below the 2.5 MPa that we allow for a
  joint.
- **The glue joints still decide whether the cell works.** Most of the acrylic walls of the STEREO detector lost
  tightness at their joints (arXiv:1804.09052). We therefore recommend (**to be confirmed** with the workshop that
  builds the cell): milled or sawn edges, never laser-cut ones, since a laser-cut edge is stressed and crazes in
  contact with solvents; a polymerising acrylic cement in place of a pure solvent cement; and annealing of the glued
  cell.
- **The back plate (8 mm) is at 0.5 MPa.** The end walls (12 mm) are at 0.05 MPa for the 5 cm cell and 0.13 MPa
  for the 8 cm cell.
- **A horizontal cell that hangs from two of its edges** (the top arm) bends as a box. The stress this adds to the
  window is 0.12 MPa.
- **The cell is lifted by its frame or its back plate, never by the window.** A cover plate protects the window
  whenever the cell is not on its arm.

## 6. Thermal expansion: the cell must stay connected to its reservoir

LAB expands by about 0.09 % per kelvin. The acrylic box expands by 0.02 % per kelvin in volume. The liquid therefore
gains 11 mL per kelvin against a 5 cm cell, and 18 mL per kelvin against an 8 cm cell. For a range of ±15 K this is
0.34 L and 0.54 L.

**What if the cell is full and closed?** The only way the cell can make room is to bulge. The window, the back plate
and the compression of the liquid together give 2.1 mL per kPa. The pressure therefore rises by 5.5 kPa per kelvin
(5 cm cell) or 8.7 kPa per kelvin (8 cm cell). Each kPa adds 0.41 MPa to the window stress. A closed standing cell
reaches the long-term limit after a warming of 1.3 K, and 10 MPa after 3.5 K (0.8 K and 2.2 K for the 8 cm cell).
A cold night does the same with the opposite sign.

For this reason:

- **The reservoir is connected to the high port by an open line with no valve.** It holds 1 L and is filled to one
  third at 20 °C. It then covers −15 K without letting gas into the cell and +15 K without overflowing.
- **The gas side of the reservoir is a nitrogen bag**, not a closed bottle and not a pressure regulator. The bag
  keeps oxygen and water out and lets no vapour escape.
- **A cell is never transported full.** A full standing cell at 2 g is at 4.3 MPa, and a valve closed for the
  journey would be the closed cell described above.

## 7. Filling without losing liquid

The n_TOF cans have the PMT half inside the liquid neck, so mounting the PMT displaces liquid. The cell proposed here
avoids this in two ways. The liquid stays in a closed loop from the drum to the cell, and the PMTs are outside.

**The loop** (Figure 5 c).
- Port B (low) has a fill valve V1 and a dry-break coupling. A dry-break coupling closes both of its halves when it
  is pulled apart.
- Port A (high) carries the reservoir. The top of the reservoir goes to the nitrogen bag.
- A header bottle feeds port B by gravity. The liquid is moved from the drum into the header bottle by hand or with a
  small pump. No pump and no gas bottle is ever connected to the cell itself.
- All wetted parts are acrylic, glass, PTFE, PFA or FEP, stainless steel, and Viton seals. Silicone and PVC tubing
  are not used, since hydrocarbons swell them.

**Why gravity.** The pressure in the cell is then set by a height. With the header bottle at most 30 cm above the top
of the cell, the pressure at the bottom cannot exceed 7.4 kPa, even with the vent blocked and the cell full. The
window reaches 5 MPa at 12 kPa and 10 MPa at 25 kPa. A gas regulator set to 0.1 bar already gives 10 kPa.

**Procedure.**
1. Put the cell on the filling stand in the orientation of its arm, tilted by a few degrees so that the high port is
   the highest point of the liquid volume. The ribs then lead the gas of every channel to the gap at the end wall, and
   along the end wall to the port. Put the tray under the cell.
2. Leak-test the empty cell with nitrogen (section 9). Flush the cell and the reservoir with nitrogen.
3. Bubble nitrogen through the liquid in the drum or in the header bottle, not in the cell (LIQUID_PLAN §7).
4. Open V1. The liquid enters at the bottom and rises without foaming. The gas leaves through the reservoir into the
   bag. With a 6 mm line of 1.5 m and 30 cm of head we estimate 0.5 L per minute, so about 35 minutes for a 5 cm cell
   and 55 minutes for an 8 cm cell (the viscosity of LAB is taken as 6.5 mPa s, an estimate).
5. Stop when the reservoir is one third full. Close V1. Pull the dry-break coupling. Let the header line drain back
   into the drum.
6. Set the cell level and leave it on the tray for some days before it goes on the arm (section 9).

Nothing is open to the room at any step, and the liquid that is not in the cell is in the drum.

**Emptying** is the same loop backwards. The liquid leaves through port B into the drum, and the bag gives the gas
back through the reservoir. The cell is never emptied with the high port closed, since the window would then be
pulled inward.

**The reservoir follows the high port.** Port A is the high port for a standing cell and for the top arm. Port B is
the high port for the bottom arm. With an open reservoir, a full cell is filled in the orientation of its arm and
is not turned afterwards. Section 7a explains why, and how a sealed cell with a bellows can be turned full.

## 7a. Turning a full cell (added 10 Dec 2026)

Dylan asked why a filled cell cannot be turned, since it would be much better to turn the cells full. At LNL the whole
n_TOF frame turns by 90° about the beam between the beam days and the cosmic nights (`mechanics/STAND_REUSE.md`), so
the cells would turn twice a day.

**Why the design above does not turn a full cell.** The liquid itself does not mind the turn. The windows do not mind
it either, since every orientation is in Table 2. The problem is the free surface in the reservoir. That surface sets
the pressure everywhere in the cell, so the reservoir must stay above the highest point of the liquid at every moment,
or gas enters the cell. It must also stay close to that point, or the window is overloaded. In a turn the highest point
of the liquid moves. We take a 5 cm cell whose window is about 38 cm from the beam.

- The arm that turns from the side to the top: the highest point of its liquid rises from 29 cm above the beam to
  52 cm at about 56° of the turn, and ends at 43 cm. Its reservoir must be raised to about 60 cm before the turn. Left
  there while the cell still stands, it loads the bottom of the window with 7.5 kPa, against the design load of
  5.7 kPa.
- The arm that turns from the side to the bottom: the highest point of its liquid falls from 29 cm above the beam to
  38 cm below it. If its reservoir stays where it was, the window, which is now the lid, carries 6.5 kPa everywhere.
  The reservoir must be lowered by about 70 cm after the turn.
- The high port changes. Port A is the high port of a standing cell, and port B that of a bottom cell. Any bubble
  left in the cell moves to the new highest point, which for the bottom arm is under the window.

So every turn would need a person to move two reservoirs on their hoses, in the right order and to the right height.
A mistake either lets gas into a cell or overloads a window. That is acceptable for a cell that is filled once, but
not for a turn twice a day. For this reason the design above fills a cell in its arm's orientation and never turns it.

**A cell that can be turned full.** The cell can be made blind to its orientation by removing the free surface. We
propose two changes.

1. **The cell holds no gas.** It is filled with the loop of section 7, as now. When it is full, it is left for a day
   with its high port at the highest point, so that the last bubbles reach the reservoir. Then it is topped up and the
   line to the reservoir is closed and taken off at the dry-break coupling.
2. **A sealed bellows replaces the open reservoir.** A small bellows (or a bag of FEP film in a rigid pot) sits on the
   middle of the back plate and stays connected to the cell with no valve, as the reservoir did. It takes the thermal
   expansion: ±0.17 L for ±15 K in a 5 cm cell, ±0.27 L in an 8 cm cell. It is half full at 20 °C. Its outside is
   vented to the nitrogen bag. A soft bellows keeps the pressure at its port close to the room's, so the cell is never
   closed off from its expansion volume (section 6) and nothing changes when the cell turns.

**The loads on the window then drop.** The pressure at a point of the window is now set by its height relative to the
bellows, which sits at the middle of the back plate. No point of the liquid is more than 29.4 cm from the bellows.
Therefore the window carries at most 2.5 kPa, in every orientation and at every moment of the turn, instead of
5.7 kPa for a standing cell with a reservoir. The upper half of a standing window is at up to −2.5 kPa, so it is pulled
in slightly. The ribs are glued to the window and to the back plate, so they carry tension as well as compression. If
we prefer a positive pressure everywhere, a light spring on the bellows can add 2.5 kPa. The largest load is then
5 kPa, still below the present design load.

**What else changes.**
- The leak containment must work in both positions. A tray under the cell does not, so each cell sits in a sealed
  outer bag that drains to a bottle (section 9 already proposes it for the top arm).
- The filling loop and the dry-break couplings stay. They are now used only to fill and to empty the cell.
- A bubble that forms later (outgassing or a slow leak at a joint) moves at every turn. Each port keeps a small bleed
  valve, so that a bubble can be let out at the port that is high in that orientation.
- The frame must turn slowly and without shocks. A full cell at 2 g is near the long-term limit (section 6).

**What we do not know yet.** We have no supplier for a bellows or a bag that is compatible with LAB. Stainless
edge-welded bellows are compatible but cost of order €1k each (an estimate). The EPDM membranes of heating expansion
tanks swell in hydrocarbons and cannot be used **(ask)**. Whether the last bubble can be removed without a vacuum fill
is to be tested on the prototype cell.

**Recommendation.** Since the frame turns twice a day, we recommend the sealed cell with a bellows. It turns with the
frame, it needs nobody to move a reservoir, and it lowers the largest load on the window from 5.7 to 2.5 kPa. The open
reservoir stays the fallback for a cell that is never turned.

## 8. The PMTs

- **Each PMT is pressed against the outside of an end wall**, with a silicone optical pad or optical grease, by a
  spring in its holder. The end wall is the optical window. It is 12 mm of polished cast acrylic, which transmits the
  scintillation light (about 430 nm).
- **The holder is fixed to the frame of the cell, inside the light-tight housing.** The PMT, its base and its magnetic
  shield can be mounted before or after filling, and exchanged with the cell full.
- **One or two 2" PMTs per end wall.** With the 8 borrowed tubes, four arms have one PMT per end. Whether this is
  enough is a question for the reach fit (section 11) and for the prototype.

## 9. Tests before any liquid goes in

1. **Measure the window sheet** with a micrometer along its edges before gluing. Reject a sheet below 3.2 mm.
2. **Leak-test with nitrogen at 7 kPa**, which is 1.25 times the design pressure and equals a water column of 73 cm.
   A U-tube manometer shows the pressure and whether it holds overnight. The gas reaches this pressure through a
   water column of that height, not through a regulator.
3. **Measure the bulge** of the window during this test with a dial gauge at the centre of a channel. The model gives
   0.13 mm at 5.7 kPa. A much larger value means a rib joint has failed.
4. **Fill the cell standing, on a tray, and leave it for one to two weeks.** Look for drops at the joints, and for
   fine cracks (crazing) at the rib joints and at the ports.
5. **Only then** mount the cell on an arm. The top arm comes last, since a leak there drips onto the SiPM wall and
   the Micromegas.

**Leak containment.** Each cell sits in a tray or in a sealed outer bag that drains to a bottle. For the top arm this
bag is under the window, and a thin foil (0.1 mm) adds almost no material in front of the liquid. LAB has a high
flash point (about 143 °C), but it softens some plastics and rubbers, so it must not reach the cables or the chambers.

## 10. How the 70 L are used

| | liquid per cell | four cells | with reservoirs (4 × 0.33 L) and lines |
|---|---|---|---|
| 5 cm cell | 16.3 L | 65.2 L | about 67 L |
| 8 cm cell | 26.0 L | 104 L | about 106 L |

- **With 70 L, four arms mean 5 cm cells, and the reserve is about 3 L.** The prototype cell must therefore be one of
  the four, or more liquid must be found (**ask** Pierfrancesco).
- **8 cm cells on four arms need about 36 L more.**
- The ribs displace 0.5 L per 5 cm cell, which is already subtracted.

## 11. Geant4 check (run R12)

**Correction, 11 Dec 2026 (evening): R12 placed every calorimeter too close to the SiPM wall.** Its front is 2.5 cm
behind the back of the SiPM container, about 37.4 cm from the beam. At n_TOF the small plastics were measured 6.1 to
6.5 cm behind the container, about 41.4 cm from the beam (MX17_Full_Geant `SimConfig.hh`, `gap_sipm_to_plastic_cm`).
Dylan asked that the calorimeter be placed at the n_TOF distance. Run R12n repeats R12 for the LAB cell (4 mm window,
6 ribs) and the bare PVT plate in this geometry, with three more changes that Dylan asked for:
- The face is 64 cm across (u), so that it covers the same angle as the 58 cm face of R12.
- The face is 58 cm along the beam (v). It mirrors the Micromegas, whose active area is 39.9 cm across and 36.0 cm
  along the beam, because a passivated band of about 19 mm sits at each end of the strip plane along the beam
  (`SimConfig.hh`, measured Aug 2026). Therefore 64 × 36.0 / 39.9 = 58 cm.
- The LAB is 4.5 cm deep, the most that the 70 L allow with this face. Four cells of 64 × 58 × 4.5 cm hold 66.8 L, or
  about 68.6 L with the reservoirs and lines. The PVT plate stays at 5 cm.
R12n was fitted on 13 Dec. Section 11d gives its result, and section 11c uses it. Sections 11a and 11b describe R12
(the closer, 58 × 58 cm geometry) and are kept because they explain the effects.

**Status on 11 Dec 2026 (R12): the run is finished and fitted.** All 13,721 jobs ended with exit code 0, and the reach fits
of the six calorimeters are in `liquid/out/cell_nd_reach_v1.csv`. Section 11b gives the result, and section 11c the
baseline that Dylan chose from it.

The run simulates three calorimeters behind the SiPM wall, each for four arms, all 20 SiPM bars and the wall-only
PAIR trigger, on the built Cu hemisphere target:

| name | calorimeter |
|---|---|
| `lab8` | the cell of Table 1: LAB behind a 4 mm acrylic window, 5 ribs of 4 mm |
| `thin8` | the same cell with a 2 mm window on 14 ribs of 2 mm (Table 3b) |
| `pvt8` | a bare PVT plate of the same face, with no window |

Each calorimeter is 8 cm deep and is scored in a front part of 5 cm and a rear part of 3 cm. One run therefore gives
the 5 cm and the 8 cm depth. The samples are the X17, the four IPC samples, the ⁸Be γ lines (twice: a standard run with
the singles, and a high-statistics run for the external conversions) and cosmic muons.

### 11a. First look (200,000 X17 events per calorimeter, sizing test, 9 Dec)

We call E_sum the energy of the two arms of a pair,
summed over the SiPM wall and the calorimeter. The median E_sum of the X17 pairs is 8.7 MeV in `lab8` and 11.3 MeV in
`pvt8`. The acrylic window and the ribs therefore take about 2.7 MeV of the pair's energy. A lepton loses about
0.9 MeV in 4 mm of acrylic at normal incidence, and the leptons cross the window at an angle. The rear 3 cm holds only
about 2 % of the calorimeter energy in both cases, so 5 cm of depth contains the leptons.

This first look says that the window is not a small effect. It does not yet say what the window costs in beam days.
That number needs the fit with all backgrounds, with the E_sum window re-optimised for each calorimeter
(`liquid/sim/cell_nd.py`).

### 11b. The reach (fits of 11 Dec)

The fit (`liquid/sim/cell_nd.py`) uses the X17, the four IPC samples, the ⁸Be γ lines and the cosmic muons. It
includes the Micromegas pointing cut at 15° and the time of flight. The window on E_sum is scanned for each
calorimeter, and the best window is kept. We give the beam days to 3σ at 1 µA on the Li target of the proposal, for
four arms and all pairs together. We fit with two energy responses. The "calibrated" response has a stochastic term
of 0.20 √MeV and a constant term of 5 %. The "poor" response has 0.35 √MeV and 15 %.

*Table 11. Beam days to 3σ, four arms, all pairs. In brackets: the two random halves of the MC.*

| calorimeter | E_sum window (MeV) | calibrated | poor |
|---|---|---|---|
| `pvt5`: PVT plate, 5 cm | 9–16 | **19.1** (18.0, 18.6) | 57.4 (48.8, 47.0) |
| `pvt8`: PVT plate, 8 cm | 11–16 | **19.2** (17.4, 18.5) | 43.8 (34.5, 40.3) |
| `thin8`: LAB 8 cm, 2 mm window, 14 ribs | 11–16 | 27.5 (24.7, 24.0) | 53.2 (41.8, 44.4) |
| `lab8`: LAB 8 cm, 4 mm window, 5 ribs | 11–16 | 30.7 (26.8, 26.7) | 61.5 (42.7, 52.3) |
| `thin5`: LAB 5 cm, 2 mm window, 14 ribs | 11–16 | 36.6 (34.9, 31.0) | 89.7 (75.1, 69.0) |
| `lab5`: LAB 5 cm, 4 mm window, 5 ribs | 11–16 | 37.8 (33.6, 32.2) | 77.0 (61.9, 56.1) |

The window is that of the calibrated fit. The horizontal and the vertical pair alone are in the CSV file. Figure 6
(left) shows the same table.

![R12 reach](out/fig6_r12_reach.png)

*Figure 6. Left: the beam days to 3σ of the four R12n calorimeters (top) and the six R12 calorimeters (bottom), for
the two energy responses. The black ticks are the two halves of the MC. Right: the two baseline options of section 11c
in the R12n geometry, days against the cost of four arms (square: central
value, line: range, tick: the PVT plates at TNE's raw-plate price). Code: `liquid/sim/r12_summary.py`.*

What the table shows:

1. **The acrylic window costs a lot of reach.** The PVT plate, which has no window, needs 19 days. The best LAB cell
   (`thin8`) needs 27.5 days, which is ×1.4 more. The 4 mm cell (`lab8`) needs 31 days, which is ×1.6 more. The options
   study said that LAB and PVT are within 7 % (`SCINT_OPTIONS.md` §0, point 5). That toy took the energy lost in the
   window at normal incidence, about 0.9 MeV per lepton. Geant4 shows that the pair loses about 2.7 MeV in the window
   and the ribs (section 11a), because the leptons cross the window at an angle. Geant4 therefore replaces the toy here.
2. **5 cm of PVT is enough.** The 5 cm and the 8 cm plate give the same days (19.1 and 19.2).
3. **5 cm of LAB is not enough to remove the cosmic muons by energy.** In the E_sum window the 5 cm LAB cell keeps 960
   cosmic events of the simulated exposure, against 38 for the 8 cm cell and 58 for the 5 cm PVT plate. Nearly all of
   them are in the vertical pair. For this reason `lab5` needs 81 days with the vertical pair alone and 62 days with
   the horizontal pair alone. A likely reason is that a muon crossing two 5 cm layers of LAB leaves a sum close to the
   top of the window, because LAB has a lower density than PVT. We have not checked this reason.
4. **The thin window does not help at 5 cm.** `thin5` and `lab5` give 36.6 and 37.8 days, which agree within the MC
   statistics. At 8 cm the thin window gains about 10 % (27.5 against 30.7 days).
5. **The energy response matters as much as the calorimeter.** The poor response needs ×2 to ×3 the days of the
   calibrated response, for every calorimeter. The light yield and the calibration of whichever calorimeter we build
   are therefore worth as much care as the choice itself.

**The MC statistics.** The fit was repeated on two random halves of the MC (signal and background). With the calibrated
response the halves give 3 % to 15 % fewer days than the full sample. A fit on fewer MC events is more optimistic,
so the full-sample days are probably also a little optimistic, by up to about 10 %. With the poor response the halves
are up to 40 % lower, and those numbers are less reliable. In every half the ranking of the six calorimeters is the
same.

### 11c. The baseline (Dylan, 11 Dec 2026; days and costs from R12n, 13 Dec)

Dylan chose two options as the baseline, one calorimeter per arm. The same cell or plate serves two arms in slot 1 and
four arms in slot 2. Table 12 gives them in the R12n geometry (section 11d), which is the one we will build: the
calorimeter at the n_TOF distance and a face of 64 × 58 cm.

*Table 12. The two baseline options (R12n). Days: four arms, all pairs, calibrated response. Costs: the stack behind
the wall (cell or plate, wrapping, housing, light guides, liquid handling), k€, central value (range), from
`SCINT_OPTIONS.md` Table 1 (58 × 58 cm). For the 64 × 58 cm plate only the raw-plate part is scaled up by 10 %, which
is a scaling estimate. Neither option has a quote.*

| option, per arm | days to 3σ, four arms | cost, 2 arms | cost, 4 arms | cost, 4 arms, plates at TNE's price |
|---|---|---|---|---|
| **A. LAB cell 64 × 58 × 4.5 cm**, 4 mm window on ribs, one 2″ PMT per end | 47.9 | 5 (2–12) | 9 (4–21) | 9 |
| **B. PVT plate 64 × 58 × 5 cm**, one PMT per end | 22.5 | 8 (4–31) | 16 (9–62) | 30 |

- **Option A uses the liquid we have.** Four cells of 64 × 58 × 4.5 cm hold 66.8 L, or about 68.6 L with the
  reservoirs and lines, out of the 70 L. It is the cheaper option, and it needs about twice the beam days of option B
  (47.9 against 22.5 days). In R12 the ratio was also about two (37.8 against 19.1 days).
- **Option B gives the best reach of the two.** It needs no window, no filling, no expansion volume and no leak
  protection, and it can be turned in any orientation. Four plates of 64 × 58 × 5 cm hold 74.2 L of plastic. At
  Pierfrancesco's €0.064 per cm³ the raw plates cost about €4.8k, and at TNE's €0.26 per cm³ about €19.3k.
- **What decides between them.** Option B saves about 25 beam days at 1 µA for €7k (Pierfrancesco's plate price) to
  €21k (TNE's price) more. Each beam day saved therefore costs €280 to €830, a little less than in R12 (€300 to
  €1,000). The TNE raw-plate quote (asked by Gervino) still decides. Our preference is option B, unless that quote
  comes in near the top of its range.
- **Not chosen.** The 8 cm LAB cell needs 32.3 days in R12n, but four such cells need about 119 L of LAB, which is
  49 L more than we have, at no price yet. The 8 cm PVT plate needs 20.8 days, only 8 % fewer than the 5 cm plate,
  for 60 % more plastic.

**Follow-up (13 Dec 2026):** the size, light collection, PMT ends and light guides of the option-B plate are in
`thick_plastics/PLATE_SIZE.md` (toy size scan, Geant4 run R12z, ray tracer, layout).

### 11d. Run R12n: the calorimeter at the n_TOF distance (fits of 13 Dec)

R12n repeats R12 for the LAB cell (4 mm window on ribs) and the bare PVT plate, in the geometry described at the top
of section 11. The calorimeter front is 6.1 to 6.5 cm behind the SiPM container, as at n_TOF, and the face is 64 cm
across and 58 cm along the beam. As in R12, each calorimeter is 8 cm deep and is scored in a front part and a rear
part. The front part is 4.5 cm for the LAB (variant `lab45n`) and 5 cm for the PVT (variant `pvt5n`). The run has the
same samples as R12. All 9,490 jobs ended with exit code 0 (12–13 Dec; no job was held, two were evicted and
restarted). The fit is the same as in section 11b.

*Table 11n. R12n: beam days to 3σ, four arms. In brackets: the two random halves of the MC. The last two columns are
the background events in the E_sum window for the calibrated fit (beam, cosmic muons). R12 values for the closest
R12 calorimeter in italics.*

| calorimeter | E_sum window (MeV) | calibrated | poor | horizontal / vertical pair alone | beam bkg | cosmic bkg |
|---|---|---|---|---|---|---|
| `pvt5n`: PVT plate, 5 cm | 9–16 | **22.5** (21.1, 21.4) *(R12: 19.1)* | 66.3 | 44.8 / 49.4 | 23,800 | 64 |
| `pvt8n`: PVT plate, 8 cm | 11–16 | **20.8** (21.0, 18.8) *(19.2)* | 49.7 | 47.1 / 42.9 | 10,600 | 22 |
| `lab8n`: LAB 8 cm, 4 mm window | 11–16 | **32.3** (26.6, 27.4) *(30.7)* | 59.7 | 61.7 / 68.6 | 1,900 | 36 |
| `lab45n`: LAB 4.5 cm, 4 mm window | 11–16 | **47.9** (43.3, 40.0) *(5 cm: 37.8)* | 115 | 78.1 / 106 | 1,700 | 2,630 |

Figure 6 (left, top four rows) shows the same table. Code and full numbers: `liquid/sim/r12_summary.py`,
`liquid/out/fig6_r12_reach.csv`, `liquid/out/cell_nd_reach_v1.csv`.

What the table shows:

1. **Moving the calorimeter back costs the PVT plate and the 8 cm LAB cell 5 % to 18 % in days.** The 5 cm PVT plate
   goes from 19.1 to 22.5 days, and the 8 cm LAB cell from 30.7 to 32.3 days. The signal in the window falls by about
   10 % for the PVT plate (297 to 269 events per day). A likely reason is that the face along the beam stayed at 58 cm
   while the plate moved about 4 cm further from the beam, so it covers a smaller angle along the beam. We have not
   checked this reason.
2. **The 4.5 cm LAB cell loses the most, because of the cosmic muons.** It needs 47.9 days, against 37.8 days for
   the 5 cm cell of R12. In the E_sum window it keeps about 2,630 cosmic events of the simulated exposure, against
   960 for the 5 cm cell of R12 and 36 for the 8 cm cell. The vertical pair alone needs 106 days, and the horizontal
   pair alone 78 days. A simple estimate supports the reason given in section 11b (point 3). A minimum-ionising muon
   loses about 1.7 MeV per cm in LAB (density 0.86 g/cm³). Crossing two 4.5 cm layers at normal incidence it
   therefore deposits about 15 MeV, inside the 11–16 MeV window. Two 8 cm layers give about 27 MeV, and two 5 cm PVT
   plates (about 2.0 MeV per cm) about 20 MeV, both above the window. This estimate ignores the SiPM bars and the
   window, so it is not yet a check with the simulated muons.
3. **5 cm of PVT is still nearly enough.** The 8 cm plate gains 8 % (20.8 against 22.5 days). In R12 the two depths
   gave the same days.
4. **The MC halves behave as in R12.** With the calibrated response the halves give between 1 % more and 18 % fewer
   days than the full sample, so the full-sample days may be a little optimistic. The ranking of the four calorimeters is the same in
   every half.

## 12. Limits and open points

- **R12, the 5 cm variants.** `lab5`, `thin5` and `pvt5` are the front 5 cm of the 8 cm volume. The rear 3 cm is
  present in the simulation but is not read. A real 5 cm cell has its acrylic back plate there instead. The effect on
  the leptons should be small (the rear 3 cm holds about 2 % of the energy), but we have not simulated a true 5 cm cell.
- **R12 and R12n, the cosmic muons in the thin LAB cell** (section 11b, point 3; section 11d, point 2): a simple dE/dx
  estimate supports the reason, but we have not checked it with the simulated muons. A thin LAB cell may also need a
  cosmic cut that does not use E_sum alone (for example the energy balance between the two arms).
- **The mechanics (sections 2 to 8) are for a 58 × 58 × 5 cm cell.** The R12n cell is 64 × 58 × 4.5 cm. The window,
  the ribs and the expansion numbers must be recalculated for it before a drawing is made.
- **R12, the energy response** is put in by hand (calibrated or poor), not from a light simulation. The prototype
  measures the real one.
- The plate model is linear and treats the ribs as rigid supports of zero stretch. It has no stress concentration at
  the glue fillets, at the ports or at the corners. A finite-element check by the workshop or an engineer should
  come before the drawing is released.
- The 5 MPa limit comes from Daya Bay's vessels and their liquid. No test of our liquid on our acrylic exists. The
  two-week soak of section 9 is that test.
- The creep factor of two is a typical handbook value for PMMA near room temperature, not a measurement.
- The thermal expansion of LAB (0.09 % per K) and its viscosity are approximate values.
- The light collection of a 58 cm wide cell with one PMT per end has not been simulated. The prototype measures it.
- Not designed here: the frame that holds the cell on the arm, the housing, and the PMT holders.
- **(ask)** who builds acrylic vessels for INFN or LNL, and which cement and annealing they use.

## 13. Files

| file | what |
|---|---|
| `liquid/mech/cell_mech.py` | the plate solver, the validation, the scan over ribs and thicknesses, the expansion and closed-cell numbers (35 s) |
| `liquid/mech/cell_layout.py` | Figure 5 |
| `liquid/out/cell_mech_window.csv` | every case: ribs, edge condition, orientation, thickness → stress, deflection, rib load |
| `liquid/out/cell_mech_design.csv`, `cell_mech_checks.csv` | the numbers of the chosen design and its variants |
| `liquid/out/fig4_cell_mech.png` (+ `.csv`), `fig5_cell_layout.png` (+ `.csv`) | the figures |
| `liquid/sim/lxplus/` | the R12 job, submit and merge scripts (copies of lxplus `…/x17_lnl/analysis/r12/`) |
| `liquid/sim/cell_nd.py`, `liquid/sim/run_r12_fits.sh` | the R12 reach fits (E_sum window scan, reach, MC halves) |
| `liquid/out/cell_nd_scan_v1.csv`, `cell_nd_reach_v1.csv` | the window scan and the reach of the ten calorimeters (R12 and R12n) |
| `liquid/sim/r12_summary.py`, `liquid/out/fig6_r12_reach.png` (+ `.csv`) | Figure 6, Table 11 and Table 11n |

Run with `~/PycharmProjects/nTof_x17/.venv/bin/python liquid/mech/cell_mech.py` (needs scipy and pandas).
