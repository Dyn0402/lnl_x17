# Thin scintillator layers behind a flat target: brief for the study (run TAU3)

Dylan Neff, 16 December 2026. Coordinated from one session; two agents work from this file (A: Geant4, B: mechanics and light).

## 1. The idea

If τ(X17) = 4.9 ps (arXiv:2612.11335), an X17 from ⁸Be at 18.15 MeV flies L = 0.61 mm (m = 16.8 MeV) before it decays.
Every background pair made in the target is prompt. A stack of thin active layers sits directly behind a FLAT target
(⟂ beam). We use pairs where both leptons go forward (away from the beam side). A prompt pair must cross every
layer. An X17 that decays beyond layer k leaves no hit in layers 1..k. The first layer with a hit therefore gives the
decay interval, and the fall of the counts with depth gives τ. The unknown X17 rate cancels.
ATOMKI did this with two 1 mm layers, one behind the other, behind 0.4 mm of Mo (their Fig. 1).

## 2. What Dylan wants to know (16 Dec)

1. Scintillator layers, not silicon. His feeling is that **3-4 layers** are better for redundancy. Is that right, and
   does the material stay acceptable? Compare 2, 3 and 4 layers, and 100 / 200 / 500 µm.
2. How can we build such thin scintillators **mechanically**, with the best acceptance and the least interference with the leptons?

## 3. What we have: the toy (`toy/`, kinematics only: no scattering, no response, background a free guess)

- Only ~7 % of the selected pairs have both leptons forward with cosθ > 0.17 (θ to the beam axis); 12 % with cosθ > 0.1.
- Fraction of forward pairs decaying beyond depth z: 4.9 ps: 57 % (0.25 mm), 34 % (0.5), 12 % (1.0), 4 % (1.5).
  2 ps: 26 / 7.5 / 0.7 / 0.1 %. Depth = far (downstream) side of the active material, measured from the Li.
- σ(τ) in 15 live days, 270-600 selected X17 per day at R(ATOMKI), 5 background pairs/day per interval
  (`toy/stack.py`): movable single layer 0.8-1.6 ps, two layers at 0.25 and 1 mm 0.5-1.0 ps, four at 0.25-1.0 mm
  0.5-1.0 ps, two 1 mm layers 2.7-5.8 ps.
- **The background is a pure guess and decides everything.** Expected sources: γ converting in the last microns
  of a layer, in the wrapping, in the next layer, or in the end cap; prompt pairs whose two leptons both
  fail the threshold; backward prompt leptons reconstructed as forward; cosmics.

## 4. Fixed facts (do not re-derive; cite)

- Leptons leave at ~70° to the X17 direction, so they cross the layers at grazing angles (path ~3x the thickness, up to 6x).
- Four arms around the beam, acceptance roughly |cosθ| < 0.64; calorimeter baseline = PVT plate 5 cm (`pvt5n`, run R12n,
  `liquid/CELL_DESIGN.md` §11c-d). 1.10 MeV protons, 1 µA, spot σ = 2 mm, Li 11 µm. γ₀ ≈ 1.3e9 per day (built dome, R12n table).
- The backing must stop protons and the α of ⁷Li(p,α)α (7.6-10.8 MeV, 2.6e6 /s per µA): ~35 µm Cu or ~100 µm Al (estimates: check).
  Cu makes ~2e-4 K x-rays (8 keV) per proton; Al or Ti do not give x-rays that matter (`x17_facility_search/lnl/target/CU_LINER.md` §6).
- 478 keV γ: 5e6 /s per µA. Heat ~1.1 W per µA. The built Cu hemisphere (dome300) cannot be used.
- The end cap / vacuum wall behind the stack must be thin and >= 2 cm away.
- A thin frame lying IN the plane of a layer is seen only at small |cosθ| (at r = 15 mm, 2 mm of height is cosθ < 0.13), which the
  forward selection removes anyway. The gaps between the four arms (azimuth ~45°, 135°, ...) can hide supports and light guides.

## 5. Rules

- `CLAUDE.md` of this repo and the global one apply (EOS/condor rules, budget, writing style, dates, "estimate" labels).
- **Core-hours:** ~231k of our 300k per 30 days are used (16 Dec). This study gets **at most 15,000 core-hours in total**;
  stop and report before any submission above 5,000. Test cluster + `condor_budget size` first; register with `lxops`.
- τ scan 0 / 2 / 4.9 / 10 ps; backgrounds are prompt. Never quote a limit from bins without background MC.
- The agents do not commit in lnl_x17 (the coordinator does), do not touch files outside `lifetime/layers/` here, and do not
  deploy or e-mail anything. Uncommitted files of other sessions stay as they are.
