# 02. Detector technologies for 3-15 MeV e+e- pairs: a literature survey

Date: 4 December 2026. Fresh look at the X17 measurement in 7Li(p,e+e-)8Be with no budget constraint.

**How to read this report.** Each number taken from a source carries a reference tag such as [MEG-X17]. The tags are
listed in Section 12. A statement that starts with "My estimate" or "My inference" is not from a source. "Not found"
means that I searched and did not find the number in a primary source. I read the full text of the arXiv papers
listed in Section 12. For three items I only had slides or a search summary, and I say so where they are used.

---

## 1. Short answers

1. **The pair mass at 17 MeV is limited by multiple scattering, not by detector granularity.** An 8.5 MeV electron
   scatters by 1.5° (RMS, projected) in 0.05 % of a radiation length, which is one bare 50 µm silicon sensor. This is
   my estimate from the Highland formula (Section 2).
2. **Three magnetic set-ups have a quoted performance for this reaction.** MEG II measured an opening-angle
   resolution of 5.6° and an energy-sum resolution of 0.58 MeV [MEG-X17]. The Melbourne/ANU TPC proposal simulates a
   mass resolution of 0.10 MeV (σ) with a 0.25 T field, He/CO2 gas and a 50 µm Mylar vacuum wall [Melb]. The CTU
   Prague spectrometer expects 7 % in energy and 3° in angle [X17-CR], and a later idealised simulation of its TPC
   gives better than 1 % in energy [CTU-26].
3. **A helium-based gas tracker in a weak field (0.2-0.5 T) is the technology that fits 8 MeV leptons.** The
   thinnest silicon tracker (Mu3e, 0.115 % X0 per layer) is designed for 10-53 MeV/c in 1 T. My estimate is that a
   Mu3e-like silicon tracker scaled to 8.5 MeV/c gives about 2-3 % in momentum, and that a He-based TPC or drift
   chamber gives 0.5-1 % (Section 2.4).
4. **No historic pair spectrometer combines large acceptance and good mass resolution at 15-20 MeV.** Magnetic lens
   spectrometers reached 1.3 % in momentum with a pair efficiency of 5×10⁻⁶ [Gul16]. Solenoid transporters with
   Si(Li) detectors (ANU Super-e, Debrecen) work up to about 8 MeV transitions [Super-e]. APEX, EPOS and ORANGE were
   built for leptons of a few hundred keV [APEX][ORANGE].
5. **Low-Z calorimeters are preferred for the electron energy.** Plastic scintillator gives 5.2 % FWHM at 17.6 MeV
   for the pair sum [Anh24]. High-Z crystals have a better intrinsic resolution, however 20-30 % of the energy of
   an 8 MeV electron is radiated as bremsstrahlung in CsI or lead, compared with 2.6 % in plastic [ESTAR].
6. **External pair conversion is set by the material near the target.** In the first MEG II data about 60 % of the
   reconstructed pairs were external conversions, although they are negligible in the signal region [MEG-ICHEP24].
   The Melbourne simulation with a 50 µm Mylar wall and a vertex cut gives less than 0.1 % of the IPC rate in the
   X17 mass region [Melb].
7. **I found no published "no-compromise" dedicated spectrometer.** The Melbourne TPC proposal is the closest. The
   community report [X17-CR] lists experiments. The community report does not define an ideal detector.

---

## 2. Physics estimate (my own estimate, not from a source)

### 2.1 Kinematics

We consider an X17 of mass 16.8 MeV emitted in the 18.15 MeV transition of 8Be at rest. The X17 has a momentum of
6.9 MeV/c and a velocity β = 0.38. The minimum opening angle of the pair is 2·asin(m/E) = 135.5°. This minimum
is reached when the two leptons have equal energy, 9.1 MeV each. The lepton energies range from 5.6 to 12.5 MeV.
For the 17.64 MeV transition the minimum opening angle is 144.5° and the lepton energies range from 6.1 to
11.5 MeV. Below we use 8.5 MeV per lepton and 140°, as in the request.

### 2.2 How the pair mass depends on angle and momentum

For relativistic leptons the pair mass is m = 2·sqrt(p1·p2)·sin(Θ/2), where Θ is the opening angle. Therefore the
relative uncertainty on the mass is

    σm/m = (1/2)·σp1/p1  ⊕  (1/2)·σp2/p2  ⊕  (1/2)·cot(Θ/2)·σΘ .

(i) **Angle.** At Θ = 140° the factor (1/2)·cot(70°) is 0.182 per radian. This means that one degree of
opening-angle resolution gives 0.32 % of the mass, which is 53 keV at 16.8 MeV. The sensitivity is larger at smaller
opening angles: it is 0.56 % per degree at 115° and 0.15 % per degree at 160°.

The opening-angle resolution comes from two tracks. If each track has a projected angular error θ0 in the plane of
the pair, the opening-angle resolution is σΘ = √2·θ0. The error out of the plane of the pair changes Θ only at
second order.

(ii) **Momentum.** If the two momenta are measured independently with the same relative resolution σp/p, the mass
resolution is σm/m = (1/√2)·σp/p. A momentum resolution of 1 % therefore gives 0.71 % of the mass, which is 119 keV.
A momentum resolution of 2 % gives 238 keV.

If only the energy sum E and the asymmetry y = (E+ − E−)/(E+ + E−) are used, the mass is
m² ≈ (1 − y²)·E²·sin²(Θ/2) [Gul16]. The mass then depends on y only at second order near y = 0. This is the reason
why a calorimeter-only experiment (ATOMKI) is mainly limited by the angle for symmetric pairs.

### 2.3 Multiple scattering of an 8.5 MeV electron

We use the Highland formula, θ0 = (13.6 MeV / βcp)·sqrt(x/X0)·[1 + 0.038·ln(x/X0)], for the projected RMS angle
[PDG]. Table 1 gives the result for p = 8.5 MeV/c. The last two columns assume that both leptons cross the same
thickness before their direction is measured.

**Table 1. Multiple scattering at 8.5 MeV/c and its effect on the pair mass at 140° (my estimate).**

| x/X0 | θ0 per track (mrad) | θ0 per track (deg) | σΘ of the pair (deg) | σm/m | σm (keV) |
|---|---|---|---|---|---|
| 0.05 % | 25 | 1.5 | 2.1 | 0.65 % | 110 |
| 0.1 % | 37 | 2.1 | 3.0 | 0.96 % | 160 |
| 0.5 % | 90 | 5.2 | 7.3 | 2.3 % | 390 |
| 1 % | 132 | 7.6 | 10.7 | 3.4 % | 570 |
| 5 % | 317 | 18 | 26 | 8.2 % | 1400 |

The Highland formula is stated to be valid for 10⁻³ < x/X0 < 100, so the first row is at the edge of its validity.
Thin layers also give non-Gaussian tails from single scattering.

Table 2 gives the same angle for materials that appear in the experiments below. The radiation lengths are PDG
values. For carbon fibre I assume X0 = 26 cm, which depends on the fibre and resin content.

**Table 2. Scattering angle of an 8.5 MeV/c electron in common materials (my estimate).**

