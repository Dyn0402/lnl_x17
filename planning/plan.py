"""Single source of the LNL plan: milestones, tasks, hardware, people, questions, risks, budget.

`python planning/plan.py` writes planning/out/plan.json (read by site/build_page.py) and prints a
short status. Edit the lists here, not the page. Dates are ISO; "est" marks an inferred date.

Statuses
  task:     done | active | todo | waiting | blocked
  hardware: ready | fix | borrow | find | buy | make | decide
"""
from __future__ import annotations

import csv
import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

UPDATED = "2026-12-16"
DEADLINE = "2026-12-15T23:59:00+01:00"   # PAC proposal deadline, CET
PAC = ("2027-01-25", "2027-01-29")

# Where things live. The Overleaf link is the edit link: anyone with it can edit (Dylan, 19 Nov).
LINKS = dict(
    indico="https://agenda.infn.it/event/50487/",
    call_pdf="https://agenda.infn.it/event/50487/attachments/145501/242083/Text_Call_Jan2027.pdf",
    overleaf="https://www.overleaf.com/project/6afdf0e8d237ac71ebb14b1f/share#3b1dc1a8e5de4929271724fe938b4ae15b6237ddac75cf8f",  # edit link (Dylan, 19 Nov)
    beams="https://www.lnl.infn.it/wp-content/uploads/Beams_AN2000_CN.pdf",
)

# ----------------------------------------------------------------------------------------------
# Workstreams. Order is fixed: it is also the categorical colour order on the page.
WORKSTREAMS = [
    dict(id="prop", name="Proposal & PAC"),
    dict(id="sim", name="Simulation & reach"),
    dict(id="mm", name="Micromegas & DREAM"),
    dict(id="scint", name="Scintillators & trigger/DAQ"),
    dict(id="target", name="Target & beam line"),
    dict(id="site", name="LNL site, gas & safety"),
    dict(id="run", name="Integration & beam run"),
    dict(id="fund", name="Funding & full experiment"),
]

# ----------------------------------------------------------------------------------------------
# Timeline bars (Gantt). start/end ISO dates; est=True means the dates are a plan, not fixed.
PHASES = [
    # proposal
    dict(ws="prop", name="Write the proposal", start="2026-11-18", end="2026-12-09"),
    dict(ws="prop", name="Technical review → PAC talk", start="2027-01-11", end="2027-01-24"),
    dict(ws="prop", name="PAC meeting", start="2027-01-25", end="2027-01-29", fixed=True),
    dict(ws="prop", name="Schedule the beam days with LNL", start="2027-02-01", end="2027-02-28", est=True),
    # simulation
    dict(ws="sim", name="Two-arm re-reduction of L10–L13 (R1)", start="2026-11-19", end="2026-11-27"),
    dict(ws="sim", name="Two-arm Geant4 config + run plan sim", start="2027-02-01", end="2027-04-15", est=True),
    dict(ws="sim", name="Online analysis + calibration chain", start="2027-03-01", end="2027-06-30", est=True),
    # MM
    dict(ws="mm", name="Repair B's drift window (CEA); new windows optional", start="2027-02-01", end="2027-03-31", est=True),
    dict(ws="mm", name="DREAM loan: 4 FEUs + TCM, busy LEMO", start="2027-02-15", end="2027-04-15", est=True),
    dict(ws="mm", name="Cosmic bench: 2 MM + DREAM", start="2027-04-01", end="2027-05-14", est=True),
    # scint
    dict(ws="scint", name="Find PMTs, digitizers (~24 ch), N1081B", start="2026-12-01", end="2027-02-28", est=True),
    dict(ws="scint", name="Bench tests T1–T4 (trigger, prescale, busy lock)", start="2027-02-15", end="2027-04-15", est=True),
    dict(ws="scint", name="SiPM walls + plastics on cosmics", start="2027-03-15", end="2027-05-14", est=True),
    # target
    dict(ws="target", name="Choose target + holder (with PM)", start="2026-11-20", end="2027-01-31"),
    dict(ws="target", name="Build holder; Li films; LiOH test on the line", start="2027-02-01", end="2027-05-31", est=True),
    # site
    dict(ws="site", name="INFN-AAI account, LNL access, RP training", start="2026-11-19", end="2027-03-31"),
    dict(ws="site", name="Floor plan, line, gas safety file, GLIMOS", start="2027-02-01", end="2027-04-30", est=True),
    # integration
    dict(ws="run", name="Full chain, 2 arms, cosmics", start="2027-05-17", end="2027-06-11", est=True),
    dict(ws="run", name="Ship + install at LNL, cosmic commissioning", start="2027-06-14", end="2027-07-02", est=True),
    dict(ws="run", name="9 CN beam days (18 h of beam each; day 1 is the energy calibration) (June–July 2027; allocation ends 30 Jul)", start="2027-07-05", end="2027-07-15", est=True),
    dict(ws="run", name="First results note", start="2027-07-19", end="2027-09-30", est=True),
    # funding
    dict(ws="fund", name="INFN commission request (preventivi; dates: ask)", start="2027-06-01", end="2027-09-30", est=True),
    dict(ws="fund", name="Full experiment: proposal to the next PAC", start="2027-10-15", end="2027-12-15", est=True),
]

MILESTONES = [
    dict(date="2026-11-18", name="Go from Pierfrancesco: feasibility study, ~8 days", ws="prop", done=True),
    dict(date="2026-11-27", name="Draft v1 complete", ws="prop", done=True),
    dict(date="2026-12-03", name="Draft to co-proponents", ws="prop", done=True),
    dict(date="2026-12-10", name="Proposal submitted on Indico (abstract #34, 15 authors)", ws="prop", done=True),
    dict(date="2026-12-15", name="Deadline 23:59 CET (moved from 10 Dec)", ws="prop", hard=True),
    dict(date="2027-01-18", name="Technical-review feedback (~7 d before PAC)", ws="prop", est=True),
    dict(date="2027-01-25", name="PAC 25–29 Jan", ws="prop", hard=True),
    dict(date="2027-05-14", name="Go/no-go: both arms work on cosmics", ws="run", est=True),
    dict(date="2027-07-30", name="End of the call's allocation period (20 Feb – 30 Jul 2027)", ws="run", hard=True),
    dict(date="2027-07-05", name="Beam on target", ws="run", est=True),
]

