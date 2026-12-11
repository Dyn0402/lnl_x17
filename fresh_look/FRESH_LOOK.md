# A fresh look at the LNL X17 measurement: other ways to make it

2026-12-04. A broad survey of detector set-ups for ⁷Li(p,e⁺e⁻)⁸Be, first with no budget limit and then close to the
equipment we already have. It does not change the PAC proposal (deadline 10 Dec). It is input for slot 2 and for what
we do between the PAC answer and the beam.

**Status of the numbers.** Every number computed here is a **scaling estimate** from a toy model or from textbook
formulas (`toy/`). No Geant4 was run. Numbers from our earlier Geant4 studies are quoted with their section. Numbers
from the literature are in the four reports in `research/`, each with its reference.

**Decisions (Dylan, 4 Dec).**
1. The PAIR trigger goes wall-only: a SiPM wall in each of two arms, no plastic required (sections 5.1 and 5.1.1;
   `planning/plan.py` S10, checks in S11).
2. The energy is measured with plastic or with the JUNO liquid that we have. We do not pursue crystals. The next
   question is how to get the best energy resolution for a reasonable cost (section 5.4.1; `planning/plan.py` S12).

---

## 0. Summary

We asked how else the measurement could be made. The answer has four parts.

1. **Our design is not limited by the opening angle.** It is limited by the trigger acceptance and by the energy
   measurement. One degree of opening-angle resolution is 0.06 MeV on the pair mass. The pair mass resolution of the
   present design (0.4 to 0.8 MeV) comes from the lepton energies, and the low acceptance of slot 1 (0.8 %) comes
   from the small trigger plastics (section 1).
2. **With no budget limit, the detector to build is a low-mass tracker in a small solenoid with the target on the
   axis.** A helium-based TPC in a 0.25 T field gives a pair mass resolution of 0.10 to 0.15 MeV. The X17 is then a
   peak with X17/background of roughly 50 to 70 %, where our slot-2 design has roughly 15 % (toy). The University of
   Melbourne proposed this detector in 2023 and it has not been built. A crystal ball around a thin tracker is the
   second choice (section 4).
3. **Close to what we have, three ideas are worth a check, in order of cost** (section 5):
   - *Trigger on the SiPM walls alone and move the two arms in.* This costs nothing and gives roughly 7 to 11 times
     more X17 pairs in slot 1 (0.8 % → 6 to 10 %, toy). The open point is the singles rate of the walls from the
     478 keV photons.
   - *Borrow a calorimeter instead of buying plastics.* The 40 BaF₂ crystals of the n_TOF calorimeter or the 616 BGO
     crystals of PADME are each enough to cover two arms in large part, and about a third of each arm for four arms (corrected 4 Dec,
     section 5.4). Crystal walls that cover the arms fully give a pair mass resolution of roughly 0.26 MeV where the
     big plastics give 0.40 MeV (toy).
   - *New deep field cages on our Micromegas readout planes, in a 0.1 to 0.3 T field.* This is a new construction.
     It turns the arms into spectrometers (pair mass resolution roughly 0.23 MeV, toy).

   A magnetic field around the arms as they are does **not** work. The drift gap is 3 cm, so the momentum
   resolution would be 18 to 66 % (section 5.5).
4. **Four ideas are different in kind** (section 6).
   - *A ⁷Li beam on a hydrogen target, with the ⁸Be recoil as the observable.* This would be an inclusive search
     that does not depend on how the X17 decays. We found no earlier proposal of it. It is a long shot.
   - *The two-photon channel with the n_TOF BaF₂ calorimeter.* ATOMKI claimed X17 → γγ in May 2026 (slides). The
     n_TOF calorimeter around a lithium target on the CN could test this claim in days (estimate).
   - *A boron target*, for ¹¹B(p,e⁺e⁻)¹²C, which only ATOMKI has measured.
   - *A run underground at LNGS*, which removes the cosmic-ray question.

Figure 1 shows where each concept sits. The horizontal axis is the fraction of X17 pairs that the concept accepts. The
vertical axis is the ratio of X17 to internal pairs inside the X17 peak, which says how robust the result is against
an error on the background shape.

![Figure 1](figures/concept_landscape.png)

*Figure 1. Acceptance and signal purity of thirteen concepts, from the toy of section 3. Blue markers use only what
we have. Green markers add a loan or a purchase. Orange markers are new detectors. The grey band marks the region
where a 2 % error on the background shape is a third of the signal or more. A larger marker means less beam time to
3σ.*

---

## 1. What any detector for this measurement has to do

### 1.1 The reaction in numbers

A 1.10 MeV proton is captured by ⁷Li and makes ⁸Be at 18.15 MeV, almost at rest. With 1 µA on a thin film
(ATOMKI conditions, `x17_facility_search/lnl/ESTIMATES.md` §1) the target emits per day:

| what | per day into 4π at 1 µA |
|---|---|
| X17 pairs, if R = 5.8 × 10⁻⁶ (ATOMKI) | 930 |
| internal pairs of the 18.15 MeV transition to the ground state | 6.4 × 10⁵ |
| internal pairs of the 15.1 MeV transition to the 3 MeV state | 1.3 × 10⁶ |
| 15 to 18 MeV photons | 4.9 × 10⁸ |
| 478 keV photons (`slot1_feasibility/GAMMA_478_ESTIMATE.md`) | 8.6 × 10¹¹ |

The X17 is emitted with a velocity of 0.38 c and decays to an e⁺e⁻ pair. The two leptons have 5.6 to 12.5 MeV each
and an opening angle between 136° and 180°. A detector has to do four things.

1. **Accept the pairs.** 930 X17 pairs per day is enough only if a good fraction is detected.
2. **Measure the pair mass.** The internal pairs are an irreducible background. The X17 is separated from them only
   by its mass, so the ratio of X17 to background inside the peak is inversely proportional to the mass resolution.
3. **Separate the 18.15 MeV transition from the 15.1 MeV transition.** The 15.1 MeV transition gives twice as many
   pairs. This needs the energy sum of the pair to about 1 MeV.
4. **Reject pairs that do not come from the nucleus.** These are external conversions of the photons in the material
   near the target, and cosmic muons that cross two arms.

### 1.2 What sets the pair mass resolution

For a pair with a known energy sum W, the pair mass is m² = W² (1 − y²)(1 − cos θ)/2. Here θ is the opening angle and
y = (E₁ − E₂)/(E₁ + E₂) is the energy asymmetry. Table 1 gives the effect of each measurement error on the mass
(`toy/estimates.py`, `out/est_mass_terms.csv`).

*Table 1. Change of the reconstructed mass of a 16.8 MeV pair.*

| energy asymmetry y | opening angle | per 1° of opening angle | per 0.01 of y | per 1 % on each momentum, if W is not used |
|---|---|---|---|---|
| 0 | 136° | 0.06 MeV | 0 | 0.12 MeV |
| 0.2 | 142° | 0.05 MeV | 0.04 MeV | 0.12 MeV |
| 0.38 | 178° | 0.003 MeV | 0.07 MeV | 0.12 MeV |