| Material | x/X0 | θ0 per track (deg) | Used by |
|---|---|---|---|
| 1 µm carbon foil (2 g/cm³) | 0.0005 % | 0.11 | (backing option) |
| 10 cm helium, 1 atm | 0.0018 % | 0.22 | |
| 12 µm Mylar | 0.004 % | 0.37 | |
| 10 cm He/CO2 90:10 | 0.007 % | 0.48 | Melbourne gas |
| 1 µm Ni | 0.007 % | 0.49 | Hanoi Li2O backing |
| 10 cm He/iC4H10 90:10 | 0.008 % | 0.51 | MEG II gas |
| 25 µm Kapton | 0.009 % | 0.55 | |
| 10 µm Al | 0.011 % | 0.64 | ATOMKI backing |
| 1 mm Rohacell (0.05 g/cm³) | 0.012 % | 0.67 | Montreal chamber wall |
| 50 µm Mylar | 0.017 % | 0.81 | Melbourne vacuum wall |
| 14 cm air | 0.046 % | 1.4 | MEG II, target to chamber |
| 50 µm silicon | 0.053 % | 1.5 | bare MAPS sensor |
| 10 µm Cu | 0.07 % | 1.8 | MEG II substrate option |
| 10 cm Ar/CO2 70:30 | 0.075 % | 1.8 | CTU gas |
| 5 µm Ta | 0.12 % | 2.4 | ATOMKI 11B backing |
| 400 µm carbon fibre | 0.15 % | 2.7 | MEG II vacuum chamber |
| 25 µm Cu | 0.17 % | 2.9 | MEG II substrate |
| 1 mm plastic scintillator | 0.24 % | 3.4 | ATOMKI ΔE |
| 0.8 mm carbon fibre | 0.31 % | 4.0 | ATOMKI, Montreal beam pipe |
| 1 mm carbon fibre | 0.38 % | 4.5 | ATOMKI (2019 onwards) |
| 500 µm silicon | 0.53 % | 5.4 | ATOMKI DSSD, CTU Timepix3 sensor |

**Check against MEG II.** For the MEG II X17 run the leptons cross the 400 µm carbon-fibre chamber and 12-16 cm of
air, and some cross the 25 µm copper substrate [MEG-X17]. Adding the rows of Table 2 in quadrature gives 3.0° to
4.2° per track, so 4.3° to 6.0° for the opening angle. MEG II quotes 5.6° [MEG-X17]. The estimate therefore
reproduces the measured resolution.

**Where the scattering matters.** Only material crossed before the direction is fixed degrades the angle. If the
vertex is known (small beam spot) and a thin layer at radius r_w is followed by a measurement at radius r, the
angular error from the layer is reduced by the factor (r − r_w)/r. For this reason the window should be close to
the first measurement point, or the first measurement layer should be the window itself. A beam spot of σ = 1 mm
seen from a first layer at 50 mm gives 1.1°, which is as large as the scattering in 50 µm of Mylar. The beam spot
therefore has to be below about 0.5 mm, or the vertex has to be fitted from the two tracks.

### 2.4 Field and lever arm for 1-2 % in momentum at 8 MeV/c

**Continuous gas tracker.** The PDG formula for the multiple-scattering term of the curvature error is
δk ≈ 0.016 (GeV/c)·sqrt(L/X0) / (L·p·β) [PDG]. With k = 0.3·B/p this gives, for β = 1,

    σp/p (multiple scattering) ≈ 0.053 / ( B[T] · sqrt( L[m] · X0[m] ) ) ,

which does not depend on the momentum. Table 3 gives values for an 8.5 MeV/c track. The radius of curvature is
R = p/(0.3·B), which is 11 cm at 0.25 T and 5.7 cm at 0.5 T.

**Table 3. Multiple-scattering limit of the momentum resolution in a gas tracker (my estimate).**

| Gas (1 atm) | X0 (m) | B = 0.25 T, L = 0.17 m | B = 0.3 T, L = 0.3 m | B = 0.5 T, L = 0.3 m |
|---|---|---|---|---|
| Pure helium | 5670 | 0.7 % | 0.4 % | 0.3 % |
| He/CO2 90:10 | 1500 | 1.3 % | 0.8 % | 0.5 % |
| He/iC4H10 90:10 | 1300 | 1.4 % | 0.9 % | 0.5 % |
| Ar/CO2 70:30 | 134 | 4.5 % | 2.8 % | 1.7 % |

The formula assumes a small bending angle, and a track of 0.3 m in 0.5 T turns by more than half a circle, so the
numbers are a guide only. As a check, for MEG II at full field (one turn, 1.58×10⁻³ X0 [MEG-design], L ≈ 0.4 m
assumed) the formula gives 0.4 %, and MEG II measures 0.17 % (91 keV at 52.8 MeV [MEG-op]). The formula is
therefore pessimistic by about a factor 2 for a well-designed chamber. The point-resolution term is small: with
130 points of 100 µm over 0.17 m at 0.25 T it is about 0.1 %.

The conclusion is that a He-based gas tracker with B = 0.25-0.5 T and a track length of 0.2-0.3 m reaches 0.5-1 %
at 8.5 MeV/c. An argon-based gas does not reach 2 % in the same volume.

**Silicon layers.** For three thin layers the scattering in the middle layer imitates curvature. The resolution is
σp/p ≈ 2·θ0/φ, where φ is the bending angle between the outer layers. For Mu3e short tracks (0.115 % X0, 30 MeV/c,
φ ≈ 0.44 rad between layers 2 and 3 in 1 T) this gives 5 %, which is 1.5 MeV/c. The Mu3e short-track resolution is of order 1 MeV/c [Mu3e-TDR, Fig. 19.2;
I read the scale from the axis of the figure, not from a quoted number], so the formula has the right size. At 8.5 MeV/c in a field scaled down to keep the same geometry
(0.28 T), the same layers give 18 %, because θ0 grows as 1/p. Mu3e reaches 0.2 MeV/c on average only with tracks
that recurl by half a turn in helium, where the scattering cancels to first order [Mu3e-TDR]. Scaling this recurl
resolution with 1/p gives about 2.5 % at 8.5 MeV/c for 0.115 % X0 layers, and about 2 % for 0.086 % X0 layers
(ITS3). A silicon tracker therefore gives about 2-3 % at 8.5 MeV/c, even in the recurl geometry.

### 2.5 Angular resolution of a track fitted in a gas

Bernard gives the angular resolution of an optimal fit of a track in a homogeneous detector without field:
σθ ≈ (2σ)^(1/4)·l^(1/8)·X0^(−3/8)·(p/p0)^(−3/4), with p0 = 13.6 MeV/c, point resolution σ and sampling length l
[Bernard13]. Evaluating this formula at 8.5 MeV/c gives 0.26° for He/CO2 90:10 (σ = 0.1 mm, l = 1 mm), 0.9° for
Ar/CO2 70:30 (σ = 0.35 mm) and 1.2° for the HARPO gas (argon at 2.1 bar). The HARPO measurement is worse than the
optimal-fit formula by a factor 3 (Section 4.1). The evaluation is my own.

---

## 3. A. Magnetic spectrometers with ultra-light trackers

### 3.1 MEG II (PSI): cylindrical drift chamber in the COBRA gradient solenoid

What the sources say:

- The CDCH is 1.91 m long with inner and outer radii of 17 and 29 cm. The gas is He/iC4H10 90:10 [X17-CR]. The
  radiation length of the gas is about 1300 m [MEG-design].
- The material is 1.58×10⁻³ X0 per track turn [MEG-design].
- At the nominal field (1.27 T at the centre) and 52.8 MeV the positron energy resolution is 91 keV, and the
  angular resolutions are σφ = 4.1 mrad and σθ = 7.2 mrad [MEG-op].
- For the X17 run the field was set to 15 % of nominal (0.19 T at the centre) to accept the low momenta
  [MEG-X17].
- The measured performance for X17 is: opening-angle resolution 5.6 ± 0.2°, energy-sum resolution
  0.58 ± 0.02 MeV [MEG-X17, Table 2]. The paper does not quote a pair-mass resolution. The pre-run simulation in
  the community report quoted σ ≈ 504 keV for the mass with an efficiency of a few per cent [X17-CR].
