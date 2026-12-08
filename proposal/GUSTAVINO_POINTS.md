# Gustavino's two points on the draft (7 Dec 2026): what holds, and proposed wording

Updated 2026-12-08. Source: `correspondence/2026-12-08_coproponents_draft_proposal.md`. **Status: on hold (Dylan, 8 Dec).** Nothing applied to the proposal; Dylan is not yet convinced by
Gustavino's comments and wants to decide later whether to use any of this wording.

## 1. "3D tracking eliminates the cosmic background of the arXiv paper"

**What he says.** MX17 has 3D tracking, so we can require that the tracks come from the target. This removes the
cosmic-ray background proposed in Benmansour *et al.* (arXiv:2609.18383).

**What holds.** The direction of the argument is right, but "eliminates" is too strong. The proposal already uses the
pointing cut, and already counts what survives it:
- The abstract says MX17 "rejects cosmic rays by their straight tracks and their time of flight". Section II says the tracks
  "point back to the target, so cosmic rays, whose tracks miss the target, can be recognised".
- Measurement (1) says the two vetoes reject 96 % of the cosmic-ray pairs (99.5 % with the energy-sum window).
- At 1.10 MeV about **300 cosmic-ray pairs still survive in 5.9 beam days, next to about 320 beam pairs**. So the cosmic
  rays remain one of the main backgrounds of this run. This is why the run measures the cosmic rays for a week.

**What is new and true.** The real difference from ATOMKI is that an ATOMKI telescope measures **one point** of each
lepton (one MWPC or DSSD plane, plus a ΔE–E scintillator). The lepton direction is then taken as the line from the target
to that point. ATOMKI therefore cannot test whether a track came from the target. MX17 measures a track segment, so it
can. The proposal does not yet say this.

**Proposed wording (one sentence, §I, after "…and the energy-sum cut selects these muons [MEG26].")**

> Each telescope measures one point of the lepton track, so the direction is taken from the target, and a muon that
> misses the target cannot be recognised.

Optional, for the abstract, replace "and it rejects cosmic rays by their straight tracks and their time of flight" by:

> and it rejects cosmic rays because their two track segments lie on one line that misses the target, and by their
> time of flight.

## 2. MEG II vs ATOMKI and the X17 angular distribution

**What he says.** ATOMKI sees only events at 90°, while MEG II takes data over a wide solid angle (he thinks ±45°). So
the MEG–ATOMKI comparison is not correct, because it ignores the X17 angular distribution. Our θ acceptance allows a
rigorous comparison with both.

**The physics, step by step.**
- Here θ is the **polar angle of the X17 direction to the beam**, not the opening angle of the pair.
- The ⁸Be state is formed by a beam along one axis, so its decays need not be isotropic about the beam. The γ rays are
  not: W(θ) = 1 + a₁P₁ + a₂P₂, with a₂ ≈ 0.36 at 1.10 MeV (Hayes *et al.* 2021; `x17_facility_search/lnl/FEASIBILITY_SIM.md` §13.2).
  The angular distribution of the X17 about the beam is not known. For a dipole-type emission it lies between the two
  extremes sin²θ and 1 + cos²θ.
- The ATOMKI telescopes lie in the plane perpendicular to the beam. A pair with both leptons in that plane has its X17
  direction near 90° to the beam. So ATOMKI measures the X17 rate **at 90° only**, and its R assumes that this rate
  stands for all directions.
- MEG II covers a broad range of X17 directions. Its paper shows the acceptance against θ_X17 over 0–180° (Fig. 2 of
  arXiv:2411.07994; the text does not give the ±45°). MEG II **generated the X17 isotropically** (its §3.1). Its limit,
  2.07 × R(ATOMKI), is therefore a limit for isotropic emission.
- So the two numbers are compared under an assumption (isotropic X17) that neither experiment tests. Gustavino's point
  is correct in principle. Note also that MEG II does not exclude ATOMKI at 90 % CL (p = 6.2 % for the ATOMKI
  hypothesis), which the proposal already says.

**How large is the effect? (toy, geometry only: `proposal/figsrc/x17_direction.py`)** X17 of 16.7 MeV from the 18.15 MeV
state, accepted pairs only. The rate is given relative to isotropic emission:

| geometry | X17 directions accepted (θ_X to the beam, 16–84 %) | ⟨P₂⟩ | rate if X17 ∝ sin²θ | rate if ∝ 1 + cos²θ |
|---|---|---|---|---|
| ATOMKI-like plane (both leptons ±10° of it) | 78–102° | −0.45 | **1.45** | **0.78** |
| MX17, two opposite arms (this run) | 49–131° | −0.03 | **1.03** | **0.99** |

- At ATOMKI, the same 4π branching ratio gives a rate that changes by a factor 1.45 / 0.78 ≈ **1.9** between the two
  extremes. That is about the size of MEG II's margin (2.07 ×). So the angular distribution can matter for the comparison.
- MX17's two arms accept X17 directions spread over most of the polar angle. Their rate changes by only **±3 %**, so the
  two-arm rate is close to the 4π branching ratio, whatever the angular distribution. The reason is that the line between
  the arms is perpendicular to the beam, and the X17 direction can turn freely about that line.
- With measured lepton energies, the X17 direction is the sum of the two momenta. The physics run could then select
  X17 near 90° (as ATOMKI) or integrate all directions (as MEG II). **This run cannot do it:** it expects about 12 X17 pairs
  at R(ATOMKI), and its energy measurement is coarse.

**Proposed wording.** Two sentences, §I, after "…so it does not exclude the ATOMKI result [MEG24].":

> The comparison also assumes that the \Xs{} is emitted isotropically about the beam, as in the MEG~II analysis.
> The ATOMKI spectrometers lie in the plane perpendicular to the beam and therefore see only \Xs{} emitted near
> $90^\circ$, while MEG~II accepts a broad range of directions.

One sentence, §II "Acceptance", after "…about 12 % in the \Xs{} region (125–160°).":

> The two arms accept \Xs{} emitted over a broad range of angles to the beam (about 50--130$^\circ$), so the measured
> rate depends little on the unknown angular distribution of the \Xs{}.

## Caveats

- The toy has no scattering, no trigger and no energy threshold. The trigger (small plastics) cuts the acceptance to
  0.8 % and could narrow the θ_X range somewhat; a check on the L19/L20 Geant4 X17 sample would settle it.
- The ±10° "ATOMKI-like" plane is a stand-in. The real telescopes have a finite size, so their θ_X range is a little
  wider and their factor a little smaller than 1.9.
- Space: the body is at its 5-page limit (`proposal/latex/body.pdf` is stale; check in Overleaf). The four sentences above
  add about 5 lines.