The opening-angle resolution of the MX17 arms is 4.6° (Geant4, `lnl/FEASIBILITY_SIM.md` §10). This is 0.25 MeV on the
mass. The remaining width comes from the energies. A plastic scintillator measures each lepton to about 1 MeV, which
is 0.08 on y and 0.3 to 0.6 MeV on the mass. Without any energy measurement, the X17 pairs spread over the full range
of y, and the mass of one pair is uncertain by up to 1.2 MeV. **Therefore the energy measurement, not the tracking, is what a better
detector has to improve.**

### 1.3 The scattering floor

An 8.6 MeV/c lepton scatters in the first material that it crosses. Table 2 gives the scattering angle per lepton
(Highland formula, `out/est_scattering.csv`).

*Table 2. Multiple scattering of one 8.6 MeV/c lepton.*

| layer | x/X₀ | angle per lepton | effect on the opening angle |
|---|---|---|---|
| 20 µm carbon backing | 0.010 % | 0.6° | 0.9° |
| 50 µm Mylar wall (Melbourne) | 0.017 % | 0.8° | 1.1° |
| one bent silicon sensor, 50 µm (ITS3 class) | 0.05 % | 1.4° | 2.0° |
| 18 cm of air | 0.06 % | 1.6° | 2.2° |
| 18 cm of helium | 0.003 % | 0.3° | 0.4° |
| 0.4 mm carbon-fibre tube (MX17 chamber) | 0.16 % | 2.7° | 3.9° |
| 25 µm Cu backing (MEG II) | 0.17 % | 2.9° | 4.1° |
| 20 cm of argon | 0.17 % | 2.8° | 4.0° |
| 20 cm of He/iC₄H₁₀ 90/10 | 0.015 % | 0.7° | 1.1° |
| one Micromegas module (fitted, 3 % X₀) | 3 % | 14° | 19° |

Three conclusions follow from Table 2.

- Even the thinnest silicon sensor scatters a lepton by 1.4°. No tracker reaches much below 2° on the opening
  angle, and our 4.6° is within a factor of about 2 of the best possible.
- The air between the tube and the Micromegas costs as much as a silicon layer. A helium bag removes this term for
  very little money.
- A Micromegas module scatters by 14°. Therefore nothing useful can be measured behind the first chamber except the
  energy.

---

## 2. How the other groups do it

The full survey is `research/01_x17_experiments.md`. Table 3 is a summary.

*Table 3. X17 searches in nuclear transitions (references in `research/01_x17_experiments.md` §14).*

| experiment | detector | field | X17 pair acceptance | opening angle | energy | status, Dec 2026 |
|---|---|---|---|---|---|---|
| ATOMKI, 5 or 6 arms | small plastic telescopes + MWPC or DSSD | none | about 2.5 % of internal pairs | 7° FWHM | not found | anomalies claimed |
| MEG II | drift chamber in the COBRA solenoid | 0.19 T | about 0.4 % | 5.6° | 0.58 MeV on the sum | no signal; second run not confirmed |
| Hanoi | two DSSD + plastic arms at 140° | none | one angle only | not found | 5.2 % FWHM | > 4σ at 1.225 MeV |
| Montreal | cylindrical MWPC + 16 scintillator bars (ex DAPHNE) | none | 89 to 95 % of 4π | 2° FWHM (design) | 7 %/√E (estimate) | commissioning, no result |
| Prague | Timepix3 in vacuum + MWPC + six TPCs between permanent magnets | toroidal, 0.3 T | not found | 3° (expected) | 7 % (expected) | under construction |
| New JEDI | DSSD + plastics | none | 18 % (simulated) | not found | 4 % at 5 MeV | 2022 data in analysis |
| Melbourne | He/CO₂ TPC with Micromegas, 50 µm Mylar wall | 0.25 T | 17 % (simulated) | | mass σ = 0.10 MeV (simulated) | proposal of 2023, not built |
| LNL AN2000 | four clovers of plastic ΔE-E with SiPMs, in vacuum | none | not found | 2.5° (simulated) | Γ = 0.88 MeV at 17.6 MeV | 790 h taken in 2023-24, analysis ongoing |
| **MX17 at LNL, slot 1** | two Micromegas TPC arms + scintillators | none | 0.8 % | 4.6° | E_sum of about 40 % of the energy | proposal |

We take five lessons from the survey.

1. **Nobody has a published independent ⁸Be result except MEG II and Hanoi.** LNL, Montreal and New JEDI have
   hardware or data and no result. Projects that reuse hardware slipped by years.
2. **MEG II was limited by its beam and target, not by its detector.** A quarter of the beam was H₂⁺, so about 80 % of
   the pairs came from the 17.6 MeV state. The copper target support made 60 % of all pairs external conversions.
3. **Discrete small telescopes are the design to avoid.** Benmansour et al. (arXiv:2609.18383) show that cosmic
   muons make a peak near 140° in such a set-up. Our large arms with real track directions are the opposite design.
   No other nuclear-transition experiment combines large gas tracking arms and no magnetic field.
4. **Only one design aims at a mass peak instead of an angular excess.** This is the Melbourne TPC.
5. **ATOMKI now claims more than an excess** (slides of March and May 2026, no paper). The claims are a decay length
   of about 3 mm from two silicon layers, and a two-photon branching ratio of 1.5 × 10⁻⁵ from LaBr₃ detectors. A
   detector that measures the vertex, or that sees photon pairs, would test these claims directly.

---

## 3. Thirteen concepts on one footing

### 3.1 The toy

To compare very different detectors we wrote one toy (`toy/concepts_toy.py`). It generates X17 pairs and internal
pairs of both transitions with the same generator as our Geant4 studies. Each concept is described by four things: an
acceptance shape, an efficiency factor, a scattering angle per lepton, and a way to measure the lepton energies (none,
a calorimeter, or a magnetic field). The toy then gives four numbers for each concept.

- **Acceptance**: the fraction of X17 pairs that are accepted and reconstructed.
- **Peak width**: half of the central 68 % of the reconstructed X17 mass (or opening angle, for concepts with no
  energy measurement).
- **S/B**: X17 pairs over internal pairs inside that central 68 %.
- **Beam time to 3σ**: statistics only, with a known background shape.

The toy contains no external conversions, no cosmic rays and no thresholds. For this reason we give the beam time as
a ratio to the slot-2 design (four arms with big plastics), whose Geant4 value is 1.0 to 1.4 days at 1 µA
(`lnl/FEASIBILITY_SIM.md` §14). The efficiency factors of the MX17 rows are the Geant4 ones (§3 and §9 of that file).

### 3.2 The result

Figure 2 shows the layouts and Table 4 gives the numbers. Figure 3 shows the same numbers as bars.

![Figure 2](figures/concept_sketches.png)

*Figure 2. Six of the layouts, cut through the target perpendicular to the beam and drawn to one scale. The target is
the dot at the centre and the red lines are one pair.*

*Table 4. The thirteen concepts (toy, internal pairs only, 1 µA at 1.10 MeV). "Geant4" is the earlier full
simulation where one exists.*

