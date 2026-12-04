# 01. How other groups measure X17 in nuclear transitions: a detector survey

Date: 2026-12-04. Literature search for the "fresh look" at the LNL measurement.

## 0. Scope, method and how to read this document

This document surveys how each group measures, or plans to measure, the X17 in nuclear transitions. It covers the
detector design and not the physics motivation.

We read the primary sources directly. For arXiv papers and open-access proceedings we downloaded the PDF and read the
text. For 2026 status we read the slides of two meetings. The first meeting is the ECT* workshop "The X17 particle,
status and new ideas" (Trento, 23-27 March 2026, https://indico.ectstar.eu/event/260). The second meeting is the X17
session of WPCF 2026 (Budapest, 18-22 May 2026, https://indico.cern.ch/event/1679596). Slides are not peer reviewed,
so every number taken from slides is marked "(slides)".

Three conventions are used throughout.

- A statement followed by a reference key, for example [MEG25], was read in that source.
- A statement that starts with "**Inference:**" is our own reading and is not stated by the authors.
- "Not found" means that we looked in the sources listed for that experiment and the number is not there. It does not
  mean that the number does not exist.

Sources that we could not open are listed in section 14.3. The most important ones are the Elsevier papers
[Sas26], [Cor23], [Ali25], [Gus25] and the Ferrara PhD thesis of B. Góngora-Servín.

## 1. Summary table

Table 1 lists the experiments that use a nuclear transition, with the main detector parameters. The detailed numbers
and their references are in sections 2 to 11. "MC" means that the number comes from a simulation by the authors.

| Experiment | Reaction, beam | Target | Detector | B field | Pair acceptance | Opening-angle resolution | Energy-sum resolution | Cosmic handling | Status, late 2026 |
|---|---|---|---|---|---|---|---|---|---|
| ATOMKI 5-arm (2016) | 7Li(p,e+e-)8Be, 0.44-1.10 MeV, 1 µA | Li2O 0.3-0.7 mg/cm², on 10 µm Al strip | 5 telescopes in a plane at 90°: MWPC + 1 mm ΔE + 7 cm E plastic | none | about 2.5 % of IPC pairs (MC by [Ben26]) | about 7° FWHM (MC) | not found | none in hardware, beam-off subtraction | anomaly claimed, > 5σ |
| ATOMKI 6-arm DSSD (2019-2022) | 3H(p,e+e-)4He, 11B(p,e+e-)12C, 7Li | 3H in Ti on Mo; 11B 2 mg/cm² on 5 µm Ta | 6 telescopes: DSSD 50×50 mm² + 8 cm plastic | none | not found | not found | not found | beam-off subtraction | anomalies claimed in 4He and 12C |
| ATOMKI two-arm (GDR) | 7Li(p,e+e-)8Be, 4.0 MeV | 7Li2O 1 mg/cm² on 10 µm Ta | 2 telescopes at 110°, below the horizontal | none | not found | not found | about 14 % | arms at -35° and -145°, plus subtraction | anomaly claimed, > 10σ |
| ATOMKI "COPE" (2025-2026) | 7Li(p,e+e-)8Be, 0.45 and 1.04-1.10 MeV, 1 µA | LiF 30 µg/cm² on Al | 6 telescopes, two DSSD layers each (inner at 5.5 cm) + plastic | none | 40°-180° covered, value not found | not found | not found | simulated, subtraction | "confirmed with 10× statistics" (slides only) |
| MEG II (PSI) | 7Li(p,e+e-)8Be, 1.08 MeV, 8-11 µA, 25 % H2+ | LiPON 7 µm on 25 µm Cu | drift chamber + timing counters | 0.15 × 1.27 T solenoid | about 0.4 % (trigger × selection, MC) | 5.6° (MC) | 0.58 MeV (MC) | spectrometer is insensitive | no signal, R(18.1) < 1.2×10⁻⁵; new run prepared |
| Hanoi VNU | 7Li(p,e+e-)8Be, 0.44, 0.80, 1.225 MeV, 1-1.5 µA | LiF 30 µg/cm² on 10 µm Al; Li2O 0.3-0.44 mg/cm² on 1 µm Ni | 2 telescopes at 140°: DSSD + 8 cm plastic, in air | none | single peak near 140°, value not found | not found | 5.2 % FWHM at 17.6 MeV (one arm) | arms at -20° and -160°, plus subtraction | > 4σ excess at 1.225 MeV only |
| Montreal | 7Li(p,e+e-)8Be, 0.4-1.0 MeV, 2 µA | 7LiF on thin Al foil at 45° | cylindrical MWPC + 16 scintillator bars (DAPHNE) | none | 89-95 % of 4π solid angle | about 2° FWHM (design) | 7 %/√E(MeV) per particle | not stated | commissioning, no result |
| CTU Prague | 7Li(p,e+e-)8Be, 0.44 and 1.03 MeV | thin Li-containing disc | Timepix3 in vacuum + MWPC + 6 small TPCs | toroidal, permanent magnets | six sectors, value not found | design goal < 0.5° | σ < 1 % per particle (ideal MC) | not stated | under construction |
| New JEDI (IJCLab, GANIL) | 7Li(p,e+e-)8Be, about 300 nA | LiF 300 µg/cm² on 30 µg/cm² C | DSSD + plastics | none | 18 % coincidence efficiency (MC) | not found | 4 % at 5 MeV (MC input) | plastics as veto | 2022 data in analysis, no result |
| Melbourne TPC | 7Li(p,e+e-)8Be, 1.05 MeV, 2 µA | Li2O 2×10¹⁹ Li/cm² | low-mass He/CO2 TPC with Micromegas | 0.25 T solenoid | 17 % (MC) | not quoted | mass σ = 0.1 MeV (MC) | cosmic muons do not trigger | proposal (2023), no update found |
| LNL AN2000 | 7Li(p,e+e-)8Be, 0.44 and 1.03 MeV, 0.5-0.8 µA | LiF 30-950 µg/cm² | 4 clovers of plastic ΔE-ΔE-E telescopes, in vacuum | none | not found | 2.5° (MC) | Γ = 0.88 MeV at 17.6 MeV | 3-layer coincidence, muon simulation | 790 h taken, 8Be analysis ongoing |
| n_TOF | 3He(n,e+e-)4He, pulsed neutrons | 3He gas at 360-480 bar | 4 MPGD µTPC planes + scintillator walls | 500 G coil (planned) | large, value not found | not found | momentum about 20 % (MC) | not stated | first data planned for late 2026 |
| Notre Dame | 7Li(p,γ)8Be, tandem | not found | prototype active-target TPC | 0.16 T solenoid | not found | not found | not found | not found | data taken about 2021, no publication found |
| Fudan | 7Li(p,e+e-)8Be, new tandem 25 µA | not found | DSSD 64×64 + TPC + calorimeter | not found | "large coverage" | goal about 2° | not found | not found | plan only |

PADME is not in Table 1 because PADME does not use a nuclear transition. PADME is described in section 10.

## 2. ATOMKI (Debrecen)

### 2.1 The original five-arm and six-arm MWPC spectrometer

The first ATOMKI spectrometer is described in [Gul16]. It is a set of ΔE-E plastic scintillator telescopes placed in
the plane perpendicular to the beam, with a multiwire proportional chamber (MWPC) in front of each telescope.

| Quantity | Value | Source |
|---|---|---|
| Reaction and beam | 7Li(p,e+e-)8Be, Ep = 0.441 and 1.03-1.10 MeV, 1.0 µA | [Kra16] as quoted in [Ben26] sec. V E |
| Target | Li2O ("LiO2" in the papers), 700 µg/cm² in the 2016 measurement. Typical target 0.3 mg/cm² | [Ben26] sec. V E, [Gul16] sec. 6.1 |
| Target support | evaporated on Al strips 10 µm thick, 5 mm wide, stretched between two 3 mm Plexiglas rods at 25 mm from the beam | [Gul16] sec. 6.1 |
| Beam pipe | carbon-fibre tube, radius 3.5 cm, wall 0.8 mm, length 24 cm | [Gul16] sec. 6.1 |
| Position detector | MWPC, Ar(80 %)+CO2(20 %) at 1 atm, 2 mm anode pitch, delay-line readout, efficiency about 80 % | [Gul16] sec. 5 |
| ΔE scintillator | 52×52×1 mm³ in [Gul16], 38×45×1 mm³ in [Kra16] as quoted by [Ben26] | [Gul16], [Ben26] sec. II A |
| E scintillator | 80×60×70 mm³ ([Gul16]) or 78×60×70 mm³ ([Ben26] from [Kra16]) | same |
| Arrangement | first 6 telescopes every 60°. Then 5 telescopes at 0°, 60°, 120°, 180°, 270° | [Gul16] sec. 6.4, [Ben26] sec. II A |
| Magnetic field | none | [Gul16] |
| Angular resolution | 2° FWHM from the MWPC position alone. About 7° FWHM in the simulation when multiple scattering in the target holder, the carbon-fibre wall and the MWPC windows is included. The spectra use 10° bins | [Gul16] sec. 5 and 6.4 |
| Pair acceptance | about 2.5 % of IPC events at 18.15 MeV give a two-MWPC coincidence in the simulation of the five-arm setup by [Ben26] | [Ben26] sec. V D |
| Energy-sum resolution | not found | |
| Running time | about 300 hours | [Ben26] abstract |
| γ monitor | Ge clover with BGO shield at 25 cm, behind the Faraday cup | [Gul16] sec. 4 |

The authors explain two design changes in [Gul16]. First, the original 0.5 mm Al target holders caused shadowing and
external pair creation (EPC), so the authors replaced the holders by thin Al strips on Plexiglas rods. Second, the
six-fold symmetric arrangement gave an acceptance with three sharp peaks at 60°, 120° and 180°. At the minima of this
acceptance curve the edge effects of the detectors dominated. For this reason the authors broke the symmetry and used
five telescopes ([Gul16] sec. 6.4).

The spectrometer has no cosmic-ray veto. The authors measure the cosmic background with the beam off, before and after
each experiment, with the same gates and thresholds. They subtract the beam-off angular correlation with a weight.
The weight is found by comparing the beam-on and beam-off energy-sum spectra above 20 MeV, where only cosmic events
remain ([Gul16] sec. 6.5).

The acceptance as a function of the opening angle is obtained from the data by event mixing. Uncorrelated pairs are
built from two consecutive single-telescope events ([Gul16] sec. 6.4).

### 2.2 The DSSD upgrade (six arms)

In the upgraded spectrometer each MWPC is replaced by a double-sided silicon strip detector (DSSD). The DSSD is
50×50 mm², 500 µm thick, with 3 mm strips. The plastic scintillator is 82×86×80 mm³. The carbon-fibre tube has a
1 mm wall ([Kra21], [Ben26] sec. II B). The six telescopes are at 60° intervals. No ΔE scintillator remains.

| Measurement | Beam | Target | Time | Source |
|---|---|---|---|---|
| 3H(p,e+e-)4He | 510, 610 and 900 keV, 1.0 µA | 3H absorbed in a 4.2 mg/cm² Ti layer on a 0.4 mm Mo disc, 2.7×10²⁰ 3H atoms/cm², cooled to liquid-nitrogen temperature. The beam stops in the target | about 100 h per energy | [Kra21] |
| 7Li(p,e+e-)8Be, direct capture | 0.45, 0.65, 0.80, 1.10 MeV, 5 µA | LiF or Li2O on Al strips, 30 µg/cm² on resonance and 300 µg/cm² off resonance | about 50 h per energy | [Sas22] |
| 11B(p,e+e-)12C | 1.50-2.50 MeV, 2 µA | 11B 2 mg/cm² on 5 µm Ta | about 50 h per energy | [Kra22] |

Three technical points come from these papers.

1. In the 4He measurement the thick target and its backing screened the detectors. The target was therefore shifted off
   the centre of the spectrometer ([Kra21] says 20 mm upstream, [Ben26] says 25 mm downstream). The authors of [Kra21]
   state that the most significant background was EPC from the target, its backing and the holder.
2. In the 12C measurement the Plexiglas rods were replaced by Al rods to cool the target better. The authors state
   that the data then suffered from a larger γ-induced background from the Al ([Kra22]). EPC in the Ta backing had to
   be included in the simulation to describe the data below 120°.
3. The count rates were about 150 Hz in the scintillators and 25 Hz in the DSSDs. The coincidence window was about
   10 ns, so random coincidences were negligible ([Kra22]).

### 2.3 The two-arm spectrometer for the giant dipole resonance of 8Be

The ATOMKI group then built a two-arm spectrometer, following the Hanoi design (section 4). The measurement is the
decay of the giant dipole resonance (GDR) of 8Be at Ep = 4.0 MeV ([Kra23], also in [Kra24] sec. 3).

| Quantity | Value | Source |
|---|---|---|
| Target | 7Li2O 1 mg/cm² on 10 µm Ta, proton energy loss about 100 keV | [Kra23] |
| Detectors | 2 telescopes at 110° to each other. DSSD 49.5×49.5 mm² with 16×16 strips of 3.01 mm pitch. EJ200 82×86×80 mm³ with a trapezoidal front | [Kra24] sec. 3.1 |
| Beam pipe | carbon-fibre tube of 48 mm diameter, so that the telescopes can be closer | [Kra24] sec. 3.1 |
| Orientation | azimuth -35° and -145° from the horizontal, so that a vertical cosmic ray rarely crosses both arms | [Kra23] |
| Energy resolution | about 14 % for the ground-state transition. The second arm was worse because its PMT gain was unstable | [Kra23] |
| Result | excess between 70° and 160°, mX = 16.94 ± 0.47 (stat) MeV, significance > 10σ | [Kra23] |

The authors name one hardware risk. The GDR decays mainly by neutron emission, and the neutrons can damage the DSSDs
([Kra24] sec. 3.1).

### 2.4 The newest spectrometer ("COPE") and the 2025-2026 claims

The newest spectrometer keeps six arms and adds a second, inner ring of DSSDs ([Sas25]). The NIM paper [Sas26]
describes the same spectrometer under the name COPE (COmpact Positron Electron spectrometer). We could not open
[Sas26], so the numbers below are from [Sas25].

| Quantity | Value | Source |
|---|---|---|
| Outer DSSD ring | 6 units, 50×50 mm², 500 µm, 32×32 strips | [Sas25] sec. 2 |
| Inner DSSD ring | 6 units, 25×25 mm², 300 µm, 24×24 strips, at 5.5 cm from the target | [Sas25] sec. 2 |
| Calorimeter | EJ-200, 8.6×8.2×8 cm³, PMT readout | [Sas25] sec. 2 |
| Beam pipe | carbon-fibre tube, 5 cm diameter, 1 mm wall | [Sas25] sec. 3 |
| Test run | Ep = 450 keV, 1 µA, LiF 30 µg/cm² on Al backing, 55 h | [Sas25] sec. 3 |
| Rates | plastics 50-200 Hz, small DSSD 200 Hz, large DSSD 500 Hz, DAQ 20 Hz (two-fold coincidences plus singles scaled by 1/32) | [Sas25] sec. 3 |
| Angular range | 40° to 180°, energy sum 6-18 MeV | [Sas25] sec. 5 |
| Angular, energy and mass resolution | not found | |

The acceptance is again taken from event mixing. The authors attribute the small differences between the measured and
the simulated acceptance to edge effects in the DSSDs and to the movement of the beam spot ([Sas25] sec. 4).

The 2026 slides of A. Krasznahorkay ([Kra26a], [Kra26b]) make four new claims. None of them is in a paper that we
could find on arXiv up to 4 December 2026.

1. The 8Be anomaly at the 18.15 MeV transition is "confirmed with 10 times better statistics", with
   m = 16.5 ± 0.20 (stat) ± 0.3 (syst) MeV (slides). The slides describe the shape as changing "from bump to
   saw-tooth".
2. The two DSSD layers are used to reconstruct the decay vertex. The slides give a laboratory decay length of
   2.9 ± 1.0 mm and a lifetime of 26 ± 9 ps, marked preliminary (slides, [Kra26a]). The May slides give the same
   decay length as an upper limit, < 3 mm and τ < 27 ps ([Kra26b]).
3. A γγ coincidence measurement with 3"×3" LaBr3 detectors (FWHM < 0.5 % at 18 MeV on the slide) gives a preliminary
   two-photon branching ratio of 1.5×10⁻⁵, after a 0.6 ns time window is used to remove scattered γ rays (slides).
4. The group plans a spectrometer with a larger angular coverage, with longer DSSDs along the beam axis and more
   scintillators, to measure the angular distribution of the X17 (slides, [Kra26a]).

We found no ATOMKI publication on 12C or on the GDR after [Kra22] and [Kra24].

## 3. MEG II (PSI)

MEG II is the only published measurement with a magnetic spectrometer. The numbers are from [MEG25] unless marked.

| Quantity | Value | Source |
|---|---|---|
| Accelerator | 1 MV Cockcroft-Walton, also used for the LXe calorimeter calibration | [MEG25] sec. 2.1 |
| Beam | Eb = 1080 keV, 8-11 µA, 75 % H+ and 25 % H2+ at the same kinetic energy | [MEG25] sec. 2.1-2.2 |
| Beam spot | Gaussian, transverse σ = 3 mm | [MEG25] sec. 2.2 |
| Target | LiPON (lithium phosphorus oxynitride), 7 µm average thickness, sputtered on 25 µm Cu, on a Cu holder for heat removal. The 2026 slides say 2 µm LiPON for the same run | [MEG25] sec. 2.2, [Ben26s] |
| Target region | carbon-fibre cylinder, 400 µm wall, 98 mm diameter, 226 mm long (dimensions from slides). Target slanted at 45° (slides) | [MEG25], [Ben26s] |
| Material before the tracker | 12 to 16 cm of air between the target chamber and the drift chamber | [MEG25] sec. 2.2 |
| Tracker | cylindrical drift chamber (CDCH), single volume, 1728 cells, He:iC4H10 (gas from slides) | [MEG25] sec. 2.1, [Ben26s] |
| Timing | two arrays of 256 scintillator tiles with SiPMs (pTC), 35 ps resolution (slides) | [MEG25], [Ben26s] |
| Magnetic field | COBRA gradient solenoid at 15 % of 1.27 T, about 0.2 T at the centre | [MEG25] sec. 2.2, [Ben26s] |
| Trigger | at least one pTC tile AND a minimum number of CDCH hits on both wire ends (18 hits above 60 mV on slides) | [MEG25] sec. 2.2, [Ben26s] |
| Trigger rate | about 35 Hz at 10 µA | [MEG25] sec. 2.2 |
| Data | 75 M triggers in four weeks, February 2023. One target for the four weeks | [MEG25] sec. 2.2, [Ben26s] |
| Efficiency for X17 (16.9 MeV) | trigger 16 %, pair selection 2.5 % of triggered events | [MEG25] Table 2 |
| Acceptance versus X17 polar angle | the axis of Fig. 2 of the paper ends at 0.5 %. The 2026 slides say "1 % efficiency in planes between 40° and 140°". The two numbers are not reconciled in the sources | [MEG25] Fig. 2, [Ben26s] |
| Opening-angle resolution | 5.6 ± 0.2° (signal MC) | [MEG25] Table 2 |
| Energy-sum resolution | 0.58 ± 0.02 MeV (signal MC), 0.69 MeV for IPC | [MEG25] Table 2 |
| Invariant-mass resolution | not quoted | |
| γ monitors | 4×4 BGO matrix (4 % resolution), a 3" LaBr3 and the LXe calorimeter | [MEG25] sec. 2.2 |
| Result | no signal. R(18.1) < 1.2×10⁻⁵ and R(17.6) < 1.8×10⁻⁶ at 90 % C.L. for 16.5-17.1 MeV. The ATOMKI hypothesis has a p-value of 6.2 % (1.5σ) | [MEG25] sec. 5 |

**Inference:** the product of the trigger efficiency and the pair selection efficiency is about 0.4 % for the signal.
The paper gives the two factors and not the product.

The analysis is a blind, binned 2D likelihood fit in (Esum, Θee). The signal box is 16-20 MeV and 115°-160°. The
templates are IPC (Zhang-Miller model), EPC, fake pairs and signal ([MEG25] sec. 3.4-3.5).

The authors name the following limiting factors.

1. The H2+ ions excite the 440 keV resonance. Only 21.6 ± 2.5 % of the IPC transitions to the ground state came from
   the 18.1 MeV state, which is the state where ATOMKI saw the anomaly ([MEG25] sec. 5). The paper concludes that
   "improved sensitivity ... can be achieved with higher statistics to be collected at the 1030 keV resonance".
2. The protons lose about 40 keV/µm in the target. The data therefore contain three proton-energy regions, and each
   region needs its own IPC template ([MEG25] sec. 2.2).
3. EPC is 60 % of all reconstructed pairs over the full range (slides, [Ben26s]). EPC is about two orders of magnitude
   below IPC in the signal region because EPC pairs have opening angles below 70°. The massive target support is the
   source, and the 2022 engineering run showed that less heat-removal material is sufficient (slides).
4. Fake pairs are two pieces of one track reconstructed with opposite charge. Fake pairs appear above 150°, close to
   the signal region, and a dedicated selection is needed to remove them ([MEG25] sec. 3.3).
5. The statistics of the simulated templates is limited, and the fit includes this with Beeston-Barlow terms
   ([MEG25] sec. 3.5).
6. A LiF target could not be used for the search. The pairs from the 6.05 MeV line of fluorine overcrowd the trigger
   (slides, [Ben26s]).

A. Krasznahorkay criticises the MEG II setup in [Kra24] sec. 2.3 on the same points, which are the H2+ fraction, the
thick target and the massive target frame.

The second run is prepared with a pure H+ beam (the H2+ is now separated with dipoles and a collimator), a thinner and
uniform 1.2 µm LiPON target (80 keV energy loss), a lighter target support and Ep = 1000 keV (slides, [Ben26s]). In
February 2026 the plan was about 48 days of data in March to May 2026 if the accelerator reached its maximum voltage,
and more data in the first half of 2027 (slides, [MEGLiv26]). In March 2026 the group was "working to reach a stable
accelerator configuration" (slides, [Ben26s]). On 9 June 2026 the group was "preparing for a new DAQ campaign with
improved beam and thinner target" (slides, [Gal26]). We found no statement that the second X17 run has taken place,
and no new result, up to 4 December 2026.

## 4. Hanoi VNU (Tran The Anh et al.)

The Hanoi spectrometer was built together with ATOMKI and uses the same detector types ([Anh24]).

| Quantity | Value | Source |
|---|---|---|
| Beam | Ep = 441 keV, 800 keV and 1225 keV, 1 to 1.5 µA | [Anh24] |
| Targets | LiF about 30 µg/cm² on 10 µm Al for 441 keV. Li2O about 0.3 mg/cm² on 1 µm Ni for higher energies. The measured resonance width gives an effective 0.44 mg/cm² (150 keV) | [Anh24] |
| Detectors | 2 telescopes at 140° to each other. DSSD (Micron W1(DS)-500) and EJ200 82×82×80 mm³ with shaped light guides and PMT. Operated in air | [Anh24] sec. 2.1 |
| Beam pipe | carbon-fibre tube reduced from 70 mm (ATOMKI) to 48 mm diameter | [Anh24] sec. 2.1 |
| Orientation | azimuth -20° and -160° from the horizontal | [Anh24] sec. 2.1 |
| DSSD threshold and efficiency | 50 keV, efficiency > 97 % | [Anh24] |
| Energy-sum resolution | 5.2 % FWHM at 17.6 MeV, measured with both particles in one telescope | [Anh24] |
| Opening-angle resolution | not found | |
| Acceptance | one maximum near 140°, from event mixing and Geant4. Absolute value not found | [Anh24] Fig. 8 |
| γ monitor | 3"×3" NaI(Tl) at 25 cm, 90° | [Anh24] |
| Running time | not found | |
| Result | no anomaly at 441 keV and at 800 keV. Excess near 135° at 1225 keV, > 4σ, mX = 16.66 ± 0.47 (stat) ± 0.35 (syst) MeV, B(X)/B(γ) = 1.1×10⁻⁵ | [Anh24] |

The authors give two reasons for the two-arm design. The acceptance has a single maximum, so the acceptance can be
simulated and calibrated "more robustly". The sensitivity to cosmic rays is lower because a vertical cosmic ray rarely
crosses both arms ([Anh24] sec. 2.1). The cosmic background is still measured with the beam off and subtracted.

The authors report three problems. LiF could not be used at 1 MeV because the pairs from the 6.05 MeV E0 transition of
16O, from 19F(p,α)16O, would overload the electronics. The target was "burned out (punctured) many times" during the
800 keV run. The systematic uncertainty on the mass is dominated by the beam-spot position (±0.35 MeV), and the EPC in
the DSSDs was still "being evaluated" ([Anh24]).

The authors of [Ben26] call the Hanoi result "ambiguous" because the apparatus can be exposed to cosmic rays and no
cosmic simulation of the Hanoi geometry exists ([Ben26] sec. VI A). The 2026 ATOMKI slides show a slide titled "New
results from Hanoi", but the slide is a figure and we could not read any number from it ([Kra26b]).

## 5. Montreal X17 project (Azuelos et al.)

The Montreal experiment reuses the cylindrical MWPC and the scintillator bars of the DAPHNE detector ([Azu22],
[Dor26]).

| Quantity | Value | Source |
|---|---|---|
| Accelerator | Université de Montréal 6 MV tandem, 2 µA (possibly up to 10-20 µA), energy resolution about 2 keV for 0.4-1.0 MeV | [Azu22], [Dor26] |
| Target | 7LiF evaporated on a thin Al foil, inclined at 45°, held by a water-cooled rod | [Azu22] |
| Beam pipe | carbon fibre, 0.8 mm wall | [Azu22] |
| Tracker | one cylindrical MWPC, inner radius 6 cm, length 36 cm, Ar(74 %)+CO2(26 %), 192 anode wires at 2 mm, cathode strips of 4 mm at 45°, walls of 1 mm Rohacell | [Azu22] |
| Calorimeter | 16 scintillator bars (NE102A), 1.4 m long, at 16 cm inner radius, read at both ends | [Azu22], [Dor26] |
| ΔE layer (new in 2026) | 1 mm scintillators read by SiPMs, used for the first-level trigger | [Dor26] |
| Magnetic field | none | [Azu22] |
| Solid angle | 95 % of 4π in 2022, 89 % on the 2026 slides | [Azu22], [Dor26] |
| Angular resolution | about 2° FWHM for a 2 mm beam spot | [Azu22] |
| Energy resolution | 7 %/√E(MeV) per particle (estimated), and about 5 cm FWHM position along the bar | [Azu22] |
| Material | longest e+e- path in air about 33 cm, energy loss about 80 keV | [Dor26] |
| Trigger | first level (ΔE) AND 2 scintillator bars AND 2 MWPC hits, with a threshold on the summed energy | [Azu22], [Dor26] |
| Selection (planned) | asymmetry y < 0.45 and invariant mass > 12 MeV | [Azu22] |
| Expected rates | X17 about 9 per hour at 2 µA if ATOMKI is right, IPC about 15 per hour near 140° | [Azu22] |
| Cosmic rejection | not stated. The 2026 slides show cosmic events used for a comparison with the simulation | [Dor26] |

The authors state that the large solid angle gives an acceptance that depends smoothly on the opening angle, and that
this is an improvement over the six isolated ATOMKI telescopes ([Azu22] sec. 3). The background near 140° depends
strongly on the E1/M1 ratio and must be fitted in a control region ([Azu22]).

In 2022 the group expected beam tests in autumn 2022 and data in early 2023 ([Azu22]). In March 2026 the slides say
that all elements are in place, the 16 scintillators are calibrated, the MWPC readout is complete and the DAQ is ready.
The schedule on the slides is commissioning and beam tests until June 2026 and 8Be data from August to November 2026,
with a blind analysis and a calibration with the 16O E0 pairs from 19F(p,α) at Ep = 843 keV ([Dor26]). We found no
result and no later status up to 4 December 2026.

## 6. CTU / IEAP Prague (Cortez, Natal da Luz, Sýkora et al.)

The Prague spectrometer is the most unusual design in this survey. It has three detector layers in six sectors around
the beam pipe ([Vav26], [Vav25]).

| Layer | Technology | Role | Source |
|---|---|---|---|
| 1 | six Timepix3 pixel detectors inside the vacuum tube, parallel to the beam, on the sides of a hexagon | vertex and opening angle | [Vav26] sec. 2.1 |
| 2 | multiwire proportional chambers outside the tube, 500 µm precision | second point on each track, start of the TPC track | [Vav26] |
| 3 | six small "orthogonal-field" TPCs (OFTPC), Ar/CO2 70/30 at 1 atm, drift field about 400 V/cm, triple-GEM readout, 128 pads per sector, SAMPA/SRS electronics | energy of each particle from the track curvature | [Vav26] sec. 2.2, [Vav25] |

The magnetic field is toroidal. It is made by strong permanent magnets placed between the six sectors, so the magnetic
field is perpendicular to the drift field. The authors chose permanent magnets because of cost and because a small
experiment "justifies neither the additional complexity nor the space" of an electromagnet for the 0.3 T that is
needed ([Vav26] sec. 2.2). The field bends the positrons towards the readout plane and the electrons away from the
readout plane, so the curvature is measured in the drift (time) direction and a coarse pad plane is sufficient.

| Quantity | Value | Source |
|---|---|---|
| Beam | Van de Graaff at IEAP, Ep = 441 keV or 1.03 MeV. Current not found | [Vav26] sec. 2.1 |
| Target | "thin disk-like target containing lithium". Earlier tests used LiF on 10 µm Al | [Vav26], Prague web page (2021) |
| Energy resolution | Gaussian σ < 1 % and FWHM about 1.8 % per particle for 3-13 MeV. This is an idealised simulation without GEM gain fluctuations, without noise, without multiple scattering of the primary in the gas, and with the exact field map and entry direction | [Vav26] sec. 4-5 |
| Opening-angle resolution | taken from the Timepix3 measurement [Ali25], which we could not open. The design goal on the 2021 project page is below 0.5° | [Vav26], Prague web page (2021) |
| Acceptance | per-sector entrance window of |φ| ≤ 16.3° and |θ| ≤ 17.1° in the simulation. Pair acceptance not found | [Vav25] |
| Status | detector parts "to be mounted" at the accelerator. The 2026 paper is a simulation and reconstruction paper | [Vav26] Fig. 4 |

The authors list what still limits the design. The real field map may differ from the computed map. The entry
direction is known only with the Timepix3 and MWPC precision. Multiple scattering of the primary in Ar/CO2 is not yet
simulated and "can degrade the reconstructed energy across the whole range" ([Vav26] sec. 5).

The hexagonal mounting frame was "originally designed by the ATOMKI group" ([Vav26] Fig. 4). H. Natal da Luz and
R. Sýkora are also on the Montreal author list ([Azu22], [Dor26]).

## 7. New JEDI (GANIL, IJCLab and partners)

New JEDI uses DSSDs for the energy loss and the angle, and plastic scintillators for the residual energy and as a veto
of external background ([Kra24] sec. 2.7, [Bas26]). The design is close to the ATOMKI DSSD spectrometer.

| Quantity | Value | Source |
|---|---|---|
| First 8Be run | May to July 2022 at the ANDROMEDE facility (IJCLab) | [Bas26] (slides) |
| Target | LiF 300 µg/cm² on a 30 µg/cm² C backing, made at INFN-LNS | [Bas26] (slides) |
| Beam current | 300 nA on one slide of the run. Simulation assumes 1 µA and a 4 mm beam spot | [Bas26] (slides) |
| Electronics | NUMEXO2 digitizers. Synchronisation within 10 ns in a board and 30 ns between boards | [Bas26] (slides), [Kra24] |
| Simulated performance (GEANT3) | DSSD position resolution 2 mm, scintillator resolution 4 % at 5 MeV, coincidence efficiency 18 % for X17 pairs, about 500 bosons per week expected if the X17 exists | [Bas26] (slides) |
| Clean data set | "about 20 days of very clean data" after time alignment and dead-time correction | [Bas26] (slides) |
| Magnetic field | none | |
| Opening-angle, mass resolution | not found | |

No physics result exists. The work programme on the March 2026 slides still lists the final time windows, the
calibration, the completion of the Geant4 simulation with the 8Be decay, the 19F(p,α)16O contribution and the "target
structure modifications observed online" ([Bas26]).

The slides name several concerns. Multiple scattering in the silicon and backscattered electrons can give a wrong
correlation angle. The simulation and the 207Bi source data differ in ways that the group links to annihilation and
Compton scattering. One slide concludes "we should consider having an anti-Compton shielding" ([Bas26]).

The same collaboration has taken data on 8Be at iThemba LABS in 2023 (angular distribution and γγ, analysis ongoing),
has a 10-day commissioning run scheduled at the NPI Řež tandetron, and plans a first SPIRAL2 experiment on the 3He
system with a CD2 target ([Bas26], [Kra24] sec. 2.7).

## 8. University of Melbourne / ANU TPC (Sevior et al.)

The Melbourne proposal is a low-mass TPC in a solenoid, built around the 5 MV Pelletron ([Sev23]). All performance
numbers are from the authors' Geant4 and Garfield simulation.

| Quantity | Value | Source |
|---|---|---|
| Beam | Ep = 1.05 MeV, 2 µA. Later 4.5 MeV with a ten times thicker target | [Sev23] sec. 5 |
| Target | Li2O, 2×10¹⁹ Li atoms/cm², 40 keV energy loss | [Sev23] sec. 5 |
| Vacuum wall | 50 µm aluminised Mylar glued on four 2 mm posts of an 11 mm radius cylinder. A prototype was built and held vacuum | [Sev23] sec. 3 |
| Gas | He/CO2 90/10 in the active volume, pure CO2 in a buffer volume around the beam pipe | [Sev23] sec. 3 |
| TPC | instrumented to 17 cm radius, drift along the beam and field axis, Micromegas with X-Y strips (about 100 µm), VMM/SRS readout, about 130 space points per track | [Sev23] sec. 3 |
| Magnet | electromagnetic solenoid with iron yoke, 40 cm inner diameter, up to 0.4 T, simulated at 0.25 T | [Sev23] sec. 3 |
| Trigger | 8 scintillators inside the magnet, coincidence of two, 1 MeV energy loss in each | [Sev23] sec. 3-4 |
| Acceptance | 17 % for X17 pairs at 0.25 T after reconstruction | [Sev23] sec. 3 |
| Invariant-mass resolution | σ = 0.1 MeV | [Sev23] sec. 3 |
| Opening-angle resolution | not quoted separately | |
| EPC | reduced to < 0.1 % of IPC by requiring a common vertex on the target | [Sev23] sec. 4 |
| Cosmic rays | a muon with the momentum of an X17 electron (about 10 MeV/c) has 0.47 MeV kinetic energy and cannot trigger | [Sev23] sec. 4 |
| Expected yield | 17,000 X17 events in 30 days if ATOMKI is right | [Sev23] sec. 5 |

The authors state that the invariant-mass resolution is limited by multiple scattering in the vacuum wall and in the
gas ([Sev23] sec. 3). This is the reason for the helium gas and the Mylar wall.

The status is a proposal. A 2023 conference slide still lists the project as "proposal" (search result, not opened).
We found no report of construction or beam time up to 4 December 2026. A 2026 talk by L. Bignell (ANU, co-author of
[Sev23]) at MPGD 2026 is about an optical TPC for the CYGNUS dark-matter programme and does not mention X17 ([Big26]).

## 9. LNL 8Be spectrometer at AN2000 (Góngora-Servín, Marchi et al.)

The LNL spectrometer is made only of plastic scintillator read by SiPMs, and it works in vacuum ([Gon25], [Gon26]).

| Quantity | Value | Source |
|---|---|---|
| Accelerator | AN2000, 30° beam line | [Gon26] (slides) |
| Beam | Ep = 441 keV and 1.03 MeV at the centre of the target, 500-800 nA | [Gon25], [Gon26] |
| Targets | LiF from 34 to 935 µg/cm². The simulation uses 100 µg/cm² LiF on 40 µg/cm² C | [Gon25], [Gon26] |
| Telescope | ΔE front layer of 10 EJ-200 bars and ΔE back layer of 10 perpendicular bars, each bar 0.2×0.5×5.0 cm³ with an optical fibre. E block 10×5×5 cm³ | [Gon25] sec. 2 |
| Readout | SiPM arrays of 10 × (2×2 mm²) for the bars, two 6×6 mm² SiPMs for the E block. Detectors cooled, best performance at 0 °C. CAEN V1730 digitizers and a V1495 trigger | [Gon25], [Gon26] |
| Geometry | 4 "clovers" of 2×2 telescopes at 12.5-13.0 cm from the target. Positions 30°, 165°, 240°, 315° in the plane perpendicular to the beam. A third configuration had the plane at 45° to the beam | [Gon25] sec. 2-3 |
| Magnetic field | none | |
| Opening-angle resolution | 2.52 ± 0.02° from Geant4 with a 5 mm beam spot (the slide does not say σ or FWHM) | [Gon26] (slides) |
| Transition-energy resolution | Γ = 0.88 MeV at 17.6 MeV and 0.42 MeV at 6.05 MeV | [Gon26] (slides) |
| Peak-to-total | 25 % for two calorimeters, 39 % with add-back of the four calorimeters of a clover, at 18.15 MeV (Geant4) | [Gon25] sec. 4 |
| γ suppression | four orders of magnitude from the front-back-calorimeter coincidence | [Gon26] (slides) |
| EPC | detection "efficiency" for EPC pairs at 18 MeV about 0.00001 % | [Gon26] (slides) |
| Pair acceptance | not found. The simulated acceptance has no sharp drops between 120° and 160° | [Gon25] sec. 4 |
| Running time | about 790 h of beam on target in 2023-2024 | [Gon25] sec. 3 |

The cosmic background is handled in the analysis. The three-layer coincidence in exactly two telescopes rejects part
of the muons. The slides show a muon simulation, muon-muon correlations between telescopes with a time difference of
about 1 ns, and muon-electron correlations. With the add-back, the events from muons are "partially shifted to the
high-energy region" ([Gon26]). No hardware veto is described.

The selection uses an energy asymmetry |y| < 0.75 (wider than the ATOMKI 0.5) and a ΔE sum between 1.2 and 2.2 MeV to
keep straight tracks ([Gon25] sec. 4).

The published validation is the E0 transition of 16O at 6.05 MeV. Its angular correlation agrees with the Rose model
with an average discrepancy of 5 % (slides, [Gon26]). For the 8Be transitions the summary slide of May 2026 says "the
data analysis ... is ongoing". No 8Be result is public up to 4 December 2026. We could not open the Ferrara PhD
thesis of B. Góngora-Servín, which may contain more.

## 10. n_TOF, PADME and the other efforts

### 10.1 n_TOF (Gustavino, Mastinu et al.)

This is our own collaboration, so the entry is short. The reaction is 3He(n,e+e-)4He at EAR2. The March 2026 talk
describes four µRwell chambers of 380×460×30 mm³ operated as TPCs, four scintillator planes of 50×50 cm² made of 20
bars of 3×25×500 mm³, and a coil of 60×60×60 cm³ with B = 500 G for the charge sign and a momentum resolution of about
20 % ([Gus26]). The May 2026 talk describes four 40×40 cm² resistive Micromegas with a 3 cm drift gap, 1024 strips at
about 800 µm pitch and DREAM electronics, and does not mention the coil ([Men26]). The target is 3He at 358 to 480 bar
in a 0.5 mm Scalmalloy cell reinforced with carbon fibre ([Gus26], [Men26]). The expected yield in 30 days is
91,798 ± 303 IPC pairs and 2,295 ± 48 X17 pairs ([Men26]). The first measurement is planned for the second half of
2026, before the long shutdown ([Gus26]).

C. Gustavino also states that the same detector could repeat the ATOMKI proton reactions, and that the underground
Bellotti Ion Beam Facility at LNGS would be ideal but is about 100 % used by LUNA ([Gus26]). This is the only mention
of LUNA or LNGS that we found.

### 10.2 PADME (Frascati)

PADME does not use a nuclear transition. PADME produces the X17 resonantly in e+e- annihilation of a positron beam on
the electrons of a diamond target, and scans the beam energy.

| Quantity | Run III (2022) | Run IV (2025) | Source |
|---|---|---|---|
| Scan | 42 on-resonance points, 263-292 MeV, plus 6 off-resonance | 36 on-resonance, 268-295 MeV, plus 3 off-resonance and 15 no-target runs | [Rag26] (slides) |
| Positrons per point | about 0.8×10¹⁰ | about 2.2×10¹⁰ | [Rag26] |
| Detector | diamond active target, 616-crystal BGO calorimeter, scintillator tagger (ETag), Timepix beam monitor, lead-glass beam catcher | target moved 30 cm downstream, magnet degaussed to < 1 G, new Micromegas | [Rag26] |
| Tracker | none | "PadMMe" Micromegas, 70×70×10 cm³, two 50 mm drift gaps on either side of a mesh, two readout planes, σ(x,y) about 100 µm, σ(z) about 700 µm from the drift time. A second 10×10×5 cm³ Micromegas (TMM) monitors the beam | [Rag26], [PoS26] |
| Result | excess at √s ≈ 16.90 MeV, 2.5σ local, 1.77 ± 0.15σ global | analysis ongoing | [PADME25], [Rag26], [PoS26] |

The Micromegas replaces the scintillator tagger. Its purpose is to separate e+e- from γγ final states, so that the
ratio of the two cross sections can be used and the absolute flux drops out ([Koz25]). The slides note a high
occupancy in the central region from δ rays produced by the beam ([Rag26]).

The authors name the limiting factors. In Run III the number of positrons on target was affected by radiation ageing of
the lead-glass monitor. The present limit of the method is the motion of the atomic electrons in the diamond target
together with the beam energy spread of 0.25 % ([Rag26]). We found no Run IV result up to 4 December 2026. A November
2026 review states that PADME "has more data to analyze" ([Fen26]).

### 10.3 Notre Dame (prototype AT-TPC in a solenoid)

A group from Notre Dame and Michigan State University ran the prototype Active-Target TPC (pAT-TPC) at the Notre Dame
tandem to look for the X17 in 7Li(p,γ)8Be. The TPC was fitted with a 0.16 T solenoid so that the e+ and e- tracks bend.
We know this only from the excerpts of APS meeting abstracts returned by a web search (DNP 2021 talks LJ.5 and LJ.6,
HAW 2023 talk M02.7, April 2024 talk B18.7). The abstract pages themselves are truncated. A 2023 abstract speaks of a
"preliminary analysis" and of Geant4 studies of background, efficiency and resolution. We found no paper and no result.
The target, the gas and the resolutions are not found.

### 10.4 Fudan University and IMP (China)

J. Zhao presented a plan in March 2026 ([Zha26], slides). The plan has two parts. The first part is a high-statistics
p + 7Li measurement at the Fudan tandem with a "64×64 DSSD", a "Fudan TPC" and a calorimeter, with a goal of about 2°
angular resolution and a detector layout optimised for 140°. The existing NEC 2×3 MV tandem gives 100 nA at 1 MeV. A
new NEC 2×6 MV tandem (2026/2027) should give 25 µA at 1 MeV. The second part is the reaction γd → e+e-pn with the
laser-Compton photon beam SLEGS-II in Shanghai, with a result aimed for about 2028. No detector dimensions are given.

### 10.5 Not found

We searched for X17 nuclear-transition experiments at TUNL, Krakow (CCB), Dubna (with protons), CIAE, JUNA, Japanese
laboratories, CNA Seville, Demokritos and LUNA-MV. We found none. Dubna has the γγ result of Abraamyan et al. in pC,
dC and dCu collisions, which is a different process. iThemba LABS and NPI Řež appear only through New JEDI
(section 7). TRIUMF hosts DarkLight (30 MeV electrons on a 1 µm Ta foil, two dipole spectrometers with GEM trackers,
mass resolution about 120 keV, commissioning data taken, [Cli26]), which is an electron-beam search.

## 11. Benmansour et al., the cosmic-ray background in ATOMKI-like setups

The authors of [Ben26] are members of MEG II (Pisa, Pavia, Rome, PSI). They simulate cosmic muons in Geant4 models of
the five-arm and six-arm ATOMKI spectrometers. The findings that matter for a detector design are the following.

1. About 0.2 ‰ of the generated muons give a two-DSSD coincidence in the six-arm model ([Ben26] sec. IV A). The muon
   rate through the 2×2 m² generation plane is about 700 Hz.
2. A muon that crosses two scintillators deposits up to 30 MeV per arm. The energy sum of two-arm cosmic events peaks
   near 30 MeV (six arms) or 15-20 MeV (five arms), with a tail to lower energy. Most cosmic pairs have a small energy
   asymmetry, |y| < 0.5 ([Ben26] sec. IV A, V A).
3. The energy sum and the opening angle of cosmic pairs are anticorrelated. A muon through the centres of two
   scintillators has a long path and a smaller reconstructed angle. A muon that clips the edges has a short path and a
   larger angle. The ATOMKI energy window of 16-20 MeV therefore selects a narrow range of opening angles
   ([Ben26] sec. IV B).
4. In the six-arm model the 8Be window gives a cosmic peak near 140°, which vanishes for asymmetric pairs and is five
   times smaller in the 12-16 MeV sideband. The 4He window gives a second peak near 120° ([Ben26] sec. IV C-D).
5. In the five-arm model, normalised to 1 µA and 300 h, cosmic events are about 50 % of all events in the 16-20 MeV
   window and more than 60 % of the pairs between 120° and 160° ([Ben26] sec. V E-F, VI B). The IPC rate in this
   normalisation is about 4 Hz for about 1 kHz of γ rays.
6. ATOMKI normalises the beam-off sample above 25 MeV and subtracts it. A gain drift between beam-on and beam-off
   periods changes the energy scale. Because of the correlation in point 3, a gain drift can leave a residual
   structure in the angle ([Ben26] sec. VI B).
7. The authors state that "any discrete multi-arm spectrometer with azimuthal spacings of this order, lacking an
   active cosmic veto, will produce qualitatively similar structures" ([Ben26] sec. VI C).

The authors also state the limits of their argument. The 2016 excess appeared and disappeared with the beam energy,
which a purely cosmic origin does not explain. The 12C excess above 150° is not reproduced. The two-telescope GDR setup
at 110° "should suppress two-arm cosmic coincidences" and was not simulated. MEG II, PADME and the Dubna result are
"immune" to this background ([Ben26] sec. VI A).

## 12. Reviews of the status in 2026

- [Ser26] (Serao, Quaranta, Capolupo, June 2026) is mainly a theory review. Its experimental section covers ATOMKI,
  MEG II, Hanoi and NA64, and calls the situation "inconclusive". It contains no detector details and no list of
  planned experiments.
- [Fen26] (Feng, November 2026) summarises the situation in one paragraph. MEG II found a null result that disfavours
  part of the parameter space. PADME found about 2σ and has more data to analyse.
- [Kra24] (Krasznahorkay et al., September 2024) is the most complete list of experimental efforts, with one
  paragraph per group. It is written by the ATOMKI group.
- The ECT* workshop overview and the report of F. Bossi on the Frascati "X17 What if?" workshop list the active groups
  in March 2026 ([Bos26]). The nuclear-transition groups that presented are ATOMKI, MEG II, LNL, Montreal, New JEDI,
  n_TOF and Fudan.

## 13. What appears to work, what caused problems, and what is different

### 13.1 Design choices that appear to work well

1. **A thin, low-Z target region.** Every group uses a carbon-fibre beam pipe with a wall of 0.4 to 1 mm. ATOMKI moved
   from 0.5 mm Al holders to 10 µm Al strips after seeing shadowing and EPC ([Gul16]). Melbourne goes further with a
   50 µm Mylar wall ([Sev23]). LNL removes the wall by working in vacuum ([Gon25]).
2. **A coincidence of several thin layers before the calorimeter.** The LNL front-back-calorimeter coincidence
   suppresses γ rays by four orders of magnitude ([Gon26]). ATOMKI obtained the same effect with a 1 mm ΔE
   scintillator ([Gul16]).
3. **The acceptance measured from the data by event mixing.** ATOMKI, Hanoi and LNL all build uncorrelated pairs from
   single events and compare with the simulation ([Gul16], [Anh24], [Sas25], [Gon26]).
4. **A continuous, large-angle coverage instead of small telescopes.** MEG II and the Montreal design give a smooth
   acceptance in the opening angle ([MEG25], [Azu22]). The LNL clovers show no sharp drop between 120° and 160°
   ([Gon25]).
5. **A magnetic spectrometer for the energy sum and against cosmic rays.** MEG II reaches 0.58 MeV on the energy sum,
   compared with 0.9 MeV (LNL, Γ) and about 5 % FWHM (Hanoi, one arm) for plastic ([MEG25], [Gon26], [Anh24]). The
   price in MEG II is an efficiency of about 0.4 %.
6. **Blind analysis with sidebands.** MEG II and PADME both defined the signal box before unblinding, and Montreal
   plans the same ([MEG25], [PADME25], [Dor26]).
7. **The 16O E0 line at 6.05 MeV and the 17.6 MeV line at 441 keV as calibration and validation.** All plastic-based
   groups use them ([Gul16], [Anh24], [Sas25], [Gon26], [Dor26]).
8. **A trigger on hit multiplicity in the tracker.** In MEG II the requirement of 18 CDCH hits divided the background
   rate by 5 for a 10 % signal loss, and allowed a higher beam current (slides, [Ben26s]).
9. **Arms below the horizontal in a two-arm setup.** Hanoi and the ATOMKI GDR setup use this to reduce cosmic
   coincidences ([Anh24], [Kra23]). **Inference:** this is the authors' argument and is plausible, but no simulation
   or measured cosmic rate for these two geometries is published, as [Ben26] points out.

### 13.2 Design choices that caused problems

1. **Discrete small telescopes without a cosmic veto.** The acceptance has sharp structure, and cosmic muons give
   two-arm coincidences that peak near 140° in the 8Be energy window ([Gul16] sec. 6.4, [Ben26]).
2. **Cosmic subtraction from beam-off data normalised at high energy sum.** The subtraction is sensitive to gain drifts
   of the scintillator photosensors ([Ben26] sec. VI B). ATOMKI itself reports an unstable PMT gain in the GDR run
   ([Kra23]).
3. **A beam without mass analysis.** The 25 % H2+ in the MEG II beam put about 80 % of the pairs on the 17.6 MeV
   transition ([MEG25]).
4. **A thick target at the 1.03 MeV resonance.** The MEG II target mixed three proton-energy regions ([MEG25]). The
   Hanoi Li2O target was 150 keV thick and the measurement ended up at 1225 keV, off the resonance ([Anh24]).
5. **Massive target cooling structures.** The Cu support in MEG II made EPC 60 % of all pairs ([Ben26s]). Al rods in
   the ATOMKI 12C run and the Ta backings increased the EPC background ([Kra22]).
6. **LiF at 1 MeV.** The 19F(p,α)16O pairs overload the trigger or the DAQ ([Anh24], [Ben26s]). MEG II moved to LiPON
   and Hanoi to Li2O. LNL and Montreal keep LiF and use the 6.05 MeV line as a calibration.
7. **Fragile targets.** The Hanoi targets were punctured many times ([Anh24]). New JEDI saw "target structure
   modifications" online ([Bas26]).
8. **Air between the target and the tracker.** MEG II has 12-16 cm of air and Montreal up to 33 cm ([MEG25], [Dor26]).
9. **Split tracks in a magnetic spectrometer.** Fake pairs from one track reconstructed as two appear near 180° and
   needed a dedicated selection in MEG II ([MEG25]).
10. **A target displaced from the detector centre.** In the ATOMKI 4He run the displacement changes the reconstructed
    angle of cosmic pairs and moves their excess towards 120° ([Ben26] sec. IV D).
11. **Energy leakage in plastic.** The peak-to-total ratio at 18 MeV is only 25-39 % in the LNL calorimeters
    ([Gon25]). **Inference:** an energy-sum window then loses more than half of the signal or lets in the 15 MeV
    transition to the first excited state.
12. **Silicon close to the target at higher beam energy.** Neutrons from the GDR threaten the DSSDs ([Kra24]).

**Inference:** several projects that reuse or adapt existing hardware have slipped by years. Montreal expected data in
early 2023 and was still commissioning in 2026. The MEG II second run was "foreseen" for 2025 and had not started by
June 2026. The LNL data of 2023-2024 have no 8Be result two years later. A realistic schedule for a new setup should
take this into account.

### 13.3 Detector concepts that are clearly different

1. **Prague orthogonal-field TPC.** Six small TPCs sit between permanent magnets that make a toroidal field
   perpendicular to the drift field. The curvature is measured in the drift time, so few pads are needed. The angle
   comes from pixel detectors in the vacuum ([Vav26]). No electromagnet and no solenoid is needed.
2. **Melbourne low-mass TPC in a solenoid.** Helium gas, a 50 µm Mylar vacuum wall and a 0.25 T field give a simulated
   mass resolution of 0.1 MeV at 17 % acceptance ([Sev23]). This is the only design that aims at a mass peak instead
   of an angular excess.
3. **Notre Dame active-target TPC in a 0.16 T solenoid** (section 10.3). The idea is to see the pair as curved tracks
   in the TPC gas. Details are not found.
4. **LNL all-scintillator hodoscope in vacuum.** Position from crossed 2 mm scintillator bars with fibres and SiPMs,
   no gas and no silicon, no window between target and detector ([Gon25]).
5. **Vertex and decay-length measurement with two DSSD layers** (ATOMKI COPE). The inner layer at 5.5 cm is used to
   claim a decay length of about 3 mm ([Kra26a], slides only).
6. **Two-photon channel.** ATOMKI looks for X17 → γγ with LaBr3 detectors and sub-nanosecond timing ([Kra26b], slides
   only).
7. **Other production mechanisms.** PADME uses resonant e+e- annihilation with a Micromegas TPC in front of a
   calorimeter ([Rag26]). n_TOF uses neutron capture on 3He ([Gus26]). Fudan plans γd → e+e-pn ([Zha26]).

**Inference for our no-field Micromegas arms:** none of the surveyed nuclear-transition experiments combines large
gaseous tracking arms with a real track direction and no magnetic field. Montreal is the closest (one MWPC layer gives
a point, not a direction). The points of section 13.2 that apply directly to such a setup are the cosmic background
(points 1 and 2), the target and beam choices (points 3 to 7) and the plastic energy leakage (point 11).

## 14. References

### 14.1 Papers read in full or in the relevant sections

- [Gul16] J. Gulyás et al., NIM A 808, 21 (2016), arXiv:1504.00489.
- [Kra16] A.J. Krasznahorkay et al., PRL 116, 042501 (2016), arXiv:1504.01527. Not re-read here. Numbers are quoted
  through [Ben26] and [Gul16].
- [Kra21] A.J. Krasznahorkay et al., PRC 104, 044003 (2021), arXiv:2104.10075.
- [Sas22] N.J. Sas et al., arXiv:2205.07744.
- [Kra22] A.J. Krasznahorkay et al., PRC 106, L061601 (2022), arXiv:2209.10795.
- [Kra23] A.J. Krasznahorkay et al., arXiv:2308.06473.
- [Kra24] A.J. Krasznahorkay et al., Universe 10, 409 (2024), arXiv:2409.16300.
- [Sas25] N.J. Sas et al., Acta Phys. Pol. B Proc. Suppl. 18, 2-A14 (2025), DOI 10.5506/APhysPolBSupp.18.2-A14.
- [MEG25] MEG II collaboration, EPJC 85, 763 (2025), arXiv:2411.07994.
- [Anh24] Tran The Anh et al., Universe 10, 168 (2024), arXiv:2401.11676.
- [Azu22] G. Azuelos et al., J. Phys. Conf. Ser. 2391, 012008 (2022), arXiv:2211.11900.
- [Vav26] M. Vavřík et al., arXiv:2606.18821 (June 2026).
- [Sev23] M. Sevior et al., arXiv:2302.13281.
- [Gon25] B. Góngora-Servín et al., Acta Phys. Pol. B Proc. Suppl. 18, 2-A13 (2025), DOI 10.5506/APhysPolBSupp.18.2-A13.
- [PADME25] PADME collaboration, JHEP 11 (2025) 007, arXiv:2505.24797 (abstract and slides summary).
- [Koz25] V. Kozhuharov, arXiv:2510.26258.
- [Ben26] H. Benmansour et al., arXiv:2609.18383 (16 September 2026).
- [Ser26] R. Serao, A. Quaranta, A. Capolupo, arXiv:2606.20423.
- [Fen26] J.L. Feng, arXiv:2611.21719.

### 14.2 Slides and abstracts (not peer reviewed)

- [Kra26a] A.J. Krasznahorkay, ECT* 2026, https://indico.ectstar.eu/event/260/contributions/6772/
- [Kra26b] A.J. Krasznahorkay, WPCF 2026, https://indico.cern.ch/event/1679596/contributions/7079520/
- [Ben26s] H. Benmansour, ECT* 2026, https://indico.ectstar.eu/event/260/contributions/6813/
- [MEGLiv26] MEG II status, Liverpool muon group meeting, 23 February 2026, https://indico.ph.liv.ac.uk/event/2189/contributions/10643/
- [Gal26] L. Galli, Pisa, 9 June 2026, https://indico.sns.it/event/140/contributions/1341/
- [Dor26] L. Doria, ECT* 2026, https://indico.ectstar.eu/event/260/contributions/6804/
- [Vav25] M. Vavřík, poster, 6th DRD1 meeting, Warsaw, October 2025, https://events.camk.edu.pl/event/124/contributions/1246/
- Prague project page (last update May 2021), https://aladdin.utef.cvut.cz/projekty/vdg/x17/X17.html
- [Bas26] B. Bastin, ECT* 2026, https://indico.ectstar.eu/event/260/contributions/6802/
- [Big26] L. Bignell, MPGD 2026, https://indico.cern.ch/event/1473492/contributions/7106008/
- [Gon26] B. Góngora-Servín, WPCF 2026, https://indico.cern.ch/event/1679596/contributions/7079521/
- [Gus26] C. Gustavino, ECT* 2026, https://indico.ectstar.eu/event/260/contributions/6814/
- [Men26] A. Mengoni, WPCF 2026, https://indico.cern.ch/event/1679596/contributions/7079523/
- [Rag26] M. Raggi, ECT* 2026, https://indico.ectstar.eu/event/260/contributions/6816/
- [PoS26] PADME collaboration, PoS(WIFAI2025)037, DOI 10.22323/1.525.0037 (abstract page only).
- [Zha26] J. Zhao, ECT* 2026, https://indico.ectstar.eu/event/260/contributions/6792/
- [Cli26] E. Cline, ECT* 2026, https://indico.ectstar.eu/event/260/contributions/6808/
- [Bos26] F. Bossi, ECT* 2026, https://indico.ectstar.eu/event/260/contributions/6812/
- Notre Dame: APS DNP 2021 LJ.5 and LJ.6, HAW 2023 M02.7, APS April 2024 B18.7 (truncated abstract pages at
  meetings-archive.aps.org).

### 14.3 Sources that we could not open

- [Sas26] N.J. Sas et al., "High efficiency electron-positron pair spectrometer for the study of light bosons",
  NIM A 1084, 171232 (2026), DOI 10.1016/j.nima.2025.171232. Title and authors from Crossref only.
- [Cor23] A.F.V. Cortez et al., NIM A 1047, 167858 (2023), DOI 10.1016/j.nima.2022.167858.
- [Ali25] B. Ali et al., Radiat. Meas. 184, 107424 (2025), DOI 10.1016/j.radmeas.2025.107424. This paper holds the
  measured Timepix3 opening-angle resolution of the Prague setup.
- [Gus25] C. Gustavino et al., NIM A 1072, 170087 (2025), DOI 10.1016/j.nima.2024.170087.
- B. Góngora-Servín, PhD thesis, Università di Ferrara (handle 11392/2586232). The repository refused the download.
- The ECT* slides of B. Góngora-Servín exist only as .pptx. We read the WPCF PDF of the same talk two months later.
- Full APS abstracts for the Notre Dame talks.
