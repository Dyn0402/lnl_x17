# Slot 1 (LNL CN, two arms): bill of materials for the scintillators, liquid calorimeter, PMTs, target, beam-line interface, mechanics, logistics and safety

Audit of 2026-12-06. Read-only: no repo file was changed, nobody was asked anything. Every number cites its source; a
number I derived is marked **estimate** with its reasoning; a price with no source is marked **guess** or **no price**.
Prices are ex VAT, in €. The CHF → € factor 1.07 is the one `lnl_x17/planning/plan.py` BUDGET uses (line 404).

Short names for the sources used throughout:

| short name | file |
|---|---|
| plan | `~/PycharmProjects/lnl_x17/planning/plan.py` (HARDWARE l. 240–387, BUDGET l. 401–422, QUESTIONS l. 426–451, TASKS l. 97–224) |
| LP | `~/PycharmProjects/lnl_x17/liquid/LIQUID_PLAN.md` (4 Dec 2026) |
| builds | `~/PycharmProjects/lnl_x17/liquid/toy/builds.py` and `liquid/out/liquid_builds.csv` |
| LC | `~/PycharmProjects/lnl_x17/slot1_feasibility/LIQUID_CELLS.md` |
| GM | `~/PycharmProjects/lnl_x17/slot1_feasibility/GAMMA_MONITOR.md` |
| G478 | `~/PycharmProjects/lnl_x17/slot1_feasibility/GAMMA_478_ESTIMATE.md` |
| LT | `~/PycharmProjects/lnl_x17/slot1_feasibility/LI_THICKNESS.md` |
| CNB | `~/PycharmProjects/lnl_x17/slot1_feasibility/CN_BEAM.md` |
| P1 | `~/PycharmProjects/lnl_x17/slot1_feasibility/PLAN.md` |
| corr-DATE | `~/PycharmProjects/lnl_x17/correspondence/<date>_*.md` |
| STRUCT | `~/PycharmProjects/lnl_x17/proposal/STRUCTURE.md` §4 |
| FL | `~/PycharmProjects/lnl_x17/fresh_look/FRESH_LOOK.md` |
| inv | `~/PycharmProjects/x17_facility_search/inventory/inventory.py` (= INVENTORY.md, 25 Nov) |
| items | `~/PycharmProjects/x17_facility_search/budget/items.py` (item id given) |
| costs | `~/PycharmProjects/x17_facility_search/trigger_scint/costs.py` |
| TNE-Q | `~/PycharmProjects/x17_facility_search/budget/quotes/infn_torino_scint_quotes.md` (TNE / Hamamatsu offers to INFN Torino) |
| CAT | `~/PycharmProjects/x17_facility_search/budget/quotes/catalog_2026-10-30.md` (web catalogue prices) |
| CAEN-Q | CAEN offer 26OFC.01101 (2 Nov 2026), as folded into items l. 84–103 |
| MECH | `~/PycharmProjects/x17_facility_search/mechanics/BRAINSTORM.md`; masses `mechanics/out/arm_masses.csv` |
| SR | `~/PycharmProjects/x17_facility_search/daq_trigger/SIPM_READOUT.md` §1 |
| TO18 | `~/PycharmProjects/x17_facility_search/lnl/target/TARGET_OPTIONS.md` §18 (the photographed CN line) |
| TR | `~/PycharmProjects/x17_facility_search/lnl/target/TARGET_REVIEW.md` |
| FAC | `~/PycharmProjects/x17_facility_search/lnl/FACILITY.md` |
| DAQcfg | `~/PycharmProjects/nTof_x17_DAQ/run_config_beam.py` l. 660–850 and `scintillator_hv/scint_hv_config.py` |
| LSS | `~/PycharmProjects/nTof_x17/ntof_liquid_study/` (LEDGER.md, FINDINGS.md, 4 Dec 2026): a Geant4 optical study of the n_TOF cells, newer than LP and not cited by it |
| SimCfg | `~/CLionProjects/MX17_Full_Geant/include/SimConfig.hh` l. 280–381 |

---

## 0. Headlines

1. **Count (two arms, the 4 Dec plan with the 2-bar liquid calorimeter):** about 75 line items in 13 groups. The
   detector-side items in hand or borrowable: 2 SiPM walls, 4 small plastics (not needed in variant b), 8 × 2" PMTs
   (to find), the 70 L of liquid, the Cu hemisphere, PF's BaF₂. To make or buy: 4 acrylic bars + 1 prototype bar,
   their wrapping, housings, trays and frames, a rolling stand, and the shipping.
