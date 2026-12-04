# 03 — Other reactions and other methods to test the X17 hypothesis

Literature search, 4 December 2026. Scope: every way other than "detect the e+e− pair from 7Li(p,e+e−)8Be and
histogram the opening angle" to ask whether a ~17 MeV boson comes out of nuclear transitions.

**How to read this report.**

- A number with a reference in square brackets was read in that source during this search.
- "(from memory)" marks a reference or number that I know but did not re-open in this search. It should be checked before it is used in a proposal.
- "**Own estimate**" marks a number that I calculated here. It is not from the literature.
- "**Not found**" means that I searched and found nothing. It does not prove that nothing exists.
- "**UNEXPLORED**" flags an idea for which I found no publication, proposal or talk.
- Search tools: web search, the arXiv API (title, abstract and comment fields only, so a method mentioned only in the body of a paper is not found this way), and the full text of about 45 papers and 6 slide decks. Several NIM A / EPJ A papers (ERNA, EXOTIC) are behind a paywall and were not read.

Kinematic inputs used throughout (**own estimate**, from atomic masses): for 7Li(p,γ)8Be the Q-value is 17.255 MeV [TUNL8].
A proton energy of 1.03 MeV gives an excitation energy of 18.156 MeV. A proton energy of 1.10 MeV gives 18.217 MeV.
In inverse kinematics the same two cases need a 7Li beam of 7.13 MeV (1.02 MeV/u) and 7.65 MeV (1.09 MeV/u).

---

## 0. Short answers

1. **Inverse kinematics with recoil (missing-mass) reconstruction.** I found no proposal and no experiment that does this for X17 or for any light boson in a nuclear transition. The closest precedents are (i) the Aarhus measurements that reconstruct the γ-ray energy of 7Li(p,γ)αα and 11B(p,3α)γ from the charged particles alone, in normal kinematics, and (ii) one sentence in Chen, McKeen and Pospelov (2019) that suggests detecting the 3He in coincidence in D + p → 3He + X. Recoil separators cannot be used for 8Be, because the two α particles open to ±120 mrad and the separators accept ±20 to ±40 mrad. Recoil separators could be used for 12C from 11B + p, but the yield of X17 recoils per beam ion is about 10⁻¹⁶ (own estimate), which is at or beyond the best published beam suppression. **UNEXPLORED**, with two real obstacles: the tail of the γ0 recoil peak and the irreducible e+e− pair continuum.
2. **X17 → γγ.** ATOMKI has done it. A 3H(p,γγ)4He search was published in 2019 [Nagy19]. ATOMKI slides of May 2026 show a preliminary 7Li(p,γγ)8Be measurement with LaBr3 detectors and a claimed double-γ branching ratio of 1.5×10⁻⁵ [Kra26]. This is a new, unpublished claim. Two photons are forbidden for any spin-1 particle and are a ~1 % or much smaller branch for a pseudoscalar.
3. **Other reactions.** 11B(p,e+e−)12C, 3H(p,e+e−)4He, 3He(n,e+e−)4He and the 8Be giant dipole resonance are done or running. d(p,e+e−)3He at 18–30 MeV is calculated and planned (New JEDI at SPIRAL2). Feng et al. named 10B (19.3 MeV) and 10Be (17.79 MeV). I found no X17 proposal for deuteron-induced reactions, for 15N(p,γ)16O or for 3He-induced reactions.
4. **Particle-tagged population of the 18.15 MeV state.** Not found as a proposal. It is not viable for the 18.15 MeV state, because that state decays to the ground state by γ emission only 1.4×10⁻⁵ of the time [Feng16], and proton capture already forms the state with a peak cross section of about 1.2 b (own estimate), which no transfer reaction can match.
5. **Wider picture.** The anomaly is neither confirmed nor excluded. MEG II is a null result that is compatible with ATOMKI at 1.5σ. PADME Run III has an excess at 16.90 MeV with a global significance of 1.8 ± 0.2σ. FASER (November 2026) closed the low-coupling window for a vector X17. The theory papers find every single-particle interpretation in tension with at least one data set.
6. **Open search.** The strongest "different in kind" handles I found in the literature are the beam-energy dependence, the out-of-plane pair distribution, the γγ channel, the decay length, and production on a quasi-free neutron with a photon beam. I found nothing on polarised beams.

---

## 1. Inverse kinematics and recoil (missing-mass) method

### 1.1 The idea in numbers (own estimate)

We send a 7Li beam onto hydrogen. The 8Be* moves forward with the centre-of-mass velocity. If the 8Be* emits one neutral
particle and ends in the 8Be ground state, then the 8Be ground state carries the recoil momentum of that particle. The 8Be
ground state decays into two α particles with a relative energy of 91.8 keV [TUNL8]. The sum of the two α momenta therefore
gives the recoil momentum, whatever the emitted particle decays to.

| Quantity (own estimate) | Ep = 1.03 MeV equivalent | Comment |
|---|---|---|
| 7Li beam energy | 7.13 MeV (1.02 MeV/u) | 7.65 MeV for the Ep = 1.10 MeV case |
| Beam momentum, velocity of 8Be* | 305 MeV/c, β = 0.041 | |
| Recoil momentum for γ0 | 18.13 MeV/c | recoil energy in the centre of mass 22 keV |
| Recoil momentum for X17 (16.85 MeV) | 6.74 MeV/c | 6.9 MeV/c at Ep = 1.10 MeV; recoil energy 3.0 keV |
| 8Be direction cone | ±59 mrad (γ0), ±22 mrad (X17) | |
| 8Be longitudinal momentum spread | ±5.9 % (γ0), ±2.2 % (X17) | |
| Each α in the 8Be frame | 18.5 MeV/c | from the 91.8 keV breakup |
| Each α in the laboratory | 153 MeV/c, 3.1 ± 0.8 MeV | half-cone of the pair ±121 mrad (7°) |
| Magnetic rigidity p/q | α: 76 MeV/c per charge; 7Li3+: 102 | a dipole separates the α particles from the beam |
| Missing-mass Jacobian at the X17 | dm/dp = p/m = 0.40 | 1 MeV/c of recoil resolution is 0.4 MeV of missing mass |

Three consequences follow.

1. The two-body recoil momentum is a single value. The γ0 events lie on a sphere of radius 18.1 MeV/c in the centre of mass and the X17 events lie on a sphere of radius 6.7 MeV/c. The two spheres are 11.4 MeV/c apart. The transverse momentum alone does not separate them, because 7 % of isotropic γ0 events have a transverse recoil below 6.7 MeV/c. The longitudinal momentum must be measured as well. This means that each α energy must be known to about 0.5 % (15 keV) and each α angle to about 3 mrad.
2. Requiring a relative energy of 92 keV between the two α particles selects the 8Be ground state. The transition to the broad 3.03 MeV state (γ1) and the direct 7Li(p,α)α reaction (Q = 17.35 MeV) give α pairs with MeV-scale relative energies. Any event with a 8Be ground state must have emitted something that carries 17–18 MeV. The irreducible backgrounds are therefore only (i) the tail of the γ0 peak, which is 1.7×10⁵ times larger than a signal with ΓX/Γγ = 6×10⁻⁶, and (ii) internal pair creation, which has the same nuclear final state and a continuous pair mass.
3. The target must be thin and windowless. I estimate that a 7 MeV 7Li ion loses about 10 keV per 10¹⁸ H atoms/cm² (rough scaling of proton stopping). A jet of 10¹⁸ atoms/cm² therefore does not spoil the longitudinal resolution. With a resonant γ0 cross section of about 17 µb (own estimate from Γγ0 = 1.9 eV and Γ = 138 keV [Alves20, Feng16]) and a 1 particle-µA beam, the γ0 rate is about 100 per second and the X17 rate is about 55 per day before acceptance. At 100 particle-nA it is about 5 per day.

