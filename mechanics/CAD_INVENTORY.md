# 3D models of the MX17 set-up: what we have and what is missing

*7 December 2026; the n_TOF apparatus added 10 December 2026. Collected from Dylan's CERN mail, the laptop and the repos. The files themselves are not in this
repo. The master copy is on EOS, in `/eos/experiment/ntof/data/x17/cad/` (30 files, checked by md5). A working copy is
on the desktop, in `$WORK_DATA/lnl_x17/cad/`.*

## 1. Why this list

The LNL two-arm test needs a stand, and Dylan wants to build it from the n_TOF mechanics rather than buy a new one
(`STAND_REUSE.md`). To design the changes we need the 3D models of every part that goes on the stand. This page lists
the models we have, where each one came from, and what is still missing.

![The five CAD files we have, rendered from the STEP files](figures/cad_contact_sheet.png)

## 2. What we have

The table lists every 3D file found. The folder is relative to the EOS copy. The thumbnails are in `figures/cad_*.png`.

| folder | file | what it is | made by, date | size of the part |
|---|---|---|---|---|
| `mx17_module/` | `MX17 2026 v1.3 05 06 2026.stp` | One Micromegas module: window, flanges, drift cage, readout board, M1 cards, SHV box, support plate. The drift-cage boards show the three 5 mm field-cage rings (nTof_x17 `docs/detector_spec/FIELD_CAGE.md`) | Timoté Dannely-Lamborion (CEA), Solid Edge, 5 Jun 2026; mail "MX17 up to date CAD", 8 Jun; Stephan resent the same file (same md5) on 16 Dec 2026 | 536 × 483 × 62 mm |
| `mx17_module/v1.2_2026-02-11/` | `MX17 2026 v1.2.stp`, SHV box and HV cover | The earlier version, and the 3D-print files of the SHV box and its cover | Timoté (CEA); mail "Urgent needs", 19 Feb 2026 | |
| `liquid_cell/` | `LS X17.step` | The n_TOF liquid-scintillator can (45 × 45 cm face, neck to one PMT) | Pierfrancesco, Shapr3D, Jun 2026 (from the laptop) | 518 × 135 × 671 mm |
| `liquid_cell/` | `assembly of scintillators.stp` | Four 3D-printed clamps ("pince scintillateur") designed for the cans; the cans inside are empty placeholders. **Not used at n_TOF:** new clamps were printed and the cans were held with zip ties (Dylan, 7 Dec 2026, from memory), so this file does not show what was mounted | Timoté (CEA), 25 Jun 2026 | 479 × 62 × 393 mm |
| `plastic_paddle/` | `paletta_e_supportoPM.stp` + `.pdf` | A 200 × 492 × 24 mm plastic paddle with its light guide and the XP2982 PMT holder | Giorgio Cotto (Torino), 25 Jun 2026; mail "Fwd: Disegni 3D" | 200 × 69 × 663 mm |
| `ntof_apparatus/` | `X17 x4 22 07 25_2025-10-21.step` (671 MB, md5 `9ee0593c…`) | The n_TOF set-up with its four arms: four SiPM wall planes in their frames, the four MX17 modules, the corner brackets, and a fragment of the outer frame (section 2.1) | Pierfrancesco, Shapr3D export of 10 Dec 2026; the parts are dated 9–21 Oct 2025 | 650 × 690 × 690 mm (the box of wall planes) |
| `lnl_target/` | `sketch li target X17.step` | Pierfrancesco's sketch of the LNL Li target end | Pierfrancesco, Oct 2026 (also in `x17_facility_search/lnl/mech_models/`) | 151 × 369 × 146 mm |
| `concepts/` | `lnl_stand_beam.step`, `lnl_stand_cosmic.step` | Our concept of the LNL stand (section 4) | `stand_reuse.py`, 7 Dec 2026 | |

Other material in the same folder:

- `ntof_frame/photos/`: nine photos of the n_TOF set-up, 29 Jun to 22 Jul 2026 (the six of 7–22 Jul are also in
  `planning/model3d_ref/` at reduced size).
- `quotes/OC26-0450_…pdf`: the New Ingenia offer for the Bosch 30 × 30 profile of the n_TOF liquid-cell holders
  (22 Jun 2026, CHF 1,638). It is the parts list of those holders, and it gives the unit prices we use in section 4.
