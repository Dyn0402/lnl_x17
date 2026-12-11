# Micromegas readout: APV25 + MPD against the DREAM loan, and Carlo's V2495 trigger

**2026-12-11.** Carlo Gustavino proposed two things on 11 Dec (`correspondence/2026-12-11_gustavino_daq_fee.md`):
the JLab APV25 + MPD system for the Micromegas, and a CAEN V2495 from LNGS for the trigger. This note compares the
APV25 with DREAM in general, prices both routes in full for the two-arm run, and looks at the trigger. It is the
source of the LNL page's "MM readout" tab. Prices without a quote are marked **guess** or **estimate**; facts we do
not have are marked **(ask)**.

## 0. Summary

1. **We keep DREAM.** The APV25 records at most about 30 samples of 25 ns, so its window is about 0.7 µs. With the
   baseline gas (Ar/CO₂/iC₄H₁₀ 93/5/2) the electrons take 1.8 µs to cross our 3 cm drift gap (`gas/GAS_STUDY.md` §6,
   item 7). The APV25 would therefore see about a third of each track. The segment angle and the drift-velocity
   calibration use the full charge column, so they would be lost or biased. DREAM records as many samples as we
   choose (20 × 60 ns at n_TOF, 32 for 93/5/2).
2. **The APV route costs more cash and more time.** It costs about €16k (range €11–27k) of new hardware, plus about
   2–4 person-months to integrate a new DAQ into run control, the decoders and the reconstruction. The DREAM loan
   costs about €2k (range €1–4k) in shipping, insurance and small parts, and all its software already runs.
3. **The same money buys more reach in the energy measurement.** The liquid calorimeter with 2 bars per arm costs
   about €7k and takes the beam days to 3σ from about 200 to about 40 (Reach vs cost tab, scaling estimate). The APV25
   buys no reach, since it replaces a readout we already have.
4. **Trigger: we keep the N1081B plan, and we ask for the V2495 as its fallback.** Carlo's "two clusters in
   coincidence" is already our wall-only PAIR (`x17_facility_search/daq_trigger/PLAN.md` §3.4). The V2495 is the VME
   version of the DT5495 of architecture C (§5.3 there). It needs external discriminators and new firmware. However, it
   would replace the €14k N1081B fallback in the budget if the CERN pool cannot rent the N1081Bs to LNL.

## 1. The two systems in general

| | APV25 + MPD (JLab, SBS GEMs) | DREAM (CEA, CLAS12 Micromegas) |
|---|---|---|
| chip | APV25, 0.25 µm CMOS, 128 channels; built for the CMS silicon tracker | DREAM, 0.35 µm CMOS, 64 channels; built for Micromegas |
| shaping | CR-RC, ~50 ns peaking | 16 settings, 50 ns to 1 µs |
| sampling | 40 MHz fixed (25 ns) | 1–50 MHz, chosen per run (60 ns at n_TOF) |
| memory | 192-cell analog pipeline (4.8 µs) | 512-cell switched-capacitor array |
| samples per trigger | 27 by default; about 30 at most (**ask Carlo**) → ~0.7 µs | as many as chosen (20 at n_TOF, up to hundreds) |
| trigger latency | < ~4 µs (pipeline length) | several µs; 35 × 60 ns used at n_TOF; max **(ask CEA)** |
| dynamic range | made for silicon: a few silicon MIPs (tens of fC) | 50, 100, 200 or 600 fC, selectable |
| input capacitance | best below ~20 pF (noise ≈ 250 e + 36 e/pF, typical) | designed for up to ~200 pF strips |
| spark protection | on the front-end card (diodes); the chip itself is fragile | on our M1 cards; ran through n_TOF |
| digitizer | MPD (INFN Genova, VME 6U): 16 APV25 = 2048 channels, zero suppression, VME/optical/Ethernet | FEU: 8 DREAM = 512 channels; TCM for trigger and clock; 10 GbE |
| channels for our 2 chambers (2 × 1024) | 16 APV25 cards, 1 MPD | 32 DREAM chips, 4 FEUs |
| dead time per event | ~100–200 µs for 27 samples (estimate: 27 frames of 140 clocks, at 20–40 MHz) | 298 µs for 20 samples (measured, n_TOF); ∝ samples |
| our experience | none | the 2026 n_TOF run: decoders, run control, busy, µTPC reconstruction, calibrations |
| availability | the chips are no longer made; cards from the stock of CMS/RD51-era production **(ask)** | loan from CEA (4 FEUs from the common pool, TCM and rack kept for us) |