| # | concept | acceptance | peak width | S/B in the peak | beam time to 3σ, relative | Geant4 |
|---|---|---|---|---|---|---|
| 1 | two arms as built (slot-1 plan) | 0.9 % | 0.78 MeV | 4 % | × 32 | 260 beam days |
| 2 | two arms, SiPM-wall trigger, angle only | 6.4 % | 12° | 2 % | × 6.6 | |
| 3 | same, arms at 12 cm | 10 % | 12° | 2 % | × 4.1 | |
| 4 | four arms as built | 1.0 % | 0.74 MeV | 4 % | × 28 | 17 d |
| 5 | four arms, SiPM-wall trigger, angle only | 17 % | 11° | 2 % | × 2.4 | |
| 6 | four arms + big plastics (slot-2 plan) | 12 % | 0.40 MeV | 15 % | × 1 | 1.0 d |
| 7 | four arms + crystal walls on loan | 14 % | 0.26 MeV | 27 % | × 0.37 | |
| 8 | four arms in a 0.1 T field, chambers as they are | 17 % | 0.52 MeV | 8 % | × 0.95 | |
| 9 | deep-drift TPCs on our readout planes, 0.2 to 0.3 T | 30 % | 0.23 MeV | 31 % | × 0.12 | |
| 10 | crystal ball + thin tracker, no field | 60 % | 0.21 MeV | 33 % | × 0.07 | |
| 11 | cylindrical helium TPC in a 0.25 T solenoid | 42 % | 0.11 MeV | 67 % | × 0.04 | 17 %, 0.10 MeV (Melbourne) |
| 12 | thin silicon barrel in a 0.3 T solenoid | 59 % | 0.14 MeV | 52 % | × 0.03 | |
| 13 | ring of six small telescopes (ATOMKI class) | 7 % | 0.41 MeV | 14 % | × 1.9 | |

![Figure 3](figures/concept_days_purity.png)

*Figure 3. Left: beam time to 3σ relative to the slot-2 design. Right: X17 over internal pairs inside the X17 peak,
with the peak width in brackets.*

We read four things from Table 4.

1. **Statistics are not the problem above row 6.** The slot-2 design already reaches 3σ in about one day. Every
   better detector reaches 3σ in hours. What improves from row 6 to row 12 is S/B, from 15 % to more than 50 %.
2. **S/B is what protects the result.** Our Geant4 study found that 2 % of unknown structure in the background shape
   multiplies the beam time of the slot-2 design by about 20 when all pairs are fitted (1.2 → 26 days), and that the
   cut on the energy asymmetry and the in-run controls bring it back to about 1 day (`lnl/FEASIBILITY_SIM.md` §12).
   At S/B = 50 % the same 2 % is a small correction without these tools.
3. **Rows 2, 3 and 5 give acceptance for free and no purity.** They are worth having for a calibration run such as
   slot 1, where the aim is that the measured distributions agree with Geant4.
4. **The toy is optimistic for the as-built rows and for the solenoid rows.** Geant4 gives 260 beam days for row 1
   because the copper hemisphere makes external conversions, which the toy does not have. The Melbourne simulation
   gives 17 % acceptance for row 11, where the toy gives 42 %, because the toy has no pattern recognition and no
   trigger threshold. The ranking is more reliable than the factors.

Figure 4 shows what one day of beam looks like in six of the concepts.

![Figure 4](figures/concept_spectra.png)

*Figure 4. Internal pairs (grey) and internal pairs plus ten times the ATOMKI signal (red) in one day at 1 µA, for six
concepts. The blue area is the part of the internal pairs that comes from the 15.1 MeV transition. With an angle-only
measurement (top left) the X17 is a broad shoulder on a background that is three times larger. With a good energy
measurement the X17 is a narrow peak.*

---

## 4. With no budget constraint

The literature survey for this section is `research/02_detector_technologies.md`.

### 4.1 A helium TPC in a small solenoid (rows 11 and 9)

**What it is.** The target sits on the axis of a solenoid of 40 to 60 cm bore and 0.25 to 0.5 T. The beam pipe near
the target is a 50 µm Mylar wall. A cylindrical TPC filled with a helium-based gas surrounds the pipe, and scintillators
outside the TPC give the trigger. The Melbourne proposal (arXiv:2302.13281) is this detector, with Micromegas readout.

**Why it is the best match.** Helium gas has a radiation length of about 1300 m with 10 % isobutane, so a lepton
scatters by 0.7° in 20 cm of track (Table 2). The momentum is then measured to about 1 % in 0.3 T
(`out/est_field.csv`), which no silicon tracker reaches at 8 MeV/c. The field gives the charge of each lepton and the
vertex of the pair. A cosmic muon is rejected by its curvature. An external conversion in the wall does not point to
the target.

**Numbers.** Melbourne simulates a mass resolution of 0.10 MeV, 17 % acceptance and external conversions below 0.1 %
of the internal pairs. Our toy gives 0.11 MeV and S/B = 67 %.

**What it costs.** No source gives a cost. Our rough estimate is 0.5 to 1 M€ and three years: a resistive solenoid
with an iron yoke, a new TPC with its electronics, and a new target chamber. A decommissioned MRI magnet is a
known shortcut. The ISOLDE Solenoidal Spectrometer got its 4 T magnet for about 160 kCHF, against 1.25 MCHF for a new
one (`research/04_existing_equipment.md` §2.2). We found no precedent of an MRI magnet run at 0.3 T.

**What we have for it.** Our collaboration has the Micromegas and DREAM know-how, and CEA built HARPO, a 30 cm TPC
for MeV e⁺e⁻ pairs. This is the natural long-term detector for our group if the anomaly survives slot 2.

### 4.2 A thin silicon barrel in a solenoid (row 12)

Two or four layers of thinned pixel sensors (Mu3e or ALICE ITS3 class, 0.05 to 0.12 % X₀ per layer) around the
target in a 0.3 T field. The acceptance is larger than for a TPC because the tracker is compact. However each layer
scatters the lepton by 1.4 to 2.3°, so the momentum resolution is 2 to 3 % and the mass resolution is 0.14 MeV, no
better than the helium TPC. The cost is higher and the technology is not ours. INFN Padova, Torino and Bari are
ALPIDE groups, and more than 70,000 ALPIDE chips were produced, so the sensors exist. We do not recommend this route
over the TPC.

### 4.3 A crystal ball around a thin tracker (row 10)

**What it is.** No field. A small low-mass tracker gives the directions. A closed shell of crystals measures the full
energy of each lepton and of every photon.

**Why it is attractive.** The acceptance is close to 4π. The energy of each lepton is measured to a few percent,
which gives a mass resolution of roughly 0.2 MeV (toy). The same detector sees X17 → γγ (section 6.2). Two such balls
exist in our institutes: the n_TOF Total Absorption Calorimeter (40 BaF₂ crystals of 15 cm, inner radius 10 cm, 95 %
of 4π) and MEDEA at LNS (180 BaF₂ modules of 20 cm, inner radius 22 cm).

**The difficulties.** An 8 MeV electron radiates 20 to 30 % of its energy in a high-Z crystal
(`research/02_detector_technologies.md` §6.2), so the crystals must be large and the energy response has a tail. The
crystals also detect the 15 to 18 MeV photons with high efficiency, so the trigger must come from the tracker. The
tracker must fit inside a radius of 10 cm (n_TOF calorimeter) or 22 cm (MEDEA). Our Micromegas arms do not fit. A
small cylindrical tracker would be a new detector.

