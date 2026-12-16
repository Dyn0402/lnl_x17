# lnl_x17: the MX17 X17 experiment at INFN Legnaro

Started 2026-11-18. Two beam slots at LNL, on ⁷Li(p,e⁺e⁻)⁸Be with the n_TOF MX17 apparatus:

1. **Slot 1, the feasibility study** (`slot1_feasibility/`): two opposite arms, 8 working days on the CN in June or July 2027 (was 8 days on AN2000, and H2 2027, until 25 Nov). Proposal to the
   Jan 2027 PAC, **deadline 15 Dec 2026, 23:59 CET** (moved from 10 Dec).
2. **Slot 2, the physics experiment** (`slot2_physics/`): four arms with big plastics, a later PAC.

The physics, detector and reach studies behind this repo are in `~/PycharmProjects/x17_facility_search/lnl/` (and `budget/`,
`daq_trigger/`, `slow_control/`). The detector lives in MX17_Full_Geant / MX17_Geant. This repo holds the plan, the proposal
and the page; it does not duplicate those studies.

**Live page (unlisted):** <https://dylan-neff.web.cern.ch/facilities/lnl-test-items.html>: one page since 16 Dec 2026 for the
plan, the beam days and reach, the item list and budget, and Phase 2 (`lnl-feasibility.html` now redirects to it).

## Read this first (2026-11-18, reach updated 2026-11-19)

- **13 Dec: the thick PVT plate, its size, light and PMTs** (`thick_plastics/PLATE_SIZE.md`). Growing the 64 × 58 × 5 cm
  plate gains at most ~14 % in beam days, most of it by 70 × 64 cm (toy; Geant4 run R12z with an oversized plate cut
  to 14 faces is on lxplus). Ray tracer: no light fall-off from end to end, ~140 pe/MeV with one 2″ tube per end
  (65 pessimistic), ~10 % spread across the face. PMTs on the beam ends (upstream/downstream): on the side ends the
  guides of neighbouring arms collide; the bottom arm's upstream guide must pass the line's pump pipe. Fish-tails of
  5 cm UVT acrylic: in-house or glued by the vendor (ask TNE).
- **10 Dec: submitted.** Dylan submitted the proposal on Indico (event 50487), abstract **#34**, with the 15 authors,
  both PDFs of `proposal/out/submit/` and a note that he submits for Pierfrancesco, who is ill and could not
  (`correspondence/2026-12-10_indico_submission.md`).
- **9 Dec: go for submission; Dylan submits.** Gigi Cosentino (INFN LNS) wrote that the INFN co-proponents decided to
  submit. Digitizers may come from INFN groups; PMTs, HV and cables "can be sourced somehow"; the DREAM loan agreement needs
  the LNL director's signature (none confirmed). Pierfrancesco is still ill, so Dylan submits by 10 Dec, 23:59 CET.
  `correspondence/2026-12-09_cosentino_go_ahead.md`. Since 9 Dec the proposal has the wall-only pair trigger and no liquid
  cells (`proposal/TEXT_CHANGES_2026-12-09.md`). **10 Dec: final.** Mengoni's affiliation and wording applied, no marker
  left; the deadline moved to **15 Dec**; upload `proposal/out/submit/` (`proposal/SUBMISSION_FORM.md`).
- **8 Dec: Pierfrancesco ill; co-proponents' replies.** PF has a high fever and hands the 9 Dec meeting to Dylan. Answers to
  the budget questions: the JUNO liquid has its fluors, Ciro has the SiPM card design, a van is "in principle" fine,
  custom gas mixtures are expensive at LNL, the mechanics files will be resent. Massimi and Gervino approve the draft as is;
  Gustavino asks to stress the 3D tracking to the target and the θ acceptance vs ATOMKI and MEG II.
  `correspondence/2026-12-08_mastinu_budget_answers.md`, `correspondence/2026-12-08_coproponents_draft_proposal.md`.