2. **Cash (central, if every loan comes through):** variant b-2 (2 bars, 8 borrowed 2" PMTs) ≈ **€18k** (range ≈ €9–34k)
   for the groups of this audit, against **€4.5k** that `plan.py` BUDGET carries for the same groups (acrylic €2.5k,
   shipping €2k). The difference is mainly the stand (no budget line), the arm frames for ~33 kg of liquid per arm,
   the light-tight housings, and small items (§14). Variant b-3 (3 bars, 12 × 3") adds **≈ €40k** for the PMTs
   (€27.6–51.6k, costs.py) unless 3" tubes can be borrowed. Variant a (the small plastics) costs ≈ €8k (stand,
   shipping, cables) if the 4 PMTs are borrowed.
3. **If loans fail (fallbacks, not added above):** 8 × 2" PMTs €17.6k (12.8–24k, costs.py) or €32k at the Hamamatsu
   Italia scale (TNE-Q); PMT HV €14.3k (3 × N1470, CAEN-Q); wall bias supply €0.75k; a fast-closing valve €5–10k
   (items `fastvalve`).

---

## 1. SiPM walls (both variants)

| # | item and exact spec | qty for 2 arms (arithmetic) | why | source, how sure | unit / total price, basis | need by | open question |
|---|---|---|---|---|---|---|---|
| 1.1 | SiPM wall: 20 EJ-212 bars 3 × 26 × 500 mm (plan `walls`; TNE-Q gives 3 × 26 × 500, SimCfg 25 mm pitch), SiPM linear arrays at both bar ends (16 px, 4 ch × 4 px, ~53–54 V; SR §1), blue micro-coax per channel to external bias/interface boards; 16 of 20 bars read, ganged to 8 channels per wall (plan `walls`) | **2 walls** (1 per arm) of the 4 that exist (inv `walls`) → 32 bars read, 16 channels | the PAIR trigger is wall-only since 4 Dec (plan S10); arm-to-arm TOF (σ_t 0.52–0.64 ns per arm, plan R4) | INFN (bars bought by INFN Torino); PF confirmed 18 Nov (corr-2026-11-18): **agreed** | €0 cash. Replacement value €175 per bar (TNE 00412/2025, TNE-Q), so ~€3.5k per wall of 20 bars (estimate: 20 × €175) | 2027-04-01 (plan) | where the walls are now: inv says "(ask)" |
| 1.2 | Summing boards ("external bias/interface boards, 20 per wall in 4 towers of 5", SR §1) that make the 8 ganged LEMO outputs | 2 sets (1 per wall) | the ganged readout path for slot 1 (items `lemo` "skip": keep the n_TOF summing boards) | with the walls (plan `walls` "SiPM walls + summing boards"): agreed | €0 | 2027-04-01 | schematic and connector type unknown (SR §1 "ask INFN") |
| 1.3 | SiPM bias supply, ~54 V, ~0.16–0.2 mA per wall (SR §1; plan `walls`) | 1 supply (2 walls × ~0.2 mA = ~0.4 mA, any channel count that the bias boards accept) | bias for the arrays | **unclear.** plan `hv` says "SiPM bias from the walls' own supplies"; items `lvsipm` says "borrow a small precision supply"; DAQcfg l. 706 "SiPM-wall bias: TODO"; the Sep 2025 meeting notes (`MX17_Documentation/sipm_wall/2025-10_test_bars_DAQ_meeting_notes.docx`) say CEA would look for a "high stability and linearity power supply for the SiPM (60 V DC)" | borrow €0; else EA-PS 3080-05 C (80 V / 5 A) €700 / 750 / 1,000 (items `lvsipm`, Bürklin €917 incl. VAT, CAT) | 2027-03 (bench) | which supply biased the walls at n_TOF, and does it belong to INFN or CERN? (PF / INFN Cisbani) |
| 1.4 | LV for the wall interface/amplifier boards: "INFN 2-channel board, ×10, DC coupled, ±6 V (< 100 mA)" (SR §1) | 1 dual supply, if the n_TOF chain used the amplifiers (**unknown**) | powers the front-end boards, if any | unknown | no price | 2027-03 | does the ganged n_TOF chain need ±6 V, or are the summing boards passive? (PF / INFN) |
| 1.5 | Bias cables wall ↔ supply | 2 (one per wall) + 1 spare (estimate) | | with the walls? | no price | 2027-03 | connector unknown |
| 1.6 | Wall signal cables: 8 ganged LEMO outputs per wall → 16 cables to the splitters/FIFOs | 16 (2 × 8) | to digitizer and trigger | **covered by the trigger/DAQ audit** (n_TOF LEMO set, plan `lemo`) | — | — | length depends on the rack position (plan L3) |
| 1.7 | Support sheet under the bars for the vertical (cosmic) orientation: foam or 0.5 mm Al/CFRP skin (MECH §3.2) | 2 (one per wall) | lying flat, a bar held only at its ends sags 0.9–4.4 mm (MECH §3.2); in the cosmic week the arms are vertical (top/bottom) | make (LNL workshop or us) | **guess** €50–200 each, €100–400 | before the cosmic week (mid-June 2027) | how are the bars held in the enclosure now? (MECH §3.2 "ask") ; the sheet adds material in front of the liquid: put it in Geant4 (S14) |
| 1.8 | Spare EJ-212 bars 3 × 26 × 500 mm | 0–8 (8 exist) | spares | INFN Torino (inv `bars_spare`): lend on request | €175 each (TNE-Q), 12–16 weeks lead time | — | none needed unless a bar breaks |
| 1.9 | Upgrade, not in the plan: read all 20 bars (light the 4 dark bars per wall) | 8 bars (2 walls × 4) | ×7 instead of ×5 X17 pairs with the wall-only PAIR (plan S10) | items `sipmcomp`: "€0 if planes 2–4 were rebuilt like plane 1"; with ganging, a 5 × 4 grouping would read them (sipm_wall/README §4) | €0 (in hand) to €2.5k (items `sipmcomp` high) | 2027-03 | were planes 2–4 rebuilt with 20 arrays? (INFN) |

Light-tightness of the walls: black mylar wrap, as built (meeting notes above). Nothing to buy unless it is damaged.

---

## 2. Variant a: the small plastics and their PMTs (if the liquid calorimeter is not built)

| # | item and exact spec | qty for 2 arms | why | source, how sure | price, basis | need by | open question |
|---|---|---|---|---|---|---|---|
| 2.1 | Plastic scintillator 20 × 30 × 2.0 cm PVT, wrapped in 20 µm Al foil + 200 µm black mylar tape (SimCfg l. 299–304, "corrected 2026-07-20, was 2.5"; DAQcfg l. 689, 715 still says 2.5 cm) | **4** (2 per arm × 2 arms) of 8 that exist (inv `plast_small`) | SINGLE trigger leg (wall AND plastic) and energy (plan S10: "SINGLE keeps wall AND plastic") | INFN / a lender (inv owner "(ask) lender"); PF 18 Nov "we have them": **agreed** | €0. Fallback to buy: items `plastics` option `buysmall` (model) | 2027-04-01 | owner and location (inv "(ask)") |
| 2.2 | 2" PMT + base, one per plastic, mounted on top of the plastic (nTof_x17 HANDOFF l. 3338 "Plastic PMTs on top"); model **unknown** (no file names it; the LS handling procedure says "2-inch PMT, plastic housing", LSS LEDGER l. 18); n_TOF setpoints 1177–1448 V, 250 µA limit, negative-going pulses (DAQcfg l. 719–796; `nTof_x17_DAQ/docs/NTOF_RAW_FORMAT.md` l. 88) | **4** (1 per plastic) | read the plastics | lender (returned after n_TOF; inv `pmt_small`, 8 exist): **to find** (plan `pmt`) | borrow €0; buy: 2" fast tube + divider €1,600 / 2,200 / 3,000 each (costs `PMT['2"']`) → **€6.4k / 8.8k / 12k** for 4; Hamamatsu Italia scale €4,043 each (TNE-Q, a biplanar tube: price scale only) | 2027-04-01 | model, base, light guide; who lent them (plan QUESTIONS "Plastics lender") |
| 2.3 | Light guide / coupling plastic → PMT | 4 | as built | with the plastics (PF's STEP "plastic paddle", LSS LEDGER l. 26) | €0 | — | is the guide glued (then it travels as is)? |
| 2.4 | PMT HV: 4 channels, negative, ≤ ~1.5 kV, ≥ 250 µA | 4 ch | | LNL pool (plan `hv`, "to ask"); CERN pool N1470 (4 ch, 8 kV) 43.26 CHF/month (plan `hv` detail) | pool: 1 N1470 × 3 months × 43.26 × 1.07 = **€139** (estimate); buy N1470 €4,780 (CAEN-Q) | 2027-03 | does the HV come with the borrowed PMTs? (items `hvpmt` question) |
| 2.5 | SHV cables PMT ↔ HV, 10 m (estimate of the length) | 4 + 1 spare = 5 | | buy or LNL | €64 each (SHV–SHV RG58 10 m, DigiKey, CAT) → **€320** | 2027-04 | LNL may have them (items `cabling` question) |
| 2.6 | PMT signal cables to the rack (BNC or LEMO; the n_TOF PMT path went through FIFOs, plan `fifo`) | 4 | | **trigger/DAQ audit** for the patch; long runs to the rack: unknown length (plan L3) | LEMO 00 made-up €25–49 (items `splitters`, CAT) | 2027-04 | rack distance |

---

## 3. Variant b: the liquid calorimeter (the plan of 4 Dec, LP §5–7, plan S9/S12)

Geometry common to both builds: a 55 × 55 cm face per arm, 8 cm of liquid, right behind the SiPM wall in place of the
small plastics; clear acrylic bars, air gap and wrap outside, a PMT on the acrylic end window at each end, no PMT on
top, a riser per bar (LP §5, §7; plan S9).

### 3.0 Volumes, acrylic and mass (arithmetic, 10 mm walls as LP §7.1)

| | **b-2: 2 bars per arm, 8 × 2"** | **b-3: 3 bars per arm, 12 × 3"** | source |
|---|---|---|---|
| bar inner size | 27.5 × 55 × 8 cm | 18.33 × 55 × 8 cm | builds l. 26–28 |
| bars for 2 arms | 2 × 2 = **4** | 3 × 2 = **6** | |
| liquid per bar | 27.5 × 55 × 8 = 12.1 L | 18.33 × 55 × 8 = 8.07 L | estimate (arithmetic) |
| liquid in the bars, 2 arms | 4 × 12.1 = **48.4 L** | 6 × 8.07 = **48.4 L** | builds csv "litres" 48.4 |
| + risers, expansion, filling losses | ~10 % ≈ 5 L | ~5 L | builds docstring; LP §5 "about 5 L" |
| + prototype bar 18 × 55 × 8 cm (S13) | 7.9 L, becomes a spare (not the b-2 section) | 7.9 L, becomes one of the 6 production bars (≈ the b-3 section) | LP §8.2, plan S13 |
| **total liquid** | 48.4 + 5 + 7.9 = **~61 L** (+ samples) | 48.4 + 5 = **~53 L** (+ samples) | estimate |
| acrylic sheet area (inner faces, 10 mm cast PMMA) per bar | 2(55 × 27.5) + 2(55 × 8) + 2(27.5 × 8) = 4,345 cm² | 2(55 × 18.33) + 2(55 × 8) + 2(18.33 × 8) = 3,190 cm² | estimate |
| acrylic area, 2 arms (no waste) | 4 × 0.435 = **1.74 m²** (+ prototype 0.31 m²) | 6 × 0.319 = **1.91 m²** | estimate; add ~20 % for cutting waste (guess) |
| acrylic mass per arm (ρ 1.19) | 2 × 5.6 = **11.2 kg** | 3 × 4.2 = **12.6 kg** | estimate; LP §7.7 "about 12 kg" |
| liquid mass per arm (ρ 0.86) | 24.2 L × 0.86 = **20.8 kg** | 20.8 kg | LP §7.7 "about 21 kg" |
| PMTs, 2 arms | 2 bars × 2 ends × 2 arms = **8 × 2"** | 3 × 2 × 2 = **12 × 3"** | LP §5 table |
| light (toy, n_TOF scale) / relative beam days | 11 pe/MeV / 0.96 | 23 pe/MeV / 0.68 | LP §5 (LSS FINDINGS 10, Geant4 nominal scale: 340 pe/MeV for 2" both ends, 720 for 18.3 cm wide with 3") |
| HV channels / digitizer channels | 8 / 8 | 12 / 12 | LP §9 |

Note on the front wall: LSS FINDINGS 11 (Geant4, 4 Dec) says **"use a 3 mm front wall"**: a 10 mm acrylic front wall
lets only 21 % of 3 MeV electrons reach the liquid, a 3 mm wall 95 %. LP §7.1 specifies ~10 mm walls and §7.4 wants
rigid walls against bulging. The front face (55 × 27.5 or 55 × 18.3 cm) therefore needs a decision: 3 mm with a frame
or ribs at the edges, or 10 mm. With a 3 mm front face the acrylic mass falls by ~1.5 kg per bar (estimate: 55 × 27.5 ×
0.7 cm × 1.19 g/cm³ = 1.26 kg for b-2). See §15 (2).

### 3.1 Liquid, acrylic bars and their parts

| # | item and exact spec | qty, 2 arms | why | source, how sure | price, basis | need by | open question |
|---|---|---|---|---|---|---|---|
| 3.1 | Liquid scintillator: LAB (+ 2.5 g/L PPO + 3 mg/L bis-MSB if it is the JUNO recipe), ρ 0.86, flash point ~143 °C (LP §1) | 53–61 L of the 70 L (table 3.0) | the energy measurement (LP §3) | in hand: 70 L (PF 26 Nov, corr-2026-11-26 item 6); inv `ls` "ours". **Doubts:** (1) the recipe: the LS handling procedure (17 June) names only "SASOLAB C12H Alkylate", no fluor (LSS LEDGER §3, FINDINGS 8); (2) the 4 n_TOF cells held 6.5 L each (or 4 L, LSS LEDGER §1), so 16–26 L sat in CFRP cans since July; LP §7.5 says fill from the never-canned shipment: 70 − 26 = **44 L < 48.4 L** if the 70 L includes the canned liquid (estimate) | €0 | sample in Feb (S13), fill before the cosmic bench | where it is now, how much is fresh, the exact recipe (plan QUESTIONS; S8) |
| 3.2 | Fluor, only if the liquid is plain LAB: PPO 2.5 g/L and bis-MSB 3 mg/L (JUNO recipe, LP §1) | PPO 2.5 g/L × 61 L ≈ **150 g**; bis-MSB 3 mg/L × 61 L ≈ **0.18 g** (estimate) | undoped LAB gives far less light (LSS FINDINGS 8) | buy (chemical supplier) or from the German JUNO group | **no price** (none in any local file) | before filling | PF / the German JUNO group: what was mixed |
| 3.3 | Acrylic bars, b-2: clear cast PMMA, polished outer faces, inner 27.5 × 55 × 8 cm, ~10 mm walls (front face 3 mm? see note), bonded; 2 end windows for the PMTs; 1 riser + fill port per bar; PTFE/FEP seals (LP §7.1–7.5) | **4** (2 per arm × 2) | holds the liquid with total internal reflection (LP §2.3) | make: LNL workshop or a supplier (plan S9 "PF"; plan QUESTIONS "who can build acrylic bars"): **to make** | plan BUDGET "Acrylic bars" **€2,500 (1,000–5,000), guess**. Cross-check (estimate): 1.74 m² × 1.2 waste ≈ 2.1 m² of 10 mm sheet; CAT gives 20 mm cast acrylic £211–317/m², so 10 mm ≈ half (estimate) → material ≈ €250–400; the rest is machining, polishing, bonding | 2027-04-01 (plan `ls`) | lead time; who bonds and leak-tests |
| 3.3b | Acrylic bars, b-3: inner 18.33 × 55 × 8 cm, same build | **6** (3 × 2); the prototype can be one of them | same | same | same line (its high end €5k covers 6 bars); material ≈ 1.91 m² → ≈ €280–440 (estimate) | 2027-04-01 | |
| 3.4 | Prototype bar 18 × 55 × 8 cm (7.9 L), same build, 2 PMTs (plan S13; LP §8.2; LP §0 says 6 L, §8 says 8 L: 18 × 55 × 8 = 7.92 L) | **1** | measure pe/MeV, ≥ 10 pe/MeV per bar (two ends summed) before production | make (as 3.3) | **not in plan BUDGET**; guess €300–800 if not counted in 3.3 | 2027-02-15 (S13) | |
| 3.5 | Bar orientation: long axis **along the beam** (estimate, my reasoning): the stand rolls 90° about the beam (plan `stand`), so only a long axis parallel to the beam stays horizontal in both the vertical (cosmic) and horizontal (beam) pair. A long axis across the beam would put a PMT on top in the beam configuration, against LP §7.3. The riser must then serve two orientations (top narrow face in the horizontal pair, a large face in the vertical pair) | design rule | bubble never at a PMT window (n_TOF cell C, LP §2.1) | design | — | before the drawing | LP §7.7 raises "bars may have to run along the beam" only for four arms: confirm for two (Dylan) |

### 3.2 PMTs, bases, HV and cables for the liquid

| # | item and exact spec | qty, 2 arms | why | source, how sure | price, basis | need by | open question |
|---|---|---|---|---|---|---|---|
| 3.6 | b-2: 2" PMT + base, on the acrylic end window, no light guide (LP §5: fishtails are worse); the same tubes as the plastics' (LP §5: "Their eight 2" PMTs become free") | **8** (2 bars × 2 ends × 2 arms) + 2 for the prototype bench (the same tubes, earlier) | read both ends | lender of the plastics' PMTs: inv `pmt_small` lists 8, returned; plan `pmt` "to find" | borrow €0; buy €1,600 / 2,200 / 3,000 each (costs) → **€12.8k / 17.6k / 24k**; at the Hamamatsu Italia scale €4,043 → €32.3k (TNE-Q) | 2027-02-15 (2 for S13), 2027-04-01 (all 8) | model, gain, base type; can all 8 come (plan QUESTIONS) |
| 3.6b | b-3: 3" PMT + base (R6091 / ET 9305 class, costs), on an 18.3 × 8 cm end window (LP §7.2: "a 3" PMT on an 18 × 8 cm end is the toy's best compromise"); a 76 mm tube on an 8 cm inner height (estimate: it fits, with ~2 mm to spare) | **12** (3 × 2 × 2) | 23 instead of 11 pe/MeV, 0.68 instead of 0.96 relative days (LP §5) | **buy** unless borrowed (none known to exist) | €2,300 / 3,300 / 4,300 each (costs `PMT['3"']`, includes divider and mu-metal) → **€27.6k / 39.6k / 51.6k** | 2027-04-01 (lead time unknown: Hamamatsu "delivery TBD", TNE-Q) | does PF or LNL have 3" tubes? (S8) ; one 3" to borrow for the bench (S13) |
| 3.7 | Mu-metal shields | with each PMT (costs includes "(+ mu-metal)") | the 90° roll changes the PMT orientation in the Earth's field (MECH §3.4) | with the PMTs | in 3.6 | | do the borrowed tubes have them? |
| 3.8 | PMT HV, negative, ~1.2–2 kV (plastic PMTs 1177–1448 V; the n_TOF liquid PMTs 2000 V; DAQcfg) | b-2: **8 ch**; b-3: **12 ch** (+1 for the γ monitor, §5) | | LNL pool (plan `hv`, "1 CAEN unit", to ask); CERN pool N1470 4 ch each, 15 in stock (plan `hv` detail) | pool: b-2 9 ch → 3 × N1470 × 3 months × 43.26 CHF × 1.07 = **€417**; b-3 13 ch → 4 units **€556** (estimate). Buy: N1470 €4,780 each (CAEN-Q) → b-2 **€14.3k**, b-3 **€19.1k** | 2027-02-15 (2 ch for S13) | does LNL have a mainframe with 8–13 free negative channels? (PF) |
| 3.9 | SHV cables PMT ↔ HV, 10 m (estimate) | b-2: 8 + 1 (γ mon.) + 1 spare = 10; b-3: 14 | | buy or LNL | €64 each (CAT) → **€640** (b-2), **€900** (b-3) | 2027-04 | length (rack position, plan L3) |
| 3.10 | PMT signal cables to the rack | b-2: 8 (+2 bench); b-3: 12 | | patch: trigger/DAQ audit; long runs: unknown | LEMO 00 €25–49 made up (items `splitters`) → ~€0.5k for 10 (estimate) | 2027-04 | |
| 3.11 | Digitizer channels (dependency only) | b-2: 8; b-3: 12 (LP §9), +1 γ monitor | | **trigger/DAQ audit** (plan `dig` still counts "4 plastic + 2 LS") | — | — | |