### 4.4 Montreal and Prague as existence proofs

Montreal covers 89 to 95 % of 4π with one cylindrical wire chamber and long scintillator bars and no field. This is
the cheap way to large acceptance, and it reuses the DAPHNE detector. Prague makes its field with permanent magnets
between six small TPC sectors, because "a small experiment justifies neither the additional complexity nor the space"
of an electromagnet. Both show that a small group can build these detectors, and both are years late.

---

## 5. Close to what we have

The survey of equipment in our institutes is `research/04_existing_equipment.md`. Table 5 lists the ideas in order of
cost. The costs are rough estimates.

*Table 5. Ideas that start from the MX17 hardware.*

| # | idea | gain (toy) | cost | what must be checked first |
|---|---|---|---|---|
| 5.1 | trigger on the SiPM walls alone | × 5 pairs in slot 1 with the 16 bars read today, × 7 with all 20 | one logic section and a threshold setting (20 bars: about 10 k€) | light yield of a wall segment (5.1.1) |
| 5.2 | move the two arms in to 12 cm | × 1.6 pairs | mechanics | clearance at the holder, singles rate |
| 5.3 | helium bag between tube and Micromegas | opening angle 4.6° → about 4.0° | < 1 k€ | nothing |
| 5.4 | crystal walls on loan, instead of big plastics | mass 0.40 → 0.26 MeV, S/B 15 → 27 % | transport, PMT bases, readout | availability (ask), response to electrons |
| 5.5 | a field around the arms as they are | none | 25 kW of coils | ruled out here |
| 5.6 | deep field cages on our readout planes + field | mass 0.23 MeV, S/B 31 % | new cages, a magnet (order 100 k€) | a design study |
| 5.7 | work with the LNL clover group | shared target, cosmics, γ monitor | none | a conversation |

### 5.1 Trigger on the SiPM walls alone

**The idea.** In the slot-1 plan a trigger leg is a SiPM bar AND the small plastic behind it. The two 20 × 30 cm
plastics per arm cover a small part of the Micromegas cone, and this is why only 0.8 % of the X17 pairs remain of the
12 % that cross both Micromegas (`sim2arm/SAME_ARM.md` §7). The SiPM wall is 50 × 50 cm. A lepton that crosses a
Micromegas also crosses the wall in 83 % of the cases (`lnl/FEASIBILITY_SIM.md` §9). Therefore a trigger on the two
walls alone, with no plastic required, keeps about 69 % of the pairs instead of 7 %.

**What it gives.** The toy gives 6.4 % of the X17 pairs for two arms, which is 7 times the slot-1 plan. The pairs
that also hit a plastic or a liquid cell keep their energy sum. The other pairs have the opening angle only. For
slot 1 this means 7 times more pairs for the comparison with Geant4, for the 441 keV calibration and for the
acceptance from event mixing. With four arms it gives the acceptance of the big plastics without buying them, but
without the energy sum (row 5 of Table 4).

**Two remarks (added 4 Dec).** First, the toy assumes that all 20 bars of each wall are read. Today 16 of 20 are read
(inventory, `walls`). The earlier Geant4 trigger study has both cases for four arms: both leptons in a Micromegas and
in a wall is 16.6 % of the X17 pairs with 20 bars and 11.8 % with 16 bars (`trigger_scint/TRIGGER_OPTIONS.md` §0,
item 4). The toy gives 17.1 % for the same case with 20 bars, so the two agree. With 16 bars the gain for slot 1 is
therefore about 5 and not 7. Second, the plastic is not removed. It is only no longer required in the trigger. It is
still recorded, and a pair that hits it keeps its energy sum.

**The open point.** The bars are 3 mm thick, so a lepton leaves only about 0.6 MeV in a bar (median of the Geant4
table `sel_v3`). At 1.10 MeV the target emits 1.0 × 10⁷ photons per second of 478 keV. The Compton edge of a
478 keV photon is 311 keV. Therefore the wall threshold must sit between 0.31 and 0.6 MeV. We estimate that each wall sees about
4 × 10⁴ Compton electrons per second from these photons (13 % of the solid angle, 3 % interaction probability in 3 mm
of plastic), almost all of them below the Compton edge. The checks are:
1. the width of the cosmic peak in one bar, from the n_TOF beam-off data;
2. the accidental rate of two walls in 20 ns at that singles rate;
3. the pair acceptance with a wall-only leg, from the existing Geant4 tables on EOS (the local copies keep only
   events with two plastic legs).

On the 441 keV day the beam is below the 546 keV threshold of ⁷Li(p,p′γ), so there are no 478 keV photons and the
wall trigger can be used with a low threshold. An aerogel Cherenkov layer with n = 1.03 would be a trigger that is
blind to 478 keV photons by construction (electron threshold 1.6 MeV), at the cost of a new detector.

### 5.1.1 Threshold, rate and what changes in the trigger (added 4 Dec, estimate)

Dylan asked whether this trigger needs an upper and a lower threshold, and whether the rate stays under control.
`toy/wall_trigger.py` answers with three inputs: the 478 keV scatter rate in a wall (3 × 10⁴ per second,
`slot1_feasibility/GAMMA_478_ESTIMATE.md` §3.2), the energy that a lepton leaves in a wall in Geant4 (`sel_v3`), and
an assumed light yield of a wall segment. Figure 6 shows the result.

![Figure 6](figures/wall_trigger.png)

*Figure 6. Left: the energy left in the 3 mm wall by Compton electrons of 478 keV photons and by the leptons of a pair
(Geant4), before any resolution. Centre: the fraction of pairs that pass the wall threshold, for four light yields.
Right: the random two-wall coincidences from the 478 keV line at 1.10 MeV and 1 µA. The green band is the range of
useful thresholds.*

1. **One threshold is enough.** The Compton electrons of the 478 keV line end at 0.311 MeV. The leptons start at
   about 0.45 MeV (5 % of the legs are below 0.46 MeV, the median is 0.60 MeV). Everything that we want to reject is
   below the leptons, so no upper threshold is needed. The threshold has to move from ½ MIP (0.30 MeV, the n_TOF
   setting) to about 0.35 to 0.40 MeV.
2. **The pair rate does not blow up.** Table 6 gives the numbers. Even at the n_TOF setting of 0.30 MeV the randoms
   are 0.1 to 0.4 Hz for two walls. The planned trigger rate at 1 µA is about 100 Hz (`daq_trigger/PLAN.md` §2.2).
   The scatter rate is uncertain by a factor 2, which is a factor 4 on the randoms. Four arms have six wall pairs, so
   the randoms are 6 times larger. In every case they stay below a few Hz.
3. **The single-arm trigger must keep the plastic.** A wall alone counts 1 to 3 kHz at these thresholds. The
   prescaled SINGLE trigger would be swamped by 478 keV electrons. Therefore only the PAIR trigger drops the plastic.
4. **What is not known is the light yield.** With 50 photoelectrons per MeV or more, a threshold of 0.35 MeV keeps
   94 % of the pairs. With 20 photoelectrons per MeV it keeps 79 %, and the gain of the wall trigger shrinks
   accordingly. The width of the cosmic peak in one segment of the n_TOF data gives this number.