- Efficiency: the trigger efficiency for a 16.9 MeV X17 is 16 % and the pair selection efficiency after trigger is
  2.5 % [MEG-X17, Table 2]. The acceptance as a function of the X17 polar angle is a few tenths of a per cent
  [MEG-X17, Fig. 2, read from the axis range]. (I read the column order of Table 2 from the text extraction. It should be checked against
  the table.)
- Rates: 35 Hz trigger rate at 10 µA. The data set is 75 million triggers in four weeks, with about 300,000
  reconstructed pairs [MEG-X17][MEG-ICHEP24].
- Result: upper limits R17.6 < 1.8×10⁻⁶ and R18.1 < 1.2×10⁻⁵ at 90 % C.L. [MEG-X17].
- Next step: a run with a pure H+ beam, a thinner LiPON target and a lighter target support was "in preparation"
  in March 2026 [Corliss26, slides]. About 48 days were foreseen in March-May 2026 if the Cockcroft-Walton reached
  1.08 MeV, with more data in the first half of 2027 [Ignatov26, slides]. I found no report that the run took
  place.

My inference: the energy-sum resolution of 0.58 MeV corresponds to about 4.7 % per track if the two tracks are
independent. The pair mass resolution is then about 0.6 MeV (0.30 MeV from the angle and 0.55 MeV from the
momenta). MEG II is limited by the material between the target and the chamber and by the short tracks
(at least 10 hits), not by the chamber itself.

Cost and builder: built by the MEG II collaboration (INFN, PSI, Tokyo and others). Cost: not found.

### 3.2 Mu3e (PSI): HV-MAPS pixels in a 1 T solenoid

What the source [Mu3e-TDR] says:

- Sensors: MuPix HV-MAPS thinned to 50 µm, pixel size 80×80 µm², time resolution of a few ns.
- Material: X/X0 = 0.115 % per layer, including the polyimide/aluminium flex. The detector is in a helium
  atmosphere and is cooled by helium gas.
- Geometry: four layers at radii of 23, 30, 74 and 86 mm.
- Magnet: 1.0 T superconducting solenoid, warm bore of 1.0 m diameter and 2.7 m length, 31 tons with the iron
  shield.
- Momentum resolution: "the average momentum resolution is about 0.2 MeV/c" for long (recurling) tracks. Short
  4-hit tracks are of order 1 MeV/c (Fig. 19.2, read from the axis range, no number is quoted in the text).
- Rate: 10⁸ muon stops per second in phase I.
- "At the energies of interest, multiple Coulomb scattering in detector material is the dominating factor
  affecting the momentum resolution."

My inference: at 1 T a track needs a transverse momentum of about 13 MeV/c to reach layer 4 (diameter of the
circle larger than 86 mm). Mu3e as built therefore does not accept most X17 leptons. A copy with a field of about
0.25-0.3 T would accept them, with a momentum resolution of about 2.5 % (Section 2.4). The pair mass resolution for
X17 in Mu3e: not found.

Builder: Mu3e collaboration (Heidelberg, PSI, Geneva, Mainz, UK groups and others). Cost: not found.

### 3.3 ALICE ITS2 and ITS3: ALPIDE and bent wafer-scale MAPS

- ITS2 (running): 0.36 % X0 per layer for the three inner layers and 1.10 % X0 per layer for the outer layers
  [ALICE-LS2].
- ITS3 (for LHC Run 4): 65 nm stitched wafer-scale sensors thinned to 50 µm and bent to radii as small as 19 mm,
  air cooling, "less than 0.09 % X0 per layer" with a mean of 0.086 % [ITS3-26]. The value of 0.05 % X0 quoted in
  the earlier proposals is the bare silicon: 50 µm of silicon is 0.053 % X0 (my calculation).
- Bent 50 µm ALPIDE chips were operated in beam at radii of about 2 cm without loss of performance [ITS3-bent].

My inference: a bent MAPS layer is the lightest possible *first* layer for the angle (1.5-1.9° per track at
8.5 MeV/c). It is still two to three times more scattering than a 50 µm Mylar window plus helium gas.

Momentum resolution at 8 MeV for ALPIDE-based trackers: not found (no such tracker is built for this range).

### 3.4 Other ultra-light trackers

- **TWIST (TRIUMF)**: planar drift chambers with 6.35 µm aluminised Mylar cathode foils, DME gas, helium/nitrogen
  between the modules, in a 2 T solenoid of 1 m bore, for positrons up to 52.8 MeV/c [TWIST]. A resolution of
  "60 keV at 52 MeV" appears in a search summary of a later TWIST paper. I did not check this number in the paper.
- **Straw tubes in vacuum**: NA62 uses 36 µm PET straws, and the four chambers total 1.8 % X0 [NA62]. Mu2e uses
  15 µm Mylar walls and 5 mm diameter [Mu2e]. COMET Phase-I developed 20 µm walls and aims at 200 keV/c at
  105 MeV/c [COMET]. My inference: a 15 µm straw is about 0.01 % X0 per crossing, and straws can sit in the beam
  vacuum, which removes the vacuum window completely.
- **Timepix3 in vacuum** (CTU Prague): 55 µm pixels, 14×14 mm² per chip. The standard sensor is 500 µm thick and
  the ASIC is 0.8 mm thick, which can be thinned to 0.2 mm [X17-CR]. A 50 µm sensor is planned [Kra24].

---

## 4. B. Gas TPCs for low-energy pairs

### 4.1 HARPO (LLR/CEA Saclay)

HARPO is a (30 cm)³ TPC with Ar/isobutane 95:5 at 2.1 bar. The readout is two GEMs and one Micromegas with strips
at 1 mm pitch. The drift velocity is 3.3 cm/µs and the transverse diffusion is 380 µm/√cm. It recorded pairs from
1.74 to 74 MeV photons at NewSUBARU at a trigger rate of about 65 Hz [HARPO]. HARPO has no magnetic field and
does not measure the momentum.

The effective single-track angular resolution is σ ≈ (p / 125 keV/c)^(−0.64) rad [HARPO, Eq. 4]. Evaluating this
gives 5.4° at 5 MeV/c, 3.9° at 8.5 MeV/c and 3.5° at 10 MeV/c (my evaluation of their formula). The radiation
length of the HARPO gas is 56 m [HARPO], which is 27 times shorter than for He/CO2 90:10. HARPO is therefore not
a model for the gas choice, but it shows that a real TPC is about three times worse than the optimal-fit formula.

Bernard proposes to measure the momentum from the multiple scattering itself in a field-free TPC [Bernard13]. The
resolution of this method at 8 MeV: not found for a specific detector.

### 4.2 Melbourne/ANU TPC proposal (Sevior et al., 2023)

This is the only published design that is optimised for the pair mass in this reaction. All numbers are from
[Melb] and are simulated.

- Solenoid with 40 cm internal diameter and a field of up to 0.4 T. The quoted performance is for 0.25 T.
- TPC instrumented to a radius of 17 cm, 35 cm drift length, He/CO2 90:10 at atmospheric pressure, drift velocity
  1 cm/µs (35 µs maximum drift time). Micromegas with x-y strips, about 100 µm point resolution, about 130 space
  points per track (1 ionisation electron per mm), VMM/SRS readout.
- Beam pipe of 1.0 cm radius. The vacuum wall around the target is 50 µm aluminised Mylar on four 2 mm posts, and
  a prototype held vacuum. The inner TPC wall is aluminised Kapton at 1.5 cm radius.