### 3.3 Optical coupling, wrapping, light-tightness, filling, nitrogen, containment

| # | item and exact spec | qty, 2 arms | why | source, how sure | price, basis | need by | open question |
|---|---|---|---|---|---|---|---|
| 3.12 | Optical grease EJ-550, 150 g tube (or EJ-560 silicone pads 330 × 530 × 1 mm) | 1 tube covers 8–14 couplings + the bench (estimate) | PMT ↔ end window (LP §7.2) | buy (TNE) or borrow from INFN (EJ-550/EJ-560 bought for the wall bars, TNE-Q) | EJ-550 **€440** + €150 shipping; EJ-560 sheet €895 (TNE 00200-A/2026, TNE-Q) | 2027-02 | INFN Torino may have leftover grease |
| 3.13 | Diffuse wrap outside an air gap: Tyvek or white paper (LP §7.1); ESR gives more light (420 vs 340 pe/MeV, LSS FINDINGS 10) | outer area ≈ inner area: b-2 1.74 + 0.31 (prototype) ≈ **2.1 m²**; b-3 ≈ 1.9 m² (estimate) | light collection | buy | €60 / 150 / 300 per m² (costs `WRAP_PER_M2`, "ESR/Tyvek or Al + black film") → **€130 / 315 / 630** | 2027-02 | Tyvek or ESR? (bench S13) |
| 3.14 | Black wrap / light-tight cover: black film, Tedlar or black cloth, black tape | per arm, as 3.13 | light-tightness | buy | in 3.13 (the costs line includes the black film) | | |
| 3.15 | Light-tight housing (box) per arm holding the bars and the PMTs | **2** (+1 for the bench) | the bars and PMT ends must be dark; the PMTs stick out 15–20 cm at both ends (LP §7.7) | make | €300 / 800 / 2,000 per piece (costs `HOUSING_PER_PIECE`) → **€0.6k / 1.6k / 4k** for 2 (estimate: one per arm) | 2027-04 | |
| 3.16 | PMT supports, independent of the acrylic (MECH §3.3: a PMT on a glued joint cracks it if loaded sideways) | 8 or 12 | | make | in 3.15 / 3.20 | | |
| 3.17 | Nitrogen bubbling: N₂ bottle + regulator + PTFE line + a frit or needle (LP §7.5: +11 % light) | 1 kit | remove O₂ before filling | LNL for the N₂ bottle (ask); kit buy | **guess** €200–500 | before filling (May 2027) | is N₂ available in the hall or the lab? |
| 3.18 | Filling kit: funnel or peristaltic pump, PTFE/FEP tubing, sealed amber containers for transport and storage of the 70 L | 1 | handling; keep dark and sealed (LP §7.5) | buy | **guess** €100–400 | May 2027 | in what containers is the liquid now? |
| 3.19 | Secondary containment: a retention tray under each arm and under the bench; in the vertical pair the top arm's tray sits in front of its liquid, in the leptons' path (MECH §3.4) | 2 + 1 = **3** | a leak drips onto the target, the bottom arm and the electronics (MECH §3.4) | make or buy | **guess** €100–300 each → €0.3–0.9k | the cosmic week | sized for one arm's 24 L (estimate); LNL rule? |
| 3.20 | Arm frame / bar mounts for ~33 kg per arm (20.8 kg liquid + 11–13 kg acrylic, table 3.0) plus 4–6 PMTs; the n_TOF frames were "sized for the 20 × 30 plastics" (items `frames`) | 2 | carry the liquid, overhead in the vertical pair | make | items `frames` "rework the 4 arm frames" €2,000 / 5,000 / 9,000 for 4 → **€1.0k / 2.5k / 4.5k for 2** (estimate: half) | 2027-04 | do the n_TOF arm frames come to LNL at all? (items `mech`: "nothing from n_TOF comes with us") |
| 3.21 | LAB safety data sheet (and PPO, bis-MSB) | 1 set | LNL safety file (STRUCT §4: "a safety data sheet for a new experiment") | supplier / PF | €0 | 2027-04 (L2) | |