### 1.2 (a) Has it been proposed or done?

**For X17: not found. UNEXPLORED.** The arXiv API returns no paper whose title or abstract combines X17 or ATOMKI with
"inverse kinematics", "missing mass", "recoil", "storage ring" or "transfer". The two reviews of 2026 [Serao26, Feng26],
the ATOMKI overview of experiments [Kra24], the 2026 ECT* workshop programme [ECT26] and the DarkLight survey of
searches [DL26] do not list such an experiment.

Related work that I did find:

- **γ energy from the charged particles alone (Aarhus).** Munch et al. measured 7Li(p,γ)αα at 441 keV by detecting the two α particles in silicon strip detectors and taking the γ energy as the missing energy. The spectrum is "practically background free" from 1 to 17 MeV of 8Be excitation [Munch18]. The method needs a low-energy cut of 1 MeV on the α particles, so in normal kinematics the 8Be ground state (46 keV per α) cannot be seen. The authors suggest the same measurement on the 18.15 MeV state. The same group measured 11B(p,3α)γ at Ep = 0.5–2.7 MeV with three α particles and missing energy [Kirs20]. These are the direct technical precedents. Inverse kinematics is what would make the ground-state transition visible.
- **3He tag in D + p.** Chen, McKeen and Pospelov propose D + p → 3He + X with 20–40 MeV protons and write that the background from p–D scattering "could be circumvented if the final state 3He is detected in coincidence with electrons and positrons" [CMP19]. This is a recoil tag, not a missing-mass search.
- **Missing-mass searches in particle physics.** The inclusive idea exists for dark photons: e+e− → γA′ with a missing-mass spectrum at VEPP-3 and in the original PADME programme [Feng16, §IX], and missing momentum at LDMX [DL26]. None uses a nuclear transition.
- **Recoil-ion spectroscopy for invisible particles in nuclear decay.** The method exists for sterile neutrinos. BeEST measures the 7Li recoil from 7Be electron capture in superconducting tunnel junctions (Friedrich et al., PRL 126, 021803 (2021), from memory; recent sensor work [BeEST25]). HUNTER reconstructs the missing mass in 131Cs electron capture with a magneto-optical trap and reaction-microscope spectrometers (Martoff et al., Quantum Sci. Technol. 6, 024008 (2021), from memory). TRINAT searched for massive particles with the recoil of trapped 38mK (Trinczek et al., PRL 90, 012501 (2003), from memory). I found no application of these techniques to MeV bosons from particle-unbound states.
- **Old axion searches in nuclear transitions.** Calaprice et al. searched for axion emission from the 15.1 and 12.7 MeV states of 12C (Phys. Rev. D 20, 2708 (1979)) [Cal79]. The abstract says that the experiment was sensitive to axions that decay to e+e−. I could not open the paper, so I cannot say how the states were populated.

### 1.3 (b) What recoil separators achieve

A recoil separator accepts the heavy product of a capture reaction in a narrow forward cone and rejects the beam. The
table collects the published numbers.

| Separator | Angular acceptance | Energy acceptance | Beam suppression | Windowless target | References |
|---|---|---|---|---|---|
| DRAGON (TRIUMF) | ±21 mrad maximum; design ±20 (horizontal) / ±25 (vertical) mrad | velocity ±2 % (energy about ±4 %) | 10⁻⁸ to 10⁻¹³, typically 10⁻⁹–10⁻¹⁰ at low energy, separator alone | extended recirculating H2 or He cell; 5 Torr gave 1.97(4)×10¹⁸ atoms/cm² of He | [Psal20, DAur02, Berg18] |
| ERNA (Bochum, now CIRCE Caserta) | **not found** as a number (measured in Rogalla et al., NIM A 513, 573 (2003), not read) | **not found** as a number | 10¹⁰–10¹⁵; measured 12C leak 4×10⁻¹¹ to 2×10⁻¹³, total better than 5×10⁻¹⁴ with detectors | extended 4He 4.21(14)×10¹⁷ and 0.54(3)×10¹⁸ atoms/cm²; extended 3He, extended H2 and a 4He jet exist | [Brog19, Sch05, DiLeva17] |
| St. George (Notre Dame) | ±40 mrad | ±8 % (verified with beams) | not quantified in the source read | HIPPO He jet, about 10¹⁷ atoms/cm² | [Meis17] |
| SECAR (FRIB) | ±25 mrad | ±3.1 % | design 10⁻¹³, plus about 10⁻⁴ from detectors | JENSA jet, up to 1×10¹⁹ atoms/cm² of hydrogen | [Berg18] |

Further details that matter here.

- St. George is limited to an electric rigidity of 5.7 MV and a magnetic rigidity of 0.1–0.45 T m [Meis17]. SECAR is designed for 0.8 T m and 19 MV [Berg18].
- ERNA measured 7Be(p,γ)8B in inverse kinematics with a radioactive 7Be beam and a windowless H2 target, first at Ecm ≈ 812 keV (EPJ A 54, 92 (2018)) and then at Ecm = 376–819 keV (search summaries of the 2018 and 2022 papers; H2 target thickness **not found**). The H2 target profile was measured with the 7Li(p,p′)7Li* reaction (abstract of EPJ A 49, 80 (2013)). This means that a 7Li beam of a few MeV has already been run on a windowless H2 target at CIRCE. This is my inference from the abstracts; the beam energy and intensity were **not found**.
- Momentum resolution at the focal plane: **not found** for any of the four. They are built for transmission and rejection, and the recoil is identified by energy loss, time of flight or a coincident γ ray. SECAR quotes a mass resolving power of about 750 [Berg18].

**What this means for 8Be (own assessment).** The two α particles from the 8Be ground state open to ±121 mrad and
arrive as two separate ions of mass 4. A recoil separator with ±20 to ±40 mrad acceptance does not transmit them
together. Recoil separators are therefore the wrong tool for 7Li + p. The right tools are a jet target with silicon
strip detectors at forward angles, or a large-acceptance magnetic spectrometer that separates the α particles
(76 MeV/c per charge) from the 7Li3+ beam (102 MeV/c per charge).

### 1.4 (c) The same idea for 11B(p,X)12C and for 4He

**11B + p → 12C + X (own estimate).** The 17.23 MeV state needs Ep = 1.39 MeV, which is a 11B beam of 15.2 MeV
(558 MeV/c). The 12C recoil is bound, so this is the standard recoil-separator case. The γ0 recoil is 17.2 MeV/c, which
gives a cone of ±31 mrad and a momentum spread of ±3.1 %. An X17 of 16.85 MeV gives 3.6 MeV/c, a cone of ±6.4 mrad and
±0.64 % in momentum. A separator with a small entrance aperture and a narrow momentum window would pass the X17 recoils
and reject the γ0 recoils, including the cascade through the 4.44 MeV state, whose two kicks sum to between 8 and
17 MeV/c. The obstacle is the yield. The capture cross section to the ground state at the 17.23 MeV state is at most
about 32 µb × Γp/Γ (own estimate from Γγ0 = 44 eV and Γ = 1.15 MeV [BT23]; a measured value was **not found**). With
10¹⁸ atoms/cm² and BX = 3.6×10⁻⁶ [Kra22] the number of X17 recoils per beam ion is about 10⁻¹⁶. The best separators reach
10⁻¹³ alone, and the SECAR design goal with detector identification is about 10⁻¹⁷ [Berg18]. The recoil differs from the beam by one mass unit and
has almost the same velocity, so leaked 11B and any 12C contamination of the beam land in the signal window.
**Not found in the literature. UNEXPLORED, and at the limit of what recoil separators can do.**