- **27 Nov (later): same-arm pairs and the trigger acceptance (run L20, `sim2arm/SAME_ARM.md`).** At 441 keV ~2 × 10⁵
  selected same-arm internal pairs per beam day sit on ~5 × 10⁶ pairs from γ rays converting in the Cu hemisphere (×22 at
  every angle, no cut separates them); the same-arm sample measures the holder's conversions and scattering. Same ratio at
  1.10 MeV (estimate); the singles rate (and DREAM live time) already included them; the Al holder would cut them ~×5
  (estimate, R13). The 12 % opposite-arm acceptance is the TPCs' geometric one: with the trigger (small plastics) 0.8 % of
  X17 pairs remain (all rates include it). Also 27 Nov: references checked (`proposal/REFERENCES_CHECK.md`), γ monitor =
  PF's 2 cm BaF₂ (`slot1_feasibility/GAMMA_MONITOR.md`), site page audited, draft sent to Pierfrancesco.
- **27 Nov: a beam day is 18 h of CN beam** (was 24 h at 80 %, 19.2 h). 8 beam days = 144 h; 5.9 beam days at 1.10 MeV
  give **2.8 × R(ATOMKI)** (3.6 / 4.8 × as at n_TOF / no liquid), 260 beam days to 3σ. The proposal body now uses the 5
  pages the LNL submission page allows: figures at full width, a standard reference list.
- **26 Nov (evening): beam days.** Pierfrancesco: the CN can run 24/24, weekends included. We count **beam days** of 24 h
  with 80 % operator efficiency (19.2 h of beam). The request stays 8 days, now 8 beam days (~150 h): 5.9 beam days at
  1.10 MeV with the arms opposite give **2.75 × R(ATOMKI)** (3.5 / 4.6 × as at n_TOF / no liquid), 244 beam days to 3σ.
  Also from PF: beam spot FWHM below 5 mm, 70 L of liquid scintillator, a γ monitor from a 2 cm BaF₂ or a NaI(Tl), a D⁺
  number to come, GLIMOS unknown to him. `correspondence/2026-11-26_mastinu_cn_answers.md`, `slot1_feasibility/CN_BEAM.md` top.
  Older entries below count working days of 8 h (46 h at 1.10 MeV).
- **26 Nov (later): proposal reframed as a test and calibration run** (Dylan): not competitive with MEG II, so the aim is
  that the measured opening-angle distributions agree with Geant4 before a four-arm physics run proposed for late 2027.
  New Fig. 2: geometric pair acceptance against the opening angle, one lepton per arm and both in one arm, and the
  441 keV M1 internal pairs reaching the TPCs (`proposal/figsrc/acceptance.py`, geometry only; the same-arm Geant4
  selection and a single-arm trigger are still to do). The old reach figure is replaced by Fig. 4, "the road to the physics run" (`fig_road()` in make_figures.py: limit vs days and days to 3σ, one change at a time, with what this run tests); Table I folded into the text. On Overleaf since 27 Nov.