# ----------------------------------------------------------------------------------------------
# Tasks. due ISO; who = owner (initials or role); dep = ids it waits on.
TASKS = [
    # --- proposal (now → 10 Dec)
    dict(id="P1", ws="prop", due="2026-11-20", who="Dylan", status="done",
         t="Send Pierfrancesco the outline, the two-arm numbers and the questions (spokesperson, GLIMOS, author list). Done 26 Nov (the short version); his answers in correspondence/2026-11-26_mastinu_cn_answers.md"),
    dict(id="P2", ws="prop", due="2026-11-20", who="Pierfrancesco", status="todo",
         t="Informal contact with Anna Selva / the Accelerator Division: the CN (AN2000 probably not available, 25 Nov), 1.10 MeV at 1 µA and H₂⁺ at 0.883 MV, beam hours (PF, 26 Nov: the CN can run 24/24 incl. weekends), line and floor space, June–July 2027 (the call's period ends 30 Jul)"),
    dict(id="P3", ws="prop", due="2026-11-23", who="Dylan", status="done",
         t="Get the INFN-AAI account + 'Risorse IT' (needed to submit on Indico). Done: logged in to agenda.infn.it for the dry run (9 Dec) and the submission (10 Dec)"),
    dict(id="P3b", ws="prop", due="2026-11-18", who="Dylan", status="done",
         t="Download the LNL LaTeX template from Indico; move the draft into it; upload to Overleaf"),
    dict(id="P4", ws="prop", due="2026-11-24", who="Dylan", status="done",
         t="Ask the co-proponents (Massimi, Mengoni, Gervino, Gustavino, Cosentino) to join; collect names + affiliations. Done: 15 authors on the submitted abstract (10 Dec)"),
    dict(id="P5", ws="prop", due="2026-11-27", who="Dylan", status="done", dep=["R1"],
         t="Done 27 Nov: draft v1 sent to Pierfrancesco (abstract page + 5-page body since 27 Nov; 18 h beam days, the BaF₂ γ monitor, checked references). History: draft v1 in Overleaf, abstract page + body of at most 4 pages (LNL template, 12 pt, figures and references included). 25 Nov: audited against the call and rebuilt around three figures (apparatus + n_TOF data + Geant4 event; the Geant4 predictions; reach and the path to the full experiment), template sections, one rates table; Dylan to proof-read. 26 Nov: reworked for run L19 (limits 4.3 / 5.5 / 7.2 ×, ~200 d to 3σ, the 441 keV day ~70 beam pairs of which a third external conversions, Fig. 2 from the L19 spectra) and the Li film known to ±50 % (rates for 11 µm, thickness from the 1.10 MeV / 441 keV yield ratio, 6.9 / 3.6 × for a film 0.5 / 1.5 × as thick)"),
    dict(id="P6", ws="prop", due="2026-11-30", who="Dylan", status="done", dep=["P5"],
         t="Draft to Pierfrancesco; agree the beam-day table and the machine. Sent 27 Nov; his annotated review came on 3 Dec and was applied the same day (9 beam days)"),
    dict(id="P7", ws="prop", due="2026-12-03", who="Dylan", status="done", dep=["P6"],
         t="Circulate to co-proponents; comments by 7 Dec. Pierfrancesco sent it on 3 Dec. Massimi and Gervino approve as is (6 Dec), Gustavino asks two emphases (7 Dec, on hold). 9 Dec: Gigi Cosentino says the INFN side has decided to submit (correspondence/2026-12-09_cosentino_go_ahead.md)"),
    dict(id="P8", ws="prop", due="2026-12-10", who="Dylan", status="done", dep=["P7"],
         t="Freeze text (authors and affiliations, \\draftfalse, the wording choices A–G of proposal/TEXT_CHANGES_2026-12-09.md: A, A′, B, D, G applied 9 Dec, C, E, F not used); spokesperson and GLIMOS: P. Mastinu (9 Dec), then D. Neff at PF's suggestion (10 Dec, Indico #34 edited); 9 Dec: the beam, target and days questions are now in the Indico form itself (answers in proposal/SUBMISSION_FORM.md); the two PDFs are built (proposal/out/submit/). Done 10 Dec: final, with the ATOMKI lifetime"),
    dict(id="P9", ws="prop", due="2026-12-10", who="Dylan", status="done", dep=["P8"],
         t="Submit on Indico (event 50487). Deadline moved to 15 Dec 23:59 CET (Indico page; Dylan to all, 9 Dec). 9 Dec: Pierfrancesco is ill, so Gigi Cosentino asked Dylan to submit; dry run of the form done on the laptop (logged in, nothing submitted); 10 Dec: Mengoni's affiliation and wording applied, no marker left, PDFs in proposal/out/submit/ final; submit with a note that Dylan submits for Pierfrancesco (proposal/SUBMISSION_FORM.md §3). Done 10 Dec: submitted, Indico abstract #34, 15 authors, both PDFs, the note in Comments and Additional notes (correspondence/2026-12-10_indico_submission.md)"),
    dict(id="P10", ws="prop", due="2027-01-15", who="Dylan", status="todo",
         t="Talk to the LNL ⁸Be spectrometer group (T. Marchi et al.) before the PAC (was: before submitting): how this complements their AN2000 data"),
    dict(id="P11", ws="prop", due="2027-01-22", who="Dylan", status="todo",
         t="PAC talk: 12 min + 8 min discussion; answer the technical-review points"),
    # --- simulation
    dict(id="R1", ws="sim", due="2026-11-27", who="Dylan", status="done",
         t="Two-arm re-reduction of the L11–L13 tables, every pair geometry, new cosmics (L15) and rotated arms (L16): sim2arm/TWO_ARM_STUDY.md (19 Nov)"),
    dict(id="R2", ws="sim", due="2026-11-27", who="Dylan", status="done",
         t="Proposal figures: two-arm acceptance vs θ (Fig. 2), expected spectra at 441 keV and 1.10 MeV (Fig. 3), the road to the physics run (Fig. 4); the rates table folded into the text (26 Nov). Done 27 Nov, full text width"),
    dict(id="R15", ws="sim", due="2026-12-05", who="Dylan", status="done",
         t="Same-arm pairs at 441 keV (run L20, 27 Nov: M1 IPC 17.64 MeV and the 441 keV γ rays, every arm track kept; sim2arm/same_arm.py): selected IPC vs external-conversion background per beam day, θ resolution (Cu scattering ~12° per lepton). Done 27 Nov (sim2arm/SAME_ARM.md): ~2×10⁵ selected same-arm IPC per beam day on ~5×10⁶ pairs from γ conversions in the Cu hemisphere (×22, every angle); θ smeared ~19° by the Cu. The same-arm sample measures the holder's conversions and scattering, not the IPC shape. Proposed wording for the proposal in SAME_ARM.md §4"),
    dict(id="R3", ws="sim", due="2027-04-15", who="Dylan", status="todo",
         t="Geant4: two-arm geometry with the real target holder and stand (MX17_Full_Geant branch from lnl_target). 10 Dec: the n_TOF arm mechanics from the CAD "
           "(wall plates and bar frames, corner brackets, the four corner posts; 248 Al boxes, 40.6 kg) are in as --mechanics data/geometry/ntof_mechanics_g4.csv "
           "(main and lnl_cell; table from mechanics/ntof_mechanics.py); pairs unchanged within the statistics. Still to do: the frame's end squares (L brackets, 10 Dec), "
           "the trestles, the LNL orientation (long end downstream; the table is in the n_TOF orientation), and a background run with them"),
    dict(id="R4", ws="sim", due="2027-06-11", who="Dylan", status="todo",
         t="Timing on cosmics with the LNL readout (V1742/CFD): n_TOF beam-off muons give σ_t 0.52–0.64 ns per arm (walls), 0.95 (plastics) with the n_TOF readout (nTof_x17 ac_tof_beamoff, 19 Nov); decides the TOF cut"),
    dict(id="R5", ws="sim", due="2026-11-27", who="Dylan", status="done", dep=["R1"],
         t="Proposal text from sim2arm: the 441 keV rate (~140 pairs/day above 90° with the built Cu hemisphere), the reach rows (2.35 × R(ATOMKI) in 5 d, liquid working), the vertical-cosmics test. Done 24 Nov: abstract + body rewritten in Dylan's style, beam request table on the abstract page; pushed to Overleaf"),
    dict(id="R6", ws="sim", due="2026-11-20", who="Dylan", status="done",
         t="More as-built MC for the Cu hemisphere: done 20 Nov (run L18, ×30 the L10 tables; the 19 Nov study had used the Cu ogive)"),
    dict(id="R10", ws="sim", due="2026-12-05", who="Dylan", status="done",
         t="Two-arm Geant4 of the lighter Al end piece (Al ogive + Cu liner) from its own tables (L12 + the x30 L13): 21 d to 3 sigma and 0.88 x R(ATOMKI) in 5 d with the liquid working, 1.19 x as at n_TOF, 1.70 x without (11 µm). The old scaling (10 d, 0.62 x) was optimistic. Done 25 Nov (sim2arm/R10_AL_OGIVE.md); the 45° Al cap is not simulated in two arms"),
    dict(id="R11", ws="sim", due="2026-12-05", who="Dylan", status="done",
         t="Geant4 of the liquid cell right behind the SiPM wall (runs R11 + R11b, 21 Nov): no gain. Own MC (direct) 284 d to 3 sigma vs 189 d for the baseline; X17 acceptance x2.5 (toy x4.2), cosmics x3.5, gamma1 x7; the transplant (47 d) does not apply to this layout. Baseline kept (LIQUID_CELLS.md 4.1)"),
    dict(id="R7", ws="sim", due="2026-11-20", who="Dylan", status="done",
         t="Geant4 predictions of every observable of the run (trigger and track fractions, cosmic θ/Δt/pointing, beam singles, 441 keV and 1.10 MeV spectra) and a 3D view of real Geant4 events (run L17): Predictions tab, sim2arm/PREDICTIONS.md (20 Nov)"),
    dict(id="R8", ws="sim", due="2026-11-27", who="Dylan", status="done", dep=["R7"],
         t="Proposal: the Geant4 event as Fig. 1c (drawn from sim2arm/out/events3d.json by proposal/figsrc/make_figures.py, 25 Nov), the predictions as Fig. 2 and the rates in Table I"),
    dict(id="R9", ws="sim", due="2027-03-31", who="Dylan", status="todo",
         t="n_TOF beam-off A–C wall coincidences: 0.84 Hz measured vs 0.34 Hz in the cosmic toy MC; explain before quoting absolute cosmic rates (the chamber-level factor 2.5 is the reconstruction gate). Impact checked 26 Nov (TA_COS_SCALE=2.5, L19): 195 → 230 d to 3σ (days of 24 h), the run's limit 2.75 → 3.0 × R(ATOMKI) in beam days, since the beam background dominates the fit region (825 beam vs 72 cosmic pairs per day)"),
    # --- MM
    dict(id="M1", ws="mm", due="2027-01-15", who="Dylan", status="todo",
         t="Ask Stephan / CEA: repair B's drift window (needed); new aluminised-mylar windows for A and B (low-budget upgrade); dates"),
    dict(id="M2", ws="mm", due="2027-01-15", who="Dylan", status="todo",
         t="Ask CEA for the DREAM loan for Feb–Jul 2027 (bench from April, beam in July): 4 FEUs + 32 cables from CEA's common pool (the TCM, the DREAM rack with its NIM bin and network card, and the DAQ PC are kept for us at CEA); solder the TCM busy LEMO"),
    dict(id="M3", ws="mm", due="2027-03-31", who="Dylan", status="todo",
         t="Optional (high-budget upgrade): 4 CERN-design M1 cards for B. Slot 1 runs B with its existing Italian M1s"),
    dict(id="M4", ws="mm", due="2027-05-14", who="Dylan", status="todo",
         t="Cosmic bench, 2 MM + DREAM: efficiency, segment angle (μ ≲ 3°), noise with B's existing M1s"),
    dict(id="M5", ws="mm", due="2027-04-30", who="Dylan", status="todo",
         t="Gas check (gas/GAS_STUDY.md §11–12; gas fixed to Ar/CO₂/iC₄H₁₀ 93/5/2 for the budget, 7 Dec): bench test of chamber A on cosmics at CEA in 93/5/2, with the drift at 1000–1200 V: drift HV hold and discharge rate, gain + spark scan, angle resolution and efficiency against the June 95/5 runs, with the water measured. Also test the cheaper backup Ar/CO₂ 93/7 (CERN store class 1, CHF 169; or 92/8): same scans, since it drifts like 93/5/2 at a quarter of the price and lacks only the isobutane's quenching (gas/COST_STUDY.md, decided by Dylan 8 Dec: 93/5/2 baseline, Ar/CO₂ backup). Ar/CH₄/CO₂ 93/5/2 only if both fail; 1 bottle of each, ~1 week, the 93/5/2 bottle then feeds the cosmic bench (ask CEA). Mesh HV ranges from the gain study (gas/GAS_STUDY.md §14, 13 Dec): the n_TOF working gain needs ~560–590 V in 93/5/2 and ~625–655 V in Ar/CO₂ 93/7 (95/5 ran at 460–490 V); scan 520–620 V and 580–680 V. The gain is reachable in both, so the scan decides on the discharge rate at equal gain (cosmics, plus an alpha or X-ray source if possible)"),
    # --- scint / trigger
    dict(id="S1", ws="scint", due="2027-01-31", who="Pierfrancesco", status="todo",
         t="Find PMTs: 8 × 2″ for the liquid bars (two by mid-February for the prototype bar), or 4 for the small plastics; ask who lent the n_TOF tubes (PF, 20 Nov: PMTs are short). Item list: the Items tab of lnl-run-plan.html"),
    dict(id="S2", ws="scint", due="2027-01-31", who="Pierfrancesco", status="todo",
         t="Digitizers: 33–37 channels (20 wall outputs, all 20 bars read + 8–12 PMTs + γ monitor + trigger word) from the LNL pool and INFN groups; else the CERN pool or a CAEN test loan"),
    dict(id="S3", ws="scint", due="2027-02-15", who="Dylan", status="todo",
         t="Borrow list (25 Nov, counts from the audit of 6 Dec): ~150 LEMO cables, 21 Ts, terminators and adapters from n_TOF (very likely, returned after the run); 5 N1081B, the N93B, 3–5 linear FIFOs, 1 NIM bin (the DREAM rack has the other) (the DREAM LV supply is now our own Delta SM 15-100, 15 Dec); LEMO → MCX adapter cables bought. Every item, by lender: the Who brings what tab"),
    dict(id="S4", ws="scint", due="2027-04-15", who="Dylan", status="todo",
         t="Bench tests T1, T2, T4 (prescaler, busy lock 1:1, trigger word)"),
    dict(id="S5", ws="scint", due="2026-11-20", who="Dylan", status="done",
         t="Liquid cells decided (PF + Dylan, 20 Nov): the proposal assumes 2 cells, 2 cm thick, one per arm, in new cans (the simulated 'liquid working': 2.35 × R(ATOMKI) in 5 d; 4.3 × without)"),
    dict(id="S6", ws="scint", due="2027-01-31", who="Dylan", status="todo",
         t="(Folded into S14, 4 Dec: the liquid study says depth first, 6–8 cm.) Thicker liquid cells: Geant4 scan 2 / 2+2 in series / 4 / 5 cm (PF: '4 cm in parallel or 2 cm in series'); expose the LS dimensions on the MX17_Full_Geant command line (slot1_feasibility/LIQUID_CELLS.md §2)"),
    dict(id="S7", ws="scint", due="2027-02-28", who="Dylan", status="todo",
         t="(Folded into S14, 4 Dec: 55 × 55 cm right behind the SiPM wall covers the cone; liquid/LIQUID_PLAN.md §5–6.) Wider liquid cells to replace the big plastics, within the 70 L (PF, 26 Nov): oversized-cell Geant4 run at 35/41/47 cm (60–80 cm sides need 27–56 L for 2 arms, ~53 L for 4 arms at 60 × 60 × 3 cm); trigger leg, light collection, PMTs (LIQUID_CELLS.md §3)"),
    dict(id="S8", ws="scint", due="2026-12-05", who="Dylan", status="todo",
         t="Ask PF: how much liquid (70 L, PF 26 Nov; e-mails re-read 4 Dec), which liquid (the JUNO liquid, LAB + PPO + bis-MSB, per the n_TOF run report: confirm), where it is now and how much sat in the n_TOF cans, nitrogen and storage, more of the same batch for four arms, who builds acrylic bars, how many PMTs; '4 cm in parallel / 2 cm in series': per arm or in total? (liquid/LIQUID_PLAN.md §9)"),
    dict(id="S9", ws="scint", due="2027-04-01", who="Pierfrancesco", status="todo", dep=["S8", "S15"],
         t="Build the calorimeter for slot 1, the baseline of 11 Dec (Dylan; liquid/CELL_DESIGN.md §11c): one 58 × 58 × 5 cm calorimeter per arm behind the SiPM wall, the same unit later for four arms. Option A: a cast-acrylic LAB cell (4 mm window on 5 ribs, a 2″ PMT dry on each end wall, closed gravity fill loop, reservoir on the high port; §2–8), from the 70 L. Option B: a PVT plate with a PMT at each end. Before (4 Dec): 2–3 acrylic bars per arm, 8 cm deep"),
    dict(id="S10", ws="scint", due="2026-12-04", who="Dylan", status="done",
         t="PAIR trigger on the SiPM walls alone, decided (Dylan, 4 Dec): PAIR = wall OR of one arm AND wall OR of the other arm, no plastic required; the planned PAIR runs in parallel and SINGLE keeps wall AND plastic. One wall threshold at 0.35–0.40 MeV (above the 0.311 MeV Compton edge of the 478 keV line; no upper threshold). Estimate: ×5 X17 pairs in slot 1 with the 16 bars read, ×7 with 20; 478 keV randoms < 1 Hz (fresh_look/FRESH_LOOK.md §5.1, §5.1.1)"),
    dict(id="S11", ws="scint", due="2027-01-31", who="Dylan", status="todo", dep=["S10"],
         t="Wall-only PAIR, the checks: (1) light yield of a wall segment in pe/MeV and the width of its cosmic peak, from the n_TOF data (50 pe/MeV keeps 94 % of the pairs at 0.35 MeV, 20 pe/MeV keeps 79 %); (2) pair acceptance and rates with a wall-only leg from the Geant4 tables with all pairs (EOS, x17_facility_search/lnl/fetch_sel.sh); (3) one free N1081B section and a second M1 threshold setting for the two-arm set-up; (4) add it to bench test T1 (S4)"),
    dict(id="S12", ws="scint", due="2027-02-28", who="Dylan", status="todo",
         t="Energy measurement behind the arms: plastic or the JUNO liquid we have, no crystals (Dylan, 4 Dec; crystals cost 50–80 k€ per arm). Find the best energy resolution for a reasonable cost: a light-yield target in pe/MeV (toy: 10 pe/MeV gives 0.40 MeV on the pair mass, 21 gives 0.34, 41 gives 0.28–0.32), split plates, PMT coverage, a reflective vessel for the liquid, and a Geant4 run for the energy lost before the scintillator (fresh_look/FRESH_LOOK.md §5.4.1, Table 7; with S6, S7). Liquid answer (4 Dec, liquid/LIQUID_PLAN.md, toys): use the liquid, 8 cm deep right behind the SiPM wall in acrylic bars read at both ends; 11 pe/MeV with the plastics' 8 × 2\" PMTs, 23 with 12 × 3\" (n_TOF scale); depth matters more than light (2 cm costs ×4–6 in days)"),
    dict(id="S13", ws="scint", due="2027-02-15", who="Pierfrancesco / Dylan", status="todo", dep=["S8"],
         t="Calorimeter bench (liquid/LIQUID_PLAN.md §8, CELL_DESIGN.md §9): (1) a sample of each liquid shipment: light yield against a fresh reference, absorbance at 430 nm; (2) if option A: one prototype cell 58 × 58 × 5 cm with its ribbed window and two PMTs (single-pe amplitude, muon peak, Compton edge, position scan; two weeks full for tightness and stress); if option B: the same light measurements on the first PVT plate. Target ≥ 10 pe/MeV (two ends summed): the energy response matters as much as the choice (R12: poor response ×2–3 the days)"),
    dict(id="S14", ws="scint", due="2026-12-11", who="Dylan", status="done",
         t="Geant4 of the calorimeter behind the SiPM wall, run R12 (liquid/CELL_DESIGN.md §11; 13,721 jobs, fitted 11 Dec): four arms, days to 3σ at 1 µA: PVT plate 5 or 8 cm 19 d; LAB cell 8 cm 27.5 d (2 mm window) or 31 d (4 mm); LAB cell 5 cm ~37 d. The window and ribs take ~2.7 MeV of the pair's energy, so the toy's 'LAB = PVT within 7 %' does not hold. Baseline chosen from it (Dylan, 11 Dec): a 5 cm LAB cell or a 5 cm PVT plate per arm (S15). 13 Dec: run R12n repeats it at the n_TOF distance (6.1–6.5 cm behind the SiPM container, 64 × 58 cm faces; 9,490 jobs, 0 failed; CELL_DESIGN.md §11d): PVT 5 cm 22.5 d, PVT 8 cm 20.8 d, LAB 8 cm 32.3 d, LAB 4.5 cm 47.9 d (cosmic muons in the E_sum window: ~2,600 against 36 for 8 cm)"),
    dict(id="S15", ws="scint", due="2027-01-31", who="Gervino / Dylan", status="todo",
         t="Choose between the two baseline calorimeters (Dylan, 11 Dec; liquid/CELL_DESIGN.md §11c): A = LAB cell 64 × 58 × 4.5 cm from the 70 L (47.9 days to 3σ, four arms, R12n; €5k two arms, €9k four), B = PVT plate 64 × 58 × 5 cm (22.5 days, R12n; €8k two arms, €16k four, €30k at TNE's €0.26/cm³; scaled from 58 × 58). The TNE raw-plate quote decides: B is preferred unless that quote is near the top of its range. Then update the item list (planning/test_items.py: one cell or plate per arm in place of the bars) and the budget baseline. B saves ~25 beam days for €7k–21k more (€280–830 per day). Days and sizes from run R12n (13 Dec, CELL_DESIGN.md §11c–d): the calorimeter at the n_TOF distance, 64 × 58 cm faces (58 cm along the beam mirrors the Micromegas' passivated direction), LAB 4.5 cm deep (four cells = 66.8 L, within the 70 L). Option A's mechanics (CELL_DESIGN §2–8) are still for 58 × 58 × 5 cm"),
    # --- target
    dict(id="T1", ws="target", due="2026-12-01", who="Pierfrancesco", status="todo",
         t="Target for the proposal: pressed Li on Cu (CN group), 10–12 µm; holder: the Cu hemisphere (already built: R 11 mm, 300 µm, rim; simulated as dome300 since 20 Nov, the 19 Nov numbers used the Cu ogive by mistake); a lighter Al end piece (Al ogive + Cu liner, or a flat Al end cap at 45°) would cut the days ×7 in simulation (R10: 21 d against 151 d to 3σ, liquid working): ask whether one can be made for slot 1. PF (20 Nov): the hemisphere exists and works, 'at least for the forward angles'; he has asked for an engineering thesis on the holder"),
    dict(id="T3", ws="target", due="2026-11-25", who="Dylan", status="done",
         t="What a ±50 % uncertainty on the Li film's thickness and homogeneity does (slot1_feasibility/LI_THICKNESS.md, sim2arm/li_thickness.py): yields, LiOH, reach for 17 film scenarios; in-situ measurement from the 1.10 MeV / 441 keV yield ratio"),
    dict(id="R12", ws="sim", due="2026-11-27", who="Dylan", status="done",
         t="External conversions at x100 statistics (sim2arm/EPC_L19.md, 26 Nov): run L19, 3e10 ⁸Be γ in the built Cu hemisphere, 6,000 clean jobs. Selected EPC pairs on 352 MC events (was 2): 21/day at 1.10 MeV (was 17), 74/day at 441 keV (was 1.4); signal-like θ shape, so 195 d to 3σ (was 151) and 4.3 × R(ATOMKI) in the 46 h (was 3.8 ×; 5.5 / 7.2 × as at n_TOF / no liquid). Proposal numbers updated 26 Nov (P5). Follow-ups 26 Nov: the full reach grid with L19 (sim2arm/run_l19_full.sh, run_l19_all.sh: tags _pass4{,li11}_l19, now read by two_arm_estimates and the page); the reference row reproduced (195 / 320 / 551 d); muon segments at 3° instead of 15° gain only 6 % (184 d); 4 µA gives 2.0 × in the 46 h (was 1.7 ×)"),
    dict(id="R13", ws="sim", due="2026-12-05", who="Dylan", status="todo",
         t="External conversions of the lighter Al holder (Al ogive + Cu liner) at L19 statistics (~5,000 core-h, test cluster first): R10's 21 days to 3σ (26 beam days) and Fig. 4's Al-holder steps rest on 2 simulated EPC events, and L19 showed the EPC shape is signal-like (Cu: 151 → 195 d). Needed before the text freeze (P8) if the Al holder stays in the proposal. Keep every arm track (twotrack_reduce.py, as L20) so the same-arm conversions come out too: estimate ×4–5 fewer conversions and ~half the scattering of the Cu hemisphere (SAME_ARM.md §8)"),
    dict(id="R14", ws="sim", due="2027-03-31", who="Dylan", status="todo",
         t="How well does Geant4 predict the external conversions that reach two OPPOSITE arms? They need a large-angle scatter in the 300 µm Cu wall (87 % start in the dome, 15 % of the window pairs in the arms' own scintillators/PCBs) and are the largest beam component in the fit region (308 of 825 per 24 h of beam). Day 8 (arms at 90°) measures the dome conversion rate, not this tail; the 441 keV day measures it directly (25 of ~70 pairs) only if H₂⁺ exists. Check: a second EM physics option and the wall-thickness tolerance on an L19-size subsample; ask PF for the measured wall thickness"),
    # --- X17 lifetime (arXiv:2612.11335, 7 Dec 2026: tau = 4.9 +- 1.2 ps; plan lifetime/X17_LIFETIME_PLAN.md, 9 Dec)
    dict(id="R16", ws="sim", due="2026-12-23", who="Dylan", status="done",
         t="Done 9 Dec: MX17_Full_Geant x17_tau / lnl_cell bcce414, binary mx17_full_sim_tau_bcce414; validated (no option = old events, 698,581 hits identical; same kinematics at every tau; mean decay length 0.591 ± 0.011 mm at 4.9 ps vs 0.601 expected; separate samples per tau with shared seeds instead of the mixture). Plan: MX17_Full_Geant --x17-tau <ps> and --x17-tau-mix (one sample reweighted to any tau), decay vertex moved by -betagamma*c*tau*ln(u) along the X17 after --cm-beta, truth (production vertex, decay vertex, decay length) in the output; IPC stays prompt. Validate on lxplus: tau 0 identical to today, exponential with the mean of the plan's Table 1 (0.6 mm at 18.15 MeV, 4.9 ps), mixture reweighted = dedicated 4.9 ps sample. Merge into main and lnl_cell (lifetime/X17_LIFETIME_PLAN.md §5)"),
    dict(id="R17", ws="sim", due="2027-01-15", who="Dylan", status="active", dep=["R16"],
         t="Runs TAU1 + TAU2 done 10 Dec (850 jobs, 0 failed; lifetime/X17_LIFETIME_PLAN.md §6.1). As-built four arms, reference row (horiz, LNL calibrated, MM 15° + TOF), days to 3σ at tau = 0 / 2 / 4.9 / 10 / 26 ps: dome300 267 / 134 / 32 / 14 / 6.3, ogAl 32 / 28 / 23 / 17 / 13. Why dome300 gains ×8 at 4.9 ps: the arms see the Cu wall edge-on, so prompt leptons cross up to ~5 mm of Cu; X17 decaying beyond the Cu (19 % of the selected pairs at 4.9 ps) keep Δθ ≈ 2° and E_sum ≈ 13.5 MeV, the signal in the 13–19 MeV window ×2.6. Checked: no-cache τ = 0, split halves (29.6 / 31.7 d), without L19 (205 → 25 d). So the proposal numbers (prompt) are conservative; say so in the PAC talk. Left: the R12 cells (TAU2) need R12's own tables (cell_nd.py, CELL_WIN from R12's scan); X17 side already: +20 % acceptance at 4.9 ps, Δθ 18.6° → 15.1°; the limit in R(ATOMKI) vs tau not refitted (~√days ESTIMATE: ×2.9 lower at 4.9 ps)"),
    dict(id="R18", ws="sim", due="2027-02-15", who="Dylan", status="active", dep=["R17"],
         t="Can LNL measure the X17 lifetime in 8Be? Method 1 (peak shape) done 10 Dec (lifetime/tau_measure.py, plan §7.1): Asimov, X17 rate free, prompt backgrounds fixed, split-half MC check. dome300: if tau = 4.9 ps, prompt excluded at 3σ in ~80 live days (32 d to see the X17 itself), 26 ps in ~190 d, 2 and 10 ps not separable; the Al ogive cannot do it (~440 d), because its prompt peak is already sharp. Next: free background normalisations, a lifetime-optimised E_sum window and binning (needs more background MC: 2.5° bins unstable); method 2 (two backings, 300 µm vs ~1 mm Cu) with a thick-backing sample; Micromegas vertex (DOCA). Method 3 done 17 Dec (run TAU3, lifetime/layers/LAYERS_SIM.md): thin scintillator layers behind a flat Li target on 100 µm Al; 3 × 250 µm gives ±1.0 ps on tau = 4.9 ps in 15 live days at R(ATOMKI) (±0.8 ps with an Al instead of a Cu clamp ring, estimate); three layers are enough; the ordinary search needs 17–40 % more days with the stack in place. Decided 17 Dec: an idea for the Physics Run, not for the Test Run; then first simulate the Al ring and bench-test the light of thin sheets. Decide with Pierfrancesco before the holder is final whether a second backing thickness goes into slot 1 (plan §7)"),
    dict(id="R19", ws="sim", due="2027-01-31", who="Dylan", status="todo", dep=["R16"],
         t="Lifetime outside LNL (plan §8): n_TOF X17 sample at 4.9 ps vs prompt, change in the paper selection's acceptance (toy: 5.6 % of X17 decay outside the 3He gas at 4.9 ps) as a systematic; x17_facility_search: tau and the decay lengths in the physics constants, a behind-the-backing factor in the analytic estimates, betagamma*c*tau in the collider / beam-dump toys"),
    dict(id="T4", ws="target", due="2027-05-31", who="Dylan", status="todo",
         t="Day-1 film check procedure (LI_THICKNESS.md §6): γ₀ yield per µC at 1.10 MeV vs 441 keV with the γ monitor (PF's BaF₂ 2 cm, 26 Nov; the ratio gives the thickness in the spot), 478 keV PIGE as the fallback without H₂⁺, the γ₀ yield per µC and γ₁/γ₀ as the LiOH alarm (a 2 cm BaF₂ cannot separate 17.64 from 18.15 MeV, GAMMA_MONITOR.md); replace a film below ~0.7 × nominal or whose yield per µC jumps. Write the thresholds into the run plan; needs the monitor's efficiency at 478 keV and 17–18 MeV"),
    dict(id="T5", ws="target", due="2027-03-31", who="Dylan", status="todo",
         t="Geant4 model of the γ monitor (PF's 2 cm BaF₂, or a NaI ≥ 3″×3″): efficiency above threshold for 17.64 / 18.15 / 14.6 MeV and at 478 keV, cosmic-muon rate, mounting (axis horizontal, ~20 cm). Replaces the hand estimates of slot1_feasibility/GAMMA_MONITOR.md; needs the crystal's diameter (ask PF)"),
    dict(id="T2", ws="target", due="2027-05-31", who="Pierfrancesco", status="todo",
         t="Build the holder; make films; a week of LiOH-conversion test on the line"),
    # --- site
    dict(id="L1", ws="site", due="2027-03-31", who="Dylan", status="todo",
         t="LNL access: registration ≥ 15 d ahead, RP training certificate, dosimeters, responsibility declaration"),
    dict(id="L2", ws="site", due="2027-04-30", who="Pierfrancesco", status="todo",
         t="Safety file: non-flammable argon premix bottles and a pure argon bottle (flushing) in the hall (ISO 10156; the 95/5 plan was flammable), gas table, exhaust, O₂-deficiency check (gas/GAS_STUDY.md §2)"),
    dict(id="L3", ws="site", due="2027-02-28", who="Pierfrancesco", status="todo",
         t="Floor plan of the line: ~1.5 × 1.5 m around the target, beam height, cable path to the control room, network"),
    # --- run
    dict(id="I1", ws="run", due="2027-06-11", who="Dylan", status="todo",
         t="Full chain on cosmics: 2 arms, DREAM + digitizers on one event list, run control, slow control Tier 1"),
    dict(id="I2", ws="run", due="2027-07-02", who="all", status="todo",
         t="Ship, install, commission on cosmics at LNL: ≥ 3 nights with the arms VERTICAL (σ_t, μ segment angle, MIP gains, each cosmic veto), then roll to horizontal"),
    dict(id="I3", ws="run", due="2027-07-16", who="all", status="todo",
         t="9 CN beam days (18 h of beam each, 27 Nov; day 1 is the accelerator energy calibration, PF 3 Dec; PF 26 Nov: 24/24 incl. weekends); shift list sent to RP ≥ 3 days ahead"),
    # --- funding
    dict(id="F1", ws="fund", due="2026-12-15", who="Pierfrancesco", status="todo",
         t="Which commission and when are the requests due? (Pierfrancesco wrote 'commission II'; INFN preventivi are usually prepared in summer: ask)"),
    dict(id="F2", ws="fund", due="2027-11-30", who="Dylan", status="todo",
         t="Full-experiment proposal (4 arms, big plastics) to the next LNL PAC, with the feasibility results"),
]