- Eight scintillators inside the solenoid give the trigger and the time zero.
- Pair mass resolution: σ = 0.10 MeV at 16.97 MeV, for events where both tracks cross only the Mylar.
- Acceptance: 17 % for X17 → e+e− at 0.25 T.
- External conversion background: less than 0.1 % of IPC in the X17 mass region after the vertex cut.
- Claimed reach: 200 times the ATOMKI sensitivity in 30 days at 2 µA on a target of 2×10¹⁹ atoms/cm².
- Cost: not stated. "The TPC will be constructed under contract by CERN." Construction was foreseen "in one year
  following funding". Status in 2026: not found.

My inference: Table 3 gives 1.3 % per track for this gas, field and track length, which is 160 keV on the mass.
The quoted 0.10 MeV is therefore on the optimistic side of my estimate, by less than a factor 2. A longer track
(larger radius) or 0.4 T would close the gap.

### 4.3 CTU Prague (IEAP): COPE spectrometer

- Three layers per sextant: Timepix3 in vacuum for the angle, an MWPC outside the beam pipe (500 µm resolution),
  and a small TPC in a toroidal field made by permanent magnets between the six sectors. Expected resolutions are
  7 % in energy and about 3° in angle [X17-CR].
- The field cage is 150 mm deep, "matching the expected bending radius of 8-MeV electrons in the field of
  0.3 T" [X17-CR]. The gas is Ar/CO2 70:30 at atmospheric pressure [CTU-26].
- Six Timepix3 in a hexagon cover 48 % of the sphere, and three in a triangle cover 81 % [X17-CR].
- An idealised simulation (no amplification, no noise, known entry point and direction, no multiple scattering
  of the primary in the gas) gives an energy resolution better than 1 % (σ = 0.75 %, FWHM 1.8 %) [CTU-26].
- The same paper estimates the RMS scattering over the gas path (up to 10 cm) to be "approximately 10° at 1 MeV,
  falling to about 1° at 13 MeV", and it states that neglecting it makes the quoted energy resolution optimistic
  [CTU-26].
- "a silicon layer of 500 µm ... leads to about 10° scattering of (perpendicularly impinging) 4-MeV electrons"
  [X17-CR].
- Status in May 2026: TPC units assembled, no readout yet [Corliss26, slides].

### 4.4 Optical-readout and other TPCs

- **CYGNO**: He/CF4 60:40 at atmospheric pressure, triple GEM, sCMOS camera with effective pixels of order
  100 µm, plus PMTs for the third coordinate. It is built for keV nuclear recoils. The camera exposure in the
  prototype was 100 ms [CYGNO]. Angular or momentum resolution for MeV electrons: not found. My inference: He/CF4
  60:40 has a radiation length of about 220 m, seven times shorter than He/CO2 90:10, and the camera gives no
  fast timing. I see no advantage for this measurement.
- **AT-TPC (FRIB) in the SOLARIS solenoid**: operated at 2-4 T for nuclear reactions in inverse kinematics
  (search summary of the SOLARIS papers). Use for e+e− pairs: not found. My inference: at 2 T an 8.5 MeV/c electron
  has a radius of 1.4 cm, so the device would have to run at a tenth of its field.
- **n_TOF X17 set-up** (Gustavino et al., NIM A 2024, PII S0168900224010131): TPC trackers with a magnetic field
  and scintillator slabs for 3He(n,e+e−)4He. I could not open the paper. The 2024 review describes two rectangular
  TPCs of 50×50×5 cm backed by EJ200 slabs [Kra24].
- **Low-pressure helium TPC for this purpose**: not found.

### 4.5 Angular resolution achievable in gas (answer to the question)

- Scattering in the gas over 10 cm: 0.5° for He-based mixtures and 1.8° for Ar/CO2 at 8.5 MeV/c (Table 2, my
  estimate). [CTU-26] quotes about 1° at 13 MeV for Ar/CO2, which agrees.
- Optimal track fit in the gas: 0.3° for He/CO2 and 0.9° for Ar/CO2 at 8.5 MeV/c (Section 2.5, my evaluation of
  [Bernard13]).
- Entrance window: 0.4° for 12 µm Mylar, 0.8° for 50 µm Mylar, 4° for 0.8 mm carbon fibre (Table 2).
- The window therefore dominates unless it is a thin foil. With a 50 µm Mylar wall and a He-based gas the
  single-track resolution is about 1°, so the opening-angle resolution is about 1.3-1.5°, which is 70-80 keV on
  the mass.

---

## 5. C. Historic and specialised pair spectrometers

**Table 4. Pair spectrometers for internal pair conversion.**

| Device | Principle | Energy range | Solid angle, efficiency | Resolution | Ref. |
|---|---|---|---|---|---|
| Magnetic lens / intermediate-image (Alburger, Warburton, 1950s-60s) | β spectrometer with pair baffles | few MeV to about 10 MeV | pair efficiency up to 10⁻⁴; 5×10⁻⁶ at the best resolution | 1.3 % in momentum | [Gul16] citing Alburger 1956, Warburton 1964 |
| Birk et al. (1982) | six scintillator telescopes plus Si(Li) | 6.05 MeV E0 in 16O | 28 % pair-line efficiency | 12 % on the sum peak | [Gul16] |
| Debrecen solenoid transporter (Passoja 1984) | superconducting solenoid, two Si(Li) | about 2 MeV | 35 % pair-line efficiency | 0.6 % at 2 MeV | [Gul16] |
| ANU Super-e (Kibédi 1990; Eriksen 2020) | 2.1 T superconducting solenoid, bore 84 mm, six Si(Li) of 9 mm at 35 cm, Heavymet baffles | up to 7.65 MeV E0 (Hoyle state) | acceptance 15.9°-46.9° to the axis, in a momentum window set by the field; pair efficiency 1.7×10⁻⁴ (E0) and 4.0×10⁻⁴ (E2) | Si(Li) resolution | [Super-e] |
| Montoya et al. (1993) | phoswich plastic array | leptons of 2-30 MeV | 29 % of 4π; 1.6 % at 6 MeV E0, 1.1 % at 18 MeV E1 | 13 % at 20 MeV | [Gul16] citing NIM A 334, 437 |
| PEPSI (KVI, 1993) | 4π filter of Nd2Fe14B permanent magnets: 12 positron and 20 electron mini-oranges | transitions of 10-40 MeV; response measured with 5-20 MeV electrons | efficiency: not found | not found | [PEPSI] |
| Frankfurt/Debrecen (de Boer, Stiebing 1996-2004) | eight plastic ΔE-E telescopes, no field | transitions of 5-18 MeV, angles 20°-131° | about 3×10⁻⁵ per telescope pair | ΔΘ = 15°; E detector FWHM = 0.28·√E MeV | [Sti04][Gul16] |
| ATOMKI (2016) | five or six plastic telescopes with MWPC, later DSSD | 6-18 MeV | "about 3 orders of magnitude" more coincidence efficiency than Stiebing | ΔΘ = 2° FWHM from the MWPC alone; 7° FWHM simulated with scattering | [Gul16][Kra16] |
| ORANGE (GSI) | two iron-free orange spectrometers with Si PIN arrays | leptons of about 300 keV | 10-11 % of 4π in a 30 % momentum bite | 15 keV on the sum energy | [ORANGE] |
| APEX (ANL) | 300 G solenoid, silicon arrays 1.2 m from the target on the axis, NaI for annihilation | sub-MeV leptons from heavy-ion collisions | not found | not found | [APEX] |
| EPOS (GSI) | solenoid transport to Si(Li) | sum-energy lines of 0.6-0.8 MeV | not found | not found | search summary only |

Answers to the questions:

- **Did any of these work for 15-20 MeV transitions?** Yes, but only the field-free scintillator arrays (Montoya,
  Stiebing, ATOMKI) and the permanent-magnet filter PEPSI. PEPSI measured the pair conversion coefficient of the
  15.1 MeV M1 transition in 12C, (3.3 ± 0.5)×10⁻³ [PEPSI]. The solenoid transporters and the lens spectrometers
  were used below about 10 MeV. I found no solenoid or lens spectrometer used at 15-20 MeV.
