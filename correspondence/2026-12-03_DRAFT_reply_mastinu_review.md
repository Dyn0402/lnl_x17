# DRAFT reply to Pierfrancesco on his proposal review (3 Dec 2026). Not sent.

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

## 2. The e-mail

> Dear Pierfrancesco,
>
> Thank you very much for the careful reading. I applied all your corrections, and the new version is on Overleaf.
> Here is what changed, an answer to your question, and a few questions back.
>
> **Changes.** The beam table is now in the body. The request is 9 beam days: one day for the energy calibration of
> the accelerator, then the same 8 days as before. The cosmic rays are measured for one week before the beam time, in
> your laboratory, so they use no beam time. I added a paragraph on the geometry: the ATOMKI spectrometers are rings
> of five or six small telescopes, and this discrete geometry makes both the cosmic peak and the sharp structures in
> their acceptance. Each MX17 arm covers about 90°, so our acceptance changes smoothly with the opening angle, and in
> our simulation the cosmic-ray pairs are spread over a broad range of angles without a narrow peak.
>
> **Your question: why does the cosmic peak not appear at 17.64 MeV?** The cosmic-ray rate is the same at both
> resonances, but the rate of internal pairs is not. The cosmic rays scale with the running time. The internal pairs
> scale with the beam charge and the cross section, and the 441 keV resonance gives several times more γ rays per µA
> than 1.10 MeV. In our film we expect 5.4 × 10⁴ γ rays per second at 441 keV and 8.5 × 10³ at 1.10 MeV, a factor of
> about 6. The same cosmic-ray contribution is therefore a small fraction of the 17.64 MeV pairs and a large fraction
> of the 18.15 MeV pairs. Our own predictions show this. Per beam day we expect 51 cosmic-ray pairs for 160 beam pairs
> at 441 keV, and about 51 cosmic-ray pairs for 54 beam pairs at 1.10 MeV. The Benmansour paper makes the same point
> in its section VI.D: the 17.6 MeV line shows no excess because its internal-pair rate is large compared with the
> cosmic rays.
>
> One could ask whether the 17.64 MeV data could then measure the cosmic rays, so that they can be subtracted at
> 18.15 MeV. I think this is hard. At 17.64 MeV the cosmic rays are a small part of a large background whose shape
> must itself be known: the M1 internal pairs, the external conversions and the E1 admixture. Extracting the cosmic
> contribution from it needs the very simulation that we want to test. Beam-off data with the same cuts measure the
> cosmic rays directly, which is why we take a full week of them.
>
> I also agree with your point that the cosmic rays do not explain everything. The Benmansour paper itself says that
> it does not reproduce the ¹²C excess above 150°, and that the excess turning on and off with the beam energy across
> the 1030 keV resonance constrains a cosmic explanation.
>
> **Questions.**
> 1. You wrote that we "can even ask 5 days plus the weekend". I did not understand this. Do you mean 5 weekdays of
>    beam plus the weekend instead of 9 beam days, or the cosmic-ray running over a weekend? For now the proposal asks
>    for 9 beam days.
> 2. The energy calibration day: which reaction and which target do you use? Table I lists it with our lithium target
>    on the copper holder, and I can change that.
> 3. The large angular acceptance "as stated in the arXiv manuscript": which manuscript did you mean? I did not find
>    this statement in Benmansour et al. (arXiv:2609.18383), so the proposal now supports it with our own simulation.
> 4. "A different regular structure": I wrote it as the contrast between a ring of small telescopes and large arms of
>    about 90°. Is this what you meant?
> 5. The new optimised target: what is it (backing, holder material and wall thickness), and when will it be ready?
>    Our simulations say that an aluminium holder gives about 5 times fewer γ conversions than the copper one, so this
>    changes the background a lot.
> 6. Your laboratory for the cosmic-ray week: is there room for the two arms stacked vertically, with power, the gas
>    and the DAQ, for about a week?
> 7. The H₂⁺ test on the 15° line: when is it, and will it measure the D⁺ fraction? We would be glad to join it.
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