*Table 6. Wall-only pair trigger at 1.10 MeV and 1 µA, two arms, 16 bars read, ±20 ns (estimate).*

| segment light yield | threshold | 478 keV singles per wall | random pairs | pairs kept |
|---|---|---|---|---|
| 20 pe/MeV | 0.30 MeV | 3.0 kHz | 0.35 Hz | 88 % |
| 20 pe/MeV | 0.40 MeV | 1.0 kHz | 0.04 Hz | 68 % |
| 50 pe/MeV | 0.30 MeV | 2.6 kHz | 0.28 Hz | 98 % |
| 50 pe/MeV | 0.35 MeV | 1.4 kHz | 0.07 Hz | 94 % |
| 50 pe/MeV | 0.40 MeV | 0.4 kHz | 0.006 Hz | 84 % |
| 150 pe/MeV | 0.35 MeV | 0.5 kHz | 0.01 Hz | 99 % |
| 150 pe/MeV | 0.40 MeV | 0.05 kHz | < 0.001 Hz | 94 % |

**What changes in the trigger.** In the planned chain (`daq_trigger/PLAN.md` §3.3) board M1 discriminates the wall
segment sums, M2 the plastics, M3 makes the leg (wall AND plastic within 20 ns) and M4 makes Singles and Doubles. The
wall-only PAIR is one more coincidence: the wall OR of one arm AND the wall OR of the other arm, taken from M1. This
is one section of an N1081B and a second M1 threshold setting. It can run in parallel with the planned PAIR, and
the trigger word records which one fired. We see no new module in it, but this must be checked against the number of
free sections for the two-arm set-up.

**Limits of this estimate.** The lepton deposit comes from Geant4 rows that also have a plastic leg. Leptons that
miss the plastics cross the wall at larger angles and leave somewhat more energy. The SiPM dark noise, the light
attenuation along a 50 cm bar and the ganging of four bars per segment are not in the estimate. The n_TOF walls ran
at ½ MIP, so the dark noise is not expected to be the problem. The singles from cosmic rays (about 40 Hz per wall) and
from real charged particles add less than 0.01 Hz of randoms.

### 5.2 Move the two arms in

With two opposite arms there is no neighbouring arm, so the Micromegas can sit closer than 20.4 cm. At 12 cm each arm
covers ±55° instead of ±42°. The toy gives 1.6 times more X17 pairs, and the accepted opening angles start at about 70°
instead of 96°, which gives a longer sideband below the X17 edge. The lever arm of the chord method changes little.
The singles and the cosmic coincidences rise by a similar factor. The check is the mechanical clearance around the
copper hemisphere and its flange (ask).

### 5.3 A helium bag

Table 2 shows that 18 cm of air scatters as much as a silicon sensor. A thin bag of helium between the carbon-fibre
tube and the Micromegas window removes 2.2° from the opening angle in quadrature. `x17_facility_search/he4_bag/`
already describes such a bag for n_TOF. The gain is small (4.6° → about 4.0°) and the cost is small.

### 5.4 Crystal walls on loan

**The idea.** The big plastics of slot 2 (four plates of 78 × 80 × 5 cm, about 22 k€, range 14 to 94 k€) do two jobs:
trigger acceptance and energy. A wall of crystals behind each arm does the energy job better, and section 5.1 may do
the acceptance job for free.

**What exists** (`research/04_existing_equipment.md` §1):

| crystals | number and size | enough for | status |
|---|---|---|---|
| n_TOF Total Absorption Calorimeter | 40 BaF₂, tapered, cut from cylinders of 14 cm diameter × 15 cm | about 0.5 m² in total with the wide faces forward: 35 × 35 cm per arm for four arms, 50 × 50 cm for two | used at n_TOF in 2024; free when n_TOF has no beam (ask) |
| PADME calorimeter | 616 BGO, 2.1 × 2.1 × 23 cm | 0.27 m² in total: two walls of 37 × 37 cm | in use until Nov 2025; plans after Run IV not found (ask) |
| GASP / EUROBALL BGO shields at LNL | BGO pieces of about 19 cm | unknown | re-used once for GALILEO; free stock not found (ask) |
| HECTOR+, PARIS | large LaBr₃, phoswich clusters | a few crystals | travelling arrays, small area |

The n_TOF calorimeter is the best fit. It belongs to our own collaboration, it has only 40 channels, and its crystals
are individual capsules, each with its own photomultiplier. Its resolution is 6 % at 6.1 MeV.

**How much of an arm they cover (corrected 4 Dec).** A wall behind the SiPM wall sits about 36 cm from the beam axis.
At that distance the shadow of the Micromegas active area is about 64 × 58 cm. Ten n_TOF crystals with their wide
faces forward cover about 35 × 35 cm, which is a third of the shadow. Twenty crystals cover about two thirds. The
crystals are also tapered, because they were cut to form a sphere of 10 cm inner radius, so they do not stack into a
flat wall without gaps at the back. Therefore the n_TOF crystals fit two arms better than four. A wall directly
behind the Micromegas (26 cm, shadow 46 × 42 cm), in place of the small plastics and behind a SiPM wall moved
forward, would need fewer crystals. The toy row 7 assumes a wall that covers the full shadow.

**What it gives.** The toy gives a mass resolution of 0.26 MeV and S/B = 27 %, against 0.40 MeV and 15 % for the big
plastics. The toy assumes 4 % on the energy of an 8.5 MeV lepton and a 20 % tail.

**The open points.** The response of BaF₂ or BGO to 5 to 12 MeV electrons behind 3 % X₀ of Micromegas is not in the
literature that we found. High-Z crystals are also efficient photon detectors, so the wall must not be in the trigger
alone. A Geant4 run with a crystal wall in place of the plastic would answer both.

### 5.4.1 What crystals cost, and the other options (added 4 Dec)

**Cost.** We have no quote. Large BaF₂, BGO and CsI crystals cost a few euros per cm³ (order of magnitude, from
memory of calorimeter projects; NaI is cheaper, LYSO and LaBr₃ are ten times more). The 40 n_TOF crystals are about
58 litres of BaF₂ (a shell from 10 to 25 cm radius), so their replacement value is a few hundred k€ with their
photomultipliers. A new crystal wall of 46 × 42 × 8 cm behind one arm is 15 litres, which is 50 to 80 k€ per arm
before the photosensors. The big plastics are about 22 k€ for four arms. **Therefore we cannot buy crystal walls, and
a loan of the n_TOF calorimeter as loose crystals is unlikely.** It is a calibrated instrument that n_TOF uses, and it
would have to be taken out of its honeycomb.

**Crystals that INFN owns and that may be idle (ask).** A loan inside INFN for an experiment at an INFN laboratory is
the usual route. The PADME calorimeter itself is made of re-cut L3 crystals.

