# Audit: trigger and scintillator DAQ for LNL slot 1 (two arms), cable by cable

Written 2026-12-06 from local files only (no repo edited, no e-mail, no ssh). Two web searches for catalogue prices
(LEMO 00–MCX cable, LEMO 00 terminator) found no usable price, so those lines are marked "guess".

Abbreviations for sources (all under `~/PycharmProjects/`):
- **PLAN** = `x17_facility_search/daq_trigger/PLAN.md`; **SIPM** = `x17_facility_search/daq_trigger/SIPM_READOUT.md`
- **MAP** = `nTof_x17_DAQ/n1081b/n1081b_module_map.py`; **RM** = `nTof_x17_DAQ/n1081b/RUN_MODES_2026-07.md`
- **UM** = N1081B manual `nTof_x17_DAQ/n1081b/docs/WEB_UM8139_x1081B_rev1.pdf`; **DS** = datasheet `DS8138_x1081B_datasheet.pdf`; **SDK** = `SDK-n1081b_websocket_api.pdf`
- **PLANPY** = `lnl_x17/planning/plan.py`; **FL** = `lnl_x17/fresh_look/FRESH_LOOK.md`; **LIQ** = `lnl_x17/liquid/LIQUID_PLAN.md`
- **INV** = `x17_facility_search/inventory/INVENTORY.md` (from `inventory.py`); **EPOOL** = `x17_facility_search/inventory/CERN_EPOOL.md`
- **ITEMS** = `x17_facility_search/budget/items.py`; **CAEN** = `budget/quotes/caen_offer_26OFC01101_2026-11-02.md`; **CAT** = `budget/quotes/catalog_2026-10-30.md`
- **WALLDOC** = `MX17_Documentation/sipm_wall/` (2025-10 DAQ meeting notes .docx; 2026-05 "primo piano" note .pdf)

---

## 0. Headline findings

1. **Two N1081Bs are not enough.** The full function set (legs, SINGLE, PAIR, wall-only PAIR-W, prescaler, clock,
   master OR with veto, busy OR, master fan-out, scalers) needs **17 sections** when each section does one job with the
   asynchronous functions proven at n_TOF. That is **5 N1081Bs** (20 sections, 3 spare), or 4 if one scaler section is
   given up. Two boards (8 sections) can hold the trigger logic only by using the synchronous LUT function (untested by us,
   10 ns jitter, UM p. 30), and then there are almost no scalers, no trigger-word copies, no spare section and too few
   copies of the master trigger. §1.4 shows the count; §1.5 the 2-board squeeze and what it loses.
2. **More N1081Bs mean a second NIM bin.** The N1081B is double width (UM line 551 "double-width NIM unit"). 5 boards
   = 10 slots, plus the N93B and 3–4 linear FIFOs = 14–15 slots against 12 in one bin (PLANPY `nimbin` counts 8–9 slots
   for 2 boards).
3. **The CERN pool had exactly 5 N1081Bs in stock** on 25 Nov (EPOOL §2, CEP-0594). Five for us leaves no spare in
   the pool. n_TOF ran 6, of which only 2 were Dylan's rentals (EPOOL §1), so 4 came from elsewhere: ask n_TOF.
4. **Cable count agrees with plan.py; adapters do not.** 112 signal cables for variant (a) and 124 for (b), against
   "~110" in PLANPY `lemo`. But ~25–29 LEMO→MCX adapters (digitizer inputs, if MCX: to check) and 5–9 BNC→LEMO are
   needed, against "~20 adapters", and n_TOF's set is unlikely to hold LEMO→MCX (its digitizers were ADQ14s, INV `adq14`).
   n_TOF's 2 ns stock (20) is short of the ~52 short in-bin links, so 5 ns cables fill in; the total stock (~160 cables)
   covers it.
5. **The γ monitor cannot count γ₀ on "one spare digitizer channel" of a globally triggered digitizer.** At ~7 γ₀/s
   (PLANPY `gmon`) and a ~100 Hz trigger with ~µs windows it sees almost none of them. It needs a self-triggered channel
   (e.g. CERN pool DT5720B with DPP-PSD, EPOOL §4) or at least a discriminated scaler input (one N1081B counter input,
   included in §1.4). Open question for Dylan.
6. **The 1 Hz clock may not come out of the N1081B pulse generator.** RM §4 gotcha: "M6 pulse generator: period 150 ms
   silently disables output; 15 ms OK", although the SDK lists 1…10⁸ Hz (SDK line 1860). Bench-test (T1); fallbacks are
   the PATTERN GENERATOR (timer 10 ns–40 s, UM p. 46) or the second N93B channel.

---

## 1. Signal chain in plain words

### 1.1 What each detector gives

- **SiPM wall (one per arm).** 20 EJ-212 bars, 16 read. Inside the light-tight wall each SiPM channel has its own blue
  micro-coax to external bias/interface boards, 20 per wall in 4 towers of 5 (SIPM §1; WALLDOC 2026-05 note, list
  "5x4 schede alimentazione e interfaccia LEMO"). At n_TOF those boards summed the micro-coax into **ganged LEMO
  outputs**: 4 segments of 4 bars, top end and bottom end, so **8 LEMO outputs per wall** (SIPM §0 item 2, PLANPY `walls`).
  The LEMO series is not written down: n_TOF used LEMO 00 cables (INV `lemo_ntof`), so LEMO 00 is presumed, **to check**.
  Signal ~22–31 mV per MIP per ganged end (SIPM §1 table "signal"); positive at the M1 discriminator after the 428F
  (M1 thresholds +15/+16 mV, RM top box). Bias ~53–54 V, ~0.16–0.2 mA per wall (SIPM §1 "bias"; PLANPY `walls`).
- **Variant (a): small plastics.** 2 per arm, one 2" PMT each, so 4 PMTs (PLANPY `plast`, `pmt`). At n_TOF the plastic
  signals left the detector on BNC ("L1 sector — BNC-T from detector", MAP `_module2`), negative polarity (M2 at
  −30 mV, RM). The PMTs and bases for LNL are not yet found (PLANPY S1), so the base connectors are **unknown, to check**.