**3H(p,X)4He and 3He(n,X)4He.** In normal kinematics the 4He recoil from a 20 MeV photon has about 56 keV (own
estimate), which does not leave a solid tritium target. Inverse kinematics would need a tritium beam on hydrogen.
**Not found** as a proposal in any form.

### 1.5 (d) EXOTIC and other LNL instruments

EXOTIC produces light radioactive beams in flight with inverse-kinematics reactions on a gas target at the XTU Tandem.

| Item | Value | Reference |
|---|---|---|
| Reaction for 7Be | p(7Li,7Be)n, Q = −1.64 MeV | [Mazz24] |
| Primary beam, standard | 7Li at 34.2 MeV, about 100 pnA | search summary of Mazzocco et al. (EPJ Web Conf. 2014); not read in full |
| Primary beam, 2024 run | 7Li3+ at 48 MeV, 1–35 pnA | search summary of [Mazz24] |
| Gas target | cell filled with H2, D2 or 3He up to 1.2 bar, at 300 K or 90 K; 1 bar of H2 at −184 °C; thickness 1.35 mg/cm² | search summaries (thesis and proceedings), [Mazz24] |
| Cell windows | Havar foils of about 2 µm (from memory; verify in Farinon et al., NIM B 266, 4097 (2008)) | not verified |
| 7Be secondary beam | 22.0 ± 0.4 MeV, 2×10⁵ pps, 99 % purity in one run; about 42 MeV in 2024; the facility table lists 2.5–6 MeV/u, 10⁶ pps, 99 % | search summaries, [Mazz24] |
| Separator | first quadrupole triplet, 30° dipole, Wien filter, second quadrupole triplet | [Mazz24] |
| Angular and momentum acceptance | **not found** | (in Mazzocco et al., NIM B 317, 223 (2013), not read) |

EXOTIC as it stands does not fit the recoil idea, for three reasons (own assessment). The primary beam energies are 34
to 48 MeV, a factor of 5 to 7 above what is needed. The neutron-producing reaction p(7Li,n)7Be has a threshold near
13.1 MeV of 7Li energy, so at 7–8 MeV it is closed, and EXOTIC is built around it. The gas cell has metal windows. A
7.1 MeV 7Li ion would lose roughly 2 MeV in a 2 µm Havar window (own estimate), and the 3 MeV α particles would straggle
in the exit window.

**Does LNL deliver 7Li at 7–8 MeV? Not found. (ask)** The XTU Tandem has a 14 MV terminal and a negative-ion source
[LNLacc]. A tandem gives E = (1 + q)V, so 7.1–7.7 MeV needs a terminal voltage of only 1.8–1.9 MV for charge state 3+
or 2.4–2.6 MV for 2+. Whether the XTU runs stably and with useful transmission at 2–2.5 MV is a question for the LNL
accelerator group. The CN is a single-ended Van de Graaff for light ions with up to 6 MV on the terminal [LNLacc], and
an LNL presentation lists 1H+ and 4He+ at 0.2–5.5 MeV; I found no statement that the CN accelerates lithium. The AN2000
has a 2 MV terminal [LNLacc]. ALPI and PIAVE give about 10 MeV/u [LNLacc], which is too high. SPES is an ISOL facility
for neutron-rich beams and has no role here.

**PRISMA.** PRISMA is the large-acceptance magnetic spectrometer at the Tandem. Its solid angle is about 80 msr and its
momentum acceptance about ±10 % (from memory, Stefanini et al., Nucl. Phys. A 701, 217c (2002); verify). An acceptance of
this size would hold one or both α particles. Whether PRISMA can be placed at 0° with a gas-jet target was **not found**.

---

## 2. Other X17 decay channels in the same reaction

### 2.1 X17 → γγ

**Experiments in nuclear transitions.**

- **3H(p,γγ)4He, ATOMKI, 2019.** Nagy et al. report the first search for the γγ decay of X17 created in a nuclear transition, with 1 MeV protons on a 3 mg/cm² tritiated titanium target, aimed at the 0− state at 21.01 MeV, and a comparison with 3He(n,γγ)4He [Nagy19]. The numerical limit was **not found** (only the abstract and figure captions were available).
- **7Li(p,γγ)8Be, ATOMKI, preliminary 2026.** Krasznahorkay's slides of May 2026 describe γγ coincidences from the 17.6 and 18.15 MeV resonances with 3″×3″ LaBr3 detectors (resolution better than 0.5 % at 18 MeV), about 10¹⁰ events, and the ratio of the angular correlations at Ep = 1100 keV and 450 keV. The main background is γ rays that scatter from one detector into another. It is reduced with a 0.6 ns time window. The slides give a "preliminary branching ratio (1.5×10⁻⁵) for the double γ-decay", which the authors call comparable to the e+e− branch (6×10⁻⁶), consistent with the Dubna result and in favour of a pseudoscalar [Kra26]. This is a conference slide. There is no paper.
- **Any other 7Li(p,γγ) or 3H(p,γγ) experiment: not found.**

**Dubna.** Abraamyan et al. report structures at about 17 and 38 MeV/c² in the γγ invariant-mass spectra of dC, pC and
dCu collisions at 2.75, 5.5 and 3.83 GeV/c per nucleon, measured with the PHOTON-2 lead-glass spectrometer at the
Nuclotron [Abr23]. The ATOMKI overview quotes a significance above 6σ for the 17 MeV structure and 32 lead-glass
modules at 3 m [Kra24]. It is a re-analysis of older data with a mixed-event background [DL26]. No independent
confirmation was found.

**Double-γ decay as a Standard Model background.** The measured double-γ branch of the 662 keV transition in 137Ba,
relative to single-γ decay, is 2.05(37)×10⁻⁶ (Walz et al., Nature 526, 406 (2015), from memory) and 2.62(30)×10⁻⁶
(Söderström et al., Nat. Commun. 11, 3242 (2020)) [search summary]. A two-photon decay of 72Ge has also been measured
[Frei23]. A prediction or measurement of the double-γ branch of an 18 MeV M1 transition was **not found**. If the
137Ba value were typical, the Standard Model double-γ rate would be of the same order as the X17 signal (6×10⁻⁶), so a
γγ search needs the invariant mass of the photon pair and cannot rely on counting. This last sentence is my inference.

**Theory.**

- **Vector or axial vector.** A massive spin-1 particle cannot decay to two photons (Landau–Yang theorem). A vector can decay to three photons, but I found no calculation for X17 and the rate is negligible next to e+e−.
- **Pseudoscalar with Higgs-like Yukawa couplings.** Ellwanger and Moretti find a branching fraction of about 99 % to e+e− and about 1 % to γγ [EM16].
- **MeV QCD axion ("piophobic").** Alves and Weiner, and Alves, give Br(a → γγ) of order 10⁻⁷ times model factors, and call the mode "highly suppressed" [Alves20].
- **Pure photon coupling.** Feng et al. note that for a 17 MeV axion-like particle all values of the photon coupling between (10¹⁸ GeV)⁻¹ and (10 GeV)⁻¹ are excluded [Feng16].

A γγ branching ratio of 1.5×10⁻⁵, larger than the e+e− signal, is therefore not what any of these models predicts
(my reading). If ATOMKI publishes it, a γ calorimeter around a 7Li(p,γ) target is a direct and cheap test.

### 2.2 X17 → invisible

