# The thick PVT plate: its size, its light and its PMTs

2026-12-13, at Dylan's request. The R12n Geant4 run made the 5 cm PVT plate (option B of `liquid/CELL_DESIGN.md` §11c)
the calorimeter with the best reach: 22.5 beam days to 3σ for four arms with a 64 × 58 × 5 cm plate per arm. Dylan
asked four follow-up questions:

1. How much does the reach gain if the plate grows, keeping its aspect ratio?
2. How is such a plate built, and how does the light travel in it? Is there a problem from one end to the other?
3. Should the PMTs sit on the two long ends (left/right) or on the top/bottom ends? On left/right the PMTs of
   neighbouring arms may hit each other.
4. Do we build the light guides ourselves or order them?

**Status.** Section 2 has a geometric toy now and a Geant4 run (R12z) on lxplus; the Geant4 numbers replace the toy
when they are fitted. Sections 3 to 6 are estimates: a ray tracer written for this note, the arm geometry from the
n_TOF CAD and the LNL line from a photo. Nothing has been built or measured.

**Names.** We call the two ends of the 64 cm axis (u, across) the **side ends**, because they face the neighbouring
arms; these are Dylan's left/right. We call the two ends of the 58 cm axis (v, along the beam) the **beam ends**,
because they face upstream and downstream; these are Dylan's top/bottom. A **fish-tail** is a flat light guide that
narrows from the plate's end face to the PMT window.

## Detector description changed on 2026-12-14: what this folder still carries

- The reach of 22.5 days comes from run R12n (and R12z, submitted 2026-12-13), made from lxplus with the 1.70 mm CAD board. The mesh is most likely the placeholder weave (0.0067 g/cm²). The lxplus copy that these runs build from (`/afs/cern.ch/work/d/dneff/git/x17_lnl/MX17_Geant`) still had the placeholder weave when it was read on 2026-12-14, in a module header dated 2026-10-08. The toy of this folder (`plate_size_toy.py`) uses `T_MM = 0.03 X0` and `E_TH = 5.25 MeV` from `x17_facility_search/lnl/plastic_size.py`. `T_MM` was fitted with the 1.70 mm board and is probably too high for the production board.
- Estimates from `MX17_Geant/reports/board_2026-12-14/REPORT.md` for single electrons. Above about 4 MeV the fraction that reaches the counters changes by less than 0.01. For legs of 1.5 to 2 MeV it rises by 0.07 to 0.1. The scattering behind the production board is 0.67 to 0.72 times the old one (8 MeV: 7.6° against 11.3°). No estimate exists for this study itself, so the direction is an inference.
- Still to do: refit `T_MM` in `x17_facility_search/lnl/plastic_size.py` first, then rerun `plate_size_toy.py`. The light and PMT results (`optics.py`) do not depend on the board.
- Ledger: `/home/dylan/PycharmProjects/nTof_x17/docs/detector_spec/CHANGES_2026-12-14.md`.

## 0. Summary

1. **Growing the plate gains at most about 14 % in beam days, and most of it by 70 × 64 cm** (section 2, toy; the
   Geant4 run R12z is on lxplus). The 64 × 58 cm plate needs 22.5 days. Keeping the aspect ratio, 70 × 64 cm needs
   about 20.4 days (−9 %) for 21 % more plastic, and 76 × 69 cm about 19.7 days (−12 %) for 41 % more. A plate with no
   edge at all would need 19.4 days. The accepted leptons land in a square of about 64 × 64 cm, set by the shadow of
   the 50 × 50 cm SiPM wall. Our plate is a little short along the beam, so growing along the beam helps first, and
   keeping the aspect ratio is as good as any other way to grow per square metre. A centred plate cannot be wider than
   about 76 cm across, or it hits the neighbouring arms.
2. **The light does not fall off from one end to the other** (section 4, ray tracer, an estimate). A 5 cm plate traps
   its light by total internal reflection, so it loses little over one metre, and the light that one guide rejects
   reaches the other tube. Each tube therefore sees the far end about as well as the near end (ratio 0.85 to 1.0).
   What varies is the light across the face, by about 10 % rms, which a light map from cosmic muons and the Micromegas
   impact points can correct.
3. **One 2-inch tube per end gives about 140 photoelectrons per MeV** (65 in a pessimistic setting), well above the 25
   photoelectrons per MeV behind the "calibrated" response of the reach fit. The light is therefore not the limit;
   the calibration of the response across the face is.
