# The JUNO liquid: why the n_TOF cells failed, and how to use the 70 L

Written 2026-12-04 at Dylan's request ("a deep study on the liquid and how best to utilize it"). Everything below except
§1 is a **scaling estimate**: a photon ray-trace, a fit of the n_TOF cosmic data, and the fresh-look pair toy. No Geant4
run has tested the design proposed here. The proposal is unchanged. **11 Dec: Geant4 run R12 has now tested it, and the
baseline changed to a 5 cm LAB cell or a 5 cm PVT plate per arm (§9f).**

## 0. Summary

1. **We have 70 L.** Pierfrancesco wrote "70 l" on 26 Nov (CERN mail, thread "LNL PAC Proposal Call Dec 10"). No e-mail
   names the liquid. The n_TOF run report calls it the JUNO liquid, collected from Germany. The JUNO recipe is linear
   alkylbenzene (LAB) with 2.5 g/L PPO and 3 mg/L bis-MSB.
2. **The n_TOF cells gave about 1 photoelectron per MeV.** We fitted the cosmic-muon efficiency of cells A and D against
   the distance from the PMT, and the fit gives 0.5 to 1.3 pe/MeV at the cell centre and 4.5 to 6 mV per photoelectron.
   A muon crossing the 18 mm cell therefore made about 3 photoelectrons. That signal sat at the 16–18 mV
   zero-suppression threshold, so most muons were never recorded.
3. **The reflective coating is part of the cause, but a better coating alone does not fix a thin cell.** The cells are
   2 cm thick, 45 cm wide, and read by one 1.5" PMT through a funnel on one edge. Light must bounce 20 or more times
   between the two faces to reach the PMT. The inside of the can is an aluminium liner in contact with the liquid.
   An aluminium liner loses about 14 % of the light at every bounce, and it allows no total internal reflection. In the
   toy, a white liner does no better (0.7 pe/MeV), because diffuse reflection sends the light back and forth across the
   slab. What works is a **clear acrylic wall with an air gap outside**, so that the light is trapped by total internal
   reflection as in a plastic bar, together with **a larger PMT on a light guide at both ends**. Each change gives about
   ×2 to ×3, and together they give ×8 on the same 45 × 45 × 2 cm cell.
4. **The liquid should measure the energy, not make the trigger or the timing.** The PAIR trigger now runs on the SiPM
   walls alone (decided 4 Dec), and the Geant4 run R11 found that a liquid in the trigger leg adds more background than
   signal. Better time of flight does not help either: going from 1 ns to 0.6 ns changes the days to 3σ by less than
   10 % in Geant4. The energy, however, is worth ×1.7 to ×2.5 in beam time in Geant4 ("liquid working" against "no
   liquid").
5. **Therefore the liquid should be deep, not thin.** An 8.5 MeV lepton needs about 6 cm of LAB to stop. In the pair
   toy, a 2 cm layer costs ×4 to ×6 in beam time compared with a full-depth layer, at any light yield. Beyond 6 cm
   nothing more is gained.
6. **Recommended build for slot 1: 55 × 55 × 8 cm per arm, right behind the SiPM wall, as 2 to 4 acrylic bars read at
   both ends.** This uses 48 L of the 70 L. The face covers the Micromegas cone. With the eight 2" PMTs of the small
   plastics (2 bars per arm, no purchase) the toy gives 11 pe/MeV. With 3" PMTs it gives 19 to 26 pe/MeV (8 to 16 PMTs
   to find or buy). Compared with the n_TOF cells, the toy gives ×6 to ×9 fewer beam days. The toy was about ×2
   optimistic wherever Geant4 has checked it, so a Geant4 run must give the real factor.
7. **For four arms (slot 2), 70 L is not enough for 8 cm.** Either all four arms get 5 cm (61 L, about ×1.2 more days
   than 8 cm), or we buy about 30 L more liquid. The liquid is cheap next to the PMTs; we have no quote.
8. **Next:** test a sample of the liquid and build one prototype bar (6 L, 2 PMTs) to measure its pe/MeV with cosmics
   and sources, before any production (§8).

## 1. What we have

| quantity | value | source |
|---|---|---|
| volume | 70 L | Pierfrancesco, 26 Nov 2026 (we had assumed ~60 L) |
| liquid | "the JUNO liquid", collected from Germany in two shipments; arrived at CERN 13 July | nTof_x17 `ntof_run_report/make_report.py` |
| recipe (JUNO) | LAB + 2.5 g/L PPO + 3 mg/L bis-MSB | JUNO, arXiv:2104.02565 |
| light yield | ~9,000 photons/MeV (about 0.9 of EJ-200; from memory, 7,000–11,000) | LAB + PPO, arXiv:2205.15046 |
| oxygen | removing it with nitrogen raises the light yield by ~11 % | arXiv:0904.1329 |
| attenuation length | > 20 m at 430 nm for JUNO-grade LAB | arXiv:2308.01949 |
| refractive index, density | ~1.48, 0.86 g/cm³ | LAB |
| decay time | fast component ~5 ns (EJ-200: 2.1 ns) | arXiv:1504.04956 |
| flash point | ~143 °C, usually not classed as hazardous (EJ-301, xylene-based: ~26 °C, from memory) | SNO+, arXiv:2011.12924 |
| acrylic | compatible (the JUNO vessel is an acrylic sphere holding LAB) | SNO+, JUNO |

