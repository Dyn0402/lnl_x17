# Liquid scintillator cells: baseline for slot 1, and wider or thicker ones

> **Superseded in part on 2026-12-04 by `../liquid/LIQUID_PLAN.md`:** the n_TOF cells gave ~1 pe/MeV (light collection,
> not the liquid); the plan is now 8 cm deep acrylic bars right behind the SiPM wall, read at both ends (48 L for two arms).
> The liquid is LAB (flash point ~143 °C), so the safety point 4 of §3 is much smaller than feared. §1 (the proposal
> baseline) and §4.1 (Geant4 R11) still hold.

Written 2026-11-20 after Pierfrancesco's e-mail (`../correspondence/2026-11-20_mastinu_target_liquid.md`): the liquid is
there, the cans must be remade, and the PMTs are short. Everything below except §1 is a **scaling estimate** until a
Geant4 run replaces it (task S7).

## 1. Baseline for the proposal

- **Two cells, one per arm, 45 × 45 × 2 cm, in new cans**, behind the two small plastics, as the n_TOF cells
  (MX17_Full_Geant `include/SimConfig.hh`: slab 45.1 × 45.1 × 2.12 cm outer, 2.6 mm CFRP wall, funnel + neck to one
  PMT, 6.5 L each with the faces bulged; front 12.3–12.7 cm behind the SiPM-wall container, ≈ 47 cm from the beam).
- This is the simulated **"liquid working"** case of `../sim2arm/TWO_ARM_STUDY.md` §0 (response a = 0.5 √MeV, c = 15 %,
  "LNL calibrated"): **2.35 × R(ATOMKI) in 5 days** with the built Cu hemisphere (151 d to 3σ). As at n_TOF: 3.10 ×;
  without the liquid: 4.32 × (×3.4 in days).
- Needs: 2 new cans, 2 PMTs + bases (S1), 2 digitizer channels (already in the ~24), ~13 L of liquid.

## 2. Pierfrancesco's option: 4 cm in parallel or 2 cm in series

His words: "two detectors 4 cm thick in parallel, or two detectors 2 cm thick in series" (to clarify: per arm or in
total; question in `planning/plan.py`).

- Why thickness matters: 2 cm of scintillator stops neither lepton of an 18 MeV pair (the soft one carries 3–8 MeV and
  needs ~2–4 cm, the hard one more). The four-arm study found that **5 cm is a calorimeter and 2 cm is not**: E_sum
  separates γ₀ from γ₁ pairs at 1.2σ with 5 cm plates and 0.6σ as built (x17_facility_search `lnl/FEASIBILITY_SIM.md`
  §9 and the response table before it).
- Two 2 cm cells in series give the same 4 cm of liquid with a depth split (two PMTs per arm), which also tells a
  stopping soft lepton from a crossing one; one 4 cm cell needs one PMT.
- Not known without Geant4: how much of the 4.3 → 2.35 × gain comes from E_sum, and how much more 4 cm adds.

## 3. Wider cells instead of the big plastics

The full experiment was planned with four big plastics (4 × ~78 × 80 × 5 cm, worth ×13–15 in running time,
`FEASIBILITY_SIM.md` §9: mostly acceptance, a leg in both arms ×7, and calorimetry ×1.5). Since the cans are remade
anyway, they could be made wide enough to play that role, within the liquid we have (**70 L**, Pierfrancesco 26 Nov; ~60 L assumed before).

**Acceptance saturates** (the §9 geometric toy, 5 cm plates, relative days; it is an estimate calibrated on Geant4):

| square side | 45 | 50 | 55 | 60 | 65 | 70 | 75 cm |
|---|---|---|---|---|---|---|---|
| days, plates at R = 41 cm (where the small plastics are) | 3.4 | 2.3 | 1.7 | 1.4 | 1.26 | 1.22 | 1.20 |
| days, plates at R = 35 cm (right behind the SiPM wall) | 1.95 | 1.42 | 1.22 | 1.19 | 1.19 | 1.19 | 1.19 |

The Micromegas (40 × 36 cm) set the cone, so past ~60 cm (at 35 cm) or ~70 cm (at 41 cm) nothing is gained. At the
present cell position (47 cm) the same cone needs ~80 cm.

**Liquid needed** (slab + ~2.5 L of funnel and neck per cell, as the n_TOF cans: 6.5 L for 45 × 45 × 2 cm):

| side × thickness | per cell | 2 arms | 4 arms |
|---|---|---|---|
| 45 × 45 × 2 (baseline) | 6.5 L | 13 L | 26 L |
| 60 × 60 × 2 | 9.7 L | 19 L | 39 L |
| 60 × 60 × 3 | 13.3 L | 27 L | **53 L** |
| 60 × 60 × 4 | 16.9 L | 34 L | 68 L |
| 70 × 70 × 4 | 22.1 L | 44 L | 88 L |
| 70 × 70 × 5 | 27.0 L | **54 L** | 108 L |
| 80 × 80 × 4 | 28.1 L | **56 L** | 112 L |