4. **Put the PMTs on the beam ends** (Dylan's top/bottom; section 5). On the side ends (left/right) the guides of
   neighbouring arms need the same space in all four corners, and the tubes would reach 80 cm from the beam. On the
   beam ends nothing collides between the arms, and the tubes reach 77 cm upstream and downstream. One obstacle is the
   LNL line's pumping branch under the beam, 48 cm upstream: the bottom arm needs two half-width guides at its
   upstream end (or one guide bent sideways) to pass it, if that line end is used.
5. **The light guides are flat fish-tails of 5 cm UVT acrylic, simple enough to make in a workshop** (section 6).
   Ordering them glued to the plate costs €400–1,500 per guide (estimate) and leaves the delicate glue joint to the
   vendor. We suggest asking TNE for the plate with glued guides in the same request as the raw-plate quote, and making
   them in-house if the raw plates are bought. Tubes glued straight onto the end face give more light but a very
   uneven response; the guides are worth keeping.

## 1. The plate we start from

The R12n plate (`liquid/CELL_DESIGN.md` §11d) is a bare PVT plate of 64 × 58 × 5 cm per arm. Its front face is 6.1 to
6.5 cm behind the SiPM container, about 41 cm from the beam, where the small n_TOF plastics were. The 64 cm side runs
across (u), and the 58 cm side runs along the beam (v). Four arms need 22.5 beam days to 3σ at 1 µA with the
calibrated energy response (0.20 √MeV stochastic, 5 % constant), and 66 days with the poor response (0.35 √MeV, 15 %).

## 2. The size

### 2.1 What sets the acceptance

A pair counts only when both leptons cross a Micromegas and fire a SiPM bar (the wall-only PAIR trigger). The plate
behind the wall then measures their energy. A lepton that misses the plate leaves only the ~1 MeV of the SiPM bar,
so its pair falls out of the E_sum window. The plate therefore has to cover the region where these leptons land, and
nothing is gained beyond it.

Figure 1 (b) shows where the accepted X17 leptons cross the plane of the plate, in the toy of section 2.2. The region
is close to a square of about 64 × 64 cm. It is set by the 50 × 50 cm SiPM wall, whose shadow at 41 cm is about
62 cm on each side. Along the beam the Micromegas (36 cm, 66 cm at 41 cm) is wider than this shadow, and across the
beam (40 cm, 74 cm at 41 cm) as well. The 64 × 58 cm plate is therefore a little short along the beam: about 5 % of
the leptons land beyond |v| = 29 cm, against about 2.5 % beyond |u| = 32 cm (`out/toy_footprint.csv`). This agrees
with the 10 % loss of signal that R12n showed when the plate moved back from 37 to 41 cm with the same 58 cm length
along the beam (CELL_DESIGN §11d, point 1).

### 2.2 The toy (an analytic stand-in, until R12z is fitted)

The toy is the one of `x17_facility_search/lnl/FEASIBILITY_SIM.md` §9 (`lnl/plastic_size.py`). It generates X17 and
Born M1/E1 IPC pairs from the beam spot, follows straight leptons with multiple-scattering kicks behind the Micromegas
and in the SiPM wall, and asks for a Micromegas, a SiPM bar and the plate face in both arms. Its two free numbers
were fitted to Geant4 pair-tags in October. Here we only change the plate: a rectangle u × v at the R12n distance.
The days scale as B/S², where S and B are the X17 and IPC pairs in 125–155°, and we anchor them to the 22.5 days of
the Geant4 fit of the 64 × 58 cm plate. The toy does not include the energy that leaks out of the plate's edge, the
cosmic muons or the γ background. Code: `plate_size_toy.py`, output `out/toy_size.csv`.

![days against the face](out/fig_size.png)

*Figure 1. (a) Beam days to 3σ, four arms at 1 µA, as a function of the plate face per arm, for four ways to grow
the plate (toy, anchored to the Geant4 star at 64 × 58 cm). The dotted line is the toy with no plate edge at all. The
dashed line is the largest centred face that clears the neighbouring arms. (b) Where the accepted X17 leptons cross the
plane of the plate (toy), with three plate outlines.*

*Table 1. Toy: beam days to 3σ for some faces (calibrated response, four arms, 1 µA). Relative cost: plastic volume
compared with the 64 × 58 × 5 cm plate.*

| face per arm (cm) | face (m²) | days to 3σ | change | plastic |
|---|---|---|---|---|
| 56 × 51 (aspect ratio kept, × 0.875) | 0.28 | 30.2 | +34 % | 0.77 |
| **64 × 58 (R12n)** | 0.37 | **22.5** | — | 1.00 |
| 64 × 64 (only longer along the beam) | 0.41 | 21.0 | −7 % | 1.10 |
| 70 × 58 (only wider across) | 0.41 | 21.8 | −3 % | 1.09 |
| 70 × 64 (aspect ratio kept, × 1.09) | 0.44 | 20.4 | −9 % | 1.21 |
| 70 × 70 | 0.49 | 19.9 | −12 % | 1.32 |
| 76 × 69 (aspect ratio kept, × 1.19) | 0.52 | 19.7 | −12 % | 1.41 |
| 76 × 76 | 0.58 | 19.5 | −13 % | 1.56 |
| no edge | — | 19.4 | −14 % | — |

What the toy shows:

1. **The gain flattens quickly.** A plate with no edge at all would need 19.4 days, only 14 % fewer than the 64 × 58
   cm plate. Most of that is gained by 70 × 64 cm (20.4 days, −9 %). Past about 0.5 m² nothing more is gained.
2. **Keeping the aspect ratio is as good as any other way to grow, per square metre.** The aspect-ratio curve and the
   square curve lie on top of each other in Figure 1 (a). Growing only along the beam does almost as well at first
   (64 × 64 cm: −7 % for +10 % plastic), because that is the side that is short. Growing only across gains little
   (70 × 58 cm: −3 %), because across the beam the plate already covers the SiPM wall's shadow.
3. **Shrinking costs much more than growing gains.** At 56 × 51 cm the days rise by 34 %.
4. **The neighbouring arms limit a centred plate to about 76 cm across** (`x17_facility_search/lnl/out/plastics/
   footprint.csv`: half the face plus the pinwheel shift and 1 cm of wrapping must stay below the 41 cm distance of the
   neighbour's front). Along the beam nothing limits the plate except the guides of section 5.

### 2.3 Geant4: run R12z (running)

**Status on 13 Dec 2026: running on lxplus (4,240 jobs, submitted 15:50).** The toy leaves out the energy that leaks out of the plate's edge, the
cosmic muons and the γ background, so Geant4 must confirm it. Run R12z repeats the R12n plate (`pvt8n`) with one
change: each arm carries an oversized 76 × 76 × 8 cm PVT plate, the largest centred face that clears the neighbours,
scored in a front 5 cm and a rear 3 cm. The reduction (`liquid/sim/lxplus/r12z/ill_pairs.py`) sums the plate energy of
every Geant4 step inside 14 smaller faces, centred on the Micromegas, so one run gives all of them:

| index | faces (u × v, cm) |
|---|---|
| 0–6 | the 64 × 58 aspect ratio scaled by 0.81 to 1.19: 52 × 47, 56 × 51, 60 × 54, **64 × 58**, 68 × 62, 72 × 65, 76 × 69 |
| 7–10 | squares: 58, 64, 70, 76 |
| 11–13 | 64 × 70, 64 × 76 (longer along the beam), 76 × 58 (wider across) |

A smaller face cut out of a larger plate is not exactly a smaller plate: a particle that leaves the face can scatter
in the plastic outside and come back. This should be small. The 64 × 58 face is the check, since it must give the
22.5 days of R12n within the MC statistics. The samples and their sizes are those of R12n (X17, the four IPC
samples, the ⁸Be γ lines twice, cosmic muons), plus an X17 sample with a lifetime of 4.9 ps. The smoke test (13 Dec)
confirmed that the 76 × 76 face reproduces the whole plate exactly and that every face gets its own pair table. The
fits run on the desktop, one face at a time (`run_r12z_fits.sh`), as for R12n. The table and Figure 1 will take the
Geant4 days when they exist.

## 3. How the plate is built

A thick plate detector has five parts: the plate, its wrapping, the light guides, the PMTs and a light-tight
housing. This section describes each part. Section 6 gives the costs and who can make the guides.

1. **The plate.** The plate is cast PVT of the EJ-200 / BC-408 class (Eljen or Luxium, sold in Italy through TNE and
   Scionix): 10,000 photons per MeV, emission peak at 425 nm, bulk attenuation length about 4 m. The two large faces
   stay as cast, since a cast face is already optically flat. The four edges are diamond fly-cut, or machined and
   polished, because the light reaches the PMTs through two of them. A 64 × 58 × 5 cm plate weighs 19 kg (density
   1.03 g/cm³), and a 70 × 64 × 5 cm plate 23 kg.
2. **The wrapping.** The wrapping is a reflector with an air gap, then a black light-tight layer. The reflector is
   aluminised mylar or a multilayer film (ESR), or a diffuse white sheet (Tyvek). It must not be glued or taped onto a
   face: the light travels by total internal reflection at the faces, and a glued spot breaks it. The black layer
   (black PVC or Tedlar foil, black tape at the seams) goes over the reflector. The ends that carry the guides are not
   wrapped.
3. **The light guides.** Each guide is a fish-tail of UVT acrylic (cast PMMA without the UV absorber), 5 cm thick
   like the plate. It narrows over about 30 cm from the plate's end face to a square of about 5 × 5 cm. The guide is
   glued to the plate's end face with an optical epoxy (EJ-500 or BC-600). The guide's faces are polished and wrapped
   like the plate. A full-width fish-tail for a 64 cm end weighs about 6 kg. Section 4 compares one guide per end with
   two or three, and with no guide at all.
4. **The PMTs.** A 2-inch tube is pressed onto the guide's square face with optical grease (EJ-550) or a silicone pad
   (EJ-560), by a spring in its holder. It has a µ-metal shield against the Earth's field. The tube can be exchanged
   without touching the plate.
5. **The housing.** An aluminium frame holds the plate by its edges, with the guides and the tubes, and carries the
   black cover. It mounts on the arm 6.1 to 6.5 cm behind the SiPM container, where the n_TOF plastics were.

The order of work is: machine the edges, glue the guides, cure, wrap, mount the tubes, close the housing, and test on
cosmic muons. A cosmic test with the Micromegas or a small telescope measures the light map that section 4 predicts.

## 4. How the light travels

### 4.1 The ray tracer

We wrote a small photon ray tracer for this note (`optics.py`), because no light simulation of a 64 cm plate existed.
It emits scintillation photons at one point of the plate and follows each photon from face to face until the photon
is absorbed in the bulk, lost at a wrapping, or reaches a photocathode. At a wrapped face the photon is reflected by
total internal reflection when its angle allows it, with a small loss per reflection for the surface quality.
Otherwise it is reflected by the Fresnel reflection, or it leaves into the air gap, where the wrapping sends it back
with a probability of 95 %. At the glued joint between plate and guide it is refracted. On the guide's exit face it
is counted if it lands inside the photocathode. The baseline numbers are: PVT with n = 1.58, 10,000 photons per MeV and
a bulk attenuation length of 380 cm; a UVT acrylic guide with n = 1.49 and 300 cm; a survival of 0.998 per total
internal reflection; aluminised mylar with an air gap; a quantum efficiency of 25 %; a 2-inch photocathode of 46 mm.
We map 81 points of the face at mid-depth, with 16,000 photons each.

The ray tracer is an estimate. It has no emission spectrum, no angular response of the tube, and perfectly flat
surfaces. Its absolute light is therefore uncertain by a factor of about two. To see how far it can be off, we also
ran a pessimistic setting: a survival of 0.99 per reflection, a wrapping of 90 %, and attenuation lengths of 200 cm
(plate) and 150 cm (guide).

![light collection](out/fig_optics.png)

*Figure 3. (a) Photoelectrons per MeV, summed over the two tubes, for light emitted at each of 81 points at mid-depth
of the 64 × 58 × 5 cm plate, with one 2″ tube on a 30 cm fish-tail at each beam end. (b) The same along the centre
line (u = 0), for each tube and for their sum. (c) The average over the face for every configuration (bar), with the
lowest and the highest point (line), on a log scale. Grey: the pessimistic setting. Dashed lines: the light yields
behind the "calibrated" and "poor" responses of the reach fit. Numbers in `out/optics_summary.csv` and
`out/optics_pessimistic.csv`.*

### 4.2 From one end to the other

**There is no fall-off from one end to the other.** Figure 3 (b) shows that a tube collects about the same light from
the far end of the plate as from the near end. Over the face the ratio far/near is 0.85 to 1.0 in every configuration
with guides, and 0.86 for an aged plate with a 200 cm attenuation length. The reason is that a 5 cm thick plate traps
most of its light by total internal reflection, so that the light loses very little on a path of one metre. The light
that the guide does not take is reflected back into the plate, crosses it, and reaches the other tube. The plate
therefore works like a light box: both tubes see light from everywhere. The near tube does see the first photons
earlier (1.6 ns against 4.6 ns after emission, for a source 2 cm from one end), so the time difference between the
two tubes still carries the position.

**What varies is the light across the face, by about 10 %.** With one tube per end the face average is 138
photoelectrons per MeV, the spread over the face is 10 % rms, and the lowest point has 0.65 of the average. Part of the
pattern in Figure 3 (a) is an artefact of the perfect mirror symmetry of the model: the dip at the exact centre comes
from rays that return to the point where they started. A real plate will have its own pattern, of a similar size. A
spread of 10 % is between the constant term of the "calibrated" response (5 %) and that of the "poor" response (15 %)
of the reach fit. The Micromegas give the impact point of each lepton to better than a millimetre, so a light map
measured with cosmic muons can correct the pattern, and the remaining constant term should then be a few percent.

### 4.3 How much light

*Table 2. Light per MeV deposited (photoelectrons, both tubes; face average, and the lowest point of the face). The
reach fit uses 25 (calibrated) and 8 (poor) photoelectrons per MeV.*

| configuration | average | lowest point | spread (rms) |
|---|---|---|---|
| **beam ends, 1 × 2″ per end, 30 cm fish-tails (baseline)** | **138** | 89 | 10 % |
| the same, pessimistic surfaces and attenuation | 65 | 37 | 15 % |
| side ends, 1 × 2″ per end | 135 | 112 | 9 % |
| beam ends, 2 × 2″ per end (two half-width fish-tails) | 199 | 170 | 7 % |
| the same, pessimistic | 107 | 79 | 12 % |
| beam ends, 1 × 3″ per end | 230 | 185 | 9 % |
| fish-tails 15 cm / 45 cm long | 173 / 97 | 146 / 74 | 10 % / 8 % |
| guide attenuation 150 cm / 600 cm | 98 / 169 | 69 / 113 | 10 % / 9 % |
| diffuse (Tyvek) / black wrapping | 136 / 120 | 89 / 70 | 10 % / 12 % |
| plate 70 × 70 cm / 76 × 69 cm, 1 × 2″ per end | 114 / 107 | 103 / 88 | 5 % / 7 % |
| no guide: 1 × 2″ glued on each end face | 293 | 235 | 36 % (max/min 4.0) |
| no guide: 3 × 2″ on each end face | 683 | 588 | 14 % |
| no guide, 1 × 2″ per end, pessimistic | 157 | 100 | 73 % (max/min 8.7) |

What the table shows:

1. **The light is not the limit.** Every configuration gives more than 25 photoelectrons per MeV, the yield behind the
   calibrated response, even in the pessimistic setting (65). One 2-inch tube per end is enough. In the reach fit
   the light enters through the energy response, and the R12 fits showed that the response matters (×2 to ×3 in days
   between calibrated and poor, CELL_DESIGN §11b). With 65 to 140 photoelectrons per MeV the photostatistics give a
   stochastic term of 0.09 to 0.14 √MeV, better than the 0.20 √MeV assumed. The constant term, from the pattern of
   section 4.2, is the part that needs the light map.
2. **The guides lose light; they buy uniformity.** A light guide cannot increase the light per unit area of the tube
   (étendue is conserved), and every extra centimetre of acrylic and every reflection loses some. A tube glued straight
   onto the end face therefore collects more light than the same tube behind a fish-tail (293 against 138). However,
   it collects it very unevenly: points close to the tube give 4 times (pessimistic: 9 times) the light of the far
   corners. A short guide (15 cm) is a compromise: 173 photoelectrons per MeV and the same spread as the 30 cm guide.
   Its taper is steep, so the shortest guide that fits the mechanics is the right one, but 15 cm should be checked on
   the prototype.
3. **The acrylic of the guide matters more than the surface finish.** The guide's attenuation length moves the light
   between 98 and 169 photoelectrons per MeV. The survival per reflection (0.99 to 0.9995) moves it only between 120
   and 143. UVT acrylic with a long attenuation length at 425 nm is worth asking for.
4. **More tubes mainly improve the uniformity.** Two tubes per end raise the light by 44 % and lower the spread from
   10 % to 7 %.
5. **The side ends and the beam ends give the same light.** The choice between them is mechanical (section 5).

## 5. Which ends carry the PMTs

Figure 2 compares the two choices in the arm geometry of n_TOF, which the LNL stand reuses (`mechanics/STAND_REUSE.md`).
Each guide is 30 cm long, and each 2-inch tube with its base and shield adds about 18 cm (an estimate).

![where the PMTs can go](out/fig_layout.png)

*Figure 2. (a) Looking downstream: the four 64 × 58 × 5 cm plates (orange) with their guides (blue) and tubes (grey)
on the side ends. Red: where the guides of neighbouring arms occupy the same space. Black squares: the frame's corner
posts. (b) The same plates with the tubes on the beam ends, two per end (the guides run along the beam, out of the
page). (c) The bottom arm seen from the side, with the tubes on the beam ends and one guide per end, and the LNL line's
pumping branch as drawn from Pierfrancesco's photo (±20 %). Code: `layout.py`; numbers in `out/fig_layout.csv`.*

1. **On the side ends the guides of neighbouring arms collide in all four corners.** A plate's side end stops 6.8 cm
   before the front of the neighbouring plate. The guide then runs on across the space in front of the neighbour's
   end, and the neighbour's guide runs through the same corner the other way. In each corner the two guides need the
   same 5 × 5 cm cross-section at the same place along the beam (Figure 2 (a), red). No shift of the plates removes
   this, because both guides start at the same 41–46 cm from the beam. The tubes would also reach 80 cm from the beam
   axis, so the detector would grow to about 1.6 m across.
2. **On the beam ends nothing collides between the arms.** The guides run upstream and downstream in the plane of
   their own plate, at 41–46 cm from the beam, and each arm stays in its own quarter (Figure 2 (b)). They clear the
   frame's corner posts (28–34 cm from the beam, at the corners) and its end squares (at 28–34 cm). The tubes reach
   77 cm upstream and downstream of the target. This is also the choice of the LAB cell (CELL_DESIGN §0, point 1): the
   PMT axis is then horizontal on every arm of the frame on its side.
3. **On the beam ends, one obstacle: the LNL line's pumping branch.** On the photo, a pipe goes down from a pump cross
   48 cm upstream of the target, straight below the beam (planning/model3d.py). The upstream guide of the bottom arm
   passes there at 41–46 cm below the beam. A single guide per end converges onto the arm's centre line, so at
   48 cm upstream it is still 26 cm wide and covers the pipe (Figure 2 (c)). Two guides per end, each serving half of
   the end face, leave a gap of about 17 cm in the middle at that place, and the 4 cm pipe passes with 6.7 cm on
   each side. A single guide bent sideways would also work. Whether the test uses this line end, and where its pump
   stands, is still to ask (it is already a question for the stand). The top arm and the downstream ends see nothing.
4. **Larger plates make the side ends worse and do not change the beam ends.** A wider plate brings the side ends
   closer to the neighbours. A longer plate only moves the guides further along the beam.

**Our recommendation: put the PMTs on the beam ends (Dylan's top/bottom), with two tubes per end on the bottom arm,
or on all arms if the light of section 4 asks for it.**

## 6. Light guides: build or order

A fish-tail for this plate is simple: a flat trapezoid cut from a 5 cm thick sheet of UVT acrylic, about 30 cm long
(15 cm may do, section 4.3), narrowing from the 64 cm end face to a 5 × 5 cm square. It needs no bending and no
twisting. There are two routes.

1. **Order the guides with the plates.** Eljen, Luxium and Scionix machine fish-tails and glue them to the plate, and
   TNE sells all three in Italy. `x17_facility_search/trigger_scint/costs.py` puts a bought fish-tail at €400–1,500
   each (central €800; an estimate, no quote). The vendor then also owns the glue joint, which is the step most likely
   to go wrong: a joint 64 cm long must be free of bubbles and must not craze the acrylic.
2. **Make them ourselves.** Any workshop with a CNC mill and a diamond fly-cutter can make the trapezoid: the INFN
   workshops (Torino, LNL) or the CERN plastics workshop. The cast faces of the sheet are already optical, so only the
   cut edges need fly-cutting or polishing, and the piece should be annealed after machining. One guide uses a
   64 × 30 cm blank of 50 mm UVT sheet, about 0.2 m². The material is of order €100–300 per guide (our estimate:
   thick UVT sheet is a special order, ask), plus the optical epoxy (EJ-500, about $81 per 300 g). The gluing needs a
   jig that holds the guide square to the plate while the epoxy cures, and a clean, dust-free bench.

**Our recommendation.** For slot 1 (two arms, four guides) ask TNE to quote the plate with the two fish-tails glued and
the edges finished, in the same request as Gervino's raw-plate quote, so that the two routes are priced together. If
the raw plates come at Pierfrancesco's price, make the guides in-house from the start: four arms need 8 guides (or 10
with two half-width guides at each end of the bottom arm), and the in-house route saves roughly €2k to €10k on them (estimate). In both
cases build one plate first and measure its light map with cosmic muons before the others are glued.

**A guide-free option.** Section 4.3 shows that tubes glued straight onto the 5 cm end face give more light. With
three 2-inch tubes on each end the spread falls to 14 %, without any guide, but four arms then need 24 tubes against
the 8 that can be borrowed. With one tube per end the response near the tube is 4 to 9 times that far from it, which
the light map would have to correct over a large range. We therefore keep the fish-tails as the baseline.

## 7. Limits and next steps

- **The size scan is a toy until R12z is fitted.** It does not include the energy leaking out of the plate's edge,
  which favours a slightly larger plate, nor the cosmic muons, whose number grows with the face.
- **The ray tracer is an estimate.** Its surfaces are perfect planes, it has one wavelength, and it has no tube
  response. The absolute light is uncertain by about a factor of two; the pessimistic setting brackets it from below.
  The pattern of Figure 3 (a) is partly an artefact of the perfect symmetry.
- **The energy response in the reach fit is put in by hand.** A fit with the response of this note (about 0.1 √MeV and
  a constant term of a few percent after the map) would very likely give fewer days than the calibrated response; we
  have not run it.
- **The tube length (18 cm with base and shield) is a guess.** Which tubes are borrowed (the 8 of the n_TOF plastics)
  is still to find out, and their length and photocathode size set the guide's exit face.
- **The LNL line is known from one photo (±20 %).** Whether the test uses this line end, and where its pump stands,
  is to ask Pierfrancesco.
- **(ask)** TNE: the plate with two glued fish-tails, edges finished, against the raw plate; the price of 50 mm UVT
  acrylic.

**Next steps.**

1. R12z: the campaign runs (r12zpipe does the combine and the fits); fill (`run_r12z_fits.sh`), and put the Geant4 days in Table 1 and
   Figure 1. Then choose the face (likely 64 × 64 to 70 × 64 cm).
2. A reach fit with the response of section 4 (stochastic 0.10–0.14 √MeV, constant 3 % after the map, and 10 %
   without it), to know how much the light map is worth.
3. Ask TNE (through Gervino) for the plate with glued guides, next to the raw-plate quote.
4. Prototype: one plate with fish-tails, one tube per end; measure the light map with cosmic muons and compare it with
   Figure 3.

## 8. Files

| file | what |
|---|---|
| `plate_size_toy.py` | the toy size scan (section 2.2) → `out/toy_size.csv`, `out/toy_footprint.csv`, `out/toy_footmap.npz` |
| `size_figs.py` | Figure 1 → `out/fig_size.png` (+ `.csv`) |
| `optics.py` | the ray tracer (section 4) → `out/optics_map_<config>.csv`, `out/optics_summary.csv` |
| `optics_figs.py` | Figure 3 → `out/fig_optics.png` (+ `.csv`) |
| `layout.py` | Figure 2, the PMT clearances (section 5) → `out/fig_layout.png` (+ `.csv`) |
| `run_r12z_fits.sh` | the R12z reach fits on the desktop (one face at a time, through `liquid/sim/cell_nd.py`) |
| `../liquid/sim/lxplus/r12z/` | the R12z job, submit, campaign and combine scripts and the size-aware reduction (copies of lxplus `…/x17_lnl/analysis/r12z/`) |
| `r12z_pipeline.sh` | the unattended R12z driver on the desktop: concurrency ramp, failure check, combine on lxplus, fits, summary |
| `r12z_summary.py` | the fitted R12z days per face → `out/r12z_reach.csv` (read by `size_figs.py`) |
| `out/optics_pessimistic.csv` | the ray tracer with pessimistic surfaces and attenuation (section 4.1) |