**What 25 ns sampling would give.** Finer sampling helps only when the signal is short compared with the window. For
our 3 cm drift the per-strip time is set by the drift and the diffusion, and DREAM's 60 ns samples already gave the
segment angles and the drift velocity per acquisition at n_TOF (`gas/SENSOR_VALUE.md` §2). The limit of the APV25 for
us is the length of its window, not its sampling step. Therefore the answer to Carlo's question is no.

**The window, in numbers.** The drift time across 3 cm is 0.9–1.0 µs for the low-quencher gases and 1.8 µs for 93/5/2
(`gas/GAS_STUDY.md` §6). We also need a few samples before the signal for the pedestal and after it for the tail.
DREAM needs 32 samples of 60 ns (1.9 µs) for 93/5/2. The APV25's 27 × 25 ns = 675 ns covers 37 % of the 93/5/2 drift
and 70 % of the fastest gas. A faster gas or a higher drift field would shorten the drift, but the gas was chosen for
the stability of v against water (`gas/GAS_STUDY.md` §10), and the drift field is limited by what the cathodes hold
(§11).

**Consequence for the measurement.** The opening angle uses the charge centroids in the two chambers, so it does not
need the full column. However, a centroid built from only part of an inclined track is biased toward the part that
was recorded. The segment angle, which the pointing cuts use, needs the full column. The drift velocity from the
duration of the column (the n_TOF method, `gas/SENSOR_VALUE.md` §2) also needs it.

## 2. Full cost of each route for the two-arm run (2 chambers, 2048 channels)

### 2.1 APV25 + MPD (bought)

| line | central | range | basis |
|---|---|---|---|
| MPD module (16 APV25 = 2048 ch) | €6,000 | 5,000–8,000 | Carlo, 11 Dec |
| 18 APV25 front-end cards (16 + 2 spares) | €4,500 | 2,700–7,200 | **guess**: €150–400 per card; a 2013 UVa estimate gives ~$150 per hybrid in bulk; current stock and price **(ask)** |
| 18 interconnect cards, Micromegas connector → APV card | €4,000 | 2,000–6,000 | **guess**: a new card design (with protection) and a small production run; Carlo's "interconnecting cards" |
| 18 shielded flat or HDMI cables | €900 | 500–1,500 | **guess**: €30–80 each |
| VME crate + controller for the MPD | €300 | 0–4,800 | a slot in the scintillator VME crate and a bridge rented from the CERN pool (V3718, 73.55 CHF/month); to buy, VME8004B + A4818 €4,760 (CAEN offer) |
| low-voltage supply for the cards | €300 | 0–1,000 | **guess**; whether the MPD powers the cards **(ask)** |
| **cash, total** | **≈ €16,000** | **≈ €10,000–28,000** | |
| integration: readout (CODA or the MPD software) under `daq_control`, decoder, pedestals and common mode, strip mapping, a new pulse fit, the busy lock with the scintillator DAQ, re-validation of the µTPC on cosmics | 2–4 person-months | | **estimate**; plus Carlo's concern, the delivery times |

### 2.2 DREAM (loan from CEA)