- **26 Nov: external conversions at ×100 (run L19) and the Li film known to ±50 %.** The 46 h at 1.10 MeV give
  **4.3 / 5.5 / 7.2 × R(ATOMKI)** (liquid working / as at n_TOF / none; 3.8 / 5.0 / 7.0 × before), ~200 days to 3σ;
  6.9 × to 3.6 × for a film 0.5 to 1.5 × as thick. The proposal, plan and page carry these numbers. Open: R13 (the Al
  holder's conversions rest on 2 MC events), R14 (Geant4 model of the opposite-arm conversions), T4 (day-1 film check).
  `sim2arm/EPC_L19.md`, `slot1_feasibility/LI_THICKNESS.md`, HANDOFF.md.
- **25 Nov: June or July 2027, not H2 2027.** The January call allocates beam from 20 Feb to 30 Jul 2027 (the call page prints
  2026). Pierfrancesco confirmed it on 25 Nov. Plan: both arms on cosmics by 14 May, install at LNL from 14 Jun, beam ~5–14 Jul
  (`slot1_feasibility/PLAN.md` §5, `correspondence/2026-11-25_mastinu_call_period.md`).
- **25 Nov: the CN, not AN2000** (AN2000 probably not available). The allocation is 8 days. The proposal asks 8 working days at 1 µA,
  assuming 8 h of beam per working day: day 1 scan + 1.10 MeV, day 2 H₂⁺ at 0.883 MV for 441 keV (else 1.10 MeV), days 3–7
  at 1.10 MeV, day 8 adjacent. That is 46 h at 1.10 MeV: 4.3 × R(ATOMKI) with the L19 external conversions of 26 Nov (2.66 × needs 120 h; 3.8 / 2.35 × before L19). Implications and the 2/4 µA fits: `slot1_feasibility/CN_BEAM.md`.

- **Reach against cost, whole programme (8 Dec, `planning/reach_cost.py`, page tab "Reach vs cost").** Beam days to 3σ at
  R(ATOMKI). Two arms (common €14.9k): 4 small plastics 216, + Al end piece (€2.0k) 31, liquid 2 bars (+€7.1k) 40, both 3.3.
  Four arms (common €58.3k, Lean): as at n_TOF 531 and 59 with the Al end piece (Geant4); big plastics (+€27k) 17 and 1.0;
  liquid 5 cm from the 70 L (+€51k, or +€16k if 16 PMTs are lent) 24 and 1.5; 8 cm with 32 × 3″ PMTs (+€124k) 18 and 1.1.
  Four arms with the same detectors gain only ÷1.4–1.8 (Geant4); the Al end piece and a full-coverage energy detector
  are the two large steps. Only the no-liquid rows are Geant4; the rest are toy scalings until the Geant4 run S14.
- **Gas sensors, are they worth it (8 Dec, `gas/SENSOR_VALUE.md`):** yes, but not to calibrate the reconstruction. At LNL the
  tracks give the drift velocity to better than 1 % within minutes, and slot 1 needs it only to a few percent. The sensors pay
  by showing where the water enters (windows, feeds, flow, slot-2 mixer) and by helping to run the 9 beam days. An exhaust
  sensor does not lag the chamber. Minimal set ~€1.5k: 3 modules, logger, 2 hall sensors. Open: Dylan wrote "not planning" to
  build them while plan.py `slow` has them as "need" **(ask)**.
- **Gas cost (8 Dec, `gas/COST_STUDY.md`):** the planned premix Ar/CO₂/iC₄H₁₀ 93/5/2 is ~€106/m³ (CERN store, checked
  8 Dec); Ar/CH₄/CO₂ 93/5/2 €62, Ar/CO₂ 93/7 €24, Ar/CO₂ 92/8 €6, own mixer ~€8 + €5–9k hardware. Slot 1 uses ~11 m³
  (€1.8k planned), slots 1+2 ~52 m³ (€6.4k). Ar/CO₂ 93/7 drifts like 93/5/2 (lacks only the isobutane's quenching).
  **Decided (Dylan, 8 Dec): 93/5/2 stays the baseline, Ar/CO₂ 93/7 (or 92/8) is the cheaper backup, tested in M5.**
  No mixer for slot 1; a 3-gas mixer pays only beyond ~75 m³. Note: <https://dylan-neff.web.cern.ch/notes/lnl-gas-cost.html>.
- **Gas (26 Nov, `gas/GAS_STUDY.md`):** the drift is limited to ≤ 700 V (A sparked at 800 V at n_TOF), so ≤ 224 V/cm on B.
  Water moves the drift-velocity peak up; only low-quencher non-flammable premixes (Ar/iC₄H₁₀ 98.2/1.8, Ar/CH₄ 96/4) peak in
  that window with 0.1–0.5 % water (v within 7–8 % at ~175 V/cm, D_T ~520–570 µm/√cm). NSW 93/5/2 spreads 39 % (peak above
  450 V/cm); 95/5 is flammable. Keep the water below 0.5 % (lines now critical); bench test M5 decides.
- Pierfrancesco (18 Nov): ask for an **X17 feasibility study**, ~8 days, measure in H2 2027 (changed 25 Nov to June–July, see above); he does the informal contact;
  co-proponents Massimi, Mengoni, Gervino, Gustavino, Cosentino (`correspondence/2026-11-18_mastinu_pac.md`).
- Set-up: Micromegas A (ready) + B (drift fix by Stephan), 2 SiPM walls, 4 small plastics (PMTs to find), ~24 digitizer channels,
  half of DREAM. Cash ~€8k critical for the test (+€5k low-, +€8k high-budget upgrades) if every loan comes through. 25 Nov: LEMO cables + Ts
  from n_TOF (very likely), NIM modules + DREAM LV rented from the CERN pool (hopefully); `slot1_feasibility/PLAN.md` §7.
- **Geant4 two-arm study (19 Nov, `sim2arm/TWO_ARM_STUDY.md`, note
  <https://dylan-neff.web.cern.ch/notes/lnl-two-arm-run.html>):** 5 days at 1.10 MeV, 11 µm Li, horizontal pair: expected 90 %
  limit **0.93 × R(ATOMKI)** with the liquid cells working, **1.19 ×** as at n_TOF, **1.78 ×** without them (MEG II: 2.07 ×). An
  ATOMKI-size signal would show at 0.7–1.4σ: a limit, not a 3σ test. Plan: cosmic nights with the arms **vertical** before the
  beam (the veto test), **horizontal** for the beam days, opposite arms (turning them in costs time), 441 keV for one day
  (~600 pairs/day, not 6–12k), ½ day adjacent for external conversions. Bring the liquid cells (×2–4 in days).
- **The liquid (4 Dec, `liquid/LIQUID_PLAN.md`, toys):** 70 L of the JUNO liquid (LAB). The n_TOF cells gave ~1 pe/MeV
  (Al liner in a 2 cm slab, one 1.5" PMT through a funnel), so a muon sat at the threshold. Use the liquid for the energy,
  8 cm deep, in clear acrylic bars right behind the SiPM wall, read at both ends: 48 L for two arms, 11 pe/MeV with the
  plastics' 2" PMTs, 23 with 12 × 3". Thin cells cost ×4–6 in days. Next: liquid sample + one prototype bar (S13), Geant4 (S14).
- **Liquid cells in (PF, 20 Nov):** the proposal assumes two 45 × 45 × 2 cm cells in new cans (2.35 × R(ATOMKI) in 5 d with the built
  hemisphere, 4.3 × without). Thicker (4 cm, 2 + 2 in series) and wider cells from ~60 L: `slot1_feasibility/LIQUID_CELLS.md`, S6–S8.
- ~~AN2000, not CN~~ (superseded 25 Nov): the CN starts at 0.8 MV; 441 keV only with an H₂⁺ beam (CN_BEAM.md §2).
- Next: P1 (outline + questions to Pierfrancesco), P3 (INFN-AAI account), R5 (proposal text from sim2arm, Overleaf), draft v1 by 27 Nov.

## Map

| path | what |
|---|---|
| `slot1_feasibility/PLAN.md` | the feasibility study: set-up, beam days, reach, timeline, budget, risks |
| `liquid/LIQUID_PLAN.md` | the JUNO liquid (4 Dec): why the n_TOF cells failed (~1 pe/MeV), depth and light against beam time, the builds for 70 L, the bench test; toys in `liquid/toy/` |
| `slot1_feasibility/LIQUID_CELLS.md` | the liquid cells: 2 × 2 cm baseline (20 Nov), thicker or wider ones from ~60 L |
| `slot1_feasibility/LI_THICKNESS.md` | the Li film known to ±50 % (25 Nov): yields, LiOH, reach for 17 film scenarios (§8 with L19), the in-beam thickness from the 1.10 MeV / 441 keV yield ratio; `sim2arm/li_thickness.py` |
| `slot2_physics/PLAN.md` | the full experiment, outline and hand-over |
| `proposal/STRUCTURE.md` | how an LNL PAC proposal is built (rules, submission, review) |
| `proposal/latex/` | the draft in the LNL template: `main.tex` (both parts), text in `abstract_content.tex` + `body_content.tex` (`make`, `make zip`); on [Overleaf](https://www.overleaf.com/project/6afdf0e8d237ac71ebb14b1f) |
| `proposal/lnl_template/` | the official LNL templates from Indico 50487 |
| `planning/plan.py` | **single source** of tasks, phases, milestones, hardware, budget, questions, risks → `planning/out/plan.json` |
| `planning/test_items.py`, `test_items_core.py` | the **item list of the two-arm test** (6 Dec): every item with its count, provider, state and cost for three set-ups (small plastics; liquid with 2 or 3 bars per arm), and the cable-by-cable connection table → `planning/out/test_items.json`, `.csv`. `plan.py` takes its BUDGET numbers from it (`budget_from_items`). The three audit reports behind it are in `planning/audit_2026-12-06/` |
| `gas/COST_STUDY.md` | the gas cost against its performance (8 Dec): CERN store prices checked, third-party prices, own mixer, flow and water, recommendation |
| `gas/SENSOR_VALUE.md` | are the gas sensors worth ~€2k for the LNL test (8 Dec): what the tracks calibrate alone, what only the sensors give, the lag, recommendation |
| `gas/GAS_STUDY.md` | the Micromegas gas: Magboltz study of 18 mixtures × water at ≤ 700–800 V drift, ISO 10156 flammability, recommendation (26 Nov) |
| `sim2arm/` | the Geant4 two-arm study: `TWO_ARM_STUDY.md`, the fit cut to one arm pair, L15/L16 condor jobs, the slide note |
| `sim2arm/EPC_L19.md` | external conversions at ×100 statistics (run L19, 26 Nov): 21/day at 1.10 MeV, 74/day at 441 keV, signal-like; 195 d to 3σ, 4.3 × in 46 h; §8 the follow-up checks (cosmics ×2.5, μ 3°, 4 µA). Fits: `run_l19.sh`, `run_l19_full.sh`, `run_l19_all.sh` (the reach grid the page reads), `run_l19_checks.sh` |
| `sim2arm/PREDICTIONS.md` | Geant4 predictions of every observable of the run and the 3D event view (page tab "Predictions"): `predictions.py`, `events3d.py`, run L17 |
| `planning/model3d.py`, `site/model3d.js` | the **3D model** of the two-arm test (7 Dec): every physical part at its size (Geant4 as-built chambers, item-list sizes, standard sizes, or marked guesses), linked to its items; the "3D model" tab of the item-list page (three.js). Beam and cosmic positions of a concept stand, a clearance check, colour by section, status or where each size comes from → `planning/out/model3d.json` |
| `planning/mx17_cad_mesh.py` | the Micromegas of the 3D model meshed from the CEA v1.3 STEP (7 Dec) → `site/assets/mx17_module.bin` (loaded next to the page), `planning/out/mx17_mesh.json` |
| `slot1_feasibility/PLASTICS_COUNT.md` | how many small plastics per arm (7 Dec): 4 per arm as a turned 2 × 2 give ×3.0 the pairs with an energy on both legs (toy, `plastics_count.py`) for +€157 of cash |
| `mechanics/` | the **stand** (7 Dec): `CAD_INVENTORY.md` lists every 3D file we have (master copy on EOS `/eos/experiment/ntof/data/x17/cad/`) and what is missing (the n_TOF frame's CAD); `STAND_REUSE.md` + `stand_reuse.py` (CadQuery): the n_TOF frame on its side on two trestles, arms remounted between cosmic and beam positions, clash check, parts list ~€1.6k |
| `planning/reach_cost.py` | **reach against cost for the whole programme** (8 Dec): 7 two-arm scenarios (2 or 4 small plastics, liquid with 2 or 3 bars, with or without the Al end piece) and 8 four-arm scenarios (small plastics, big plastics, liquid 5 cm with 2″ PMTs, liquid 8 cm with 3″ PMTs, each with either holder). Cost = cash on top of the stage's common cost (two arms €14.9k from the item list; four arms €58.3k, the Lean preset of `x17_facility_search/budget/items.py`). Reach = four Geant4 anchors (no liquid; 2 or 4 arms; Cu or Al holder) × geometric toy (`plastics_count.py`) × liquid pair toy (`liquid/out/`) × 1.8 on the Cu holder (the toy checked on the Geant4 big plastics, FEASIBILITY_SIM §19.3): scaling estimates until S14. Page tab "Reach vs cost" (`lnl-feasibility.html#cost`) |
| `planning/two_arm_estimates.py` | the two-arm reach rows from `sim2arm/out/summary_reach_pass2*.csv` → `planning/out/two_arm_reach.csv`, `beam_days.csv` |
| `proposal/figsrc/make_figures.py` | the proposal figures at print size (`proposal/latex/figures/fig_event`, `fig_predictions`, `fig_reach`, the n_TOF photo); `make_ntof_fans.py` redraws the n_TOF run-145 tracks |
| `planning/figures.py` | the reach figure of the page (`proposal/latex/figures/limit_vs_days.*`; no longer in the proposal) |
| `site/page_template.html`, `site/build_page.py` | the page ([lnl-test-items.html](https://dylan-neff.web.cern.ch/facilities/lnl-test-items.html)): items, budget, cabling, detector view, 3D model, Trigger tab, and the plan tabs. Its comments use the Apps Script of the four-arm budget page. `build_page.py` builds it and the redirect `lnl-feasibility.html`, and copies both into dylan-cern-site |
| `site/plan_panes.html`, `site/plan.js` | the plan tabs (from the old feasibility page, merged 16 Dec 2026): the overview's plan block, Timeline, Tasks, Risks & questions, Beam & reach, Reach vs cost, MM readout, Phase 2; data from `planning/out/plan.json`. The Predictions tab (`predict_pane.html`, `predict.js`, `predict3d.js`) is inlined into them |
| `correspondence/` | short summaries of the e-mails that set decisions |
| `fresh_look/FRESH_LOOK.md` | a fresh look (4 Dec): other ways to make the measurement. 13 detector concepts on one toy footing, the no-budget detector (helium TPC in a solenoid), ideas close to our hardware (SiPM-wall trigger, crystal walls on loan, deep field cages), ideas different in kind (inverse kinematics, γγ with the n_TOF BaF₂ calorimeter, boron target, LNGS). A study with scaling estimates; four literature reports in `fresh_look/research/`. Two decisions came out of it (4 Dec): the PAIR trigger goes wall-only (`plan.py` S10, S11) and the energy is measured with plastic or the JUNO liquid, with the best resolution for a reasonable cost as the next question (S12) |

## Update the page

```
python3 planning/two_arm_estimates.py && python3 planning/figures.py   # if the reach changed
python3 proposal/figsrc/make_figures.py      # the proposal figures (after a new pass or reach table)
make -C proposal/latex && make -C proposal/latex zip   # if the proposal changed
WORK_DATA=/media/ucla/work ~/PycharmProjects/nTof_x17/.venv/bin/python sim2arm/predictions.py   # Predictions tab numbers
WORK_DATA=/media/ucla/work ~/PycharmProjects/nTof_x17/.venv/bin/python sim2arm/events3d.py      # its 3D events (L17)
python3 site/build_page.py                   # writes into ~/PycharmProjects/dylan-cern-site
cd ~/PycharmProjects/dylan-cern-site && python3 scripts/build.py && scripts/deploy-eos.sh
```