- **Solid angle and pair efficiency.** The values are in Table 4. A high pair efficiency (28-35 %) was reached
  only for sum-peak detection of E0 lines at 2-6 MeV. Devices with momentum analysis had pair efficiencies of
  10⁻⁴ or less.
- **Line shape of plastic for 6-18 MeV electrons.** Stiebing measured it with a linac. The peak-to-total ratio is
  about 0.6 at 8 MeV in the calibration and 0.4 in the experiment, where more electrons scatter out [Sti04].
- **External conversion.** In the Stiebing set-up the 0.8 mm carbon-fibre tube is the dominant source: about 95 %
  of the detected external pairs are created in the tube, in a region the size of a ΔE detector midway between
  the two telescopes. The standard GEANT3 treatment overestimated large opening angles of external pairs by up to
  a factor 10 [Sti04].

My inference: the "transport solenoid" principle (Super-e, APEX) selects a momentum window and loses the emission
angles, so it cannot measure the opening angle. It is not a model for an X17 detector. The useful historic lesson
is from Stiebing and ATOMKI: the tube wall and the target frame set the external-conversion background.

---

## 6. D. Total-absorption calorimetry at 3-15 MeV

### 6.1 Measured or quoted resolutions

**Table 5. Energy resolution near 8-18 MeV.**

| Material | Number from the source | Scaled to 8 MeV (my scaling with 1/√E) | Ref. |
|---|---|---|---|
| Plastic EJ200, 82×82×80 mm (Hanoi/ATOMKI) | 5.2 % FWHM at 17.6 MeV, both leptons in one telescope | about 7.7 % FWHM | [Anh24] |
| Plastic, 7 cm deep (Stiebing) | FWHM = 0.28·√E MeV; peak-to-total 0.6 at 8 MeV | 9.9 % FWHM (direct) | [Sti04] |
| Plastic bars, 1.4 m (Montreal, DAPHNE) | estimated 7 %/√E(MeV) | 2.5 % (estimate of the authors, not measured) | [Montreal] |
| Plastic EJ200 5×5×10 cm with SiPM (LNL clover) | 237 ± 5 photoelectrons per MeV with a 1 cm² SiPM | 2.3 % σ from photostatistics only | [X17-CR] |
| Plastic PVT blocks, 8" PMT (SuperNEMO) | 7-8 %/√E(MeV) FWHM, 4 % FWHM at 3 MeV | about 2.6 % FWHM | [SuperNEMO] |
| BGO 4×4 matrix (MEG II auxiliary) | 4 % at 17.6 MeV, γ rays | about 6 % | [MEG-X17] |
| LYSO array (PIONEER R&D) | 2.6 % at 17.6 MeV γ rays; 1.52 % at 70 MeV positrons | about 3.9 % | [LYSO] |
| LaBr3:Ce 3.5"×8" | intrinsic 0.85 % FWHM at 9 MeV, γ rays; linear to 0.6 % up to 17.6 MeV | 0.9 % FWHM (direct) | [LaBr3] |
| LaBr3:Ce 3"×3", Geant4 | 150 keV FWHM at 17.6 MeV; full-energy fraction "smaller than 1.5 %" for 18 MeV electrons | | [Anh24] |
| Ge, Geant4 | below 20 keV FWHM at 17.6 MeV | | [Anh24] |
| Liquid xenon (MEG II) | 1.8-2.0 % at 52.8 MeV γ rays | about 5 % | [MEG-op] |
| PbWO4 (PRad HyCal) | 2.6 %/√E(GeV) | 29 % | [PRad] |
| BGO (PADME ECal, 616 crystals of 21×21×230 mm) | resolution not quoted in the X17 paper | | [PADME] |
| Liquid scintillator, BaF2, CsI(Tl), lead glass at 8 MeV electrons | not found | | |

The scaled column assumes a purely stochastic term. This is optimistic for crystals at low energy and it ignores
leakage.

### 6.2 Bremsstrahlung and backscatter: low Z against high Z

The NIST ESTAR tables give the radiation yield, which is the fraction of the electron energy that is converted
into bremsstrahlung while the electron stops [ESTAR].

**Table 6. Radiation yield and range of electrons [ESTAR].**

| Material | Radiation yield at 3 MeV | at 8 MeV | at 15 MeV | CSDA range at 8 MeV |
|---|---|---|---|---|
| Plastic scintillator (vinyltoluene) | 0.9 % | 2.6 % | 5.2 % | 4.1 g/cm² (4.0 cm) |
| Silicon | 2.3 % | 6.3 % | 11.7 % | 4.6 g/cm² |
| Cesium iodide | | 20 % | | 5.2 g/cm² |
| Lead (proxy for BGO, lead glass) | 14 % | 28 % | 40 % | 5.2 g/cm² |

What this means: in plastic an 8 MeV electron radiates 2.6 % of its energy on average, and the photons mostly
escape, which gives a low-energy tail. In a high-Z crystal the electron radiates 20-30 %. The crystal must then be
large enough to absorb photons of several MeV, which also makes it an efficient detector of the 15-18 MeV γ
background. This is the reason given by the Hanoi/ATOMKI group for choosing plastic: "In materials with higher
atomic numbers ... the probability of generating bremsstrahlung radiation is higher. However, there is a high
probability that these radiations will escape the detector" [Anh24].

Backscatter: Tabata measured backscattering coefficients from 3.2 to 14 MeV for Be to U [Tabata]. The numbers are
in figures of a paywalled paper and I could not extract them. Geant4 and EGS5 disagree with these data by up to a
factor 2 for Be [Kahane]. Quantitative backscatter fractions at 8 MeV for plastic and BGO: not found.

### 6.3 How MEG II, ATOMKI and PADME handle the energy

- **MEG II** does not use a calorimeter for the leptons. The momentum comes from the drift chamber. The timing
  counter gives the trigger. A BGO matrix, a LaBr3 crystal and the liquid xenon detector measure the γ rays for
  normalisation [MEG-X17].
- **ATOMKI** uses plastic ΔE-E telescopes: a 1 mm ΔE (52×52 mm²) and an E block of about 80×60×70 mm³, later
  82×86×80 mm³ with DSSDs of 500 µm in front. The sum is corrected by 1.02 MeV for the pair rest mass and by
  1.08 MeV for the average energy loss in the chamber wall and the DSSD [Gul16][Kra21].
- **PADME** produces the X17 resonantly with positrons of 262-296 MeV on a 100 µm diamond target. The mass comes
  from the beam energy scan, not from the pair. The final state is measured in the BGO calorimeter 3.5 m
  downstream, with the dipole switched off. The result is a deviation of about 2 standard deviations (global) at
  √s ≈ 16.90 MeV [PADME].
- **Montreal** uses the energy sum in 16 scintillator bars for the trigger and for an asymmetry cut [Montreal].

My inference: in a magnetic spectrometer the calorimeter is not needed for the mass. It remains useful as a
trigger, for timing, and as an independent energy check that rejects tracks with a hard scatter or a
bremsstrahlung loss. Plastic is sufficient for this role.

---

## 7. E. Cherenkov-based triggers and particle identification

What the sources say:

- A Cherenkov radiator is insensitive to neutrons and protons at these energies, because the recoil protons are
  below threshold [PG-Cher]. For n = 1.4 the threshold kinetic energy is 219 keV for electrons and 402 MeV for
  protons [PG-Cher].