- **Vector models.** The neutrino coupling must be strongly suppressed. The FASER paper quotes εν < 3×10⁻⁶ for electron neutrinos [FASER26], and Feng et al. build the protophobic model with a suppressed neutrino coupling [Feng16]. With εe ≈ 6×10⁻⁴ this gives Br(X → νν̄) of order 10⁻⁵ or less (**own estimate**). An invisible branch in the minimal vector model is negligible.
- **Dark-sector decays.** Models in which X17 also decays to dark states exist, for example an inelastic dark-sector cascade with displaced e+e− [Serao26b] and thermal dark-matter models with a 17 MeV mediator [Graz26]. A prediction of the invisible branching ratio for the ATOMKI parameters was **not found**.
- **Experiments.** NA64 searches for invisible decays of bosons produced by electrons [NA64ps]. A nuclear-transition search for an invisible X17 was **not found**. The recoil method of Section 1 would be the first. **UNEXPLORED.**

---

## 3. Other nuclear reactions

Q-values are standard mass-table values quoted from memory and rounded, except where a reference is given.

### 3.1 Reactions already used or planned for X17

| Reaction | State and beam energy | Status for X17 | Cross section and backgrounds | References |
|---|---|---|---|---|
| 7Li(p,e+e−)8Be | 18.15 MeV 1+ (Γ = 138 keV) at Ep = 1.03 MeV; 17.64 MeV 1+ (Γ = 10.7 keV) at 0.441 MeV | ATOMKI (anomaly), Hanoi (anomaly), MEG II (null), Montreal, New JEDI, LNL, Prague, Melbourne | peak σ(γ0+γ1) at 441 keV is 5.9 ± 0.5 mb with γ0 fraction 0.72; resonant σ(γ0) at 1.03 MeV about 17 µb (own estimate); direct E1 capture underneath | [TUNL8, Kra24] |
| 7Li(p,e+e−)8Be off resonance | Ep = 650, 800, 1100 keV | ATOMKI reports the anomaly in direct capture and not at the 441 keV resonance | E1 direct capture | [Sas22] |
| 7Li(p,e+e−)8Be, giant dipole resonance | Ep = 4.0 MeV, Γ = 5.3 MeV | ATOMKI 2023: anomaly at 120° and above 140°, m = 16.95 ± 0.48 MeV | 7Li(p,n) is open above 1.88 MeV, so neutrons and low-energy γ rays are large; I(g.s.)/I(2+) = 0.18 ± 0.02 | [KraGDR] |
| 11B(p,e+e−)12C | 17.23 MeV 1− (Γ = 1.15 MeV, Γγ0 = 44 eV), Ep = 1.5–2.5 MeV | ATOMKI 2022: m = 17.03 ± 0.11 ± 0.20 MeV, BX = 3.6(3)×10⁻⁶, mainly in E1 | measured σ(p,γ0) **not found**; at most about 32 µb × Γp/Γ (own estimate); external pair conversion in the backing; 11B(p,3α) | [Kra22, BT23] |
| 3H(p,e+e−)4He | Ep = 510, 610, 900 keV; Q = 19.8 MeV | ATOMKI: m = 16.94 ± 0.12 ± 0.21 MeV | tritium target; 3H(p,n) threshold near 1.02 MeV (from memory) | [Kra21, CMP19] |
| 3He(n,e+e−)4He | Q = 20.6 MeV, continuous neutron energies | n_TOF proposal INTC-P-727 (2025); expected 76 X17 and 3060 pair-creation events per day, 30 days | 3He cell at 480 bar; neutron-induced background | [nTOF26, CMP19] |
| d(p,e+e−)3He, d(n,e+e−)3H | Q = 5.5 MeV, beams of 18–30 MeV | calculated by Viviani et al. to test the isospin dependence; New JEDI plans protons on CD2 at SPIRAL2 | p–d elastic and breakup background | [Viv25, CMP19, Kra24] |
| π−p → n X | stopped pions | proposed by Chen, McKeen and Pospelov; about 10¹⁰ captures per day at PSI assumed | charge exchange π0 → γγ and its conversion | [CMP19] |
| 10B (19.3 MeV), 10Be (17.79 MeV) | large-energy γ transitions | named by Feng et al. as candidates; Montreal lists 10B, 12C, 4He and the giant dipole resonance as prospects | not evaluated | [Feng16, DL26] |

### 3.2 Reactions asked about for which I found no X17 proposal

| Reaction | Q (MeV) | Finding |
|---|---|---|
| d(d,e+e−)4He | 23.8 | **Not found.** Radiative d + d capture is a nanobarn-scale process (from memory), far below 7Li(p,γ). |
| 6Li(d,γ)8Be | 22.3 | **Not found.** It populates 8Be above 22 MeV, in the giant-resonance region, with strong neutron production from 6Li(d,n). |
| 10B(d,γ)12C | 25.2 | **Not found.** |
| 9Be(3He,γ)12C | 26.3 | **Not found.** |
| 3He(d,γ)5Li, 3H(d,γ)5He | 16.4, 16.7 | **Not found.** The final states are unbound and broad, so the γ line and the pair kinematics are smeared (own remark). |
| 15N(p,e+e−)16O | 12.1 | **Not found.** It needs Ep above about 5 MeV to reach 17 MeV. The TUNL table lists a 16.22 MeV 1(+) and a 17.14 MeV 1(−) T = 1 level [search summary of the A = 16 table]. |
| 14N(p,γ)15O | 7.3 | **Not found.** It would need Ep above 10 MeV. |

The only general guidance in the literature is the sentence of Feng et al.: what is needed is a discrete final state, an
energy release above 17 MeV, and a large production cross section and γ branching fraction [Feng16, §IX].

### 3.3 Calibration lines

- **17.6 MeV (and 14.6 MeV) from 7Li(p,γ)8Be at 441 keV.** MEG II calibrated its xenon calorimeter with this resonance [MEG25]. ATOMKI and Hanoi use the same resonance as the "no anomaly" M1 reference [Kra26].
- **6.05 MeV E0 pair line of 16O from 19F(p,α e+e−)16O.** This is a pure pair line with no γ ray. ATOMKI used it together with the 4.44 MeV E2 line of 12C to validate the pair-spectrometer response (Gulyás et al., NIM A 808, 21 (2016), from memory; verify). The same reaction is a background on fluoride targets: Munch et al. see 19F(p,α)16O in their α coincidences [Munch18], and New JEDI uses several targets to separate the fluorine contribution of LiF [DL26].
- **4.44, 11.7 and 16.1 MeV from 11B(p,γ)12C at the 163 keV resonance, and 12.7 / 15.1 MeV M1 lines of 12C.** These are standard Cockcroft–Walton calibration lines (from memory). The 15.1 MeV state was the subject of the 1979 axion search [Cal79]. It lies below the X17 mass, so it is a clean Standard Model control for a pair spectrometer.

### 3.4 Which transitions for which X17: theory guidance

The table gives the orbital angular momentum L of the emitted boson that parity and angular momentum allow, from
Barducci and Toni [BT23, Table 2]. A slash means forbidden.

| Transition | Vector 1− | Axial vector 1+ | Pseudoscalar 0− | Scalar 0+ |
|---|---|---|---|---|
| 8Be(18.15) 1+ → 0+ | 1 | 0, 2 | 1 | / |
| 8Be(17.64) 1+ → 0+ | 1 | 0, 2 | 1 | / |
| 4He(21.01) 0− → 0+ | / | 1 | 0 | / |
| 4He(20.21) 0+ → 0+ | 1 | / | / | 0 |
| 12C(17.23) 1− → 0+ | 0, 2 | 1 | / | 1 |

What the individual papers conclude:

- **Feng et al. 2016.** A protophobic vector with ΓX/Γγ = 5.8×10⁻⁶ fits 8Be. The neutrino coupling must be suppressed. Br(8Be* → 8Be γ) ≈ 1.4×10⁻⁵ [Feng16].
- **Feng, Tait and Verhaaren 2020.** The different opening angle in 4He (about 115°) is what the same 17 MeV particle predicts, which they call dynamical evidence [FTV20, Feng26].
- **Zhang and Miller 2017.** Nuclear interference and form factors do not explain the 8Be excess with realistic parameters [ZM17].
- **Zhang and Miller 2021.** For a protophobic vector, X production is dominated by direct E1-type transitions "without going through any nuclear resonance", with a smooth energy dependence at all proton energies above threshold [ZM21]. A resonant-only signal would then contradict the protophobic vector. ATOMKI afterwards reported the anomaly off resonance [Sas22].
- **Viviani et al. 2022.** An ab initio study of the four-nucleon reactions for scalar, pseudoscalar, vector and axial X17. The beam-energy dependence and the pair configuration relative to the beam discriminate between them. ATOMKI detected pairs only in the plane perpendicular to the beam. The authors recommend a measurement over a wide range of angle and energy [Viv22].
- **Kozaczuk, Morrissey and Stroberg 2017.** An axial vector with quark couplings of order 10⁻⁴–10⁻⁵ explains 8Be [KMS17, BT23].
- **Barducci and Toni 2023.** A pseudoscalar can explain 8Be and 4He but not 12C. A vector or an axial vector can enter all three. The axial vector is "the most promising candidate", subject to an unknown 12C matrix element [BT23].
- **Hostert and Pospelov 2023.** The SINDRUM-I search for π+ → e+ ν X "rules out vector-boson explanations and poses strong limits on axial-vector ones" [HP23].
- **Mommers and Vanderhaeghen 2024.** With a shell-model 12C matrix element, the axial-vector interpretation "shows strong tensions" as well [MV24].
- **Gysbers et al. 2024.** In the no-core shell model with continuum, a boson effect is expected at the 18.15 MeV resonance for the pseudoscalar, axial-vector and vector cases, and the 17.64 MeV resonance is dominated by the Standard Model background [Gys24, search summary].
- **Barducci et al. 2025, after MEG II.** A spin-2 state is highly disfavoured. A pure scalar could explain 4He and 12C, but not 8Be [Bard25].
- **Hostert, Pospelov and Thompson 2026.** Kaon decays K → ππ(X → e+e−) limit vector and axial couplings to light quarks down to order 10⁻⁵ [HPT26].

The consequence for the choice of reaction (my reading): 8Be at 18.15 MeV is the one transition where a vector, an axial
vector and a pseudoscalar are all allowed. 12C tests the pseudoscalar (forbidden there). 4He separates the cases by
which state is fed. The 17.64 MeV transition and an off-resonance energy are the two checks that separate "resonant M1"
from "direct E1" production.

---

## 4. Particle-tagged population of the 18.15 MeV state

**Has it been proposed? Not found.** The arXiv API returns nothing for ATOMKI or X17 with "transfer". The reviews and
the workshop programmes do not list it. **UNEXPLORED** as an X17 method.

**What exists.** The 7Li(3He,d)8Be reaction at 20 MeV, measured with a split-pole spectrometer at Orsay, populates the
16.63, 16.92, 17.64 and 18.15 MeV states, and the 1+ states are resolved from each other [Belh17]. The old axion search
on the 15.1 MeV state of 12C is the nearest "populate by a reaction, then look for the boson" example [Cal79].

**The γ branching ratio.** The 18.15 MeV state has Γ = 138 ± 6 keV [TUNL8, Belh17] and Γγ0 = 1.9 ± 0.4 eV [Alves20].
The branching fraction to the ground state by γ emission is 1.4×10⁻⁵ [Feng16]. The state decays almost always by proton
emission back to 7Li + p. For comparison, the 17.64 MeV state has Γ = 10.7 keV [TUNL8] and Γγ0 ≈ 15 eV (from memory of
the TUNL table), which is a γ0 branch of about 1.4×10⁻³. The 12C 17.23 MeV state has Γγ0/Γ = 44 eV / 1.15 MeV = 3.8×10⁻⁵
[BT23].

**Why it is not viable for the 18.15 MeV state (own assessment).**

1. *Rate.* A tag says that the state was formed. Only 1.4×10⁻⁵ of the tagged states emit a γ0, and 6×10⁻⁶ of those would be an X17, so the X17 yield is about 8×10⁻¹¹ per tagged state. Proton capture at 1.03 MeV forms the same state with a peak cross section of about 1.2 b (own estimate, 4πƛ²ω). Transfer cross sections are of order millibarns and the tag detector covers a small solid angle. The tagged rate is therefore lower by four to six orders of magnitude.
2. *The tag does not select what it should.* The 18.15 MeV state is 138 keV wide and sits on the 7Li + p continuum. A deuteron or α tag selects an excitation-energy window. It does not distinguish "resonance" from "continuum at the same energy". The direct E1 strength in that window is populated by transfer as well.
3. *The signal may be in the direct part.* If Zhang and Miller are right, a protophobic vector is produced mainly by direct E1 capture [ZM21], and ATOMKI's off-resonance result points the same way [Sas22]. Removing the direct capture would then remove the signal.
4. *Beam-induced background.* 3He and deuteron beams on lithium, beryllium or boron produce neutrons and many γ lines.

The 17.64 MeV state is 100 times more favourable in γ branch, but ATOMKI sees no anomaly there and MEG II sets
R17.6 < 1.8×10⁻⁶ [MEG25].

---

## 5. The wider picture, status in late 2026

**PADME (Frascati).** PADME scans the positron beam energy so that e+e− annihilation on atomic electrons would produce
X17 resonantly. Run III (2022) is published: 42 energy points over √s = 16.4–17.4 MeV, uncorrelated uncertainty below
1 % per point, and an excess at 16.90 MeV with a local significance of 2.5σ and a global significance of 1.8 ± 0.2σ
[PADME25]. Arias-Aragón et al. combine it with the nuclear data and obtain m = 16.88 ± 0.05 MeV [AA25]. Run IV was
taken in 2025 with a Micromegas tracker that separates e+e− from γγ, 36 energy steps and about 4 times the data per
point [DL26, PADMEpos]. A Run IV physics result was **not found**. Feng's November 2026 proceedings describe the PADME
result shown at ICHEP 2026 as "~2σ evidence" and cite the Run III paper, and add that "PADME has more data to analyze"
[Feng26]. Di Luzio et al. find that a vector with the PADME coupling is in tension with the electron g−2, and that
PIONEER and Mu3e will test it [DiLu25].

**MEG II (PSI).** Four weeks in 2023 with 1080 keV protons on a 7 µm LiPON target, 75 million triggers. No signal.
The 90 % limits are R(18.1) < 1.2×10⁻⁵ and R(17.6) < 1.8×10⁻⁶. The ATOMKI hypothesis has a p-value of 6.2 % (1.5σ)
[MEG25]. A second data set with a pure H+ beam, a thinner target and a lighter support is "in preparation" as of March
2026 [DL26].

**NA64 (CERN SPS).** The 2017–2018 data (8.4×10¹⁰ electrons) exclude 1.2×10⁻⁴ < εe < 6.8×10⁻⁴ for a vector X
[NA64]. A pseudoscalar search exists [NA64ps]. A newer analysis is said to be ongoing [DL26, ECT26]. A 2025–2026 X17
publication was **not found**.

