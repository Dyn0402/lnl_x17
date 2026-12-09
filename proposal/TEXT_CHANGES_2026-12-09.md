# Proposed text changes for the LNL proposal, 9 Dec 2026 (for Dylan to decide)

**Decided and applied (Dylan, 9 Dec):** A, A′ (the Acceptance variant), B, D and G (long version). **Not used:** C, E, F
(Gustavino's points stay out). Three consistency edits were made with them:
1. B's second sentence became "The rates below assume the plastic scintillators followed by a liquid calorimeter at its
   design response." The Geant4 rates use the n_TOF plastics with the liquid behind them, and A′ says that the energy sum
   needs a plastic on each leg.
2. §III: "a trigger rate of 218 Hz per arm" became "a single-arm trigger rate", and the cosmic 1.9 Hz became "single-arm
   triggers in both arms at once". These are wall AND plastic rates, so they are not the new wall-only pair trigger.
3. Fig. 4 caption: "liquid cells at their design response" became "liquid calorimeter at its design response" (one name).
With `\draftfalse` the abstract is 1 page and the body 5, with the figures on the same pages as before. The draft
markers stay on until the four affiliations are confirmed.

Each change shows the paragraph as it is now. ~~Struck text~~ is removed and **bold text** is added. Nothing in this
file has been applied to the proposal. Only the author list (§0) is already in `latex/abstract_content.tex`.

Page budget (tested by compiling each combination with `\draftfalse`): every change alone fits, and so does any
combination, except that **all six together** need the short versions of G and F given below (body 5 pages, abstract
1 page).

| change | where | what | why |
|---|---|---|---|
| A | §II, "At LNL…" | the trigger | the plan uses a wall-only pair trigger since 4 Dec |
| B | §II, same paragraph | the energy detector | the budget baseline is the plastics, but the numbers assume the liquid |
| C | §I | ATOMKI measures one point per lepton | Gustavino, point 1 |
| D | abstract | how MX17 rejects cosmic rays | Gustavino, point 1 (optional) |
| E | §I | MEG II assumes an isotropic X17 | Gustavino, point 2 |
| F | §II, Acceptance | our broad range of X17 angles | Gustavino, point 2 |
| G | §III, Readiness | who lends what | Gigi's answers of 9 Dec |

---

## 0. Authors and affiliations (applied, abstract page)

The author line is now: D. Neff¹, P. Mastinu¹, L. Cosentino², G. Gervino³, C. Gustavino⁴, A. Manna⁵˒⁶, C. Massimi⁵˒⁶,
A. Mengoni⁶, P.M. Milazzo⁷, R. Mucciola⁸. The two LNL authors come first, then the others alphabetically.
Spokesperson and GLIMOS stay P. Mastinu (Dylan, 9 Dec).

1. INFN, Laboratori Nazionali di Legnaro, Legnaro (Padova), Italy
2. INFN, Laboratori Nazionali del Sud, Catania, Italy
3. Dipartimento di Fisica, Università di Torino and INFN, Sezione di Torino, Italy
4. INFN, Sezione di Roma, Italy
5. Department of Physics and Astronomy, University of Bologna, Italy
6. INFN, Sezione di Bologna, Italy
7. INFN, Sezione di Trieste, Italy
8. INFN, Sezione di Bari, Italy

Where each one comes from, and how sure we are:

| author | affiliation | source | sure? |
|---|---|---|---|
| Massimi | 5, 6 | his e-mail of 6 Dec. He wrote "INFN -- Istituto Nazionale di Fisica Nucleare, Italy"; we use "INFN, Sezione di Bologna" to match the others | yes |
| Gervino | 3 | his e-mail of 6 Dec ("Dipartimento di Fisica and INFN Torino") | yes |
| Mastinu | 1 | already in the draft | yes |
| Neff | 1 | your INFN LNL contract, from January 2027 (your e-mail to Esther, 7 Dec) | **guess**: or CEA Saclay, Irfu, as on the INFN–IN2P3 abstract |
| Cosentino | 2 | e-mail address @lns.infn.it | likely |
| Gustavino | 4 | e-mail address @roma1.infn.it | likely |
| Milazzo | 7 | e-mail address @ts.infn.it | likely |
| Mengoni | 6 | e-mail address @bo.infn.it. Public listings give ENEA Bologna, CERN, or "University and INFN, Bologna" (INTC, Feb 2026) | **ask** |
| Manna | 5, 6 | e-mail address @bo.infn.it; Univ. Bologna research fellow; CERN in some 2025 talks | **ask** |
| Mucciola | 8 | INFN Bari in his 2025 talks; his address is @cern.ch, so maybe CERN now | **ask** |

The four uncertain authors have a red "[?]" in the draft PDF. The markers disappear with `\draftfalse`, so remove the
guesses you cannot confirm before then. The abstract page still fits on one page.

---

## A. Trigger (§II, Proposed Experiment, the paragraph "At LNL the beam…")

> At LNL the beam, the target and the γ-ray rates are new compared to n_TOF. We place the two best arms on opposite
> sides of the beam, with the TPC faces at 20 cm from the target (Fig. 1(c)). The opening angle of a pair is the angle
> between its two TPC segments, as seen from the target. ~~As at n_TOF, the trigger is a 20 ns coincidence of the SiPM
> wall and a plastic scintillator. Every arm with such a coincidence triggers the readout, so single-arm events are
> recorded too.~~ **The pair trigger is a 20 ns coincidence of the SiPM walls of the two arms. A coincidence of the SiPM
> wall and a plastic scintillator in one arm also triggers the readout, so single-arm events are recorded too.** The
> target is a metallic lithium film, 10–12 µm thick. …

A side effect is that the "Acceptance" paragraph says "The trigger also needs each lepton to cross a plastic
scintillator … 0.8 % of the X17 pairs have a trigger and a track in both arms." That is the Geant4 number with the n_TOF
trigger. With A, it is conservative (the wall-only trigger keeps ×5–7 more X17 pairs, an estimate). If you take A,
those two sentences can become: "**The energy sum** also needs each lepton to cross a plastic scintillator, and the small
plastics cover only part of the TPCs. In the Geant4 simulation 0.8 % of the X17 pairs have **an energy on both legs**
and a track in both arms." The 0.8 % then stays correct, since under the wall-only trigger a pair has an energy sum only
if both legs cross a plastic (plan.py S10, PLASTICS_COUNT.md §1). Compiled 9 Dec: with all the changes (short F and G) the body stays at 5 pages.

## B. Energy detector (§II, same paragraph, right after A)

> … The opening angle of a pair is the angle between its two TPC segments, as seen from the target. The pair trigger
> is a 20 ns coincidence of the SiPM walls of the two arms. A coincidence of the SiPM wall and a plastic scintillator in
> one arm also triggers the readout, so single-arm events are recorded too. **Behind each SiPM wall, the energy of the
> leptons is measured by the n_TOF plastic scintillators or by a liquid scintillator calorimeter now under development.
> The rates below assume the liquid calorimeter.** The target is a metallic lithium film, 10–12 µm thick. …

This works without A too: put it after "…so single-arm events are recorded too."

The reason: every rate in the proposal (160 pairs at 441 keV, 320 + 300 at 1.10 MeV, the 13–19 MeV energy-sum cut,
260 beam days, Fig. 4) is the "liquid working" case. Since 8 Dec, the budget baseline is 4 small plastics per arm with
no liquid. The text never says which detector sits behind the wall at LNL. B says it, and the Fig. 4 caption ("liquid
cells at their design response") then matches. Without B, the proposal reads as if the liquid is the plan.

## C. ATOMKI measures one point per lepton (§I, Scientific Motivation)

> … In 2026, a simulation by members of MEG II showed that cosmic muons produce a peak near 140° in models of the ATOMKI
> spectrometers. For the five-arm spectrometer under typical ATOMKI running conditions, these cosmic-ray coincidences are
> more frequent than the internal pair creation (IPC) pairs in the signal window [MEG26]. The peak comes from the
> geometry of these spectrometers and from their event selection. The ATOMKI spectrometers are rings of five or six
> small telescopes at fixed angles around the target. A muon that crosses two telescopes 120° apart is reconstructed near
> 140°, and the energy-sum cut selects these muons [MEG26]. **Each telescope measures one point of the lepton track, so
> the direction is taken from the target, and a muon that misses the target cannot be recognised.** The same discrete
> geometry gives the opening-angle acceptance sharp peaks and edge effects, as the ATOMKI group showed when it designed
> its spectrometer [Gul16]. However, the cosmic-ray simulation does not explain all the ATOMKI results.

This is the true part of Gustavino's point 1 (`GUSTAVINO_POINTS.md` §1). It does not claim that our tracking
"eliminates" the cosmic rays. About 300 cosmic pairs still survive at 1.10 MeV, as measurement (3) says.

## D. How MX17 rejects cosmic rays (abstract, optional)

> The MX17 apparatus was built for CERN n_TOF, where it took data in 2026. Each arm measures the direction of a lepton
> in a large Micromegas time projection chamber, and its time and energy in the scintillators behind the chamber. MX17
> therefore measures the opening angle of a pair from the two tracks, ~~and it rejects cosmic rays by their straight
> tracks and their time of flight.~~ **and it rejects cosmic rays because their two track segments lie on one line that
> misses the target, and by their time of flight.** Each arm covers about 90° around the target, …

## E. MEG II assumes an isotropic X17 (§I)

> … The anomaly is still neither confirmed nor excluded. MEG II measured the same reaction with a tracking detector and
> found no signal. However, the MEG II limit, R < 1.2 × 10⁻⁵ at 90 % CL, is 2.07 × R_ATOMKI, so it does not exclude the
> ATOMKI result [MEG24]. **The comparison also assumes that the X17 is emitted isotropically about the beam, as in the
> MEG II analysis. The ATOMKI spectrometers lie in the plane perpendicular to the beam and therefore see only X17 emitted
> near 90°, while MEG II accepts a broad range of directions.** PADME found a small excess near 16.9 MeV in e⁺e⁻
> annihilation, …

Basis: MEG II generated X17 isotropically (its §3.1). In our toy, an ATOMKI-like plane changes its rate by a factor
of ~1.9 between the two extreme angular distributions, which is about MEG II's margin of 2.07 (`GUSTAVINO_POINTS.md` §2).

## F. Our broad range of X17 angles (§II, Acceptance)

> Figure 2(a) shows the limited geometric acceptance of the two arm configuration. Pairs with one lepton in each arm
> have opening angles above 100°, with a geometric acceptance of the TPCs of about 12 % in the X17 region (125–160°).
> **The two arms accept X17 emitted at about 50–130° to the beam, so the measured rate depends little on the angular
> distribution of the X17.** The trigger also needs each lepton to cross a plastic scintillator, and the small plastics
> cover only part of the TPCs. In the Geant4 simulation 0.8 % of the X17 pairs have a trigger and a track in both arms. …

That is the short version, needed if all six changes go in. The long version is "The two arms accept X17 emitted over a
broad range of angles to the beam (about 50–130°), so the measured rate depends little on the unknown angular
distribution of the X17."

Caveat: the 49–131° range and the ±3 % are a geometry toy (no scattering, no trigger). They have not been checked on the
Geant4 X17 sample. "About 50–130°" is safe as an approximate statement. The run itself cannot measure the angular
distribution (about 12 X17 pairs at R_ATOMKI), and F does not claim that it can.

## G. Who lends what (§III, Readiness and safety)

> One TPC chamber is ready, and a simple drift window repair of the other will be done at CEA Saclay in February 2027.
> ~~Some PMTs and scintillator readouts are still to be borrowed.~~ **CEA Saclay lends the DREAM readout, and INFN groups
> lend the PMTs, the digitizers and the high-voltage supplies.** At 1.10 MeV the target also emits about 10⁷ γ rays per
> second of 478 keV from ⁷Li(p,p′γ) (about 1 µSv/h at 1 m). We plan to use a non-flammable pre-mixed gas for the
> Micromegas (Ar/CO₂/iC₄H₁₀, 93/5/2).

That is the short version, needed if all six changes go in. The long version is "CEA Saclay lends the DREAM readout of
the TPCs, as at n_TOF. The PMTs, the digitizers and the high-voltage supplies are to be borrowed from INFN groups."
Neither loan is signed yet (Gigi, 9 Dec). "Lend" states it as the plan, and "are to be borrowed" is more cautious.

---

## After deciding

Tell me the letters (and short or long for F and G). I then apply them, set `\draftfalse`, run `make`, check the page
counts, commit, and push to Overleaf.