- **Variant (b): liquid calorimeter.** 2 acrylic bars per arm, a 2" PMT at each end: 8 PMTs (LIQ §5; PLANPY `ls`).
  The liquid replaces the small plastics behind the wall (LIQ §5 "where the small plastics are now"), so in (b) the
  "plastic" leg becomes the liquid leg. Upgrade: 3 bars per arm, 12 × 3" PMTs (LIQ §5 table).
- **γ monitor.** PF's 2 cm BaF₂ + PMT, 1 digitizer channel (PLANPY `gmon`). PMT and connector unknown (PLANPY QUESTIONS:
  "the BaF₂ diameter and PMT").

### 1.2 How each signal is split (detector → digitizer and → trigger)

- **Wall ends: passive split, as at n_TOF.** Each of the 16 wall ends goes into a split; one copy to the digitizer, the
  other to a linear FIFO section that sums the top and bottom ends of the segment. At n_TOF the split was a BNC-T/LEMO-T
  (ITEMS `splitters`: "each wall channel to the ADQ14 and to the 428F"). For LNL plan.py keeps n_TOF's Ts and offers
  matched 50 Ω resistive splitters as a low-budget upgrade (PLANPY `split`, BUDGET line "50 Ω resistive splitters").
  One 428F per wall: 4 sections, each summing T+B of one segment, 4 sums into the wall OR (MAP `_module1`: "428F#{wall} Σ
  seg (T+B)"). PLAN §5.2 recommends an active N979 split instead; plan.py does not carry it for slot 1.
- **PMTs (both variants): through a linear FIFO, not a T.** The T split halved the plastic amplitude at n_TOF; the FIFO
  gave ~2× and a cleaner pulse (PLAN §1 lesson 5; RM top box, 2026-07-17). One PMT per FIFO section, one output to the
  digitizer, one to the N1081B (n_TOF: 2 FIFOs for 8 plastic PMTs, ITEMS `fifo`). So (a) 4 PMTs = 1 FIFO, (b) 8 PMTs = 2 FIFOs.
- **BaF₂: T split** (one copy to the digitizer, one to an N1081B counter input). Its pulse is large, so the halving does
  not matter (estimate). A FIFO section is not free: the PMT FIFO(s) are full in both variants.
- **Wall-only PAIR threshold.** FL §5.1.1 asks for one wall threshold at 0.35–0.40 MeV, "a second M1 threshold setting".
  Within one N1081B section CH1,2,4,5 share one DAC and CH3,6 a second (UM §11 "Input stage"). So two different wall
  thresholds for the leg and for PAIR-W need each segment sum in two sections: one more FIFO output and one more section
  per wall (+8 cables, +2 sections). **Baseline below: one wall threshold for both** (PLAN §3.4 "One threshold at 0.35 to
  0.40 MeV on the segment sum, instead of ½ MIP"); the two-threshold version is listed as an option. Dylan to decide.

### 1.3 The logic, step by step (variant a; in b replace "plastic" by "liquid", 4 PMTs per arm)

1. **Wall OR per arm (W1, W2):** the 4 segment sums of one wall, discriminated (leading edge, positive threshold) and ORed.
2. **Plastic OR per arm (P1, P2):** the 2 (a) or 4 (b) PMT copies, discriminated (negative threshold), ORed.
3. **Leg per arm (LEG1, LEG2):** W AND P within 20 ns. The window is the input gate&delay (gate 20 ns on both inputs,
   wall input delayed +20 ns to match the FIFO lateness of the PMT leg), exactly as M3 at n_TOF (RM §3 M3; MAP `_module3`).
4. **SINGLE** = LEG1 OR LEG2. **SINGLE÷P** from an N1081B SCALER section used as divider (UM p. 34; PLAN §3.2;
   even P only per the manual, bench test T1).
5. **PAIR** = LEG1 AND LEG2 within 50 ns (PLAN §2.3 "PAIR window 50 ns"), never prescaled.
6. **PAIR-W** = W1 AND W2 within ±20 ns, no plastic (PLAN §3.4; FL §5.1.1), in parallel with PAIR.
7. **CLOCK** 1 Hz from a generator section (see finding 6); the same section becomes the test pulser in test runs
   (Poisson mode, as M6.D at n_TOF, RM §3 M6).
8. **MASTER** = OR(PAIR, PAIR-W, SINGLE÷P, CLOCK) with **VETO = BUSY** in an OR+VETO section (standard inputs CH1,2,4,5,
   veto on CH6, UM p. 29). Note the n_TOF SDK gotcha: select FN_OR_VETO explicitly (RM §3 "THE SDK GOTCHA").
9. **BUSY** = OR(DREAM TCM busy, N93B hold gate, digitizer busy). The N93B is started by every accepted trigger and gives
   the hold gate (task statement; PLAN §4.2 fallback timer 330–350 µs if the busy line fails). The TCM busy LEMO is still
   to be soldered (PLANPY `busy`); its level is unknown, so it goes on its own section input with the second DAC (CH3/CH6)
   or a standard input with the threshold set for it (PLAN §4.2: discriminator at ~+1 V for LVTTL).
10. **Master fan-out:** MASTER → DREAM TCM trigger input (NIM LEMO, PLAN §4.1), → digitizer TRG-IN, → a FANOUT section
    that drives the digitizer's fast trigger inputs (V1742 TR0/TR1, **to check**), the N93B start and the accepted-trigger scaler.
11. **Trigger word:** copies of PAIR, PAIR-W, SINGLE÷P and CLOCK, stretched to ~200 ns by the output monostable
    (15 ns–1 µs, DS "Monostable stage"), into 4 digitizer channels (PLAN §4.3; plan.py says 2–3 channels, PLANPY `dig`:
    with 3, CLOCK is the event with none of the other bits, an assumption).
12. **Scalers:** COUNTER sections (4 counters on CH1,2,4,5 each, CH3 reset, CH6 gate, UM p. 35): W1, W2, P1, P2 / LEG1,
    LEG2, SINGLE, PAIR / PAIR-W, CLOCK, ACCEPTED, BaF₂ discriminated. SINGLE÷P is counted inside the SCALER section
    (its counter counts the divided signal, UM p. 34). Live time = accepted / offered from these (PLAN §2.4 item 4).

### 1.4 N1081B facts used, and the section allocation (Option A: proven functions, 5 boards)

Facts: 4 sections per board; each section **6 LEMO inputs, 4 LEMO outputs**, one function per section (DS "KEY
FEATURES"; UM §12 "Each function of the x1081B has 6 inputs, 4 outputs"). CH1,2,4,5 standard; CH3,6 special per
function (gate, reset, veto). Threshold −800 mV…+2.8 V, 1 mV step, ≥ |10 mV| in practice (UM §11; RM §4). Input
impedance 50 Ω / 1 kΩ, common per section (UM §11). Input gate&delay: gate 15 ns–10 µs, delay 0–10 µs, 5 ns step;
output monostable 15 ns–1 µs (DS). AND/OR/OR+VETO are asynchronous; LUT, COINCIDENCE GATE, COUNTER, PULSE GENERATOR are
synchronous to 100 MHz (UM Table 12.1, LUT "10 ns jitter"). OR and AND can be chained to the neighbouring section by
BYPASS (UM p. 28). Rear BNC clock in/out 25 MHz (UM §10 "Rear Panel"). Board power 1.5 A at 12 V (DS).

| board.sec | function | inputs (CH) | outputs (CH) |
|---|---|---|---|
| **T1.A W1** | OR | CH1,2,4,5 = arm-1 segment sums from 428F#1 (DISCR, +thr) | o1 → T2.A CH1 (LEG1); o2 → T3.A CH1 (PAIR-W); o3 → T4.C CH1 (scaler); o4 spare |
| **T1.B W2** | OR | CH1,2,4,5 = arm-2 segment sums from 428F#2 | o1 → T2.B CH1; o2 → T3.A CH2; o3 → T4.C CH2; o4 spare |
| **T1.C P1** | OR | (a) CH1,2 = plastics arm 1 from FIFO; (b) CH1,2,4,5 = 4 liquid PMTs arm 1 (DISCR, −thr) | o1 → T2.A CH2; o2 → T4.C CH4; o3,o4 spare |
| **T1.D P2** | OR | as P1 for arm 2 | o1 → T2.B CH2; o2 → T4.C CH5; o3,o4 spare |
| **T2.A LEG1** | AND | CH1 = W1 (G&D gate 20, delay +20 ns), CH2 = P1 (gate 20, delay 0) | o1 → T2.C CH1; o2 → T2.D CH1; o3 → T4.D CH1; o4 spare |
| **T2.B LEG2** | AND | CH1 = W2, CH2 = P2 (as LEG1) | o1 → T2.C CH2; o2 → T2.D CH2; o3 → T4.D CH2; o4 spare |
| **T2.C SINGLE** | OR | CH1 LEG1, CH2 LEG2 | o1 → T3.B CH1; o2 → T3.B CH2; o3 → T4.D CH4; o4 spare |
| **T2.D PAIR** | AND | CH1 LEG1, CH2 LEG2 (gates 50 ns) | o1 → T3.C CH1; o2 → T4.D CH5; o3 → digitizer word bit 0 (mono 200 ns); o4 spare |
| **T3.A PAIR-W** | AND | CH1 W1, CH2 W2 (gates 20 ns → ±20 ns) | o1 → T3.C CH2; o2 → T5.A CH1; o3 → word bit 1 (200 ns); o4 spare |
| **T3.B PRESCALE** | SCALER ÷P | CH1 SINGLE, CH2 SINGLE (second copy, same P: gives a second ÷P output, **bench-test**), CH5 run-start reset | o1 → T3.C CH4; o2 → word bit 2 (200 ns) |
| **T3.C MASTER** | OR+VETO | CH1 PAIR, CH2 PAIR-W, CH4 SINGLE÷P, CH5 CLOCK, CH6 VETO = BUSY | o1 → DREAM TCM trigger in; o2 → digitizer TRG-IN; o3 → T4.B CH1; o4 spare |
| **T3.D BUSY** | OR | CH1 TCM busy, CH2 N93B out, CH4 digitizer busy (or CH3/CH6 if the TCM level needs the second DAC) | o1 → T3.C CH6; o2–o4 spare (o2 could gate a live counter) |
| **T4.A CLOCK** | PULSE GEN 1 Hz (or PATTERN GEN) | — | o1 → T3.C CH5; o2 → word bit 3 (200 ns); o3 → T5.A CH2; o4 spare |
| **T4.B FANOUT** | FANOUT | CH1 MASTER | o1 → V1742 TR0; o2 → V1742 TR1; o3 → N93B start; o4 → T5.A CH4 (accepted) |
| **T4.C CNT-A** | COUNTER | W1, W2, P1, P2 | — |
| **T4.D CNT-B** | COUNTER | LEG1, LEG2, SINGLE, PAIR | — |
| **T5.A CNT-C** | COUNTER | PAIR-W, CLOCK, ACCEPTED, BaF₂ (DISCR, its own threshold) | — |
| T5.B, T5.C | spare | or W1′, W2′ at the second wall threshold for PAIR-W (two-threshold option) | |
| T5.D | spare | or a DIGITAL GENERATOR for the run-start reset of T3.B CH5 if the API cannot reset the divider (bench test T1) | |

**Count:** 17 sections used. 4 boards (16) only if one scaler section is dropped; **5 boards recommended**: 3 spare
sections, which n_TOF showed we need (PLAN §1 lesson 4: M2 D1 input died; M1 went offline). Add **1 spare board** on
the shelf (PLAN §1 lesson 4, "and a spare board"). n_TOF ran 6 boards for 4 arms (MAP).

Wall/plastic thresholds: the n_TOF values (walls +15/+16 mV, plastics −30/−38 mV after the FIFO, RM top box) are for
½ MIP; PAIR-W wants 0.35–0.40 MeV (FL §5.1.1), i.e. ~1.2–1.3 × the ½-MIP setting (estimate: 0.35–0.40 / 0.30).

### 1.5 Can it fit in 2 N1081Bs? Only by giving things up

The synchronous **LUT** (6 inputs → any 4 outputs, UM p. 30) could take one arm in one section: walls on CH1,2,4,5
(positive DAC), the two plastics on CH3,CH6 (the second DAC, negative): outputs LEG, W-OR, P-OR, LEG copy. A third LUT
makes SINGLE, PAIR, PAIR-W from LEG1, LEG2, W1, W2. Then:

| board.sec | function |
|---|---|
| A.A / A.B | ARM1 / ARM2 LUT (legs) |
| A.C | PHYS LUT: SINGLE, PAIR, PAIR-W, (PAIR OR PAIR-W) |
| A.D | PRESCALE |
| B.A | MASTER OR+VETO (4 outputs: TCM, TRG-IN, TR0, N93B: no TR1, no accepted scaler) |
| B.B | BUSY OR |
| B.C | CLOCK |
| B.D | one COUNTER section (4 scalers) |

What is lost: 4 scalers instead of ~13 (no per-leg or per-arm rates, no accepted count except the digitizer's event
counter); trigger-word bits only where an output is left (about 2); no spare section; one master copy short; legs on a
synchronous function with 10 ns jitter that we have never run (PLAN §2.3 says coarse timing is acceptable at LNL, but it
is untested); variant (b) needs the two ends of each liquid bar summed in the FIFO (4 PMTs per arm do not fit on
CH3/CH6), which needs 4 more splits. **Not recommended.** A middle path: LUT arms (saves 4 sections) + everything
else as in §1.4 = 13 sections = 4 boards.

Another middle path (estimate, not costed in any local file as a set): keep 3 N1081Bs and move the BUSY OR and the master
fan-out to a CERN-pool LeCroy 429 logic fan-in/fan-out (11.52 CHF/month, 102 in stock, EPOOL §2), and scalers to a
CAEN N1145 (44.73 CHF/month, EPOOL §2; its 4 channels and its readout interface **to check**). That loses the "Claude
drives it over the API" property for those functions (PLAN §1 lesson 12).

**Answer: 2 are not enough. 5 are needed for the full list with spares (4 at the minimum); a spare board on top.**

---

## 2. Connection table

Length rule (estimate where not stated): **~5 ns per metre** of LEMO 00 coax (INV `lemo_ntof`: "16 ns ≈ 3.2 m, 5 ns ≈
1 m, 2 ns ≈ 40 cm, 1 ns ≈ 20 cm"). Within one N1081B or between adjacent sections: 1 ns; between modules in one bin:
2 ns; bin to digitizer crate (next rack slot): 5 ns. **Detector → rack: the n_TOF as-built lengths are not documented
in any local file** (the only as-built lengths are the DREAM FEU cables, 1.5–2 m, `nTof_x17_DAQ/config/mapping_tables/
detector_mapping.png`), and **the LNL rack distance is unknown** (PLANPY task L3: "cable path to the control room").
Proposal (estimate): put the NIM bin(s) and the digitizer on a rack within ~3 m of the stand, so n_TOF's 16 ns (3.2 m)
cables reach, and only Ethernet/USB/fibre go to the control room. If the rack is farther, the detector runs become long
RG58/BNC cables (length to set when L3 is answered), with LEMO↔BNC adapters at both ends.

"Matched" = timing-critical, cut/choose identical lengths in the group; "trim" = relative timing set by the N1081B
gate&delay (5 ns steps), so length is free within ~±50 ns; "free" = not timing-relevant.

Connector key: L00 = LEMO 00 (presumed for n_TOF-style cables, INV `lemo_ntof`); MCX at the digitizer is **to check**
(no local file gives the V1742 or DT5730SB input connector; CAEN's public data sheets, not read here); "?" = unknown, to check.

| # | from (device, port) | to (device, port) | signal | conn. from → to | qty (a) | qty (b) | length | matching |
|---|---|---|---|---|---|---|---|---|
| D1 | wall arm k, ganged output S1T…S4B | rack, split input | wall end | LEMO (series ?) → L00 | 16 | 16 | detector run: 16 ns (3.2 m) if rack ≤ 3 m; else ? m | **matched, all 16** (T vs B of a segment within ~0.5 ns; estimate) |
| D2 | split out 1 | digitizer input ch 0–15 | wall end | L00 → MCX? (adapter) | 16 | 16 | 5 ns | **matched** (one cable type; offsets calibrated on cosmics) |
| D3 | split out 2 | 428F#k section s, inputs T and B | wall end | L00 → L00 (428F connector ?) | 16 | 16 | 2 ns | **matched per T/B pair** (the sum) |
| D4 | 428F#k section s out | T1.A/B CH1,2,4,5 | segment sum | L00 → L00 | 8 | 8 | 2 ns | matched within an arm (~1 ns); arms trimmed |
| D5 | PMT base (plastic / liquid) | rack, PMT FIFO input | PMT anode | BNC? (BNC at n_TOF, MAP `_module2`) → L00 via adapter | 4 | 8 | detector run, as D1 | matched within an arm |
| D6 | PMT FIFO out 1 | digitizer input | PMT | L00 → MCX? | 4 | 8 | 5 ns | matched |
| D7 | PMT FIFO out 2 | T1.C/D inputs | PMT | L00 → L00 | 4 | 8 | 2 ns | matched within an arm |
| D8 | BaF₂ PMT | rack, LEMO T | γ monitor | ? → L00 | 1 | 1 | detector run | free |
| D9 | BaF₂ T out 1 | digitizer input | γ monitor | L00 → MCX? | 1 | 1 | 5 ns | free |
| D10 | BaF₂ T out 2 | T5.A CH5 (counter, DISCR) | γ monitor | L00 → L00 | 1 | 1 | 2 ns | free |
| L1 | T1.A/B o1 | T2.A/B CH1 | W → leg | L00 | 2 | 2 | 1 ns | trim (G&D +20 ns) |
| L2 | T1.A/B o2 | T3.A CH1/CH2 | W → PAIR-W | L00 | 2 | 2 | 2 ns | **equal for the two arms** (or trim) |
| L3 | T1.A/B o3 | T4.C CH1/2 | W → scaler | L00 | 2 | 2 | 2 ns | free |
| L4 | T1.C/D o1 | T2.A/B CH2 | P → leg | L00 | 2 | 2 | 1 ns | trim |
| L5 | T1.C/D o2 | T4.C CH4/5 | P → scaler | L00 | 2 | 2 | 2 ns | free |
| L6 | T2.A/B o1 | T2.C CH1/2 | LEG → SINGLE | L00 | 2 | 2 | 2 ns | free |
| L7 | T2.A/B o2 | T2.D CH1/2 | LEG → PAIR | L00 | 2 | 2 | 2 ns | equal for both arms (or trim) |
| L8 | T2.A/B o3 | T4.D CH1/2 | LEG → scaler | L00 | 2 | 2 | 2 ns | free |
| L9 | T2.C o1, o2 | T3.B CH1, CH2 | SINGLE → ÷P | L00 | 2 | 2 | 1 ns | free |
| L10 | T2.C o3 | T4.D CH4 | SINGLE → scaler | L00 | 1 | 1 | 2 ns | free |
| L11 | T2.D o1 / o2 | T3.C CH1 / T4.D CH5 | PAIR | L00 | 2 | 2 | 2 ns | free |
| L12 | T3.A o1 / o2 | T3.C CH2 / T5.A CH1 | PAIR-W | L00 | 2 | 2 | 1–2 ns | free |
| L13 | T3.B o1 | T3.C CH4 | SINGLE÷P | L00 | 1 | 1 | 1 ns | free |
| L14 | T4.A o1 / o3 | T3.C CH5 / T5.A CH2 | CLOCK | L00 | 2 | 2 | 2 ns | free |
| W1 | T2.D o3, T3.A o3, T3.B o2, T4.A o2 | digitizer inputs (word bits 0–3) | trigger word | L00 → MCX? (attenuator if the input range is < NIM swing: to check) | 4 | 4 | 5 ns | free (200 ns stretch) |
| M1 | T3.C o1 | DREAM TCM trigger in | master trigger | L00 → LEMO (NIM, PLAN §4.1) | 1 | 1 | ? (TCM location at LNL unknown; FEUs sit at the chambers, 1.5–2 m cables) | free (DREAM latency absorbs µs, PLAN §1 lesson 11) |
| M2 | T3.C o2 | V1742 TRG-IN | master → digitizer | L00 → LEMO? | 1 | 1 | 5 ns | free (sets window position) |
| M3 | T3.C o3 | T4.B CH1 | master → fan-out | L00 | 1 | 1 | 1 ns | free |
| M4 | T4.B o1, o2 | V1742 TR0, TR1 | fast trigger (DRS4 timing reference) | L00 → LEMO? | 2 | 2 | 5 ns | **matched to each other** |
| M5 | T4.B o3 | N93B start | hold gate start | L00 → N93B (connector ?) | 1 | 1 | 2 ns | free |
| M6 | T4.B o4 | T5.A CH4 | accepted → scaler | L00 | 1 | 1 | 2 ns | free |
| B1 | DREAM TCM busy (LEMO to fit) | T3.D CH1 (or CH3/6) | DREAM busy | LEMO (to choose: L00) → L00 | 1 | 1 | ? (as M1) | short is better; the hold gate covers the gap (PLAN §4.2) |
| B2 | N93B output | T3.D CH2 | hold gate | ? → L00 | 1 | 1 | 2 ns | free |
| B3 | V1742 busy out | T3.D CH4 | digitizer busy | ? (V1742 busy connector to check) → L00 | 1 | 1 | 5 ns | free; optional (PLAN §5.3: x730 effectively never busy; V1742 ~110 µs, guess, hidden by DREAM) |
| B4 | T3.D o1 | T3.C CH6 | BUSY → veto | L00 | 1 | 1 | 1 ns | free |
| | **total signal cables** | | | | **112** | **124** | | |

Not counted above (no LEMO): HV, bias, LV, network, digitizer link (§4).

**Digitizer variant: 4 × DT5730SB instead of the V1742** (PLANPY `dig` fallback). Drop M2, M4, B3 (4 cables); add
4 TRG-IN copies (T3.C o2, o4 and T4.B o1, o2; T4.B o3/o4 stay N93B/accepted) and optionally 4 busy lines into T3.D
(OR on CH1–6 uses all six inputs; TCM busy, N93B and 4 busy = 6), 3 clock daisy-chain cables CLK-OUT → CLK-IN
(connector **to check**; EPOOL §4 "the clock distribution of the DT5730 is to check in the CAEN manual"), 4 USB
cables (or an optical CONET daisy chain + A4818). Net LEMO: +0 to +4. Input connector of the DT5730SB: **to check**.
The 2 Vpp / 0.5 Vpp input ranges of the x730 are from memory, not a local file: check that a NIM word bit (−0.8 V)
and the wall pulses fit.

**Two-threshold wall option:** +8 cables (a second output of each 428F section → T5.B/C) and PAIR-W fed from
T5.B/C instead of T1.A/B (L2 moves, no net change). Needs ≥ 2 outputs per 428F section: **to check**.

---

## 3. Totals

### 3.1 Cables by class (§2 table, tallied; V1742 option)

| class | where | (a) | (b) | n_TOF stock (INV `lemo_ntof`, Dylan's estimate) |
|---|---|---|---|---|
| detector runs (16 ns if rack ≤ 3 m) | D1, D5, D8, M1, B1 | 23 | 27 | 60 × 16 ns |
| 5 ns (~1 m) | D2, D6, D9, W1, M2, M4, B3 | 29 | 33 | 60 × 5 ns |
| 2 ns (~40 cm) | D3, D4, D7, D10, L2/3/5–8/10–12/14, M5, M6, B2 | 52 | 56 | 20 × 2 ns |
| 1 ns (~20 cm) | L1, L4, L9, L13, M3, B4 | 8 | 8 | 20 × 1 ns |
| **total** | | **112** | **124** | ~160 |
| **with 20 % spares** (rule: +20 % per class, rounded up) | | **135** | **149** | |

Does n_TOF's set cover it? **In number, yes (~160 against 135–149). In length classes, not as cut:** the 2 ns stock (20)
is short by ~32–36 (+ spares). In-bin links that are not timing-critical can use 5 ns cables: (a) then needs 29 + 32
= 61 × 5 ns (stock 60), (b) 33 + 36 = 69 (stock 60, the rest from 16 ns cables). The matched groups (D1/D3/D5, D2/D6,
M4) must each be one length from one batch. The n_TOF counts are Dylan's estimate, not a count (INV), so ask n_TOF for a
count by length (ITEMS `splitters` question).

Long runs: if the rack is more than ~3 m away the 23–27 detector runs need new, longer cables (RG58 BNC, ~€6–15 each
plus adapters: guess) and 2 × (16 + PMTs) LEMO↔BNC adapters.

### 3.2 Splits, terminators, adapters

| item | (a) | (b) | +20 % spares | note / source |
|---|---|---|---|---|
| LEMO Ts (or 50 Ω resistive splitters) | 17 (16 wall + BaF₂) | 17 | 21 | n_TOF ~30 Ts (INV `lemo_t_ntof`): covered. Resistive splitters: PLANPY `split` "~20" |
| LEMO 50 Ω terminators | ~12 (estimate: unused FIFO outputs and any T into a high-Z input; the 428F output count is unknown) | ~14 | 15–17 | N1081B inputs have internal 50 Ω (UM §11), so none there |
| LEMO 00 → MCX adapters or cables (digitizer inputs) | 25 (16 wall + 4 PMT + 1 BaF₂ + 4 word) | 29 | 30 / 35 | only if the inputs are MCX (to check). Not likely in n_TOF's set (their digitizers were ADQ14) |
| BNC → LEMO adapters (PMT runs, if the bases are BNC) | 5 | 9 | 6 / 11 | n_TOF plastics were BNC (MAP) |
| LEMO ↔ BNC for long RG58 runs (only if the rack is far) | 2 × 21 = 42 | 2 × 25 = 50 | +20 % | conditional |
| SMA ↔ LEMO adapters (only if the resistive splitter is an SMA part such as Mini-Circuits ZFRSC-42-S+) | 3 × 16 = 48 | 48 | 58 | ZFRSC-42-S+ is in ITEMS/CAT; that it is SMA is my recollection, **to check** |
| attenuators for word bits (if the digitizer range is < NIM) | 0–4 | 0–4 | | to check |

Compared with plan.py ("~20 Ts, ~20 adapters", PLANPY `lemo`): the Ts are fine; the adapters are ~30–40 of a type n_TOF
probably does not have, so they must be bought or found (LNL).

### 3.3 NIM slots

| module | width | (a) | (b) |
|---|---|---|---|
| N1081B | double (UM line 551) | 5 × 2 = 10 | 10 |
| N93B | single? (to check) | 1 | 1 |
| 428F / N625 (2 wall + 1 or 2 PMT) | single? (to check) | 3 | 4 |
| **total** | | **14** | **15** |

One 12-slot bin holds it only with 4 N1081Bs in (a) (8 + 1 + 3 = 12, full). **Plan 2 bins** (or 1 bin + the "large NIM
module" kept with DREAM at CEA, if it is a usable bin: ask Stephan, PLANPY `nimbin`). PMT HV, if N1470s, is extra
(2–3 modules; width to check). +12 V load: 5 N1081B × 1.5 A = 7.5 A at 12 V (DS) — check against the pool bin
supply UEP22M (300 W, rail currents not in any local file).

### 3.4 Digitizer channel map (V1742: 32 + 2 ch; the 4 DRS4 groups of 8 and TR0 → groups 0–1, TR1 → groups 2–3 are from memory, to check)

| ch | (a) small plastics | (b) liquid, 8 PMTs |
|---|---|---|
| 0–7 | wall arm 1: S1T S1B S2T S2B S3T S3B S4T S4B | same |
| 8–15 | wall arm 2: same order | same |
| 16–19 | plastic A1a, A1b, A2a, A2b | liquid arm 1: bar1 L, bar1 R, bar2 L, bar2 R |
| 20–23 | 20 BaF₂; 21–23 spare | liquid arm 2: bar1 L, bar1 R, bar2 L, bar2 R |
| 24–27 | word: PAIR, PAIR-W, SINGLE÷P, CLOCK | 24 BaF₂; 25–28 word |
| 28–31 | spare (4) | 29–31 spare (3) |
| used | **25** (7 spare) | **29** (3 spare) |

4 × DT5730SB (32 ch) maps the same way, one 8-ch unit per row pair (units 1–2 walls, 3 PMTs, 4 word + BaF₂ + spares). 3 units
(24 ch) do not fit (a) with a 4-bit word. **The 12-PMT upgrade needs 33 channels: over 32** (drop to a 3-bit word = 32 exactly,
no spare, or a second board).

---

## 4. Other items in this subsystem (what a complete list needs; plan.py HARDWARE gaps marked ✗)

| item | qty | why | status / source | price (source) |
|---|---|---|---|---|
| ✗ **N1081B: 3 more** (5 in all, §1.4) | +3 | full function set + spare sections | rent: CERN pool CEP-0594, **only 5 in stock** (EPOOL §2); ask n_TOF for the 4 non-Dylan boards; LNL pool; CAEN loan | 70.30 CHF/month each (EPOOL §2) → 3 × 2 months ≈ 422 CHF ≈ €450 (×1.07, PLANPY BUDGET); buy €6,980 each (CAEN) |
| ✗ spare N1081B on the shelf | 1 | PLAN §1 lesson 4, §11 | as above | same |
| ✗ second NIM bin + supply + fan tray | 1 | §3.3: 14–15 slots | rent CERN pool UEN01 + UEP22M + UEL02M; or CAEN N8302P 5-slot + N8315 | 12.18 + 27.40 + 6.09 = 45.67 CHF/month (EPOOL §2); 5-slot 7.57 + 15.14; buy NIM8303/30 €5,110 (CAEN) |
| first NIM bin (in plan.py) | 1 | | rent as above | same |
| N93B (in plan.py) | 1 | hold gate | rent CEP-4869 | 14.96 CHF/month (EPOOL); new €2,720 (CAEN) |
| linear FIFOs (in plan.py "3–4") | (a) 3, (b) 4 | 2 wall sums + 1–2 PMT fan-outs; +1 for the two-threshold option if the 428F has too few outputs | rent 428F CEP-4546, 16 in stock | 14.76 CHF/month (EPOOL); N625 €2,290 (CAEN) |
| ✗ **wall SiPM bias supply ~54 V** and its cables | 1–2 supplies (1 per wall or shared), 2 cables | ~54 V, ~0.2 mA per wall (SIPM §1) | plan.py only says "SiPM bias from the walls' own supplies" (PLANPY `hv` detail): confirm with PF/INFN which supply and connector; the 20 board power cables per wall come with the wall (WALLDOC 2026-05 list) | buy fallback EA-PS 3080-05 C €917 incl. VAT (CAT line 66; ITEMS `lvsipm`) |
| ✗ **LV for the wall summing/interface boards** (if they need it) | ? | INFN amplifier boards need ±6 V, < 100 mA (WALLDOC 2025-10 notes); whether the n_TOF summing boards had amplifiers is not written down | ask Dylan/INFN. Dylan rented a TTi TSX3510P 35 V/10 A at n_TOF 30 Jun–17 Jul 2026 (EPOOL §1), purpose not recorded | pool TTi TSX1820P 17.31 CHF/month (EPOOL §2) as a guess of the type |
| ✗ PMT HV channels | (a) 5, (b) 9 (+ BaF₂ included); upgrade 13 | negative HV for every PMT | PLANPY `hv` borrows "1 CAEN unit" from LNL: 1 N1470 = 4 ch is not enough | N1470 43.26 CHF/month (EPOOL), 2–3 units; buy €4,780 each (CAEN) |
| ✗ SHV cables (PMT HV) | (a) 5, (b) 9, +20 % | | buy or LNL | €64 per 10 m SHV–SHV RG58 (CAT line 98) |
| ✗ LEMO→MCX adapters/cables | 30 / 35 | §3.2 | buy (or LNL) | no price (web search found none): guess €15–40 each |
| ✗ LEMO 50 Ω terminators | 15–17 | §3.2 | n_TOF small connectors (INV `lemo_t_ntof`, count unknown) or buy | no price: guess €15–30 each |
| ✗ BNC→LEMO adapters | 6 / 11 | §3.2 | n_TOF / buy | €24 (CAT line 97, Farnell ABF.00.250.CTA) |
| Ts / resistive splitters (in plan.py) | 21 | §3.2 | n_TOF Ts / buy splitters | T €12–30 (PLANPY BUDGET "If no n_TOF LEMO loan"); BNC-T €4 to ZFRSC-42-S+ €84 (ITEMS `splitters`; CAT line 99) |
| LEMO 00 cables (in plan.py) | 135 / 149 | §3.1 | n_TOF loan, very likely (PLANPY `lemo`) | €49 made up (CAT line 95, koax24) or ~€35 home-made (plug €15.85, CAT line 96) |
| LEMO for the TCM busy (in plan.py `busy`) | 1 socket + 1 spare | | Dylan solders it | no price: guess €15–25 |
| ✗ digitizer link | V1742: 1 CONET fibre + A4818 + USB3 cable; DT5730SB: 4 USB cables or fibre + A4818 | readout | PLANPY `vme` has the A4818. Fibre length/price: ask CAEN (PLAN §6). USB limits the PC to a few metres: a mini-PC by the rack (ITEMS `v1730pc`) | A4818 €1,080 (CAEN) or pool 27.04 CHF/month (EPOOL); mini-PC €500–1,500 guess (ITEMS `v1730pc`) |
| ✗ DT5730 clock cables | 3 | only for the DT5730SB option | CAEN / pool | no price |
| ✗ γ-monitor self-triggered readout | 1 ch | finding 5 | CERN pool DT5720B DPP-PSD, 5 in stock | 54.08 CHF/month (EPOOL §2, §4) |
| ✗ Ethernet cables + ports | ~11 ports: 5 N1081B, 1–2 PDU, 1 HV, 1 DAQ PC, 1 mini-PC (if any), 1 webcam, 1 uplink; ~12 cables + 4 spare, 1–3 m in the rack, uplink length ? | control | Dylan's switch (PLANPY `switch`; port count not recorded: check ≥ 12) | 24-port TP-Link TL-SG1024D €82 (CAT line 100); patch cables no price (guess €3–10) |
| switched PDU (plan.py: 1) | 2 recommended | 5 N1081Bs in two bins + readout | buy | NETIO 4KS ~£245 (~€290), 8KS ~£438 (~€520), Gude 8226-1 €741 (PLAN §7.2) |
| ✗ power strips | 2–3 | non-switched loads | LNL / buy | no price |
| ✗ UPS for PC/NAS | 1 | mains glitch (PLAN §11) | buy/LNL | €0.5–1 k guess (PLAN §11) |
| ✗ oscilloscope ≥ 500 MHz, 4 ch | 1 | commissioning, busy level/polarity (PLAN §4.2, T2) | borrow LNL (ask); not in the CERN pool list (EPOOL) | no price |
| ✗ analog pulser / LED | 1 | FIFO/digitizer checks, PMT single-pe (LIQ §7 item 6) | borrow LNL (ask); logic pulses come from an N1081B section | no price |
| ✗ webcam on the crates | 1 | read touchscreens remotely (PLAN §11) | buy | no price |
| ✗ rack / table for 2 bins + VME crate | 1 | | LNL (ask) | no price |

---

## 5. Prices, collected

| line | price | source |
|---|---|---|
| N1081B | €6,980 new; 70.30 CHF/month | CAEN line 23; EPOOL §2 CEP-0594 |
| N93B | €2,720; 14.96 CHF/month | CAEN line 26; EPOOL CEP-4869 |
| N625 / 428F | €2,290; 14.76 CHF/month | CAEN line 25; EPOOL CEP-4546 |
| NIM bin | €5,110 (NIM8303/30), €4,390 tender; pool 45.67 CHF/month with PS + fans | CAEN line 29; CAT line 63; EPOOL |
| V1742 | €9,500 | CAEN line 22 |
| VME8004B + A4818 | €3,680 + €1,080 | CAEN lines 18, 21 |
| DT5730SB | 124.38 CHF/month (pool); $4,995 reseller, low confidence | EPOOL CEP-0579; CAT line 52 |
| DT5720B | 54.08 CHF/month | EPOOL CEP-0540 |
| N1470 | €4,780; 43.26 CHF/month | CAEN line 30; EPOOL CEP-0422 |
| LEMO 00 cable | €49 made up; plug €15.85 | CAT lines 95–96 |
| LEMO↔BNC | €24 | CAT line 97 |
| T | €12–30 | PLANPY BUDGET line "If no n_TOF LEMO loan" |
| splitter | €4 (BNC-T) – €84 (ZFRSC-42-S+) | ITEMS `splitters`; CAT line 99 |
| SHV 10 m | €64 | CAT line 98 |
| 54 V supply | €917 incl. VAT | CAT line 66 |
| switch 24 port | €82 | CAT line 100 |
| PDUs | ~€290 / ~€520 / €741 | PLAN §7.2 |
| UPS | €0.5–1 k guess | PLAN §11 |
| LEMO→MCX, LEMO terminator, LEMO socket, Ethernet cables, scope, pulser, strips, webcam | no price (guess where given) | web search found none |

**Rough extra cost of this audit over plan.py (estimate):** 3 more N1081B + 1 bin rented for 2 months ≈ 520 CHF ≈ €560;
2 more N1470 ≈ 175 CHF ≈ €190; ~35 LEMO→MCX + ~17 terminators ≈ €0.8–1.9 k (guess); SHV ≈ €0.1 k; DT5720B ≈ €115. If the
pool cannot supply the N1081Bs, buying 3 is €20,940 (CAEN).

---

## 6. Assumptions and open questions

### Assumptions made
1. One wall threshold serves both the leg and PAIR-W (PLAN §3.4 reading); two thresholds = +2 sections, +8 cables.
2. Legs, SINGLE, PAIR, PAIR-W on asynchronous AND/OR as at n_TOF (not LUT).
3. Rack within ~3 m of the stand (estimate), so n_TOF's 16 ns cables are the detector runs.
4. PMT legs through a linear FIFO (one PMT per section), walls through Ts + 428F sums, as at n_TOF after 17 Jul 2026.
5. In (b), each liquid PMT is discriminated on its own and ORed (4 per arm), not summed per bar.
6. The clock section doubles as the test pulser (not both at once).
7. The hold gate is the N93B (task statement); PLAN §4.2 had a 1–10 µs N1081B gate instead, which would need another section.
8. Digitizer inputs MCX, V1742 TR0/TR1 and busy outputs on LEMO: from memory, not from a local file.
9. Feeding SINGLE into two inputs of the SCALER section gives two identical ÷P outputs (bench test T1).

### Open questions
| # | question | who |
|---|---|---|
| 1 | **Accept 5 N1081Bs (and a second bin)?** Or take the LUT / pool-glue middle paths (§1.5)? | Dylan |
| 2 | **Rack position at LNL and the cable path** (L3); can the electronics sit next to the stand? | Pierfrancesco |
| 3 | **γ monitor readout:** a self-triggered channel (DT5720B) or only a scaler? | Dylan / PF |
| 4 | n_TOF as-built detector-to-rack cable lengths and types for the walls and plastics (were the n_TOF LEMO 16 ns cables the detector runs?) | Dylan / n_TOF |
| 5 | Count of n_TOF LEMO cables by length, Ts, adapters (any LEMO→MCX? terminators?); can the 4 other N1081Bs (not Dylan's rentals) be lent? | n_TOF |
| 6 | Will the pool let 5–6 N1081Bs (all its stock), 2 bins, N93B, 428Fs go to LNL; UEP22M +12 V current for 5 N1081Bs? | CERN pool |
| 7 | Wall output connector series, signal polarity, bias supply model and connector; do the summing boards need LV (±6 V)? What did the TTi TSX3510P power at n_TOF? | INFN (Cisbani, D'Incecco) via PF; Dylan |
| 8 | PMT bases (and BaF₂ PMT): signal and HV connectors; HV channels available at LNL (5–9 needed) | Pierfrancesco |
| 9 | Digitizer from the LNL pool: V1742 or DT5730? Input connectors and ranges, TR0/TR1, busy out, DT5730 clock sync, fibre length | PF / CAEN |
| 10 | TCM location at LNL, its trigger-input level/impedance, busy level/polarity; is the "large NIM module" a usable bin? | Stephan (CEA) |
| 11 | 428F/N625: inputs and outputs per section, width; LUT jitter; even-only P; 1 Hz from the pulse generator | CAEN / bench T1 |
| 12 | Trigger word: 3 or 4 bits? (4 fits 32 ch now; the 12-PMT upgrade forces 3) | Dylan |
| 13 | LNL: oscilloscope, analog pulser, rack, power strips, network uplink | Pierfrancesco |