**NA48/2 and NA62, kaons and pions.** NA48/2 excluded a dark photon in π0 → γA′ [NA48]; this limit is what forces the
protophobic coupling. Kaon decays now limit quark couplings to order 10⁻⁵ [HPT26], and SINDRUM-I limits π+ → e+νX
[HP23]. A dedicated NA62 X17 result was **not found**.

**FASER (LHC).** In November 2026 FASER re-interpreted its dark-photon (27 fb⁻¹) and axion-like-particle (57.7 fb⁻¹)
searches. For a protophobic vector of 17 MeV it excludes 2×10⁻⁸ < εe < 3×10⁻⁴. The low-coupling window
(6×10⁻⁵ to 1.2×10⁻⁴) is closed. Only the high-coupling window, 6×10⁻⁴ < εe < 1.5×10⁻³, remains [FASER26]. The
low-coupling window had been considered closed by the old SLAC E141 beam dump (5.1×10⁻⁵ ≲ εe ≲ 1.7×10⁻⁴). A 2026
re-analysis with the full E141 geometry finds that the E141 data "does not permit deriving any exclusion limit" for a
boson of about 17 MeV [E141]. The FASER result is therefore the limit that closes this window.

**MAGIX at MESA (Mainz).** A two-spectrometer experiment with a gas-jet target and 0.1 MeV mass resolution. It projects
coverage of the X17 region in about six months at design luminosity. MESA was still under construction in May 2026
[DL26]. Proposed channels include γD → e+e−pn with a tagged neutron [MV23, MV24b].

**DarkLight at ARIEL (TRIUMF).** A search in e− scattering on a thin tantalum target at 30–50 MeV. The 2025 talks
mention installation for a 30 MeV run. The May 2026 collaboration slides show no DarkLight result and mark the X17
point as a hope for about 2028 [DL26]. Current beam status **not found**.

**JLab X17 (Hall B, E12-21-003).** The PRad set-up with a 1 µm tantalum foil detects all three final-state particles
and covers 3–60 MeV [JLab23]. PRad-II data taking finished in June 2026, and the X17 run was due to start on 1 July
2026 with 30 of the 60 approved days [Gasp26]. Whether it ran, and any result, **not found**.

**Mu3e and PIONEER.** Mu3e can search for μ+ → e+ννX(e+e−), and PIONEER for π+ → e+νX [DiLu25]. Mu3e was commissioned
in 2025, with physics data expected in 2026–2027 [search summary]. No X17 result.

**Pion capture π−p → nX.** Proposed by Chen, McKeen and Pospelov [CMP19]. The SINDRUM-I measurement of π−p → e+e−n did
not cover pair masses below 20 MeV [CMP19, search summary]. The 2026 ECT* programme lists a talk "TBA (TRIUMF-614)" by
M. Hasinoff [ECT26]; its content was **not found**. An approved PSI experiment was **not found**.

**Photon beams.** A proposal that uses a laser-Compton γ beam (HIγS, ELI-NP) to photo-excite 8Be, 12C or 4He states was
**not found**. The photon-induced proposals in the literature are γN → e+e−N at 100–150 MeV [BV21] and γD → e+e−pn
[MV23], both aimed at MAGIX. **A γ-beam test of the nuclear transitions is UNEXPLORED** as far as this search goes.

**LHCb, Belle II, BESIII.** LHCb has an ongoing search (talk at ECT* 2026) and no published result [ECT26, DL26].
Belle II has projections for displaced vertices and no result [DL26]. BESIII published a search in
χcJ → J/ψ + X(e+e−) [BES25].

**Atomic physics and g−2.** The electron g−2 gives different allowed couplings depending on the fine-structure constant
used: εe = 1.19(15)×10⁻³ with the caesium value and 0.69(15)×10⁻³ with the rubidium value, for a dark-photon-like
coupling [Peets26]. Jiang et al. combine g−2, parity-violating Møller scattering, NA64, KLOE-2 and PADME and find two
exclusive solutions, vector-dominated or axial-dominated [Jiang26]. The muon g−2 no longer needs an X17 [DL26].
Isotope-shift data are not sensitive enough to exclude it [DL26]. Muonic-atom studies exist [Serao26c].

**Neutron capture (n_TOF).** The proposal INTC-P-727 uses 3He(n,e+e−)4He at EAR2 with four 40×40 cm² resistive
Micromegas operated as micro-TPCs, scintillator walls and a 3He cell filled to 480 bar. The expected numbers are 76 X17
and 3060 pair-creation events per day and 2295 ± 48 X17 in 30 days [nTOF26].

**Other nuclear experiments.** ATOMKI reports the 8Be anomaly again with ten times the statistics on a new spectrometer
with two silicon-strip layers (m = 16.5 ± 0.20 ± 0.3 MeV on the slide), plus the γγ and lifetime claims [Kra26]. Hanoi
reports m = 16.66 ± 0.47 ± 0.35 MeV at more than 4σ with a spectrometer built with ATOMKI [Serao26, Anh24]. Montreal
is commissioning and planned blinded 8Be data for June 2026 [DL26]. New JEDI ran seven weeks at Andromède in 2022 and
presented "current results" at ECT* 2026; the content was **not found** [ECT26]. A Padova group presented a study of
anomalous pair creation in Be at LNL [ECT26]. Fudan presented a plan [ECT26]. Prague (Timepix3 and small TPCs in a
toroidal field) and Melbourne (TPC with about 0.1 MeV mass resolution) are being built or proposed [Kra24, DL26].

**Status of the anomaly.**

- *Claims that stand, unconfirmed by an independent null-free experiment:* ATOMKI 8Be (18.15 MeV, off resonance, giant dipole resonance), 4He, 12C; Hanoi 8Be; Dubna γγ; PADME's 1.8σ excess.
- *Excluded:* a dark photon (NA48/2); a vector with 1.2×10⁻⁴ < εe < 6.8×10⁻⁴ (NA64); a vector with 2×10⁻⁸ < εe < 3×10⁻⁴ (FASER); pure-vector explanations by the pion-decay argument (SINDRUM-I, a theory re-interpretation).
- *Disfavoured, not excluded:* the ATOMKI 8Be rate, by MEG II at 1.5σ.
- *Theory:* every single-particle assignment is in tension with at least one data set [BT23, HP23, MV24, Bard25].

**What the PADME excess means for a nuclear experiment (my reading).**

1. It fixes the mass to test. With m = 16.88 ± 0.05 MeV the minimum opening angle is 2·arcsin(m/E) = 136.9° for 18.15 MeV and 135.8° at Ep = 1.10 MeV (**own estimate**). The search window is no longer free.
2. PADME tests only the electron coupling. Whether the same particle couples to nucleons can only be shown in a nuclear or hadronic experiment. A nuclear experiment at this mass would therefore not duplicate PADME.
3. If the PADME excess is a vector with coupling near 5×10⁻⁴, then cτ is about 15 µm and the laboratory decay length from 8Be is about 6 µm (**own estimate**). The decay is prompt, so a displaced vertex would not be seen. ATOMKI's preliminary decay length of about 3 mm corresponds to εe ≈ 2.6×10⁻⁵ [Kra26], which is inside the FASER exclusion for a vector. The two positive hints do not describe the same vector particle.
4. PADME Run IV has four times the data. Its result will come before or during an LNL slot 2, and it will sharpen or remove the mass target.

---

## 6. Open search: unconventional tests at a low-energy accelerator