Three facts are not known and must be asked (**ask** Pierfrancesco):
- where the liquid is now, and how much of it sat in the four n_TOF cans from July (the second shipment was never
  filled into a can);
- whether the liquid was bubbled with nitrogen and stored in the dark;
- the exact recipe of the shipment, if the German group gave one.

The high flash point matters for LNL. `slot1_feasibility/LIQUID_CELLS.md` §3 listed the liquid as a flammable-liquid
safety point "if EJ-301-like". LAB is not EJ-301, and this point is much smaller than we feared.

## 2. Why the n_TOF cells failed

### 2.1 What was built and what was seen

The four n_TOF cells were CFRP cans with a 45 × 45 cm face and 2.1 cm outer thickness. The inside wall was CFRP with
a 40 µm aluminium liner. A 9 cm funnel narrowed the slab to a 5 cm neck, and one PMT of about 1.5" sat in the neck
(MX17_Full_Geant `include/SimConfig.hh`). The cans were filled with 6.5 L each, so the faces bulged by about 1.3 cm.

At n_TOF the cells behaved badly in four ways (nTof_x17 `ntof_run_report`, `ntof_calorimetry/PLAN.md` C4):
1. With a Y-88 source the light fell steeply with the distance from the PMT, below 10 mV at the far end. For this
   reason the cells were taken out of the trigger on 14 July, and the second layer was never mounted.
2. A muon crossing a cell gave 20–28 mV at the most probable value, which is 6–9 mV/MeV. The zero suppression was
   16–18 mV, which is 1.8–2.8 MeV. The muon efficiency was 56 % (A), 36 % (D) and 14 % (C).
3. Cell C (vertical, PMT on top) lost its signal toward its PMT. This is the pattern of an air bubble at the PMT.
4. The γ-flash pile-up: 67–76 % of the liquid pulses had another pulse inside them. This problem belongs to n_TOF and
   does not exist at LNL.

### 2.2 How many photoelectrons

The C4 analysis measured the muon efficiency and the amplitude in 5 cm bins along the axis to the PMT, for muons
that were confirmed by the plastic bar and the wall in front. We fitted these profiles with a simple model
(`toy/fit_ntof_cell.py`). The model draws the muon's energy deposit from a Landau distribution, turns it into a
Poisson number of photoelectrons with the light profile of the ray-trace (§2.3), and gives each photoelectron a fixed
amplitude in mV. A pulse is recorded if it passes the threshold. The two free parameters are the photoelectrons per
MeV at the cell centre and the mV per photoelectron.

Figure 1 (left) shows the data and the fit. The fit gives **1.3 pe/MeV for cell A (0.6–1.3) and 0.7 pe/MeV for cell D
(0.5–1.3)** at the cell centre, and 4.5–6.2 mV per photoelectron. A muon (2.8 MeV) therefore made 2 to 4
photoelectrons, and the threshold sat at about 3 photoelectrons. This explains all four observations of §2.1 except the
bubble. It also explains why the Cs-137 and Y-88 "edges" of the source runs had the same amplitude: both spectra were
just the threshold.

![n_TOF diagnosis](out/fig1_ntof_diagnosis.png)

*Figure 1. Left: the muon efficiency of the n_TOF liquid cells A (blue) and D (orange) as a function of the distance
from the PMT end, data (points) and fit (lines). Right: the light of the same 45 × 45 × 2 cm cell in the ray-trace,
when one thing is changed at a time.*

### 2.3 Where the light goes

We wrote a photon ray-trace for a liquid cell (`toy/optics_liquid.py`). It follows the same method as the plastic-plate
toy of `x17_facility_search/trigger_scint/optics_toy.py`, with three kinds of wall:
- a **metal** wall in contact with the liquid (the n_TOF liner): specular, reflectivity R per bounce, and no total
  internal reflection;
- a **white** wall in contact with the liquid (PTFE or a white paint): diffuse, reflectivity R;
- a **clear acrylic** wall with an air gap and a wrap outside. Acrylic has nearly the same index as LAB (1.49 against
  1.48), so the light crosses the liquid–acrylic boundary freely. At the acrylic–air boundary the light beyond 42.5° is
  totally reflected, which is how a plastic bar keeps its light.