---

## 4. Liquid bench test and prototype bar (plan S13, LP §8)

| # | item | qty | why | source | price, basis | need by | open question |
|---|---|---|---|---|---|---|---|
| 4.1 | Liquid samples, one per shipment, in sealed vials | 2 (two shipments, LP §1) | light yield vs a fresh reference; absorbance at 430 nm | from the 70 L | €0 | 2027-02-15 | |
| 4.2 | Fresh reference liquid sample | 1 (~0.1–1 L, estimate) | LP §8.1 compares against "a fresh reference" | the German JUNO group? **unknown** | no price | 2027-02 | who supplies a reference |
| 4.3 | Small cuvette or cell on a PMT | 1 | sample light yield | make / LNL lab | guess €50–200 | 2027-02 | |
| 4.4 | Spectrophotometer access (absorbance at 430 nm) | access | attenuation check | LNL or Padova (LP §8.1) | €0 | 2027-02 | (ask PF) |
| 4.5 | Prototype bar 18 × 55 × 8 cm + 2 PMTs + bases + 2 HV ch + 2 digitizer ch | 1 bar, 2 PMTs | pe/MeV, uniformity | 3.4, 3.6, 3.8 | see 3.4 | 2027-02-15 | |
| 4.6 | LED pulser (single-photoelectron calibration, LP §7.6: "with an LED or the dark pulses") | 1 | set the threshold in photoelectrons | borrow (LNL) or buy | **guess** €100–500 | 2027-02 | |
| 4.7 | Cosmic trigger for the bench: two small paddles or the walls | 2 paddles (estimate) | muon peak (8 cm LAB ≈ 14 MeV, LP §8.2) | the small plastics (inv, 8 exist) | €0 | 2027-02 | |
| 4.8 | Sources Cs-137 and/or Bi-207 (Compton edges; LP §8.2) | 1–2 | energy scale | borrow at LNL (sources > ~10 kBq need LNL RP paperwork, `slow_control/SENSOR_OPTIONS.md` l. 166, "recollection, check") | €0 | 2027-02 | who at LNL has them; where the bench is |
| 4.9 | Oscilloscope, digitizer or readout for the bench | 1 | SPE amplitude | LNL (estimate) | €0 | 2027-02 | |

