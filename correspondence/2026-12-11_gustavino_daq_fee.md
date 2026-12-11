# 10–11 Dec 2026: Carlo Gustavino offers another DAQ and front end (APV25 + MPD, CAEN V2495)

Recorded 2026-12-11 from Dylan's CERN mailbox, thread "Some number". Carlo Gustavino (INFN Roma 1) is a co-proponent.
The investigation of his suggestions is in `daq/APV25_VS_DREAM.md` and on the LNL page, tab "MM readout".

## 1. Messages

1. **Carlo, 10 Dec 17:27.** He read the proposal ("much better than the PF draft"). He is looking for an alternative
   DAQ and front-end electronics, and he asks for four numbers: x strips and y strips per Micromegas, scintillator bars
   per plane, and photomultipliers per arm.
2. **Dylan, 10 Dec 17:46 (reply).** We plan to borrow the same DREAM DAQ from CEA that we used at n_TOF. Getting it
   from CEA will take some effort, so an easy replacement would be interesting. The numbers:
   - per Micromegas, 512 strips on x and 512 on y (about 450 usable on y, since the edges are dead);
   - per SiPM wall, 10 readouts if we sum channels as at n_TOF (5 top, 5 bottom);
   - PMTs: hopefully 4 per wall (up to 6), for the liquid scintillators, or the 30 × 20 × 2 cm plastics of n_TOF;
   - for two walls: 2048 Micromegas channels, 24 SiPM readouts, 8 PMTs, and a couple of spares (γ monitor, trigger
     record).

   He also mentions the simulations of a finite X17 decay length.
3. **Carlo, 11 Dec 14:12.** Two proposals and a figure (`2026-12-11_gustavino_v2495_trigger.png`).
   - **Trigger.** A **CAEN V2495** (VME FPGA logic unit, 160 digital inputs, 32 outputs) fed by an **LNGS FEE card**.
     The FEE card takes the SiPMs, sends analog sums to a digitizer (32 analog signals) and logic signals to the
     V2495. The V2495 masks the inputs, latches the channel pattern, forms the trigger and gives a timestamp over VME.
     His trigger logic is the coincidence of 2 clusters of adjacent scintillator bars (1 cluster = 1 to 3 adjacent
     bars fired). On a trigger, the strip pattern and the fired PMTs are recorded.
   - He asks whether the n_TOF configuration (10 channels per wall) is acceptable. It "would simplify everything":
     only 20 SiPM channels and 10 PMT channels.
   - **Micromegas.** The JLab system: front-end cards with the **APV25** chip (CERN, LHC trackers), 128 channels per
     chip, default 27 samples of 25 ns (675 ns deep). The analog signals go to a JLab module that reads 16 APV25
     (2 chambers). This module is the **MPD** (Multi-Purpose Digitizer, INFN Genova). He asks whether 25 ns sampling
     would help the analysis.
   - **Costs, as he gives them.** The V2495 **can be borrowed from LNGS**. With the n_TOF configuration no money is
     needed. A high-granularity trigger needs mezzanine cards to reach 160 channels, ~4 k€ with the cabling. The
     Micromegas side costs the MPD module(s), 6 k€, plus interconnecting cards and shielded flat cables.
   - His concern is time, especially the delivery time of anything made outside.
4. **Carlo, 11 Dec 14:29.** A thesis figure of APV25 waveforms on adjacent strips, each fitted to get the start time
   and the peak amplitude (`2026-12-11_gustavino_apv25_waveforms.png`).

5. **Dylan, 11 Dec 14:59 (reply, before the investigation).** Concrete options are welcome. He will look on the train.
   10 SiPM channels per wall is fine for the test. He reads the V2495 offer as good news about a loan ("the digitizer
   loan"). On cost, he thinks the largest gain in physics reach per euro at LNL comes from full-acceptance
   calorimetry, but he will weigh and simulate the APV option.
6. **Dylan, 11 Dec 19:25 (reply).**
   - **APV25:** it looks difficult. It reads only ~30 samples per trigger at 25 ns, a ~700 ns window. The drift gap is
     ~30 mm, so the full-gap drift time is 1 to 2 µs, depending on the gas, the drift field and the humidity in the
     chamber (a problem he is working on). It might be made to work if we really wanted it (or if the specs are
     wrong), but it seems better to focus on DREAM. He asks for Carlo's thoughts.
   - **Trigger:** still working on it and on Carlo's ideas. The current plan is a single-arm and a double-arm trigger,
     with the single-arm trigger prescaled as the rate requires. A page describing and visualizing the plan will
     follow (the Trigger tab of the items page, `lnl-test-items.html#trigger`).
   - He links the MM readout tab (`lnl-feasibility.html#mmro`) as an AI-written report to skim.

## 2. The module to borrow

**CAEN V2495**, from **LNGS**, with the **LNGS FEE card** in front of it (named in Carlo's figure). Recorded in
`planning/plan.py` (the N1081B line's fallback and the questions for Carlo). Still to ask him: who at LNGS holds it,
whether the FEE card and the mezzanines come with it, and whether the FEE card takes our summed wall signals and PMTs.

## 3. What we make of it (details in `daq/APV25_VS_DREAM.md`)

- **Micromegas: stay with DREAM.** The APV25 records at most ~30 samples of 25 ns (~0.7 µs). With the baseline gas
  (93/5/2) the electrons take 1.8 µs to cross the 3 cm drift gap (`gas/GAS_STUDY.md` §6, item 7), so the APV25 would
  see about a third of each track. The segment angle and the drift-velocity calibration need the whole column.
  The APV route also costs ~€16k (€11–27k) and months of integration, against ~€2k of cash for the DREAM loan.
- **The same money is better spent on the energy measurement.** The liquid calorimeter with 2 bars per arm costs
  ~€7k and cuts the beam days to 3σ from ~200 to ~40 (Reach vs cost tab, scaling estimate).
- **Trigger: keep our N1081B plan** (`x17_facility_search/daq_trigger/PLAN.md` §3), with the wall-only PAIR (§3.4),
  which is already Carlo's "two clusters in coincidence". The V2495 is a good **fallback** if the CERN pool does not
  rent the N1081Bs (that fallback is €14k of N1081Bs in the budget).
- **His question, 10 channels per wall: yes.** It is our plan (20 bars ganged by 4, read at both ends). The PMTs are 8
  (small plastics or 2 liquid bars per arm), or 12 with 3 bars per arm, not 10.
- **His question, 25 ns sampling: not for us.** The window is the limit, not the sampling step. DREAM's 60 ns samples
  already gave the segment angles at n_TOF.