# ----------------------------------------------------------------------------------------------
# Hardware for slot 1 (two arms): everything the run needs, owned, borrowed, bought or made (Hardware tab).
#   status  what we must do: ready (in hand) | fix | borrow | find | buy | make | decide
#   org     lender or source, for grouping: MX17 collaboration | CEA Saclay | INFN / LNL | CERN (n_TOF / pool) | purchase | our own work
#   src     where it comes from, in words; who = our contact for it
#   state   progress: in hand | agreed | to ask | asked | to find | to order | to make | to decide
#   need    date it must be in hand (the bench tests start Feb–Apr 2027, the cosmic bench April, installation mid-June 2027)
#   b       the BUDGET line that prices it (cash, tier and the cost if a loan falls through come from there)
#   place   where it sat on the old Hardware tab's diagram (dropped 16 Dec 2026, when the feasibility page merged into the item page)
#   inv     ids in the central inventory (x17_facility_search/inventory/inventory.py): owner, location, condition
#   conf    for a loan or rental: how sure we are to get it (LOAN_CONF); the fallback price is in its BUDGET line
#   tasks   task ids; ids mmA, mmB, mmCD, walls, plast, ls are also the layers of the Set-up view.
LOAN_CONF = ["agreed", "very likely", "likely", "hopefully", "unknown"]

