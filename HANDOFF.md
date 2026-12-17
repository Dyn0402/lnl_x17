# Handoff

## Thin scintillator layers for the X17 lifetime (run TAU3) — updated 2026-12-17 (dylan-MS-7C84)

**Resume:** parked for the Physics Run (Dylan, 17 Dec). When it is taken up again: simulate an Al or larger clamp ring first.

**Goal:** can thin scintillator layers behind a flat Li target measure the X17 lifetime, and how many layers do we need?

**Done:** all 7,020 TAU3 jobs, 60 combined tables (EOS `lnl/TAU3/sel/`), analysis and write-up: `lifetime/layers/LAYERS_SIM.md`
(summary in `lifetime/X17_LIFETIME_PLAN.md` §7.2). 3 × 250 µm: ±1.0 ps on 4.9 ps in 15 live days (±0.8 with an Al ring, estimate).
Four errors in the analysis scripts were fixed on the way (LAYERS_SIM.md §6).

**Decision (Dylan, 17 Dec):** the layers are an idea for the final measurement (Physics Run), not for the Test Run. No ring run now.

**Next steps, when it is taken up again:**
1. Ring run: Al ring and a ring at larger radius, `--conv-bias holder:N` without bias in the layers (a few hundred core-h, estimate).
2. Bench test of the light of 100 and 250 µm sheets (MECHANICS.md §2).
3. Cross-check the plain search with the flat Al target: 0.5 live days to 3σ against 22.5 for the Cu hemisphere. Do not quote it before.

**Gotchas:**
- Run with `~/PycharmProjects/nTof_x17/.venv/bin/python`, `WORK_DATA=/media/ucla/work`.
- `two_arm_nd.combine_common` keeps only the columns all tables share: a weight column must be in every table.
- The simulation code is on MX17_Full_Geant branch `lnl_layers` (not merged).
- The combined tables are only on EOS (the desktop copy was deleted 17 Dec): `rsync -rt lxplus:/eos/experiment/ntof/data/x17/lnl/TAU3/sel/
  $WORK_DATA/x17_facility_search/sel_tau3/` (11 GB), then `layers_an.py` (5 min), `layers_search.py build` and `reach` (~2 min per stack).

## LNL run-plan page (one page, Test Run and Physics Run) — updated 2026-12-16 (dylan-MS-7C84)

**Resume:** done and live at <https://dylan-neff.web.cern.ch/facilities/lnl-run-plan.html>; next: redo the liquid set-ups once S15 decides.

**Goal:** one page for the LNL programme (Dylan, 16 Dec): the Test Run (two arms, June–July 2027) and the four-arm
Physics Run. It replaced `lnl-feasibility.html` and `lnl-test-items.html`. Both are deleted (404, no redirect, Dylan's
choice), and every link on the site, the facility dashboards and the budget page points at `lnl-run-plan.html`.

**Done (all 16 Dec, deployed):**
- Merge: `site/page_template.html` (was `items_template.html`) + `site/plan_panes.html` + `site/plan.js` (the old plan tabs
  in one function, `window.PL`; data `planning/out/plan.json`). Tabs in groups: Overview · Plan (Timeline, Tasks, Risks &
  questions) · Physics (Beam & reach, Predictions, Reach vs cost) · Apparatus (Detector view, 3D model, Trigger, MM
  readout) · Items & budget · Physics Run · Comments. `site/template.html` deleted. Out of date and dropped: the deadline
  countdown, the proposal-sprint calendar, the Proposal, Set-up, Hardware and old Budget tabs (plan.py HARDWARE, BUDGET,
  PROPOSAL stay as data, not drawn).
- Overview, top to bottom: phase strip (hover = dates; click opens that phase's timeline bars, tasks due and milestones,
  click again closes; closed by default, takes no space) → items and cash (the €14.8k cash tile leads; the DREAM loan and
  the at-risk tiles are greyed) → "What the run measures" as four Geant4 plots from `sim2arm/out/predictions.json` →
  about the run (proposal PDFs, links) → decisions. Phase texts are hand-written in `STEPS` in `site/plan.js`.
- Names: "Phase 2" → "Physics Run", "two-arm test" → "Test Run" everywhere visible; title "LNL X17 Run Plan: Test Run and
  Physics Run"; one-line tagline (`test_items.py` tagline, CSS nowrap). The tab id stays `#phase2`.
- plan.py: Physics Run block (SLOT2: R12n calorimeter, lifetime, 25 Nov budget totals, road with bars); milestones
  (submitted 10 Dec); P3, P4 done; P10 "before the PAC"; answered questions and the deadline risk removed.
- Pure argon bottle (Dylan, 16 Dec, "for flushing the detectors and other utility"): item `gas_ar` (50 L, 10.6 m³, CERN
  store CHF 77 → €82, high €160), `gas_reg` now 3 borrowed regulators; drawn in `model3d.py` (`bottle_ar`, grey with a
  green shoulder, in the gas stand); plan.py gas line and task L2 mention it.

**Next steps / open:**
1. The item list still prices the liquid as 2 or 3 bars per arm (configs `liq2`, `liq3`); the 11 Dec baseline is one plate
   or cell per arm. Redo these configs when S15 (TNE plate quote) is decided.
2. Reach vs cost still draws the 8 Dec scaling estimates for the four-arm calorimeters (a note on the tab says so). Add the
   R12n Geant4 points.
3. The argon bottle has no line drawn: it "connects in place of a premix bottle". A flush branch (tee + valve) would be a
   new item if Dylan wants one.

**Gotchas:**
- Ticks are per browser (localStorage `lnl-feas-*`); "asked" ticks are keyed by question text since the merge.
- Build: `python3 site/build_page.py` writes `site/out/lnl-run-plan.html` and copies it (plus the proposal PDFs) into
  dylan-cern-site; then `python3 scripts/build.py` there, commit on master, and rsync `facilities/lnl-run-plan.html`
  (and `facilities/lnl/`) to `lxplus:/eos/user/d/dneff/www/`. `build_page.py` changes the site files, so commit before
  `git pull --rebase` there.
- Check in headless Chrome: `--use-angle=swiftshader --enable-unsafe-swiftshader` makes the 3D tabs render without a GPU.

## New M1 cards and readout boards: price asked at CERN MPT — updated 2026-12-16 (dylan-MS-7C84)

**Resume:** wait for Bertrand Mehl's price and lead time (asked 16 Dec; CERN closed 23 Dec – 5 Jan), then update the budget.

**Goal:** know what new M1 cards and readout boards would cost, for the 2027 measurement at LNL.

**Done:** Dylan asked for a rough price and lead time for 16 M1 cards and 4 readout boards. Record, and what the 2025 offers
tell us: `correspondence/2026-12-16_mehl_m1_boards_request.md`.

**Next steps:**
1. No answer by about 12 Jan: a short reminder. For M1 cards by 31 March with 8 weeks of lead time, the order must go
   out in January.
2. With the answer: replace the €2k per card guess in `planning/plan.py` (`m1new` and its BUDGET line) and in
   x17_facility_search `budget/items.py` (`m1`), then rebuild both pages. Prices from CERN: ask Dylan before
   they go on a public page.
3. Ask Stephan whether any of the 8 readout boards of 2025 are left.
4. Optional (offered, Dylan has not answered): compare the noise per channel of the four chambers in the n_TOF pedestals.

## SiPM wall summing board: schematic from Ciro — updated 2026-12-16 (dylan-MS-7C84)

**Resume:** ask Pierfrancesco which 12 V supply fed the boards at n_TOF, and Ciro for the Gerbers and the SiPM model.

Ciro sent the schematic and the board drawing. The analysis is in `~/PycharmProjects/MX17_Documentation/sipm_wall/summing_board/README.md`
(shared by n_TOF and the facility studies); the originals are on EOS, `/eos/experiment/ntof/data/x17/sipm_wall_board/`, not in
git because the repos are public. For LNL: 4 boards per wall confirmed (12 bar ends in, 3 outputs each); the fourth LEMO is the
bias input, not an output; the boards need +12 V (~0.25 A for 8, estimate), not ±6 V (new item `wall_lv`); leave ENABLE unplugged.
LNL page and item list updated and deployed (15 Dec). The undershoot after the flash is an n_TOF matter (nTof_x17 HANDOFF); LNL has no flash.
**Decision open (Dylan):** commit Ciro's files to the public repo, if he agrees?

## Thick PVT plate: size, light, PMT ends, guides — updated 2026-12-14 (dylan-MS-7C84)

**Resume:** `thick_plastics/PLATE_SIZE.md` is written except §2.3 (Geant4 run R12z, on lxplus). When R12z is fitted:
`python3 thick_plastics/r12z_summary.py && python3 thick_plastics/size_figs.py`, then put the Geant4 days in Table 1,
§2.3, the summary point 1 and the README line.

**Goal (Dylan, 13 Dec):** for the 64 × 58 × 5 cm PVT plate (CELL_DESIGN §11c option B): the reach gain when the plate
grows at fixed aspect ratio; how it is built; light propagation from one end to the other; PMTs on the side ends
(left/right) or the beam ends (top/bottom); build or order the light guides.

**Done:**
- Toy size scan (`plate_size_toy.py`, anchored to R12n 22.5 d): 70 × 64 −9 %, 76 × 69 −12 %, no edge −14 %; the
  aspect-ratio and square families coincide per m²; 56 × 51 +34 %. The plate is short along the beam (5 % of the
  accepted leptons beyond |v| = 29 cm).
- Ray tracer (`optics.py`, 23 configs + pessimistic): ~138 pe/MeV with one 2″ per beam end on 30 cm fish-tails
  (65 pessimistic), 10 % rms across the face, far/near 0.85–1.0 (the plate is a light box). Two 2″ per end: 199,
  7 %. Direct coupling: more light but very uneven (max/min 4–9). The guide's acrylic attenuation matters most.
- Layout (`layout.py`): side ends collide in all four corners; beam ends free, except the bottom arm upstream, where
  the LNL pump down-pipe (photo, ±20 %) needs two half-width guides or a bent one.
- Run R12z: oversized 76 × 76 × 8 PVT plate (`pvt8z`, tau binary `bcce414`), the reduction scores 14 faces
  (`liquid/sim/lxplus/r12z/`). Smoke test R12zt OK (76 × 76 face = whole plate, exact). Sizing test R12zs
  (clusters 4852445–51, 10 jobs) running since 13:48.

**Update 2026-12-14 11:45 (dylan-MS-7C84):** the `r12zpipe` service had died (log ends 00:46; desktop rebooted 11:26),
so R12z sat at ~115 cores. The n_TOF pass-2 feeder is finished (all D jobs done 14 Dec), so the 200-core share is no longer
needed: limits raised to all ~790 remaining jobs (`TARGET=1000 bash ~/condor/lnl/r12z_ramp.sh`) and the service restarted
with `-E TARGET=1000` (old log `$WORK_DATA/lnl_x17/r12z_pipeline.log.1`). At 11:45: 3,450/4,240 exit 0, 0 failed, ~520
running. The service then combines and fits by itself; wait for `PIPELINE_DONE` in the log, then §2.3. If the desktop
reboots again, restart the service with the `systemd-run` line in the script header plus `-E TARGET=1000`.

**In progress / where it stopped:** R12zs passed (10/10 exit 0, 97 % CPU, peak 2.2 GB, longest 2.0 h, so every sample
runs as workday). Campaign R12z submitted 13 Dec 15:50: clusters 4852469–4852477, 4,240 jobs, est. 4,200 core-h, each
with max_materialize 1. The desktop service `r12zpipe` (`thick_plastics/r12z_pipeline.sh`, log
`$WORK_DATA/lnl_x17/r12z_pipeline.log`) raises the R12z limits every 5 min toward 200 cores inside the room under the
cap (the n_TOF pass-2 feeder is not paused), stops with `out/R12Z_FAILED` if a job does not end with exit 0, then
combines on lxplus and fits on the desktop. Check: `systemctl --user status r12zpipe`, `tail` the log. If the desktop
rebooted or the lxplus ssh master died, start the service again: every step resumes. lxops run `lnl/R12z`.

**Next steps:** §2.3 from R12z; a reach fit with the ray-tracer response (0.10–0.14 √MeV, 3 % / 10 % constant); ask
TNE for the plate with glued fish-tails next to the raw-plate quote; ask Pierfrancesco about the pump branch.

**Gotchas:**
- The R12z reduction pipes its output through `| tail -2`, so the "plate extent" print is not in the logs.
- `run_r12z_fits.sh` expects 42 chunk tables per face and deletes them after the fit unless KEEP=1 (ucla at 89 %).
- The ray tracer's centre dip is partly the perfect mirror symmetry; do not quote the pattern, only its size.

**Key files:** `thick_plastics/PLATE_SIZE.md`, `thick_plastics/out/fig_{size,optics,layout}.png`,
`liquid/sim/lxplus/r12z/`, `thick_plastics/r12z_pipeline.sh`.

## Calorimeter baseline: R12n fitted (n_TOF distance) — updated 2026-12-13 (dylan-MS-7C84)

**Resume:** R12n done and written up; next: the TNE plate quote (S15), the mechanics of the 64 × 58 × 4.5 cm cell if
option A stays alive, and a check of the cosmic muons in the thin LAB cell.

**Result (four arms, 1 µA, calibrated, all pairs; `liquid/CELL_DESIGN.md` §11c–d, Table 11n, Fig. 6):**
pvt5n 22.5 d (R12: 19.1), pvt8n 20.8 (19.2), lab8n 32.3 (30.7), lab45n 47.9 (lab5: 37.8). The 4.5 cm LAB cell keeps
~2,630 cosmic events in the E_sum window (8 cm: 36); a dE/dx estimate (two 4.5 cm LAB layers ≈ 15 MeV, inside 11–16)
supports the reason, not yet checked on the simulated muons. Option B (PVT 64 × 58 × 5) saves ~25 days for €7–21k
more (€280–830 per day). PVT costs scaled +10 % on the raw-plate part (estimate).

**Done 13 Dec:** 9,490 jobs exit 0 (0 held, 2 evictions restarted); `condor_budget size` OK (97 % CPU, 2.3 GB peak,
max 60 min). Combine on lxplus (41 tables per variant, `~/condor/lnl/comb_{lab8n,pvt8n}.log`). Fits as user service
`r12nfits` (script `$WORK_DATA/lnl_x17/r12n_fits.sh`, log `r12n_fits.log`), 01:36–03:49. Updated: CELL_DESIGN §0.10,
§11c (Table 12 in R12n sizes), new §11d, §12 (mechanics still for 58 × 58 × 5, cosmic reason), Fig. 6
(`liquid/sim/r12_summary.py` now shows R12n and R12); `LIQUID_PLAN.md` §9f; x17_facility_search `SCINT_OPTIONS.md`
update box; plan.py S14, S15, `ls` note/detail, Gervino question (plates 64 × 58 × 5, ~74 L). Page deployed (site a277797).

**Next steps:**
1. TNE raw-plate quote (Gervino) → decide S15; then the item list (`planning/test_items.py`) and the budget.
2. If option A stays: redo the mechanics (`liquid/mech/cell_mech.py`) for 64 × 58 × 4.5 cm.
3. Cosmics in thin LAB: look at the simulated muon E_sum per arm; try an arm-balance cut (could rescue lab45n).
4. R12/R12n use prompt X17. The built hemisphere gains ~×8 at τ = 4.9 ps in the TAU1/TAU2 reference row, so these
   days are probably conservative: refit the R12n calorimeters with the lifetime (TAU2 open item).
5. Optional: R12n's calorimeter on the Al ogive + Cu liner holder, for a like-for-like number to the proposal's road.

**Why R12n says ~20–50 days and the proposal road said ~1–2 (Dylan asked, 13 Dec):** they are different set-ups.
The road's ~1.4 d (Fig. 4; reach-vs-cost tab J+Al 1.0 d) was four arms + the **Al ogive + Cu liner** holder + large
plastics, a scaling estimate. R12/R12n are on the **built Cu hemisphere** (dome300), ×~10 worse than the Al holder in
Geant4 (two arms 195 d against 21 d, `sim2arm/R10_AL_OGIVE.md`). For the hemisphere, four arms went 531 d (small
plastics) and 204 d (2 cm liquid) to 22.5 d (R12n PVT plate): the reach improved. `SCINT_OPTIONS.md` Table 1 "days"
are relative to the 8 cm LAB cell, not beam days.

**Gotchas:**
- The AFS token of the shared lxplus connection lapses while the Kerberos ticket stays valid: `ssh lxplus aklog` fixes it.
- `run_r12_fits.sh` without `ALLVARS` rewrites `cell_nd_reach_v1.csv` with the R12 variants only; the fits are cached
  in `liquid/out/parts/`, so rerun the last step with the full `ALLVARS` list.
- ucla disk at 89 % (113 GB free): over the 85 % guideline; the sel_r12 tables were deleted after each fit.
- `~/condor/lnl/r12n_ramp.sh` (lxplus): its "resume at 700" trigger never fired; don't reuse as is.

## Trigger tab on the item page, for Carlo — updated 2026-12-11 (dylan-Yoga)

**Resume:** live and approved ("looks very good", 11 Dec); next: Dylan sends the link to Carlo for feedback, then iterate.

- <https://dylan-neff.web.cern.ch/facilities/lnl-test-items.html#trigger> (`?ev=cosmic` etc. opens an event).
  Source: `site/trigger_pane.html` + `site/trigger.js`, inlined by `site/build_page.py` (placeholders in
  `items_template.html`; `setTab` calls `TG.show/hide`). Deployed 11 Dec (site a9e74e7) by rsync of
  `facilities/lnl-test-items.html` only.
- Sections: 3D event viewer (own SVG projection, drag to turn; 8 events: pair, wall-only pair, γ-conversion single,
  478 keV Compton, lone lepton, cosmic with the arms turned vertical, clock, accidental wall pair; plastics/liquid
  toggle) with the logic evaluated from the hits; SINGLE/PAIR/PAIR-W cards; rate and live-time calculator; logic
  diagram (the 17 N1081B sections of test_items.py LOGIC, lit in step); hardware block diagram; busy-lock timeline;
  "clusters of adjacent bars?" (Carlo's idea: a lepton and a 478 keV Compton both fire 1 bar, so cluster size does not
  separate them; threshold + plastic + second arm do); bench tests.
- Numbers: Geant4 legs/pairs (sim2arm/PREDICTIONS.md, 2 plastics per arm), ×2 / ×2.5 area scaling for 4 plastics /
  liquid (estimate), PAIR-W = 5 × pairs (toy) + randoms (FRESH_LOOK Table 6). Live 92 % at 1.10 MeV, 1 µA, P = 1 with
  4 plastics (estimate), 96 % with 2 (plan).
- Dylan's replies to Carlo (11 Dec 14:59 and 19:25) recorded in `correspondence/2026-12-11_gustavino_daq_fee.md`.
- Ideas not built: show the hit pattern per segment in the logic diagram; Δt between the walls for cosmics; a toggle
  for 16/20 bars.


## Carlo's DAQ/front-end suggestions: APV25 + MPD vs DREAM, V2495 trigger — updated 2026-12-11 (dylan-Yoga)

**Resume:** Dylan replied 11 Dec 19:25 (keep DREAM; trigger page to follow); still to ask Carlo the V2495 questions below.

- Carlo Gustavino's thread "Some number" (10–11 Dec) and Dylan's reply recorded in
  `correspondence/2026-12-11_gustavino_daq_fee.md`, with his two figures (V2495 trigger scheme, APV25 waveforms).
- **The module to borrow: CAEN V2495 from LNGS** (VME FPGA logic, 160 inputs with 3 × A395A, 32 outputs), fed by an
  LNGS FEE card. Recorded in plan.py (N1081B line fallback, question for Carlo).
- Investigation: `daq/APV25_VS_DREAM.md`; LNL page has a new tab **MM readout** (deployed, site b62043b).
  - APV25 window 27 × 25 ns ≈ 0.7 µs against a 1.8 µs drift for 93/5/2 (1.0 µs for the fastest gas): loses the
    segment angle and the v calibration. 25 ns sampling: no help.
  - Full cash: APV25 + MPD ≈ €16k (€10–28k, most lines guesses) + 2–4 person-months; DREAM loan ≈ €1.8k (€0.4–4.3k).
  - The €14k difference buys the liquid calorimeter (203 → 40 beam days to 3σ, scaling estimate).
  - Trigger: keep the N1081B plan (PAIR-W is already Carlo's "two clusters"); the V2495 is the fallback for the N1081B
    rental (it needs discriminators in front and our own firmware).
- x17_facility_search `daq_trigger/PLAN.md` §11 contingencies updated (56b1d07).
- Questions for Carlo (plan.py QUESTIONS): who at LNGS holds the V2495 and for when; does the FEE card come and take
  analog inputs; a starting firmware; the max APV25 samples per trigger. Answers to give him: 10 ch per wall yes
  (8 PMTs, 12 with 3 liquid bars), 25 ns sampling no.

## Gas study published as an interactive site note — updated 2026-12-11 (dylan-MS-7C84)

**Resume:** done; nothing to do. Dylan asked for the Magboltz gas study (drift velocity vs field for different gases, etc.)
on the CERN site; the site only had the cost note.

- Live: <https://dylan-neff.web.cern.ch/notes/lnl-gas-study.html> (9 tabs: overview, explorer, water & peak, diffusion,
  drift voltage, safety & premixes, oxygen & temperature, decision, method). The explorer draws v, D_T, D_L and drift time
  from all 249 Magboltz tables (28 gases, 8 water levels, field or drift-voltage axis). Spreads checked against
  `GAS_STUDY.md` §12 (47/22/8 % for 96.5/2/1.5: identical).
- Build: `gas/make_gas_note.py` + `gas/note/{head.html,body.html,app.js}`. The cost note now links to it
  (`make_cost_note.py`). Deployed by rsync of own paths only; site repo commit `facc554` on master.
- Compare tab added (stacked panels v / D_T / D_L / spread / drift time on a shared drift-voltage axis, water-range bands,
  linked crosshair + readout). 10 tabs now. Dylan: "looks very nice". Ideas not built: spread heat-map over V and water;
  "stability zone" overlay for a spread threshold.
- Rebuild: `python3 gas/make_gas_note.py OUT.html`, then `add-note.py OUT.html --slug lnl-gas-study --force --date 2026-12-11
  --tags "x17, lnl, gas, micromegas, magboltz"` (without the tags the note falls into Unfiled); rsync own paths only.
- Decision text follows GAS_STUDY §10 (8 Dec: NSW 93/5/2 baseline, Ar/CO₂ 93/7 backup) and shows the physics-only
  recommendation next to it.
- The site repo's `git stash` holds another session's older generated LNL page build (superseded by upstream
  "Build: LNL page"); left in place, not dropped.

## Timing RPC idea: ruled out — updated 2026-12-11 (dylan-MS-7C84)

**Resume:** done; nothing to do. A timing RPC per arm was considered and dropped (Dylan, 11 Dec).

- Reasons, numbers and cost estimate: `fresh_look/FRESH_LOOK.md` §5.8 (first bullet after the cosmic veto). A standard
  MRPC (~2.5–3 g/cm²) costs a 5.6–12.5 MeV lepton ~5–6 MeV before the calorimeter; timing is not our limit (walls
  already σ_t ≈ 0.5–0.6 ns; cosmics are 72 of 825 pairs/day in the fit region); area beyond the Micromegas adds nothing.
- Cost estimate (typical values, not quotes): ~20–40 k€ + person-months for four arms, ~10–15 k€ if chambers are borrowed.

## LNL proposal: Dylan is now spokesperson and GLIMOS (Indico #34 edited) — updated 2026-12-10 (dylan-Yoga)

**Resume:** done. Site page deployed. Dylan decided not to tell the co-proponents (10 Dec); no dashboard log line.

- Pierfrancesco replied that Dylan should be spokesperson. Dylan chose spokesperson **and** GLIMOS (the form's only
  GLIMOS option).
- `abstract_content.tex` and `body_content.tex` changed (only those lines), PDFs rebuilt into `proposal/out/submit/`,
  replaced on Indico; note in Comments and Additional notes deleted. Record: `correspondence/2026-12-10_spokesperson_neff.md`.
- Overleaf 13683c4 = repo `proposal/latex/`. plan.py, site template, SUBMISSION_FORM, SETUP_ASSUMED, FACILITY.md updated.


## LNL PAC proposal SUBMITTED: Indico abstract #34 — updated 2026-12-10 (dylan-Yoga)

**Resume:** done. The Indico confirmation e-mail arrived (CERN inbox). Co-proponents not told (Dylan, 10 Dec).