- Gas Cherenkov detectors are used to detect the 16.75 MeV γ ray of DT fusion. The γ ray converts to Compton
  electrons and pairs in a converter, and the gas pressure sets the energy threshold. CO2 limits the threshold to
  6.3 MeV or more. C2F6 at 400 psi lowers the threshold to 1.8 MeV [GCD]. These detectors are blind to the 14 MeV
  neutrons and to low-energy γ rays by construction.
- Use of aerogel, quartz or lead glass as a trigger for 3-15 MeV electrons in a pair spectrometer: not found. No
  X17 experiment that I read uses a Cherenkov detector for the leptons.

My estimate of the thresholds (total electron energy E = m_e/sqrt(1 − 1/n²)):

| Radiator | n | Electron threshold (kinetic) | Comment |
|---|---|---|---|
| Lead glass | 1.65-1.8 | 0.13 MeV | sees Compton electrons of 0.5 MeV γ rays |
| Fused silica (quartz) | 1.47 | 0.19 MeV | same |
| Water | 1.33 | 0.26 MeV | same |
| Aerogel | 1.05 | 1.2 MeV | |
| Aerogel | 1.03 | 1.6 MeV | blind to Compton electrons from γ rays below about 1.8 MeV |
| Aerogel | 1.015 | 2.5 MeV | |
| Aerogel | 1.008 | 3.6 MeV | few photons |
| C4F10 gas, 1 atm | 1.0014 | 9 MeV | too high |
| CO2 gas, 1 atm | 1.00045 | 17 MeV | too high |