| line | central | range | basis |
|---|---|---|---|
| 4 FEUs, 32 cables, TCM, the DREAM rack | €0 | 0 | loan; the full 8-FEU system carries a €72k liability (`plan.py`, DREAM line) |
| insurance of the loan in transit and at LNL | €500 | 0–1,500 | **guess**; may be covered by the institute's insurance **(ask, already a budget question)** |
| DREAM's share of the CEA/CERN → LNL shipping | €700 | 300–1,500 | **estimate**: a share of the €2k shipping line (the rack is the bulky part); €0 if the CEA shuttle takes it (asked) |
| LV supply (Delta SM3545-D) rented from the CERN pool | €100 | 50–200 | 24.88 CHF/month × 2–4 months (already in the pool-fee line); to buy, TDK-Lambda GEN6-100 €1,850 |
| LEMO on the TCM busy output | €20 | 10–50 | a connector and an afternoon (`daq_trigger/PLAN.md` §4.2) |
| a trip to CEA to collect and return it | €500 | 0–1,000 | **guess**; €0 if shipped |
| **cash, total** | **≈ €1,800** | **≈ €400–4,300** | |
| integration | ~0 | | the n_TOF chain runs as it is: decoders, run control, busy lock, µTPC reconstruction |

**The M1 cards are common to both routes.** With DREAM, slot 1 runs with the 8 M1 cards we have (4 clean CERN cards
on A, B's noisy Italian cards); 4 new CERN cards for B (€8k) are a high-budget upgrade. With the APV25 the
interconnect cards above would take the M1 cards' place **(ask: does the APV card plug into the chamber's own
connector or into the M1 output?)**. Therefore the M1 upgrade is not a saving of the APV route.

### 2.3 What the difference buys elsewhere

The APV route costs about €14k more cash than the DREAM loan. On the Reach vs cost tab (scaling estimates, Cu
hemisphere, 2 arms):

| set-up | added cash | beam days to 3σ (central) |
|---|---|---|
| 4 small plastics per arm (baseline) | €50 | 203 |
| liquid, 2 bars per arm, the 8 borrowed 2″ PMTs | €7,075 (2,720–14,370) | 40 |
| the same, if the 8 PMTs must be bought | + €12,000 (6,000–24,000) | 40 |
| liquid, 3 bars per arm, 12 new 3″ PMTs | €46,220 | 28 |

So €14k pays for the liquid calorimeter and most of the PMT fallback, and that cuts the beam time by about a factor 5.
The APV25 changes no number in this table.

## 3. The trigger: Carlo's V2495 and our plan

**What Carlo proposes.** A CAEN V2495 (VME, user-programmable Cyclone V FPGA) fed by an LNGS FEE card. The V2495 has
2 × 32 LVDS/ECL/PECL inputs and 32 LVDS outputs on the board, and 3 mezzanine slots; three A395A mezzanines (32 inputs
each) bring it to 160 inputs. The FEE card takes the SiPMs, sends analog sums to a digitizer, and sends logic signals
to the V2495. The V2495 masks the inputs, latches the pattern, forms the trigger (two clusters of 1–3 adjacent bars in
coincidence) and gives a timestamp. LNGS lends the V2495. The mezzanines for 160 channels cost ~4 k€ with cabling.

**What we have planned** (`x17_facility_search/daq_trigger/PLAN.md` §0, §3): the n_TOF logic on N1081Bs rented from
the CERN pool. Each leg is wall OR AND plastic OR in 20 ns; PAIR is two legs; SINGLE is one leg, prescaled; PAIR-W is
the wall OR of two arms with no plastic (§3.4); DREAM's busy vetoes the trigger; a trigger word goes into the
digitizer.