HARDWARE = [
    # --- Micromegas & DREAM
    dict(id="mmA", part="Micromegas A (det3)", qty="1", grp="Micromegas & DREAM", status="ready", org="MX17 collaboration", src="MX17 collaboration",
         who="Dylan", state="in hand", need="2027-04-01", inv=["mmA"], place=["mmA"], tasks=["M4"],
         note="Best chamber: 92.9 % within 5 mm on the bench. Runs as is; a new aluminised-mylar window is a low-budget upgrade. Clean CERN M1 cards.",
         detail="40 × 36 cm active, 30 mm drift, Ar/iC₄H₁₀ 95/5, bulked at CEA in June 2026. Ran at n_TOF in 2026."),
    dict(id="mmB", part="Micromegas B (det2)", qty="1", grp="Micromegas & DREAM", status="fix", org="CEA Saclay", src="CEA Saclay",
         who="Stephan (CEA)", state="to ask", need="2027-03-31", b="Repair B's drift window", inv=["mmB"], place=["mmB"], tasks=["M1", "M4"],
         note="91.3 % on the bench; drift window needs a repair (likely just an electrical connection; needed for the test); a new window is a low-budget upgrade. Its M1 cards were the noisy Italian ones.",
         detail="Amplification is good. The repair is critical for the test; the risk that it is not done in time is low."),
    dict(id="win", part="New aluminised-mylar drift windows", qty="2 (A, B)", grp="Micromegas & DREAM", status="buy", org="CEA Saclay", src="CEA Saclay",
         who="Stephan (CEA)", state="to ask", need="2027-03-31", b="New aluminised-mylar drift windows, A and B", inv=["mmA", "mmB"], place=["mmA", "mmB"], tasks=["M1"],
         note="Low-budget upgrade: aluminised mylar only (the aluminium is the cathode), dropping the 9 µm Cu that triples the material per crossing.",
         detail="x17_facility_search budget item 'windows': ~€2.5k for four (frames, glue, labour), so ~€1.25k for two. Not needed for the test."),
    dict(id="mmCD", part="Micromegas C, D, E (spares)", qty="3", grp="Micromegas & DREAM", status="decide", org="CEA Saclay", src="CEA Saclay",
         who="CEA", state="to decide", need="", inv=["mmC", "mmD", "mmE"], place=[], tasks=[],
         note="C and D are spark-limited (57.8 %, 43.1 %) and need a re-bulk; E (det4) amplifies on only 38 % of its area. Not required for slot 1. C re-bulked would be the spare. All five chambers are at CEA Saclay (25 Nov).",
         detail="Needed for slot 2 (four arms)."),
    dict(id="m1", part="M1 multiplex cards", qty="8 (4 per chamber)", grp="Micromegas & DREAM", status="ready", org="MX17 collaboration", src="MX17 collaboration (CERN + Italian cards)",
         who="Dylan", state="in hand", need="2027-04-01", inv=["m1cern", "m1ital"], place=["m1"], tasks=["M4"],
         note="Clean CERN cards on A; B keeps its noisier Italian cards for slot 1. At CEA: 4 good and 20 bad M1 cards, plus 4 M4 and 16 M2 cards (25 Nov).",
         detail="The noise on B's cards was seen at n_TOF; the cosmic bench (M4) measures it with the LNL set-up."),
    dict(id="m1new", part="CERN-design M1 cards for B", qty="4", grp="Micromegas & DREAM", status="buy", org="purchase", src="CERN design, produced to order",
         who="Dylan", state="to decide", need="2027-03-31", b="4 CERN M1 cards for B (B runs its Italian M1s for the test)", inv=["m1ital"], place=["m1"], tasks=["M3"],
         note="High-budget upgrade toward slot 2 (~€2k each). Slot 1 runs B with its existing Italian cards.",
         detail="x17_facility_search budget item 'm1': 12 cards €24k."),
    dict(id="dream", part="DREAM: FEUs + TCM + cables", qty="4 FEUs, 32 cables; 1 TCM, the DREAM rack with its NIM bin, network card and cables", grp="Micromegas & DREAM", status="borrow", org="CEA Saclay",
         src="CEA Saclay: the TCM and the DREAM rack (with its NIM bin) are kept for us; FEUs and cables from CEA's common pool",
         who="Stephan (CEA)", state="to ask", need="2027-04-01", inv=["dream", "dream_feu", "dreamcab"], place=["feu", "tcm"], tasks=["M2"],
         note="Half the n_TOF system. The TCM and the DREAM rack with its NIM bin, network card, LV and network cables are at CEA for us (the 10 GbE PC card is Dylan's own, 8 Dec); the FEUs and cables went back into CEA's common pool, so they must be asked for (25 Nov). Solder a LEMO on the TCM busy output before the run (daq_trigger/PLAN.md §4.2). 11 Dec: Carlo Gustavino proposed the JLab APV25 + MPD readout instead (~€16k cash + months of integration, and a 0.7 µs window against our 1.8 µs drift); we keep DREAM (daq/APV25_VS_DREAM.md, the MM readout tab). 9 Dec (Gigi Cosentino): the loan agreement needs the LNL director's signature; Gigi believes and hopes he will sign, but does not know whether Pierfrancesco has asked him yet (correspondence/2026-12-09_cosentino_go_ahead.md).",
         detail="A loan with a liability (the full 8-FEU system was valued at €72k in the budget). DREAM is busy 298 µs per event: with every single-arm trigger at 1 µA it is 96 % live at 1.10 MeV and 88 % on the 441 keV day (a SINGLE prescale is kept ready, daq_trigger/PLAN.md)."),
    dict(id="busy", part="LEMO on the TCM busy output", qty="1", grp="Micromegas & DREAM", status="make", org="our own work", src="our own work",
         who="Dylan", state="to make", need="2027-04-30", inv=["dream"], place=["tcm"], tasks=["M2", "S4"],
         note="The TCM has a busy output but its LEMO is not fitted. It vetoes the trigger so both systems keep one event list.",
         detail="Check level, polarity and assertion delay on the bench (test T2, daq_trigger/PLAN.md §4.2)."),
    # --- Scintillators
    dict(id="walls", part="SiPM walls + summing boards", qty="2", grp="Scintillators", status="ready", org="INFN / LNL", src="INFN (n_TOF set-up)",
         who="Pierfrancesco", conf="agreed", state="agreed", need="2027-04-01", inv=["walls"], place=["walls"], tasks=["R4"],
         note="All 20 bars read (16 at n_TOF), ganged by 4 on INFN Milano's summing boards, 2 at each end of the bars: 10 channels per wall (Dylan, 8 Dec). Bias ~54 V, ~0.2 mA per wall; the boards also need +12 V, ~0.25 A for 8 (schematic, 15 Dec).",
         detail="EJ-212 bars, 3 × 26 × 500 mm. Pierfrancesco confirmed they can be used (18 Nov 2026)."),
    dict(id="plast", part="Small plastic scintillators 20 × 30 × 2 cm", qty="8 (4 per arm; 2 per arm at n_TOF)", grp="Scintillators", status="ready", org="INFN / LNL", src="INFN",
         who="Pierfrancesco", conf="agreed", state="agreed", need="2027-04-01", inv=["plast_small"], place=["plast"], tasks=["S1"],
         note="The scintillators are available; their PMTs went back to the lender (next line).",
         detail="Behind the SiPM wall: the energy and the SINGLE leg. All 8 can be had (Dylan, 7 Dec 2026); 4 per arm as a 2 × 2 with the light guides on the 20 cm edges, leaving sideways, give ×3.2 the pairs with an energy on both legs against 2 per arm (toy, slot1_feasibility/PLASTICS_COUNT.md)."),
    dict(id="pmt", part="PMTs + bases (liquid bars or small plastics)", qty="8 × 2″ (liquid, 2 bars, or the 8 small plastics; 12 × 3″ for 3 bars per arm)", grp="Scintillators", status="find", org="INFN / LNL", src="lender to find (INFN / LNL pool)",
         who="Pierfrancesco", state="to find", need="2027-04-01", b="If the PMTs must be bought: 8 fast 2″ PMTs + bases", inv=["pmt_small"], place=["plast"], tasks=["S1"],
         note="The n_TOF PMTs went back to their lender. Borrow again or find others that fit; buying is the expensive fallback. 9 Dec (Gigi Cosentino): PMTs, HV and cables 'can also be sourced somehow' on the INFN side; no lender named yet (correspondence/2026-12-09_cosentino_go_ahead.md). With the liquid plan of 4 Dec these 8 × 2″ PMTs read the liquid bars instead (two bars per arm, liquid/LIQUID_PLAN.md §5).",
         detail="Fast 2″ tubes. Ask whether the original lender can lend them again (question for Pierfrancesco)."),
    dict(id="ls", part="Calorimeter behind each wall, 58 × 58 × 5 cm: a LAB cell (option A) or a PVT plate (option B)", qty="2 (slot 1), 4 (slot 2)", grp="Scintillators", status="decide", org="MX17 collaboration", src="A: the JUNO liquid from the n_TOF set-up (70 L, PF 26 Nov) in new cast-acrylic cells; B: PVT plates (TNE quote pending)",
         who="Pierfrancesco / Dylan", state="to decide", need="2027-04-01", b="Liquid calorimeter: acrylic bars, wrap, housings, filling kit, trays, prototype bar", inv=["ls"], place=["ls"], tasks=["S5", "S8", "S9", "S12", "S13", "S14", "S15"],
         note="Baseline since 11 Dec (Dylan), after Geant4 runs R12 and R12n (liquid/CELL_DESIGN.md §11): one calorimeter per arm with a 64 × 58 cm face, at the n_TOF plastics' distance, the same unit for two and four arms. A = LAB cell 4.5 cm deep from the 70 L: 47.9 days to 3σ (four arms, R12n), €5k (2 arms) / €9k (4 arms). B = PVT plate 5 cm: 22.5 days, €8k / €16k (€15k / €30k at TNE's raw-plate price). The TNE quote decides (S15); B is preferred unless that quote is high. The item list and the budget still price the small plastics, with the old liquid bars as the alternative: to update once S15 is decided.",
         detail="R12n (13 Dec; n_TOF distance, 64 × 58 cm; four arms, 1 µA, calibrated): PVT 5 cm 22.5 d, PVT 8 cm 20.8 d, LAB 8 cm 32.3 d, LAB 4.5 cm 47.9 d; the thin LAB cell keeps ~2,600 cosmic muons in the E_sum window (two 4.5 cm layers ≈ 15 MeV, inside 11–16 MeV; estimate). R12 (closer, 58 × 58 cm): PVT 5 cm 19.1 d, PVT 8 cm 19.2 d, LAB 8 cm 27.5 d (2 mm window) / 30.7 d (4 mm), LAB 5 cm 36.6 d (2 mm) / 37.8 d (4 mm). The acrylic window and ribs take ~2.7 MeV of the pair's energy. 5 cm of LAB lets vertical cosmics into the E_sum window (the reason is not checked). Option A: cast-acrylic cell, 4 mm window on 5 ribs (1.9–2.2 MPa, limit 5 MPa), PMTs dry on the end walls, closed gravity fill loop, four cells use ~67 L of the 70 L (CELL_DESIGN.md §2–10). Option B needs no window, filling or leak protection and turns in any orientation. Before (4 Dec): 2–3 acrylic bars per arm, 8 cm deep."),
    # --- Trigger & DAQ
    dict(id="dig", part="Digitizers, 33–37 channels", qty="5 desktop units, or 1 V1742 + 1 desktop unit", grp="Trigger & DAQ", status="find", org="INFN / LNL", src="LNL pool; else the CERN electronics pool (desktop CAEN DT5730SB); else a CAEN loan",
         who="Pierfrancesco / CAEN", state="to find", need="2027-04-01", b="If no LNL digitizer loan: 4 × DT5730SB (32 ch) rented from the CERN pool", place=["vme"], tasks=["S2"],
         note="20 wall outputs (all 20 bars read, 2 boards at each end: Dylan, 8 Dec) + 8 or 12 PMTs + the γ monitor + 4 trigger-word bits: 33 channels with the small plastics or 8 liquid PMTs, 37 with 12. More than a V1742 (32 ch): 40 channels. '10–20 channels we could find' (Pierfrancesco). 9 Dec (Gigi Cosentino): 'we might be able to find solutions for the digitizer, thanks to modules made available by various INFN groups'; no group named yet (correspondence/2026-12-09_cosentino_go_ahead.md).",
         detail="CERN pool options (epool, 25 Nov 2026; x17_facility_search/inventory/CERN_EPOOL.md §4): CAEN DT5730SB desktop, 8 ch, 14 bit, 500 MS/s, 124.38 CHF/month, 5 in stock (4 units = 32 ch, no VME crate needed); CAEN V1720 VME, 8 ch, 12 bit, 250 MS/s, 59.49, only 2 in stock. The pool has no V1742 or V1730. 500 MS/s sampling is 10 times coarser than the V1742; whether it keeps σ_t ≲ 0.5 ns per arm is to check on cosmics (task R4). Price if bought: V1742 €9,500, CAEN offer 26OFC.01101."),
    dict(id="vme", part="VME crate + optical bridge", qty="VME8004B + A4818", grp="Trigger & DAQ", status="borrow", org="INFN / LNL", src="LNL pool",
         who="Pierfrancesco", state="to ask", need="2027-04-01", b="If no VME crate: VME64x tower + bridge from the CERN pool", place=["vme"], tasks=["S2"],
         note="Holds the digitizers; the A4818 links them to the DAQ PC over optical fibre.", detail="Price if bought: CAEN offer."),
    dict(id="n1081", part="N1081B programmable logic units", qty="5 (+1 spare)", grp="Trigger & DAQ", status="borrow", org="CERN (n_TOF / pool)",
         src="CERN electronics pool: rent and take to LNL; else the LNL pool or a CAEN loan", conf="hopefully",
         who="Dylan / Pierfrancesco / CAEN", state="to ask", need="2027-04-01", b="If no N1081B rental: 5 × N1081B", inv=["n1081b_cern"], place=["nim"], tasks=["S3", "S4"],
         note="The n_TOF trigger for two arms: legs per arm in 20 ns coincidence, PAIR never prescaled, the wall-only PAIR, SINGLE ÷P, 1 Hz clock, busy veto, trigger word, scalers. Audit of 6 Dec: these need 17 sections, one function per section (6 inputs, 4 outputs), so 5 units and not 2 (4 at the minimum); n_TOF ran 6 for four arms. The pool had 5 in stock on 25 Nov.",
         detail="Second fallback before buying: a CAEN V2495 (VME FPGA logic, 160 inputs with mezzanines) that Carlo Gustavino says LNGS can lend (11 Dec); it needs discriminators in front and our own firmware (daq/APV25_VS_DREAM.md §3). Pierfrancesco suggested a CAEN test loan. Our n_TOF tooling (trigger_mode.py, poll_modules) runs on N1081Bs, the reason to stay with them. CERN pool: CEP-0594, 70.30 CHF/month each, SPECIAL category, 5 in stock (epool, 25 Nov 2026)."),
    dict(id="timer", part="Dual timer", qty="1 (N93B)", grp="Trigger & DAQ", status="borrow", org="CERN (n_TOF / pool)",
         src="CERN electronics pool: rent and take to LNL; else the LNL pool", conf="hopefully",
         who="Dylan / Pierfrancesco", state="to ask", need="2027-04-01", b="If no dual timer: N93B", inv=["n93b_cern"], place=["nim"], tasks=["S3"],
         note="Hold gate after each trigger, ORed with DREAM's busy.", detail="CERN pool: CEP-4869, 14.96 CHF/month, 19 in stock (epool, 25 Nov 2026). Price if bought: CAEN offer."),
    dict(id="fifo", part="Linear fan-in/fan-outs (428F)", qty="3", grp="Trigger & DAQ", status="borrow", org="CERN (n_TOF / pool)",
         src="CERN electronics pool: rent and take to LNL; else the LNL pool", conf="hopefully",
         who="Dylan / Pierfrancesco", state="to ask", need="2027-04-01", b="If no FIFO rental: 3 × CAEN N625", inv=["fifo_cern"], place=["nim"], tasks=["S3"],
         note="As at n_TOF: a section per wall segment sums its top and bottom ends for the trigger (5 per wall since all 20 bars are read). The PMTs are split at the detector by a BNC T on the base (Dylan, 8 Dec), so they need no section; the 2 spare sections can take PMTs if the halved amplitude is a problem (the n_TOF DAQ notes put the plastics through a FIFO from 17 Jul 2026).",
         detail="x17_facility_search budget item 'fifo': 6 at n_TOF for 4 arms, so 3 for two (4 with the liquid cells). The N625 is €2,290 (CAEN offer 26OFC.01101). CERN pool: LeCroy 428F CEP-4546, 14.76 CHF/month, 16 in stock (epool, 25 Nov 2026)."),
    dict(id="nimbin", part="NIM bins: the DREAM rack's + 1 rented", qty="2 (1 rented)", grp="Trigger & DAQ", status="borrow", org="CERN (n_TOF / pool)",
         src="the DREAM rack's own bin (CEA, kept for us) + 1 from the CERN electronics pool with the modules; else the LNL pool", conf="hopefully",
         who="Dylan / Pierfrancesco", state="to ask", need="2027-04-01", b="If no NIM bin rental: 1 × CAEN NIM8303", place=["nim"], tasks=["S3"],
         note="For the N1081Bs, the timer and the linear FIFOs: 5 × 2 + 1 + 3–5 = 14–16 slots, so two 12-slot bins (audit of 6 Dec). The DREAM rack already has one, which holds the N1081Bs (Dylan, 8 Dec); only the second is rented.",
         detail="CERN pool (epool, 25 Nov 2026): bin UEN01 CEP-9432 12.18 CHF/month (66 in stock) + 300 W supply UEP22M CEP-9331 27.40 + fan tray UEL02M CEP-9643 6.09; or a compact 5-slot CAEN N8302P + N8315 supply, 7.57 + 15.14."),
    dict(id="lemo", part="LEMO cables, Ts, adapters (n_TOF's set)", qty="~150 cables with spares (124 in use), 21 Ts, ~17 terminators, ~11 BNC adapters", grp="Trigger & DAQ", status="borrow", org="CERN (n_TOF / pool)",
         src="n_TOF: the cables and connectors of the 2026 set-up, returned after the run", conf="very likely",
         who="n_TOF (Dylan)", state="to ask", need="2027-04-01", b="If no n_TOF LEMO loan: ~150 LEMO cables, 21 Ts, terminators, adapters", inv=["lemo_ntof", "lemo_t_ntof"], place=["cables"], tasks=["S3"],
         note="n_TOF has about 60 × 16 ns, 60 × 5 ns, 20 × 2 ns and 20 × 1 ns LEMO cables and ~30 LEMO Ts, plus the small connectors and adapters (Dylan's estimate, 25 Nov). We can very likely borrow them if we return them. The Ts also do the split of the wall channels, as at n_TOF.",
         detail="The count agrees with the n_TOF set-up: ~120 N1081B inputs and outputs in use (n1081b_module_map.py) plus the wall, plastic and FIFO links, ~150 cables for 4 arms. Two arms need about 120: 20 wall outputs, each split by a T on its board into two 16 ns cables to the digitizer and the FIFOs (40), the FIFO sums and plastics to the trigger and digitizer (~20), ~30 between the 2 N1081Bs, the timer and DREAM, the trigger word and the clock (~10). 16 ns ≈ 3.2 m, 5 ns ≈ 1 m at ~5 ns/m."),
    dict(id="split", part="50 Ω resistive splitters for the wall channels", qty="~20", grp="Trigger & DAQ", status="buy", org="purchase", src="to order",
         who="Dylan", state="to decide", need="2027-04-01", b="50 Ω resistive splitters for the 20 wall outputs (instead of Ts)", place=["cables"], tasks=["S3"],
         note="Low-budget upgrade. Every scintillator signal goes to the digitizer and to the trigger. The PMTs go through the FIFOs (a T split halved the plastic amplitude at n_TOF). The wall channels can be split with n_TOF's Ts, as at n_TOF; matched splitters avoid the reflections of a T.",
         detail="x17_facility_search budget item 'splitters': resistive splitters €10–84 each (BNC-T to Mini-Circuits ZFRSC-42-S+)."),
    dict(id="pc", part="DAQ PC (DREAM + run control)", qty="1", grp="Trigger & DAQ", status="borrow", org="CEA Saclay", src="CEA Saclay (kept for us)", conf="agreed",
         who="Stephan (CEA)", state="agreed", need="2027-04-01", inv=["daqpc"], place=["pc"], tasks=["M2", "I1"],
         note="Not Dylan's, but kept for MX17 at CEA with the DREAM core (Dylan, 25 Nov 2026). Run control from n_TOF: DREAM + digitizers on one event list.",
         detail="Network at LNL: ask (task L3)."),
    dict(id="switch", part="Network switch", qty="1", grp="Trigger & DAQ", status="ready", org="MX17 collaboration", src="Dylan's own",
         who="Dylan", state="in hand", need="2027-04-01", inv=["switch"], place=["pc"], tasks=[],
         note="Dylan's own switch, a GiGaPlus S25-0802T (8 × 2.5 GbE + 2 × 10 GbE, unmanaged), used at n_TOF; he brings it to LNL with his own 10 GbE PCIe card (TP-Link TX401) for the DAQ PC (Dylan, 8 Dec 2026).",
         detail="Both ran in the n_TOF DAQ from 22 Jul 2026, jumbo frames included (nTof_x17_DAQ docs/network_upgrade_10g/). 9 of its 10 ports are used at LNL; the optional PDUs would need one more."),
    dict(id="pdu", part="Switched PDUs (remote power cycles)", qty="2", grp="Trigger & DAQ", status="buy", org="purchase", src="to order",
         who="Dylan", state="to order", need="2027-04-30", b="Switched PDU (remote power switch)", place=["pdu"], tasks=[],
         note="Low-budget upgrade. N1081B daemons wedge after dirty disconnects; at n_TOF there was no remote reboot.",
         detail="NETIO PowerPDU class (daq_trigger/PLAN.md §7)."),
    # --- Power
    dict(id="lv", part="LV supply 5 V / ~25 A (DREAM)", qty="1", grp="Power", status="ready", org="MX17 (ours)",
         src="Delta Elektronika SM 15-100, found and tested by Dylan (15 Dec 2026)",
         who="Dylan", state="in hand", need="2027-04-01", b="", inv=["lv_dream"], place=["lv"], tasks=["M2"],
         note="4 FEUs at ~5 A + TCM ~5 A, run at 5.4 V as at n_TOF. Same SM1500 family and CV ripple as the n_TOF supply; still to check: pedestal noise on the crate.",
         detail="Delta Elektronika SM 15-100 (0–15 V, 100 A), in hand and working on 15 Dec 2026. CON A (2-pin interlock) needs a wire link; a 3.81 mm plug with a bridge is to fit. At n_TOF DREAM ran on a Delta SM3545-D rented from the CERN pool (CEP-01270008, 25 Mar–13 Aug 2026), so no rental is needed now."),
    dict(id="cernrent", part="CERN electronics-pool rental (NIM modules)", qty="~2 months", grp="Power", status="buy", org="purchase",
         src="CERN electronics pool", who="Dylan", state="to ask", need="2027-04-01", b="CERN pool rental fee: 5 N1081B, N93B, FIFOs, a NIM bin, γ-monitor digitizer", place=[], tasks=["S3"],
         note="The rental itself: about 285 CHF/month for the set in the CERN epool catalogue (25 Nov 2026), so ~€0.6k for the ~2 months of the LNL run (Dylan, 25 Nov 2026; moved to the June–July run on 25 Nov: shipping in mid-June to the return after the beam in July). Whether rented modules may leave CERN for LNL is still to ask the pool. This covers the feasibility study only. The physics measurement (hoped for winter 2027) will need its own plan for the hardware. The N1081B is a SPECIAL support-category item (5 in stock).",
         detail="About mid-June to mid-August 2027. If the pool modules are also used in the full-chain cosmic test (17 May–11 Jun), the rental grows to ~3 months; with the bench tests from February, ~6 months (the high end of the budget line)."),
    dict(id="hv", part="HV: Micromegas drift + resistive strips, PMTs", qty="4 Micromegas channels + 5–13 PMT channels", grp="Power", status="borrow", org="INFN / LNL", src="LNL pool",
         who="Pierfrancesco", state="to ask", need="2027-04-01", b="If no HV loan from LNL: DT1471ET (Micromegas) + 3 × N1470 (PMTs)", place=["hv"], tasks=[],
         note="Micromegas: 2 drift channels, negative, 1000–1200 V, and 2 resistive-strip channels, positive, up to ~0.8 kV; the mesh is at ground (n_TOF run config; audit of 6 Dec, was '≤ 600 V, drift + mesh'). PMTs: one negative channel each (4, 8 or 12) + 1 for the γ monitor. Driven by caen_hv_py.", detail="SiPM bias from the walls' own supplies. CERN pool fallback (epool, 25 Nov 2026): CAEN N1470, 4 channels up to 8 kV, CEP-0422, 43.26 CHF/month, 15 in stock; N470 37.16 (21 in stock)."),
    # --- Gas & slow control
    dict(id="gas", part="Gas: non-flammable argon premix bottles (Ar/CO₂/iC₄H₁₀ 93/5/2, CERN store) and a pure argon bottle for flushing (16 Dec); regulators, flow controller, bubbler borrowed", qty="3 premix + 1 argon bottles", grp="Gas & slow control", status="buy", org="purchase", src="to order (via LNL)",
         who="Dylan / LNL", state="to order", need="2027-04-01", b="Gas: premix bottles (run and bench test), relief bubbler, leak kit", place=["gas"], tasks=["L2"],
         note="The gas system of the test (Dylan, 7 Dec): bottle → regulator on the bottle (borrowed from LNL) → analog flow controller (borrowed from CEA Saclay) → gas sensor → relief bubbler on a tee (opens at ~13 hPa, protects the windows) → chamber A → gas sensor → chamber B → gas sensor → oil bubbler (borrowed from CEA) → exhaust. The chambers are fed in series (also a good test of the sensors, since B gets A's water), all lines in 6 mm low-permeation tube; the flow controller, the first sensor and the bubbler stand on a table. No dryer: most of the water comes in through the mylar windows. Gas (gas/GAS_STUDY.md §10–12, 26–27 Nov): the chambers have held 1200 V on the drift, so the two non-flammable premixes in the CERN store bracket the choice at 1000–1200 V: Ar/CO₂/iC₄H₁₀ 93/5/2 (more quencher, less diffusion; named in the proposal) and Ar/CH₄/CO₂ 93/5/2 (steady v). Both need the water below 0.5 %. The budget assumes 93/5/2, 2 bottles for the run and 1 at CEA Saclay (gas check + cosmic bench). Cost study (gas/COST_STUDY.md, 8 Dec; note dylan-neff.web.cern.ch/notes/lnl-gas-cost.html): 93/5/2 is €106/m³, Ar/CO₂ 93/7 €24/m³, 92/8 €6/m³. Decided (Dylan, 8 Dec): 93/5/2 stays the baseline, Ar/CO₂ 93/7 (or 92/8) is the cheaper backup, tested in M5; the methane premix is the last fallback. Final choice after the bench test (M5).",
         detail="Non-flammable (ISO 10156): no flammable-gas file, ADR class 2.2 shipping. Bottles in the hall still need the safety file (L2). Flow high enough to flush water; the water level matters more than the mixture (GAS_STUDY.md §6). Upgrades in the line 'gasup'."),
    dict(id="gasup", part="Gas upgrades: change-over regulator, electronic flow controller, bottle gauges, parallel feeds", qty="1 set", grp="Gas & slow control", status="buy", org="purchase", src="to order",
         who="Dylan", state="to decide", need="2027-04-01", b="Gas upgrades: change-over regulator, electronic flow controller, bottle gauges, parallel feeds", place=["gas"], tasks=[],
         note="Optional (Dylan, 7 Dec): a two-inlet change-over regulator (swap bottles with the gas flowing), an electronic mass-flow controller (a very nice upgrade: set and log the flow from the PC) with its supply and flush bypass, logged bottle-pressure gauges and a needle valve + rotameter per chamber for parallel feeds. The relief bubbler moved to the needed list (7 Dec).",
         detail="planning/test_items.py gas_chg, gas_mfc, gas_mfcpsu, gas_bypass, gas_gauge, gas_rota."),
    dict(id="gaslines", part="Low-permeation gas lines, 6 mm, enough for the final experiment", qty="100 m + 25 fittings", grp="Gas & slow control", status="buy", org="purchase", src="to order",
         who="Dylan", state="to order", need="2027-04-01", b="Low-permeation gas lines", place=["gaslines"], tasks=[],
         note="Synflex-type aluminium-barrier tube, all lines 6 mm (Dylan, 7 Dec). Bought once for the final experiment (four chambers in parallel, ~80 m + 20 %); the test in series uses ~30 m. n_TOF and the SPS ran with ~1.5 % water.", detail=""),
    dict(id="slow", part="Gas sensor modules + logger (slow control Tier 1)", qty="3 modules, 1 logger", grp="Gas & slow control", status="make", org="purchase", src="our own build",
         who="Dylan", state="to make", need="2027-03-01", b="Gas and environment sensors (slow control Tier 1)", place=["sensors"], tasks=["I1", "M5"],
         note="Critical since 6 Dec: the water in the gas decides whether the chambers are stable (RISKS). Three of our gas sensor modules (water, pressure, temperature, flow): at the start, between A and B, and at the end (7 Dec). ~€1.15k with a 1.5 safety factor, and a logger.", detail="test_items.py sc_cells; x17_facility_search slow_control/SENSOR_OPTIONS.md §6."),
    dict(id="slowup", part="Hall and chamber sensors, O₂ cell, water reference", qty="1 set", grp="Gas & slow control", status="buy", org="purchase", src="to order",
         who="Dylan", state="to decide", need="2027-04-30", b="Hall and chamber sensors, O₂ cell, water reference", place=["sensors"], tasks=["I1"],
         note="Low-budget upgrade: hall T/p/RH, chamber Pt100s (optional, 7 Dec: the gas sensors read the gas temperature), a CO₂-tolerant trace-oxygen cell (a nice upgrade, not planned for now: 7 Dec), a humidity reference.", detail="x17_facility_search slow_control/SENSOR_OPTIONS.md §3, §6."),
    # --- Target & beam line
    dict(id="tgt", part="Li target films (pressed on Cu)", qty="several", grp="Target & beam line", status="make", org="INFN / LNL", src="LNL CN target laboratory",
         who="Pierfrancesco", state="to make", need="2027-06-01", place=["target"], tasks=["T1", "T2"],
         note="LNL rolls Li to 10–20 µm in an Ar glovebox and presses it onto Cu. 10–12 µm recommended (LiOH). Boron-free.",
         detail="A week of LiOH-conversion test on the line before the run (T2)."),
    dict(id="holder", part="Cu hemisphere target holder", qty="1", grp="Target & beam line", status="ready", org="INFN / LNL", src="LNL (already built)",
         who="Pierfrancesco", conf="agreed", state="in hand", need="2027-06-01", inv=["cu_hemi"], place=["target"], tasks=["T1"],
         note="Already built, so the baseline (Dylan, 19 Nov): R 11 mm, 300 µm, Cu rim, on the grey flange (Geant4 dome300, runs L10 + L18). Not the Cu ogive of the 27 Oct sketch, which the 19 Nov two-arm numbers used by mistake. A flat Al end cap at 45° would be lighter.",
         detail="Confirm it fits the CN line end (question for Pierfrancesco)."),
    dict(id="line", part="CN beam line end + floor space", qty="~1.5 × 1.5 m", grp="Target & beam line", status="borrow", org="INFN / LNL", src="LNL Accelerator Division",
         who="Pierfrancesco", state="to ask", need="2027-06-14", place=["beamline"], tasks=["P2", "L3"],
         note="A line ending in ~1.5 × 1.5 m of open floor, beam height, cable path to the control room.", detail="CN (25 Nov: AN2000 probably not available). Full current only on the small-angle lines (−15°, 0°, +15°); larger angles can drop to 30 %. Working days, mainly daytime."),
    dict(id="stand", part="Two-arm stand: the n_TOF arm frame on its side, on a new base", qty="1", grp="Target & beam line", status="decide", org="INFN / LNL",
         src="the n_TOF frame as it is (assumed: Dylan, 10 Dec) + two trestles we build", who="Dylan / Pierfrancesco", state="to decide", need="2027-05-17", b="Two-arm stand and arm frames",
         inv=["ntof_frame", "ls_holders"], place=["stand"], tasks=["L3", "R3"],
         note="Dylan, 7 Dec: reuse the n_TOF mechanics. Working assumption (Dylan, 10 Dec): the n_TOF frame comes to LNL as it is, still assembled with its four SiPM "
              "wall planes, and all of Stephan's Bosch order comes too. The frame is an aluminium profile box with four arm slots around the beam, and it held the windows at "
              "±204 mm, as this test needs. On its side, on two new trestles, the beam is horizontal at 1.2 m. The arms sit left and right for the beam days; the other two "
              "slots keep their wall planes, probably without their bars (Dylan, 10 Dec: remove those walls but keep the mechanics if possible; otherwise leave them in and do not read them out). For the cosmic nights the whole frame is turned by 90° with the arms in it (Dylan, 8 Dec), so the arms, cables and gas lines stay "
              "mounted. How it is lifted and turned is to ask. Concept, clash check and parts list: mechanics/STAND_REUSE.md.",
         detail="The arms' CAD came on 10 Dec (mechanics/CAD_INVENTORY.md §2.1): the frame's corner posts are 55 mm profile 68 cm over, 78 cm long. The CAD has no end "
                "squares, but the frame has them: all its profiles were joined with L brackets at the corners (Dylan, 10 Dec; the photos of 10 and 22 Jul show the "
                "square at the short end). The model takes the squares on the ends of the posts, of the posts' 55 mm profile (a guess). At LNL the long end points "
                "downstream (posts from −31 to +47.5 cm, squares at −31 to −36.5 and +47.5 to +53 cm): upstream the line's pumping branch hangs below the axis at "
                "43–53 cm, where the long end's square would be. So the liquid's PMTs pass 3–4 cm outside the posts with the liquid where planned (37.4 cm, 55 × 55 cm), "
                "and the only new mechanics are two A-frame trestles of 45 × 45 profile under the end squares, the frame on Al saddle blocks so that the rails pass "
                "under the bottom wall's summing boards: CHF ~1.2k (~€1.3k), guessed prices. The liquid holders and the plastics' mounts come from Stephan's June 2026 "
                "Bosch 30 × 30 order (23.2 m of profile in 42 cut pieces, 150 brackets, 10 sets of 4 fixing brackets; inventory ls_holders; "
                "correspondence/2026-06-22_aune_bosch_order.md). In the cosmic position the upstream trestle passes 6 mm from the 2-bar liquid's housing and 16 mm "
                "from the 3-bar liquid's acrylic (its housing, a guess, must stay within 1 cm of the bars at that end). The passive mechanics are in Geant4 as an "
                "option (MX17_Full_Geant --mechanics), in the n_TOF orientation (long end upstream)."),
    dict(id="gmon", part="γ-yield monitor: PF's BaF₂, 2 cm thick (baseline, in the proposal 27 Nov); a NaI(Tl) ≥ 3″×3″ if he finds one", qty="1", grp="Target & beam line", status="borrow", org="INFN / LNL", src="Pierfrancesco: a 2 cm BaF₂, or a NaI(Tl) if not too thick (26 Nov). Either works as a γ₀ counter; a NaI ≥ 3″×3″ is better (slot1_feasibility/GAMMA_MONITOR.md, 27 Nov)",
         who="Pierfrancesco", state="to ask", need="2027-06-01", place=["target"], tasks=["I3"],
         note="Normalises every pair rate (γ₀ above a few MeV), gives the film thickness from the γ₀ yield per µC at 1.10 MeV / 441 keV, and the 478 keV PIGE line. BaF₂ 2 cm at ~20 cm, axis horizontal (cosmic muons out of the window), away from the arms: ~7 γ₀/s at 1.10 MeV, ~40/s at 441 keV, ~2.4×10⁴/s of 478 keV (dead-time correction). It cannot separate 17.64 from 18.15 MeV. Hand estimates, slot1_feasibility/GAMMA_MONITOR.md (27 Nov); Geant4 model of the crystal to do.",
         detail="One spare digitizer channel."),
    # --- Logistics
    dict(id="ship", part="Shipping CEA / CERN → LNL and back: CEA shuttle to CERN, then two van trips driven by Dylan (8 Dec)", qty="4 shipments + 2 trips", grp="Logistics", status="buy", org="purchase", src="CEA Saclay → CERN shuttle; automatic van hired near LNL, or an LNL / INFN van (ask)",
         who="Dylan", state="to decide", need="2027-06-01", b="Shipping CEA/CERN → LNL and back", place=[], tasks=["I2"],
         note="The DREAM rack, the chambers, the n_TOF frame, LV, NIM modules, LEMO cables and small items; not the gas bottles. Saclay → CERN by the CEA shuttle (2 shipments, ~€100 each); Dylan drives a van LNL → CERN → LNL (one night near CERN), and the same trip back after the run.", detail="Estimate: shuttle, hire, fuel, tolls and two nights (item list, line 'ship')."),
    dict(id="mission", part="Stephan's mission to LNL (INFN pays): installation and beam, 20 days in two trips by plane", qty="1 person", grp="Logistics", status="buy", org="INFN / LNL", src="INFN mission funds (ask which)",
         who="Pierfrancesco / Stephan", state="to ask", need="2027-05-01", b="Stephan's mission to LNL (INFN pays): meals, lodging, flights", place=[], tasks=["I2"],
         note="Fly in for the installation (13–18 Jun) and again for the beam and the teardown (4–17 Jul).", detail="Estimate (item list, line 'mission_cea')."),
]