- `quotes/5127_…pdf`: the apra-norm offer for the 6U crate parts (27 Mar 2026), not a 3D file.
- `sim_geometry_2026-06/`: the geometry drawings Dylan sent on 18 Jun 2026 ("Current Geometry Plans").

Already in the repos, and not copied:

- The as-built module geometry used by Geant4, read from the v1.3 STEP: MX17_Geant `shared/MX17ModuleGeometry.hh`, with
  the comparison in `design/GEOMETRY_FROM_CAD.md`.
- The readout PCB gerbers: MX17_Geant `design/gerbers/`.
- A 3D export of the simulated detector: MX17_Documentation `detector_geo_100.glb`.
- Our planning mock-up of the whole test: `planning/model3d.py` (sizes with their sources).
- Since 7 Dec 2026 the 3D model of the items page draws the v1.3 module itself: `planning/mx17_cad_mesh.py` meshes the
  STEP into `site/assets/mx17_module.bin` (42k triangles).

### 2.1 The n_TOF apparatus file (received 10 December 2026)

Pierfrancesco resent the "3D drawings of the whole apparatus" on 10 Dec 2026. Dylan downloaded the file on the laptop.
Copies are on EOS (`ntof_apparatus/`) and on the desktop (`$WORK_DATA/lnl_x17/cad/ntof_apparatus/`), with the same md5.
`ntof_apparatus_cad.py` reads it (~4 min, ~6 GB of memory) and draws the figure below.

![The n_TOF apparatus file](figures/cad_ntof_apparatus.png)

*Figure. The n_TOF apparatus file. Left: 3D view. Right: the end view, looking along the beam. Grey: the SiPM wall
planes. Blue: the MX17 modules. Orange: the corner brackets. Green: the loose body, a fragment of the outer frame.*

The file shows the four arms as designed in October 2025. The beam runs along the file's x axis. We read these sizes
from it:

- The four SiPM wall planes ("Modifica_Camera", 9 Oct 2025) bolt together into a square box. The box is 650 mm long
  along the beam and 690 × 690 mm across. Each wall plane is 650 × 569 × 39 mm. It holds two 620 × 569 × 2 mm plates,
  a bar frame ("Staffa7/8/9") and ten modules of three scintillator bars ("Assieme_3_Scintillatori", 20 Oct 2025).
  The wall planes sit 306 to 345 mm from the beam axis.
- Each wall plane carries one MX17 module ("detecteur X17 x1_Modificato") on corner brackets ("Staffa5", "Staffa6").
  The Mylar window of every module is at 205 mm from the beam axis. This agrees with the 204 mm of the Geant4 placement.
- The outer aluminium profile frame of the photos (the tall frame that carries the wall planes at EAR2) is **not** in
  the file. The only part of it is an unnamed loose body of three solids, which form two corner posts. The first post
  has a 55 × 55 mm section, in two pieces 618 mm and 170 mm long. It sits in the gap between two wall planes, 284 to
  339 mm from the beam on both axes, and runs 783 mm along the beam. The second piece, at the next corner, is an
  87 × 77 mm angle, 800 mm long, that wraps round the outside of that corner. The other two corners have nothing. So the
  frame's posts sit **inside** the box's corners (within 345 mm of the beam), and not at 400 mm as our photo estimate
  assumed. Dylan (10 Dec): the corners were square. So we take the square post at all four corners and leave the angle
  piece out. The end squares and cross members of the frame are not in the file. Dylan (10 Dec, afternoon): all the profiles were joined with L brackets at the corners, and the frame has its own end squares (their profile size: ask).
- **The passive mechanics as one table (10 Dec 2026).** `ntof_mechanics.py` reads the mesh dump and writes
  `ntof_mechanics.json`: 248 boxes in the Geant4 frame (wall plates, bar frames, corner brackets, the four posts), each
  with its fill fraction and mass (40.6 kg of aluminium, (ask) whether some parts are steel), made symmetric where the
  file is incomplete. `ntof_frame.py` takes the frame's size from it, and so do the stand concept, the 3D model of the
  page, the item list and the plastics toy. The same table goes to Geant4 as `out/ntof_mechanics_g4.csv`, with the wall
  planes moved ~2 mm onto the measured SiPM wall front: MX17_Full_Geant `--mechanics data/geometry/ntof_mechanics_g4.csv`
  (main and lnl_cell). There the boxes are overlap-checked one by one; 30 small bracket pieces overlap the sim's chamber
  model (a few mm different from this CAD at the corners) and are left out.