The raw ray-trace is far too optimistic for the n_TOF hardware. We therefore scale it to the n_TOF data. The plastic
bar (10 pe/MeV, `x17_facility_search/lnl/FEASIBILITY_SIM.md` §14) and the two liquid cells give scale factors of 0.031,
0.074 and 0.040. We use 0.04 for every number in this note, so every pe/MeV is "on the n_TOF scale". A well-built
detector with good PMTs and good optical contact should do better, and only a bench test can tell by how much (§8).
The comparisons between designs do not depend on this scale.

Figure 1 (right) shows what each change does on the same cell:

| the 45 × 45 × 2 cm cell | pe/MeV (n_TOF scale) | non-uniformity (rms) |
|---|---|---|
| as built (Al liner R = 0.86, funnel to a 1.5" PMT) | 0.9 | 38 % |
| liner R = 0.80 / 0.92 | 0.7 / 1.3 | 48 % / 24 % |
| liquid attenuation 2 m instead of 10 m | 0.7 | 45 % |
| a 2" PMT on a fishtail guide instead of the funnel | 2.5 | 39 % |
| a white liner (R = 0.95) instead of the aluminium | 0.7 | 92 % |
| clear acrylic walls instead of the aluminium | 1.8 | 12 % |
| acrylic + a 2" fishtail | 5.3 | 12 % |
| acrylic + a 2" fishtail at both ends | 6.9 | 5 % |

We read four things from this table.
1. **The light collection explains the failure without any defect.** The as-built geometry gives 0.9 pe/MeV, which
   agrees with the fitted 0.7–1.3. The liner's exact reflectivity changes this by ×1.5 at most. A degraded liquid
   (2 m attenuation) costs only 20 %. So the liquid itself was probably fine. We have not measured it, however.
2. **The coating matters, but only together with the geometry.** A metal liner charges every bounce, and a 2 cm slab
   needs many bounces. A white liner is worse in a thin slab, because diffuse reflection sends the light across the
   slab instead of along it. Clear acrylic walls double the light and cut the non-uniformity from 38 % to 12 %, since
   total internal reflection costs almost nothing per bounce.
3. **The funnel and the small PMT cost ×3.** A light guide cannot concentrate light below its étendue: a 1.5" photocathode
   (~8 cm²) on a 45 × 1.6 cm edge (72 cm²) accepts at most about a tenth of the light that reaches the edge.
4. **A PMT at each end makes the response uniform.** The sum of the two ends is nearly independent of the position
   (rms 5 %).

## 3. What the liquid is for

Dylan's first idea was thinner and wider cells, to cover more area behind the walls and to serve for the trigger and
the timing. We looked at the three possible uses one by one.

**The trigger.** The PAIR trigger now uses the SiPM walls alone (decided 4 Dec, `planning/plan.py` S10). In addition,
the Geant4 runs R11 + R11b (21 Nov, `slot1_feasibility/LIQUID_CELLS.md` §4.1) put a 45 × 45 cell right behind the SiPM
wall and let it form the trigger leg. The X17 acceptance grew ×2.5, but the γ₁ pairs grew ×7 and the cosmics ×3.5, so
the days to 3σ went up by ×1.5. A liquid in the PAIR trigger is therefore not wanted. The SINGLE trigger can use a
liquid bar in place of the small plastic (wall AND liquid), with no change in its role.

**The timing.** The time of flight between the arms helps to reject cosmic rays. Geant4 (`sim2arm/TWO_ARM_STUDY.md`,
"the vetoes compared with one estimator") gives 106, 109 and 110 days to 3σ for the horizontal pair with pointing
alone, with 1 ns and with 0.6 ns of time of flight. Better timing than the walls already give does not change the
reach. The thick bars below reach 0.3–0.6 ns on their own, so the timing comes for free if it is ever needed.

**The energy.** In the same Geant4 table the days to 3σ are 106 with the liquid working and 257 without it (horizontal
pair), and 132 against 234 for four arms. This is a gain of ×1.7 to ×2.5, and it comes from the energy sum, which
separates the 18.15 MeV pairs from the 15.1 MeV (γ₁) pairs and from the cosmics. **The energy is the job of the liquid.**

## 4. How deep the liquid must be

We follow the X17 leptons of the fresh-look toy into a layer of LAB (`toy/depth_scan.py`). Each lepton travels on a
straight line at its own angle to the arm (median cos = 0.87). Its range is the CSDA range in water at the LAB density
(LAB has the same Z/A as water), shortened by a detour factor of 0.85–1.0. A lepton whose range is longer than its
path leaves the layer, and only part of its energy is deposited. Bremsstrahlung photons escape (about 3 % at 8.5 MeV).
Figure 2 (left) shows the result.

| depth of LAB | 2 cm (n_TOF) | 3 cm | 4 cm | 5 cm | 6 cm | 8 cm |
|---|---|---|---|---|---|---|
| mean deposited fraction | 51 % | 73 % | 87 % | 95 % | 97 % | 97 % |
| leptons that stop | 0 % | 21 % | 53 % | 81 % | 98 % | 100 % |

A 2 cm cell stops no X17 lepton and keeps half of the energy, as the four-arm study had already found
("5 cm is a calorimeter and 2 cm is not", `FEASIBILITY_SIM.md` §9). The median lepton has 8.6 MeV, and 6 cm of LAB
stops 98 % of them. We take **8 cm** for margin: the internal pairs of the background have a broader energy spread than
X17, and the toy has no shower and no lateral leakage.

We then put this deposit into the fresh-look pair toy, together with a resolution of 1/√(pe/MeV) and a 3 % constant
term (the light non-uniformity after a cosmic map), and compute the days to 3σ (`out/depth_scan.csv`). Figure 2
(right) shows these days as a function of the depth for six light yields. The days are relative to 10 pe/MeV at full
depth. The toy has internal pairs only (no cosmics), so only the ratios mean something.

![depth and light](out/fig2_depth_light.png)

*Figure 2. Left: the mean fraction of the X17 lepton energy deposited in a layer of LAB (blue), and the fraction of
leptons that stop in it (orange), as a function of the depth. Right: beam days to 3σ in the pair toy (four arms) as a
function of the depth, for 1 to 40 pe/MeV.*

| pe/MeV ↓ / depth → | 2 cm | 4 cm | 5 cm | 6 cm | 8 cm and more |
|---|---|---|---|---|---|
| 1 | 6.5 | 4.3 | 4.0 | 3.9 | 3.9 |
| 5 | 4.8 | 2.4 | 1.8 | 1.6 | 1.6 |
| 10 | 4.5 | 1.9 | 1.2 | 1.0 | 1.0 |
| 20 | 4.3 | 1.4 | 0.83 | 0.72 | 0.71 |
| 40 | 4.2 | 1.2 | 0.67 | 0.61 | 0.60 |

*Table: relative beam days, four arms. The two-arm numbers agree within 10 %.*

We read three things from it.
1. **Depth comes first.** At 2 cm, more light hardly helps: 40 pe/MeV gives 4.2, against 4.5 at 10 pe/MeV. Going from
   2 cm to 6 cm at 10 pe/MeV gains ×4.4.
2. **Then light, up to about 20 pe/MeV.** From 10 to 20 pe/MeV the days fall by ×0.71, and from 20 to 40 by only
   ×0.85 more. This agrees with the fresh-look Table 7.
3. **A thin and wide layer is the wrong shape for the liquid.** A 55 × 55 × 2 cm layer per arm (12 L for two arms)
   gives 4.5 to 4.7 relative days, a 4 cm layer (24 L) gives 2.3, and the 8 cm builds of §5 (48 L) give 0.7 to 1.0.

## 5. The builds for slot 1

The face must cover the Micromegas cone. `LIQUID_CELLS.md` §3 gives 1.22 relative days for a 55 cm square right behind
the SiPM wall (R ≈ 35 cm) and 1.19 for 75 cm, so 55 × 55 cm is enough there. At the present cell position (47 cm)
the same cone needs about 80 cm. **We therefore put the liquid right behind the SiPM wall, where the small plastics are
now.** The small plastics are then not needed for the energy. Their eight 2" PMTs become free for the liquid.

**Update, 7 Dec 2026.** The arms now go in the n_TOF frame, turned on its side (`mechanics/STAND_REUSE.md`). The PMTs
at the ends of the bars run past the frame's corner posts. For this reason the liquid starts 2 to 3 cm further out than
"right behind the wall", and its face grows to cover the same angle. For a 0.8 m frame (an estimate from photos) the
face is 58 × 58 cm with 2" PMTs (26.9 L per arm) and 60 × 60 cm with 3" PMTs (28.8 L per arm). With 2 bars per arm and
a prototype bar this takes about 68 L of the 70 L. The tables below still use 55 cm, and the relative days should not
change much, since the angle is kept.

**Update, 10 Dec 2026: back to 55 × 55 cm right behind the wall.** The CAD of the n_TOF arms gives the frame
(`mechanics/ntof_frame.py`, `mechanics/STAND_REUSE.md` §3). Its corner posts are 68 cm over, not 80 cm. The PMTs
therefore pass 3 to 4 cm outside the posts with the liquid at 37.4 cm, and the face stays 55 × 55 cm (24.2 L per arm) for
both the 2-bar and the 3-bar builds. The tables below apply as they are.

All the builds below have a 55 × 55 cm face per arm. They differ in the depth, in the number of bars and in the PMTs.
A bar has clear acrylic walls, an air gap and a wrap, and a PMT on the acrylic end window at each end
(`toy/builds.py`, `out/liquid_builds.csv`). The days are relative to 10 pe/MeV at full depth, two arms. Figure 3 shows
them.

| build (per arm) | liquid, 2 arms | PMTs, 2 arms | pe/MeV (n_TOF scale) | σ_t at 5 MeV | relative days |
|---|---|---|---|---|---|
| n_TOF cells as built (45 × 45 × 2, for reference) | 8 L | 2 | 0.9 | – | 5.9 |
| thin: 55 × 55 × 2, one cell, 2" at both ends | 12 L | 4 | 5.4 | 0.6 ns | 4.7 |
| thin: 55 × 55 × 2, 2 bars, 2" at both ends | 12 L | 8 | 10 | 0.4 ns | 4.5 |
| 55 × 55 × 4, one cell, 3" at both ends | 24 L | 4 | 6.6 | 0.6 ns | 2.3 |
| **55 × 55 × 8, 2 bars, the plastics' 2" PMTs** | **48 L** | **8** | **11** | 0.6 ns | **0.96** |
| 55 × 55 × 8, 2 bars, 3" PMTs | 48 L | 8 | 19 | 0.4 ns | 0.73 |
| **55 × 55 × 8, 3 bars, 3" PMTs** | **48 L** | **12** | **23** | 0.4 ns | **0.68** |
| 55 × 55 × 8, 4 bars, 3" PMTs | 48 L | 16 | 26 | 0.3 ns | 0.66 |
| 55 × 55 × 8, one white can, 9 × 3" on the back | 48 L | 18 | 27 | 0.7 ns | 0.65 |

![builds](out/fig3_builds.png)

*Figure 3. Left: the light per bar of each slot 1 build, with the number of PMTs for two arms. Right: the relative beam
days in the pair toy.*

What the table means:
- **The 8 cm builds need ×6 to ×9 fewer beam days than the n_TOF cells, in the toy.** The proposal's "liquid working"
  case assumes repaired 2 cm cells with a 0.5 √MeV response (about 4 pe/MeV), which is about 4.8 relative days here.
  Against that case the 8 cm builds gain ×5 to ×7 in the toy. The toy has no cosmics and was about ×2 optimistic where
  Geant4 has checked it, so the real gain is probably smaller. A Geant4 run must give it (§9).
- **The cheapest good build uses the PMTs we already have.** Two bars per arm with the eight 2" PMTs of the small
  plastics give 11 pe/MeV and 0.96 relative days. Nothing is bought except the acrylic bars.
- **3" PMTs buy another ×0.7.** Three bars per arm with 12 × 3" PMTs give 23 pe/MeV and 0.68 relative days. A fourth
  bar adds only 3 %. One white can with PMTs on the back gives the same light with more PMTs and worse uniformity.
- **Fishtail guides are worse than a PMT directly on the end window** (12 against 26 pe/MeV for 4 bars). The light
  that misses the photocathode is reflected back into the bar and gets another chance.
- **The polish of the acrylic matters little.** A poorer surface (0.95 per bounce instead of 0.98) costs 20 %.

The 48 L leaves 22 L of the 70 L. About 5 L go to risers, expansion and filling losses. The rest covers the sample
tests and the prototype bar of §8, which becomes a production bar or a spare.

## 6. The 70 L in slot 2 (four arms)

Four arms at 8 cm need 97 L. With 70 L there are two choices (`out/liquid_builds.csv`, four-arm toy):

| build (per arm) | liquid, 4 arms | PMTs, 4 arms | pe/MeV | relative days |
|---|---|---|---|---|
| 55 × 55 × 5, 3 bars, 2" PMTs | 61 L | 24 | 17 | 0.90 |
| 55 × 55 × 5, 3 bars, 3" PMTs | 61 L | 24 | 24 | 0.79 |
| 55 × 55 × 8, 4 bars, 3" PMTs (buy ~30 L more) | 97 L | 32 | 26 | 0.68 |

5 cm on all four arms costs about ×1.15 in days compared with 8 cm, and it leaves no reserve. Buying 30 to 40 L more
LAB with the same recipe recovers this. The liquid is a small cost next to 24 to 32 PMTs. We have no quote, and the
extra liquid must be mixed or calibrated so that all arms have the same light yield (**ask** Pierfrancesco whether the
German group can supply more of the same batch). The big plastics planned for slot 2 are then not needed. This
matters, because they were the largest item of the slot 2 budget (`x17_facility_search/trigger_scint/TRIGGER_OPTIONS.md`
§8: ~€22k for four plates).

## 7. How to build the bars (the lessons of n_TOF)

1. **Clear acrylic walls, no metal liner.** Cast PMMA, about 10 mm thick, with polished outer faces. A diffuse wrap
   (Tyvek or white paper) outside an air gap, then a black wrap. Acrylic holds LAB for years (JUNO, SNO+).
2. **A PMT at each end, on the acrylic end window, with optical grease.** No funnel. The end face should not be much
   larger than the photocathode (a 3" PMT on an 18 × 8 cm end is the toy's best compromise).
3. **No PMT on top.** The bars lie with their long axis horizontal, so that a bubble rises to a long face and never to
   a PMT window. Each bar has a small riser at the top for filling and for thermal expansion (LAB expands by about
   0.1 % per K, so about 6 mL per K for a 6 L bar).
4. **Rigid walls.** The n_TOF faces bulged by 1.3 cm. A 10 mm acrylic wall, or a frame, keeps the depth uniform.
5. **The liquid:** bubble it with nitrogen before filling (+11 % light), keep it sealed and dark, and use PTFE or FEP
   seals. Fill from the second shipment, which never sat in a CFRP can.
6. **Calibrate in photoelectrons.** Measure the single-photoelectron amplitude with an LED or the dark pulses, and set
   the threshold in photoelectrons, well below a muon. At n_TOF the threshold was about 3 photoelectrons, and the
   muon gave 2–4.
7. **Weight and space:** a 55 × 55 × 8 cm arm holds about 21 kg of liquid and about 12 kg of acrylic. The PMTs and
   bases stick out 15–20 cm at both ends of each bar. This is fine for two opposite arms. For four arms the PMTs of
   neighbouring arms may collide, and the bars may have to run along the beam (**ask**: the arm mechanics).

## 8. What to measure before building

1. **A sample of the liquid** (both shipments, if both still exist): its light yield against a fresh reference in a
   small cuvette on a PMT, and its absorbance at 430 nm if a spectrophotometer is available at LNL or Padova. This
   tells us whether five months in a CFRP can or a drum harmed it.
2. **One prototype bar** of the recommended section (for example 18 × 55 × 8 cm, 8 L, two PMTs): the single-photoelectron
   amplitude, the muon peak with the bar lying flat (8 cm of LAB is about 14 MeV), a Cs-137 or Bi-207 Compton edge, and
   a position scan along the bar. **The target is at least 10 pe/MeV per bar in the sum of the two ends**, and a
   position response that a cosmic map corrects to 3 %. The bench measurement also replaces the 0.04 scale of §2.3.
3. Do it first with the borrowed 2" PMTs, then with a 3" PMT if one can be borrowed, to measure the gain of §5 before
   buying.
4. **A soak test of PVT (EJ-200) in the liquid** if plastic-scintillator walls are considered (§9c).

## 9. What this changes

- **Decision for Dylan:** drop the thin, wide liquid layer and plan the liquid as an 8 cm calorimeter right behind
  the SiPM wall, in place of the small plastics.
- **The proposal (deadline 10 Dec) is unchanged.** It quotes the simulated 2 cm "liquid working" case, which the
  recommended build should beat. Whether to add one sentence ("new acrylic cells, 8 cm deep, read at both ends") is
  Dylan's call. The numbers in the proposal stay those of Geant4.
- **Geant4 (replaces S6 and S7):** the build of §5 in MX17_Full_Geant: liquid bars 55 × 55 × 8 cm right behind the
  SiPM wall, no small plastics, the wall-only PAIR trigger, the energy sum from the liquid only. Compare with pass 4
  at 2, 5 and 8 cm.
- **Pierfrancesco's budget table (asked 4 Dec):** the liquid lines become acrylic bars (2–3 per arm, a workshop job),
  PMTs (the 8 borrowed 2" first; 12 × 3" if bought), bases and HV channels, and 8–12 digitizer channels instead of
  6 (4 plastics + 2 cells).
- **Questions for Pierfrancesco:** where the liquid is and in what state; nitrogen and storage; the recipe; more
  liquid of the same batch for four arms; the PMTs he has.

## 9b. Update 2026-12-09: the front wall, and the thin layer again

Dylan asked again (9 Dec) whether the SiPM wall plus a thin, wide liquid layer could do the trigger and timing, with
thick plastic behind as the calorimeter. The answer is in `x17_facility_search/trigger_scint/TRIGGER_OPTIONS.md` §8.8.3;
it agrees with §3–4 here. In short:
- A 2 cm LAB layer with two 10 mm acrylic walls is ~4.1 g/cm² along the lepton's path, about the range of the median
  X17 lepton (8.6 MeV, ~4.4 g/cm²). The lepton would lose ~4 MeV in the liquid and ~5 MeV in the acrylic and stop
  before the plastic behind. With 3 mm walls the layer still takes ~5.5 MeV. (Range and stopping-power estimates.)
- The trigger and the timing do not need the liquid (§3).
- **New: the front wall of the 8 cm bars costs energy that §4 does not count.** §4 charges a generic 15 % tail for the
  material before the liquid, and §7 proposes ~10 mm acrylic walls. A 10 mm acrylic front wall takes ~2.5 MeV per
  lepton at cos ≈ 0.87 (~5 MeV per pair), unmeasured and with straggling. **The front window should be 3–5 mm,
  held by a frame** (~1 MeV per lepton); the other walls can stay 10 mm. Build the prototype bar that way, and put the
  real wall thickness into the Geant4 run of §9.
- For four arms, LAB against 6–8 cm PVT plates is compared in TRIGGER_OPTIONS §8.8.3. Decide after the prototype bar.

## 9c. Update 2026-12-09: plastic scintillator as the container walls? (open)

Dylan asked whether the walls could be plastic scintillator (PVT, EJ-200), so that the energy lost in the wall is also
measured. This is not decided; it is to be explored in a new session.

**Optics: it would work.** PVT and LAB give about the same light per MeV (~10⁴ photons) and emit at about the same
wavelength (~425–430 nm), so the PMTs see one pulse with nearly one scale. PVT has a higher index than LAB (1.58 against
1.48), so the light enters the wall freely, and at the outer air gap it is trapped from 39° on. (Values from memory,
not checked against a source.)

**Gain: small at the front, possibly larger at the seams.**
- A 3–5 mm acrylic front window costs ~1 MeV per lepton. The mean loss can be added back with the Micromegas angle
  (thickness / cos θ × ~2.3 MeV/cm), which leaves only the straggling, a few tenths of an MeV. A PVT front window
  recovers only that.
- The walls between bars (2 × 10 mm acrylic plus a gap, ~7 % of a 55 cm face with 3 bars, a rough estimate) are dead
  strips that §4 does not count. PVT seam walls would make them active. Fewer bars or thin shared walls also help.
  The Geant4 run of §9 should include the seams.

**Chemistry: the main unknown. No published test of PVT or polystyrene in LAB was found (web search, 9 Dec).**
- The Saint-Gobain/Luxium BC-400/408 datasheet and Eljen list aromatic solvents as dissolving the plastic. LAB is an
  alkylbenzene; neither names it.
- Daya Bay (arXiv:1202.2000) and SNO+ (arXiv:2011.12924) tested LAB against acrylic only: LAB is mild (no effect on
  stressed acrylic in 30 h; pseudocumene broke it in 1 h). Double Chooz let only PFA, PTFE, PP, PE and glass touch its
  target. NOvA's PVC/fibre compatibility results were not found. LiquidO's fibres in LAB have a PMMA cladding, so the
  polystyrene core never touches the liquid.
- Polystyrene-type plastics are among the most prone to environmental stress crazing, with oils and hydrocarbons as
  typical triggers (plasticisation). A stressed PVT wall in LAB could craze (scatter light, lose TIR) or leach and
  yellow the liquid over weeks to months. Our guess: no outright dissolution, but crazing is plausible.

**Test before relying on it (add to §8):** soak EJ-200 offcuts in our LAB (one free, one bent in a three-point clamp,
one with a polished machined edge), with an acrylic offcut and a jar of plain liquid as controls; room temperature and
~40 °C; inspect at 1, 2 and 4 weeks for crazing, weight gain and the liquid's transmission at 430 nm. Repeat with
polystyrene if it is a candidate. If PVT fails: the thin acrylic front window plus the angle correction.

## 9d. Update 2026-12-09: options against cost (bars or one cell, PVT walls, number of PMTs)

The full study is `x17_facility_search/trigger_scint/SCINT_OPTIONS.md` (script `scint_options.py`). It compares 14
ways to build the layer behind the SiPM wall with one counting estimate, built on Geant4 depth profiles. It is a
scaling estimate, like the rest of this note. The points that change this plan are the following.

- **One cell per arm instead of two or three bars.** The seam of the two-bar design costs only about 1 % in beam days,
  so the argument is cost and work: fewer walls, fewer joints, half the tubes. Seven narrow tubes per arm would cost
  14 %.
- **The PVT-wall idea of §9c can gain at most about 7 %.** This is the difference between a 3 mm acrylic window and no
  window at all. With the chemistry unknown, we do not pursue it. The soak test of §9c is no longer needed for the
  design.
- **The window should be 3 to 4 mm.** The beam days rise by 4 % at 4 mm, 10 % at 5 mm and 40 % at 10 mm. A 3 mm
  window needs ribs every 12 to 15 cm (rough stress estimate, to be checked by the builder).
- **Depth: 5 cm of LAB is enough for the pairs.** The days are flat from 5 to 10 cm. The 8 cm depth buys cosmic
  rejection without the pointing cut, which matters on vertical arms.
- **The 70 L give four cells 58 × 58 × 5 cm (67 L) or two cells 58 × 58 × 8 cm (54 L).**
- **In the counting estimate the light yield does not matter between 4 and 100 pe/MeV.** One tube per end would then be
  enough, and four arms could run on the 8 borrowed tubes (about €9k to €10k instead of the +€51k of `reach_cost.py`).
  The pair-mass toy of §4 disagrees (10 → 20 pe/MeV is worth ×0.71), so the Geant4 reach fit must decide. Slot 1 can
  test it by recording runs with one tube per end switched off.
- **Against 5 to 6 cm PVT plates** the liquid gives the same days within 7 % and saves €2k to €10k for two arms,
  depending on the raw-plate price.

## 9e. Update 2026-12-09 (evening): the cell for four arms, its mechanics and the Geant4 run

`liquid/CELL_DESIGN.md` holds the follow-up Dylan asked for: one cell design for all four arms, the plate calculation
of the window on ribs, the expansion volume, the closed filling loop with dry PMTs, and the Geant4 run R12 (still
running on 9 Dec). The first Geant4 look contradicts one statement of §9d: the acrylic window is not a few-percent
effect on the energy, since 4 mm of window and the ribs take about 2.7 MeV of the 11.3 MeV that a bare PVT plate
measures. The cost in beam days is not known until the fit is done.

## 9f. Update 2026-12-11: Geant4 run R12 and the baseline

The Geant4 run R12 is finished and fitted (`CELL_DESIGN.md` §11). For four arms, a bare 5 cm PVT plate needs 19 beam
days to 3σ at 1 µA, an 8 cm LAB cell 27.5 to 31 days, and a 5 cm LAB cell about 37 days. The acrylic window and its
ribs take about 2.7 MeV of the pair's energy, so the window costs far more than the toys of this note assumed. **The
baseline (Dylan, 11 Dec) is one 58 × 58 × 5 cm calorimeter per arm: a LAB cell from the 70 L (option A) or a PVT plate
(option B).** The TNE raw-plate quote decides (`CELL_DESIGN.md` §11c). The bars of §5 and the 8 cm depth are no longer
the plan.

**Update 13 Dec 2026: run R12n.** At the n_TOF distance and with a 64 × 58 cm face, the LAB cell is 4.5 cm deep (the
most that the 70 L allow) and needs 47.9 beam days. The 5 cm PVT plate needs 22.5 days (`CELL_DESIGN.md` §11d). The thin
LAB cell loses reach mainly to cosmic muons that fall in the E_sum window.

## 10. Limits of this study

- Every number after §1 is a toy. The ray-trace has no Fresnel losses, no wavelength dependence and a simple wrap. Its
  absolute scale comes from the n_TOF data (×0.04, with anchors from 0.031 to 0.074).
- The fit of §2.2 uses the ray-trace for the shape of the light profile. A steeper real profile would raise the
  fitted pe/MeV somewhat. The χ² of cell A is 39 for 16 degrees of freedom, so the model is not perfect.
- The depth toy uses straight tracks with a detour factor, no showers, no lateral leakage and no backscatter. The
  energy lost before the liquid (Micromegas windows, SiPM wall) is a generic 15 % tail.
- The pair toy has internal pairs only. Cosmics and external conversions are left out, and in Geant4 the cosmics were
  half of the background in the signal region.
- We have not measured the liquid. Its light yield and its condition are taken from the literature.
- The e-mails and the run report do not say what exactly the German group shipped.

## 11. Files

| file | what |
|---|---|
| `toy/optics_liquid.py` | photon ray-trace of liquid cells (metal, white, acrylic walls) → `out/optics_liquid.csv`, `out/optics_ntof_profile.csv` |
| `toy/fit_ntof_cell.py` | fit of the n_TOF cells' muon efficiency profile → `out/ntof_cell_fit.csv` (reads the C4 output on `/media/dylan/data/x17/calorimetry/c4/`) |
| `toy/depth_scan.py` | X17 lepton containment against depth, and days against depth and light → `out/containment.csv`, `out/depth_scan.csv` (10 min) |
| `toy/builds.py` | the candidate builds → `out/liquid_builds.csv` |
| `toy/make_figures.py` | figures 1–3 |

Run order: `optics_liquid.py`, `fit_ntof_cell.py`, `depth_scan.py`, `builds.py`, `make_figures.py`, all with
`~/PycharmProjects/nTof_x17/.venv/bin/python` (pandas). The depth scan imports `fresh_look/toy/concepts_toy.py`.