# ----------------------------------------------------------------------------------------------
# Slot-1 cash budget, for our planning (not needed in the proposal). Tiers (Dylan, 18 Nov):
#   need = critical for the test; low = low-budget upgrade; high = high-budget upgrade, toward the final
#   measurement; loan = only if that loan falls through. 19 Nov (Dylan): new drift windows are a low-budget
#   upgrade, the repair of B's drift window stays critical.
# (central EUR, low, high, basis). Scaled from x17_facility_search/budget/items.py (2026-11-17).
TIERS = [
    dict(id="need", name="Critical for the test"),
    dict(id="low", name="Low-budget upgrade"),
    dict(id="high", name="High-budget upgrade (toward the final measurement)"),
    dict(id="loan", name="Only if a loan falls through"),
]
BUDGET = [
    dict(item="Repair B's drift window", c=300, lo=0, hi=1000, basis="items.py driftfix (guess)", tier="need"),
    dict(item="Gas: premix bottles (run and bench test), relief bubbler, leak kit", c=3000, lo=2000, hi=4500, basis="items.py gas", tier="need"),
    dict(item="Gas upgrades: change-over regulator, electronic flow controller, bottle gauges, parallel feeds", c=0, lo=0, hi=0, basis="", tier="low"),
    dict(item="CERN pool rental fee: 5 N1081B, N93B, FIFOs, a NIM bin, γ-monitor digitizer", c=560, lo=520, hi=1300, basis="CERN epool catalogue monthly fees (read 25 Nov 2026): 2 × N1081B 70.30 + N93B 14.96 + 4 × 428F 14.76 + NIM bin UEN01 12.18 + 300 W PS UEP22M 27.40 + fan tray 6.09 = 260 CHF/month (the LV, 24.88, dropped 15 Dec: we have our own Delta SM 15-100); × 2 months (the LNL run, Dylan 25 Nov) × 1.07 €/CHF. Low: 3 FIFOs; high: 2 bins and 4 months (also the June–July cosmic test). Whether the modules may go to LNL is still to ask", tier="need"),
    dict(item="Liquid calorimeter: acrylic bars, wrap, housings, filling kit, trays, prototype bar", c=2500, lo=1000, hi=5000, basis="guess, no quote (cast PMMA, polished, bonded; LNL workshop or a supplier); liquid/LIQUID_PLAN.md §5, §7", tier="need"),
    dict(item="Shipping CEA/CERN → LNL and back", c=2000, lo=1000, hi=4000, basis="guess", tier="need"),
    dict(item="Stephan's mission to LNL (INFN pays): meals, lodging, flights", c=0, lo=0, hi=0, basis="", tier="need"),
    dict(item="New aluminised-mylar drift windows, A and B", c=1250, lo=500, hi=2500, basis="items.py windows €2.5k for 4, × 2/4", tier="low"),
    dict(item="Low-permeation gas lines", c=400, lo=250, hi=700, basis="items.py gaslines; critical since 26 Nov (gas/GAS_STUDY.md §8)", tier="need"),
    dict(item="Gas and environment sensors (slow control Tier 1)", c=2500, lo=2000, hi=3200, basis="items.py slowctl", tier="need"),
    dict(item="Hall and chamber sensors, O₂ cell, water reference", c=1500, lo=1200, hi=2000, basis="slow_control/SENSOR_OPTIONS.md", tier="low"),
    dict(item="Two-arm stand and arm frames", c=6500, lo=2500, hi=12500, basis="items.py mech, frames", tier="need"),
    dict(item="If no HV loan from LNL: DT1471ET (Micromegas) + 3 × N1470 (PMTs)", c=20600, lo=20600, hi=20600, basis="CAEN offer", tier="loan"),
    dict(item="50 Ω resistive splitters for the 20 wall outputs (instead of Ts)", c=800, lo=200, hi=1700, basis="items.py splitters: 20 × €10–84; n_TOF's Ts do the job for the test", tier="low"),
    dict(item="Switched PDU (remote power switch)", c=290, lo=290, hi=400, basis="items.py pdu", tier="low"),
    dict(item="4 CERN M1 cards for B (B runs its Italian M1s for the test)", c=8000, lo=6000, hi=10000, basis="items.py m1: 12 cards €24k → €2k/card", tier="high"),
    dict(item="If no LNL digitizer loan: 4 × DT5730SB (32 ch) rented from the CERN pool", c=1100, lo=800, hi=2200, basis="epool CEP-0579, 124.38 CHF/month each, 5 in stock (25 Nov 2026); 2 months × 1.07 €/CHF; low 3 units (24 ch), high 4 months. If the pool cannot lend off site: V1742 €9,500 (CAEN offer 26OFC.01101)", tier="loan"),
    dict(item="If no N1081B rental: 5 × N1081B", c=13960, lo=13960, hi=13960, basis="CAEN offer, €6,980 each", tier="loan"),
    dict(item="If no FIFO rental: 3 × CAEN N625", c=6870, lo=6870, hi=6870, basis="CAEN offer, €2,290 each", tier="loan"),
    dict(item="If no NIM bin rental: 1 × CAEN NIM8303", c=5110, lo=4390, hi=5110, basis="CAEN offer €5,110 (12 slots); GANIL tender €4,390", tier="loan"),
    dict(item="If no n_TOF LEMO loan: ~150 LEMO cables, 21 Ts, terminators, adapters", c=5000, lo=3300, hi=6800, basis="items.py splitters: LEMO 00 cable €25–49 made up; T €12–30; LEMO↔BNC adapter €15–40", tier="loan"),
    dict(item="If no VME crate: VME64x tower + bridge from the CERN pool", c=250, lo=0, hi=450, basis="epool (25 Nov 2026): Schroff 7-slot VME64x tower CEP-0542 32.45 + V3718 bridge CEP-0606 73.55 CHF/month, × 2–4 months; none needed with desktop digitizers. To buy: VME8004B + A4818 €4,760 (CAEN offer)", tier="loan"),
    dict(item="If no dual timer: N93B", c=2720, lo=2720, hi=2720, basis="CAEN offer", tier="loan"),
    dict(item="If the PMTs must be bought: 8 fast 2″ PMTs + bases", c=12000, lo=6000, hi=24000, basis="guess; Hamamatsu Italia scale", tier="loan"),
]