What this means: quartz and lead glass reject protons, alphas and neutrons, but they respond to Compton electrons
from the 478 keV line of 7Li(p,p'γ) and from the 6-7 MeV lines of 19F(p,αγ). An aerogel of n ≈ 1.03 gives a
threshold near 1.6 MeV, which removes the 478 keV line but not the 6-7 MeV or the 15-18 MeV γ rays. For β = 1 an
n = 1.03 aerogel gives about 20 photons per cm and per eV of bandwidth (sin²θc = 0.057), so a few centimetres give
of order 10 photoelectrons. This is my estimate. A Cherenkov layer placed after the tracker would be a
proton-blind and neutron-blind trigger. It does not replace the pair-vertex requirement against external
conversion.

---

## 8. F. Target region: reducing external conversion and scattering

**Table 7. Target-region choices of the experiments.**

| Experiment | Target and backing | Vacuum wall | Other material before tracking | External conversion statement | Ref. |
|---|---|---|---|---|---|
| Stiebing (Frankfurt) | foils below 2 mg/cm², thin Al frames | carbon-fibre tube, radius 3.5 cm, wall 0.8 mm | | tube is the source of about 95 % of detected EPC | [Sti04] |
| ATOMKI 2016 | 15 µg/cm² LiF2 or 300 µg/cm² Li2O on 10 µm Al strips between Plexiglas rods | carbon-fibre tube, 24 cm long, radius 3.5 cm, wall 0.8 mm | MWPC windows, 1 mm ΔE | the rods "did not cause significant background"; 0.5 mm Al holders were replaced after they caused shadowing and EPC | [Gul16][Kra16] |
| ATOMKI 2019-2023 | 3H in Ti on 0.4 mm Mo; 11B on 5 µm Ta; Li2O 1 mg/cm² on 10 µm Ta | carbon-fibre tube, wall 1 mm; diameter reduced from 70 to 48 mm in 2023 | 500 µm DSSD | EPC "reasonably low" for 8Be; "a small contribution" from the Ta backing for 12C; an EPC background is subtracted for 4He | [Kra21][Kra22][Kra23] |
| Hanoi 2024 | 30 µg/cm² LiF on 10 µm Al; 0.3 mg/cm² Li2O on 1 µm Ni | carbon-fibre tube, diameter 48 mm | 500 µm DSSD, 10 µm Al foils | | [Anh24] |
| MEG II 2023 | 7 µm LiPON sputtered on 25 µm Cu, at 45°, copper arm for cooling | carbon-fibre cylinder, 400 µm | 12-16 cm of air, then the CDCH | EPC is about 60 % of the reconstructed pairs, dominant at low angle and negligible in the signal region | [MEG-X17][MEG-ICHEP24] |
| MEG II plan | thinner LiPON (2 µm on 25 µm Cu is quoted in a search summary of the 2024 talk), lighter support "to reduce EPC" | | | | [Corliss26] |
| Montreal | 7LiF on a thin Al foil at 45°, on a water-cooled rod | low-density carbon fibre, wall 0.8 mm | MWPC walls of 1 mm Rohacell | no number | [Montreal] |
| CTU Prague | LiF of tens of nm on 12 µm Al (tests) | Timepix3 inside the vacuum; pipe of 60 mm diameter, carbon, thinned Al or Kapton windows considered | 60 µm Al foil to stop protons and alphas (tests) | no number | [X17-CR] |
| LNL clover (INFN, 2022 design) | | detectors inside the vacuum chamber, no wall | | no number | [X17-CR] |
| Melbourne TPC | 2×10¹⁹ atoms/cm² | 50 µm aluminised Mylar on four 2 mm posts, radius 11 mm | aluminised Kapton TPC wall at 15 mm | EPC below 0.1 % of IPC in the X17 mass region after the vertex cut (simulation) | [Melb] |

Additional facts:

- From the MEG II efficiency table, an 18 MeV γ ray gives a trigger with a probability of 0.026 %, and an IPC pair
  with 4.7 % [MEG-X17]. With an IPC coefficient of 3.2×10⁻³ [X17-CR] the two trigger rates per γ ray are
  2.6×10⁻⁴ (EPC) and 1.5×10⁻⁴ (IPC). This is my calculation. At trigger level EPC is then about 60 % of the pairs,
  which is the same fraction as quoted for the reconstructed sample [MEG-ICHEP24].
- The nuclear pair-conversion cross section for 10-20 MeV photons on light nuclei is about
  1.53·Z²·ln(Eγ/2.67 MeV) mb, and conversion on the atomic electrons adds about 15 % for carbon [Sti04]. External
  conversion therefore scales with Z² per atom. This favours hydrogen-rich plastics and carbon over aluminium,
  and it disfavours copper and tantalum backings.
- Targets inside the tracker gas, or windowless targets: not found in any X17 experiment. The Mu3e and MEG II
  muon targets sit in helium, but they have no proton beam.

My inference:

- A 1 MeV proton beam needs vacuum up to the target, so a fully windowless gas tracker is not possible. The
  options are a thin foil wall (12-50 µm Mylar or Kapton, 0.4-0.8° per track), or tracking layers inside the
  vacuum (thin silicon or straws).
- At 1 µA and 1 MeV the beam power is 1 W. ATOMKI ran 1 µA on 10 µm Al strips and Hanoi used 1 µm Ni. MEG II chose
  25 µm copper for 10 µA. A 1 µA beam does not need the copper.
- The external-conversion rate is proportional to the material seen by the γ rays within the region that the
  vertex cut accepts. A magnetic spectrometer with a vertex resolution of about 1 mm rejects conversions in the
  wall if the wall is more than a few millimetres from the target. This is how the Melbourne design reaches below
  0.1 %.

---

## 9. G. Published or proposed "ideal" X17 detector concepts

- **Community report** [X17-CR] (EPJC 83, 230, 2023): Section 2 describes ATOMKI, MEG II, the CTU Prague TPC
  spectrometer, the n_TOF proposal and the LNL plastic clover array. The report does not contain a
  design study of an optimal detector. It states the aims: an improved mass resolution and a larger angular
  acceptance (MEG II), 95 % of 4π (Montreal), 1 % mass resolution (LNL clover array, in vacuum, angular
  resolution below 1°). The arXiv number of the report: I could not confirm it. arXiv:2212.06453 is a different
  paper (Barducci and Toni, "An updated view on the ATOMKI nuclear anomalies").
- **Melbourne/ANU TPC** [Melb]: a dedicated small solenoid (40 cm bore, up to 0.4 T) with a He/CO2 TPC and a
  50 µm Mylar target chamber. Simulated mass resolution 0.10 MeV, acceptance 17 %. This is the closest to a
  no-compromise design. The 2024 review by the ATOMKI group repeats these numbers [Kra24].
- **MEG II** [MEG-X17]: an existing large spectrometer used at 15 % field. It is not optimised for 8 MeV leptons.
- **CTU Prague COPE** [X17-CR][CTU-26]: compact, permanent-magnet toroid, argon-based TPC.
- **Montreal** [Montreal]: 95 % of 4π, no field, MWPC angular resolution of about 2° FWHM, 0.8 mm carbon-fibre
  pipe. Expected rates at 2 µA: 9 X17 per hour and 15 IPC per hour in the region near 140°. Status in May 2026:
  commissioning, 8Be data planned for June 2026, analysis blinded [Corliss26, slides]. Result: not found.
- **n_TOF** [Kra24]: two TPC arms with scintillator slabs, tested at ATOMKI with 7Li(p,e+e−)8Be.
- **Accelerator searches** with a boosted X17 use different technology and are not models for this detector:
  PADME (BGO calorimeter, energy scan) [PADME], PRad at JLab (PbWO4 calorimeter and GEMs, no magnet, running
  expected from July 2026 [Corliss26]) [PRad], DarkLight at the ARIEL e-linac (two dipole spectrometers for the
  10-20 MeV mass range at 30-50 MeV beam energy) [DarkLight], Mu3e (dark photons of 10-80 MeV in muon decays)
  [X17-CR].
- A dedicated white paper on an optimal nuclear-reaction X17 spectrometer: not found.

---

## 10. Comparison of the options

**Table 8. Summary. "Est." marks my estimate from Section 2.**

| Technology | Material before or per measurement | σp/p or σE/E at about 8 MeV | Angle per track at 8.5 MeV | Pair mass σ at 17 MeV | Rate capability | Built by | Cost |
|---|---|---|---|---|---|---|---|
| MEG II CDCH at 0.19 T | 400 µm CF + 14 cm air (+25 µm Cu); 1.58×10⁻³ X0 per turn in the chamber | est. 4.7 % (from 0.58 MeV on the sum) | 5.6° on the opening angle (measured) | 504 keV simulated; est. 0.6 MeV from the measured resolutions | 35 Hz trigger at 10 µA | MEG II | not found |
| Mu3e HV-MAPS, 1 T | 0.115 % X0 per layer, in helium | 0.2 MeV/c average for 10-53 MeV/c; est. 2.5 % if scaled to 8.5 MeV/c and 0.28 T | est. 2.3° (one layer) | not found | 10⁸ muon stops/s | Mu3e | not found |
| ITS3 bent MAPS | 0.086 % X0 per layer | est. 2 % in a recurl geometry | est. 2.0° | not found | LHC rates | ALICE | not found |
| He/CO2 TPC in 0.25-0.4 T (Melbourne) | 50 µm Mylar + gas (X0 = 1500 m) | est. 0.8-1.3 % | est. 1.0° | 100 keV simulated; est. 100-170 keV | 35 µs drift; pair rates of Hz are no problem | proposal; "constructed under contract by CERN" | not stated |
| Ar/CO2 TPC with permanent magnets (CTU) | Timepix3 + pipe + MWPC | 7 % expected; below 1 % in an idealised simulation | 3° expected | not stated | | CTU Prague, in construction | not found |
| Field-free TPC (HARPO type, argon 2.1 bar) | gas, X0 = 56 m | none | 3.9° (their formula) | none | 65 Hz recorded | LLR/CEA | not found |
| Plastic ΔE-E with DSSD or MWPC (ATOMKI) | 0.8-1 mm CF + 500 µm Si | 5.2 % FWHM at 17.6 MeV (sum) | 7° FWHM simulated on the correlation angle | not stated | 150 Hz per scintillator | ATOMKI, Hanoi | small |
| Cylindrical MWPC + bars (Montreal) | 0.8 mm CF + Rohacell | 7 %/√E estimated | 2° FWHM from the MWPC, without scattering | not stated | | Montreal (DAPHNE parts) | small (re-used) |
| Straws in vacuum (NA62, Mu2e, COMET type) | est. 0.01 % X0 per straw, no window | not found at 8 MeV | est. below 1° | not found | high | NA62, Mu2e, COMET | not found |

Rate capability is not a selection criterion here. The Montreal estimate of 9 X17 per hour at 2 µA and 95 % of 4π
[Montreal] corresponds to about 430 γ rays of 18 MeV per second and about 2 IPC pairs per second (my calculation
with their branching ratios). Every technology above can take this rate. The low-energy γ and proton rates on the
innermost layer are the real constraint, and I found no number for them.

---

## 11. What the literature implies for an ideal detector (my inference)

1. **Measure the momentum in a He-based gas, in a weak solenoid field.** With B = 0.3-0.5 T and 0.2-0.3 m of track
   in He/CO2 or He/isobutane 90:10, the multiple-scattering limit is 0.5-0.9 % per track (Table 3). This gives
   60-110 keV on the mass. A silicon tracker gives 2-3 % at best.
2. **Fix the direction before any thick material.** With a backing of 1 µm, a wall of 12-50 µm Mylar and helium
   gas, the single-track angle is 0.5-1.0° and the mass contribution is 40-75 keV. A 0.8 mm carbon-fibre pipe
   alone gives 4°, which is 300 keV.
3. **The total is then about 80-130 keV (0.5-0.8 %).** This is five times better than MEG II achieved in 2023 and
   it agrees with the 0.10 MeV simulated for the Melbourne TPC.
4. **The field also provides the charge sign and a vertex.** The charge sign removes same-sign fake pairs. The
   vertex removes external conversions in the wall. A through-going cosmic muon has a momentum far above 15 MeV/c
   and is rejected by its curvature. No source quotes a cosmic rejection factor for a magnetic set-up: not found.
5. **Use plastic scintillator outside the tracker** for the trigger, the time zero and an energy cross-check. An
   aerogel Cherenkov layer is an option for a trigger that is blind to protons, neutrons and 478 keV γ rays.
6. **Keep copper, tantalum and thick aluminium away from the target.** External conversion scales with Z².
7. **Open points that need a simulation, not a literature search:** the best field value (acceptance for 5.6 MeV
   leptons against resolution for 12.5 MeV leptons), the minimum inner radius set by the proton and low-energy γ
   rate, the effect of non-Gaussian scattering tails on the mass line shape, and the beam-spot size.

---

## 12. Not found

- Pair mass resolution of MEG II from data (only the angle and energy-sum resolutions are published).
- Pair mass resolution or X17 acceptance of Mu3e for a 17 MeV pair.
- Cost of any of the detectors (MEG II CDCH, Mu3e tracker and magnet, ITS2/ITS3, Melbourne TPC).
- Momentum resolution at 8 MeV/c for any silicon tracker, straw tracker or the TWIST chambers.
- Efficiency and resolution of PEPSI, APEX and EPOS (only abstracts were accessible).
- Measured resolution at about 8 MeV electrons for liquid scintillator, BaF2, CsI(Tl) and lead glass.
- Numerical backscatter coefficients at 8 MeV (Tabata's values are in figures of a paywalled paper).
- Any use of aerogel, quartz or lead-glass Cherenkov counters for MeV leptons in a pair spectrometer.
- An optical-readout TPC, a low-pressure helium TPC or the AT-TPC used for MeV e+e− pairs.
- External-conversion fraction for Montreal and CTU.
- A result from Montreal, and a confirmation that the 2026 MEG II run took place.
- Status of the Melbourne TPC after 2023.
- The arXiv number of the community report.
- The full text of the n_TOF set-up paper (Gustavino et al., NIM A 2024).

---

## 13. References

Sources read in full text unless noted.

- [MEG-X17] MEG II collaboration, "Search for the X17 particle in 7Li(p,e+e−)8Be processes with the MEG II
  detector", arXiv:2411.07994; Eur. Phys. J. C 85, 763 (2025).
- [MEG-design] MEG II collaboration, "The design of the MEG II experiment", arXiv:1801.04688.
- [MEG-op] MEG II collaboration, "Operation and performance of the MEG II detector", arXiv:2310.11902.
- [MEG-ICHEP24] A. Papa, "Status of the X17 search with the MEG II apparatus", ICHEP 2024 slides,
  indico.cern.ch/event/1291157/contributions/5887844 (slides, not a paper).
- [Ignatov26] F. Ignatov, "MEG-2 and future μ→eγ", Liverpool muon group meeting, 23 February 2026 (slides).
- [Corliss26] R. Corliss, "X17: reports, explanations, and other searches", DarkLight collaboration meeting,
  19 May 2026 (slides summarising the ECT* X17 2026 workshop; secondary source).
- [X17-CR] D.S.M. Alves et al., "Shedding light on X17: community report", Eur. Phys. J. C 83, 230 (2023),
  doi:10.1140/epjc/s10052-023-11271-x.
- [Mu3e-TDR] Mu3e collaboration, "Technical design of the phase I Mu3e experiment", arXiv:2009.11690.
- [ALICE-LS2] ALICE collaboration, "ALICE upgrades during the LHC Long Shutdown 2", arXiv:2302.01238.
- [ITS3-bent] ALICE ITS project, "First demonstration of in-beam performance of bent Monolithic Active Pixel
  Sensors", arXiv:2105.13000.
- [ITS3-26] N. Bouchhara for ALICE, "Overview of the ALICE ITS3 upgrade", arXiv:2606.08042; see also
  arXiv:2512.08748.
- [TWIST] R.S. Henderson et al., "Precision planar drift chambers and cradle for the TWIST muon decay
  spectrometer", arXiv:hep-ex/0409066.
- [NA62] NA62 collaboration, "The beam and detector of the NA62 experiment at CERN", arXiv:1703.08501.
- [Mu2e] Mu2e collaboration, "Mu2e Technical Design Report", arXiv:1501.05241.
- [COMET] COMET collaboration, "COMET Phase-I Technical Design Report", arXiv:1812.09018.
- [HARPO] P. Gros et al., "Performance measurement of HARPO: a time projection chamber as a gamma-ray telescope
  and polarimeter", arXiv:1706.06483.
- [Bernard13] D. Bernard, "TPC in γ-ray astronomy above pair-creation threshold", arXiv:1211.1534; see also
  arXiv:1210.4399.
- [Melb] M. Sevior et al., "A Time Projection Chamber to search for feebly interacting bosons via proton induced
  nuclear reactions", arXiv:2302.13281.
- [CTU-26] M. Vavřík et al., "Track and energy reconstruction algorithms for a time projection chamber with
  orthogonal fields", arXiv:2606.18821. Timepix3 angle measurements: B. Ali et al., arXiv:2411.19081 (not read in
  detail).
- [CYGNO] F.D. Amaro et al., "The CYGNO experiment", arXiv:2202.05480.
- [Montreal] G. Azuelos et al., "Status of the X17 search in Montreal", arXiv:2211.11900.
- [Gul16] J. Gulyás et al., "A pair spectrometer for measuring multipolarities of energetic nuclear transitions",
  arXiv:1504.00489; NIM A 808, 21 (2016).
- [Kra16] A.J. Krasznahorkay et al., arXiv:1504.01527; Phys. Rev. Lett. 116, 042501 (2016).
- [Kra21] A.J. Krasznahorkay et al., "A new anomaly observed in 4He ...", arXiv:2104.10075.
- [Kra22] A.J. Krasznahorkay et al., "New anomaly observed in 12C ...", arXiv:2209.10795.
- [Kra23] A.J. Krasznahorkay et al., "Observation of the X17 anomaly in the decay of the Giant Dipole Resonance of
  8Be", arXiv:2308.06473.
- [Kra24] A.J. Krasznahorkay et al., "An update on the hypothetical X17 particle", arXiv:2409.16300.
- [Anh24] Tran The Anh et al., "Checking the 8Be anomaly with a two-arm electron positron pair spectrometer",
  arXiv:2401.11676.
- [Sti04] K.E. Stiebing et al., "A multi-detector array for high energy nuclear e+e− pair spectroscopy",
  arXiv:nucl-ex/0311002; J. Phys. G 30, 165 (2004).
- [Super-e] T.K. Eriksen et al., "Improved precision on the experimental E0 decay branching ratio of the Hoyle
  state", arXiv:2007.15374.
- [ORANGE] ORANGE collaboration, "First energy and angle differential measurements of e+e− pairs emitted by
  internal pair conversion of excited heavy nuclei", arXiv:nucl-ex/9704007.
- [APEX] I. Ahmad et al., "A solenoidal spectrometer for positron-electron pairs produced in heavy-ion
  collisions", NIM A 370, 539 (1996), doi:10.1016/0168-9002(95)00829-2 (abstract only).
- [PEPSI] A. Buda et al., "A 4π dilepton spectrometer: PEPSI", NIM A 335, 479 (1993),
  doi:10.1016/0168-9002(93)91233-D (abstract only).
- [LYSO] O. Beesley et al., "Measurements of a LYSO crystal array from threshold to 100 MeV", arXiv:2409.14691.
- [LaBr3] A. Giaz et al., "Characterization of large volume 3.5"×8" LaBr3:Ce detectors", arXiv:1308.6085.
- [SuperNEMO] A.S. Barabash et al., "Calorimeter development for the SuperNEMO double beta decay experiment",
  arXiv:1707.06823.
- [PADME] PADME collaboration, "Search for a new 17 MeV resonance via e+e− annihilation with the PADME
  experiment", arXiv:2505.24797.
- [PRad] A. Gasparian et al., "A direct detection search for hidden sector new particles in the 3-60 MeV mass
  range", arXiv:2108.13276.
- [DarkLight] DarkLight collaboration, "Searching for new physics with DarkLight at the ARIEL electron-linac",
  arXiv:2208.04120.
- [GCD] H.W. Herrmann et al., "Extended performance gas Cherenkov detector for gamma-ray detection in high-energy
  density experiments", Rev. Sci. Instrum. 85, 11E124 (2014), OSTI 1244530 (search summary of the abstract).
- [PG-Cher] "A high sensitivity Cherenkov detector for prompt gamma timing and time imaging", arXiv:2309.03612
  (search summary).
- [ESTAR] NIST ESTAR database, stopping power and range tables for electrons,
  physics.nist.gov/PhysRefData/Star/Text/ESTAR.html (queried 4 December 2026).
- [Tabata] T. Tabata, "Backscattering of electrons from 3.2 to 14 MeV", Phys. Rev. 162, 336 (1967) (not
  accessible).
- [Kahane] S. Kahane, "Backscattering of MeV electrons. An analysis of Tabata's experiment with Geant4",
  arXiv:2201.07688.
- [PDG] Particle Data Group, Review of Particle Physics, sections "Passage of particles through matter" (Highland
  formula) and "Particle detectors at accelerators" (momentum resolution in a uniform field).