- Interactive 3D view of the file, with the missing corner posts and wall parts filled in by symmetry (orange, a
  180° turn of real parts about the beam, Dylan 10 Dec: "the same on all sides"), and the EAR2 photos:
  <https://dylan-neff.web.cern.ch/notes/ntof-apparatus-3d.html> (`ntof_apparatus_mesh.py` → `ntof_apparatus_viewer.py`).
- One wall plane (+X in the viewer) is incomplete in the file: one plate, one frame bar and 8 of its 20 scintillator
  bars are empty shapes, probably an export problem.
- The file is the design of October 2025. It does not show what was changed at EAR2 in 2026 (the liquid-cell holders,
  the clamps of the cans).

## 3. What is missing

The parts in this table have no 3D model in hand. The list is in order of how much the LNL stand needs them.

| part | who has it | how to get it |
|---|---|---|
| **The outer profile frame of the n_TOF set-up** (the tall aluminium frame that carries the arms at EAR2) | INFN: Giorgio De Angelis finished "i supporti per le micromegas" and Evaristo Cisbani's group shipped "il frame micromegas" (mail of 13 Jun 2026) | The arms and their brackets came on 10 Dec 2026 (section 2.1), but the outer frame is not in that file, apart from three loose pieces. **Ask Pierfrancesco whether the outer frame is in another file.** Until then, measure it at EAR2. |
| The SiPM wall planes and their frames ("cornici", reworked in Bologna) | Cisbani's group, INFN Roma | Their notes and photos are on the INFN share `pandora.infn.it/ws-pianiscintillatori/` (credentials in the mail of 13 Jun 2026). Ask Cisbani for the CAD. |
| The LNL CN beam-line end and the floor around it | LNL | Ask Pierfrancesco for a drawing of the line end (flange, pipe supports, floor, beam height). |
| **The holders of the liquid cells and plastics added for July 2026** (Bosch 30 × 30 extensions outside the frame) | nobody: **no CAD exists** | Searched again on 10 Dec 2026 (mail from Stephan, Timoté and Pierfrancesco). Stephan and Timoté built them at CERN on 29–30 Jun 2026 in the workshop (cut, drill, "lego"), with no drawing (mail "Support installation MX17/nTOF", 18–19 Jun). The only record is the order (`quotes/OC26-0450`: 30 × 30 profile 8 × 800, 16 × 600, 16 × 200, 2 × 2000 mm, brackets, nuts) and the photos (`ntof_frame/photos/`, the holder with a tape measure on 17 Jul). Timoté's clamps (`assembly of scintillators.stp`) were dropped on 29 Jun, because the cans had to go one vertical and one horizontal. |
| The clamps actually used for the n_TOF cans (printed later, then zip-tied) | whoever printed them (ask) | Not needed for LNL, since the cans are not reused. |
| The new parts for LNL: liquid bars and housing, plastic mounts, base | nobody yet | We draw them (section 4 starts this). |

Our estimate of the outer frame comes from the photos, and section 4 shows that the result depends on its exact size. For
this reason the outer frame's drawing, or a tape measure at EAR2, is still the first thing to get.

## 4. What we built from it

`stand_reuse.py` puts two real v1.3 modules at the n_TOF positions, draws the frame from the photos, adds a base and
holders for the liquid, checks for clashes, and prices the parts. The result is in `STAND_REUSE.md`. The frame's size is
kept in one place, `ntof_frame.py`, which the 3D model of the page (`planning/model3d.py`) and the item list also read.

## 5. How the files were found

We searched the CERN mailbox through the Claude Hub mail API for about 90 terms in English, French and Italian (step,
stp, CAD, disegni, meccanica, profilé, frame, wetransfer, the builders' names, …). We read only the threads about
mechanics. We then searched the desktop, the laptop and EOS for STEP files. The laptop had the liquid-can STEP
(`~/x17/LS_Stuff/`, `~/Downloads/mail-3d-files/`), which the mail did not have.