# ----------------------------------------------------------------------------------------------
# Open questions, by who answers.
QUESTIONS = [
    dict(who="Pierfrancesco", q="Answered 26 Nov: the CN can run 24/24, weekends included. We count beam days of 18 h of CN beam (27 Nov; 26 Nov: 24 h at 80 % = 19.2 h): 8 beam days = 144 h, 106 h (5.9 beam days) at 1.10 MeV with the arms opposite: 2.8 × R(ATOMKI) (was 4.3 × for 8 working days of 8 h). Still open: which CN line (−15°, 0°, +15°)? PF did not answer that one."),
    dict(who="Pierfrancesco", q="Can the CN give more than 1 µA at 1.10 MeV? The beam sheet says 1 µA at 0.8–2 MeV; the CN paper's ~4 µA limit is set by neutrons, and ⁷Li(p,n) makes none below 1.88 MeV. In the 5.9 beam days at 1.10 MeV, 4 µA would bring the limit from 2.8 to ~1.35 × R(ATOMKI), below MEG II (2.07 ×; scaled from the L19 4 µA fit, CN_BEAM.md §3). 26 Nov: PF says the spot is smaller than 5 mm FWHM ('5 mm diameter is even more than the FWHM'), so our σ = 2 mm Gaussian is conservative; the current itself not yet answered."),
    dict(who="Pierfrancesco", q="Target for the run: pressed Li on Cu in the existing Cu hemisphere, as in the proposal: confirm it fits the CN line end?"),
    dict(who="Pierfrancesco", q="Stand along the beam. Partly answered 10 Dec (Dylan): the frame comes as it is, and all its profiles were joined with L brackets at the corners, so it has its own end squares (not in the CAD). At LNL its long end points downstream, and the short end's square sits 31–36.5 cm upstream of the target, clear of the line's pumping branch (43–53 cm in your photo of 26 Oct) and of the grey cabinet. New from Dylan's photos (10 Dec evening, mechanics/STAND_REUSE.md §7): at EAR2 the frame is a floor-standing tower, ~1.6–2 m tall (photo estimate), whose posts look continuous from the floor to the square above the arms, with two more squares below the arms; the CAD's posts stop 78 cm long, at the first square below the arms. How long are the posts, and does the part below the arms come off (or can 4 posts of 78 cm be swapped in)? Left on, on its side the frame would reach ~1.4 m downstream of the target, past the γ monitor's floor stand (a cross member must not land 55–89 cm downstream). Still to ask: the profile of the end squares (55 mm as the posts?), the frame's mass with the four walls (for the 90° turn), and a measure of the line upstream of the target: on the model (photo, ±20 %) the short end's square and trestle pass ~7 cm from the pump cross, and the bottom wall's summing boards ~3 cm from the pumping branch. (mechanics/STAND_REUSE.md §4)"),
    dict(who="Stephan", q="Mounting stock for LNL (10 Dec): your June 2026 Bosch 30 × 30 order (New Ingenia OC26-0450: 8 × 800, 16 × 600, 16 × 200, 2 × 2000 mm, 110 + 40 brackets, 10 sets of fixing brackets) went into the n_TOF holders of the liquid cans and plastics. Where is it now (Dylan, 10 Dec: unknown, probably taken apart), and how much was left over? Did the 60 M6 rectangular nuts come (the offer lists 60 more brackets in their place; Dylan does not know)? Dylan, 10 Dec: yes, all of it can go to LNL, and the plan now assumes we have all of it (liquid holders and plastic mounts cut from it). (correspondence/2026-06-22_aune_bosch_order.md)"),
    dict(who="Pierfrancesco", q="Stand (Dylan, 7 Dec: reuse the n_TOF frame on its side, the whole frame turned by 90° with the arms between the cosmic and beam positions (8 Dec), mechanics/STAND_REUSE.md). Can the n_TOF frame and its chamber brackets come to LNL, and who owns them (INFN Roma)? 10 Dec (Dylan): working assumption, the frame comes as it is, still assembled with its four SiPM wall planes; the owner's agreement is still to get. Please resend the 3D files of 30 Mar 2026 (WeTransfer 'x17-x4-22-07-25 singolo step', expired 2 Apr): we have no CAD of the frame. 8 Dec: PF will send them again (correspondence/2026-12-08_mastinu_budget_answers.md). 10 Dec: received (the four arms, SiPM wall planes and brackets; box 650 mm along the beam, 690 × 690 mm across; mechanics/CAD_INVENTORY.md §2.1), but the outer profile frame is not in it, apart from two 55 mm corner posts that sit inside the box's corners (284–339 mm from the beam, not ~400 mm; 3D view https://dylan-neff.web.cern.ch/notes/ntof-apparatus-3d.html). Is the outer frame in another file? Until then, its outer size and profile by tape measure."),
    dict(who="Gervino", q="Raw PVT plates (11 Dec): the TNE quote you asked for decides the calorimeter (S15, liquid/CELL_DESIGN.md §11c). We need 2 (slot 1) and later 4 plates of 64 × 58 × 5 cm (EJ-200 class or equivalent; size from run R12n, 13 Dec), polished edges for a PMT at each end; four plates are ~74 L of plastic. Price per plate, delivery time, and whether they can be cut from 60 × 203 × 5 cm cast sheet (three plates per sheet)? Our planning price: €0.064/cm³ (Pierfrancesco) to €0.26/cm³ (TNE milled EJ-200)."),
    dict(who="Pierfrancesco", q="Liquid scintillator: 70 L (PF, 26 Nov). 8 Dec: PF confirms the fluors are in it, so the weak n_TOF light was the can walls, not missing fluors. Still open: the exact recipe (LAB + 2.5 g/L PPO + 3 mg/L bis-MSB)? Where is it now, and how much sat in the n_TOF cans since July? Was it bubbled with nitrogen, stored dark? Can the German group supply ~30 L more of the same batch for four arms? Who can build acrylic bars (LNL workshop)? How many PMTs (2″ or 3″) can you find? Who can build a cast-acrylic cell 58 × 58 × 5 cm with a 4 mm window on 5 ribs (LNL workshop)? The plan since 11 Dec (liquid/CELL_DESIGN.md §11c): one 5 cm calorimeter per arm, either such a LAB cell (option A, four cells use ~67 L) or a PVT plate (option B). Before: 8 cm deep acrylic bars."),
    dict(who="Pierfrancesco", q="The holder thesis: when would a student start, and could a lighter end piece exist before the June–July 2027 run?"),
    dict(who="Pierfrancesco", q="γ-yield monitor: PF (26 Nov) has a BaF₂, 2 cm thick, or can get a NaI(Tl) if it need not be too thick; he asks the γ energies. Answer him: 17.64 and 18.15 MeV counted above ~5 MeV (the γ₀ yield) and 478 keV at 1.10 MeV (Li content, PIGE). The proposal uses his BaF₂ (27 Nov); a NaI ≥ 3″×3″ would be better (6× the rate, partial γ₀/γ₁ separation), GAMMA_MONITOR.md. Still ask: the BaF₂ diameter and PMT, the NaI size, a free digitizer channel, and how the current is measured on the closed target (the yield per µC is the LiOH alarm)."),
    dict(who="Pierfrancesco", q="Li films (LI_THICKNESS.md, 25 Nov): can LNL measure each film's thickness and uniformity before the run (RBS / NRA / PIGE at a few spots, or weighing)? How long does a film change take on the CN line, and how many spare films can we have?"),
    dict(who="Pierfrancesco", q="'Commission II': which INFN commission, and when must the request be in? Results before that date?"),
    dict(who="LNL Accelerator Division", q="A CN line (−15°, 0° or +15°, for the full current) ending in ~1.5 × 1.5 m of free floor; beam height; 1 µA at 1.10 MeV? (Spot: PF 26 Nov, FWHM below 5 mm.)"),
    dict(who="LNL Accelerator Division", q="Answered 26 Nov (PF): the CN runs 24/24 including weekends. The plan counts beam days of 18 h of beam (safety factor, Dylan). Confirm the shift / access rules for night running."),
    dict(who="LNL Accelerator Division", q="H₂⁺ from the CN source at 0.883 MV (two 0.441 MeV protons), up to 0.5 µA? 26 Nov: PF says a small D⁺ contamination is possible and he will ask the machine people for a number. The 441 keV calibration depends on H₂⁺; the proposal does not. 3 Dec (PF, proposal review): the CN can provide H₂⁺, but 0.883 MV is at the limit of the machine, so it must be tested; a one-day test on the 15° line is already planned (also for the D⁺ content)."),
    dict(who="Pierfrancesco", q="Answered 25 Nov: the call allocates 20 Feb – 30 Jul 2027 (the call page prints 2026, a typo), so we aim for June or July 2027 (proposal changed). Still to ask: does LNL prefer June or July for the CN, and what happens if we are not ready by July (the next period, autumn 2027)?"),
    dict(who="LNL Accelerator Division", q="Gas: we plan a non-flammable argon premix from the CERN store (Ar/CO₂/iC₄H₁₀ 93/5/2, or Ar/CH₄/CO₂ 93/5/2; ISO 10156 non-flammable). Does LNL agree with the classification, what does it need for bottles in the hall (storage, exhaust, O₂ monitor), and does LNL stock argon premixes? 8 Dec (PF): pure gases are cheap at LNL, custom mixtures usually expensive; LNL has some pressure reducers, and he asks which one we need (the argon fitting?): to answer."),
    dict(who="Pierfrancesco / LNL director", q="DREAM loan agreement (liability cover, the full system valued at €72k): has Pierfrancesco asked the LNL director to sign it? 9 Dec, Gigi Cosentino: he believes and hopes the director will sign (correspondence/2026-12-09_cosentino_go_ahead.md)."),
    dict(who="CEA (Stephan, DREAM)", q="Repair B's drift window in February 2027, as the proposal says (and 2 new windows, if cheap)? Lend 4 FEUs + TCM for Mar–Jul 2027?"),
    dict(who="CEA (Stephan, DREAM)", q="Can he come to LNL for the installation (13–18 June 2027) and the beam (4–17 July), flying both trips? Can the CEA shuttle take the DREAM rack and the chambers to CERN (Prévessin if possible) and back, and on which dates? (8 Dec, PF: with an INFN contract Dylan can in principle rent a van and drive it.)"),
    dict(who="Pierfrancesco", q="INFN pays Stephan's mission (~€3.6k, 20 days): which fund, documented costs or a daily allowance, and are there rooms in the LNL guest house in June–July?"),
    dict(who="Ciro (SiPM wall cards)", q="Answered 15 Dec: he sent the schematic and the board drawing. 12 bar ends in, 3 outputs of 4 bar ends each, +12 V and the bias, ENABLE left unplugged at LNL (MX17_Documentation/sipm_wall/summing_board/README.md). Still to ask: the KiCad or Gerber files in case we need more boards, and the SiPM model."),
    dict(who="CERN electronics pool", q="Can rented modules go to LNL for ~2 months (mid-June to mid-August 2027): 2 × N1081B, the N93B, 3–4 linear FIFOs, and a NIM bin (and digitizers, if LNL has none)? Catalogue fees ~260 CHF/month for the set (epool, 25 Nov 2026)."),
    dict(who="n_TOF", q="Lend the LEMO cables (~60 × 16 ns, 60 × 5 ns, 20 × 2 ns, 20 × 1 ns) and ~30 LEMO Ts for Mar–Jul 2027, returned after the run?"),
    dict(who="CEA (Stephan, DREAM)", q="Can 4 FEUs + 32 cables (with their TCM links) come out of the common pool for Mar–Jul 2027? Does the DREAM rack's NIM supply give 7.5 A at 12 V for 5 N1081Bs?"),
    dict(who="Carlo Gustavino", q="V2495 from LNGS (his e-mail of 11 Dec, correspondence/2026-12-11_gustavino_daq_fee.md; our view: daq/APV25_VS_DREAM.md, the MM readout tab): who at LNGS holds it, and can it come to LNL from April to July 2027 as the fallback for the N1081B rental? Does the LNGS FEE card come with it and take analog inputs (our summed walls, the PMTs), or which discriminators would feed it? A firmware to start from? For the record: the most APV25 samples per trigger in the JLab system. Answer him too: 10 channels per wall, yes (8 PMTs, 12 with 3 liquid bars per arm); 25 ns sampling, no (the APV25 window ~0.7 µs is shorter than our 1–1.8 µs drift), so we keep DREAM."),
    dict(who="CAEN", q="A test loan of a V1742 or 2 × V1730 + 2 N1081B for the run (Pierfrancesco's suggestion)?"),
    dict(who="LNL ⁸Be group (Marchi)", q="Status of their 2023–24 AN2000 data; is a joint or complementary run welcome; is the AN2000 room free?"),
    dict(who="Plastics lender", q="Can we borrow all 8 small plastics and their 8 PMTs again (or which PMTs fit them)?"),
]