| crystals | owner | what we know |
|---|---|---|
| MEDEA, 180 BaF₂ modules of 20 cm | INFN-LNS | no experiment found since 2018; about 1 m² of crystal face, enough for four arms |
| HECTOR, 8 BaF₂ of about 14 × 17 cm | INFN Milano | a travelling array; no recent campaign found; enough for one wall of 35 × 35 cm |
| PADME, 616 BGO of 2.1 × 2.1 × 23 cm | INFN-LNF | in use to Nov 2025; 0.27 m² |
| BGO of the GASP and EUROBALL shields | LNL | re-cut and re-used once at LNL; free stock not found |
| other L3 BGO | INFN Roma / LNF | a Roma study gave about 150 $ per crystal to re-machine them; stock not found |

**The other route is a better plastic.** `toy/calo_scan.py` repeats the toy for four arms with full-size walls and
changes only the energy response. The stochastic term a is 1/√(photoelectrons per MeV). The 2 cm bars as measured
have 10 pe/MeV, a = 0.32 (`lnl/FEASIBILITY_SIM.md` §14). The big-plastics row of Table 4 uses this value. The planned
5 cm plate with two PMTs is expected at 21 pe/MeV, and at 41 pe/MeV if it is split in two bars
(`trigger_scint/TRIGGER_OPTIONS.md` §8). The "tail" is the fraction of leptons that lose up to half of their energy
before or outside the scintillator.

*Table 7. Pair mass resolution against the energy response (toy, four arms, full-size walls).*

| energy response | σ_E at 8.5 MeV | tail | pair mass width | S/B in the peak | beam time, relative |
|---|---|---|---|---|---|
| 10 pe/MeV (2 cm bars, Table 4 row 6) | 1.0 MeV | 30 % | 0.40 MeV | 15 % | × 1 |
| 21 pe/MeV (5 cm plate, 2 PMTs) | 0.73 MeV | 30 % | 0.34 MeV | 20 % | × 0.73 |
| 41 pe/MeV (plate split in two) | 0.50 MeV | 30 % | 0.32 MeV | 21 % | × 0.55 |
| 41 pe/MeV | 0.50 MeV | 20 % | 0.28 MeV | 25 % | × 0.47 |
| 70 pe/MeV (crystal class, Table 4 row 7) | 0.39 MeV | 20 % | 0.26 MeV | 27 % | × 0.43 |
| 150 pe/MeV | 0.29 MeV | 20 % | 0.24 MeV | 29 % | × 0.40 |

We read two things from Table 7.

1. **Most of the gain of the crystals comes from the light yield, and a well-built plastic has it.** A plate with
   21 to 41 pe/MeV gives 0.32 to 0.34 MeV. The crystals give 0.26 MeV. The step from the 2 cm bars to a good plate is
   larger than the step from a good plate to crystals.
2. **Beyond about 40 pe/MeV the tail matters more than the light.** The tail is energy lost in the Micromegas, the
   SiPM wall and the edges. A plastic radiates little (2.6 % at 8 MeV against 20 to 28 % for the crystals), so the
   plastic may have the smaller tail. The toy does not know this. Geant4 does.

**Therefore the cheap version of the crystal idea is to specify the big plastics for light yield:** split plates,
more photocathode, and a measured number of photoelectrons per MeV in the order. The wider liquid cells that
Pierfrancesco suggested (`planning/plan.py`, task on the 70 L) are the same idea with liquid. A liquid cell reaches a
high light yield if the vessel is reflective and the PMT coverage is good.

### 5.5 A magnetic field around the arms as they are: ruled out

The idea was to put the existing arms in a weak field and to measure the momentum from the bend between the target
and the track segment in the Micromegas. The drift gap of our chambers is 3 cm, so the segment direction is known to
15° as measured and 3° at best (`lnl/FEASIBILITY_SIM.md` §4). In 0.1 T the direction of a lepton at the chamber
differs from the straight line to the target by 23°. The momentum resolution is then 66 % with 15° segments and 18 %
with 3° segments (`out/est_field.csv`). The toy with 20 % gives no gain over the big plastics (row 8).
A stronger field curls the leptons up before they reach the arms. A Helmholtz pair for 0.1 T over 1.2 m needs about
26 kW and 1.5 t of copper (`out/est_helmholtz.csv`).

### 5.6 Deep field cages on our readout planes, in a field

**The idea.** Keep the five 40 × 36 cm Micromegas readout planes and the DREAM electronics. Replace the 3 cm drift
gap by a field cage of 20 cm, filled with a helium-based gas, so that each lepton leaves a 20 cm track. Put the arms
in a field of 0.1 to 0.3 T.

**What it gives.** With 20 cm of track in He/iC₄H₁₀ the momentum resolution is about 3 % at 0.1 T and 1 % at 0.3 T. In
an argon-based gas it is 9 % and 3 % (`out/est_field.csv`). The toy with 4 % gives a mass resolution of 0.23 MeV and
S/B = 31 %, and no calorimeter is needed. Without the field, a deep cage still gives a true three-dimensional track,
which improves the segment direction from 15° to about 1° for the cosmic veto and allows a vertex cut.

**What it costs.** Four new field cages and gas volumes, and a magnet. The options for the magnet are a resistive
Helmholtz pair (0.1 T, 26 kW), permanent magnets between the arms as in Prague, or a dipole on loan (the PADME
dipole is a CERN loan to LNF: 0.5 T, but a 23 cm gap). This is a project of the size of slot 2 itself. It is the
upgrade to consider if slot 2 sees something.

### 5.7 The LNL clover group

LNL has its own ⁸Be spectrometer: four clovers of plastic ΔE-E telescopes with SiPM readout, in vacuum at 12.5 cm
from the target. It took 790 h on AN2000 in 2023-24 and its group (Góngora-Servín, Marchi, Goasduff, Valiente-Dobón)
presented in May 2026. Its calorimeter blocks are 10 × 5 × 5 cm, too small to serve as walls for our arms. However
this group has what we lack at LNL: a measured cosmic background in a ⁸Be set-up, experience with LiF targets on
that beam line, and a LaBr₃ target monitor. The two detectors are complementary (theirs has energy and small
acceptance, ours has tracks and large arms). A common run on one target would give two independent measurements of
the same pairs.

### 5.8 What we looked at and dropped

- **A cosmic veto from borrowed paddles.** We found no free stock of large scintillators in INFN (OPERA went to JUNO,
  MACRO to Daya Bay). The track veto and the time of flight stay our tools.