| Idea | What the literature has | Status |
|---|---|---|
| Beam-energy scan across and off the resonance | Zhang and Miller: a protophobic vector gives a smooth, non-resonant yield [ZM21]. ATOMKI measured 441, 650, 800 and 1100 keV [Sas22] and three energies in 4He [Kra21]. Viviani et al. recommend it [Viv22]. n_TOF covers all neutron energies at once [nTOF26]. MEG II used the pair-creation angular slope to separate the two resonances inside a thick target [DL26]. | Proposed and partly done. The edge of the opening-angle distribution moves with the transition energy as 2·arcsin(m/E), so two beam energies give a kinematic cross-check. |
| Pairs out of the plane perpendicular to the beam | ATOMKI detected only the perpendicular plane. Viviani et al. show that other configurations separate the spin-parity cases [Viv22]. n_TOF states that its emission plane is not restricted to 90° [nTOF26]. MEG II, Montreal, Prague and Melbourne have wide acceptance [MEG25, Kra24]. | Proposed. Not yet measured with a signal. |
| γγ channel | ATOMKI 2019 and 2026 preliminary [Nagy19, Kra26]; Dubna [Abr23]. | A new claim to test. Section 2.1. |
| Decay length and displaced vertices | ATOMKI preliminary estimate from hit distributions: laboratory decay length about 2.9 ± 1.0 mm (or below 3 mm; the slide text is ambiguous), τ below 27 ps, εe above 2.6×10⁻⁵ [Kra26]. FASER excludes a long-lived vector (2×10⁻⁸ < εe < 3×10⁻⁴) [FASER26]; the older E141 limit does not hold at 17 MeV after re-analysis [E141]. A dark-sector cascade model predicts displaced pairs [Serao26b]. | A vertex resolution of about 1 mm at the target would test the ATOMKI lifetime claim directly. I found no dedicated experiment. |
| Inclusive recoil (missing mass) in inverse kinematics | Section 1. | **UNEXPLORED.** |
| Coincidence of the pair with the 8Be → 2α breakup | In normal kinematics the α particles have about 50 keV and stay in the target (own remark). Aarhus detects the α pairs only for excited final states [Munch18]. | **Not found.** Only inverse kinematics makes it possible. |
| Particle-tagged population | Section 4. | **Not found.** Not viable for 18.15 MeV. |
| Polarised proton beam or polarised target | Nothing in the arXiv API for X17 or ATOMKI with "polarized". | **Not found. UNEXPLORED.** |
| Photon beam (laser Compton) on 8Be, 12C, 4He states | Only γN and γD proposals for MAGIX [BV21, MV23]. | **Not found.** |
| Quasi-free neutron target | γD → e+e−pn with neutron tagging; competitive for axial and pseudoscalar couplings [MV23, MV24b]. | Proposed for MAGIX. |
| Mirror reactions for the isospin dependence | 3H(p,e+e−)4He against 3He(n,e+e−)4He; d(p,e+e−)3He against d(n,e+e−)3H [Viv22, Viv25]. | Proposed; n_TOF in preparation. |
| Resonant positron annihilation | PADME [PADME25]; ideas for other targets (Li, Be or W) to reduce the smearing from electron motion [DL26]. | Running. It needs a positron beam of 283 MeV, so it is not a low-energy-accelerator method. |
| High mass resolution instead of high statistics | Melbourne TPC, about 0.1 MeV [Kra24]. A group at Legnaro studied a ΔE–E layout with 1 % mass resolution, with the argument that a real particle must give a peak that sharpens with resolution [DL26]. | Proposed. |
| Thick target with γ tagging | No proposal found. MEG II is the nearest case: 7 µm LiPON, protons lose about 40 keV/µm, so the target integrates from 1080 keV downwards [MEG25]. | **Not found** as a method. |
| Storage ring with an internal hydrogen jet | Nothing found. A rough estimate with CRYRING-like numbers (from memory) gives about 0.02 X17 per day, which is too low. | **Not found.** |
| Coherent neutrino–nucleus scattering | Two 2026 papers [CEvNS26]. | Different field. |

---

## 7. What looks unexplored, in one list

1. **Inclusive missing-mass search with a 7Li beam on a hydrogen jet and both α particles detected.** No paper, proposal or talk found. It is the only method in this report that is sensitive to invisible decays and to γγ at the same time as e+e−. The hard parts are a 0.5 % energy and 3 mrad angle measurement of 3 MeV α particles within 10° of an intense beam, the non-Gaussian tail of the γ0 peak at the 10⁻⁶ level, and the internal-pair continuum. A 7Li beam on a windowless H2 target has apparently already been run at ERNA/CIRCE for target diagnostics.
2. **12C recoil from 11B + p in a recoil separator.** Not found. About 10⁻¹⁶ X17 recoils per beam ion.
3. **A nuclear-transition search for an invisible X17.** Not found in any form.
4. **Particle-tagged population.** Not found, and not worth pursuing for the 18.15 MeV state.
5. **Polarised beams, photon beams on the nuclear states, deuteron-induced reactions.** Not found.
6. **An independent γγ measurement on 7Li(p,γ).** Only ATOMKI has done it, and the result is a 2026 slide.
7. **A direct vertex test of ATOMKI's millimetre decay length.** Not found as a dedicated measurement.

---

## References

Primary papers (arXiv numbers were checked against the arXiv API in this search).