RISKS = [
    dict(r="Drift cathodes do not hold the field the gas needs (A sparked at 800 V at n_TOF), or water in the gas above 0.5 %", l="med", i="med",
         m="The chambers held 1200 V on the drift in June–July 2026 (GAS_STUDY.md §11); at n_TOF the drift discharged only in the least quenched gas (95/5), so we keep ≥ 5 % quencher and test the drift to 1200 V on the bench in each candidate (M5). At 700 V (the old design limit) the store premixes are too slow. Low-permeation lines and the gas sensors (water at the start, between the chambers and at the end) are critical; no dryer, since most of the water comes in through the mylar windows (7 Dec): above 0.5 % water no gas keeps v steady, so v is then calibrated in situ from the cathode edge of the drift-time distribution."),
    dict(r="Micromegas B not repaired in time", l="low", i="high",
         m="Likely just an electrical connection on the drift (Dylan, 19 Nov). A is ready now; C re-bulk as the spare; one-arm-plus-scintillator fallback still gives the 441 keV and background programme."),
    dict(r="DREAM not available in Mar–Jul 2027 (CEA's own use)", l="med", i="high",
         m="Ask now (M2); 4 FEUs is half the system; fix dates with CEA before the PAC talk."),
    dict(r="Too few digitizer channels", l="low", i="med",
         m="Two arms need ~24, PM can find 10–20; CAEN loan; ganged walls keep it at 10 per wall (all 20 bars, 4 per output)."),
    dict(r="No H₂⁺ beam on the CN, so no 441 keV calibration", l="med", i="med",
         m="3 Dec (PF): the CN can provide it but 0.883 MV is at its limit; a one-day test on the 15° line is planned. Without it the H₂⁺ day is also at 1.10 MeV (the request stays 9 beam days). The energy scale then comes from the 18.15 MeV pairs; the run loses its transition without an expected anomaly, the in-beam film thickness from the 1.10 MeV / 441 keV yield ratio (fallback: 478 keV PIGE, T4) and the direct test of the holder's opposite-arm conversions at 17.64 MeV (a third of the 441 keV pairs, R14)."),
    dict(r="CN gives fewer beam hours than assumed (18 h per beam day) or a shorter block", l="low", i="med",
         m="PF (26 Nov): the CN can run 24/24 incl. weekends; the plan already counts 18 h of beam per day (75 %) as a safety factor. 9 beam days (8 + the energy calibration, PF 3 Dec) give 106 h at 1.10 MeV: 2.8 × R(ATOMKI) (L19). The reach scales as the square root of the hours: at 8 h per working day (the old assumption) it would be 4.3 ×."),
    dict(r="The built Cu hemisphere limits the physics reach", l="high", i="high",
         m="Simulated (sim2arm; external conversions from run L19, 26 Nov): with the hemisphere's 300 µm wall five days give 2.7 × R(ATOMKI) (liquid working), above MEG II's limit, and the run's 5.9 beam days give 2.8 ×; the holder's conversions are signal-like. A lighter Al end piece (Al ogive + Cu liner) gives 0.9–1.2 × in five days (Geant4, R10, 25 Nov; its conversions rest on 2 MC events: R13). Ask PF whether one can be made (T1); otherwise sell the run as the feasibility test it is."),
    dict(r="Cosmic veto weaker than simulated (σ_t > 0.4 ns, segments worse than 3°)", l="med", i="med",
         m="n_TOF beam-off muons: σ_t 0.52–0.64 ns per arm (19 Nov). Horizontal pair for the beam days: its days barely depend on σ_t (17.4 d with no TOF, 17.7 at any σ_t; sim2arm tof_scan); the vertical pair goes 17.1 → 18.7 d from 0.3 to 0.7 ns. R4 with the LNL readout."),
    dict(r="Calorimeter (LAB cell or PVT plate) not built in time, or PMTs not found", l="med", i="med",
         m="The proposal's rates assume the plastics followed by a liquid calorimeter at its design response (2.8 × R(ATOMKI) in the 5.9 beam days at 1.10 MeV); without it 4.8 ×, the run stays a test and calibration run. Ask now (S8, S15); the plastics' 8 × 2″ PMTs are enough for one cell or plate per arm with a PMT at each end (4 PMTs for two arms). Option B (PVT plate) has no liquid handling and is the faster build if bought in time. The n_TOF cans are no fallback: ~1 pe/MeV (liquid/LIQUID_PLAN.md §2)."),
    dict(r="Li film degrades (LiOH) under beam", l="med", i="med",
         m="10–12 µm films; γ-yield monitor each day; a spare film; a week's conversion test before the run."),
    dict(r="Li film thickness and homogeneity known only to ~50 % (whatever film is made)", l="high", i="med",
         m="slot1_feasibility/LI_THICKNESS.md (25 Nov): the γ rate follows the mean thickness, so the run's limit (5.9 beam days at 1.10 MeV) spans 4.5 × (0.5 × 11 µm) to 2.4 × (1.5 ×) around 2.8 × R(ATOMKI) (scaled to 18 h beam days) (with the L19 external conversions); an uneven film with the right mean costs 3–18 % in days. The danger is unevenness plus LiOH: thick spots reach 441 keV (36 % of γ₀ from 17.64 MeV at ±50 % spread and half the Li converted; days × 2.3–3.7). Measure the film on day 1 (γ₀ yield ratio 1.10 MeV / 441 keV, which does not depend on the film; 478 keV PIGE), watch 17.64/18.15 with the γ monitor, bring spare films, map films by IBA before the run if LNL can. R stays normalised to the γ monitor, so the thickness changes only the statistics."),
    dict(r="Machine-future decision (one machine to replace AN2000 + CN)", l="low", i="high",
         m="Run in 2027 is unaffected; follow the decision (x17_facility_search/lnl/NOTE_CN_AN2000_REPLACEMENT.md)."),
    dict(r="Not ready by July: only ~5 months from the PAC (late Jan) to the end of the allocation period (30 Jul 2027)", l="med", i="high",
         m="Moved from H2 2027 to June–July on 25 Nov (the call covers 20 Feb – 30 Jul). Go/no-go on cosmics by 14 May; B's window and the DREAM loan asked before the PAC (M1, M2); the hardware asks go out in December. If the go/no-go fails, ask LNL to move the 9 days to the next period (autumn 2027, after the August closure)."),
]