- **A timing RPC in each arm (added 11 Dec, estimate).** RPCs give large areas and 50–100 ps timing, so we asked
  whether one is worth adding. It is not, for three reasons.
  1. *Material.* A standard multigap timing RPC (the EEE type) holds about 9–10 mm of glass, two circuit boards
     and honeycomb panels. This is roughly 2.5–3 g/cm², or about 10 % of a radiation length. An 8 MeV electron
     loses about 2 MeV per g/cm², so it loses about 5–6 MeV in the chamber. Our leptons have 5.6 to 12.5 MeV
     (section 1.1). Therefore such a chamber in front of the plastic or the liquid would remove half or more of each
     lepton's energy and ruin the energy measurement. A low-mass RPC built for us (0.5–1 g/cm²) would cost 1–2 MeV
     with a spread of a few hundred keV. This is tolerable, but it is still more material than the 3 mm SiPM wall
     (about 0.6 MeV) that it would replace. Behind the calorimeter an RPC sees only cosmic muons, since a 10 MeV
     electron stops in about 5 cm of plastic.
  2. *Timing is not our limit.* The SiPM walls already give σ_t ≈ 0.5–0.6 ns per arm (n_TOF beam-off
     cosmics, `planning/plan.py`, the task on timing with the LNL readout). In the fit region there are 72 cosmic pairs per day against 825 beam
     pairs (run L19, `planning/plan.py`, the task on the A–C wall coincidences). The beam pairs (internal pairs and external conversions) are prompt and
     come from the target, so no timing separates them from the X17. Even a perfect time-of-flight cut would remove
     at most about 9 % of the background, roughly 5–10 % on the days to 3σ. The 478 keV randoms of the wall-only
     trigger are already below 1 Hz (section 5.1.1).
  3. *Area does not help.* The acceptance is set by the Micromegas (about 50 × 50 cm), and the walls already cover
     it. Area beyond the tracker adds nothing, since the opening angle needs the track.

  The cost would be about 20–40 k€ plus several person-months to build and commission four arms (about 1 m²): 3–5 k€
  of glass, boards and HV, 10–25 k€ of fast front-end and TDCs for about 160 strip channels, and a R134a/SF₆ gas
  system, which is expensive at LNL (`correspondence/2026-12-08_mastinu_budget_answers.md`). Borrowed chambers (EEE
  or ALICE TOF groups, Bologna) would bring this to about 10–15 k€, but the material problem stays. These costs are
  rough estimates from typical values, not quotes. The only use we see is a large cosmic veto above the whole
  set-up, away from the leptons' path, and cosmics are a small part of the background. The money is better spent on
  the energy measurement (the liquid's light yield and depth, section 5.4.1) and on reading all 20 wall bars.
- **Lead glass as a calorimeter.** The OPAL blocks have about 1 photoelectron per MeV, which is useless at 8 MeV.
- **The liquid scintillator cells.** They are already covered in `slot1_feasibility/LIQUID_CELLS.md`.
- **Target holder and backing.** They are covered in `sim2arm/R10_AL_OGIVE.md` and task R13. The survey confirms
  their weight: copper near the target was the main problem of MEG II.

---

## 6. Ideas that are different in kind

The literature check for this section is `research/03_reactions_and_methods.md`.

### 6.1 Inverse kinematics: the ⁸Be recoil as the observable

**The idea.** We send a ⁷Li beam of 7.7 MeV onto a hydrogen target, instead of a proton beam onto lithium. The ⁸Be is
then made with a velocity of 0.042 c and a momentum of 316 MeV/c. When the ⁸Be emits a photon or an X17 and reaches
its ground state, the ground state takes the recoil momentum and breaks into two α particles 92 keV apart. Both α
particles fly forward with about 3.3 MeV each, so they leave the target and can be measured. The sum of their momenta
is the momentum of the ⁸Be, and its difference from the beam momentum is the recoil. Figure 5 shows the picture.

![Figure 5](figures/inverse_kinematics.png)

*Figure 5. Left: a ⁷Li beam on a hydrogen jet. The ⁸Be ground state stays inside a cone of ±57 mrad after a photon and
±22 mrad after an X17. Right: the recoil momentum of the ⁸Be in its rest frame as a function of the mass of what was
emitted. A photon gives 18.15 MeV/c and a 16.8 MeV particle gives 6.9 MeV/c.*

**Why it is interesting.** The recoil momentum is 18.15 MeV/c for a photon and 6.9 MeV/c for an X17, whatever the X17
decays to. This would be an **inclusive** search. It would see an X17 that decays to e⁺e⁻, to two photons, or to
something invisible. The two α particles 92 keV apart identify the ⁸Be ground state, so the 15.1 MeV transition and
the ⁷Li(p,α)α reaction are removed by the tag itself. No lepton has to be detected, so there is no external
conversion and no cosmic-ray background. The systematic errors would share nothing with any e⁺e⁻ measurement.

**We found no proposal of this method** for the X17 or for any light boson in a nuclear transition
(`research/03` §1.2). The nearest work is from Aarhus, where the photon energy of ⁷Li(p,γ)αα was reconstructed from
the two α particles in normal kinematics (arXiv:1802.10404). In normal kinematics the α particles of the ground state
have 46 keV and stay in the target. Inverse kinematics is what makes them visible.

**The numbers** (`out/est_inverse.csv`, `out/est_inverse_target.csv`, and `research/03` §1.1):

| quantity | value |
|---|---|
| recoil momentum resolution needed for 0.2 MeV on the missing mass | 0.5 MeV/c, which is 0.16 % of 316 MeV/c |
| needed per α particle | about 0.5 % in energy (15 keV) and 3 mrad in angle |
| opening of the two α particles | ±121 mrad around the ⁸Be direction |
| hydrogen target | windowless jet of about 10¹⁸ atoms/cm² (the beam loses 10 to 20 keV) |
| scattering of an α particle in that jet | 0.2 mrad, 0.04 MeV/c |
| X17 per day at 1 particle-µA on 10¹⁸ atoms/cm² | 15 to 55 before acceptance (two estimates) |

**The obstacles.** There are four, and we do not know whether they can be overcome.
1. The photon peak is 1.7 × 10⁵ times larger than the X17 signal and sits 11 MeV/c away. The tails of the momentum
   resolution must be below 10⁻⁶ there.
2. The internal pairs remain. They give a continuous recoil spectrum under the X17 peak, as in every other method.
3. The two α particles must be measured within 10° of a beam of 6 × 10¹² ions per second. Recoil separators accept
   ±20 to ±40 mrad, which is too small for the α pair. A large-acceptance spectrometer at 0° (MAGNEX at LNS, PRISMA
   at LNL: about ±100 mrad, from memory, to check) would accept roughly 40 % of the pairs (our rough estimate). The recoil
   protons of elastic scattering have the same magnetic rigidity as the α particles and must be removed by particle
   identification.
4. The beam. EXOTIC at LNL runs ⁷Li at 34 to 48 MeV on a gas cell with windows, which does not fit. Whether the
   Tandem delivers ⁷Li at 7.7 MeV with good emittance is a question for LNL (ask).

The same idea with a ¹¹B beam (¹¹B + p → ¹²C at 17.23 MeV) gives a bound ¹²C recoil, which is the standard case for a
recoil separator. However the yield is about 10⁻¹⁶ X17 recoils per beam ion, at the limit of what separators reject.

**Verdict.** This is a long shot and not a detector for our group to build. It is new, it is inclusive, and it could
be done with a recoil-physics group at an existing spectrometer. It deserves a short note.

### 6.2 The two-photon channel

ATOMKI showed a preliminary ⁷Li(p,γγ)⁸Be measurement with LaBr₃ detectors in May 2026, with a two-photon branching
ratio of 1.5 × 10⁻⁵ (slides only). A spin-1 particle cannot decay to two photons, so this claim and the vector X17
cannot both be right. Nobody else has measured this channel.

A closed calorimeter with fast timing is the right detector for it. The n_TOF Total Absorption Calorimeter covers
95 % of 4π with 40 BaF₂ crystals, and BaF₂ has sub-nanosecond timing. If the branching ratio is relative to the
ground-state photon, a lithium target at 1 µA would emit about 2400 photon pairs per day, each with 18.15 MeV in total
and an opening angle above 136°. **The n_TOF calorimeter around a lithium target on the CN would therefore test the
ATOMKI two-photon claim in days, with no tracker** (estimate; the backgrounds are one photon shared between two
crystals, cosmic muons and pile-up, and they need a simulation). This measurement needs the calorimeter as it is.
It is independent of the MX17 arms.

### 6.3 A boron target

¹¹B(p,e⁺e⁻)¹²C at the 17.23 MeV state needs 1.4 to 2.5 MeV protons, which the CN delivers. Only ATOMKI has measured
it (m = 17.03 MeV, B = 3.6 × 10⁻⁶). Boron films are stable in air, where lithium films are not. The theory papers
agree that ¹²C separates the models: a pseudoscalar X17 is forbidden in this transition (Barducci and Toni). Our
proton survey estimated that ¹²C is 1.6 times faster than ⁸Be per µA (`x17_facility_search/survey/proton/` §0, an
estimate that wants a Geant4 run). Therefore a boron target in slot 2 would give a result that nobody but ATOMKI has,
with the same detector and a few more beam days.

### 6.4 Underground

The Bellotti Ion Beam Facility at LNGS has a 3.5 MV machine with up to 1 mA of protons, under 1400 m of rock. The muon
flux is 3.4 × 10⁻⁴ m⁻² s⁻¹, about 10⁶ times lower than at the surface. After Benmansour et al. the cosmic-ray
background is the first question that any ⁸Be result will be asked. A run at LNGS removes the question instead of
answering it. We found no ⁷Li X17 proposal there. The facility has yearly calls in early July, and Carlo Gustavino is
in LUNA. This was already the first name on the shortlist of our proton survey. It is the natural site for a
slot 3, with any of the detectors above.

### 6.5 Other handles on the same reaction

- **The beam energy.** The edge of the opening-angle distribution moves from about 144° at 441 keV to about 133° at 1.225 MeV for a
  particle of 16.8 MeV. No background does this. Slot 2 already plans 0.80, 1.10 and 1.225 MeV.
- **Pairs out of the plane perpendicular to the beam.** ATOMKI detected pairs only in that plane. The distribution of
  the pair direction relative to the beam separates the spin and parity of the X17 (Viviani et al.). Our four arms
  cover ±45° around the perpendicular plane. The fifth chamber placed downstream of the target, where the beam has
  already stopped, would add pairs between the beam direction and the side arms.
- **The decay vertex.** ATOMKI's preliminary decay length is about 3 mm. FASER (November 2026) excludes a vector X17
  with such a long lifetime (`research/03` §5), so the claim is in tension with other data. A tracker with 1 mm vertex resolution at the
  target would test it. Our arms as they are cannot do this (the segment direction is known to 15°). A deep-drift TPC
  would be limited by scattering in the tube wall to about 1.2 mm per track (2.7° at 25 mm).
- **What we looked at and dropped.** Populating the 18.15 MeV state by a transfer reaction with a tagged particle is
  not viable, because the state decays to the ground state by a photon only 1.4 × 10⁻⁵ of the time. Deuteron-induced
  reactions (d+d, ⁶Li+d, ¹⁰B+d) have no X17 proposal and cross sections of nanobarns or strong neutron production. A
  polarised beam and a laser-Compton photon beam on these states were not found in the literature and we did not
  study them.

---

## 7. What we do next

Updated 4 Dec after the two decisions at the top. None of it is needed before the PAC deadline.

1. **The wall-only PAIR trigger (decided; `plan.py` S11).**
   - Take the light yield of a wall segment (pe/MeV) and the width of its cosmic peak from the n_TOF data. This
     fixes the threshold and the fraction of pairs kept (section 5.1.1).
   - Fetch the Geant4 tables with all pairs from EOS and count the pairs with a wall hit in both arms, for two arms
     and with 16 and 20 bars. This replaces the toy factor of 5 to 7.
   - Check that the two-arm logic has a free N1081B section for the second PAIR, and add it to bench test T1.
2. **The best energy resolution for a reasonable cost, with plastic or the JUNO liquid (`plan.py` S12).** The liquid part is
   answered in `liquid/LIQUID_PLAN.md` (4 Dec): 8 cm deep acrylic bars, 11–26 pe/MeV on the n_TOF scale.
   - Fix a target in photoelectrons per MeV. The toy says that 20 to 40 pe/MeV is where most of the gain is (Table 7).
   - Compare the designs that reach it: a 5 cm plate with two PMTs, the plate split in two bars, a liquid cell with
     a reflective vessel and good PMT coverage. The light-collection numbers are in
     `x17_facility_search/trigger_scint/TRIGGER_OPTIONS.md` §8 and `slot1_feasibility/LIQUID_CELLS.md`.
   - Run Geant4 for the energy that a lepton loses before the scintillator (Micromegas stack, SiPM wall, edges).
     Above about 40 pe/MeV this tail sets the resolution, and the toy only assumes it.
3. **Keep the helium TPC in a solenoid as the answer to "what next" in the slot-2 proposal.** It needs a design
   study, not a decision now.
4. **Open ideas, not decided:** the two-photon measurement with the n_TOF calorimeter as it is (6.2), a boron target
   in slot 2 (6.3), a short note on the inverse-kinematics idea (6.1), a talk with the LNL clover group (5.7), and
   the question to INFN about idle crystals (5.4.1) if the plastic or liquid route falls short.

---

## 8. Limits of this study

- The toy has internal pairs only. External conversions, cosmic rays, thresholds and pattern recognition are absent.
  The toy disagrees with Geant4 by a factor 2 for the slot-2 design and by more for the as-built rows.
- The crystal rows assume an energy response that we did not find measured for electrons of 5 to 12 MeV.
- The costs are rough estimates without quotes.
- The availability of every item on loan is unknown and marked (ask). The equipment survey used public sources only.
- The four literature reports were written by search agents. Each number in them has a reference, and what could not
  be opened is listed at the end of each report. We did not re-read the papers ourselves.

---

## 9. Files

| path | what |
|---|---|
| `FRESH_LOOK.md` | this document |
| `toy/concepts_toy.py` | the toy of section 3 → `out/concepts.csv`, `out/concept_spectra.csv` (nTof_x17 venv, about 1 min) |
| `toy/estimates.py` | the hand estimates of sections 1, 5 and 6 → `out/est_*.csv` |
| `toy/make_figures.py` | the figures → `figures/` |
| `toy/wall_trigger.py` | the wall-only trigger: threshold, efficiency, randoms (section 5.1.1) → `out/wall_trigger.csv`, `figures/wall_trigger.png` |
| `toy/calo_scan.py` | pair mass resolution against the energy response (Table 7) → `out/calo_scan.csv` |
| `research/01_x17_experiments.md` | how every other group measures X17 in nuclear transitions |
| `research/02_detector_technologies.md` | detector technologies for 3 to 15 MeV pairs |
| `research/03_reactions_and_methods.md` | other reactions, channels and methods |
| `research/04_existing_equipment.md` | calorimeters, magnets, trackers and sites in our institutes' reach |