- Submitted 10 Dec from the laptop's Chrome, on Dylan's instruction in the session ("submit the LNL proposal and make
  a note that Pierfrancesco could not"). Record and screenshot: `correspondence/2026-12-10_indico_submission.md`.
- Uploaded the pair **with** the 10 Dec lifetime sentences (`proposal/out/submit/`), which the co-proponents have not
  seen; the pair without it stays in `out/submit/without_lifetime/`.
- 15 authors with affiliations; the note that Dylan submits for Pierfrancesco (ill) is in Comments and Additional notes.
- plan.py P8/P9 done; LNL page and facilities dashboard rebuilt and deployed; x17_facility_search FACILITY, README, LOG.

## LNL stand: the n_TOF frame as it is, in the stand and the 3D model — updated 2026-12-10 (dylan-MS-7C84)

**Resume:** stand/model done from CAD + photos; next: put PF's answers (post length, end-square profile, mass) into ntof_frame.py.

**Goal:** a believable two-arm stand at LNL from the n_TOF frame (on its side, turned 90° between beam days and cosmic
nights), drawn in the item page's 3D model and priced in the item list.

**Done (10 Dec):**
- Dylan's working assumptions: the frame comes as it is with its 4 wall planes; all of Stephan's Bosch stock comes;
  all profiles joined with L brackets (so the frame has its own end squares, not in the CAD). Later the same day: the
  2 spare walls probably lose their bars (mechanics kept; else left in, not read out); the liquid is a placeholder
  (bars or cell undecided); he wants to turn the cells full.
- `mechanics/ntof_frame.py`: end squares on the post ends (55 mm, a guess), long end **downstream** (posts −31 to
  +47.5 cm; upstream the long end's square would hit the line's pumping branch), trestles at −34.3/+50.2 cm on 30 mm
  saddle blocks. `stand_reuse.py`: BOM CHF ~1,210 (trestles only).
- `planning/model3d.py`: frame with end squares and grey die-cast L brackets; chambers' holders (`mm_brackets`) from the
  CAD's Staffa5/6 corner plates (16 L-plates in the 2 end planes, roll frame, `cad_box()`: x=X, y=Z, z=−Y). They were
  drawn wrong as edge blocks before. Spare slots (`walls_spare`): empty wall planes from the CAD. Liquid = PLACEHOLDER.
- `mechanics/STAND_REUSE.md` §7: Dylan's photos (~/Downloads, n_TOF 26 Jun–22 Jul) compared with the model.
- `liquid/CELL_DESIGN.md` §7a: why an open-reservoir cell isn't turned full; a sealed cell + bellows can be (window
  ≤ 2.5 kPa in any orientation). Recommended.
- Item list: needed €14.8k (plastics), €21.8k (2 liquid bars). plan.py stand entry, PF question. Page deployed (site 36b0386).

**Next steps:**
1. Ask PF: **post length** (at EAR2 the frame is a ~1.6–2 m floor tower with continuous-looking posts; CAD posts 78 cm;
   if one piece the frame reaches ~1.4 m downstream, over the γ-monitor stand); end-square profile; frame mass with
   4 walls; how it was lifted; a measure of the line upstream of the target.
2. Find a LAB-compatible bellows or FEP bag (ask); test the bubble-free fill on the prototype cell.
3. Geant4 `--mechanics` table is still in the n_TOF orientation, without end squares (task R3).

**Gotchas / decisions:**
- The CAD's chambers sit 15 mm off the axis across the arm; the model's are centred, so the drawn holders are 15 mm off.
- Clearances (AABB): 2-bar liquid housing 6 mm and 3-bar housing (a guess) −4 mm from the upstream trestle (cosmic).
- The tape measure in the 17 Jul photo is in cm (upper scale) and rack units (lower), not inches.

**Key files & commands:**
- `mechanics/ntof_frame.py` (frame sizes), `planning/model3d.py` (3D model), `mechanics/STAND_REUSE.md`
- `python3 planning/test_items.py && python3 planning/model3d.py && python3 site/build_page.py`, then
  `bash ../dylan-cern-site/scripts/deploy-eos.sh`; `~/.venvs/cq/bin/python mechanics/stand_reuse.py` (CadQuery, 43 s)

## X17 lifetime: TAU1/TAU2 analysed, reach vs τ, first lifetime measurement — updated 2026-12-10 (dylan-MS-7C84)

**Resume:** read `lifetime/X17_LIFETIME_PLAN.md` §6.1 and §7.1. The cell fits (TAU2) wait for R12: when R12's tables
are in `sel_r12`, rerun `bash lifetime/run_tau_fits.sh` (it skips what is done) with `CELL_WIN` from R12's scan.

**Done:**
- Runs TAU1 + TAU2: 850/850 jobs exit 0, no hold, eviction or retry (`001` = `005` in every `condor.log`); all 25 samples
  merged (6M X17 per τ as-built, 7.8M per τ per cell). Ops card lnl/TAU1 updated.
- Fits (`lifetime/run_tau_fits.sh` → `lifetime/out/tau_reach.csv`), reference row, days to 3σ at τ = 0/2/4.9/10/26 ps:
  dome300 267/134/32/14/6.3, ogAl 32/28/23/17/13. Checks: τ = 0 without cache 267 d; two halves of the 4.9 ps X17
  29.6/31.7 d (full 31.8); without L19 205 → 24.8 d.