| | N1081B plan (ours) | V2495 (Carlo) |
|---|---|---|
| inputs | analog: the N1081B has its own discriminators (NIM, TTL or analog with a threshold) | digital only (LVDS/ECL/PECL; NIM/TTL on an A395D mezzanine): needs discriminators in front (the LNGS FEE card for SiPMs; for our summed walls and PMTs, discriminator modules **(ask)**) |
| logic | fixed functions (coincidence, majority, gate, scaler ÷P), configured by our scripts over its API | any logic in firmware (SCI-Compiler or VHDL): cluster finding, pattern latch, timestamps |
| our tooling | runs today (`trigger_mode.py`, `poll_modules`, configuration as code, read-back) | none; firmware and a VME configuration layer to write |
| proven | n_TOF 2026, 20 ns windows | at LNGS, on their FEE card |
| the "two clusters" trigger | PAIR-W: wall OR of two arms in ±20 ns | cluster finding per wall, then the coincidence |
| cost | CERN pool rental, part of the €600 fee line; €13,960 if 5 N1081Bs must be bought | loan from LNGS; ~€4k of mezzanines only for 160 channels; discriminators extra |

**What the cluster condition adds.** With the walls ganged by 4 (10 outputs per wall), a "cluster of 1–3 adjacent
bars" becomes a cluster of 1 or 2 adjacent segments. The random PAIR-W rate is already below 1 Hz for two arms
(`fresh_look/FRESH_LOOK.md` §5.1.1, estimate). The segment pattern is recorded in the digitizer for every event, so
a cluster-size cut can be applied offline at no cost. Therefore the V2495 adds flexibility we do not need at our rates,
and it costs the tooling we have.

**Where it is valuable.** The V2495 is a good fallback for the N1081B rental, which is still unconfirmed (CERN pool
question). With the ganged walls it needs ~30 discriminator channels in front of it. It is also the natural home of a
per-bar-end trigger (160 channels), if the walls are ever read bar by bar (architecture D).

**Answers to Carlo's two questions.**
1. The n_TOF configuration, 10 channels per wall: yes, this is our plan (20 bars ganged by 4, read at both ends). The
   PMTs number 8 (small plastics or 2 liquid bars per arm), or 12 with 3 bars per arm, not 10.
2. 25 ns sampling: it would not help us, because the APV25 window (~0.7 µs) is shorter than our drift (1–1.8 µs).

## 4. Questions for Carlo

1. Who at LNGS holds the V2495, and for which months could it come to LNL (bench from April, beam June–July 2027)?
2. Does the LNGS FEE card come with it, and does it accept analog signals (our summed SiPM walls and the PMTs), or only
   bare SiPMs? If not, which discriminators would feed the V2495?
3. Is there a firmware for the logic in his figure that we could start from?
4. For the record: the maximum number of APV25 samples per trigger in the JLab system, and whether the MPD powers the
   front-end cards.

## 5. Sources

- Carlo's e-mails and figures: `correspondence/2026-12-11_gustavino_daq_fee.md`.
- MPD: P. Musico (INFN Genova), RD51 WG5 talks ([2011](https://indico.cern.ch/event/132080/contributions/1357028/attachments/98104/140030/RD51-WG5_Musico_140411.pdf));
  the 2014 RD51 electronics school lecture by K. Gnanvo ([pdf](https://indico.cern.ch/event/283108/contributions/1632527/attachments/521957/719949/KG_RD51ElectronicSchool20140203_Lecture.pdf)).
- APV25 status: RD51 "From APV to VMM front ends" ([pdf](https://indico.cern.ch/event/676702/contributions/2818988/attachments/1575628/2488041/From_APV_to_VMM_frontends.pdf));
  SRS overview 2012 ([pdf](https://indico.cern.ch/event/218341/contributions/1519621/attachments/352431/491016/SRS_overview.pdf)).
- DREAM: TWEPP 2014 ([talk](https://indico.cern.ch/event/299180/contributions/1659618/)); our n_TOF measurements in
  `x17_facility_search/daq_trigger/PLAN.md` §1 and §4.
- V2495 and A395A: CAEN product pages ([V2495](https://caen.it/products/v2495/), [A395](https://www.caen.it/products/a395/)).
- Calorimetry reach and cost: `planning/reach_cost.py` → the Reach vs cost tab.