So with ~60 L:
- **Two arms (slot 1)**: a big-plastic-class leg is within reach, e.g. 70 × 70 × 5 cm or 80 × 80 × 4 cm per arm.
- **Four arms (slot 2)**: about 60 × 60 × 3 cm per arm, placed where the small plastics are now (35–41 cm). That keeps the
  acceptance (1.2–1.4 d vs 1.2 d for 75 cm in the toy) but gives 3 cm instead of 5 cm of calorimeter. More liquid, or
  plastic for two of the arms, would close the gap.

Open points before this can replace the big plastics:
1. The trigger leg is now SiPM bar × plastic. A wide cell behind (or instead of) the small plastics would have to form the
   leg itself: timing (the liquid is fast, but one PMT on a 70 cm cell has a position-dependent delay), threshold, rates.
2. Light collection on a 70–80 cm cell with one PMT: the n_TOF cells were threshold-limited (FEASIBILITY_SIM C4). Probably
   two or more PMTs per cell; PMTs are already short.
3. Weight and mechanics: 54 L of liquid per arm is ~47 kg plus the can, on the arm stand.
4. Safety: flammable liquid (if EJ-301/BC-501A-like) in the hall: LNL rules, with the gas premix (L2).

## 4. Liquid in front: right behind the SiPM wall, the plastics behind it (Dylan, 20 Nov)

**Superseded by Geant4 (§4.1, 21 Nov):** layout C gives no gain over layout A. The toy below is kept for the record.

Code: `../sim2arm/leg_layout.py` → `../sim2arm/out/leg_layout.csv` (15 s). **A scaling estimate:** the geometric leg
toy of `FEASIBILITY_SIM.md` §9 (fitted to the Geant4 X17 pair-tags), horizontal pair only, counting in 125–155°; days
∝ B/S², applied to the Geant4 hemisphere reach (151 d to 3σ, 2.35 × R(ATOMKI) in 5 d, liquid working).

| layout | X17 pairs | days to 3σ | 90 % limit in 5 d |
|---|---|---|---|
| A. as now: leg = SiPM × plastics (2 × 20×30); liquid behind, energy only | ×1 | 151 | 2.35 × |
| B. as now, but the liquid also makes a leg | ×1.7 | ~83 | ~1.7 × |
| **C. liquid 45×45 right behind the SiPM wall, the 2 plastics behind; leg = SiPM × (liquid OR plastic)** | **×4.2** | **~34** | **~1.1 ×** |
| D. as C with 3 plastics (60 × 30) behind | ×4.8 | ~30 | ~1.0 × |
| E. 3 plastics 60 × 30, no liquid in the leg | ×1.9 | ~79 | ~1.7 × |
| F. a 60 × 60 cell right behind the SiPM wall | ×7.2 | ~20 | ~0.85 × |

- **The gain is the trigger leg, not the order as such.** Today a lepton needs a SiPM bar and a 40 × 30 cm plastic; the
  liquid only adds energy. A 45 × 45 cell 10 cm closer covers ~4× more pairs, and the IPC grows with it (S/B unchanged),
  so the days fall as 1/S. B shows half of it with the cell where it is now.
- **The plastics behind add almost no acceptance** (C with or without them is the same): they sit in the cell's shadow.
  Their use is calorimetry: 2 cm liquid + 2 cm plastic stops more of the soft lepton. The third block (D) gains ×1.15 in
  the toy, and less in reality, since a lepton loses ~4 MeV in the liquid before reaching it. Possible (8 plastics exist,
  inventory `plast_small`), but it costs 2 more PMTs, which are short.
- **Not in the toy, for the Geant4 run:** cosmics (half of the selected background with the hemisphere; their legs grow
  with the area too, so they should scale roughly like the IPC); the E_sum window for leptons that hit only 2 cm of
  liquid (worse calorimetry outside the plastics); the extra energy threshold to reach the plastics.
- Mechanics: the gap SiPM wall → plastics is 6.1–6.5 cm; the n_TOF can (2.1 cm, faces bulged ~1.3 cm each) would fit, and
  the new cans can be designed for it (ask). Trigger: the leg uses the liquid PMT in the 20 ns coincidence; the
  arm-to-arm TOF stays on the SiPM walls. Beam singles roughly double (~150 Hz per arm at 1.10 MeV): fine for DREAM.

### 4.1 Geant4 of layout C (runs R11 + R11b, 21 Nov): no gain over the baseline