---

## 5. γ-yield monitor

| # | item and exact spec | qty | why | source, how sure | price | need by | open question |
|---|---|---|---|---|---|---|---|
| 5.1 | BaF₂ crystal 2 cm thick, diameter **unknown** (GM assumes Ø5 cm, "ask") | 1 | normalise every pair rate; film thickness from the 1.10 MeV / 441 keV γ₀ ratio; 478 keV PIGE (GM §1) | PF (corr-2026-11-26 item 5); plan `gmon` "to ask" | €0 | 2027-06-01 | diameter; PMT |
| 5.1b | Alternative: NaI(Tl) ≥ 3" × 3" (better: ~6× the γ₀ rate, partial γ₀/γ₁ separation, GM §4) | 1 | | PF "can probably get" one | €0 | 2027-06-01 | size |
| 5.2 | PMT + base for the BaF₂ (a NaI usually comes with its PMT; model **unknown**) | 1 | | with the crystal? **unknown** | no price | 2027-06 | |
| 5.3 | HV channel + SHV cable | 1 + 1 | | counted in 3.8 / 3.9 | in 3.8 | | |
| 5.4 | Mount: axis horizontal, ~20 cm from the target, above or below it, away from the arms (GM §4; plan `gmon`); NaI at ~40 cm or behind 1 cm of lead (GM §3.2) | 1 mount (+ 1 cm Pb sheet for a NaI) | cosmic muons out of the γ₀ window; 478 keV rate | make | **guess** €100–300 | 2027-06 | with the stand rolling, the mount must not depend on the arm orientation |
| 5.5 | Pulser or live-time counter for the dead-time correction (~2.4 × 10⁴ /s of 478 keV, GM §3.2) | 1 | | trigger/DAQ audit (digitizer live time) or a pulser | — | | |
| 5.6 | Signal cable + 1 digitizer channel | 1 | | trigger/DAQ audit | — | | |
| 5.7 | Geant4 response of the crystal (plan T5) | task | the thickness ratio needs it (GM §3.1) | Dylan | — | 2027-03-31 | |

---

## 6. Target, holder and films

| # | item and exact spec | qty | why | source, how sure | price | need by | open question |
|---|---|---|---|---|---|---|---|
| 6.1 | Cu hemisphere holder: R 11 mm, 300 µm Cu, rim, on the grey tube flange (Ø66, ~11 mm) (plan `holder`; TO18) | 1 in hand | backing + beam stop + current pick-up (the backing is the Faraday cup, TR §2.1) | LNL, built; inv `cu_hemi` **agreed** | €0 | 2027-06-01 | does it fit the CN line end? (plan QUESTIONS) |
| 6.2 | Li films: metallic Li, 10–12 µm, boron-free, rolled in an Ar glovebox and pressed into the Cu with paired moulds (plan `tgt`; TR §2.1) | "several" (plan); ~5–10 (items `targets`); at least: 1 for the LiOH test week (T2) + 1 per ~week at 1 µA + spares for a film found < 0.7 × nominal on day 1 (LT §6.4) → **≥ 4** (estimate) | the target | LNL CN target lab (PF): **to make** | LNL in kind; items `targets` buy option €500 / 1,500 / 3,000 (Li foil, moulds, transfer vessel), guess | 2027-06-01 (films); LiOH test by end of May (P1 §5) | how many films; each film needs its own Cu backing? |
| 6.3 | Spare Cu hemispheres (backings), one per film if the Li cannot be re-pressed onto a used one (estimate; TR §2.1 "removable Cu backing") | = number of films minus 1 | | LNL workshop | **no price** | 2027-06 | (PF) |
| 6.4 | Transfer container (Ar) from the glovebox to the line | 1 | LiOH grows in air (TR §2.2) | LNL | in 6.2 | | how the target travels (TR §7 q6) |
| 6.5 | Thickness map of each film before the run (RBS / NRA / PIGE or weighing) | per film | LT §6.3 | LNL (ask) | no price | 2027-06 | (PF, plan QUESTIONS) |
| 6.6 | Optional: lighter Al end piece (Al ogive + Cu liner, or a flat Al cap at 45° with ≥ 12 µm Cu) | 1–2 | ×7 fewer days in simulation (plan T1, R10) | LNL workshop / the engineering thesis (corr-2026-11-20) | items `chamber`: cap €2k / 4k / 6k for ~5; < 1 k€ a piece (TR §4.8 table); Al ogive + Cu plated 1–4 k€ (TR) | 2027-06 | PF's "new optimized target" (corr-2026-12-03 q2) |
| 6.7 | Target cooling: the cup is air-cooled, ~10 °C per W; 1.1 W at 1 µA (FAC/TARGETS, CNB §3.2) | — | | existing; a Ø6 mm Cu line runs to the cup ("forced air? a cable?", TO18) | €0 | | what the Cu line is (PF) |

---

## 7. Beam-line interface (CN)