# The proposal itself: structure, from https://www.lnl.infn.it/en/details-for-submissions/ (read 2026-11-18).
PROPOSAL = dict(
    rules=[
        "Use the LNL templates (abstract + body, LaTeX or Word); submit PDF only. Abstract: one page (not counted in the body)",
        "Abstract fields: title, accelerator, set-up, spokesperson(s), GLIMOS, all authors + affiliations, short summary",
        "Body: max 5 pages per the LNL submission page ('strictly'; the template text says 4; re-read 25 Nov), 12 pt, tables + figures + references included. We use 5 since 27 Nov",
        "Template sections: Scientific Motivation / Proposed Experiment / Rate Estimates and Beam Time Request; the request lists beam (ion, intensity, energy, pulsed or continuous), target (isotope, thickness, backing), set-up, days; figure captions below, table captions above",
        "Allocation period of this call: 20 Feb – 30 Jul 2027 (call page, read 25 Nov; it prints 2026)",
        "Body must contain: scientific motivation; technical details (instrumentation, quantities measured, precision); beam days from count-rate estimates",
        "Online: Beam Time Request, then the Targets Request Form; keep the confirmation e-mail (password)",
        "Needs an active INFN-AAI account with 'Risorse IT'",
        "Internal LNL technical review before the PAC (beam, target, set-up readiness, radioprotection, safety); issues sent ~7 days before",
        "Possible oral presentation: 12 min + 8 min discussion, hybrid",
    ],
    sections=[
        dict(id="abs", name="Abstract page (with the beam request table)", status="draft", pages=1, owner="Dylan"),
        dict(id="mot", name="1. Scientific Motivation", status="draft", pages=0.6, owner="Dylan"),
        dict(id="exp", name="2. Proposed Experiment (apparatus, target, the three measurements; Figs. 1–2)", status="draft", pages=2.0, owner="Dylan"),
        dict(id="beam", name="3. Rate Estimates and Beam Time Request (Table I, Fig. 3, the request, readiness and safety)", status="draft", pages=1.2, owner="Dylan"),
        dict(id="ref", name="References", status="draft", pages=0.2, owner="Dylan"),
    ],
)

# Physics Run (was "slot 2"): the four-arm physics experiment. Rewritten 16 Dec 2026 when the feasibility page was merged
# into the item page; numbers from liquid/CELL_DESIGN.md §11c-d (R12n), lifetime/X17_LIFETIME_PLAN.md §6.1, §7.1 (R17, R18),
# sim2arm/R10_AL_OGIVE.md, thick_plastics/PLATE_SIZE.md, proposal Fig. 4 and x17_facility_search budget/README.md (25 Nov).
SLOT2 = dict(
    name="Physics Run: the four-arm X17 measurement at LNL",
    aim="The physics run that the Test Run prepares: a 3σ test of the ATOMKI ratio R(ATOMKI) in ⁸Be at 1.10 MeV, with four MX17 arms "
        "and a calorimeter behind each wall. The Test Run measures the inputs of its reach first.",
    when="Proposal to the next LNL PAC (est. late 2027, task F2), with the results of the Test Run; beam in 2028 (est.)",
    setup=[
        "Four arms: A and B from the Test Run, C and D re-bulked; new drift windows on all four",
        "One calorimeter per arm behind the SiPM wall, the same unit as in the Test Run (baseline of 11 Dec): a PVT plate 64 × 58 × 5 cm "
        "(option B, preferred) or a LAB cell 64 × 58 × 4.5 cm from our 70 L of liquid (option A). The TNE plate quote decides (S15; liquid/CELL_DESIGN.md §11c)",
        "A lighter target holder if one can be made (Al ogive + Cu liner instead of the built Cu hemisphere; PF has asked for an engineering thesis, T1). "
        "Li films of 10–12 µm, thinner (5–10 µm) for the off-resonance points",
        "SiPM walls read per bar end (FERS, 160 channels) in the Upgrade budget, ganged by 4 in Self-sufficient; our own trigger and DAQ "
        "(x17_facility_search daq_trigger/PLAN.md); DREAM still on loan from CEA; new CERN M1 cards (price asked at CERN on 16 Dec)",
    ],
    programme=[
        "441 keV calibration (17.64 MeV, no anomaly expected)",
        "3σ test of R(ATOMKI) at 1.10 MeV, then 0.80 and 1.225 MeV off resonance (clean points need 5–10 µm films)",
        "The X17 lifetime (ATOMKI, Dec 2026: τ = 4.9 ± 1.2 ps): with the Cu hemisphere, if τ = 4.9 ps the prompt decay could be excluded at 3σ "
        "in about 80 live days (peak-shape method, R18; lifetime/X17_LIFETIME_PLAN.md §7.1). The Al holder cannot do this, since its prompt peak is already sharp",
    ],
    road=[
        dict(sec="The road of the submitted proposal (Fig. 4, 27 Nov): each step adds one change"),
        dict(what="Two arms as in the test (built Cu hemisphere, plastics + liquid calorimeter at design response)", days="260", basis="Geant4 (L19)"),
        dict(what="+ the lighter Al holder (Al ogive + Cu liner)", days="28", basis="Geant4 (R10); its external conversions rest on 2 MC events (R13)"),
        dict(what="+ four arms", days="15", basis="Geant4"),
        dict(what="+ large plastics that absorb the full lepton energy", days="~1.4", basis="scaling estimate"),
        dict(sec="The baseline calorimeter in Geant4, four arms on the built Cu hemisphere (run R12n, 13 Dec)"),
        dict(what="Four arms as they ran at n_TOF (2 small plastics per arm)", days="531", basis="Geant4 (Reach vs cost tab)"),
        dict(what="PVT plate 64 × 58 × 5 cm per arm (option B)", days="22.5", basis="Geant4 R12n, calibrated response; 66 with a poor response"),
        dict(what="LAB cell 64 × 58 × 4.5 cm per arm (option A)", days="47.9", basis="Geant4 R12n; the thin cell keeps more cosmic muons"),
    ],
    notes=[
        "Why ~20 days here and ~1.4 on the road: the road's last steps use the Al holder, R12n the Cu hemisphere that is built. "
        "In Geant4 the hemisphere's 300 µm wall costs about ×9 in days (two arms: 260 against 28 beam days, the first two steps of the road; sim2arm/R10_AL_OGIVE.md).",
        "All these days assume a prompt X17. With τ = 4.9 ps the four-arm reference row on the Cu hemisphere goes from 267 to 32 days (runs TAU1/TAU2, R17), "
        "since an X17 that decays beyond the copper gives a pair that is not scattered. The R12n calorimeters have not yet been fitted with the lifetime, "
        "so their days are probably conservative.",
        "A larger PVT plate gains at most ~14 % in days, most of it by 70 × 64 cm (toy; Geant4 run R12z to confirm; thick_plastics/PLATE_SIZE.md).",
    ],
    budget="Four-arm budget (x17_facility_search budget, update of 25 Nov): Lean €58.3k, Self-sufficient €223.3k, Upgrade €278.7k. "
           "The calorimeter adds €9k (LAB cells) to €16k (PVT plates; €30k at TNE's price) for four arms (CELL_DESIGN.md Table 12, no quote yet).",
    handover=[
        ("441 keV internal pairs: angular resolution, acceptance, energy scale (if H₂⁺ works)", "the reach of the Physics Run proposal, from data"),
        ("opening-angle distributions at 1.10 MeV against Geant4, in shape and rate", "whether the simulation behind every number of the Physics Run can be trusted"),
        ("external conversions (day 9, arms at 90°) and the same-arm pairs", "whether the lighter Al holder is needed"),
        ("cosmic rays in the window, with and without the track veto (vertical nights)", "shielding, and whether the TOF veto is needed"),
        ("arm-to-arm timing", "the TOF veto (Geant4: little gain with the horizontal pair)"),
        ("the calorimeter (plate or cell) at LNL rates: light yield, energy scale", "the same unit on four arms"),
        ("Li film: lifetime under beam, LiOH, γ-yield stability", "film thickness and holder"),
        ("trigger and singles rates against current, DREAM live time", "the four-arm trigger; whether to ask for more than 1 µA"),
    ],
)


def budget_from_items(cfg: str | None = None) -> None:
    """Take the cash of the BUDGET lines from the item list (planning/test_items.py, its default set-up).

    An item's cash goes to the BUDGET line of its HARDWARE id (`cash_hw`), its loan fallback to the 'loan' line of its `hw`.
    What has no matching line is collected in three generated lines ('Smaller items ...'), so the totals here equal the
    totals of the item list. A BUDGET line that no item feeds keeps its hand-written value and is reported.
    """
    import test_items as TI
    cfg = cfg or TI.DEFAULT_CONFIG
    byname = {b["item"]: b for b in BUDGET}
    line = {x["id"]: byname[x["b"]] for x in HARDWARE if x.get("b")}
    other = dict(need=dict(item="Smaller items of the item list, needed", tier="need"), low=dict(item="Smaller items of the item list, optional", tier="low"),
                 loan=dict(item="Loan fallbacks of the item list not in the lines above", tier="loan"))
    acc: dict[str, list] = {}

    def add(bl, c, lo, hi, name):
        a = acc.setdefault(bl["item"], [bl, 0, 0, 0, []])
        a[1] += c; a[2] += lo; a[3] += hi; a[4].append(name)

    for it in TI.K.ITEMS:
        p = it["per"][cfg]
        if not p:
            continue
        up = it["prio"] == "upgrade"
        if p["eur"] or p["hi"]:
            bl = line.get(it["cash_hw"])
            if bl is None or bl["tier"] == "loan" or (bl["tier"] == "need") == up:
                bl = other["low" if up else "need"]
            add(bl, p["eur"], p["lo"], p["hi"], it["name"])
        if p["fallback"]:
            bl = line.get(it["hw"])
            if bl is None or bl["tier"] != "loan":
                bl = other["loan"]
            add(bl, p["fallback"], p["fallback"], p["fallback"], it["name"])
    for k, o in other.items():
        if o["item"] in acc:
            BUDGET.append(o)
            HARDWARE.append(dict(id="other_" + k, part=o["item"], qty=f"{len(acc[o['item']][4])} lines", grp="Logistics", status="buy" if k != "loan" else "borrow",
                                 org="purchase", src="see the item list (Items tab)", who="Dylan", state="to order" if k != "loan" else "to ask", need="",
                                 b=o["item"], place=[], tasks=[], note="Items of the detailed list that have no line of their own here: " + "; ".join(acc[o["item"]][4]) + ".",
                                 detail="planning/test_items.py"))
    for name, (bl, c, lo, hi, names) in acc.items():
        bl.update(c=c, lo=lo, hi=hi, basis=f"item list ({TI.UPDATED}), {len(names)} line{'s' if len(names) > 1 else ''}: " + "; ".join(names) +
                  (". Before: " + bl["basis"] if bl.get("basis") else ""))
    stale = [b for b in BUDGET if b["item"] not in acc and b["c"]]
    for b in stale:  # not in the baseline set-up (e.g. the liquid with the small plastics): no cash, so the totals match the item list
        b.update(c=0, lo=0, hi=0, basis=f"not in the baseline set-up ({cfg}) of the item list. Before: " + b["basis"])
    if stale:
        print("note: BUDGET lines that the baseline set-up does not use (set to 0):", [b["item"] for b in stale])
    t = TI.totals(cfg)
    cash = sum(b["c"] for b in BUDGET if b["tier"] != "loan" and b["item"] in acc)
    assert cash == t["need"] + t["up"], (cash, t)
    assert sum(b["c"] for b in BUDGET if b["tier"] == "loan" and b["item"] in acc) == t["fb"]


def reach_rows():
    p = OUT / "two_arm_reach.csv"
    if not p.exists():
        return []
    with open(p) as f:
        return list(csv.DictReader(f))


def beam_rows():
    p = OUT / "beam_days.csv"
    if not p.exists():
        return []
    with open(p) as f:
        return list(csv.DictReader(f))


def inventory() -> dict[str, dict]:
    """The central MX17 inventory (x17_facility_search/inventory/inventory.py), by id; {} if that repo is missing."""
    d = Path.home() / "PycharmProjects" / "x17_facility_search" / "inventory"
    if not (d / "inventory.py").exists():
        print("warning: x17_facility_search/inventory not found; the page shows no owner/location")
        return {}
    import importlib.util
    spec = importlib.util.spec_from_file_location("mx17_inventory", d / "inventory.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return {k: dict(v, avail_l=m.AVAIL[v["avail"]]) for k, v in m.by_id().items()}


def hardware_rows() -> list[dict]:
    """HARDWARE with its BUDGET line merged in: cash (central EUR), lo/hi, tier; for tier 'loan' the cash is 0 and
    'fallback' is the cost if the loan falls through. Every BUDGET line must belong to exactly one item."""
    byname = {b["item"]: b for b in BUDGET}
    used = [x["b"] for x in HARDWARE if x.get("b")]
    assert sorted(used) == sorted(byname), (set(byname) ^ set(used))
    inv = inventory()
    rows = []
    for x in HARDWARE:
        assert x.get("conf", "unknown") in LOAN_CONF, (x["id"], x.get("conf"))
        r = dict(x, cash=0, fallback=0, tier="")
        if inv:
            missing = [i for i in x.get("inv", []) if i not in inv]
            assert not missing, (x["id"], missing)
            r["inv"] = [{k: inv[i][k] for k in ("id", "name", "qty", "owner", "where", "cond", "avail_l", "note")} for i in x.get("inv", [])]
        else:
            r["inv"] = []
        if x.get("b"):
            bl = byname[x["b"]]
            r.update(tier=bl["tier"], lo=bl["lo"], hi=bl["hi"], basis=bl["basis"])
            if x.get("conf"):
                bl["conf"] = x["conf"]
            r["fallback" if bl["tier"] == "loan" else "cash"] = bl["c"]
        rows.append(r)
    return rows


def main() -> None:
    import two_arm_estimates as E  # noqa: E402  (same directory)
    E.main()
    import test_items as TI  # noqa: E402  the detailed item list; it writes out/test_items.json
    TI.main()
    budget_from_items()
    import reach_cost as RC  # noqa: E402  reach against cost for a few set-ups (page tab "Reach vs cost")
    data = dict(
        updated=UPDATED, deadline=DEADLINE, pac=PAC, links=LINKS, tiers=TIERS, items_cfg=next(c["name"] for c in TI.CONFIGS if c["id"] == TI.DEFAULT_CONFIG), workstreams=WORKSTREAMS, phases=PHASES,
        milestones=MILESTONES, tasks=TASKS, hardware=hardware_rows(), budget=BUDGET, loan_conf=LOAN_CONF, questions=QUESTIONS,
        risks=RISKS, proposal=PROPOSAL, slot2=SLOT2, reach=reach_rows(), beam=beam_rows(), reach_cost=RC.data(),
        reach_model=dict(r_atomki=E.R_ATOMKI, r_megii=E.R_MEG2_90, days_on_res=E.DAYS_ON_RES, oper_eff=E.OPER_EFF,
                         beam_day_h=E.BEAM_DAY_H, run_beam_days=E.RUN_BEAM_DAYS,
                         sim_tag=E.SIM_TAG, cal_2arm_per_day=list(E.CAL_2ARM_PER_DAY)),
    )
    (OUT / "plan.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    today = date.today().isoformat()
    due = [t for t in TASKS if t["status"] != "done" and t["due"] <= "2026-12-10"]
    print(f"\nplan.json written ({len(TASKS)} tasks, {len(PHASES)} phases). Before the deadline: {len(due)} open tasks.")
    tot = {t["id"]: sum(b["c"] for b in BUDGET if b["tier"] == t["id"]) for t in TIERS}
    print("Slot-1 cash: critical €{need:.1f}k, + low upgrade €{low:.1f}k, + high upgrade €{high:.1f}k; "
          "if loans fail +€{loan:.1f}k".format(**{k: v / 1e3 for k, v in tot.items()}))
    late = [t["id"] for t in TASKS if t["status"] not in ("done",) and t["due"] < today]
    if late:
        print("Overdue:", ", ".join(late))


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(HERE))
    main()