- Why dome300 gains ×8: the arms see the 300 µm Cu wall edge-on (beam along the hemisphere's axis), so prompt leptons
  cross up to ~5 mm of Cu. The selected X17 that decay beyond the Cu have Δθ ≈ 2° and E1 + E2 ≈ 13.5 MeV, against
  14–16° and 11 MeV (`lifetime/tau_shape.py` → `lifetime/out/tau_shape.csv`, `tau_shape.png`). The 13–19 MeV window
  signal grows ×2.6. The R12 cells' X17 side: +20 % acceptance at 4.9 ps, Δθ 18.6° → 15.1°.
- R18 method 1 (`lifetime/tau_measure.py`, Asimov, rate free, background fixed, split-half MC with noise floor
  subtracted, 2 MeV × 5° bins): dome300, if τ = 4.9 ps, prompt excluded at 3σ in ~82 live days (69 with 1 MeV bins),
  26 ps in ~190 d, 2/10 ps not separable; ogAl ~440 d (cannot).
- plan.py R17 (still active: cells) and R18 (active) updated; LNL page rebuilt and redeployed; x17_facility_search
  FACILITY.md, lnl/README read-first, dashboard LOG (2e7827d on main), site redeployed.

**Next steps:**
1. TAU2 cell fits when R12 is combined (R12 HANDOFF entry below).
2. Not done: the limit in R(ATOMKI) vs τ (only a √days ESTIMATE, ×2.9 lower at 4.9 ps); an E_sum window optimised
   for τ; free background normalisations in `tau_measure.py`; 2.5° bins need more background MC (unstable now).
3. R18 method 2 (two backings): needs a thick-Cu (~1 mm) dome sample at a few τ. Talk to Pierfrancesco before the holder
   is final.
4. PAC talk: say the prompt numbers are conservative, quote 32 d at 4.9 ps next to 267 d prompt.
5. Deleting the test outputs `TAU1s`, `TAU1t`, `TAU1test` (EOS and ~/condor) waits for Dylan's OK.

**Gotchas:**
- `condor_budget size --all` on the full logs (`analysis/tau/budget_size.log`): as-built 96 % CPU, peak 2.3 GB, median
  34 min (max 51); cells 96 %, peak 1.6 GB, median 49 min (max 56). Its "NOT OK" is only the missing `--exe`; 1 CPU /
  3 GB was right (cells could ask 2.1 GB).
- `tau_measure.py`: never split the background in the MC-noise check (empty background bins blow the null term up);
  the X17-only split is the default. Bins below 5° are not trustworthy with the present background MC.
- lxops: `lxops task <run> "<exact name>" done --note …`; the name must match exactly, or a new subtask is created.
- The ssh master to lxplus from 8 Dec lost its AFS token on 10 Dec ("Permission denied" on .bashrc, then hangs);
  Dylan had to reopen it with 2FA (`ssh -fN lxplus`).

## n_TOF mechanics from the CAD in all the models — 2026-12-10 13:30 (dylan-MS-7C84)

Dylan: update the LNL plan, the facility planning and the Geant4 simulation with the real n_TOF mechanics. Answers:
the Bosch stock's location is unknown (probably taken apart), the nuts are unknown, all of it can go to LNL.

**Done:**
- `mechanics/ntof_mechanics.py` → `mechanics/ntof_mechanics.json` (committed) + `mechanics/out/ntof_mechanics_g4.csv`:
  the passive mechanics of the four arms from the STEP, 248 boxes, 40.6 kg Al, Geant4 frame, symmetric fill (square
  post at all four corners, the angle piece left out). Needs the mesh dump only to regenerate.
- **Geant4:** MX17_Full_Geant `--mechanics <csv>` (default off) on `main` (60077ee) and `lnl_cell` (8726e85, plus
  f4789a6: OgiveProfile.hh include outside `#ifdef USE_ROOT`, the build without ROOT failed). Table in
  `data/geometry/ntof_mechanics_g4.csv`. Each box is overlap-checked; 30 bracket pieces overlapping the sim's chamber PCB
  and support plate are left out (218 placed, 38.3 kg). Local test, 3000 pairs, n_TOF and LNL Li target: hit counts
  agree with and without within the statistics. **Not yet built on lxplus** (the lxplus clone
  `/afs/.../git/MX17_Full_Geant` is on old main with another session's uncommitted files; I did not touch it).
- `mechanics/ntof_frame.py` now reads the JSON: posts 55 mm, 679 mm over, 783 mm long, −475..+308 mm; wall back 342 mm.
  Consequences, all rerun: the liquid stays where planned (37.4 cm, 55 × 55 cm; PMTs 44 mm outside the posts), the
  turned plastics stay at 41.4 cm (×3.2 instead of ×3.0, `slot1_feasibility/PLASTICS_COUNT.md`), `reach_cost.py`
  (layout names now from `test_items.LIQ_FACE`), the 3D model (wall 56.9 cm across from the CAD), the item list
  (stand €1.85k, holders from the n_TOF stock), `STAND_REUSE.md`, `LIQUID_PLAN.md`, `plan.py` (stand, R3, new question),
  the page (rebuilt and redeployed).
- `stand_reuse.py`: overlap check now solid by solid (the compound check missed a trestle through the liquid). The CAD
  has no end squares: we close the frame with new 45 × 45 squares on stubs at −57.5 and +47.5 cm. BOM CHF ~1.75k
  (~2.1k without the stock).
- x17_facility_search 1e7ebab: inventory `ntof_frame` from the CAD, `ls_holders` answers, TRIGGER_OPTIONS face 55 cm.

**Open:** upstream of the target the line's pumping branch (43–53 cm, photo) and the grey cabinet (~55 cm, ±30 cm) leave
no clean place for the upstream end square and trestle; the model's square at 53–57.5 cm overlaps the cabinet by 35 mm
(question to Pierfrancesco in plan.py). A background run with `--mechanics` (neutrons/γ at n_TOF, or the LNL
γ lines) is the next Geant4 step (task R3): build on lxplus first, small test cluster, lxops.

## n_TOF apparatus CAD received — 2026-12-10 11:00 (dylan-MS-7C84)

Pierfrancesco resent the 3D file of the n_TOF set-up (`X17 x4 22 07 25_2025-10-21.step`, 671 MB, Shapr3D). Copied from
the laptop's Downloads to EOS `x17/cad/ntof_apparatus/` and `$WORK_DATA/lnl_x17/cad/ntof_apparatus/` (md5 9ee0593c…,
same on all three). It holds the four arms (SiPM wall planes, MX17 modules, brackets; box 650 × 690 × 690 mm, windows at
205 mm) but **not the outer profile frame**, apart from three 55 mm pieces. Written up in `mechanics/CAD_INVENTORY.md`
§2.1 with `figures/cad_ntof_apparatus.png` (`mechanics/ntof_apparatus_cad.py`). `ntof_frame.py` numbers unchanged
(still ESTIMATE). Later the same day: interactive 3D page https://dylan-neff.web.cern.ch/notes/ntof-apparatus-3d.html
(`mechanics/ntof_apparatus_mesh.py` → `ntof_apparatus_viewer.py`). It shows the loose pieces are two corner posts
*inside* the box's corners (284–339 mm from the beam): if the frame's posts are there, the PMT clash of STAND_REUSE §3
goes away. One wall plane is incomplete in the file (8 bars, a plate, a bar empty). Dylan: we have no outer-structure info; fill the model in so it is the same on all sides (done, orange parts in the
viewer). The holders of the liquids and plastics (Bosch 30×30 extensions) have no CAD: built on site 29–30 Jun, only the
order OC26-0450 and photos (CAD_INVENTORY §3). Next: if needed, model the holders from the order list and the photos.

## X17 lifetime: Geant4 runs TAU1/TAU2 on condor — updated 2026-12-09 23:40 (dylan-MS-7C84)

**Resume:** check the campaign and the merges: `ssh lxplus 'tail -5 /afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/tau/campaign_tau.log; tail -3 /afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/tau/merge_loop_tau.log'`, then `bash lifetime/run_tau_fits.sh`.

**Goal (Dylan, 9 Dec):** include the X17 lifetime of arXiv:2612.11335 (τ = 4.9 ± 1.2 ps) in the simulations; run the
LNL targets now.

**Done:**
- `--x17-tau <ps>` in MX17_Full_Geant (bcce414 on `lnl_cell`, cherry-picked to `main` as 9cde1bf, both pushed). Binary
  `MX17_Full_Geant/bin/mx17_full_sim_tau_bcce414` on lxplus. Validated (plan §5): no option = the old events exactly;
  same kinematics at every τ for the same seed; mean decay length 0.591 ± 0.011 mm at 4.9 ps (expected 0.601).
- Where the X17 decays in the built Cu hemisphere (plan Table 2): at 4.9 ps 44 % inside the hemisphere, 7 % in the Li,
  32 % in the Cu, 18 % beyond the Cu; at 26 ps 44 % beyond. My earlier "~60 % beyond" estimate was too optimistic.
- Campaign TAU1 + TAU2 (`lifetime/lxplus/`): X17 only, τ = 0, 4.9, 26, 2, 10 ps (in that order), same seeds for every τ
  of a set-up. As-built four arms (as L18) with dome300 and ogAl: 30 jobs × 8 × 25k = 6M X17 per τ. R12 cells
  lab8/pvt8/thin8 with dome300: 40 jobs × 13 × 15k = 7.8M per τ. 25 samples, ~850 jobs, ~600 core-h (estimate).
- Sizing: test cluster TAU1test (4830767/8, 10 jobs, 0 failed): 33 min, 89 % CPU, 1.7 GB peak, verdict OK; the cell jobs
  are R12's X17 jobs (41 min, 1.6 GB, 97 %). Requests 1 CPU, 3 GB. No override used.
- Driver `campaign_tau.sh` (setsid on lxplus, log `analysis/tau/campaign_tau.log`) submits each sample into the room
  under the 1,000-core cap (R12 holds ~970 cores until ~10 Dec), `max_materialize` = the room. First sample: cluster
  4830773 (dome300, τ = 0), 23:15. `merge_loop_tau.sh` (setsid, every 20 min) merges finished samples to EOS
  `target/sel_tau/` (asb_<target>/ and the R12 variants lab5 … thin8).
- First sample through the whole chain (10 Dec 00:15): dome300 τ = 0, 30/30 jobs (no retries), 6M X17, merged and fitted:
  267 d to 3σ on the reference row (horiz, LNL calibrated, MM 15° + TOF, direct). Prompt against prompt, the days move
  ~25 % with the X17 sample alone (L18 only: 213 d; the proposal's L10 + L18: 241 d), so compare τ within TAU1 only.
- Fits: `TA_X17_TABLE` in `sim2arm/two_arm_nd.py` and `liquid/sim/cell_nd.py` swaps the X17 table; `lifetime/run_tau_fits.sh`
  fetches the tables and runs every τ, `lifetime/tau_summary.py` writes `lifetime/out/tau_reach.csv`.

**Next steps:**
1. When samples finish: compare `001`/`005` counts per `condor.log` in `~/condor/lnl/TAU1/*/logs/`, read every failure.
2. `bash lifetime/run_tau_fits.sh` (dome300 first; ogAl; the cells need R12's own tables in sel_r12 and its E_sum window
   as `CELL_WIN`). Compare τ only within these samples: the X17 template statistics alone move the days by ~10 %
   (L18-only X17: 213 d vs 241 d for the proposal's L10 + L18).
3. Write the result into `lifetime/X17_LIFETIME_PLAN.md` §6, plan.py R17, then R18 (can LNL measure τ).
4. After the campaign: `condor_budget size` on the full logs; delete `TAU1s`, `TAU1t`, `TAU1test` on EOS and in ~/condor.

**Gotchas:** the L18 job script `l15/run_job.sh` peaked at 6 GB on one 100k-event job (charged 2+ cores); `run_job_tau.sh`
splits jobs into 25k sub-runs. `merge_chunks.sh` expects one part per job and does not work on sub-run parts; use
`merge_tau.sh`. The R12 session removed the local `MX17_Full_Geant_lnlcell` worktree.

## Liquid cell for four arms: mechanics done, Geant4 run R12 on condor — updated 2026-12-10 (dylan-MS-7C84)

**Resume:** read `liquid/CELL_DESIGN.md` §0 and §4b, then check the campaign: `ssh lxplus 'condor_q dneff -nobatch | grep -c run_job_r12; condor_q dneff -hold | tail -3'`.

**Goal (Dylan, 9 Dec):** follow up the options study with Geant4, for the four-detector set-up from the start; do the
mechanical calculations of the cell; make sure the cell can be filled and the PMTs mounted without losing liquid.

**Done:**
- `liquid/CELL_DESIGN.md`: one cast-acrylic cell per arm, 58 × 58 × 5 (or 8) cm, PMTs dry on the two end walls
  (beam direction, horizontal on all four arms). Plate calculation `liquid/mech/cell_mech.py` (validated against
  Timoshenko): 4 mm window on 5 ribs = 1.9–2.2 MPa standing (limit 5 MPa), 0.25 mm bulge; closed cell without
  expansion volume +5.5 kPa/K. Fill loop by gravity through a dry-break coupling, reservoir on the high port with no
  valve, N₂ bag. §4b (`cell_mech_thin.py`): 3 mm on 8 ribs = 1.6 MPa, 2 mm on 14 ribs = 2.0 MPa.
- MX17_Full_Geant branch `lnl_cell` (4a72e69, pushed): `--cal-cell`, `--cal-walls`, `--cal-ribs`, `--cal-split`,
  `--plastic-gap`. lxplus clone `…/x17_lnl/MX17_Full_Geant_twoarm` is on `lnl_cell`; binary `bin/mx17_full_sim_cell_4a72e69`.
- First Geant4 look (200 k X17 per geometry): median E_sum 8.7 MeV in the LAB cell (4 mm window, 5 ribs) against
  11.3 MeV for a bare PVT plate. The window and ribs take ~2.7 MeV of the pair's energy. This is why `thin8` was added.
- Run R12 submitted 9 Dec 14:55 (24 clusters 4829812–4829835, 11,910 jobs, ledger estimate 11,456 core-h, 740 cores
  at once): geometries `lab8` (4 mm, 5 ribs), `pvt8` (bare PVT), `thin8` (2 mm, 14 ribs), all 8 cm scored as front
  5 cm + rear 3 cm, target dome300, four arms, 20 SiPM bars. Sizing tests R12s (16 jobs, peak 2.9 GB: too close) and
  R12s2 (17 jobs, 97 % CPU, peak 2.6 GB, verdict OK). No override used.

**In progress (9 Dec 22:01):** 3,046 of 11,910 R12 jobs ended, 727 running, no failure, no hold; two evictions, both
restarted. Expected to finish in the morning of 10 Dec. Backfill cluster 4830762 (7 jobs, 2,438 tables) was running;
its logs are in `…/condor/lnl/R12/backfill_1209_2151/logs/` (each `bf_*.out` must end with "0 failed"). Each job writes
parts (`parts_lnl`, `parts_time`) and one pair table per depth (`sel_front`, `sel_full`) to
`/eos/experiment/ntof/data/x17/lnl/R12/<sample>_<target>_<geom>/`.

**Ops page (10 Dec):** R12 and TAU1 are on <https://dylan-neff.web.cern.ch/ops/> with their subtasks
(`ssh lxplus 'lxops show lnl/R12'`). Tick the subtasks there as the work moves (`lxops task lnl/R12 "<task>" done`,
skill `lxops`).

**Status 10 Dec 10:00:** 11,052 of 13,710 jobs ended (the cluster totals add up to 13,710, not 11,910), with no failure,
no hold and 3 evictions that restarted. Every signal sample (X17, M1, E1) and gam_8Be lab8 is complete. Still running:
epc (lab8 1185/2100, pvt8 804/1050, thin8 675/1050), cosmicdisk (lab8 585/750, pvt8 388/750, thin8 330/750), gam_8Be
pvt8 343/400 and thin8 282/400. Our running share fell from ~730 slots at 22:00 to ~230 (busy pool, jobs idle, not the
max_materialize), about 270 jobs/h, so the end is expected late on 10 Dec. The thin8 clusters are submitted last and
start last. Second backfill 10 Dec 09:56: cluster 4835563, 3 jobs, 426 tables (jobs that ended 21:51–22:30 with the
old script), logs `…/condor/lnl/R12/backfill_1210_0956/logs/`.

**Correction and cap raise, 10 Dec 12:10:** the slowdown was not a busy pool. Every job the `max_materialize` caps
allowed was running (~334 cores), because the caps were set per cluster for the start of the run and the signal clusters
had finished. With Dylan's OK the caps were raised (`condor_qedit <cluster> JobMaterializeLimit N`) in proportion to the
work left: epc lab8 102→310, cosmic pvt8 17→64, cosmic thin8 17→82, epc thin8 74→139, gam thin8 13→16 (the other
three unchanged). That is ~720 R12 cores, ~960 with n_TOF pass 2, under the 1,000 cap. At 12:15, 353 jobs ran and 293
were idle waiting for slots. About 2,200 job-hours were left, so the end should be the evening of 10 Dec if the pool
gives the slots (it was 15:00 on 11 Dec before). Noted on R12's ops card.

**Status 10 Dec 21:00 (campaign finished):** 13,721/13,721 jobs exit 0 (`001` = `005` in every `condor.log`, 3
evictions restarted), no pair table missing, combine done on EOS `target/sel_r12/` (48 samples, every job table).
Local fits: `bash liquid/sim/run_r12_fits.sh` (one variant at a time: fetch, merge, coarse scan on 'all', reach with
`--halves`, delete; ~1 h per variant, cached in `liquid/out/parts/`). One 'all' task peaks at ~50 GB even with the new
reco_c ≥ 50° load cut, so the run went one worker; Claude Code stopped it for low memory during lab5's second event
list. lab5 'LNL calibrated' scan is cached: best 11–16 MeV 37.8 d, 11–18 40.0 d, 9–18 45.2 d (floor = raw). Restart
the script outside a Claude background shell (`setsid nohup`), or reduce memory first.

**Next steps:**
1. When a geometry is done: `ssh lxplus 'bash …/analysis/r12/backfill_sel_r12.sh R12 200'` (tables of the early jobs), then
   `ssh lxplus 'bash /afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/r12/combine_r12_all.sh lab8 dome300'`
   (`NEPC=1050` for pvt8 and thin8). Compare `001` and `005` counts per `condor.log`; read every failure.
2. `rsync -a lxplus:/eos/experiment/ntof/data/x17/lnl/target/sel_r12/ $WORK_DATA/x17_facility_search/sel_r12_chunks/`,
   `python liquid/sim/combine_r12.py`, then `python liquid/sim/cell_nd.py scan …` and `reach …` (E_sum window scan
   first; `--pairs all horiz vert`). Run the subsample test before quoting days.
3. Fill `liquid/CELL_DESIGN.md` §11, then update `planning/plan.py` (S13, S14, hardware line `ls`), rebuild the page,
   `x17_facility_search/trigger_scint/SCINT_OPTIONS.md` (Geant4 section), and `condor_budget size` on the full logs.
4. Delete the plumbing-test data when done: `$WORK_DATA/x17_facility_search/sel_r12_test*` and EOS
   `…/lnl/target/sel_r12_test`, `…/lnl/R12t`, `…/lnl/R12s`, `…/lnl/R12s2`.

**Gotchas:**
- 22 EOS uploads failed once or twice and then succeeded in test R12s (12:21–12:28, error 3010 "unauthorized identity",
  several nodes at the same time): a short EOS episode, `eosio` retried.
- `run_job_r12.sh` was extended at 16:43 to write one pair table per job. That first version did nothing: `eosio out`
  removes the local parts, so the merge found no files (guarded, so no job failed; "WARN per-job table" in ~2,400
  job logs is this). Fixed at 21:49 (the parts are staged back in). Jobs started before 21:49 have parts only:
  `backfill_sel_r12.sh R12 200` lists them and submits `backfill_job_r12.sh` (rerun it after the campaign).
- A running job is not affected by an edit of `run_job_r12.sh`: bash reads the whole 4 kB script at start.
- The R12s tables in `sel_r12_test` are for plumbing tests only (E1_18.15 and M1_15.1 are missing).
- The cosmics in `cell_nd.py` get the energy response (the as-built `two_arm_nd.py` leaves them ideal).

**Key files:** `liquid/CELL_DESIGN.md`, `liquid/mech/`, `liquid/sim/cell_nd.py`, `liquid/sim/combine_r12.py`,
`liquid/sim/lxplus/` (`submit_r12.sh`, `campaign_r12.sh`, `run_job_r12.sh`, `combine_r12_all.sh`, `combine_sel.py`).

## LNL proposal: SUBMITTED, Indico abstract #34 — updated 2026-12-10 (dylan-Yoga)

**Resume:** submitted 10 Dec from the laptop (`correspondence/2026-12-10_indico_submission.md`). Left: keep the
confirmation e-mail; tell the co-proponents (number #34, final PDFs, the lifetime sentences they have not seen).

**Goal:** submit the slot-1 proposal to the January 2027 LNL PAC. The INFN co-proponents decided to submit (Gigi
Cosentino, 9 Dec 12:24); Pierfrancesco is ill, so Dylan submits. Spokesperson and GLIMOS stay P. Mastinu.

**Done:**
- 9 Dec: text sent to all co-proponents; dry run of the Indico form (`proposal/SUBMISSION_FORM.md`). Dylan told everyone
  (9 Dec 18:13) the deadline moved to 15 Dec; the Indico page agrees. plan.py, README, STRUCTURE, x17_facility_search
  (FACILITY.md, dashboard) now say 15 Dec.
- 10 Dec: author list from the replies (15 authors, 11 affiliations; `correspondence/2026-12-10_author_list_replies.md`).
- 10 Dec afternoon: final mailbox check. Only new mail: Mengoni (10:53) → affiliations 8,9 (as Massimi; he wrote "5,6",
  the 9 Dec numbering) and "In addition" → "More recently" in the abstract. Applied; no `\todo` marker is left.
  Everyone has answered or signed off. Gustavino's 9 Dec lifetime mail asks for no text change.
- 10 Dec evening, Dylan's request: the ATOMKI lifetime (4.9 ± 1.2 ps, arXiv:2612.11335, ref Kra26 = [9]) as a new result
  that makes the test more interesting. Two sentences at the end of the abstract's first paragraph, three at the end of
  the motivation's first paragraph. Numbers from `lifetime/X17_LIFETIME_PLAN.md` Tables 1–2 (0.6 mm; 18 % decay beyond
  the Cu). To fit 1 + 5 pages: abstract lost the "goal of this beam time" sentence (it repeated "The aim of this run"),
  title-block gaps 0.4 → 0.25 cm; the body paragraph was cut down several times. **Co-proponents have not seen it.**
  Submit PDFs in `proposal/out/submit/` (with it) and `proposal/out/submit/without_lifetime/` (the 10 Dec afternoon pair).
- Overleaf 3a1158a = repo `proposal/latex/`. Site page rebuilt and committed (dylan-cern-site 903d837) but **not
  deployed**: `scripts/deploy-eos.sh` failed (lxplus connection closed, new login needs 2FA).

**Next steps:**
1. Submitted 10 Dec (Indico #34, the pair with the lifetime). Site page deployed the same evening.
3. Optional: the TAU1 fits (commit 722a064, another session) give dome300 267 → 32 d at 4.9 ps. If Dylan wants it in the
   text, it needs room (the body is exactly 5 pages) and a check first.

**Gotchas:**
- The body and abstract are both exactly full: any added line needs a cut. `make -C proposal/latex` prints page counts.
- Submit PDFs are built from a copy of `latex/` with `\draftfalse` (SUBMISSION_FORM.md §4); Overleaf keeps `\drafttrue`.
- Overleaf can drift: diff against the repo before each push (clone `https://git.overleaf.com/6afdf0e8d237ac71ebb14b1f`).

## Liquid: options against cost, PVT walls answered — updated 2026-12-09 (dylan-MS-7C84)

**Resume:** read `liquid/LIQUID_PLAN.md` §9d, then `~/PycharmProjects/x17_facility_search/trigger_scint/SCINT_OPTIONS.md` §0.

**Goal:** the follow-up asked for in the entry below (PVT walls), done as part of a wider study of the scintillator
behind the SiPM wall: options, performance and cost.

**Done:** `liquid/LIQUID_PLAN.md` §9d. PVT walls can gain at most ~7 % (3 mm acrylic window against none), so the
idea is dropped. One cell per arm instead of bars; window 3–4 mm on ribs; 5 cm of LAB is enough for the pairs and 8 cm
buys the cosmic margin; 70 L = four cells 58 × 58 × 5 cm or two at 8 cm; one tube per end may be enough (to be tested).

**Not done:** `planning/test_items.py` and `planning/reach_cost.py` still describe two bars per arm (slot 1) and three
bars with 24 tubes (four arms). Change them only after Dylan decides.

**Next steps:** the Geant4 run and the prototype cell (SCINT_OPTIONS §10); the TNE raw-plate quote.

## Liquid: front wall, the arm stack and PVT walls — updated 2026-12-09 (dylan-Yoga)

**Resume:** explore PVT (plastic scintillator) container walls for the LAB bars: LIQUID_PLAN §9c, chemistry open.

**Goal:** the LAB calorimeter bars for slot 1: how much energy the acrylic walls cost, and whether the walls could be
active (plastic scintillator) instead of dead.

**Done:**
- `liquid/LIQUID_PLAN.md` §9b (earlier today, desktop): no thin layer between the wall and the calorimeter; 3–5 mm
  acrylic front window (10 mm costs ~2.5 MeV per lepton). Numbers in `x17_facility_search/trigger_scint/TRIGGER_OPTIONS.md` §8.8.
- `liquid/LIQUID_PLAN.md` §9c (laptop): Dylan's idea of PVT walls. Optics fine (same light per MeV and wavelength;
  index 1.58 vs 1.48). The front gain is small if the mean wall loss is corrected with the MM angle; the seams between
  bars (~7 % of the face with 3 bars, rough) are a dead loss not yet counted anywhere. Web search found no published
  test of PVT/polystyrene in LAB; datasheets say aromatic solvents attack PVT; polystyrene-type plastics craze in oils.
- §8 item 4: the soak test.

**Next steps:**
1. New session: explore the PVT-wall idea further (Dylan). Options to weigh: PVT seam walls only; fewer, wider bars;
   thin shared walls; a soak test (§9c) before any design relies on it. Maybe ask Eljen/Luxium directly about LAB.
2. Prototype bar with a thin front window; Geant4 run of §9 with the real wall thicknesses and the seams.
3. Four arms: LAB (+~30 L) or 6–8 cm PVT, after the prototype's bench test.

**Gotchas / decisions:**
- The light-yield and index values in §9c are from memory, not checked.
- LiquidO fibres in LAB are not evidence for PVT: their PMMA cladding is what touches the liquid.


## Transport: CEA shuttle to CERN, then two van trips LNL ↔ CERN — updated 2026-12-08 (dylan-MS-7C84)

**Resume:** baseline switched and deployed; next: the three questions below.

**Goal:** Dylan's new idea: CEA's shuttle (~€100 a shipment, twice a month) takes the DREAM rack and the rest to CERN in
two shipments; Dylan hires a van near LNL, drives to CERN, sleeps, loads and drives back; the reverse after the run.
No car is needed at LNL (Dylan, 8 Dec).

**Done:** `planning/test_items.py` line `ship` rewritten (≈ €2.2k, 1.6–3.0k: shuttle €400, two trips ≈ €880 each =
hire €320 + diesel €195 + tolls €210 + night and meals €180); `plan.py` HARDWARE `ship` and the CEA question updated.
Pages rebuilt; site `dylan-cern-site` 8951500 on master; only the two LNL pages rsynced to EOS.
- No public source on LNL vans or on INFN rules for driving alone. EU tachograph rule for 2.5–3.5 t vans (1 Jul 2026)
  exempts own-account transport, so a B licence is enough.
- Load at Prévessin if possible: the CEA items then never enter Switzerland.

**Next steps:**
1. Pierfrancesco / LNL: an LNL or INFN van for two 2-day trips? Else hire on the INFN mission; who insures the load?
2. CEA: shuttle to and from Prévessin, which dates (out by early June, back after 17 Jul)?
3. CERN logistics: exit papers for the pool modules and LV; where the shipments wait.

## Gas sensors: are they worth the cost? — updated 2026-12-08 (dylan-MS-7C84)

**Resume:** analysis written (`gas/SENSOR_VALUE.md`); next: Dylan decides whether the sensor modules stay in the plan.

**Goal:** Dylan asked whether ~€2k of gas sensors (water, pressure, temperature, flow) is worth it for the LNL test, given
that an exhaust sensor may lag the chamber and that a sensor-based calibration may not be realistic.

**Done:** `gas/SENSOR_VALUE.md` (8 sections), from existing notes and the Magboltz table only; README read-first bullet and
file-table row. No change to `planning/plan.py`, no site rebuild.
- Verdict: yes, but not for the reconstruction. The tracks give v to < 1 % within minutes at LNL (~47 Hz of beam legs with
  an MM track per arm at 1.10 MeV), and slot 1 needs v only to a few percent (opening angle = chord to the charge centroids;
  pointing cuts 15° and 3°).
- Sensors alone: absolute calibration not realistic (±350 ppm chip accuracy against 150–300 ppm needed for 1 % in v);
  relative, anchored on the tracks, ±0.2–0.4 % (datasheet numbers).
- Lag: the outlet sensor reads the gas that was in the chamber (0.5–1 h residence); the limit is the unknown mixing
  inside the chamber, bracketed by a sensor before and after.
- Their value: the source of the water (decides windows, feeds, flow, slot-2 mixer), the water when v is blind to it,
  separating causes, and operations in the 9 beam days.
- Recommendation: 3 modules + logger + 2 hall sensors (~€1.5k); skip the O₂ cell and the Pt100s; use them first in M5.

**Next steps:**
1. **Ask Dylan:** he wrote "I'm not planning to build these gas sensors", but plan.py `slow` has 3 modules as tier "need"
   ("Critical since 6 Dec"). If they are dropped or kept, set plan.py (`slow`, `slowup`, BUDGET) accordingly, rebuild
   and redeploy the page.
2. If kept: BUDGET line "Gas and environment sensors" is €2,500 (basis: 4 chambers + gas fixes); the two-chamber set is ~€1.5k.

**Gotchas:** the per-track v precision (10–20 %) is scaled from chamber D at n_TOF, and the diffusion constant of water in
argon is from memory (§8 of the note lists what is not established).

## Budget baseline = small plastics; borrow list for Dylan's budget e-mail — updated 2026-12-08 (dylan-MS-7C84)

**Resume:** baseline switched and deployed; Dylan is sending his budget summary e-mail. Next: the open loan questions below.

**Goal:** a budget page that matches what the items page shows, and a ranked list of the loans the budget depends on, for
Dylan's e-mail to the proponents.

**Done:**
- `planning/test_items.py:65` `DEFAULT_CONFIG = "plast"` (was `liq2`): the feasibility page's budget now prices the small
  plastics, as the items page already opens on them (`PAGE_CONFIG`, 7 Dec). Critical €15.2k (was €22.3k), low upgrades
  €10.1k, high €8.0k, loan fallbacks €128.8k.
- `plan.py budget_from_items()`: a BUDGET line that the baseline does not use is now set to 0, so the page totals equal the
  item list. Before, the liquid line kept its hand-written €2.5k. The `ls` hardware note says the liquid is a ~€7.1k upgrade.
- Site: `dylan-cern-site` 8d15f0f on master; only `facilities/lnl-feasibility.html` was rsynced to EOS; live page checked.
- Loans ranked by their fallback price (item list, small-plastics set-up): 5 × N1081B €34.9k, 8 × 2″ PMTs €17.6k (no
  lender yet), FEU↔M1 cables €14.4k, PMT HV €14.3k, beam-line valve €7.5k, FIFOs €6.9k, MM HV €6.3k, NIM bin €5.1k,
  LEMO set ~€8k. No price: DREAM FEUs/TCM (CEA) and the SiPM walls + summing boards (INFN). Logistics ≈ €6k of the
  €15.2k (van €2.4k, Stephan €3.6k, INFN pays).
- Feedback given on Dylan's e-mail draft: the CERN-pool NIM trigger set is missing (~€50k if bought); 13 HV channels, not
  10; the plan does depend on the LNL pool (HV, digitizers, VME, valve); the "72k € cover" for DREAM is not in the repo.

**Next steps:**
1. Ask the CERN electronics pool whether rented modules may go to LNL (~€50k rests on it).
2. Find a lender for the 8 × 2″ PMTs; ask LNL for HV and digitizer channels.
3. Write to Ciro for the summing-board design files (and whether the boards need ±6 V).

**Gotchas / decisions:**
- The hand-written fallback of the N1081B line in `plan.py` BUDGET still says €13,960 (2 units); the item list overrides it
  with €34,900 for 5 when the page is built. Harmless, but the comment is stale.
- `x17_facility_search/lnl/FACILITY.md` was not touched: the baseline change does not change machine, dates or verdict.

## Reach against cost for the whole programme: tab "Reach vs cost" — updated 2026-12-08 (dylan-MS-7C84)

**Resume:** done and deployed: <https://dylan-neff.web.cern.ch/facilities/lnl-feasibility.html#cost>. Dylan asked for a plot of
reach (y) against cost (x) with the common costs factored out, then (same day) to extend it from the two-arm test to the
full programme, with the two-arm points kept to show the improvements.

**Done**
- `planning/reach_cost.py` → `plan.json` key `reach_cost` → tab "Reach vs cost" (`site/template.html`, pane `p-cost`,
  `reachCost()` and `rcPanel()`): two panels with one vertical axis, two arms (A–G) and four arms (H–O); toggle between
  beam days to 3σ and the limit after 5.9 beam days. Both Budget tabs link to it.
- **Cost** = cash that the energy detectors and the holder add to the stage's common cost. Two arms: common €14,906
  (item list, smallest cash per needed item over the three set-ups). Four arms: common €58,260 = the Lean preset of
  `x17_facility_search/budget/items.py` computed live (the README's "Lean €103k" is the 17 Nov figure). Big plastics:
  budget options `plastics.diy5` + `frames.do`. Four-arm liquid: unit prices of the item list (bars, housings, trays, PMTs);
  the 16 extra 2″ PMTs are priced as bought (€35.2k of the €50.9k); the 30 L of extra liquid for 8 cm has no price.
- **Reach** = Geant4 anchor(arms, holder; SiPM wall + 2 small plastics per arm, no liquid, 11 µm, pointing + TOF)
  × f_geo × f_E × K. f_geo: `slot1_feasibility/plastics_count.py`, now for 2 and 4 arms, with the liquid's face and the big
  plastics. f_E: `liquid/out/depth_scan.csv` and `liquid_builds.csv` over the row "2 cm, 10 pe/MeV". K: the toy chain
  for the big plastics on four arms gives ×0.018 in days; Geant4 (FEASIBILITY_SIM §19.3, big plastics calibrated over
  as built with the liquid off) gives ×0.031 on the Cu ogive and ×0.013 on the Al ogive + Cu liner. So K = 1.8 on the Cu
  holder (wherever f_E < 1) and 1 on the Al holder, where the Geant4 ratio is the near end of the bar.
- Beam days to 3σ (cost on top of the common):
  two arms: A 2 plastics/arm 735 (Geant4) · B 4 plastics/arm, baseline €0.3k, 216 · C B + Al €2.3k, 31 · D liquid 2 bars €7.4k, 40 ·
  E D + Al €9.4k, 3.3 · F liquid 3 bars 3″ €46.6k, 29 · G F + Al €48.6k, 2.3.
  four arms: H 2 plastics/arm €0, 531 (Geant4) · I H + Al €2.0k, 59 (Geant4) · J big plastics €27.2k, 17 · K J + Al, 1.0 ·
  L liquid 5 cm, 24 × 2″ PMTs €50.9k, 24 · M L + Al, 1.5 · N liquid 8 cm, 32 × 3″ PMTs €123.9k, 18 · O N + Al, 1.1.
- The first version of the tab (two arms only, no K) had D at 23 d (0.84 ×) and F at 16 d; with K they are 40 d (1.1 ×) and 29 d.

**Gotchas**
- Only A, H, I and the Al/Cu ratios are Geant4. S14 (Geant4 of the liquid bars, wall-only PAIR) replaces the liquid
  estimates. The liquid and the big plastics differ by less than their bars: the plot does not rank them.
- K uses the Cu OGIVE's big-plastics row for the built Cu hemisphere (no big-plastics run exists for the hemisphere),
  and a four-arm ratio for the two-arm points.
- Below ~10 beam days to 3σ the background-shape error decides (FEASIBILITY_SIM §8 item 9), which the scaling ignores.
- Four arms with small plastics have 2 per arm (only 8 exist), so H is worse than B. Four arms with the same
  detectors gain ÷1.4 (Cu) to ÷1.8 (Al) in Geant4.
- The proposal's road (Fig. 4) quotes ~1.4 beam days for four arms + Al + large plastics (transfer through the
  "liquid working" row); here it is 1.0 (0.75–2.4). Same inputs, different transfer; inside the bar.
- The four-arm common cost assumes the Lean preset's loans and nothing reused from slot 1 (gas lines, sensors would be).
- `plastics_count.py` needs pandas: `~/PycharmProjects/nTof_x17/.venv/bin/python` (45 s). `reach_cost.py` reads CSVs and
  imports `x17_facility_search/budget/items.py`; system `python3` is enough.
- A's cost is the baseline minus €157 (PLASTICS_COUNT §4), a constant in `reach_cost.py`.

**Next steps:** S14 Geant4 for the liquid; ask whether 16 more 2″ PMTs can be lent (it moves L from €51k to €16k); a
price for 30 L of liquid; a new scenario goes into `SCENARIOS` (and `RC_LAB` in the template if its label collides).

## E-mails of 8 Dec recorded; Gustavino's points checked — updated 2026-12-08 (dylan-MS-7C84)

**Resume:** PF's answers + Italian co-proponent thread in `correspondence/`; Gustavino wording ON HOLD (`proposal/GUSTAVINO_POINTS.md`).

**Goal:** record Pierfrancesco's 8 Dec answers and the co-proponents' "Draft proposal" thread; judge Gustavino's two
suggested emphases for the proposal.

**Done**
- `correspondence/2026-12-08_mastinu_budget_answers.md`: JUNO liquid has the fluors (so the n_TOF light loss was the cans);
  no SiPM card design (ask Ciro); van "in principle yes"; LNL: pure gases cheap, custom mixtures expensive, some reducers
  (which fitting do we need?); n_TOF mechanics will be resent.
- `correspondence/2026-12-08_coproponents_draft_proposal.md` (translated): Massimi and Gervino approve as is, with
  affiliations; Massimi thinks ATOMKI subtracted a no-sample background (arXiv:2611.21719 recommended); Gustavino wants the
  3D tracking to the target and the θ acceptance vs ATOMKI (90°) / MEG II stressed. PF ill: Dylan runs the 9 Dec meeting.
- plan.py QUESTIONS updated (stand, liquid, LNL gas, CEA van, author list; new question for Ciro); page redeployed.
- `proposal/GUSTAVINO_POINTS.md` (toy `proposal/figsrc/x17_direction.py`):
  - Tracking: "eliminates" is too strong. The pointing cut is already in the proposal and ~300 cosmic pairs still survive
    at 1.10 MeV next to ~320 beam pairs. New, true point: ATOMKI measures one point per lepton, so it cannot test pointing.
  - Angle (θ = X17 direction to the beam): MEG II generated X17 isotropically (its §3.1); ATOMKI sees only θ_X ≈ 90°.
    Toy: ATOMKI-like plane rate ×1.45 (sin²θ) / ×0.78 (1+cos²θ) vs isotropic, a factor ~1.9 ≈ MEG II's 2.07 margin;
    MX17 two arms ±3 % (θ_X 49–131°). So his point is right in principle; this run cannot measure it (~12 X17 pairs).
  - Proposed wording: 1 sentence (ATOMKI one point), 2 sentences (MEG isotropic assumption), 1 sentence (our broad θ_X).

**Next steps**
1. Dylan decides on the Gustavino wording (on hold, 8 Dec). If used: check page space in Overleaf (local `body.pdf` is stale).
2. Proposal: Massimi's and Gervino's affiliations (Overleaf vs `proposal/latex/` — check which is master).
3. Reply to PF on the reducer (bottle-side fitting + 6 mm outlet for the CEA flow controller); write to Ciro.

**Gotchas**
- The toy is geometry only (no scattering, no trigger); confirm the θ_X range on the Geant4 X17 sample (L19/L20) before
  quoting it. `x17_direction.py` stubs out `lnl_rates` because system python has no pandas.

## Budget notes of 8 Dec (second batch): MM window, Rohacell, gas fittings, SiPM boards, PMT split, FEU cables — updated 2026-12-08 (dylan-MS-7C84)

**Resume:** all 8 items added to `~/.claude-hub/notes/dylan/archive/Budget Notes.md` on 8 Dec are done, deployed and ticked; the
note has no open item. Dylan adds new `- [ ]` items there; tick only the ones done, by their full text.

**Done (deployed to dylan-neff.web.cern.ch/facilities/lnl-test-items.html):**
1. **Chamber gas fittings:** a short tube, a white plastic inline filter and a plastic on/off valve on the inlet; the outlet the
   same after the gas sensor (`gas_chin`, `gas_chout`, new looks `pfit`, `pfit2`; item `gas_valves`). Lines stay the aluminium-barrier tube.
2. **Rohacell holes:** the CAD's 36 Rohacell screw holes are shifted by −30 mm in x and y against the board's and the support plate's
   holes, so one row on two sides fell ~16 mm inside the active area. A CAD error: `mx17_cad_mesh.py` `fix_rohacell()` redraws the
   sheet with the holes moved onto the screws. Worth telling Timoté (CEA) if the STEP is used for anything else.
3. **Mylar window:** it was in the CAD but invisible: the 60 µm foil sat on the flange face and lost the depth test. Now drawn as
   aluminised Mylar (mirror-like on the 2 Jul photo along the beam), with a polygon offset and a silver emissive (`LOOK.window`,
   `po`, `em`/`ei` in `site/model3d.js`). No shadows on it.
4. **SiPM wall readout** (Dylan's photos of 17 Jul, copies in `planning/model3d_ref/ntof_sipm_board*_20260717.jpg`). The boards are
   INFN Milano "SiPM gamma-flash recovery" Rev.01: 12 bar-end inputs (2 micro-coax each), 3 group outputs OUT1–OUT3 (4 bars each),
   a 4th output (label unreadable; maybe a sum) and an ENABLE (TTL) input, the n_TOF γ-flash blanking from N1081B M6.C. n_TOF data:
   8 channels per wall (4 groups × top/bottom), 32 for 4 walls, 16 bars per wall. That fits 3 outputs per board with 2+2+1+1 boards
   per bar-end level (12 boards). Dylan's "5 outputs" are the 5 LEMO sockets of one board, not 5 group outputs. For LNL: 2 boards at
   each end of the bars, all 20 bars read, 5 segments × 2 ends = 10 outputs per wall, 20 in all (`wall_boards` qty 8 boards).
   `wall_dark` (upgrade) removed; ×7 pairs instead of ×5 with the wall-only PAIR (FRESH_LOOK §5.1 toy).
   Knock-on: digitizer 33–37 channels → 40 (5 desktop units or V1742 + 1; fallback €1,331), wall OR takes 5 of the N1081B section's
   6 inputs (the OR uses all 6; n_TOF ORed input 5 on 13 Jul), 428F: 5 sections per wall.
5. **LEMO Ts on the wall boards** (as on the photo): each wall output leaves as two 16 ns cables (digitizer, 428F). New groups
   `wall_tees` and the boards drawn from the photo (`wall_boards`, inside the wall's depth); the wall's detail view redrawn.
6. **PMTs split at the detector** (Dylan: "I know we split them directly at the detector"): a BNC T on each base (new item `bnc_t`),
   2 BNC → LEMO adapters, two 16 ns cables per PMT; no 428F for the PMTs, so the 428F count is 3 (walls only). **Conflict to raise:**
   the n_TOF DAQ notes (`nTof_x17_DAQ/n1081b/RUN_MODES_2026-07.md`, `threshold_ladder.py`) say the plastics went through a linear
   FIFO from 17 Jul 2026, "no more BNC split", at ~2× the amplitude (x17_facility_search daq_trigger/PLAN.md lesson 5). The 428F's
   2 spare sections (+1 unit) can take the PMTs again if needed.
7. **FEU cables in the whole set-up:** one blue bundle per arm, 8 plugs in each of its two FEUs, breaking out at the chamber's corner
   into one cable per MEC8 output (routes get `fan`, `fan_rad`; M1 anchors `mec0–15`, `mecv0–15`, `brk`). FEU faces have 16 connectors
   (2 columns of 8, as in the 29 Jun crate photo), in the rack and in the chamber's detail view.
8. **Cosmic position (later the same day):** the whole n_TOF frame now turns by 90° with the arms in it (Dylan: "probably how we'd
   actually do it"), instead of remounting the arms. `stand_frame` is in the roll group; the clearance check tests the arms against
   the frame and both against the fixed parts (new: pumping branch 4.2 cm from the frame in the beam position). STAND_REUSE.md §5
   keeps remounting as the fallback. **Ask LNL:** how to lift and turn ~100 kg (crane or hoist in the hall, or a turning jig).
- Totals: 16 ns LEMO 51 → 59 used (71 with spares) for the small plastics, 67 (81) with 12 PMTs, against n_TOF's ~60 (estimate): ~10–20
  may have to be bought (~€0.5–1k, not in the cash total). Needed cash, small plastics: €15,113 → €15,206.
- Clearance unchanged at 1.4 cm (n_TOF frame to the wall's Ts, arm A, beam position); in the cosmic position the line's pumping
  branch is 2.7 cm from arm A's boards (was 4.5 cm from the chamber).
- Central inventory (`x17_facility_search/inventory/inventory.py` walls) has the board facts.

**Next steps:** ask Pierfrancesco / INFN Milano what ENABLE needs with no γ flash and what the 4th output is; whether the 4 bars unread at
n_TOF have their SiPMs connected; the bias wiring (one cable per wall or per board). Dylan to settle T or FIFO for the PMTs. Count n_TOF's
16 ns cables.

## Gas cost against performance: decided, documented, on the site — updated 2026-12-08 (dylan-MS-7C84)

**Resume:** done. **Decided (Dylan, 8 Dec): the NSW gas Ar/CO₂/iC₄H₁₀ 93/5/2 stays the baseline; an Ar/CO₂ mixture
(93/7, or the store's 92/8) is the cheaper backup, tested in bench test M5.** Budget unchanged (3 bottles of 93/5/2).
Write-up `gas/COST_STUDY.md`; note <https://dylan-neff.web.cern.ch/notes/lnl-gas-cost.html>, linked from the feasibility
page (Overview button "Gas: cost and performance") and the items page (gas section header, `SECLINK` in
`site/items_template.html`).

**Done**
- CERN store checked on EDH (Chrome, 8 Dec): every code in COST_STUDY §3 matches the 29 Sep scrape except Ar/CO₂ 82/18
  (CHF 44.82 → 62.40). Per m³: 93/5/2 isobutane €106, methane 93/5/2 €62, Ar/CO₂ 93/7 €24, 92/8 €6, 82/18 €5.6;
  pure Ar €7.8, so an own mixer runs at ~€8/m³. The 93/5/2 bank (60 m³, €32/m³) stays at CERN.
- Other suppliers (§4, URLs): nobody publishes a 93/5/2 price. CERN prices match the negotiated SIAD / Sapio / Messer
  contracts and are 2–3.5× below Air Liquide list. European suppliers label even Ar/CH₄ 95/5 flammable (UN 1954).
- Magboltz: Ar/CO₂ 92/8, 82/18, 80/20 added, and fine water steps for 93/7 and 90/10 (33 tables, desktop, no failures).
  82/18 and 80/20: D_T ~150, spread ~16 % even at 0.5–1 % water, but 11–15 µm/ns (2.1–2.9 µs drift, 35–50 DREAM samples).
- Result: Ar/CO₂ 93/7 drifts like 93/5/2 at a quarter of the price; it lacks only the isobutane's quenching (NSW:
  93/5/2 baseline, 93/7 backup, iC₄H₁₀ lowers the strip HV 55–70 V). Volumes: slot 1 ~11 m³ (€1.8k), slots 1+2 ~52 m³
  (€6.4k). Mixer hardware €4.5–6k (Ar+CO₂) or €6.5–11k (with isobutane); the 3-gas mixer breaks even at ~75 m³
  against 93/5/2 and ~135 m³ against the methane premix: no mixer for slot 1. Cheap gas buys flow, flow buys dryness (§7).
- Recorded in plan.py (task M5 now tests Ar/CO₂ 93/7 too; HARDWARE `gas` note) and test_items.py (`gas_run` note).

**Next steps**
1. Ask the CERN store: the 92/8's grade and impurities; why class 1 93/7 is cheaper than class 3; may bottles leave CERN.
2. Ask LNL (Pierfrancesco): supplier and price for 93/7 and 93/5/2, and the SDS flammability of 93/5/2.
3. Ask CEA (Stephan): can the M5 bench run a second gas bottle (Ar/CO₂ 93/7)? Add a 93/7 bottle (~€180) to the
   bench budget when M5 is planned in detail.
4. Slot 2: decide on a mixer after slot 1 (COST_STUDY §9.4).

**Gotchas:** the note is regenerated with `python3 gas/make_cost_note.py OUT.html`, then
`add-note.py OUT.html --slug lnl-gas-cost --force` in dylan-cern-site. `cost_study.py` reads the Magboltz tables through
analyze.py; a new gas needs its tables first (`magboltz/run_local.sh`, logs to `$WORK_DATA/lnl_x17/gas_logs`); mixer
hardware prices are in `CAPEX` at its top. On 8 Dec another session (budget-notes-followup) had uncommitted work in
plan.py / test_items.py / model3d; the pages were built from a clean worktree and only the two LNL pages + the note
were rsynced, so its work was not published.

## Budget notes of 8 Dec: detector detail views, NIM bin, Dylan's network gear, DREAM cables — updated 2026-12-08 (dylan-MS-7C84)

**Resume:** all 8 items of the hub note `~/.claude-hub/notes/dylan/archive/Budget Notes.md` are done, deployed and ticked.
Dylan adds new `- [ ]` items there; do them and tick only those (match the full text: a loop over every open item ticks
items added while you work).

**Done (deployed to dylan-neff.web.cern.ch/facilities/lnl-test-items.html):**
1. **Detector on its own (3D tab).** New toolbar row: the small plastic, a liquid bar (per set-up), the γ monitor, a SiPM
   wall and a Micromegas, each alone with every connector and cable to the module it plugs into (cables drawn short).
   PMTs: SHV in, BNC out, BNC → LEMO adapter (n_TOF's), 16 ns LEMO to a 428F section that makes the two copies (5 ns +
   MCX adapter to the digitizer, 2 ns to the N1081B OR). **No LEMO T for the PMTs:** the T split halved the plastic
   amplitude at n_TOF and a FIFO replaced it on 17 Jul 2026 (daq_trigger/PLAN.md lesson 5); the Ts are for the 16 wall
   ends and the γ monitor (17 + spares = 21). Wall: 8 LEMO outputs → Ts → digitizer and 428F (segment sums) → N1081B;
   bias cable. Micromegas: 2 SHV, 16 MEC8 cables to FEU X and Y, TCM links, network and LV cables. The side panel lists
   what one detector needs, × the detectors of the set-up, against the item list (✓). Geometry: `planning/model3d.py`
   DETAILS (`detail`, `rack_end`, `pmt_end`, `pmt_cables`; solid kind `wire`); counts: `planning/test_items.py` CHAINS and
   `chain_check()` (asserts the list collects enough); page: `site/model3d.js` (`buildDetails`, `applyDet`, `detPanel`,
   `pool`), URL `?m3det=plast|liq2|liq3|gmon|wall|mm`.
2. **HV cables:** 2 per chamber (the CAD's SHV box has 2 SHV sockets; mesh at ground) and 1 per PMT + γ monitor are
   rows of the Cabling tab ("High voltage and bias", `HV_KINDS`), checked against `shv_mm` (6), `shv_pmt`, `wall_bias_cab`.
3. **NIM bin:** the DREAM rack has its own (`nimbin_dream`, CEA, holds the 5 N1081Bs); only one bin is rented (`nimbin` qty 1).
4. **Dylan's own** switch (`switch`) and 10 GbE PCIe card TP-Link TX401 (`nic`); central inventory `dylan_nic`. The
   switch's model is still not written down (ask).
5. **DREAM rack cables:** TCM ↔ FEU links are Ethernet and come with the FEUs; `dream_netcard` + `dream_netcab` (4 FEU
   + 1 TCM to the rack's network card) come with the rack; `lv_cab` = the FEU LV leads on the rack, borrowed with the
   FEUs (no cost). `eth` now buys only the 2 long runs from the PC + 4 spares (€60).
6. **Items tab hides the optional upgrades (and spares) by default** (`fUp = false`; jumping to one shows it).
- Needed cash: small plastics €15,311 → €15,073; liquid 2 bars €22,183.

- Later on 8 Dec (Dylan): the switch is a **GiGaPlus S25-0802T** (8 × 2.5 GbE + 2 × 10 GbE, unmanaged; jumbo frames passed
  through it at n_TOF). It uses 9 of its 10 ports at LNL (PC, DREAM network card, 5 N1081B, 2 HV units); the 2 optional PDUs
  would need one more port. The PMT bases are SHV in, BNC out (confirmed). `eth` now also buys one cable per N1081B and per
  HV unit: 13 cables, €100. Needed cash: small plastics €15,113.

**Next steps:** the γ monitor's base connectors; whether LNL's HV units have network ports (an N1470 has USB); whether
the sensor logger needs a network cable; if the PDUs are bought, a second small switch.

## Site links to the items page; the beam-line page compared — updated 2026-12-07 (dylan-MS-7C84)

- The items and budget page (`facilities/lnl-test-items.html`) was reachable only from a button inside the feasibility page.
  It is now linked from `lnl.html` (own card), the facilities index (shared list, noscript list and the LNL card's data, through
  x17_facility_search `survey/dashboard.py` and `survey/proton/proton_dashboard.py`), the feasibility page (breadcrumb and an
  Overview button), the old four-arm `budget.html` and `lnl-beamline.html`. `lnl-setup-3d.html` and `lnl-beamline.html` link back to `lnl.html`.
- `facilities/lnl-beamline.html` (x17_facility_search `lnl/target/opt_beamline.py`, 26 Oct) is the same photo read the same way
  (TARGET_OPTIONS §18, 1.23 mm/px). Every part of it is already in `planning/model3d.py` (`beamline`, `line_vac`, `line_valve`,
  `line_air`, `line_stand_photo`), with more detail (flanges, pump cross, actuator, hall). Not merged; the 3D tab links to it for
  its X17 pair tracing through the line.

## Budget notes of 7 Dec: Micromegas from the CAD, 8 small plastics, the photographed line, the person — updated 2026-12-07 (dylan-MS-7C84)

**Resume:** Dylan's to-dos for the items page are in the Claude Hub note `~/.claude-hub/notes/dylan/archive/Budget Notes.md`
("LNL Budget Notes Dec 7 26"). Read it, do the open `- [ ]` items, tick them as you go. All four of 7 Dec are done and deployed.

**Done (deployed to dylan-neff.web.cern.ch/facilities/lnl-test-items.html):**
1. **Micromegas from the CEA CAD.** `planning/mx17_cad_mesh.py` (CadQuery venv: `~/.venvs/cq/bin/python`) meshes the v1.3
   module STEP (`$WORK_DATA/lnl_x17/cad/mx17_module/`, master on EOS `x17/cad/mx17_module/`) into
   `site/assets/mx17_module.bin` (42k triangles, 510 kB; the 4 Samtec connectors as boxes, the O-rings left out) and
   `planning/out/mx17_mesh.json`. `build_page.py` copies the .bin next to the page (`facilities/lnl/`) and to `site/out/lnl/`;
   `model3d.js` (`loadCad`, `attachCad`) draws it in place of the boxes of the groups with `cad=True` ("mm", "m1"). The boxes
   now carry the CAD numbers (the 470 × 470 × 8 mm Al support plate with its 402 mm window, offset −15 mm like the board and
   the Rohacell; field cage; SHV box and connectors; gas ports; survey targets; M1 cards 41 × 180 × 6.6 on GFZ connectors);
   they stay for the clearance check and are drawn if the file does not load. New source key `cad`.
2. **Chambers turned by 180° in their plane (`MM_FLIP` in model3d.py).** Unturned, the CAD's upstream gas port is 1.5 cm off
   the line's vertical plane, and in the cosmic position the lower arm's inlet valve hit the photographed bellows. Turned,
   the inlet is on the downstream side and the upstream port 12 cm to the side; the M1 cards and SHV box are on the +t, +z
   edges. Gas routes re-drawn.
3. **Small plastics: 4 per arm (all 8), turned 2 × 2** (`PLAST_ARM` in `planning/test_items.py`). The guide and PMT are on the
   20 cm edge (Dylan); the bars are turned so that the PMTs leave sideways past the corner posts (along the beam they would
   hit the trestles in the cosmic position). Toy (`slot1_feasibility/plastics_count.py`, `PLASTICS_COUNT.md`): ×3.0 the pairs
   with an energy on both legs, ×0.29 the days; 3 per arm ×1.7. Cash €15,154 → €15,311; at risk if loans fail +€16.9k (4 PMTs,
   a third N1470). 8 PMTs = the liquid-2-bar electronics (9 HV channels, 10 SHV, 4 FIFOs, 29 digitizer channels). 2D Detector
   view and plan.py (HARDWARE plast, pmt; question to the lender) updated.
4. **The LNL line as photographed** (Pierfrancesco's photo of 26 Oct, the only one: the mail attachments are byte-identical
   to `x17_facility_search/lnl/pictures/`). New groups, src "photo": `line_vac` (tee, elbow, bellows ~16 cm below the axis,
   pump cross, the pump below drawn faint), `line_valve` (VAT gate valve, actuator 21 cm up), `line_air` (the Ø 6 mm Cu line
   to the cup, read as the dome's forced-air cooling), `line_stand_photo` (the floor stand at 17 cm, faint red: must move).
   The hall, its own "Hall (photo)" system, drawn faint: the back wall ~4.5 m on arm A's side (±40 %, from the chair and
   trolley sizes; the camera looked towards −x since the beam comes from the photo's right), a covered cable trench along x
   near the target's z, a grey cabinet on arm B's side ~0.6–1 m upstream (12 cm from arm B's wall boards).
5. **Person:** 28 % opaque, no shadow, clicks pass through, moved to 2.6 m downstream and 1.5 m beyond arm A; "Person"
   checkbox (remembered in localStorage `m3person`; URL `?m3person=0`).
6. Clearance check: tilted boxes (the trestles' braces) are sliced along their length, so they no longer report false
   overlaps. All three set-ups clear in both positions; nearest: the bellows 4.5 cm from the lower chamber (cosmic).

**Next steps:**
1. Ask Pierfrancesco: a floor plan of the hall with the line end (or a photo from the other side), where the pump stands,
   whether the test uses this line end, and the forced-air supply. Replace the hall estimates.
2. Ask the plastics' lender for all 8 plastics and 8 PMTs (plan.py QUESTIONS). A Geant4 run with the 2 × 2 plastics
   (MX17_Full_Geant `backscint_*`) would replace the toy.
3. Measure the plastics' light guides (11 cm is a guess) and check that the mounts can hold the bars turned.

**Gotchas:** the .bin is committed in `site/assets/`; rerun `mx17_cad_mesh.py` only if the STEP changes. The CAD mesh is
written in the CAD's orientation; `MM_FLIP` turns both the boxes (model3d.py) and the mesh (model3d.js).

## Logistics budget (van, Stephan's mission) and the items page Overview — updated 2026-12-07 (dylan-MS-7C84)

**Resume:** ballparks are in the item list; wait for Pierfrancesco's answer on the logistics (Dylan asked him 7 Dec), then update.

**Goal:** put the transport and Stephan's mission (INFN pays) into the slot-1 budget, and make the items page's Overview
lead with the numbers that matter (cash needed, the DREAM loan value).

**Done (7 Dec, all deployed to dylan-neff.web.cern.ch/facilities/lnl-test-items.html):**
- **Transport (`ship`): €2.4k (1.8–3.5k), was a €2k guess.** Dylan drives an automatic 8–9 m³ van (Trafic / Vito /
  Transit Custom class, under 2 m tall, so class-1 tolls), hired in France for ~5 weeks (12 Jun – 19 Jul), kept at LNL for
  the run. Route Saclay → CERN (one night near Geneva) → LNL and back. Hire ~€1.6k + cross-border fee ~€50 + fuel ~€440
  (~2,900 km) + tolls ~€320. High end: dearer hire and a start near CERN (+ a CERN → Saclay → CERN leg, +1,100 km).
  Load: the DREAM rack (~60 × 80 × 103 cm on castors), Micromegas A and B, the n_TOF frame and trestles, LV, N1081Bs and
  NIM modules, LEMO cables, small items: ~3 m³ (estimate, no packing list). **The gas bottles are not in the van**
  (Dylan); `gas_run` says Italian supplier through LNL or shipped by the CERN gas store.
- **Stephan's mission (`mission_cea`, plan.py HARDWARE `mission`, own BUDGET line, tier need): €3.6k (2.6–5.6k).**
  Two trips by plane: 13–18 Jun (installation) and 4–17 Jul (beam + teardown), 20 days, 18 nights. Meals 20 × €61.10
  (the two-meal cap in INAF / university mission rules; INFN's own rule not checked), rooms ~€90, four one-way flights
  Venice ↔ Paris ~€200. Not counted for the cosmic commissioning (21 Jun – 2 Jul); staying the whole time is the high end.
- Needed cash now: **plastics €15.2k, liquid 2 bars €22.4k** (was €11.2k / €18.4k).
- Van options compared (estimates, no quotes; in the `ship` note): one van kept the month is cheapest of the self-driven
  options; two short hires with flights in between cost more (~€3k + 4 driving days + 2 flights) because the empty legs
  double fuel and tolls; a pallet carrier (~€1–1.5k both ways) is cheapest but DREAM and the chambers travel without us.
  A one-way hire France → Italy is usually refused or carries a large fee. No monthly automatic-van price is published.
- Overview tab: top row = cash needed, **DREAM loan from CEA €72k** (the liability as at n_TOF, full 8-FEU system;
  `dream_loan` in test_items.py `data()`, source x17_facility_search `budget/items.py` `dream`), at risk if loans fail,
  secured. "Line items", "Still to ask" and "Optional upgrades" are a row under the section cards. "How to use" and
  "What the three set-ups are" are closed `<details>` below that (open state kept across re-renders, not stored).
- The page opens on **Small plastics** (`PAGE_CONFIG`; the stored set-up choice moved to localStorage key `cfg2`).
- New questions in plan.py QUESTIONS and the page's OPEN list: Stephan (dates, flying, CEA vehicle); Pierfrancesco
  (which INFN fund, documented costs or a daily allowance, LNL guest house).

**Next steps:**
1. When Pierfrancesco answers on the logistics: update `ship` / `mission_cea` in `planning/test_items.py`, rebuild, redeploy.
2. Get real quotes for an automatic 8–9 m³ van for 5 weeks with Italy allowed (Sixt, Europcar, Hertz, Carrefour Location).
3. Make a packing list to confirm ~3 m³ and how the DREAM rack is loaded (ramp or two people).
4. Decide whether the budget baseline (plan.py, feasibility page) moves to plastics too: it still prices liquid, 2 bars
   (`DEFAULT_CONFIG`), so the two pages show different totals (€22.4k vs €15.2k on opening).
5. Dylan's own travel and subsistence, and the insurance of DREAM, are still unpriced (`travel`, `insurance` items).

**Gotchas / decisions:**
- Dylan's start point is not known: the central estimate assumes Saclay; a start near CERN is in the high end.
- The DREAM €72k is a liability, not cash: it is shown as a card only and enters no total.

**Key files & commands:**
- `planning/test_items.py`: items `ship`, `mission_cea`, `travel`, `gas_run`; `PAGE_CONFIG`, `dream_loan`, OPEN
- `planning/plan.py`: HARDWARE `ship`, `mission`; BUDGET line "Stephan's mission…"; QUESTIONS
- `site/items_template.html`: `renderOverview()` (tiles, folded boxes, `foldOpen`), `.tile.lead`, `details.fold` CSS
- `python3 planning/test_items.py && python3 site/build_page.py`, then in dylan-cern-site `python3 scripts/build.py && scripts/deploy-eos.sh`

## The stand: the n_TOF frame on its side — updated 2026-12-07 (dylan-MS-7C84)

**Resume:** everything now uses the n_TOF frame concept (`mechanics/STAND_REUSE.md`). Waiting for Pierfrancesco's frame
CAD (Dylan emailed him 7 Dec). Then set the three sizes in `mechanics/ntof_frame.py`, `MEASURED = True`, and rerun
`~/.venvs/cq/bin/python mechanics/stand_reuse.py`, `planning/test_items.py`, `planning/plan.py`, `planning/model3d.py`,
`site/build_page.py`, then build and deploy dylan-cern-site. Add the CAD to EOS `x17/cad/ntof_frame/`. Dylan will also ask
about the SiPM wall CAD and the LNL beam-line end.

- `mechanics/ntof_frame.py` is the one place for the frame size (0.8 × 0.8 × 0.8 m, 40 mm profile, ESTIMATED from
  photos), the trestles (1.3 m wide, 45 × 45) and the rule that moves the liquid out until its PMTs pass the corner
  posts (5 mm margin) and enlarges the face to keep the angle. The concept script, the 3D model and the item list read it.
- Liquid: 2 bars + 2″ PMTs start at 39.4 cm, 58 × 58 cm, 26.9 L per arm; 3 bars + 3″ start at 40.6 cm, 60 × 60 cm,
  28.8 L per arm. **The liquid is now tight: about 68 L of the 70 L** with 2 bars, risers and an extra prototype bar.
  The housing encloses the bars only; each PMT is sealed at its window. Plastics (small-plastic set-up) move to 42.4 cm.
- 3D model: `stand_frame` (fixed) and `stand_base` (trestles) replace the rolling rings; holders `stand_hold_liq*` move
  with the arms; "Cosmic position" turns the arms 90°, standing for remounting them in the top/bottom slots. Box solids
  may carry `rot` (degrees, lab axes), used for the braces. Clearance (page and a Python replica): PMTs 5–8 mm from the
  posts, the bottom arm's housing 8 mm (3 bars) / 27 mm (2 bars) above a trestle rail.
- Correction (Dylan): the CEA "pince scintillateur" clamps in `assembly of scintillators.stp` were not used at n_TOF;
  new clamps were printed and the cans zip-tied (`mechanics/CAD_INVENTORY.md`).
- Not yet checked: sim2arm acceptance with the moved, larger liquid (`STAND_REUSE.md` §6).

## The gas system for the budget — updated 2026-12-07 (dylan-MS-7C84)

**Resume:** gas system done for the budget (series, relief bubbler needed, PT100s optional). Next: ask LNL/CEA for the loans.

**Next steps:**
1. Ask LNL (Pierfrancesco): 2 regulators for the W21.8 LH bottle valve, a table next to the bottles, the exhaust point.
2. Ask CEA (Stephan): which analog flow controller (range, gas) and which oil bubbler can travel to LNL; the windows'
   largest overpressure, which sets the relief bubbler's dip depth (16 cm placeholder).
3. Decide on a fourth (spare) gas sensor module.
4. Optionally bring `x17_facility_search/slow_control/GAS_PANEL.md` and `gas/GAS_STUDY.md` §6 in line (they still say
   parallel feeds and a dryer).

**Decided (Dylan, 7 Dec), in `planning/test_items.py` section 9 and `sc_cells`:**
- Chain: 2 premix bottles → a regulator on each bottle (**borrowed from LNL**) → 6 mm low-permeation tube → **analog flow
  controller borrowed from CEA** → gas sensor 1 → chamber A → gas sensor 2 (A's outlet) → chamber B → gas sensor 3
  (B's outlet) → **oil bubbler borrowed from CEA** → exhaust. Chambers **in series** for now.
- **No dryer** (most water comes in through the mylar windows); the dryer, its particle filter, the pigtails and the
  panel's ball valves are gone. No copper: every line is 6 mm Synflex-type tube.
- **3 gas sensor modules** (gas_analyzer, the repo is private: lnl_x17 is public, so only the function and the cost are
  written here): ~€230 of parts per module (est.) + €65 readout adapter/supply/cables, × 1.5 safety factor = **€1,150**
  (650–1,500). Replaces the SHT85 cells (€375) and the per-chamber flow sensors.
- **Tube: 100 m** of 6 mm, enough for the final experiment (four chambers in parallel ~80 m + 20 %); the test uses ~30 m.
  Fittings recounted for the series layout: 25 × €8.
- **Upgrades** (new plan.py line `gasup`, low tier, €3.3k): two-inlet change-over regulator (€1.1k, estimate, no quote),
  electronic MFC (€1.2k) + supply + flush bypass, logged bottle gauges (€400), parallel feeds (needle valve + rotameter
  per chamber), relief bubbler on the inlet. O₂ cell stays an upgrade (slowup).
- Gas + slow-control cash (liquid, 2 bars), needed: **€7.5k → €3.6k** (3.0–5.5k): bottles €1,756 (run + CEA bench),
  lines €470, modules + logger €1,400, leak kit €20. If the three loans fall through: +€1.4k. Whole test needed: €27.0k → €23.1k.
- 3D model (`planning/model3d.py`): the panel is replaced by a **gas table** (flow controller, sensor 1, bubbler), the
  regulators sit on the bottles, sensors 2 and 3 on the chamber outlets, routes bottle → table → A → B → table → vent,
  and the vent is labelled **"Gas exhaust"**. View button "Gas table". Clearance check clean in all 6 states; no console errors.

- Follow-up (same day, Dylan): the **relief bubbler is needed** (€100, line `gas`), on a tee of the supply line after
  sensor 1; dip tube ~16 cm under the oil → opens at ~13 hPa (oil ~1.2 cm per hPa); its outlet joins the exhaust. Drawn in
  3D with the dip tube, two red marks for the 16 cm and an outlet route (`?m3sel=gas_relief#model`). The exhaust bubbler's
  dip is 2–3 cm, so in normal running no gas goes through the relief. **Series is the plan for the test** (B's extra water
  is a good test of the sensors). **PT100s optional** (they already were `upgrade`; now "to decide" and no longer drawn).
  Needed for the whole test: €23.2k.

**Open / for Dylan:**
- The relief's dip depth must come from the windows' largest overpressure (the ask on `win`, to CEA).
- Not changed: `x17_facility_search/slow_control/GAS_PANEL.md` still describes parallel feeds and a dryer (a design note),
  and `gas/GAS_STUDY.md` §6 recommendations still list a dryer.

## The 3D model of the two-arm test — updated 2026-12-07 (dylan-MS-7C84)

*Note (7 Dec, stand session): the rolling-ring stand described below is replaced by the n_TOF frame on trestles; see
"The stand: the n_TOF frame on its side" above. Mentions of rings and rolling here are history.*

**Resume:** 3D model live (7 Dec late: Total War navigation, full screen, gas blue/yellow, rack panels fixed). Next: ask LNL about
the desk and network run; measure the wall enclosure width; replace the guesses.

**Goal:** Dylan asked (7 Dec) whether a 3D model of all the pieces fitting together is feasible, and to take a shot at it.

**Done:**
- `planning/model3d.py` → `planning/out/model3d.json`: 45 clickable parts (liquid, 2 bars) and 13 cable/gas routes, each
  with its items (test_items.py ids), its size, and `src` = geant (MX17_Geant AsBuiltSpec, sim2arm beam-line model) /
  spec (item list, LIQUID_PLAN) / data (19″ rack, NIM, 50 L cylinder, PMT class) / guess. Counts that depend on the
  set-up (bottles, NIM modules, PMTs, bars) come from test_items.json. It asserts that every item id exists and lists
  the items it does not draw (18 for liquid: bench, logistics, travel, N₂ and filling kits, Al end piece).
- `site/model3d.js`: the "3D model" tab of lnl-test-items.html (three.js 0.160 from jsDelivr, as on the feasibility
  page). Set-up switch, beam/cosmic position (the stand rolls 90°, B on top), explode slider, colour by materials /
  section / status (worst item state) / where the size comes from, 4 views, labels, cables on/off, section toggles.
  A click opens the part's items (same item cards as the Detector view); "Show in 3D →" on every item that is drawn
  (Items tab detail and the Detector view panel). URL options: `?m3roll=1&m3col=status&m3view=side&m3explode=0.5&m3sel=gmon#model`.
- Navigation and full screen (7 Dec, late): zoom towards the pointer, animated views, Total War keys (W A S D move, Q E rotate,
  C V tilt, Z X zoom, R F raise/lower, G go to part, M full screen, P L K stand/labels/cables), 1–7 views,
  an on-screen pad, an axis gizmo, a ? help card; ⛶ or M fills the window with the toolbar and panel floating (`?m3full=1`).
- Same evening: fresh gas drawn blue and exhaust yellow everywhere (chamber lines, panel tubes via `NSUPPLY` in model3d.py,
  pigtails, vent line); the network cable is now violet so it is not taken for gas. Rack front panels were on the backs of the
  units since 8ef1b6d (a face with no `side` defaulted to +x); the default is -x again (the rack fronts face the stand).
- Tested with Playwright from walter's node_modules (`require(~/PycharmProjects/walter/node_modules/playwright)`, Chromium
  with `--use-gl=swiftshader`); not tried on a real touch device (the hold-to-repeat pad buttons).
- Tilt direction of C / V is a guess (sources disagree on the Warhammer III defaults): C tilts down onto the scene, V up.
- Clearance check in both positions: rolling parts (arms + stand) against fixed parts with `clash=True`, on solid
  boxes (rings by radius); the floor; supports nearer than 27 cm to the target (the stand spec). Nothing collides now.
- Checked in headless Chrome and with a Playwright script (walter's node_modules): no console errors; click, roll,
  set-up switch, tab switch, dark theme.

**Found while building it (not yet in plan.py or the item list):**
- With liquid bars and a PMT at each end, an arm is ~98 cm wide with 2″ PMTs and ~107 cm with 3″ (plus housing). A stand
  that rolls them needs rings of ~1.5 m; the concept has Ø 150 cm rings at ±47 cm, so the pipe support sits at ~76 cm.
- If the HV comes as CAEN N1470 NIM modules, the bins need 20 (plastics), 23 (liquid, 2 bars) or 26 (3 bars) slots of
  the 24 in 2 bins: the 3-bar set-up needs a third bin. The `nimbin` count (14–16 slots) leaves out the HV.
- The γ monitor cannot sit below the target (as drawn in the 2D Detector view): the lower arm is there in the cosmic
  position. The model puts it on the beam axis 20 cm downstream (a guess, to ask PF).

**Later the same day: the DREAM rack from two n_TOF photos** (Dylan's, 29 Jun and 1 Jul 2026; scaled copies in
`planning/model3d_ref/`, not published). A second cabinet (~20 U, ~60 × 80 × 103 cm on castors, src "photo", scaled
from the 19″ width) downstream of the main rack, fronts ~50 cm from the stand's rings. Bottom to top, as Dylan asked:
Delta LV (~2 U), red NIM supply + fan tray (~2 U), NIM bin with the 5 N1081Bs (10 of 12 slots), the 1 U network card,
the FEU crate (~7 U: 4 FEUs, the spare, the orange TCM, blanks). FEU cables leave from the crate front to the M1 cards.
The main rack (32 U, guess) keeps the VME digitizer, PC, switch, shelf and a NIM bin for the timer, FIFOs and HV: with
HV as N1470 modules it needs 13 (2 bars) / 16 (3 bars) of 12 slots, drawn as a red overflow bin. New "Racks" view
(front of the DREAM rack); a fill light for the rack fronts. Open questions put to Dylan: is the network card a separate
1 U unit or the card with network ports in the FEU crate; whose is the cabinet, and does it travel; should the network
card and the cabinet become items.

**Later still (7 Dec): the SiPM wall's space, the DREAM rack re-ordered, front panels.**
- *SiPM wall.* Measured at n_TOF (MX17_Full_Geant `SimConfig.hh` and `GEOMETRY_COORDINATE_CONVENTION.md` §5, survey
  of 17 Jul): the enclosure's front is 11.0 cm behind the mylar, it is 3.5 cm deep and 62 cm long along the bars, with the
  bars centred. **Its width across the bars is not written down anywhere.** From Dylan's 2 Jul photo along the n_TOF
  beam (`planning/model3d_ref/ntof_arms_along_beam_20260702.jpg`) the black brackets, which mark that width, span ~62 cm
  (900 px at ~14.5 px/cm, scaled from the 46.6 cm support plate; ±3 cm for perspective). That agrees with the four-arm
  n_TOF box: with the front at 31.4 cm, the walls of two neighbouring arms can be at most ~63 cm wide. So the model draws
  a 62 × 62 × 3.5 cm black-taped enclosure with the 50 × 50 cm bar array in its middle, the black brackets between the
  chamber and the wall, and the boards at the two bar ends (INFN note of 9 May, `MX17_Documentation/sipm_wall/`; place a
  guess). The liquid's light-tight housing reached 1.4 cm into the wall, so the liquid now starts at r = 37.4 cm (was
  36.0; sim2arm used ~37 cm); the stand's posts sit outside the 62 cm (t = ±33 cm) and its back frame at 56.5 cm,
  behind the liquid frames. The plastics (41.4 cm) and the 2D Detector view (enclosure ±31 cm, bars ±25 cm) agree.
  **(ask)** the real width of the enclosure: a tape measure on one wall would settle it, and SimConfig could then carry it.
- *DREAM rack.* The FEU crate is at the very top (U 13–20), with the network card under it. The 4 FEUs are on the far
  left and the TCM (a bare green board, no panel) is right next to them. The other slots are empty. The orange card in
  the photo is an FEU without its cover, not the TCM.
- *Front panels.* `FACE` in `site/model3d.js` draws front panels on a canvas and puts them on one face of a box, or
  around a bottle: screens, knobs, LEMO/SHV/RJ45 connectors and printed names. It costs no extra geometry, about 40
  small textures. A solid gets one with `f=dict(t=kind, n=text, side="+x"|"-x")`. Kinds: lv, nimpsu, net, feu, ups,
  pdu, vme, pc, switch, shelf, n1081b, n93b, 428f, n1470, gaspanel, bottle. The panels show only when colouring by
  materials.

**Evening (7 Dec): DAQ desk, "Show only", colour by € and loans, the gas panel in detail.** Dylan asked for all four.
- *DAQ desk.* The PC left the main rack. It is a tower under a 1.6 × 0.8 m table ~2.5 m beyond the racks (lab x 2.9 m, z 2.6 m,
  a guess), with two monitors (DREAM run control and trigger screens), keyboard, mouse, chair and an LNL network socket. One
  Cat6a cable (switch → PC, ~6 m on the floor) and the digitizer's A4818 optical link run to it, as at n_TOF where the PC sat away
  from the set-up. New item `daq_desk` (borrow from LNL, to ask, €500 fallback). Views "DAQ desk" and "Fit".
- *Show only.* Each part has `sys` (model3d.py SYSTEMS: det, stand, beam, racks, gas, daq; default from its section). The
  buttons show one system (shift-click adds more); "Others faint" draws the rest as ghosts. A cable is drawn when all of
  its systems are shown (LEMO needs racks + detectors). Showing one system frames it from its working side. The clearance
  check ignores "Show only" (only the section checkboxes take parts out of it). URL: `?m3only=gas,det&m3faint=1`.
- *€ and loans* (`?m3col=cost`). Per part: cash still to spend (central price, not in hand or ordered, upgrades included) in
  orange, and loans or rentals not yet agreed at their fallback price in violet; log scale €100–€20k, glowing above ~€1.5k;
  an item drawn in several parts is split between them. The panel lists what lights up most (N1081Bs €750 + €37k of loan,
  the PMTs, the 428Fs, the M1 cards...), clickable.
- *Gas panel.* Redrawn in the order of the flow (slow_control/GAS_PANEL.md §2.5, §6.3, §7): pigtails from the bottles,
  change-over regulators with the logged gauges, ball valves, 3A dryer, particle filter, MFC with its flush bypass, inlet cell,
  relief bubbler, needle valves and rotameters (A, B, spare); returns into the exhaust manifold, O₂ cell, oil bubbler, copper to
  the vent. On each chamber's -t edge: inlet valve + filter, and on the outlet the exhaust cell, then filter and valve. Tubes
  as straight ¼″ runs with brass nuts; a printed board with the step numbers. New items (all "guess", no quote): `gas_pig`
  2 × €150, `gas_iso` 4 × €60, `gas_pfilt` €80, `gas_mfcpsu` €60, `gas_board` €150 (make): needed cash (liquid, 2 bars)
  €26,156 → €26,986. View "Gas panel".
- Checked with Playwright (8 states, the three set-ups): no console errors, no new clash, pick and shift-click work.

**Guesses to replace (colour by "Size from"):** the stand (whole design), light-tight housing, arm frames, wall board towers,
rack place (downstream of arm B, ~2 m), gas place (upstream of arm A), gas panel layout, DAQ desk place, FEU housing size and place,
pipe-support and fast-valve place, γ monitor diameter and place, beam height 1.2 m, cable routes. M1 card orientation
on the stand is not decided.

**Key files & commands:** `planning/model3d.py` (the parts), `site/model3d.js` (the viewer), `site/items_template.html`
(tab, CSS, `m3has`, `data-m3it`), `site/build_page.py` (runs model3d.py, inlines MODEL and the module).
Rebuild: `python3 planning/plan.py && python3 site/build_page.py`, then deploy as below.

## The item list of the two-arm test — updated 2026-12-07 (dylan-MS-7C84)

**Resume:** gas panel items added from the 3D model (7 Dec: pigtails, ball valves, filter, MFC supply, board). Next: Plan A cuts, quotes for the panel parts.

**Goal:** Dylan asked (6 Dec) for a detailed and accurate budget and item list of the two-detector test, down to the
LEMO cables, on the site, organised in sections, with collaborator comments. Pierfrancesco asked for this table on 4 Dec.

**Done (6 Dec):**
- Three audits (trigger and cabling; Micromegas, DREAM, gas; scintillators and mechanics) against the n_TOF as-built
  set-up and x17_facility_search. Reports: `planning/audit_2026-12-06/`.
- `planning/test_items.py` (+ `test_items_core.py`): 117 items in 14 sections, each with count, provider, state, cash
  (central, low, high), price basis and what it costs if the loan fails, for three set-ups: small plastics, liquid with
  2 bars per arm (the default), liquid with 3 bars per arm. A connection table of 35 cable groups gives the LEMO counts.
- Totals (liquid, 2 bars): 114 items, 12 secured. Cash needed €27.9k (14.4–49.4k), optional upgrades €15.9k, +€134.7k if
  every loan fails. Small plastics: €18.6k needed. Liquid with 3 bars and 12 × 3″ PMTs: €67.1k needed.
- LEMO 00 cables (liquid, 2 bars): 124 in use, 150 with 20 % spares: 33 of 16 ns, 40 of 5 ns, 66 of 2 ns, 11 of 1 ns.
  21 Ts, 17 terminators, 11 BNC adapters, 35 LEMO → MCX adapter cables.
- Page: https://dylan-neff.web.cern.ch/facilities/lnl-test-items.html (`site/items_template.html`, built by
  `site/build_page.py`), linked from the Hardware tab of the feasibility page. Tabs: Overview, Items, Who brings what,
  Cabling, Budget, Comments. Each item has "I have this / can lend it" and "Comment or correct".
- `plan.py`: BUDGET numbers now come from the item list (`budget_from_items`, asserts that the totals agree). Corrected:
  5 N1081B and 2 NIM bins (was 2 and 1), HV channels and polarities, PMT counts, digitizer channels, 9 beam days in
  PHASES and I3, gas cells moved to "need"; new lines for the stand, the HV fallback and the hall sensors.

**Done (7 Dec), page only, no numbers changed:**
- Dylan wants a bare-minimum "Plan A" for the two-detector test. The new drift windows (€1,250) and the new CERN M1
  cards (€8,000) were already `prio="upgrade"`, out of "needed". But the overview section table, the Items section
  headers and the "Who brings what" cards added the upgrades into each section's cash. All now show needed cash only
  (upgrades shown apart, or not at all on the overview).
- New **Detector view** tab: beam's-eye drawing of the horizontal pair (A left, B right; chambers, walls, liquid or
  plastics to scale, PMTs/stand/gas/racks schematic), every part clickable; side panel lists the part's items as needed /
  spares / optional upgrades, each expandable (why, status, contact, price basis, open question, comment buttons).
  Electronics and services are HTML cards under the drawing.
- Overview "Progress and cash by section": Cards (default) or Table; a total card first (needed, range, upgrades,
  if loans fail, secured); a donut per card = the section's share of the needed cash; "Section order" or "Most
  expensive first". A click on a card or row opens the section in Items with its header below the sticky bars.
- Commits: lnl_x17 7e3a560 … 97f2066; dylan-cern-site 8bbd99d … 981d8f0. Deployed and checked live.

**Done (7 Dec, later): gas, item links, anchor scroll:**
- Gas fixed to Ar/CO₂/iC₄H₁₀ 93/5/2 for the budget (Dylan). Bottles: 2 for the LNL run (high 3) + 1 at CEA Saclay for the
  drift-HV check, cosmic bench and full chain (high 2); the methane-premix bench bottle and the separate cosmic gas are
  gone. Bottle cash €3,549 → €1,756; needed (liquid, 2 bars) €27,949 → €26,156. Task M5 and the plan.py gas note updated.
- Price: CERN store checked live (Dylan logged in): SCEM 61.03.05.309.8, CHF 546.77 / 50 L, 5.5 m³, 107.5 bar, 35 wd,
  valve W21.8 × 1/14″ LH, no cylinder rental listed. No supplier publishes a price for the ternary; Air Liquide DE P10 is
  €584 net / 10.8 m³, so the CERN store is the realistic (likely cheapest) source. Note in `gas/GAS_STUDY.md` §10.
- Found: the budgeted regulator HPT601 has a UK BS 341 inlet and does not fit the bottle (spec now says DIN 477 No. 1,
  W21.8 LH); RS 198-2903 rotameter reads 6–72 L/h, too coarse for 2–5 L/h. Both flagged on the items, prices unchanged.
- Items page: `SHOP` table in `test_items.py` (store/maker links for 31 items, checked 7 Dec; optional picture
  `img=(file, title, source)` in `site/img/items/`, copied by `build_page.py` to `facilities/lnl/items/`). Shown only in
  the item's detail panel (Links row; small thumbnail by the Comments). CSV export has a links column. One picture so far
  (sc_cells, the SHT85 photo reused from gas_analyzer).
- `#it-<id>` links: the row now lands just below the sticky bars and is re-pinned after the browser's anchor jump and the
  comment re-render, until the reader scrolls/clicks/types (`pinned`, `repin()`, `scrollToEl()`; `--stick` CSS var).
- dylan-cern-site 0607555 … 1af3fda (master). Deployed and checked.

**In progress / where it stopped:** nothing half-done. No jobs running. Nothing was sent to anyone.

**Next steps:**
0. Plan A, bare minimums (Dylan, 7 Dec): Dylan goes category by category; gas bottles done. Next in gas: the panel
   (~€3.9k: MFC €1.2k, 2 regulators €1.1k with the right DIN 477 No. 1 inlet, rotameters €0.5k with a 0–10 L/h range,
   gauges €0.4k); ask LNL/CEA to lend regulators and a flow controller. Then the other categories: stand €4k, liquid arm
   frames €2.5k, acrylic bars €2.5k, transport €2k, housing €1.6k. Rebuild (`plan.py` asserts totals) and redeploy.
0b. Pictures: Dylan to say yes/no to downloading ~30 vendor photos (CAEN, Sensirion, Adafruit, Yoctopuce, NETIO, WIKA,
   Hamamatsu, Eljen, RS; ~20–100 kB each, ~600 px) for the public page; then add `img=` entries in `SHOP`.
1. Dylan decides: (a) the baseline set-up (small plastics, or liquid with 2 or 3 bars); (b) 5 N1081B and 2 NIM bins, or a
   cut-down logic on 3–4 units; (c) the γ monitor on a scaler only, or on its own self-triggered digitizer (in the list
   as a CERN-pool rental). Change `DEFAULT_CONFIG` or the items in `test_items.py`, then `python3 planning/plan.py &&
   python3 site/build_page.py` and redeploy.
2. Send the page link to Pierfrancesco (his request of 4 Dec). The questions for him are on the Overview tab.
3. Reconcile `liquid/LIQUID_PLAN.md` with `nTof_x17/ntof_liquid_study` (4 Dec): the Geant4 study finds ~15 pe for a muon
   near the PMT (the plan used 2–4) and recommends a 3 mm front wall (the plan has 10 mm).
4. The open questions of the Overview tab: rack position, digitizer connectors, PMT lender, HV unit, n_TOF cable count.

**Gotchas / decisions:**
- The comments use the Apps Script backend of the general budget page without a redeploy. The rows of this page carry
  `item_id` = `lnl:<id>` in the same "Comments" sheet; the general page hides them. An offer is a comment that starts
  with `[CAN PROVIDE: n]`. A sheet tab of its own would need a `lnl` entry in `PAGES` of `feedback_apps_script.gs` and
  one redeploy by Dylan. Sending a comment from the new page was not tested end to end (no test row was written).
- The "2 N1081B" of earlier notes was a scaling from n_TOF's 6 units for four arms. The count by section gives 17
  sections, and a unit has 4. The CERN pool had exactly 5 units in stock on 25 Nov.
- Every cable length assumes a rack within ~3 m of the stand. No file gives the n_TOF lengths; n_TOF's stock by length
  (60 / 60 / 20 / 20) is Dylan's estimate. The 2 ns cables are short by ~46: 5 ns cables fill in where timing allows.
- MCX digitizer inputs are an assumption (CAEN V1742 and desktop units). The 35 adapter cables are needed only then.
- Prices marked "guess" have no quote (acrylic bars, housings, stand, adapters). Travel and insurance are not priced.
- Detector view: the bars are drawn with the long side across the arm and a PMT at each end (LIQUID_PLAN.md: the
  bases stick out at both ends); unchecked against the real mechanics.
- Overview view choice is stored in the browser as `lnl-items-secview2` (renamed so the cards become everyone's default).
- lxplus was not reachable by ssh on 6 Dec (the shared connection was down and a new login needs the 2FA). The three
  pages were copied with `xrdcp` to `root://eosuser.cern.ch//eos/user/d/dneff/www/facilities/` using the Kerberos ticket.

**Key files & commands:**
- `planning/test_items.py` — the items, the connection table (`cable(...)` rows), `DEFAULT_CONFIG`, the open questions.
- `planning/test_items_core.py` — `item()` and `cable()`; the checks on prices and states.
- `planning/plan.py` — `budget_from_items()` links the BUDGET lines to the item list by HARDWARE id (`hw`, `cash_hw`).
- `site/items_template.html` — the page; `site/build_page.py` builds it and copies it into dylan-cern-site.
  Detector view: `drawView()` (geometry `G`, colours `SECCOL`, icons `DVIC`), `dvPanelHTML()`; overview cards:
  `dvCards()`, `totalCard()`, `donut()`. Headless check: `google-chrome --headless=new --screenshot=… file://…#view`
  (screenshots after a scroll come out blank; measure positions with `--dump-dom` instead).
- `planning/audit_2026-12-06/` — the three audit reports (the source of the counts).
- `python3 planning/plan.py && python3 site/build_page.py` — rebuild; then in dylan-cern-site
  `python3 scripts/build.py && scripts/deploy-eos.sh` (needs the lxplus connection), commit and push `master`.

## The JUNO liquid: n_TOF diagnosis and a plan for the 70 L — updated 2026-12-04 (dylan-MS-7C84)

**Resume:** liquid study done (toys): 8 cm acrylic bars behind the SiPM wall. Next: Dylan's call, then ask PF (S8), bench S13, Geant4 S14.

**Goal:** Dylan asked (4 Dec) to confirm the 70 L with Pierfrancesco's e-mails and to work out how best to use the JUNO
liquid, including why the n_TOF liquid modules failed. Write-up: `liquid/LIQUID_PLAN.md`. Every number after its §1 is a
scaling estimate (no Geant4). The proposal is unchanged.

**Done (4 Dec):**
- 70 L confirmed in the CERN mail (PF, 26 Nov: "70 l"). No e-mail names the liquid. The n_TOF run report calls it "the
  JUNO liquid", collected from Germany. LAB + 2.5 g/L PPO + 3 mg/L bis-MSB is the JUNO recipe (to confirm with PF).
  LAB's flash point is ~143 °C, so the LNL safety point is small.
- Diagnosis (§2): a fit of the nTof_x17 C4 muon-efficiency profiles (cells A, D) gives ~1 pe/MeV (0.5–1.3) at the cell
  centre and 4.5–6 mV/pe. A muon made 2–4 pe against a ~3 pe threshold. A ray-trace reproduces 0.9 pe/MeV from the
  geometry alone: Al liner in contact with the liquid (no total internal reflection), 2 cm slab, one 1.5" PMT through a
  funnel. A white liner does not help a thin cell (0.7). Clear acrylic walls + 2" guides at both ends give ×8. Cell C
  (PMT on top) looks like a bubble at the PMT.
- Use (§3): the energy, not the trigger (PAIR is wall-only; Geant4 R11 says a liquid leg adds background) and not the
  timing (1 → 0.6 ns TOF changes the Geant4 days by < 10 %). Liquid working vs none is ×1.7–2.5 in Geant4.
- Depth (§4): 6 cm of LAB stops 98 % of the X17 leptons. In the pair toy, 2 cm costs ×4–6 in days at any light yield;
  10 → 20 pe/MeV gains ×0.71, 20 → 40 only ×0.85 more.
- Builds (§5–6): slot 1 = 55 × 55 × 8 cm per arm right behind the SiPM wall (in place of the small plastics), 48 L,
  acrylic bars read at both ends: 2 bars with the plastics' 8 × 2" PMTs → 11 pe/MeV, 0.96 relative days; 3 bars with
  12 × 3" → 23 pe/MeV, 0.68; n_TOF cells as built 5.9. Slot 2: 5 cm on four arms (61 L, ×1.15 days vs 8 cm) or buy ~30 L.
- Recorded: `planning/plan.py` (S6/S7 folded into the new S14 Geant4; S13 liquid bench; S8, S9, S12 updated; budget line
  "Acrylic bars"; question and risk), page rebuilt and deployed (dylan-cern-site 08abf1d); inventory `ls` note corrected
  (x17_facility_search 0bd36eb); pointers in README, `slot1_feasibility/LIQUID_CELLS.md` (top note), FRESH_LOOK §7.

**In progress / where it stopped:** nothing half-done. No jobs running. Nothing was sent to anyone.

**Next steps:**
1. Dylan's call: drop the thin, wide layer and put the liquid (8 cm) in place of the small plastics? Mention the new
   cells in the proposal (deadline 10 Dec), or keep the simulated 2 cm "liquid working" text as is?
2. Ask Pierfrancesco (S8; the question text is in plan.py QUESTIONS): the recipe, where the liquid is and how much sat in
   the n_TOF cans, nitrogen and storage, ~30 L more of the same batch, who builds acrylic bars, which PMTs he has.
3. PF asked today (4 Dec, 09:33) for a material/cost table for the initial two-detector test. Liquid lines for it:
   LIQUID_PLAN.md §9 (acrylic bars, 8 borrowed 2" or 12 × 3" PMTs + bases + HV, 8–12 digitizer channels).
4. S13 bench: a sample of each shipment (light yield vs a reference, absorbance at 430 nm), then one prototype bar
   18 × 55 × 8 cm with two PMTs; target ≥ 10 pe/MeV per bar (two ends summed).
5. S14 Geant4: liquid bars 55 × 55 × 8 behind the SiPM wall, no small plastics, wall-only PAIR, energy from the liquid;
   2 / 5 / 8 cm vs pass 4. Needs the LS dimensions on the MX17_Full_Geant command line (old S6 note); lxplus only.

**Gotchas / decisions:**
- The raw ray-trace is ~×25 optimistic for the n_TOF hardware. Every pe/MeV in the note is scaled by K = 0.04 (anchors:
  plastic bar 0.031, cells 0.040 and 0.074). Comparisons between designs do not depend on K; a bench test replaces it.
- The plastic bars' "10 pe/MeV" (FEASIBILITY_SIM §14) is an upper bound on a from the MIP width, not a pe count.
- The pair toy has internal pairs only (no cosmics) and was ~×2 optimistic where Geant4 exists: the "×5–7 fewer days
  than liquid working" is a toy number.
- Thin cells: diffuse (white) walls are worse than specular in a thin slab; fishtail guides are worse than a PMT on the
  end window (12 vs 26 pe/MeV for 4 bars), since the missed light gets another chance.
- The C4 data come from `/media/dylan/data/x17/calorimetry/c4/profiles.csv` (desktop only; nTof_x17 liquid_salvage.py).
- Not done: the x17-board (n_TOF analysis board) has no entry for the ~1 pe/MeV result; add one if Dylan wants it there.

**Key files & commands:**
- `liquid/LIQUID_PLAN.md` — the write-up (§0 summary, §2 diagnosis, §4 depth, §5–6 builds, §7 construction, §8 bench)
- `liquid/toy/optics_liquid.py` (ray-trace, 1 min) → `fit_ntof_cell.py` (1 min) → `depth_scan.py` (10 min) →
  `builds.py` → `make_figures.py`; all with `~/PycharmProjects/nTof_x17/.venv/bin/python` (pandas), run from the repo root
  or `liquid/toy/`. Outputs and figures in `liquid/out/`.
- `planning/plan.py` S8, S9, S12–S14; `python3 site/build_page.py`, then dylan-cern-site
  `python3 scripts/build.py && scripts/deploy-eos.sh`.

## A fresh look at the measurement: wall-only PAIR trigger and the energy resolution — updated 2026-12-04 (dylan-MS-7C84)

**Resume:** fresh look done; decided: wall-only PAIR trigger, plastic or JUNO liquid for the energy. Next: plan.py S11 (wall checks) and S12 (resolution vs cost).

**Goal:** Dylan asked for a broad look at other ways to make the measurement, with no budget limit and close to what
we have. The study is `fresh_look/FRESH_LOOK.md`. Every number in it is a scaling estimate (toys and textbook
formulas, no Geant4). The proposal is unchanged. Its state is the section below.

**Done (4 Dec):**
- `fresh_look/`: the write-up, 6 figures, 5 scripts in `toy/`, 4 literature reports in `research/`.
- Findings: the design is limited by the trigger acceptance and the energy measurement, not by the opening angle.
  With no budget limit the detector is a helium TPC in a 0.25 T solenoid (Melbourne proposed it, not built). A field
  around the arms as they are does not work (3 cm drift gap).
- **Decision 1 (Dylan): the PAIR trigger goes wall-only.** PAIR = wall OR of one arm AND wall OR of the other arm.
  The planned PAIR runs in parallel. SINGLE keeps wall AND plastic. One wall threshold at 0.35 to 0.40 MeV, no upper
  threshold (the 478 keV Compton edge is 0.311 MeV, the leptons start at 0.45 MeV). Estimate: ×5 X17 pairs in slot 1
  with the 16 bars read, ×7 with 20. Randoms from the 478 keV line below 1 Hz (§5.1.1, `toy/wall_trigger.py`).
  Recorded in `planning/plan.py` S10 and in `x17_facility_search/daq_trigger/PLAN.md` §3.4.
- **Decision 2 (Dylan): plastic or the JUNO liquid we have for the energy, no crystals.** New crystals cost 50 to
  80 k€ per arm (from memory, no quote), and a loan of the n_TOF BaF₂ calorimeter as loose crystals is unlikely. The
  toy says that most of the crystal gain is light yield: 10 pe/MeV gives 0.40 MeV on the pair mass, 21 gives 0.34,
  41 gives 0.28 to 0.32, crystals 0.26 (§5.4.1 Table 7, `toy/calo_scan.py`). `plan.py` S12.
- Page rebuilt and deployed with S10 to S12.

**In progress / where it stopped:** nothing half-done. No jobs are running. Nothing was sent to anyone.

**Next steps:**
1. S11, the wall checks: the light yield of a wall segment (pe/MeV) and its cosmic peak width from the n_TOF data;
   the pair acceptance with a wall-only leg from the Geant4 tables with all pairs (EOS,
   `x17_facility_search/lnl/fetch_sel.sh`; the local `sel_v3` copy keeps only rows with a plastic leg); a free N1081B
   section for the second PAIR in the two-arm logic.
2. S12, the best energy resolution for a reasonable cost: a pe/MeV target (20 to 40 is where the gain is), plate with
   2 PMTs against split plate against a liquid cell with a reflective vessel, and a Geant4 run for the energy lost
   before the scintillator (the toy only assumes this tail).
3. Dylan's call: whether the proposal (deadline 10 Dec) mentions the wall-only trigger. It still quotes 0.8 % and
   all its rates use the wall AND plastic leg. The ×5 is a toy number until step 1.
4. Open ideas, not decided (§7 item 4): γγ with the n_TOF calorimeter as it is, a boron target, the
   inverse-kinematics note, the LNL clover group, idle INFN crystals (MEDEA, HECTOR BaF₂, PADME BGO).

**Gotchas / decisions:**
- The first report said ×7 for the wall trigger and "full crystal walls" from the n_TOF calorimeter. Both were too
  optimistic and are corrected: ×5 with the 16 bars read, and ten n_TOF crystals cover a third of one arm.
- The toy has internal pairs only and is optimistic by about ×2 where a full simulation exists. Its "big plastics"
  row uses the 10 pe/MeV of the 2 cm bars.
- The wall estimate leaves out SiPM dark noise, attenuation along the bar and the ganging of 4 bars. The lepton
  deposit comes from Geant4 rows that also have a plastic leg.
- "The JUNO liquid" is Dylan's wording (4 Dec). `plan.py` S8 still asks PF which liquid the 70 L is.
- The literature reports were written by search agents and not re-read against the papers. Several ATOMKI claims in
  them are from 2026 slides only. Crystal prices are from memory.

**Key files & commands:**
- `fresh_look/FRESH_LOOK.md` — the write-up (decisions at the top, §5.1.1 trigger, §5.4.1 energy, §7 next)
- `~/PycharmProjects/nTof_x17/.venv/bin/python fresh_look/toy/concepts_toy.py` and `fresh_look/toy/calo_scan.py`
  (need pandas and `x17_facility_search`); `python3 fresh_look/toy/{estimates,wall_trigger,make_figures}.py`
- `planning/plan.py` S10 to S12; `python3 site/build_page.py`, then dylan-cern-site
  `python3 scripts/build.py && scripts/deploy-eos.sh`

## PF's proposal review (3 Dec) applied; reply sent — updated 2026-12-03 (dylan-Yoga)

**Resume:** PF's review is in the proposal and on Overleaf; reply sent. Next: his answers (days/form of request, new target).

**Goal:** fold Pierfrancesco's annotated review of the proposal into the text before the PAC deadline (10 Dec).

**Done (3 Dec):**
- His annotated PDF and a page-by-page list of his 17 comments: `correspondence/2026-12-03_mastinu_proposal_review/`
  (README lists what was applied).
- Proposal: struck text removed; beam table moved from the abstract to the body (Table I); PADME and "once the same data
  selection is applied" in the abstract; BELINA holder + new optimised target; H₂⁺ possible but at the CN's voltage limit,
  one-day test on the 15° line planned.
- **9 beam days** (day 1 = energy calibration of the accelerator, his request; old days 1–8 → 2–9). Time at 1.10 MeV
  unchanged (5.9 beam days), so the reach is unchanged. Also in `planning/two_arm_estimates.py`, `plan.py`, the page.
- Cosmic rays: one week before the beam time in another LNL lab (PF's), no beam time (Dylan: never imply beam nights).
  ~3500 selected pairs (500/day vertical, `sim2arm/PREDICTIONS.md` §2), rejection to ~2 %.
- §I geometry paragraph: ATOMKI rings of 5–6 small telescopes → cosmic peak (MEG26) and sharp acceptance structure
  (new ref Gulyás NIM A 808, 21 (2016)); MX17 arms of ~90° → smooth acceptance (Fig. 2a), broad cosmics (Fig. 3a).
  One sentence in the abstract. Metallic-Li sentence (general, no compounds named, Dylan).
- Overleaf pushed by git (was untouched since 3d69b7d, identical to what PF reviewed). Site page + PDF deployed.
- Reply to PF: `correspondence/2026-12-03_DRAFT_reply_mastinu_review.md`; Dylan sent a version of it on 3 Dec.

**Next steps:**
1. PF's answers: how many days and in what form (9 beam days, or 7 weekdays + a weekend?); what the "new optimized
   target" is. Update Table I / §III / plan accordingly. A lighter (Al) holder changes the EPC background a lot (R13).
2. Dylan proof-reads the new §I paragraph and abstract sentences on Overleaf. "The cosmic-ray simulation does not
   explain all the ATOMKI results" has no citation of its own (Benmansour itself says the ¹²C >150° excess isn't reproduced).
3. Still open from before: P7 co-proponents/affiliations (red markers), R13 (Al holder EPC run).

**Gotchas / decisions:**
- PF's 17.64 MeV question: answer sent = IPC rate ~6× higher at 441 keV so cosmics are a small fraction there; any
  cosmic subtraction uses beam-off data (lab week + beam-configuration down time), not the 441 keV data.
- Calibration day in Table I assumes our Li target on the Cu holder (Dylan: don't ask).
- Benmansour (arXiv:2609.18383) does not discuss large arms/90° acceptance; the 90° claim rests on our own figures.
- Overleaf: re-clone and diff before every push (`git clone https://git.overleaf.com/6afdf0e8d237ac71ebb14b1f`).

**Key files & commands:**
- `proposal/latex/{abstract,body}_content.tex`; `make -C proposal/latex && make -C proposal/latex zip`
- `python3 site/build_page.py`, then dylan-cern-site `python3 scripts/build.py && scripts/deploy-eos.sh`

## Proposal v1 to Pierfrancesco; L20 same-arm study; references, γ monitor, page audit — updated 2026-11-27 (dylan-MS-7C84)

**Resume:** draft v1 is with Pierfrancesco (sent 27 Nov); next: fold in his comments, then P7 (co-proponents) and R13 (Al holder EPC).

**Goal:** get the LNL PAC proposal (deadline 10 Dec) to a version Pierfrancesco can comment on, with every number and claim
checked, and the plan page consistent with it.

**Done (27 Nov):**
- Overleaf kept in sync by git (clone `https://git.overleaf.com/6afdf0e8d237ac71ebb14b1f`, diff against `proposal/latex/`
  before each push). Dylan edits there often: five rounds of his edits were merged today (last Overleaf commit `3d69b7d`).
- Beam day = **18 h of CN beam** (`planning/two_arm_estimates.py` OPER_EFF = 0.75): 106 h at 1.10 MeV = 5.9 beam days,
  2.84 / 3.64 / 4.77 × R(ATOMKI), 260 beam days to 3σ; all figures, proposal, plan, page, x17_facility_search updated.
- Body now 5 pages (LNL submission page; the template text says 4; last 4-page version `b8c9195`); Figs. 2–4 at full text
  width; references a standard numbered list, all ten checked on INSPIRE + full texts (`proposal/REFERENCES_CHECK.md`).
- Trigger text simplified (every arm triggers; no leg/PAIR/prescale in the proposal; the prescale stays in the plan:
  DREAM 96 % live at 1.10 MeV, 88 % at 441 keV with every single).
- GLIMOS: from LNL's "Details for submission" page, not the template. Dylan set spokesperson and GLIMOS = P. Mastinu.
- γ monitor: PF's 2 cm BaF₂ in the proposal (`slot1_feasibility/GAMMA_MONITOR.md`, hand estimates); a 3″×3″ NaI is
  better; neither separates 17.64 from 18.15 MeV, so the LiOH alarm is the γ₀ yield per µC.
- **Run L20** (same-arm pairs at 441 keV, `sim2arm/SAME_ARM.md`): ~2 × 10⁵ selected same-arm IPC per beam day on
  ~5 × 10⁶ pairs from γ conversions in the Cu hemisphere (×22, every angle), θ smeared ~19°. Proposal body + abstract
  reworded: the same-arm pairs measure the holder's conversions and scattering. Also: the 12 % opposite-arm acceptance is
  geometric; with the trigger (small plastics) 0.8 % of X17 pairs remain (§7). §8: same ratio at 1.10 MeV, singles rate
  unchanged, Al holder ~×5 fewer conversions (estimates).
- Site page audited tab by tab (headless Chrome render): stale beam-day/page-limit/gas/framing text fixed; Predictions
  tab rerun with L19 and per-beam-day rates (`sim2arm/predictions.py`, `TA_EPC_RUN=L19`); bug fixed (tasks done in
  plan.py showed as unticked and late).

**In progress / where it stopped:** nothing half-done. No jobs running (L20 clusters 4767948, 4768191 finished clean;
4767947 was held for memory and removed).

**Next steps:**
1. Pierfrancesco's comments on v1 (P6). Still to ask him: BaF₂ diameter/PMT, NaI size, a digitizer channel, current
   measurement on the closed target, CN line, 4 µA, D⁺ level, the hemisphere's measured wall thickness (R14).
2. Dylan: are P3 (INFN-AAI account + Risorse IT, needed to submit on Indico) and P4 (co-proponents) done? Update plan.py.
3. P7 circulate to co-proponents; P10 talk to the LNL ⁸Be group (two red markers left in the body).
4. R13: L19-size γ run in the Al ogive + Cu liner (~5,000 core-h, test cluster first, keep every arm track as L20).
5. Consider rewording the motivation's "acceptance must be large ... MX17 was designed for these requirements": the
   two-arm run has 0.8 % for X17 pairs; the sentence fits the four-arm set-up with large plastics.
6. T5: Geant4 model of the γ monitor once the crystal size is known.

**Gotchas / decisions:**
- A pair run keeps every event: one sub-run of 10⁵ pairs needs ~5 GB in the reduction (held at 3 GB). Use sub-runs of
  2 × 10⁴ (`submit_l20.sh ... 20000 5`).
- Sourcing `MX17_Full_Geant/scripts/setup_lxplus.sh` overwrites shell variables named BASE / CFG: use other names.
- The abstract page is full: the author list will push the table footnote to page 2 (`make` now prints the abstract's
  page count).
- An energy window does not apply to same-arm pairs: one arm holds only 3–12 MeV of a 16.6 MeV pair.

**Key files & commands:**
- `sim2arm/same_arm.py --dir $WORK_DATA/lnl_x17/l20` (tables on EOS `/eos/user/d/dneff/x17/l20/`); lxplus scripts
  `sim2arm/lxplus/{submit_l20.sh,run_job_2trk.sh,twotrack_reduce.py,merge_l20.py}`.
- `WORK_DATA=/media/ucla/work TA_EPC_RUN=L19 ~/PycharmProjects/nTof_x17/.venv/bin/python sim2arm/predictions.py`
- `python3 proposal/figsrc/make_figures.py && make -C proposal/latex`; `python3 site/build_page.py`, then in
  dylan-cern-site `python3 scripts/build.py && scripts/deploy-eos.sh`.

## Gas follow-up: premixes, drift HV history, plots against drift voltage — updated 2026-11-27 (dylan-MS-7C84)

**Resume:** `gas/GAS_STUDY.md` §10–13 done; next is the bench test M5 (drift to 1200 V in Ar/CH₄/CO₂ 93/5/2 and Ar/CO₂/iC₄H₁₀ 93/5/2).

**Done**
- §10 premixes: the CERN store's non-flammable hydrocarbon premixes are Ar/CO₂/iC₄H₁₀ 93/5/2 and Ar/CH₄/CO₂ 93/5/2;
  every other candidate is a custom order (SIAD / Sapio / Air Liquide quote **(ask)**).
- §11 + `gas/hv_history/HV_HISTORY.md`: every CAEN monitor log on EOS. A held 1200 V (bench 26 Jun 4.2 h; n_TOF 3 Jul
  1.9 h), C 1200 V at n_TOF, D leaky at 1200 V, A and B clean at 1000 V. At n_TOF the drift current spiked only in
  Ar/iC₄H₁₀ 95/5 (A 0.39/h, D 2.2/h; none in 88/10/2, 80/20, 90/10): less quencher → drift discharges.
- §13: the n_TOF −2.4 %/K is the water (chain pattern A:C:D = 1:3:3, ~5 %/K of the inflow), not gas density (+0.4 %/K).
- Plots against drift voltage, 400–1200 V, only non-flammable, no-F, ≥ 3 % quencher gases (Dylan 26 Nov):
  `gas/voltage_plots.py` (v, D_T, water spread 0.1–0.5 and 0.5–1 %), `gas/compare_gases.py` (hydrocarbon gases overlaid).
- New Magboltz tables: store premixes (98/2, P5, P10, Ar/CH₄/CO₂ 93/5/2, 86/10/4).

**Next**
1. §12 result: at 1000–1200 V the two store premixes bracket the choice (Ar/CH₄/CO₂ 93/5/2 steady, D_T ~350;
   Ar/CO₂/iC₄H₁₀ 93/5/2 more quencher, D_T ~240); at 0.5–1 % water nothing is steady. Regenerate the figures with
   `python3 gas/voltage_plots.py && python3 gas/compare_gases.py`.
2. Ethane T_ci 7.6 % is recalled; check ISO 10156 Table 2.
3. Bench test M5: drift scan to 1000–1200 V in each candidate gas; log the water and the temperature through a day.

**Gotchas**
- A wait loop `while pgrep -f run_local.sh` matches itself and never ends; use a PID instead.
- Per-table Magboltz logs go to `$WORK_DATA/lnl_x17/gas_logs` (`LOGDIR=` for `run_local.sh`), not the repo.

## Pierfrancesco's answers: the CN runs 24/24, all numbers in beam days — updated 2026-11-27 (dylan-MS-7C84)

**Resume:** everything now counts beam days (24 h at 80 % efficiency, 19.2 h of beam); next: answer PF's γ-energy and GLIMOS questions.

**Done:**
- PF's reply (CERN thread "LNL PAC Proposal Call Dec 10", 26 Nov) summarised in `correspondence/2026-11-26_mastinu_cn_answers.md`:
  24/24 incl. weekends; spot FWHM below 5 mm; 70 L liquid; γ monitor = a 2 cm BaF₂ or a NaI(Tl); D⁺ number to come;
  GLIMOS unknown to him; CN line and 4 µA not answered.
- Beam days (Dylan: 80 % operator efficiency as a safety factor): `planning/two_arm_estimates.py` OPER_EFF, BEAM_DAY_H,
  H441/H110/RUN_BEAM_DAYS (single source; the fits' days of 24 h are converted with `beam_days()`). Day plan unchanged:
  113 h = 5.9 beam days at 1.10 MeV opposite. Limits 2.75 / 3.5 / 4.6 × (was 4.3 / 5.5 / 7.2), Al 0.90 / 1.22 ×,
  244 beam days to 3σ; 441 keV beam day ~170 beam + 54 cosmic pairs (9 %); 1.10 MeV ~340 + 320 (8 %); X17 adds 13.
- Proposal: abstract (8 beam days, 2.7–4.6 ×, table footnote), body (one-sentence definition in "Use of the beam time",
  all counts, request "8 beam days (about 150 hours of beam)", γ-monitor todo). Body still exactly 4 pages.
- Figures: Fig. 2(b) per beam day; Fig. 3 (b)/(c) "1 beam day" / "5.9 beam days"; Fig. 4 in beam days with a LINEAR x
  axis in (a) (0–30), legend moved, arrows in (b) redrawn between rows (HANDOFF item 1 of the entry below).
- plan.py: questions (hours answered, liquid, γ monitor, D⁺, GLIMOS, spot), risk "fewer beam hours" lowered to low/med,
  risks and tasks re-numbered; page template in beam days (reach table, slider default 5.9, chart, banner).
- CN_BEAM.md top update with the old/new table; PLAN.md banner; README read-first; LIQUID_CELLS 70 L.
- x17_facility_search FACILITY.md + dashboard (EXTRA + LOG), site rebuilt and deployed (dylan-cern-site 9f33507).
- Fig. 2 (Dylan, later): the X17 region 125–160° as a light red band with dashed edges in BOTH panels (caption says so).
  An 'emitted, flat' grey area in (a) was tried and removed at Dylan's request. Site redeployed (82a06bc).

**Not touched:** dated study records (`sim2arm/TWO_ARM_STUDY.md`, `EPC_L19.md`, `LI_THICKNESS.md`) keep their days of 24 h.
Not pushed to Overleaf. The uncommitted gas files (`gas/voltage_plots.py`, `gas/figures/*_vs_Vdrift*`, `mixtures.py`) are
another session's and were left alone.

**Next steps:**
1. Reply to PF: γ energies (17.64 / 18.15 MeV and 478 keV) for the monitor choice; the GLIMOS is asked for on LNL's "Details for submission" page (not in the .tex template);
   still ask the line and 4 µA.
2. Dylan proof-reads the changed sentences (`git diff HEAD~1 -- proposal/latex/`), then Overleaf (re-clone, diff first).
3. With 4 µA the run would reach ~1.3 × (below MEG II): decide whether the proposal mentions it.

## Proposal reframed as a test and calibration run; e-mail to Pierfrancesco — updated 2026-11-26 (dylan-MS-7C84)

**Resume:** proposal is now a test/calibration run with Figs. 2 (acceptance) and 4 (road); next: fix Fig. 4, send PF e-mail.

**Goal (Dylan, 26 Nov):** the run cannot compete with MEG II, so the proposal presents it as a test and calibration
run. Its aim: the measured opening-angle distributions agree with Geant4, so that a four-arm physics run can be
proposed for late 2027 with confidence. A coherent, easy read rather than everything we have worked on.

**Done:**
- Abstract and body rewritten (`proposal/latex/abstract_content.tex`, `body_content.tex`; abstract 1 page, body 4):
  new title, "Aim of the run", n_TOF tracks as first evidence, measurements framed as tests of the simulation,
  "What counts as success". Dropped: Li-thickness detail, liquid-cell variants, Al-holder claims in the text, Table I
  (folded into "Use of the beam time"; the table is in commit 22e1f5f). Dylan's D+ sentence kept.
- New Fig. 2 (`proposal/figsrc/acceptance.py` → `sim2arm/out/acceptance_geom.csv`, `acceptance_ipc441.csv`;
  `fig_acceptance()` in make_figures.py): geometric acceptance vs opening angle, one lepton per arm (~12 % at
  125–160°, 21 % near 180°) and both in one arm (below 90°); 441 keV M1 IPC reaching the TPCs per 8 h: 7e5 same arm,
  1.6e4 opposite arms. GEOMETRY ONLY (straight leptons, no Cu scattering, no trigger). Needs the nTof_x17 venv
  (pandas, ipc_born via x17_facility_search/lnl/lnl_rates.py).
- New Fig. 4 "road to the physics run" (`fig_road()`): limit vs days and days to 3σ: this run 195 d, Al holder 21 d,
  four arms 12 d, large plastics ~1 d (estimate), with what this run tests. Old fig_reach kept in the script, not used.
- E-mail draft to Pierfrancesco in the CERN mailbox Drafts (hub draft id 2806, reply to the "LNL PAC Proposal Call
  Dec 10" thread); copy in `correspondence/2026-11-26_DRAFT_email_mastinu_questions.md`. Dylan is rewriting it.
  H2+ and 4 µA are in a "to confirm" section (PF already said both should be possible).

**In progress / where it stopped:** nothing half-done. Not on Overleaf, site page not redeployed (the page still has
the old framing).

**Next steps:**
1. Fig. 4 (Dylan): fix the arrow placement in panel (b); count days consistently as 8-hour days (46 h = 5.75 days,
   not 1.92); linear x axis in panel (a). [Done 26 Nov evening, in beam days of 19.2 h instead: see the entry above.] Re-check the 4-page fit after.
2. Dylan sends the e-mail. Points discussed for it: CN lines (7 lines; full current only on −15°, 0°, +15°; PF's
   Li targets run on 0°); the spot (LNL: 2–8 mm FWHM; our sims σ = 2 mm Gaussian; the Li disc is Ø 6–8 mm, so 13–32 %
   of a σ = 2 mm beam misses it); "Commission II" (probably an INFN CSN; ask which and the deadline).
3. When PF confirms H2+ and 4 µA: mark both answered in `planning/plan.py` QUESTIONS, decide whether the proposal asks
   up to 4 µA (2.0 × instead of 4.3 × in the 46 h), rebuild page and redeploy.
4. Same-arm pairs: a Geant4 selection with the holder and a single-arm trigger (red to-do in the text); check the DREAM
   live time (298 µs per event) with a single-arm trigger at 441 keV (218 Hz legs per arm).
5. R13 still open: Fig. 4's Al-holder steps rest on 2 simulated holder conversions; run it or mark them estimates.
6. Push to Overleaf (re-clone, diff first; Overleaf = commit 7320379 text before this rewrite), then site page.

**Gotchas / decisions:**
- Body is exactly 4 pages in draft mode; any added sentence needs a cut. Fig. heights: Fig. 1 4.25 cm, Fig. 2 1.6 in,
  Fig. 3 1.75 in, Fig. 4 1.8 in.
- `make_figures.py road` prints the days and the "beats MEG II / excludes ATOMKI" days (this run: 8.3 / 35.6 d of 24 h).

**Key files & commands:**
- `~/PycharmProjects/nTof_x17/.venv/bin/python proposal/figsrc/acceptance.py` (Fig. 2 inputs)
- `python3 proposal/figsrc/make_figures.py [event acc pred road photos]`, then `make -C proposal/latex && make -C proposal/latex zip`

## Micromegas gas study for LNL — updated 2026-11-26 (dylan-MS-7C84)

**Resume:** `gas/GAS_STUDY.md` is done; the choice waits on the bench test M5 and on how dry the gas can be kept.

**Done**
- Drift limit from the n_TOF run configs: A (det3) sparked at 800 V (run_51, 17 Jul), ran 550–600 V, then 700 V for all four
  in production (runs 77–162). Design ≤ 700 V on B (31.3 mm gap) = 224 V/cm; 800 V = 256 V/cm stretch.
- ISO 10156:2017 (Tci iC₄H₁₀ 3.4, CH₄ 8.7; K Ar 0.55, CO₂ 1.5, CF₄ 2): Ar/iso ≤ 1.9 % (98/2 flammable), NSW 93/5/2 just non-flammable, P10 flammable.
- Magboltz, 141 tables on the desktop (18 mixtures × water 0–1.5 %, 200 ppm O₂ point, 303 K check), HEED primaries.
  Result: water moves the v peak up; only Ar/iC₄H₁₀ 98.2/1.8 and Ar/CH₄ 96/4 peak inside the window at 0.1–0.5 % water
  (spread 7–8 % at ~175 V/cm), at the cost of D_T ~520–570 µm/√cm. 93/5/2 spreads 39 %. No gas is stable at 0.5–1 % water.
- plan.py: gas item, L2, LNL question, gas lines → critical, new task M5 (bench test), new risk (drift limit / water).

**Next**
1. M5: ask CEA whether the bench can run our premix; gain/spark + drift scans in 98.2/1.8 (or CH₄ 96/4) and 96.5/2/1.5.
2. Simulate the effect of D_T 250 vs 550 µm/√cm on the angle resolution (MX17 response sim).
3. Supplier quote for a certified 98.2/1.8 premix (below the 1.9 % limit) and Ar/CH₄ 96/4.

**Gotchas**
- `gas/magboltz/run_local.sh` needs nTof_x17 `garfield_sim/setup_garfield.sh`; it skips tables already in `gas/out/tables`.
- The operating field in `analyze.py` minimises the spread over a water band, with v ≥ 16.5 µm/ns (32 DREAM samples).

## Plan and proposal reworked for L19 and the Li film; loose threads — updated 2026-11-26 (dylan-MS-7C84)

**Resume:** proposal/plan/page reworked for L19 + Li film; next: decide R13 (Al-holder EPC run) before the 8 Dec freeze.

**Goal (Dylan, 26 Nov):** rework the plan and the affected parts of the proposal with what runs L19 (external
conversions ×100) and the Li-thickness study taught us, and list the other loose threads to study more carefully.

**Done:**
- Full L19 reach grid (`sim2arm/run_l19_full.sh`, `run_l19_all.sh`; tags `_pass4li11_l19`, `_pass4_l19`): horizontal,
  vertical, four arms, both veto levels, 11 and 20 µm. `planning/two_arm_estimates.py` reads it (`SIM_TAG`), so the page
  tables and Fig. 3 are on L19. Reference row reproduced (195 / 320 / 551 d).
- Checks (`sim2arm/run_l19_checks.sh`, `TA_COS_SCALE` knob added to `two_arm_nd.py`): cosmic rate × 2.5 → 230 d, 4.7 ×
  in the 46 h (beam background dominates the fit region, 825 vs 72 pairs/day); muon segments 3° instead of 15° → 184 d
  (closes the old Fig. 2 "which level" gotcha: it costs 6 %); 4 µA → 2.0 × (was 1.7 ×). `sim2arm/EPC_L19.md` §8.
- Proposal: 4.3 / 5.5 / 7.2 ×; ~200 d to 3σ; 441 keV day ~70 beam pairs (a third external conversions), rate to 14 %;
  1.10 MeV: ~140 beam pairs, EPC ~40 and signal-like, day 8 measures them; rates "for a film of 11 µm, known to ~50 %",
  thickness from the 1.10 MeV / 441 keV yield ratio; 6.9 / 3.6 × for a film 0.5 / 1.5 × as thick; Al holder "about a
  factor of 9"; Table I; abstract 4.3–7.2 ×. Fig. 2 from the L19 spectra (EPC drawn with its own shape), Fig. 3 legend
  headroom; both figures ~0.15 in shorter and several phrases tightened to keep the body at 4 pages.
- plan.py: R13, R14, T4 new; R9, R12, P5, the H₂⁺ / hours / hemisphere / liquid-cell risks and the 4 µA question updated.
  CN_BEAM.md §4 table on L19, PLAN.md banner, README; x17_facility_search FACILITY.md + dashboard (LOG line). Site deployed.

**Loose threads (Dylan asked):**
1. **R13, Al holder EPC** — the proposal's "factor of 9", "about 20 days", "1.4–1.9 ×" rest on 2 simulated conversions;
   L19 showed the Cu conversions are signal-like. An L19-size run of `ogAl300cu12r8m4` (~5,000 core-h, test cluster
   first, condor-campaign skill) before 8 Dec, or soften the Al claims.
2. **R14, Geant4 model of opposite-arm conversions** — now the largest beam component in the fit region (308/825 per
   day); they need a large-angle scatter in the 300 µm Cu. Day 8 checks the dome rate, not that tail; the 441 keV day
   checks it only with H₂⁺. Not needed for the proposal; before the run.
3. **T4, day-1 film check** — thresholds and the LaBr₃ efficiency at 478 keV and 17–18 MeV.
4. Small: R9 cosmic normalisation (now shown to cost ≤ 18 % in days); the LiOH conversion rate is unknown (T2's test).

**In progress / where it stopped:** nothing half-done. No jobs running (local or condor). Dylan has not yet read the
tightened proposal text: the phrases shortened to keep 4 pages are listed in the commit diff of cb517b3
(`git show cb517b3 -- proposal/latex/body_content.tex`), e.g. the Fig. 3 caption, "We estimate about a day …",
"(45 selected pairs)", "with a 25 times lower cosmic-ray trigger rate".

**Next steps:**
1. Dylan: proof-read body §II (2)–(3), §III (rates paragraph, Expected sensitivity) and Fig. 2/3 in Overleaf.
2. R13: Dylan to say yes/no. If yes: L19-style run of `ogAl300cu12r8m4` with the `condor-campaign` skill (test
   cluster, `sim2arm/lxplus/submit_l19.sh` as the template, ~5,000 core-h), then `TA_CFG=ogAl300cu12r8m4 TA_EPC_RUN=…`
   fits (see `run_r10.sh`) and `two_arm_estimates.py` (`AL_TAGS`). If no: soften the Al sentences (Target ¶ "factor of
   9", Expected sensitivity "about 20 days", "1.4 to 1.9 ×", abstract "1.4–1.9 ×").
3. Send PF the questions already in plan.py (film IBA mapping, film change time, LaBr₃, 4 µA → 2.0 ×, nights → 2.66 ×).
4. R14 and T4 before the run (not for the proposal).

**Gotchas:**
- Body page budget: exactly 4 pages in draft mode (red todos shown) with no slack; any added sentence needs a cut.
  Figures are now 1.85 in (Fig. 2) and 1.9 in (Fig. 3) tall in `make_figures.py`; Fig. 3(a) ylim goes to 30 to clear
  the legend.
- `make_figures.py` Fig. 2(a) still takes the vertical cosmic rows from `two_arm_spectra_pass4li11.csv` (the L19 spectra
  have no vertical pair); cosmics do not depend on the γ run.
- `two_arm_nd` with `-j 14` on the 'all' pair died silently once while the gas session ran 16 Magboltz jobs; `-j 6` worked.
- Overleaf clone for this session was `$CLAUDE_JOB_DIR/tmp/overleaf` (temporary): re-clone next time, diff first.
- `gas/` is another session's (untracked); not touched.

**Key files & commands:**
- `proposal/latex/body_content.tex`, `abstract_content.tex`; `make -C proposal/latex && make -C proposal/latex zip`
- `proposal/figsrc/make_figures.py` (Fig. 2 from `sim2arm/out/two_arm_spectra_pass4li11_l19.csv`, Fig. 3 from
  `planning/out/two_arm_reach.csv`)
- `planning/two_arm_estimates.py` (`SIM_TAG = "_pass4{film}_l19"`), `planning/plan.py` (R13, R14, T4)
- `sim2arm/EPC_L19.md` §8, `slot1_feasibility/LI_THICKNESS.md` §8, `slot1_feasibility/CN_BEAM.md` §4
- Refit: `sim2arm/run_l19_full.sh 12 && sim2arm/run_l19_all.sh 6` (~15 min), then `python3 planning/two_arm_estimates.py`,
  `python3 proposal/figsrc/make_figures.py`, `python3 site/build_page.py`, site `scripts/build.py && scripts/deploy-eos.sh`
- Overleaf: `git clone https://git.overleaf.com/6afdf0e8d237ac71ebb14b1f`; last push e7c1990 (= repo cb517b3 text)

## External conversions at ×100 (L19) and the Li film's ±50 % — updated 2026-11-26 (dylan-MS-7C84)

**Resume:** both studies are done and written up. Next: Dylan decides the proposal wording (suggestions in
`sim2arm/EPC_L19.md` §7, not applied because the proposal is also being edited on Overleaf and in another session), then
redraw Fig. 2 from `sim2arm/out/two_arm_spectra_pass4li11_l19.csv` and replace the limits.

**Goal (Dylan, 25 Nov):** a better simulation of the external conversions, which rested on 2 MC events; and the
implications of a Li film whose thickness and homogeneity are known only to ~50 %.

**Done:**
- **Run L19** (`sim2arm/EPC_L19.md`): 3.0e10 ⁸Be γ in the built hemisphere (×100 L18, analog), MX17_Full_Geant
  `lnl_twoarm` 07bea64 (records the γ's first interaction; `--gamma-kill-escape` exists but is not used). Cluster 4762099:
  6,000 jobs × 10 sub-runs of 5e5, all exit 0, no holds or retries, 97 % CPU, 2.3 GB peak, ~4,800 core-h. Per-job pair
  tables on EOS `lnl/L19/gam_8Be_dome300_asb/sel/`; merged `$WORK_DATA/x17_facility_search/sel_l19/` (`combine_l19.py`).
  - L19 agrees with L18 at every step. Selected EPC: 21/day at 1.10 MeV (L18 17), **74/day at 441 keV (L18 1.4)**;
    signal-like θ shape (peaks 140–160°). Fit (`TA_EPC_RUN=L19`, `run_l19.sh`): 195 d to 3σ (was 151), **46 h: 4.3 / 5.5 /
    7.2 × R(ATOMKI)** (was 3.8 / 5.0 / 7.0), 5 d: 2.66 ×. 87 % of the opposite pairs start in the Cu dome, 10 % the rim.
- **Li thickness** (`slot1_feasibility/LI_THICKNESS.md`, `sim2arm/li_thickness.py`): yields ∝ t; 46 h limit (with L19)
  6.9 / 4.3 / 3.55 × at 0.5 / 1 / 1.5 × 11 µm; unevenness at the right mean +3–18 % in days; unevenness + LiOH reaches
  441 keV (36 % of γ₀ from 17.64 at ±50 % spread and half converted; days ×2.3–4.5). In-situ thickness from the
  1.10 MeV / 441 keV γ₀ yield ratio (441 yield independent of t above ~4 µm) and 478 keV PIGE. Kept 10–12 µm nominal.
- plan.py (risk, 2 questions, T3, R12), PREDICTIONS.md and CN_BEAM.md banners, page headline, x17_facility_search
  FACILITY / README / dashboard; page and survey deployed.

**Next steps:**
1. Proposal: limits 3.8/5.0/7.0 → 4.3/5.5/7.2 ×; "about 35 ... large uncertainty" → "about 40"; Fig. 2 caption and
   redraw; the 441 keV day (~70 beam pairs in 8 h, a third EPC); one sentence on the film thickness (EPC_L19 §7).
2. `planning/two_arm_estimates.py` and the page tables still read pass 4 (L18 EPC). A full L19 pass (all pairs, all
   vetoes: `two_arm_nd.py reach` with `TA_EPC_RUN=L19`, then `summarize.py`) would make them consistent.
3. Questions to PF/LNL (in plan.py): IBA mapping of the films, film-change time, LaBr₃ for 17.64/18.15 and 478 keV.
4. The Al ogive's EPC was not rerun (R10 rests on 2 events); ~5,000 core-h if the Al holder becomes the plan.

**Gotchas:**
- `lnl_reduce.py` needs ~2 GB per 5e5 γ (it reads the whole ROOT file): keep sub-runs ≤ 5e5 per 3 GB core.
- `li_thickness.py` must pin BLAS threads before numpy (fixed); `TA_EPC_RUN=L19` gives `reach*_l19` outputs.
- L19's tables have no singles (`DROP_SG`); `two_arm_nd` combines only common keys and keeps L18 for singles.
- Test outputs of removed clusters remain on EOS: `lnl/L19t`, `L19t2` (partial), `L19t3` (12 jobs). Safe to delete.

## The run moves to June or July 2027 — updated 2026-11-25 (dylan-MS-7C84)

**Resume:** LNL slot 1: the call allocates 20 Feb – 30 Jul 2027, so the proposal asks for June or July 2027 and the plan was moved forward ~10 weeks.

**Done:**
- Confirmed: the call page says "from February 20th to July 30th, 2026" (typo for 2027); the call PDF gives no period.
  Pierfrancesco said the same in the 25 Nov call (`correspondence/2026-11-25_mastinu_call_period.md`).
- Proposal: beam-time request "in June or July 2027, since both arms will be tested together on cosmic rays by the end of May
  2027"; abstract table "CN, June or July 2027"; B's window repair "February and March 2027". Body still 4 pages. Pushed to Overleaf.
- `planning/plan.py`: go/no-go 14 May; full chain 17 May – 11 Jun; install 14 Jun – 2 Jul; beam ~5–14 Jul; the 30 Jul end of
  period as a hard milestone; task and hardware need-dates moved (bench hardware by 1 Apr); new risk "not ready by July"
  (fallback: the next period, autumn 2027). Page, PLAN.md §5, README, STRUCTURE.md; x17_facility_search FACILITY.md,
  lnl/README.md, dashboard. Site deployed.

- Proposal edits after Dylan's read (25 Nov): the fit sentence (θ, asymmetry, E_sum, a few % shape freedom) moved from
  measurement (3) to the start of "Expected sensitivity", as the method of the projected limits; the TPC resolution is
  "around 1° for cosmic-ray muons". Dylan's own Overleaf edits kept (D⁺ contamination sentence, 92 % efficiency).

**Next steps:**
1. Ask PF: June or July preferred for the CN; what happens if we slip past July.
2. The loans now need answers in Dec–Jan (B's window by March, DREAM from mid-Feb, PMTs/digitizers by end Feb).
3. Open, left as is (Dylan, 25 Nov): "Readiness and safety" is not asked for by the template (only the four request
   bullets are); it pre-answers the technical review. Option: fold chamber status into Apparatus and the neutron/γ/gas
   lines into the "Experimental setup" bullet.

**Gotchas / decisions:**
- Fig. 2(b, c) use level "MM 15° + TOF": cosmic muons are smeared by 15° like electrons (the FEASIBILITY_SIM §19 artefact),
  so the grey cosmic band is conservative; "MM 15° point, μ 3°" would cut it by 89 %. Not checked: which level the 3.8 ×
  limit uses.
- Dylan edits in Overleaf: always `git pull` the Overleaf clone and edit *that* copy, then copy back to the repo. Copying
  the repo file over Overleaf once erased his D⁺ edit (restored).
- dylan-cern-site's branch is `master`, not `main`.

## Budget and inventory: loans from n_TOF and CERN, the hardware at CEA — updated 2026-11-25 (dylan-MS-7C84)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).

**Goal:** a detailed slot-1 budget and the central hardware inventory: what we own, borrow or rent, how sure we are of each
loan, and what it costs if a loan falls through.

**Done:**
- Central inventory (`x17_facility_search/inventory/inventory.py` → `INVENTORY.md`): Micromegas A–E (E = det4) at CEA;
  4 good + 20 bad M1, 4 M4, 16 M2 cards; DAQ PC and DREAM core (TCM, network card, large NIM module) "held for MX17" at
  CEA; FEUs + cables back in CEA's common pool; n_TOF's LEMO cables (~60 × 16 ns, 60 × 5 ns, 20 × 2 ns, 20 × 1 ns, Dylan's
  estimate; ~150 connections in the n_TOF module map agree) and ~30 Ts; the Wiener PL512 (DREAM LV).
- `planning/plan.py`: `conf` per loan (`LOAN_CONF`): LEMO cables, Ts and adapters from n_TOF **very likely**; 2 N1081B, N93B,
  3–4 FIFOs, NIM bin, PL512 **hopefully** rented from the CERN pool and taken to LNL; walls, plastics, holder, DAQ PC agreed.
  Fallback (loan-tier) lines for each. Critical €10.6k → **€7.8k** (incl. a €1k CERN rental-fee guess); resistive splitters
  a low-tier upgrade (€0.8k); every loan fails +€62k.
- Page: Hardware tab shows the confidence; Budget tab has a new "Borrowed, rented or provided by others" table + tiles.
- `budget/items.py`: Lean rents the N1081Bs/FIFOs and borrows the LEMO set: €103k → €58.3k. All deployed.

**In progress / where it stopped:**
- Done 25 Nov: epool read with Claude in Chrome. Nothing is issued to Dylan now (14 rentals, all returned by 13 Aug). Catalogue fees
  in `x17_facility_search/inventory/CERN_EPOOL.md`; budget line updated (€1.6k, was a €1k guess). No Wiener PL512 in the pool;
  Dylan rented a Delta SM3545-D (35 V/45 A) 25 Mar–13 Aug on T299563: is that the DREAM LV? (ask)

**Next steps:**
1. (done 25 Nov) epool fees → inventory + BUDGET. LV = Delta SM3545-D (Dylan). Rental ~2 months, for the feasibility study only; the physics run (winter 2027) gets its own plan. Still to ask: may rented modules go to LNL?
2. Ask: CERN pool (off-site rental to LNL, fee), n_TOF (LEMO loan dates), CEA (is the large NIM module a NIM bin? 4 FEUs +
   32 cables from the pool). Count the n_TOF cables by length. Write down what the M2 and M4 cards are.
3. Rate the 9 loans still without a confidence (DREAM FEUs, PMTs, digitizers, VME, HV, Li films, line, stand, γ monitor).

**Gotchas / decisions:**
- Digitizer: the V1742 from LNL stays the choice (Dylan, 25 Nov: "definitely ideal"); the CERN-pool options
  (4 × DT5730SB etc., `x17_facility_search/inventory/CERN_EPOOL.md` §4) are kept in mind as the fallback.
- epool: the rentals list shows a fee of 0 for returned items; fees come from the catalogue. Reading the site's login
  token through JS was blocked (permission check); use the UI pages and read the table DOM instead.
- Adapters and Ts come from n_TOF (Dylan, 25 Nov), so no connector line is critical; T-splitting the walls as at n_TOF.
- `nTof_x17_DAQ/n1081b/n1081b_module_map.py` `_module1()` raises NameError (`sect`) when called alone (not fixed, other repo).
- Another session works in `sim2arm/` here: commit by path only.

**Key files & commands:**
- `planning/plan.py` (HARDWARE, LOAN_CONF, BUDGET, QUESTIONS); `site/template.html` (`loans()`, budget tab)
- `python3 site/build_page.py`, then in dylan-cern-site `python3 scripts/build.py && scripts/deploy-eos.sh`
- x17_facility_search: `python3 inventory/inventory.py`, `python3 budget/build_budget.py` (copy `budget/out/budget.html` to the site)

## The CN instead of AN2000, 8 working days — updated 2026-11-25 (dylan-MS-7C84)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).

**Goal:** AN2000 is probably not available and the allocation is 8 days. Rewrite the slot-1 PAC proposal (deadline
10 Dec) for the CN, at 1 µA and working hours only, with the 441 keV point asked for (H₂⁺) but not relied on.

**Done:**
- Proposal (`proposal/latex/`, Overleaf, page): "CN ACCELERATOR"; 8 working days, 8 h of beam each (assumed): day 1
  current scan + 1.10 MeV, day 2 H₂⁺ at 0.883 MV for 441 keV (asked as a question; "we expect some D⁺"; else 1.10 MeV),
  days 3–7 at 1.10 MeV, day 8 arms at 90°. 46 h at 1.10 MeV ≈ 1.9 days of beam ("day of beam" = 24 h, defined in §II).
- Numbers (scaled as 1/√hours from the pass-4 / R10 fits): limit 3.8 / 5.0 / 7.0 × R(ATOMKI) (liquid working / as at
  n_TOF / none), 1.4–1.9 × with the Al holder; ~130 beam + 130 cosmic pairs (rate to 12 %), X17 adds 5; 441 keV: 46 + 23
  pairs in 8 h (18 %); ~45 selected cosmic pairs per night.
- Fits at 2 and 4 µA (`sim2arm/run_cn.sh`; `two_arm_nd.py` reads `TA_IUA`; `sim2arm/out/two_arm_reach_cn*.csv`), 5 days of
  beam: hemisphere 2.35 / 1.58 / 1.08 ×, Al ogive 0.88 / 0.60 / 0.42 ×. For the 46 h: 4 µA gives 1.7 × (hemisphere).
- `slot1_feasibility/CN_BEAM.md` (the analysis: machines, H₂⁺, current, hours, the 8-day table); plan.py questions and
  risks; `two_arm_estimates.py` BEAM_PLAN; README, PLAN.md banner, page; x17_facility_search FACILITY.md, lnl/README.md,
  dashboard. Page and survey deployed.

**Next steps:**
1. Pierfrancesco: night running (24 h days → 2.35 ×), >1 µA (4 µA → 1.7 ×), H₂⁺ on the CN (and D⁺ level, may have no
   answer), which line (full current only on −15°/0°/+15°), hours per working day.
2. Update the proposal with the answers; with 24 h days restore the 5-days-of-beam numbers (set `H110`, `H441` in
   `proposal/figsrc/make_figures.py`).

**Gotchas / decisions:**
- Day 8 (arms at 90°) kept rather than more 1.10 MeV (3.8 → 3.5 ×): external conversions rest on 2 MC events (±70 %).
- Rejected for 441 keV: a thick Li foil at 0.80 MeV (adds 10–20 % E1 direct capture, where ATOMKI 2022 claims X17).
- To fit 4 pages: figures at 92 % width, "15 % lower with bench efficiency" only in the Table I caption, "(1.1 W)" and
  the [line, spot, floor] todo removed (still in plan.py).
- `two_arm_estimates.DAYS_ON_RES` stays 5 (csv columns `*_5d`); the page notes the reach tables are for 5 days of beam.
- Overleaf: clone `https://git.overleaf.com/6afdf0e8d237ac71ebb14b1f`, diff against `proposal/latex/` before editing.

**Key files & commands:**
- `slot1_feasibility/CN_BEAM.md`, `proposal/latex/{abstract,body}_content.tex` (`make` prints the page count)
- `python3 proposal/figsrc/make_figures.py`; `python3 planning/plan.py`; `python3 site/build_page.py`, then in
  dylan-cern-site `python3 scripts/build.py && scripts/deploy-eos.sh`

## Proposal audited against the LNL call and rebuilt around figures — updated 2026-11-25 (dylan-MS-7C84)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).
and on the page. Next: Dylan's read, then the open items below to Pierfrancesco (P6).

**Goal (Dylan, 25 Nov):** audit the beam-use proposal against what LNL asks, clean up the presentation, make it
figure-heavy, get it close to ready.

**What the audit found (rules: `proposal/STRUCTURE.md` §1–2, re-read from the LNL pages on 25 Nov)**
- The template wants three sections (Scientific Motivation / Proposed Experiment / Rate Estimates and Beam Time Request),
  the request as beam / target / set-up / days, figure captions below and table captions above. The old draft had five
  sections, captions beside the figures and under the tables. Fixed.
- Body length: the template says 4 pages, the LNL submission page "strictly" 5. Kept to 4.
- The call's allocation period is 20 Feb – 30 Jul 2027 (the page prints 2026); we ask for the second half of 2027.
- AN2000: "up to 1000 nA on all beamlines except 0°", but "150 nA at small radius". Every rate assumes 1 µA.
- The abstract page still needs the GLIMOS, the author list and Dylan's affiliation (red markers).

**Done**
- **Figures** (`proposal/figsrc/make_figures.py`, drawn at print size from `sim2arm/out/` and `planning/out/`):
  Fig. 1 = photo of MX17 at n_TOF + the run-145 tracks of arms A and C (`make_ntof_fans.py`, real data, 15,930 tracks) +
  a Geant4 event of the two-arm set-up with the target holder (from `events3d.json`: X17 event 1238, muon 6819);
  Fig. 2 = Geant4 predictions (cosmic rays before/after the vetoes, the 441 keV day, the five 1.10 MeV days);
  Fig. 3 = expected limit against days + days to 3σ from this run to the full experiment. One table (days + rates).
- **Text** rewritten in Dylan's style around the figures; references checked on arXiv/INSPIRE (MEG II now EPJC 85, 763;
  PADME JHEP 11 (2025) 007; Hanoi Universe 10, 168; n_TOF set-up NIM A 1072, 170087). The reference list is run-in
  (`\cite` is redefined in `macros.tex` to print the number of `\label{ref:key}`), which saves three lines.
- **Two independent reviews** (a referee read and a number audit against the tables) and their fixes:
  - the 1.10 MeV days are now justified by what they measure (the pair rate in the signal region to 8 %, the E1 and
    external-conversion backgrounds that the 441 keV day does not test), not by the limit; the text says the run does
    not improve on MEG II;
  - **the pair rates and the reach assume fully efficient chambers** (only the track fractions carry ε = 0.92): with
    ε² the pairs are 15 % lower (2.35 → ~2.55 × R(ATOMKI), an arithmetic scaling). Said in the Table I caption and text;
  - "loses about 1 MeV" is the pair's energy sum, not each lepton; the opening angle is smeared by 24° (σ68,
    SHAPES_GEANT.md); 15 % (not 14 %) of X17 pairs in the E_sum window; the leg coincidence is 20 ns (the PAIR window
    50 ns); the resonance is at 1.03 MeV; day 8 at 11 µm gives ~1,500 conversions per day, not "several thousand";
  - the cosmic rate is 25× lower at trigger level (12× after selection); absolute cosmic rates carry the factor 2.5 of
    PREDICTIONS §5; the external conversions in the window rest on 2 MC events (87 in 5 d, ±70 %);
  - the light-holder numbers are labelled as scaling estimates everywhere. **The audit thinks they may be optimistic
    by ~×1.8** (the §19.3 base used σ_t 0.3 ns and the L4 cosmics; a like-for-like scaling gives ~19 d, 0.83 ×).
- **The 478 keV line of ⁷Li(p,p′γ)**, which the simulation does not have (`slot1_feasibility/GAMMA_478_ESTIMATE.md`, a
  literature estimate): ~10⁷ γ/s at 1.10 MeV and 1 µA (±30 %, Taskaev 2021 / Mateus 2002), none at 441 keV (threshold
  0.546 MeV); it cannot make a leg; a few kHz of singles per Micromegas, ~20 kHz above 100 keV per scintillator layer,
  ~0.8 µSv/h at 1 m. One sentence in the proposal. The same note: fluorine in the lithium is the contaminant to ask
  about (¹⁹F(p,αγ): 10⁻³ F per Li would add 20 % of the 17–18 MeV γ yield).
- plan.py: P5 active, R8 done, three new questions (beam spot at 1 µA, the allocation period, 4 or 5 pages).

- **R10 done (25 Nov, `sim2arm/R10_AL_OGIVE.md`): the lighter holder (Al ogive + Cu liner) simulated in two arms** from
  its own tables (L12 + the ×30 L13, fetched from EOS): 21.1 d to 3σ and **0.88 × R(ATOMKI)** in 5 d with the liquid
  working, 1.19 × as at n_TOF, 1.70 × without (11 µm, horizontal). The old scaling (10.4 d, 0.62 ×) was optimistic.
  Four arms, same fit: 11.6 / 22.6 d (not the 4.5 / 8.5 d of §19.3, made on thin tables). `two_arm_estimates.py` now
  reads these rows (`AL_TAGS`); proposal text, abstract and Fig. 3 use them ("0.9 to 1.2 ×", "about 20 days",
  "about 12 days with four arms", "about a day with large plastics", the last one still a scaling).
- **R10 propagated (25 Nov, later session):** the 0.6–0.8 × estimate is replaced by the simulated 0.88–1.19 × in
  `site/template.html`, `plan.py` (R10 done, risk text, T1), `slot1_feasibility/PLAN.md` (§1 and the §4 table, rebuilt
  from `planning/out/two_arm_reach.csv`), `sim2arm/TWO_ARM_STUDY.md` (§0, §7, §9), and x17_facility_search
  `lnl/FACILITY.md`, `lnl/README.md` (new read-first block) and `survey/dashboard.py` (EXTRA + LOG). Page and survey
  rebuilt and deployed. Overleaf checked: identical to `proposal/latex/`.
- The site repo's branch is `master` (origin also has a stale `main`): push `master`.

**Open items for Dylan / Pierfrancesco (red in the PDF)**
1. GLIMOS, authors and affiliations; one sentence after talking to the LNL ⁸Be group.
2. Is a beam day 24 h on AN2000 in self-service? All "per day" numbers assume 24 h.
3. 1 µA on a ~5 mm spot on a line that is not 0°?
4. The γ monitor (LaBr₃ or NaI) for the normalisation; installation time in the hall (~2 weeks assumed).
5. Whether a lighter holder can exist for this run; the flammable-gas rules; the liquid's type and flash point.
6. Second half of 2027 against the 20 Feb – 30 Jul allocation period.
7. Fig. 1b shows n_TOF data (already in the MPGD26 proceedings): check that the collaboration is fine with it here.

**Gotchas**
- The body is exactly 4 pages with about three lines of slack. `make` prints the page count.
- revtex4 floats: `[b]` goes on the current page if it fits, `[t]` to the top of the next page.
- `figures/limit_vs_days.*` is no longer used by the proposal (the page still shows it).
- `make_ntof_fans.py` needs the nTof_x17 venv and the run-145 files; its paths are repointed in the script
  (`/media/dylan/data/x17/sept26_prelim/…`).

## Proposal rewritten in Dylan's style, beam request table — updated 2026-11-24 (dylan-MS-7C84)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).
2026-11-24 through Overleaf's git: `git clone https://git.overleaf.com/6afdf0e8d237ac71ebb14b1f`). Next: S8 (questions to
PF), R8 (Fig. 1 render).

- Overleaf had two edits by Dylan (19 Nov): spokesperson = P. Mastinu (body; now also the abstract) and a todo asking for the
  beam request as a template table (done). Before editing here, clone Overleaf and diff it against the repo first.
- `figures/limit_vs_days.pdf` on Overleaf is now an uploaded file, no longer linked from the site.

- Abstract and body prose rewritten per `nTof_x17/papers/WRITING_STYLE.md` (one claim per sentence, terms defined, R_ATOMKI
  defined once, MEG II quoted as 2.07 × R_ATOMKI). Numbers: Cu hemisphere pass 4 (TWO_ARM_STUDY §0, PREDICTIONS.md).
- Changed claims: §1's four-arm light-holder reach was "one to two weeks / about a day" (that was the Cu ogive); now
  "about 5 to 9 days as built, less than a day with large plastics" (Al ogive + Cu liner, FEASIBILITY_SIM §19.3, at the
  old σ_t 0.3 ns). Abstract (iv) now quotes 2.35 × and 0.6–0.8 × (estimate). Table II caption said "three energies": two.
- Beam request table at the bottom of the abstract page, template style (|c| columns, hlines): p, 0.441 MeV 1 day /
  1.10 MeV 7 days, ≤ 1 µA, continuous, metallic Li 10–12 µm on Cu 300 µm (backing = the hemisphere: confirm with PF).
- To fit 4 pages: Fig. 1 and Fig. 2 captions beside the figures, tables and references in \footnotesize, a −0.6 cm before
  the references.

## R11: Geant4 of the liquid cell right behind the SiPM wall — updated 2026-11-21 23:50 (dylan-MS-7C84)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).
S8 (questions to PF), R5 (Overleaf), R8 (Fig. 1).

- R11 (830 jobs) + R11b (900 jobs, ×3–4 beam MC; clusters 4712563–4712567), all clean (001 = 005, exit 0).
- Horizontal, 11 µm, LNL calibrated: direct 284 d (raw 266) against 189 d for pass 4; transplant 47 d is not valid here
  (86 % of the arm energy in the liquid, the transplant keeps the baseline's energy shapes). R11-only: 197 / 43 d, so the
  thin MC was optimistic. Acceptance ×2.5 (toy ×4.2), cosmics ×3.5, γ₁ ×7 in the signal region.
- Outputs `sim2arm/out/summary_reach_r11li11.csv`, `_r11.csv`; R11-only `*_r11*only.csv`; diagnostics `sim2arm/r11_diag.py`.
- The fit cache `sim2arm/out/parts/<what><tag>/` is keyed by the task, not the tables: clear it when the tables change.
- EPC uses the configuration's own gam_8Be (`tp_epc='own'`); L3 is only the baseline's.
- Not simulated: a higher liquid leg threshold, a cosmic veto. Tables on `$WORK_DATA/x17_facility_search/sel_r11/`
  (chunks on EOS `lnl/target/sel_r11/`).

## Liquid cells in the baseline, predictions table in the proposal — updated 2026-11-20 (dylan-MS-7C84)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).

- **PF's e-mail of 20 Nov** (`correspondence/2026-11-20_mastinu_target_liquid.md`): the Cu hemisphere works ("at least for
  the forward angles"), an engineering thesis on the holder is requested; the liquid exists, the cans must be remade,
  PMTs are short; "4 cm in parallel or 2 cm in series" to discuss.
- **Decided (Dylan):** the proposal assumes two 45 × 45 × 2 cm liquid cells in new cans = the simulated "liquid working"
  row (2.35 × R(ATOMKI) in 5 d). Proposal: abstract, Fig. 1 label/caption, Arms paragraph, §3 item 4, §5 (wide liquid
  as the alternative to big plastics), target paragraph (holder study at LNL). Body still 4 pages.
- **New Table I in §3:** Geant4 predictions (PREDICTIONS.md §2–4) with what each checks. The 3D Fig. 1 of R8 is not done
  (needs the PNG saved from the Predictions tab in a browser).
- **`slot1_feasibility/LIQUID_CELLS.md`:** thickness (PF's options), and a volume budget for wider cells within ~60 L
  (2 arms: 70 × 70 × 5 or 80 × 80 × 4 cm; 4 arms: ~60 × 60 × 3 cm) against the §9 acceptance toy. **All estimates.**
- plan.py: S5 done; S6 (thickness Geant4 scan), S7 (oversized-cell Geant4, replace big plastics?), S8 (questions to PF),
  S9 (remake cans); hardware `ls` → make, budget line "New cans" €1.5k (**a guess**); risk; questions; T1 note. Page:
  reach headline and default stack now "liquid working"; set-up view shows the liquid cell by default.
- x17_facility_search: FACILITY.md, inventory `ls`, dashboard LOG (survey redeployed).
- Overleaf is still behind `proposal/latex/` (R5).

## Two-arm study on the built Cu hemisphere + Predictions tab — updated 2026-11-20 (dylan-MS-7C84)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).

**Goal:** a slot-1 two-arm reach and a set of Geant4 predictions for every observable of the run, with the target holder
that actually exists, for the LNL PAC proposal (deadline 10 Dec) and the page.

**Done:**
- **Predictions tab** (page `#predict`, `sim2arm/PREDICTIONS.md`): cosmic nights (trigger, 2/1/0-track fractions × ε 0.92,
  θ, Δt, pointing, zenith), beam singles, 441 keV and 1.10 MeV spectra; a three.js view of real Geant4 events (run L17d,
  `--trajdump`, μ added in MX17_Full_Geant `lnl_twoarm` 10229eb) with a save-PNG button. Code: `sim2arm/predictions.py`,
  `sim2arm/events3d.py`, `site/predict_pane.html`, `site/predict.js`, `site/predict3d.js` (inlined by `site/build_page.py`).
- **The target was wrong:** the 19 Nov study (passes 1–3) used the Cu **ogive** of the 27 Oct sketch (`ogCu200`), labelled
  "Cu hemisphere". Redone with the built hemisphere (`dome300`: R 11 mm, 300 µm, rim, grey flange; Dylan caught it):
  - **Run L18** (`sim2arm/lxplus/submit_l18.sh`, `run_job.sh`, eosio staging): ×30 as-built MC, 780 jobs, all clean. Merged
    `/eos/.../lnl/target/sel_l18/` (chunks) → `$WORK_DATA/x17_facility_search/sel_l18/` (`sim2arm/combine_l18.py`).
  - Pass `_pass4` (`TA_CFG=dome300`, default now): 11 µm, horizontal, pointing + 0.6 ns TOF: **151 / 263 / 511 d** to 3σ
    (liquid working / as at n_TOF / none) → R90(5 d) **2.35 / 3.10 / 4.32 × R(ATOMKI)**; MEG II 2.07 ×. Ogive: 25 / 44 / 94 d.
    Al ogive + Cu liner (scaled from the ogive pass 3, estimate): 0.62 / 0.81 / 1.46 ×.
  - Rewritten: TWO_ARM_STUDY §0, section7_plan.md, PREDICTIONS.md, slot1_feasibility/PLAN.md, proposal abstract + body,
    plan.py (T1, R6 done, R7–R10, risk), page, slide note (republished), x17_facility_search FACILITY/README/dashboard.
- n_TOF beam-off cosmic factor 2.5 = the wft track gate (57 % of clean A–C muons fail it), not the chambers (PREDICTIONS §5).

**In progress / where it stopped:** nothing running. Overleaf is behind `proposal/latex/` (edited here).

**Next steps:**
1. T1: ask Pierfrancesco whether a lighter Al end piece (Al ogive + Cu liner, or the flat 45° Al cap) can be made for slot 1.
2. R10: two-arm Geant4 of that end piece, as L18 (`submit_l18.sh` with its geometry string; add a `CFG` in `two_arm_nd`).
3. R8: proposal Fig. 1 = the 3D render (Predictions tab → target/3D view → save PNG); a short predictions table in §3.
4. R5: upload `proposal/latex/` to Overleaf.
5. R9: n_TOF A–C wall coincidences 0.84 Hz vs 0.34 Hz predicted (nTof_x17 `ntof_cosmics/ac_cosmic_rate.py`).
6. Carried over from pass 3: x17_facility_search four-arm LNL tables and ILL/trigger_scint/sipm_wall outputs are still at the
   old σ_t; the four-arm fit sums pairs (fit per pair before quoting); R4 (σ_t with the LNL digitisers).

**Gotchas / decisions:**
- CERN condor sets RequestCpus from RequestMemory at submit (6 GB → 2 CPUs); editing memory later does not change it. These
  jobs peak < 1 GB and run 0.3–0.7 h: ask 4 GB, `longlunch`. With a poor user priority, 6-GB `workday` jobs sat idle 2 h.
- E_sum window scan for the hemisphere (`sim2arm/esum_scan.py`): ±10 %, reference windows kept.
- §4.2, §5 (L16 rotated arms), geom_syst, struct_scan, tof_scan are still the ogive's (ratios carry over).
- The L15 cosmics were simulated with the ogive in place (irrelevant for muons crossing the arms).
- `pred_cosmic_scan.py` (trigger-level rescan) runs interactively on lxplus in ~5 min; outputs `/eos/user/d/dneff/x17/lnl_pred/`.
- `events3d.py` clips tracks on a 70 cm sphere along the segment (else the muons vanish); target outline from the step points.

**Key files & commands:**
- `WORK_DATA=/media/ucla/work bash sim2arm/run_pass.sh _pass4 6 && bash sim2arm/after_pass.sh _pass4` — the reach (~3 h)
- `WORK_DATA=/media/ucla/work ~/PycharmProjects/nTof_x17/.venv/bin/python sim2arm/predictions.py` (then `events3d.py`)
- `python3 site/build_page.py`, then in dylan-cern-site `python3 scripts/build.py && scripts/deploy-eos.sh`

## Two-arm Geant4 study (R1) and the 8-day plan — updated 2026-11-19 (dylan-Yoga, overnight)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).
next: upload the new `proposal/latex/body_content.tex` to Overleaf (R5), then P1 with the new numbers.

**Goal (Dylan, 18 Nov night):** careful analysis and simulation of a bare-bones two-Micromegas LNL run (~8 days): can we see
something, should we go for a measurement, which geometry (vertical, horizontal, perpendicular), and a hedged run plan that
prepares the physics run and gives results for funding proposals. Liquid cells evaluated both ways; arms may be moved.

**Done**
- `sim2arm/two_arm_nd.py`: the FEASIBILITY_SIM §19 reference fit (shapes_nd) with every table cut to one arm pair; Cu
  hemisphere, L11 + L13 (incl. the L13 E1 18.15 table, never merged before: reduced + merged tonight, on EOS now).
  Grid: 4 pairs × 3 liquid states × 4 vetoes × 2 estimators × 2 films (20 µm simulated, 11 µm yields) + spectra.
- **Run L15** (1630 condor jobs, 10.0 live days): new `--cosmic-disk` generator (muons start on a disk normal to the track).
  **L4 had missed every muon steeper than ~45°**: horizontal pair 110 → 6,254 coincidences/day; vertical unchanged (162k).
- **Run L16**: new `--arms`/`--arm-phi` (rotated arms): Δφ 160° ×1.1, 140° ×2–2.5 in days. Keep the arms opposite.
- MX17_Full_Geant branch `lnl_twoarm` (3 commits, pushed; worktree `/afs/.../x17_lnl/MX17_Full_Geant_twoarm`, binary
  `bin/mx17_full_sim_twoarm_be1c1bb`). Fixed on the way: rotated placements need the frame rotation P0·Rφ⁻¹.
- Results (11 µm, horizontal, 5 d): R90 = 0.93 / 1.19 / 1.78 × R(ATOMKI) (liquid working / as at n_TOF / none); Z = 1.4 /
  1.1 / 0.7σ. Two arms = ×2.2 the four-arm days; 11 µm = ×1.3 against 20 µm. Horizontal = vertical with 0.3 ns TOF; with
  pointing only the horizontal pair holds (23 d) and the vertical drops (34 d). 1 ns TOF barely helps.
- Plan (`sim2arm/TWO_ARM_STUDY.md` §7): vertical cosmic nights before the beam (σ_t, μ segments, gains, the MEG II 140° peak),
  roll to horizontal; day 1 current scan; day 2 441 keV (~600 pairs/day above 90°); days 3–7 X17; day 8 ½ day adjacent.
- Propagated: `planning/two_arm_estimates.py` (simulation, films, geometry, veto), `figures.py`, `plan.py` (R1 done, R5, R6,
  γ monitor, stand roll, risks, questions), page reach tab (film/geometry/veto selectors) and texts, proposal body text +
  beam table + figure (`make` OK, body 4 pages), `slot1_feasibility/PLAN.md` §0, §2–4. Page + note deployed (site 28d9c61).

**Gotchas**
- `planning/two_arm_estimates.py` reads `sim2arm/out/summary_reach_pass2*.csv` (`SIM_TAG`); rerun `sim2arm/run_pass.sh`
  (~2.5 h on the laptop, 4 workers: more get OOM-killed and `multiprocessing.Pool` then hangs) and `build_study_md.py`.
- The fits used L15 chunks 0–3 (2.45 live days); the tables in §4 use all 10. Cosmic tables: `$WORK_DATA/x17_facility_search/sel_l15/`.
- lxplus scripts (L15/L16 submit, run, merge) live in `/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/l15/`; copies in `sim2arm/lxplus/` (all synced 19 Nov). Laptop `WORK_DATA` is unset: the scripts default to `/media/dylan/data/work`.
- Overleaf is NOT updated (needs the browser): upload `body_content.tex`, Refresh the linked `limit_vs_days.pdf`.
- The laptop's dylan-cern-site checkout is 42 commits behind and has another session's uncommitted files; I built and
  deployed from a clean worktree at origin/master instead and left that checkout alone.
- revtex4 and enumitem were missing on the laptop: unpacked from the Ubuntu debs into `~/texmf/tex/latex/`.

**Next steps**
1. R5: Overleaf upload; send Pierfrancesco the outline with these numbers (P1); the question on a rolling stand and a γ monitor.
2. S5: decide the liquid cells (the biggest lever). R4: σ_t on the cosmic bench.
3. R6: more as-built Cu-hemisphere MC (EPC, IPC at large angle) before the PAC talk.

## LNL page + proposal: Overleaf, budget, Cu hemisphere, Hardware tab, inventory — updated 2026-11-19 (dylan-MS-7C84)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).

**Goal:** get the PAC proposal (due 10 Dec 2026) and the planning page into shape for Pierfrancesco and the co-proponents.

**Done (19 Nov)**
- **Overleaf** shows the full draft: main document `main.tex` (abstract + body, 5 pages). Text in `proposal/latex/abstract_content.tex`
  and `body_content.tex`; `abstract.tex`/`body.tex` build the two Indico PDFs; `preamble.tex`. Before, only `abstract.tex`
  compiled there. The page links Overleaf's edit link (anyone with it can edit; it is public in the repos, Dylan's choice).
- **Budget** (Dylan): new drift windows A+B → low-budget tier (€1.25k); B's drift-window repair stays critical (€0.3k).
  Critical €9.1k, low +€4.4k, high +€8k, +€42.9k if loans fail.
- **Overview**: one-line lead + Overleaf/PDF buttons on top; details and the Indico call in a box at the bottom.
- **Target** (Dylan): the Cu hemisphere is built, so it is the baseline ("Cu ogive" of FEASIBILITY_SIM §19.3). Reach now 1.81 ×
  R(ATOMKI) in 5 d, 0.90 × with liquid cells; proposal says (0.9–1.8) ×. Default target in the Beam & reach tab.
- **Risk** "B not repaired" → low (likely just an electrical connection).
- **Hardware tab**: `plan.py` HARDWARE = 31 items (lender `org`/`src`, contact, state, need-by, diagram `place`, `tasks`, budget
  line `b` → cash/tier via `hardware_rows()`, which asserts every BUDGET line belongs to one item). Search, group, filter, sort,
  totals; detail panel with tasks, inventory entries and a schematic with the item highlighted.
- **Central inventory** started in `x17_facility_search/inventory/` (21 assets: owner, location, condition, availability);
  HARDWARE items point at it with `inv=[ids]`. DAQ PC is CEA's (borrow); the network switch is Dylan's.

**Next steps**
1. P1: send Pierfrancesco the outline, the two-arm numbers and the questions (spokesperson, GLIMOS, machine, holder fit, authors).
2. P3: INFN-AAI account; R1: two-arm re-reduction of L10–L13 on lxplus, then `two_arm_estimates.py` + figure.
3. Fill the (ask) lenders/locations: `plan.py` HARDWARE (my first fill, mostly "to ask") and `x17_facility_search/inventory/inventory.py`.
4. Draft v1 by 27 Nov.

**Gotchas**
- revtex4 + Overleaf's newer TeX Live: `p{}`/`@{}` tabular columns give "Extra \or"; tables use `l` columns + `\daycell`.
- Overleaf's `figures/limit_vs_days.pdf` is a *linked file* from `https://dylan-neff.web.cern.ch/facilities/lnl/limit_vs_days.pdf`:
  after `planning/figures.py`, copy the PDF to the site's `facilities/lnl/`, deploy, then Refresh it in Overleaf. Text files were
  pushed with Overleaf's own upload endpoint from the page (JS fetch, root folder id 6afdf0e9d237ac71ebb14b7d); check Overleaf
  history for edits there first. Overleaf and the repo were identical on 19 Nov evening.
- The site repo's branch is `master`, not `main`.

**Key files & commands**
- `planning/plan.py` → `python3 site/build_page.py`; then in `~/PycharmProjects/dylan-cern-site`: `python3 scripts/build.py && scripts/deploy-eos.sh`.
- `proposal/latex/`: `make`, `make zip`. `site/template.html`: the page (Hardware tab: PLACES, hwTable2, hwDetail).

## LNL proposal page: template, Overleaf, budget tiers — updated 2026-11-18 (dylan-MS-7C84)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).
Overleaf; budget split into tiers. Next steps unchanged (P1, P3, R1).

**Done**
- Templates from Indico 50487 (Chrome, the bot check passes in a real browser) → `proposal/lnl_template/`. Draft moved into them:
  `proposal/latex/abstract.tex` (1 page), `body.tex` (3¼ of **4** pages: the template's limit, stricter than the web page's 5),
  `macros.tex`. `make` → abstract.pdf, body.pdf, proposal.pdf. Old `main.tex` removed (in git history).
- Overleaf project <https://www.overleaf.com/project/6afdf0e8d237ac71ebb14b1f> (from the zip; compiles). Switch Menu → Main
  document between abstract.tex and body.tex. Not shared yet: Pierfrancesco needs an invite.
- Budget tiers (Dylan): critical €10.4k (B fix + windows, gas supply, splitters/LEMO/adapters, shipping); low-budget upgrade
  +€3.2k (low-permeation lines, sensors, switched PDU); high-budget upgrade +€8k (4 CERN M1 cards for B; B runs its Italian M1s
  for the test). Not for the proposal, for planning.
- Overview rewritten for a first-time reader: a start-here block plus Indico, the call PDF and the beam sheet; countdown, a request at a
  glance, stepper, next up, decisions; closes with Overleaf + PDF. The "what the run proves" cards moved to the Proposal tab.

**Gotchas**
- revtex4 is not in the desktop's TeX Live; it was extracted from Ubuntu's texlive-publishers into `~/texmf/tex/latex/`.
- Overleaf and `proposal/latex/` can now drift. Decide which is the master before editing in both.

## LNL PAC feasibility proposal — updated 2026-11-18 (dylan-MS-7C84)

**Resume:** LNL slot-1 budget/inventory; epool read (25 Nov): pool rental 285 CHF/month × ~2 months → €0.6k; scintillator DAQ options in the pool (CERN_EPOOL.md §4); critical €7.4k. Next: ask the pool about LNL; choose the digitizer (LNL V1742 or 4 × DT5730SB).
INFN-AAI account (P3), run the two-arm re-reduction (R1).

**Goal (Dylan, 18 Nov):** after Pierfrancesco's reply, start a real proposal (X17 feasibility study, the most easily available
set-up), research how LNL proposals are structured, a draft for Overleaf, organise the repo for two beam slots, concrete plans and
timelines, and a cern-site page to organise the first beam time.

**Done**
- Read the thread (CERN mailbox); summary `correspondence/2026-11-18_mastinu_pac.md`.
- LNL rules researched (`proposal/STRUCTURE.md`): abstract ≤ 1 page with title, accelerator, set-up, spokesperson, GLIMOS,
  authors; body ≤ 5 pages 12 pt incl. figures/refs; motivation, technical details + precision, beam days from count rates;
  Beam Time Request + Targets Request Form online; INFN-AAI account; technical review ~7 d before the PAC; 12 + 8 min talk.
- Draft `proposal/latex/main.tex` (abstract + 4 body pages, compiles), zip for Overleaf.
- `planning/plan.py` (34 tasks, 23 phases, hardware, budget, risks, questions), `two_arm_estimates.py`, `figures.py`.
- `slot1_feasibility/PLAN.md`, `slot2_physics/PLAN.md`.
- Page `facilities/lnl-feasibility.html` (9 tabs: overview + countdown, Gantt + deadline calendar, set-up view along the beam,
  beam days + reach calculator, tasks, proposal, budget, risks + questions, slot 2).

**Findings**
- Two opposite arms, 5 d at 1.10 MeV: expected 90 % limit 1.5–1.8 × R(ATOMKI) (walls + plastics), 0.8–0.9 × with two liquid
  cells. ×2 scaling of FEASIBILITY_SIM §19.3, not simulated.
- AN2000 rather than CN (441 keV calibration needs < 0.8 MV).
- A horizontal arm pair suppresses two-arm cosmics by geometry; a vertical pair is the hard test of the veto. Decide.
- ~24 scintillator channels for two arms: about what Pierfrancesco can find.

**Next steps**
1. P1: outline + two-arm numbers + questions (spokesperson, GLIMOS, machine, target, liquid cells, orientation, authors) to Pierfrancesco.
2. P3: INFN-AAI account + Risorse IT; download the LNL template from Indico 50487 in a browser.
3. R1: two-arm re-reduction of L10–L13 on lxplus (reduce only, no new Geant4), then update `two_arm_estimates.py` and the figure.
4. Draft v1 by 27 Nov; Pierfrancesco 30 Nov; co-proponents 3 Dec; submit 9 Dec.

**Gotchas**
- Indico (agenda.infn.it) sits behind an Anubis bot check: open it in a browser, don't script it.
- Task ticks on the page are per browser (localStorage); the plan's status is `plan.py`.
- The beam window (late Sep 2027) is our plan, not an allocation. If the INFN commission requests are due in summer, ask for Jun–Jul.

**Key files:** `slot1_feasibility/PLAN.md`, `proposal/latex/main.tex`, `planning/plan.py`, `site/build_page.py`.