| # | item | qty | why | source, how sure | price | need by | open question |
|---|---|---|---|---|---|---|---|
| 7.1 | CN line end (−15°, 0° or +15° for the full current; larger angles drop to 30 %) with ~1.5 × 1.5 m of floor, beam height ~1.2 m (MECH §2, from `lnl/AUDIT_2026-10-26.md` A2) | 1 | | LNL Accelerator Division: **to ask** (plan `line`, P2, L3) | €0 | 2027-06-14 | which line (PF did not answer, corr-2026-11-26) |
| 7.2 | Insulating break so the target reads the current: the grey tube Ø48 (PVC 3 mm or PEEK; TO18, TR §2.2) | 1 | current per µC (the LiOH alarm, GM §3.3) | LNL, exists on the photographed line | €0 | | material (TO18 "ask") |
| 7.3 | Current integrator / readout of the target current | 1 | γ₀ yield per µC | LNL (estimate) | no price | 2027-06 | how LNL measures the current on a closed target (GM §3.3, plan QUESTIONS) |
| 7.4 | Electron suppression at the target (secondary electrons falsify the current; general practice, **estimate**) | 1 ring or bias | accurate µC | LNL | no price | | does the CN Li station have one? |
| 7.5 | Ta collimator upstream (the CN Li station has one; the Tandem hemisphere used a two-stage Ta collimator 10 cm upstream, TR §2.1) | 1 | beam spot (< 5 mm FWHM, corr-2026-11-26 item 4) | LNL | €0 | | |
| 7.6 | Move the pipe's floor stand from ~17 cm to ≥ 27 cm upstream, or hang the pipe from the side: the stand at 17 cm goes through the bottom arm (TO18) | 1 new support | clash with the bottom arm (vertical pair) | LNL workshop (estimate) | **guess** €100–500 | 2027-06 | with the liquid bars along the beam the arm reaches ±~48 cm along the beam (57 cm bar + 15–20 cm PMT each end, LP §7.7; estimate), so check every line part to ~50 cm upstream (the VAT valve actuator at 35–40 cm, 21 cm up; the bellows to 17.5 cm below, TO18) |
| 7.7 | Fast-closing valve + vacuum sensor upstream of the target (the target is the vacuum wall and the beam stop) | 1 | a cracked cap must not vent the accelerator | LNL has one? (items `fastvalve`); a VAT gate valve exists 35–40 cm upstream (TO18) but it is not known to be fast | if bought €5,000 / 7,500 / 10,000 (items `fastvalve`, estimate; TR §4.8 "not in the budget") | 2027-06 | (LNL Accelerator Division) |
| 7.8 | Vacuum pumps, gauges, the line itself | — | | LNL (we supply none, estimate) | €0 | | the vacuum at the target (TR §7 q5) |
| 7.9 | H₂⁺ test day on the 15° line (D⁺ content, 0.883 MV at the machine's limit) | — | the 441 keV calibration | LNL (corr-2026-12-03; plan RISKS) | €0 | | |

---

## 8. Stand and mechanics

| # | item | qty | why | source, how sure | price, basis | need by | open question |
|---|---|---|---|---|---|---|---|
| 8.1 | Two-arm stand: arm faces at ±204 mm from the beam axis, rolls 90° about the beam (vertical pair for cosmics, horizontal for beam) (plan `stand`) | 1 | | **to decide**: "LNL mechanics (ask)" (plan); the n_TOF stand "stays at CERN: nothing from n_TOF comes with us" (items `mech`) | **not in plan BUDGET.** items `mech`: new €4k / 8k / 15k; Al-profile 40 × 40 built in-house €1.5k / 2.5k / 4k (profile €15–39/m, CAT); adapt an LNL frame €1.5k / 4k / 8k | 2027-06-01 (plan); before the cosmic bench (May) if used there | who designs and builds it (PF) |
| 8.2 | Concept: two split end rings on rollers + 4 longitudinal rails, each arm bolted to two rails; every support ≥ 27 cm upstream/downstream of the target (MECH §2; TO18) | in 8.1 | install around an existing line; roll to any angle | design | in 8.1 | | with liquid bars along the beam, ≥ ~50 cm (estimate, 7.6) |
| 8.3 | Loads (estimate): per arm MM ~4.5 kg + SiPM bars 0.8 kg (arm_masses.csv) + liquid 20.8 kg + acrylic 11–13 kg + 4–6 PMTs at 0.5–1 kg (MECH §3.3) + FEUs/enclosures (unknown) ≈ **40–45 kg per arm, ~85–90 kg for two**, half of it overhead in the vertical pair | — | load calculation, lifting points (MECH §4) | | | | FEU and enclosure masses (MECH "ask") |
| 8.4 | Rotation lock / brake for the two positions, and a rated lifting point (MECH §4) | 1 | overhead mass during installation and running | in 8.1 | in 8.1 | | LNL rules for overhead loads |
| 8.5 | Seismic anchoring of the frame (northern Italy is moderate seismicity, MECH §2) | 1 | | LNL rule (ask) | no price | | |
| 8.6 | Alignment and survey: survey in the final orientation, under load; then cosmic alignment (MECH §2: deflection ≲ 0.1–0.2 mm between survey and running); target position surveyed under vacuum (MECH §3.5) | 1 survey per orientation | the opening angle | LNL survey service or a laser tracker (**unknown**) | no price | 2027-06 | does LNL have a survey team? |
| 8.7 | Arm frames for ~33 kg of liquid per arm | 2 | see 3.20 | | €1.0k / 2.5k / 4.5k (3.20) | | |

---

## 9. Cosmic-test extras

The plan has two versions of the cosmic test. plan I2 and P1 §5: "≥ 3 nights with the arms VERTICAL" at the beam
line, then roll. The 3 Dec proposal text (corr-2026-12-03 §1): **one week before the beam time, in another
laboratory at LNL (PF's), without beam.** The second means the whole set-up is installed twice at LNL.

| # | item | qty | why | source | price | open question |
|---|---|---|---|---|---|---|
| 9.1 | Floor space, power, network and a gas exhaust in PF's lab for a week | 1 | the cosmic week | PF | €0 | which lab; can the gas bottles be there (gas audit) |
| 9.2 | Move of the stand, arms, filled liquid bars and racks from PF's lab to the CN hall | 1 move | | LNL transport / crane (ask) | no price | move the bars filled or empty? (filled: ~21 kg each arm of liquid; spill risk) |
| 9.3 | Second cabling (HV, signal, gas) after the move | — | | — | €0 | time in the schedule (14 Jun – 2 Jul, plan PHASES) |
| 9.4 | Before LNL: the full-chain cosmic test (17 May – 11 Jun, plan I1) needs the stand and both arms at one site | — | | **where?** (CEA, CERN or LNL: not in any file) | — | (Dylan) |

---

## 10. Shipping and logistics

| # | what travels | from | to LNL and back | source, how sure | note |
|---|---|---|---|---|---|
| 10.1 | Micromegas A and B, M1 cards, DREAM (4 FEUs, 32 cables, TCM, NIM module), DAQ PC | CEA Saclay | yes / yes | plan `mmA`, `mmB`, `m1`, `dream`, `pc` | other audits; DREAM liability ~€72k for the full system (inv `dream`): insurance not in any budget |
| 10.2 | 2 N1081B, N93B, 3–4 FIFOs, NIM bin, Delta SM3545-D LV, maybe digitizers and an N1470 | CERN electronics pool | yes / yes | plan `n1081`, `timer`, `fifo`, `nimbin`, `lv` | whether pool items may leave CERN: to ask (plan QUESTIONS) |
| 10.3 | LEMO cables and Ts (~110 + 20 + 20) | CERN n_TOF | yes / yes | plan `lemo` | |
| 10.4 | The 70 L of liquid (or what is left), in sealed dark containers | **unknown** ("arrived at CERN 13 July", LP §1; where now: ask) | yes / return? | LP §1 | if from CERN: CH → IT crossing with a chemical; LAB flash point ~143 °C (LP §1), so probably not a flammable liquid for transport (estimate: check the SDS and ADR) |
| 10.5 | 2 SiPM walls + summing boards | **unknown** (inv "(ask)") | yes / back to INFN | plan `walls` | |
| 10.6 | 4 small plastics (variant a) and the 8 PMTs | lender, **unknown** | yes / back to lender | inv `plast_small`, `pmt_small` | |
| 10.7 | Network switch | Dylan | yes | inv `switch` | |
| 10.8 | Gas bottles, panel | CERN store via LNL | — | gas audit | ADR 2.2 (plan `gas`) |
| 10.9 | The n_TOF arm frames, if reused | CERN? | | items `mech` says nothing from n_TOF comes | (Dylan) |

- **Transport line:** plan BUDGET "Shipping CEA/CERN → LNL and back" **€2,000 (1,000–4,000), guess**; items `transport`
  €800 / 2,000 / 4,000 (large van €49–86/day, return-trip hire; a pallet ≤ 520 kg France → Italy €134, CAT). One-way
  van hire Geneva → Italy is often refused (items `transport`).
- **Volumes and weights:** not documented anywhere. Known masses: ~16 kg per arm as built at n_TOF (MECH §2), the
  liquid ~60 kg with containers (estimate: 70 L × 0.86), the stand (if built elsewhere) unknown.
- **Customs:** CEA → LNL is inside the EU. CERN → LNL crosses the Swiss border: CERN-owned or pool equipment leaving
  CERN needs export/temporary-export paperwork (estimate; no local file covers it; an ATA carnet or CERN's own
  procedure; **unknown, to check** with the CERN pool and CERN logistics).
- **Insurance** for borrowed items (DREAM, pool modules, PMTs, walls): asked in items `transport`, priced nowhere.

---

## 11. Safety and access

| # | item | qty | source | price | open question |
|---|---|---|---|---|---|
| 11.1 | LNL access registration ≥ 15 days ahead, per person | per person | STRUCT §4; FAC "Procedures"; plan L1 | €0 | Dylan's LNL contract may make it internal (FAC) |
| 11.2 | Radiation-protection training certificate | per person | STRUCT §4; plan L1 | €0 | |
| 11.3 | Personal dosimeters from the LNL RP service | per person | FAC; plan L1 | €0 | |
| 11.4 | Declaration of responsibility per shift; shift list to RP ≥ 3 days ahead | per shift | STRUCT §4; plan I3 | €0 | |
| 11.5 | Safety data sheet for a new experiment (LNL technical review: radioprotection, accident prevention) | 1 | STRUCT §4 | €0 | |
| 11.6 | Dose rate: ~0.8 µSv/h at 1 m from the target at 1.10 MeV, 1 µA, unshielded (478 keV line) | — | G478 §4 | — | RP may still ask for a fence or a zone |
| 11.7 | Liquid: LAB SDS (+ PPO, bis-MSB), retention trays (3.19), spill kit (absorbent pads, gloves, guess €50–150) | 1 set | LP §1; MECH §3.4 | guess €50–150 | LNL rules for 70 L of LAB in a lab and the hall |
| 11.8 | Overhead loads: load calculation, lifting points, crane or hoist (MECH §4) | 1 | MECH §4 | €0 | |
| 11.9 | PMT HV (≤ 2 kV) and wall bias: standard HV safety | — | | €0 | |
| 11.10 | Radioactive sources (Cs-137, Bi-207, Y-88): paperwork above ~10 kBq (SENSOR_OPTIONS l. 166, recollection); n_TOF used Y-88 and Cs-137 at CERN (`nTof_x17/mx_july_beam_qa/SRCCAL_RESULTS_2026-07-28.md`), which will not travel (estimate). INFN has a Sr-90 for the walls (SR §1) | 1–2 | | €0 if borrowed at LNL | who at LNL lends Cs-137 / Bi-207 (PF) |
| 11.11 | Gas safety | — | **gas audit** (plan L2) | — | |

---

## 12. Tools and consumables

| # | item | qty | source | price |
|---|---|---|---|---|
| 12.1 | Optical grease EJ-550 | 1 tube | 3.12 | €440 (TNE-Q) |
| 12.2 | Black electrical tape, black mylar, Al foil (the plastics' wrap: 20 µm Al + 200 µm black mylar, SimCfg) | assorted | buy | guess €100–200 |
| 12.3 | Tyvek / ESR, black cloth or Tedlar | ~2 m² | 3.13 | in 3.13 |
| 12.4 | Cable ties, labels, strain relief for FEU and PMT cables (MECH §3.1, §3.3) | assorted | buy | guess €50–100 |
| 12.5 | Multimeter, HV probe, oscilloscope | 1 each | Dylan / LNL (estimate) | €0 |
| 12.6 | PTFE tape, FEP seals, gloves, syringes, funnel | assorted | 3.18 | in 3.18 |
| 12.7 | LED pulser | 1 | 4.6 | guess €100–500 |
| 12.8 | Sources Cs-137 / Bi-207 | 1–2 | 11.10 | €0 |
| 12.9 | Spirit level / laser level for the roll positions | 1 | estimate | guess €50–200 |

---

## 13. People and travel

No file budgets travel, subsistence or shifts. The plan lists owners only (plan TASKS "who"). Travel for the
installation (14 Jun – 2 Jul), the cosmic week, 9 beam days at 24 h (corr-2026-12-03) and the bench tests is a gap
(§14).

---

## 14. Cost summary for the groups of this audit (central, low–high; € ex VAT)

| line | b-2 (2 bars, 8 borrowed 2") | b-3 (3 bars, 12 bought 3") | a (small plastics) | basis |
|---|---|---|---|---|
| acrylic bars (4 / 6) | 2,500 (1,000–5,000) | 2,500–5,000 | — | plan BUDGET (guess) |
| prototype bar | 550 (300–800) | in the 6 bars | — | guess |
| wrap + black film | 315 (130–630) | 300 (115–575) | — | costs `WRAP_PER_M2` |
| light-tight housings (2) | 1,600 (600–4,000) | 1,600 (600–4,000) | — | costs `HOUSING_PER_PIECE` |
| optical grease | 590 (incl. shipping) | 590 | 0 (as built) | TNE-Q |
| N₂ + filling kits | 600 (300–900) | 600 (300–900) | — | guess |
| retention trays (3) | 600 (300–900) | 600 (300–900) | — | guess |
| arm frames (2) | 2,500 (1,000–4,500) | 2,500 (1,000–4,500) | 0 | items `frames` × 2/4 |
| PMTs + bases | 0 (borrowed) | **39,600 (27,600–51,600)** | 0 (borrowed) | costs `PMT` |
| PMT HV (pool rental, 3 months) | 420 | 560 | 140 | plan `hv` epool fee |
| SHV cables | 640 | 900 | 320 | CAT |
| PMT signal cables (long runs) | 500 (250–1,000) | 700 | 250 | items `splitters` |
| fluor (if plain LAB) | no price | no price | — | — |
| bench extras (cuvette, LED) | 300 (150–700) | 300 | — | guess |
| γ-monitor mount | 200 (100–300) | 200 | 200 | guess |
| wall support sheets | 250 (100–400) | 250 | 250 | guess |
| pipe support moved | 300 (100–500) | 300 | 300 | guess |
| stand | 4,000 (1,500–8,000) | 4,000 | 4,000 | items `mech` (adapt LNL) |
| shipping | 2,000 (1,000–4,000) | 2,000 | 2,000 | plan BUDGET / items `transport` |
| consumables, spill kit, levels | 450 (250–900) | 450 | 300 | guess |
| **total, loans succeed** | **≈ 18,300 (≈ 8,700–34,000)** | **≈ 59,000 (≈ 45,000–80,000)** | **≈ 7,800 (≈ 5,000–15,000)** | sum |
| fallbacks if loans fail | PMTs 17,600 (12,800–24,000); HV 3 × N1470 14,340; wall bias 750; fast valve 7,500 | HV 4 × N1470 19,120; wall bias 750; fast valve 7,500 | PMTs 8,800 (6,400–12,000); HV 2 × N1470 9,560 | costs, CAEN-Q, items |

What `plan.py` BUDGET carries for the same groups: acrylic €2,500 + shipping €2,000 (critical tier) and the PMT
fallback €12,000 (6,000–24,000) for 4–6 PMTs. Not in it: the stand, the frames, housings, wraps, trays, the prototype,
cables, the fast valve, the wall bias supply, insurance, travel.

---

## 15. Findings

### (1) Items a complete list needs that `plan.py` HARDWARE does not have

1. **Stand budget line**: plan `stand` has status "decide" and no `b=` line; items `mech` prices it at €1.5–15k, and
   the n_TOF stand stays at CERN.
2. **Arm frames / bar mounts** for ~33 kg of liquid and acrylic per arm (items `frames`, €1–4.5k for two).
3. **Prototype bar** (S13) as hardware with its own PMTs, HV and readout; the bench set-up (cuvette, LED pulser,
   cosmic paddles, spectrophotometer access, reference liquid).
4. **Light-tightness and optics for the liquid**: wrap (Tyvek/ESR), black film, housings, optical grease.
5. **Liquid handling**: N₂ bubbling kit, filling kit, sealed transport/storage containers, fluor if the liquid is
   plain LAB, retention trays, spill kit, SDS.
6. **PMT HV channels as a count**: plan `hv` is "1 CAEN unit" for the Micromegas and the PMTs; the liquid needs 8 or
   12 negative channels + 1 for the γ monitor (an N1470 has 4).
7. **SHV cables and long PMT signal cables** (items `cabling`: "nothing from n_TOF comes with us").
8. **SiPM-wall bias supply** (plan only says "the walls' own supplies") and the **±6 V** for the wall boards if needed.
9. **Wall support sheets** for the vertical orientation (MECH §3.2).
10. **γ-monitor PMT, base, HV channel and mount** (plan `gmon` has only the crystal and a digitizer channel).
11. **Beam-line interface**: target current integrator and electron suppression, the moved pipe support (TO18), the
    fast-closing valve (TR §4.8, items `fastvalve`), spare Cu hemisphere backings and the Ar transfer container.
12. **Alignment/survey** (MECH §2) and the load calculation / lifting points (MECH §4).
13. **Cosmic week in PF's lab** (corr-2026-12-03): a second installation and a move inside LNL.
14. **Insurance** for the loans, **customs paperwork** CERN → Italy, **travel and subsistence**.
15. **Radioactive check sources** (Cs-137 / Bi-207) and who lends them.
16. Upgrade line: reading the 4 dark bars per wall (×7 vs ×5 pairs, plan S10), items `sipmcomp`.

### (2) Numbers in `plan.py` that this audit contradicts

1. **PMT count.** plan `pmt` qty "4 (+2 for liquid cells)" and task S1 "PMTs for the 4 small plastics + 2 for the
   liquid cells" vs the 4 Dec plan: **8 × 2"** (b-2) or **12 × 3"** (b-3) (LP §5, §9; plan `ls` detail says 8). The
   fallback line "4–6 fast 2″ PMTs" €12k should be 8 PMTs: €17.6k (12.8–24k) at costs `PMT['2"']`. In variant a only 4
   are needed (2 per arm × 2), not 4 + 2.
2. **Liquid volume available.** plan `ls` "70 L" and LP §5 "the 48 L leaves 22 L" assume all 70 L are usable. The four
   n_TOF cells held 6.5 L each (or 4 L, LSS LEDGER §1), so 16–26 L sat in CFRP cans; LP §7.5 says fill from the
   never-canned shipment. If the 70 L includes the canned liquid, fresh liquid may be only ~44 L < 48.4 L.
3. **Liquid recipe.** plan `ls` / inv `ls` / QUESTIONS say "the JUNO liquid (LAB + PPO + bis-MSB)". The LS handling
   procedure (17 June) names only "SASOLAB C12H Alkylate" with no fluor (LSS LEDGER §3, FINDINGS 8).
4. **The n_TOF light yield** behind plan S12 ("11 pe/MeV ... n_TOF scale"): LP §2.2 fitted ~1 pe/MeV and "a muon made
   2–4 pe". LSS LEDGER §6 (measured single photoelectron) revises it: a muon near the PMT made ~15 pe and the threshold
   sat at 8–13 pe. The 0.04 scale of LP §2.3 is anchored on the old fit, so the absolute pe/MeV of every build in plan
   S12 and `ls` may move. The ranking of the builds does not (LP §2.3).
5. **Acrylic wall thickness.** LP §7.1 (and the "~12 kg acrylic per arm") uses ~10 mm walls; LSS FINDINGS 11 (Geant4)
   says a 10 mm front wall stops most 3 MeV electrons and recommends **3 mm** in front.
6. **Prototype bar volume**: LP §0 says 6 L; LP §8 and plan S13 say 18 × 55 × 8 cm = **7.9 L**.
7. **Holder identity in the inventory**: inv `cu_hemi` says it is "the 'Cu ogive' of the Geant4 study"; plan `holder`
   says it is the hemisphere (dome300), not the ogive. The inventory note is wrong.
8. **Plastic thickness** in the n_TOF DAQ config: DAQcfg l. 689/715 "20x30x2.5 cm"; SimCfg says 2.0 cm (corrected
   2026-07-20). plan's 20 × 30 × 2 cm is right; the DAQ config is stale.
9. **Wall bias**: plan `hv` detail "SiPM bias from the walls' own supplies" is supported by no file (DAQcfg: TODO;
   items `lvsipm`: borrow a supply; Sep 2025 notes: CEA to find a 60 V supply).
10. **Cosmic test**: plan I2 / PHASES "≥ 3 nights with the arms VERTICAL" at LNL before rolling, vs the proposal text
    of 3 Dec: one week in PF's lab, no beam (corr-2026-12-03 §1).
11. **Beam days**: plan PHASES l. 75 and I3 still say 8 CN beam days; RISKS and corr-2026-12-03 say 9.
12. **Stand mass**: plan has no number; with the liquid the arms weigh ~40–45 kg each (8.3), about ×2.5 the ~16 kg of
    the n_TOF arm (MECH §2).
13. Minor: plan `dig` "16 wall + 4 plastic PMTs (+2 LS)" and `fifo` "4 plastic PMTs (+2 liquid cells)" are the pre-4 Dec
    counts (for the trigger/DAQ audit). P1 §2 still describes "liquid cells × 2, 45 × 45 × 2 cm, one PMT each", and
    P1 §7 still names "the Wiener PL512" where plan/inv say the Delta SM3545-D.

### (3) Assumptions and open questions, with who can answer

| # | question | who |
|---|---|---|
| 1 | Where is the liquid now; how much sat in the n_TOF cans (4 L or 6.5 L each); was it N₂-bubbled and kept dark; does the 70 L include the canned liquid? | Pierfrancesco Mastinu |
| 2 | What exactly is the liquid: plain LAB (SASOLAB C12H) or LAB + PPO + bis-MSB? Can the group supply a fresh reference sample and ~30 L more of the same batch? | Pierfrancesco; the German JUNO group |
| 3 | Can all 8 of the plastics' 2" PMTs be borrowed again; their model, bases, polarity; does HV come with them; are 3" tubes available anywhere? | lender of the plastics (via Pierfrancesco) |
| 4 | Who builds the acrylic bars (LNL workshop?), lead time, bonding and leak test; 3 mm or 10 mm front wall? | Pierfrancesco; Dylan (design) |
| 5 | Variant a or b for slot 1, and b-2 or b-3 (the 3" PMTs are ~€40k)? | Dylan |
| 6 | Bars along the beam (my reasoning in 3.5): confirm, and how the riser works in both roll positions | Dylan |
| 7 | Who designs and builds the rolling stand and the arm frames; can an LNL frame be adapted; load calculation and seismic rule | Pierfrancesco; LNL mechanics |
| 8 | Which SiPM bias supply and whether the wall boards need ±6 V; where the walls are now | Pierfrancesco / INFN (Cisbani) |
| 9 | Which CN line; beam height; floor; fast valve on the line; current integrator and electron suppression; vacuum at the target | LNL Accelerator Division |
| 10 | How many films and Cu backings; film mapping (RBS/NRA/PIGE); film change time; the "new optimized target" | Pierfrancesco |
| 11 | BaF₂ diameter and PMT, or NaI size; free HV channel | Pierfrancesco |
| 12 | Cs-137 / Bi-207 sources at LNL, and the RP paperwork | Pierfrancesco / LNL RP |
| 13 | Where the full-chain cosmic test (17 May – 11 Jun) takes place, and whether the cosmic week in PF's lab replaces the nights at the beam line | Dylan; Pierfrancesco |
| 14 | Customs and insurance for CERN pool and n_TOF items going to Italy | CERN electronics pool / CERN logistics (Dylan) |
| 15 | LNL rules for ~70 L of LAB in a lab and in the hall (storage, retention) | Pierfrancesco / LNL safety |
| 16 | Travel and subsistence: who pays | Dylan; Pierfrancesco |