We simulated layout C in Geant4. The geometry is the built Cu hemisphere with the n_TOF liquid can 1.6 cm behind the SiPM
wall, and the leg is SiPM AND (plastic OR E_ls ≥ 1.7 MeV). Run R11 (830 jobs) gave the signal, the cosmics and a first
set of beam backgrounds. Run R11b (900 jobs) added ×3 the beam MC at 18.15 MeV and in gam_8Be, and ×4 at 15.1 MeV. Every
job of both runs started once and exited 0. The reach fit is the pass-4 fit (`TA_LAYOUT=lsf16`, `sim2arm/run_r11.sh`).
The outputs are `sim2arm/out/summary_reach_r11li11.csv` (11 µm) and `summary_reach_r11.csv` (20 µm). The R11-only fits
are kept as `summary_reach_r11*only.csv`.

The table below gives the days to 3σ for the horizontal pair at MM 15° + TOF with an 11 µm film. Section 1.3 of
TWO_ARM_STUDY defines the two estimators. The direct estimator uses the configuration's own tables, and the transplant
puts its rates and angle residuals on the dense baseline MC.

| layout | response | direct | transplant | geometric mean | 90 % limit in 5 d |
|---|---|---|---|---|---|
| A. pass 4 (L18) | LNL calibrated | 189 | 120 | 151 | 2.35 × |
| C. R11 only | LNL calibrated | 197 | 43 | 91 | 1.83 × |
| **C. R11 + R11b** | LNL calibrated | **284** | 47 | 115 | 2.05 × |
| A. pass 4 (L18) | n_TOF as is | 321 | 215 | 263 | 3.10 × |
| C. R11 + R11b | n_TOF as is | 324 | 115 | 193 | 2.66 × |

What the simulation shows:
- **The X17 acceptance grows ×2.5, not ×4.2** (horizontal pair, signal region 130–155°, E_sum window). The toy
  overestimated the gain in acceptance.
- **The backgrounds grow faster than the signal.** In the signal region the IPC (E1) grows ×2.3, the γ₁ pairs ×7 and the
  cosmics ×3.5. The cosmics are 56 % of the background there, against 40 % in pass 4. So the toy's assumption "S/B
  unchanged" does not hold.
- **With more MC the direct estimator got worse, and it is now stable.** It went from 197 to 284 days. The floor now
  changes it by only 7 % (raw 266 d), against 15 % before. This means that the thin R11 tables were optimistic, and the
  direct estimator is now set by the physics rather than by the MC. Compared with the direct estimator of pass 4 (189 d),
  layout C needs 1.5 × more days.
- **The transplant does not apply to this layout.** It stayed near 45 d with more MC, because it uses the baseline MC for
  the beam shapes. In R11, 86 % of the arm energy of an X17 pair is in the liquid, against 14 % in pass 4. The transplant
  keeps the baseline's energy shapes, so it misses that the energy response is now the liquid's. For the LNL calibrated
  response the X17 E_sum width grows from 2.15 to 2.56 MeV, and for the n_TOF response from 2.4 to 4.7 MeV. For this
  reason the geometric mean (115 d) is not a meaningful number here, and we use the direct estimator.

What this means: layout C does not beat the baseline in Geant4. Its own MC gives 1.5 × more days to 3σ than layout A.
The proposal keeps the baseline: two 45 × 45 × 2 cm cells behind the plastics, 151 d to 3σ and 2.35 × R(ATOMKI) in 5 d.
The toy of §4 was wrong for two reasons. It overestimated the gain in acceptance, and it assumed that the backgrounds
scale like the signal.

Limits of this result: we simulated one position (1.6 cm behind the SiPM wall) and one leg threshold (1.7 MeV). A higher
liquid threshold or a cosmic veto might recover part of the gain, but we have not simulated them. Layout F (a 60 × 60
cell in front) would grow the cosmics in the same way and is not expected to do better.

## 5. To do (plan.py)

- **S6** Geant4 thickness scan of the liquid (2, 2 + 2 in series, 4, 5 cm; two arms, the hemisphere, L18 tables):
  expose `ls_slab_thick_cm`, `ls_slab_u/v_cm`, `ls_fill_liters` and the cell position on the MX17_Full_Geant command line.
- **S7** Geant4 run with an oversized liquid cell (like `--big-plastic`; cut smaller squares offline) at 35, 41 and 47 cm:
  replaces the toy above; decides whether wide cells replace the big plastics for slot 2.
- **R11** done 21 Nov (§4.1): layout C needs 1.5 × more days than the baseline in Geant4. The baseline stays.
- **S8** Ask Pierfrancesco: how much liquid (answered 26 Nov: 70 L), which liquid, who remakes the cans, how many PMTs exist, and what he
  means by "in parallel / in series".