- [AA25] F. Arias-Aragón et al., "Combined evidence for the X17 boson after PADME results…", arXiv:2504.11439. https://arxiv.org/abs/2504.11439
- [Abr23] Kh. U. Abraamyan et al., "Observation of structures at ~17 and ~38 MeV/c² in the γγ invariant mass spectra…", arXiv:2311.18632. https://arxiv.org/abs/2311.18632
- [Alves20] D. S. M. Alves, Phys. Rev. D 103, 055018 (2021), arXiv:2009.05578; D. S. M. Alves and N. Weiner, JHEP 07 (2018) 092, arXiv:1710.03764.
- [Anh24] Tran The Anh et al., Universe 10, 168 (2024), arXiv:2401.11676.
- [Bard25] D. Barducci et al., "On the Atomki nuclear anomaly after the MEG-II result", arXiv:2501.05507.
- [BeEST25] S. L. Fretwell et al., arXiv:2510.07792 (BeEST sensors).
- [Belh17] A. Belhout et al., 7Li(3He,d)8Be at 20 MeV, arXiv:1709.05482.
- [Berg18] G. P. A. Berg et al., "Design of SECAR…", Nucl. Instrum. Meth. A 877, 87 (2018). https://par.nsf.gov/servlets/purl/10062600
- [BES25] BESIII, "Search for a hypothetical gauge boson and dark photons in charmonium transitions", arXiv:2510.16531.
- [Brog19] C. Broggini et al., "Experimental nuclear astrophysics in Italy", arXiv:1902.05262 (ERNA section).
- [BT23] D. Barducci and C. Toni, "An updated view on the ATOMKI nuclear anomalies", arXiv:2212.06453.
- [BV21] J. Backens and M. Vanderhaeghen, arXiv:2110.06055.
- [Cal79] F. P. Calaprice et al., Phys. Rev. D 20, 2708 (1979) (abstract only).
- [CEvNS26] arXiv:2603.15246; arXiv:2607.12691.
- [CMP19] C.-Y. Chen, D. McKeen and M. Pospelov, "New physics via pion capture and simple nuclear reactions", arXiv:1905.12017.
- [DAur02] J. M. D'Auria et al., Nucl. Phys. A 701, 625c (2002). https://dragon.triumf.ca/docs/john.pdf
- [DiLeva17] A. Di Leva et al., 15N(α,γ)19F with ERNA, arXiv:1704.03087.
- [DiLu25] L. Di Luzio, P. Paradisi and N. Selimović, "Hunting for a 17 MeV particle coupled to electrons", arXiv:2504.14014.
- [E141] A. Celentano, A. Marini and L. Marsicano, "Updated E141 constraints on a long-lived X17 vector boson", arXiv:2607.22102 (accepted in Phys. Rev. D according to the search result).
- [EM16] U. Ellwanger and S. Moretti, arXiv:1609.01669.
- [FASER26] FASER Collaboration, "Constraints on a long-lived X17 vector boson with FASER", arXiv:2611.03904.
- [Feng16] J. L. Feng et al., Phys. Rev. D 95, 035017 (2017), arXiv:1608.03591.
- [Feng26] J. L. Feng, "Feebly-Interacting Particle Searches", arXiv:2611.21719.
- [Frei23] D. Freire-Fernández et al., two-photon decay of 72Ge, arXiv:2312.11313.
- [FTV20] J. L. Feng, T. M. P. Tait and C. B. Verhaaren, Phys. Rev. D 102, 036016 (2020), arXiv:2006.01151.
- [Graz26] M. Graziani et al., arXiv:2605.27513; arXiv:2602.17620.
- [Gys24] P. Gysbers et al., Phys. Rev. C 110, 015503 (2024), arXiv:2308.13751.
- [HP23] M. Hostert and M. Pospelov, "Pion decay constraints on exotic 17 MeV vector bosons", arXiv:2306.15077.
- [HPT26] M. Hostert, M. Pospelov and A. Thompson, arXiv:2602.19479.
- [Jiang26] J. Jiang, C.-F. Qiao and Y.-H. Zhao, "Where to find X(17)?", arXiv:2601.08567.
- [JLab23] D. Dutta et al., arXiv:2301.08768.
- [Kirs20] O. S. Kirsebom et al., 11B(p,3α)γ, arXiv:2005.07825.
- [KMS17] J. Kozaczuk, D. E. Morrissey and S. R. Stroberg, Phys. Rev. D 95, 115024 (2017), arXiv:1612.01525.
- [Kra21] A. J. Krasznahorkay et al., Phys. Rev. C 104, 044003 (2021), arXiv:2104.10075.
- [Kra22] A. J. Krasznahorkay et al., Phys. Rev. C 106, L061601 (2022), arXiv:2209.10795.
- [Kra24] A. J. Krasznahorkay et al., "An update on the hypothetical X17 particle", arXiv:2409.16300.
- [KraGDR] A. J. Krasznahorkay et al., giant dipole resonance of 8Be, arXiv:2308.06473.
- [MEG25] MEG II Collaboration, Eur. Phys. J. C 85, 763 (2025), arXiv:2411.07994.
- [Meis17] Z. Meisel et al., "Energy acceptance of the St. George recoil separator", arXiv:1701.05186.
- [Munch18] M. Munch et al., "Measurement of the full excitation spectrum of the 7Li(p,γ)αα reaction at 441 keV", arXiv:1802.10404.
- [MV23] C. J. G. Mommers and M. Vanderhaeghen, γD → e+e−pn, arXiv:2307.02181.
- [MV24] C. J. G. Mommers and M. Vanderhaeghen, "Constraining the axial-vector X17 interpretation with 12C data", arXiv:2406.08143.
- [MV24b] C. J. G. Mommers and M. Vanderhaeghen, arXiv:2404.16390.
- [NA48] NA48/2 Collaboration, arXiv:1504.00607.
- [NA64] NA64 Collaboration, Phys. Rev. D 101, 071101 (2020), arXiv:1912.11389.
- [NA64ps] NA64 Collaboration, arXiv:2104.13342.
- [Nagy19] Á. Nagy et al., "Searching for the double γ-decay of the X(17) particle", Nuovo Cimento C 42, 124 (2019). https://tandetron.atomki.hu/2019/02/05/searching-for-the-double-gamma-decay-of-the-x17-particle/
- [PADME25] PADME Collaboration, JHEP 11 (2025) 007, arXiv:2505.24797.
- [PADMEpos] PADME Collaboration, PoS (WIFAI2025) 037. https://pos.sissa.it/525/037/
- [Peets26] E. Peets, arXiv:2601.05288.
- [Psal20] A. Psaltis et al., "Beyond the acceptance limit of DRAGON", arXiv:2011.01225.
- [Sas22] N. J. Sas et al., arXiv:2205.07744.
- [Sch05] D. Schürmann et al., 12C(α,γ)16O with ERNA, arXiv:nucl-ex/0511050.
- [Serao26] R. Serao, A. Quaranta and A. Capolupo, "The X17 anomaly…", arXiv:2606.20423.
- [Serao26b] R. Serao and A. Capolupo, arXiv:2610.27987.
- [Serao26c] R. Serao and A. Capolupo, arXiv:2611.06129.
- [TUNL8] TUNL Nuclear Data, 8Be (2004 evaluation). https://nucldata.tunl.duke.edu/nucldata/HTML/A=8/08Be_2004.shtml
- [Viv22] M. Viviani et al., Phys. Rev. C 105, 014001 (2022), arXiv:2104.07808.
- [Viv25] M. Viviani et al., d(p,e+e−)3He and d(n,e+e−)3H, arXiv:2408.16744.
- [ZM17] X. Zhang and G. A. Miller, Phys. Lett. B 773, 159 (2017), arXiv:1703.04588.
- [ZM21] X. Zhang and G. A. Miller, Phys. Lett. B 813, 136061 (2021), arXiv:2008.11288.

Slides and web pages.

- [DL26] R. Corliss, "X17: Reports, Explanations, and Other Searches", DarkLight collaboration meeting, 18–19 May 2026. https://indico.mit.edu/event/2070/contributions/5675/attachments/1835/3007/DarkLight.Physics.Update.2026.05.19.pdf
- [ECT26] "The X17 particle, status and new ideas", ECT* Trento, 23–27 March 2026, timetable. https://indico.ectstar.eu/event/260/
- [Gasp26] A. Gasparian, CLAS collaboration meeting, 29 June 2026. https://indico.jlab.org/event/1077/contributions/18891/attachments/14306/23126/Gasparian_CLAS_Colab_Meeting_June_2026.pdf
- [Kra26] A. J. Krasznahorkay, "Recent status of the discovery of the X17 particle", WPCF 2026, Budapest. https://indico.cern.ch/event/1679596/contributions/7079520/attachments/3278019/5857294/X17-Krasznahorkay-Budapest.pdf
- [LNLacc] "LNL accelerator facilities" (slides). https://indico.ifj.edu.pl/event/1122/contributions/4077/attachments/1707/3026/LNL_accelerator_facilities.pdf
- [Mazz24] M. Mazzocco, "The upgrade of the RIB facility EXOTIC at INFN-LNL", HINP workshop, 2024. https://hinp.physics.uoi.gr/HINPw7/Presentations/20.Mazzocco_Ioannina_HINP7.pdf
- [nTOF26] A. Mengoni, "Search for X17 signals at CERN n_TOF", WPCF 2026, Budapest. https://indico.cern.ch/event/1679596/contributions/7079523/attachments/3280169/5861570/AMengoni_X17@n_TOF.pdf

Not read (paywall), and worth opening before any of the corresponding numbers is used: Rogalla et al., NIM A 513, 573
(2003) (ERNA acceptances); Schürmann et al., EPJ A 49, 80 (2013) (ERNA H2 target); Buompane et al., EPJ A 54, 92 (2018)
and the 2022 Phys. Lett. B paper (7Be(p,γ)8B); Farinon et al., NIM B 266, 4097 (2008) and Mazzocco et al., NIM B 317, 223
(2013) (EXOTIC); Hutcheon et al., NIM A 498, 190 (2003) (DRAGON); Couder et al., NIM A 587, 35 (2008) (St. George design);
Gulyás et al., NIM A 808, 21 (2016) (ATOMKI calibration).
