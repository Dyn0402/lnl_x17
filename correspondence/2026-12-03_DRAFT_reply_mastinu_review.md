# Reply to Pierfrancesco on his proposal review (3 Dec 2026). Dylan sent a version of the e-mail below on 3 Dec.

Decided with Dylan (3 Dec): the calibration day uses our Li target (no question); the arXiv manuscript is the MEG II
cosmic paper (his point: MEG II showed the ATOMKI-geometry problem, our 90° arms avoid it); "regular structure" as
written; his lab hosts the cosmic week; no question on the 15° test.

Notes for Dylan first, then the e-mail text. The research behind it is in section 3.

## 1. What changed in the proposal after his review

- All his strike-outs and moves were applied. The beam-request table is now Table I in the body.
- **9 beam days**, not 8. Day 1 is the energy calibration of the accelerator, which he asked for. The time at
  1.10 MeV is unchanged (5.9 beam days), so the reach does not change.
- **Cosmic rays:** the proposal now says that we measure them for one week before the beam time, in another
  laboratory at LNL, without beam. It uses no beam time and no nights of beam time. One week with the arms vertical
  gives about 3500 selected pairs (500 per day, `sim2arm/PREDICTIONS.md` §2), so the rejection is measured to about 2 %.
- **Geometry (his comments on the regular structure and the 90° arms):** a new paragraph in the introduction, and one
  sentence in the abstract. The ATOMKI spectrometers are rings of 5 or 6 small telescopes. The cosmic peak comes from
  that geometry and the energy-sum cut, and the discrete geometry gives the acceptance sharp peaks. Each MX17 arm covers
  about 90°, so the acceptance changes smoothly (our Fig. 2(a)) and the cosmic-ray pairs are spread broadly (Fig. 3(a)).
  The new reference is Gulyás et al., NIM A 808, 21 (2016).
- **Metallic lithium:** one general sentence on avoiding the competing reactions of compound targets.

## 2. The e-mail (Dylan's decisions of 3 Dec: brief; questions 1 and 5 only)

> Dear Pierfrancesco,
>
> Thank you for the careful reading. I applied all your corrections, and the new version is on Overleaf. The beam
> table is now in the body. The request now includes a day for the energy calibration of the accelerator. The cosmic
> rays are measured for a week in your laboratory before the beam time, so they use no beam time. I also added a
> paragraph on the geometry. MEG II showed that the ring of small ATOMKI telescopes makes a cosmic peak near 140°.
> Each MX17 arm covers about 90°, so our acceptance changes smoothly with the angle and avoids this problem.
>
> On your question about 17.64 MeV: the cosmic rays are the same at both resonances, but the internal pairs are not.
> The 441 keV resonance gives about 6 times more γ rays per µA, so the same cosmic contribution is small there and
> large at 18.15 MeV (in our simulation, 51 cosmic pairs for 160 beam pairs per day at 441 keV, and 51 for 54 at
> 1.10 MeV). For the same reason, the 441 keV data cannot measure the cosmic rays well: they sit on a large background
> of different shape. For any cosmic subtraction we would use the beam-off data instead: the week in your laboratory
> and the down time during the changes of the beam configuration.
>
> Two questions:
> 1. How many days should we request, and in what form: 9 beam days, or 7 weekdays and a weekend?
> 2. You wrote: "a new optimized target is under development and will be probably ready for the measurement". What
>    is this new target?
>
> Best,
> Dylan

## 3. Research behind it (3 Dec)

From reading the full texts (research subagent, 3 Dec).

- **Benmansour et al., arXiv:2609.18383v1** (16 Sep 2026; INFN Pisa/Pavia/Roma and PSI, several MEG II authors).
  - It models the five-arm setup (φ = 0, 60, 120, 180, 270°) and the six-arm setup (φ = n × 60°) in Geant4.
  - The peak comes from the geometry plus the E_sum cut. Muons in two arms 120° apart reconstruct near 140°. In the
    E_sum window [16, 20] MeV with |E_asym| < 0.5 the peak appears, and with |E_asym| > 0.5 it vanishes.
  - Sec. VI.C: "Any discrete multi-arm spectrometer with azimuthal spacings of this order, lacking an active cosmic
    veto, will produce qualitatively similar structures."
  - Sec. VI.D: the 17.6 MeV line is not simulated. Its absence of excess is explained by the large IPC rate.
  - The paper does not reproduce the ¹²C excess above 150°. Sec. VI.A says the on/off behaviour across the 1030 keV
    resonance constrains a cosmic explanation.
  - The paper **does not** discuss large arms or a 90° acceptance. PF's "as stated in the arXiv manuscript" is not
    from this paper (question 3).
  - The cosmic/IPC ratio is not self-consistent in the paper: about 50 % in Fig. 9, "> 60 %" in Sec. VI.B and "above
    unity" in the abstract.
- **Gulyás et al., NIM A 808, 21 (2016)**, Sec. 6.4, Fig. 2. This is ATOMKI's own statement that a ring of telescopes
  gives sharp acceptance peaks ("three sharp peaks … only detector combinations at 60, 120 and 180 degrees"). They
  broke the six-fold symmetry (the five-arm layout with the 270° arm) because "the edge effects of the detectors
  dominated" at the minima. This is the source for "regular structure".
- **Hanoi** (Anh et al. 2024): two telescopes at 140°, chosen so the efficiency has one maximum.
- **Targets.** ATOMKI 2016: LiF (15 µg/cm²) and Li₂O (300 µg/cm²) on 10 µm Al. Hanoi: LiF on Al and Li₂O on Ni. At
  1.04 MeV the ¹⁹F(p,α)¹⁶O 6.05 MeV E0 pairs would overload their electronics, so they used LiF only at 441 keV.
  MEG II: LiPON, 7 µm thick, on 25 µm Cu. This supports the metallic-lithium sentence. Its specific reactions are not
  named in the proposal.
