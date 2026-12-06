# Bill of materials audit: Micromegas, DREAM, LV, HV, gas and slow control for the LNL slot-1 run (two arms)

Written 2026-12-06 from local files only (read-only; no e-mail, no ssh, no web). Scope: what the two Micromegas TPCs need
to run at LNL (June–July 2027), on the CEA cosmic bench (task M4) and in the two-gas bench test of chamber A (task M5).
The scintillators, digitizers and trigger logic are out of scope except where they share a supply or a network.

## 0. How to read this

- **Source abbreviations** (all under `/home/dylan/PycharmProjects/`):
  - `plan.py` = `lnl_x17/planning/plan.py` (HARDWARE lines 240–387, BUDGET 401–422, TASKS M1–M5 lines 149–158, L2 line 208).
  - `GAS_STUDY` = `lnl_x17/gas/GAS_STUDY.md`; `HV_HISTORY` = `lnl_x17/gas/hv_history/HV_HISTORY.md`.
  - `GAS_PANEL`, `SENSOR_OPTIONS`, `ENV_SENSORS` = `x17_facility_search/slow_control/{GAS_PANEL,SENSOR_OPTIONS,ENVIRONMENT_SENSORS}.md`.
  - `items.py` = `x17_facility_search/budget/items.py`; `inventory.py`, `CERN_EPOOL` = `x17_facility_search/inventory/`.
  - `rcb.json` = `nTof_x17_DAQ/config/json_run_configs/run_config_beam.json` (the n_TOF July 2026 run config: HV
    channels, FEU connectors, cable lengths per chamber); `rcb.py` = `nTof_x17_DAQ/run_config_beam.py`.
  - `NET10G` = `nTof_x17_DAQ/docs/network_upgrade_10g/`; `MIXER` = `nTof_x17_DAQ/gas_mixer_control/README.md`.
  - `MAYLOG`, `FEBLOG` = the n_TOF logbooks `MX17_Documentation/Logbook_ May Beam Test.docx` and
    `X17 n_TOF Feburary Beam Test.docx` (line numbers refer to a plain-text extraction of the .docx).
  - `DOSSIER`, `spec.py` = `nTof_x17/docs/detector_spec/{CONSTRUCTION_DOSSIER.md,spec.py}`.
  - `BENCH` = `Cosmic_Bench_DAQ_Control/README.md` and its `config/json_run_configs/run_config.json`.
- **Quantities are for two arms** (chamber A = det3, chamber B = det2), with the arithmetic.
- "estimate" means our own reasoning, shown. "guess" means no basis beyond experience. "no price" means no local file
  has one. "unknown, to check" means the files do not say.
- Currency: CHF → € at 1.07 (the rate plan.py BUDGET uses, line 404). £ → € at 1.15 (estimate, for the regulator quote only).

## 1. Headline numbers

- **HV: 4 Micromegas channels, not "drift + mesh".** At n_TOF each chamber had one drift channel and one resist channel;
  the mesh is at ground (rcb.json `hv_channels`: A drift [9,0] resist [5,1], B drift [9,1] resist [5,2]; spec.py line 99
  "ground; the resistive strips carry +HV"). So 2 chambers × (1 drift + 1 resist) = **4 channels: 2 negative to ≥ 1.2 kV,
  2 positive to ~0.6–0.8 kV.**
- **DREAM: 4 FEUs and 32 FEU↔M1 cables.** Each chamber is read by 16 connectors (8 X + 8 Y), one FEU per plane
  (rcb.json: A → FEU 3 (X) + FEU 4 (Y), B → FEU 5 + FEU 6). 2 chambers × 16 = 32 cables; 32 / 8 connectors per FEU = 4 FEUs.
  This agrees with plan.py `dream` (line 266).
- **Gas: about 6 premix bottles for the whole campaign** (central; 3–9), of which 2–3 for the LNL run itself (§7.1).
- **Cash for this scope: ~€11k central (€6.4–17k)**, against **€6.2k** in plan.py for the same scope (driftfix €300 + gas
  €3,000 + gaslines €400 + slow €2,500, plus the LV share of `cernrent`). The difference is the bottle price (the
  non-flammable premixes cost CHF 547–582, not CHF 263), a flow controller (the n_TOF MFCs were borrowed), regulators, an O₂
  cell and the HV cables (§12).

## 2. Micromegas chambers

| # | item | exact spec | qty (2 arms) | why | source | unit / total price, basis | open question |
|---|---|---|---|---|---|---|---|
| 2.1 | Micromegas A (det3) | 40 × 36 cm active (plan.py `mmA`), 30 mm drift (gap 28.1 mm measured: GAS_STUDY §1), Al gas frame 440 mm outer / 410 mm aperture (spec.py `frame`), resistive strips, bulk mesh ASADA 45/19 calendered to 20 µm (DOSSIER table), 60 µm mylar window + 5 mm gap + Kapton/Cu cathode (spec.py) | 1 | arm 1 tracker | in hand, CEA Saclay (inventory.py `mmA`) | €0 | Why A sparked at 800 V on 17 Jul after holding 1200 V on 3 Jul (HV_HISTORY §2) |
| 2.2 | Micromegas B (det2) | as A; gap 31.3 mm (GAS_STUDY §1) | 1 | arm 2 tracker | in hand, needs the drift repair (plan.py `mmB`) | repair €300 (0–1000), items.py `driftfix` "guess" | What exactly is broken (items.py `driftfix` question) |
| 2.3 | Drift repair of B | "likely just an electrical connection" (inventory.py `mmB`) | 1 | B's drift was disconnected at n_TOF (HV_HISTORY §1) | CEA (Stephan) | in 2.2 | date (Feb 2027 in plan.py PHASES) |
| 2.4 | New aluminised-mylar windows (optional) | Al-mylar only, Al = cathode; drops 9 µm Cu (plan.py `win`) | 2 | material; water barrier (SENSOR_OPTIONS §2) | CEA | €625 each, €1,250 (500–2,500), plan.py BUDGET line 407 | WVTR of the film (SENSOR_OPTIONS §7.3); max overpressure on the windows (GAS_PANEL §5.2, ask CEA) |
| 2.5 | HV box with filter on each chamber | the chamber's own HV box; FEBLOG line 58 "talk of removing filter in the HV box"; MAYLOG line 100 "Stephan opening HV box on Det 3" | 2 (one per chamber) | HV entry and RC filtering at the chamber | part of the chamber (assumed) | €0 | Is the filter still fitted on A and B, and what is the HV connector on the box (unknown, to check: Stephan) |
| 2.6 | External HV filter ("GDD external filter") | FEBLOG line 60, bypassed in Feb; rcb.py does not mention one in July | 0–4 | only if the noise needs it | unknown (GDD/CERN) | no price | Was any external filter used in July? (Dylan) |
| 2.7 | Mesh ground lead | short lead mesh → board ground; MAYLOG lines 197–203: "good ground of mesh to detector is necessary to reduce noise" | 2 | noise | make | guess, in §10 consumables | Is A's mesh still floating with a connector (MAYLOG line 98)? |
| 2.8 | Chamber gas inlet/outlet fittings | type unknown; MAYLOG line 439: a "gas connector metal piece was on backwards" | 2 × (1 in + 1 out) = 4 | connects the lines (§8) | on the chamber | €0 | **Connector type and size (unknown, to check at CEA)**: decides the adapters in §8 |
| 2.9 | Per-chamber inlet/outlet valve + filter | "Each detector has a filter and an on/off valve on its inlet and its outlet" (GAS_PANEL §7, Dylan) | 2 × 2 valves + 2 × 2 filters = 4 + 4 | protects the mesh; isolates a chamber for a leak test | unknown whether they stay with the chamber or were n_TOF line parts | no price | Owner and filter grade (GAS_PANEL §6.3 "(ask)"). MAYLOG line 614: the filters were mounted the wrong way round for the whole May test |
| 2.10 | Spare chamber (C re-bulked) | inventory.py `mmC` | 0 (plan.py `mmCD`: not required) | fallback if B is not ready | CEA | items.py `rebulk` €1–5k | Decision (plan.py `mmCD`) |

## 3. M1 cards and FEU cabling

| # | item | exact spec | qty | why | source | price, basis | open question |
|---|---|---|---|---|---|---|---|
| 3.1 | M1 multiplexing cards, CERN design (clean) | ~450 × 50 mm, 4 layers (DOSSIER 2025-03-27); pogo pins onto the board pads, MEC8 outputs (spec.py line 223; DOSSIER line 45 "MEC8 connectors") | 4 on A | readout of A | in hand, CEA (inventory.py `m1cern`, 4 good) | €0 | — |
| 3.2 | M1 cards, Italian (noisy) | same function | 4 on B | readout of B | in hand, 20 at CEA (inventory.py `m1ital`) | €0 | noise on the cosmic bench (M4) |
| 3.3 | Connector outputs per M1 | 16 connectors per chamber (rcb.json) / 4 M1 = **4 MEC8 outputs per M1 card (derived)** | 16 per chamber | — | — | — | confirm on a card |
| 3.4 | FEU ↔ M1 cables | MEC8 at the M1 end; FEU end connector and part number unknown (items.py `dreamcab` question "Cable type / connector part number"); **length 1.5 m on A, B, C and 2 m on D at n_TOF** (rcb.json `dream_feu_cable_length`); inventory.py says "2 m" | 2 chambers × (8 X + 8 Y) = **32** (+ 2–4 spares, estimate) | signal path | borrow, CEA common pool (inventory.py `dreamcab`, 64 used at n_TOF) | €0 on loan; if bought €250–550 each, €8k–17.6k for 32 (items.py `dreamcab`, "placeholder €400 each from Dylan") | Can the FEUs sit within 1.5–2 m of the chambers on the LNL stand? (LNL layout unknown). Spares available? |
| 3.5 | Clip-on ferrites for the FEU cables | FEBLOG line 399: one ferrite, two turns on the DREAM 0 cable, cut the oscillation by ~×2 | 0–32 (only if needed) | noise | buy | no price | Was any kept in July? |
| 3.6 | New CERN M1 cards for B (optional) | CERN design | 4 | B's noise | buy | €2k each, €8,000 (6–10k), plan.py BUDGET line 412 / items.py `m1` | lead time (plan.py M3) |
| 3.7 | Spare M1 cards | 20 Italian + 4 M2/M4 types at CEA (inventory.py) | 1–2 Italian as spares (estimate) | a broken card | in hand | €0 | — |

## 4. DREAM crate, TCM and FEUs

| # | item | exact spec | qty | why | source | price, basis | open question |
|---|---|---|---|---|---|---|---|
| 4.1 | DREAM FEU | 8 DREAM ASICs = 8 connectors × 64 = 512 channels per FEU (HANDOFF_2026-07-31_detE_into_banco_crate.md line 423); 1 GbE copper link each (NET10G `02_feu_switch_migration.md` line 37) | 2 per chamber × 2 = **4** | readout | borrow, CEA common pool (inventory.py `dream_feu`) | €0; liability ~€72k for the full 8-FEU system (items.py `dream`) | Loan dates Feb–Jul 2027 (plan.py M2) |
| 4.2 | Spare FEU | — | 0 in plan; 1 recommended (estimate) | FEU 3 dropped out at n_TOF on 24 Jul (nTof_x17_DAQ/docs/HANDOFF_2026-07-24_feu3_dropout.md); with 4 FEUs one loss blinds half a chamber | CEA pool | €0 | Ask Stephan |
| 4.3 | TCM (trigger/clock module) | IP .32 on the DREAM subnet, firmware V2.21 (NET10G `results_2026-07-22_switch_swap.md`); one input port per FEU ("cfg `Feu N` = TCM input port N", detE handoff line 202) | 1 | trigger, clock, busy | held for MX17 at CEA (inventory.py `dream`) | €0 | — |
| 4.4 | TCM ↔ FEU links | one per FEU (detE handoff line 202) | **4** | trigger and clock to each FEU | presumably with the loan | no price | **Cable type and length unknown, to check** (daq_trigger/PLAN.md §12 Q5 also asks whether "the fibres" are in the loan) |
| 4.5 | LEMO on the TCM busy output | — | 1 | busy veto of the trigger | make (plan.py `busy`) | €0 | level, polarity (daq_trigger/PLAN.md §12) |
| 4.6 | FEU housing / crate | NET10G `results_2026-07-22` speaks of a "power cycle of the DREAM crates" | unknown | mechanics, power distribution | CEA (the "large NIM module"?) | no price | **Is the "large NIM module" (inventory.py `dream`) the FEU housing, or a NIM bin for our trigger modules?** (plan.py QUESTIONS line 447) |
| 4.7 | FEU temperature readout | MAX16031 + FPGA die, `MaxRead` (SENSOR_OPTIONS §7.2) | 4 FEUs | logged electronics temperature, free | firmware | €0 | Does the MX17 firmware answer `MaxRead`? |

## 5. DREAM network and DAQ PC

| # | item | exact spec | qty | why | source | price, basis | open question |
|---|---|---|---|---|---|---|---|
| 5.1 | DAQ PC | CEA's MX17 PC; DREAM subnet 192.168.10.8/24, MTU 9000 (NET10G README) | 1 | DREAM + run control | held at CEA (inventory.py `daqpc`) | €0; fallback €2–6k (items.py `daqpc`) | — |
| 5.2 | 10 GbE NIC in the DAQ PC | TP-Link TX401 (reports as AQC113), PCIe ×4, `enp4s0`, installed 2026-07-22 (NET10G `05_as_built`) | 1 | DREAM uplink | in the PC (assumed still fitted) | €0 | Is this the "network card" of inventory.py `dream`, or a separate DREAM card? |
| 5.3 | Second NIC to the site network | onboard `eno1` became the CERN port (NET10G `05_as_built`) | 1 | EOS copy, remote access | in the PC | €0 | LNL network registration (by MAC, as LanDB at CERN?) (PF / LNL computing) |
| 5.4 | Area switch | needs ≥ 1 × 10GBASE-T uplink, ≥ 8 × 1 GbE, jumbo MTU ≥ 9000, configurable flow control (NET10G `02_feu_switch_migration.md` lines 36–41) | 1 | FEUs + TCM + N1081B + logger | plan.py `switch`: "Dylan's own" | €0; a 24-port GbE switch ~€85 (items.py `cabling`) has no 10G uplink | **Is Dylan's switch the 10G area switch of 22 Jul? Model never recorded** (`02_…` line 123). With 4 FEUs the RAW load is about half of the 8-FEU load that saturated 1 GbE at IPD 75 (NET10G README; estimate), so 1 GbE may suffice for ZS running |
| 5.5 | Uplink cable PC ↔ switch | Cat6a ("Cat6 works only short and quiet; Cat5e will not", `01_tx401_install.md` line 22) | 1 | 10 GbE | buy or borrow | no price (guess €20–60 depending on length) | Length = rack → PC: LNL layout unknown (task L3). n_TOF: PC in the control room, length not documented |
| 5.6 | Ethernet patch cables | Cat5e/6, RJ45 | 4 FEU + 1 TCM + 2 N1081B + 1 Pi logger + 1 HV unit + 1–2 PDU = **10–11** (+2 spares) | control and data | buy / in hand | guess €3–5 each, ~€50 | — |
| 5.7 | Data disk | n_TOF: "disk has bottle-necks … clone to the SSD" (MAYLOG line 388) | as in the PC | local buffer | in the PC | €0 | Free space for 8 beam days (not estimated here) |
| 5.8 | UPS for the PC | daq_trigger/PLAN.md §11 "UPS for the PCs and the NAS (guess €0.5–1 k)" | 0–1 | mains glitch | buy | €0.5–1k guess | optional |

## 6. Low voltage (DREAM)

| # | item | exact spec | qty | why | source | price, basis | open question |
|---|---|---|---|---|---|---|---|
| 6.1 | LV supply | Delta Elektronika SM3545-D, 0–35 V / 45 A; run at **5.4 V** at n_TOF (MAYLOG line 362) | 1 | 4 FEUs × ~5 A + TCM ~5 A = **~25 A** (plan.py `lv`; items.py `lvfeu`) | rent, CERN pool CEP-0127 (CERN_EPOOL §2) | 24.88 CHF/month: 2 months = €53, inside plan.py `cernrent`; fallback TDK GEN6-100/LN €1,850 (plan.py line 417) | Can it leave CERN for LNL (plan.py QUESTIONS line 445)? |
| 6.2 | LV cables supply → FEUs and TCM | "the 5V cables" (MAYLOG line 362); one cable per FEU ("Pulled the LV cable", MAYLOG line 184) | 4 FEU + 1 TCM = **5** (+1 spare, estimate) | power | unknown owner (CEA with the FEUs, or n_TOF) | no price | **Owner, connector, wire gauge and length unknown, to check.** Remote sense? The 5.4 V setting suggests ~0.4 V drop in the leads (estimate) |
| 6.3 | Fuses / distribution | **none documented** in any file | 5 (one per load, estimate) | a 45 A supply feeding 5 A boards should be fused per board (estimate) | buy | no price | Does the FEU have on-board protection? (Stephan) |
| 6.4 | Spare LV | the "5V CPU power supply used for medicaplus" served as a stop-gap in May (MAYLOG line 270) | 0 | — | — | — | — |
| 6.5 | Remote power cycle | NETIO PowerPDU 4KS (plan.py `pdu`) | 1 | wedged boards | buy | €290 (plan.py line 411) | It should also switch the LV supply and the FEU crate (items.py `pdu`) |

## 7. High voltage

### 7.1 Channel count and range (from the n_TOF configuration)

- n_TOF used one CAEN mainframe, IP 128.141.177.244, 10 cards × 12 channels (rcb.json `hv_info`), driven by our
  `caen_hv_py`. Drift on card 9 (ch 0–3), resist on card 5 (ch 1–4), plastics on card 7, liquids on card 8 (rcb.py
  lines 316–320, 702; `scintillator_hv/scint_hv_config.py`). **The board models are not recorded in any file.** The
  mainframe stays at n_TOF (inventory.py `hv_ntof`, "stays").
- Polarity: drift negative, resist positive ("-800V on drifts and +635V on resists", MAYLOG line 223).
- Voltages needed at LNL:
  - **Drift: 1000–1200 V** (plan.py M5; GAS_STUDY §11–12; held 1200 V on A and C, HV_HISTORY §2). Ohmic current
    0.34–0.41 µA, spikes > 1–2 µA counted as discharges (HV_HISTORY §2–3). So the drift channel needs ≥ 1.2 kV (−),
    a current resolution well below 1 µA (estimate), and a trip in the µA–tens of µA range (A reached 39 µA at 800 V in
    July: HV_HISTORY §2).
  - **Resist: ~450–600 V** in 93/5/2: Garfield puts Ar/CO₂/iC₄H₁₀ 93/5/2 within a few V of 95/5 (`V(93/5/2) = 1.0388 ·
    V(95/5) − 17.7`, ±40 V Penning spread; nTof_x17/garfield_sim/results/HV_EQUIVALENCE.md), and 95/5 worked at
    455–530 V on the bench (HV_HISTORY §2). Ar/CO₂ 70/30 needed 730–790 V (FEBLOG, MAYLOG line 693). **Ar/CH₄/CO₂ 93/5/2:
    unknown, measured in M5.** Range to specify: 0 to +800 V (estimate, covers both).
- **Count: 2 chambers × (1 drift + 1 resist) = 4 channels (2 −, 2 +).** The PMTs need their own 8–12 negative channels
  (n_TOF plastics 1,177–1,448 V, scint_hv_config.py; liquid bars 8–12 PMTs, plan.py `ls`), so "1 CAEN unit" (plan.py `hv`)
  must have 12–16 channels in all, or be two units.

| # | item | exact spec | qty | why | source | price, basis | open question |
|---|---|---|---|---|---|---|---|
| 7.2 | HV supply for the Micromegas | 4 ch: 2 × (−, ≥ 1.2 kV) + 2 × (+, ≤ 0.8 kV), µA monitoring; CAENHVWrapper-compatible for `caen_hv_py` (items.py `hvmm`) | 4 channels | drift + resist | plan.py: LNL pool (`hv`, "to ask", no fallback line) | €0 if LNL lends. CERN pool N1470 (4 ch, CEP-0422) 43.26 CHF/month = €93 for 2 months (CERN_EPOOL §2); buy DT1471ET €6,260 per 4 ch (items.py `hvmm`, CAEN offer 26OFC.01101) | Model, channels, per-channel polarity and connector of the LNL unit (PF). Whether the N1470 can mix polarities per channel: unknown, to check (items.py says it for the DT1471ET only) |
| 7.3 | HV cables | **SHV assumed** (items.py `cabling`: "SHV ×24 … 10 m SHV–SHV RG58 €64, DigiKey"); chamber-side connector unknown (§2.5) | 4 + 2 spares = **6** | supply → HV box | buy (nothing from n_TOF comes with us: items.py `cabling`) | €64 each (10 m), €384 | Length = HV supply → chamber: **LNL layout unknown**; n_TOF lengths not documented; assume 5–15 m (estimate). Adapters if the chamber box is not SHV |
| 7.4 | Grounding braid on the HV cables | FEBLOG line 279: "thin grounding braid wrapped around each HV cable … clipped to the copper braid" | 4 | noise | make | in §10 | — |
| 7.5 | HV interlock / emergency off | `emergency_hv_off.py`, `hv_alerts.py`, `config/hv_alert_config.json` (software only) | — | safety | in hand | €0 | LNL rules for unattended HV (PF) |

## 8. Gas supply

### 8.1 How many bottles (estimate, shown)

- Chamber volume: 41 × 41 × 3.5 cm (410 mm aperture × 30 mm drift + 5 mm window gap, spec.py) ≈ **5.9 L** (estimate).
- Flow: the panel is sized for 2–10 L/h in total (GAS_PANEL §2.2), 1–2 L/h per chamber in the exhaust-sensor design
  (GAS_PANEL §3). n_TOF ran ≤ 4.4 L/h through four chambers in series in July (SENSOR_OPTIONS §7.1) and 2–8 L/h in May
  (MAYLOG lines 63–180). Water ingress falls as 1/flow (SENSOR_OPTIONS §2), so a higher flow is safer. Range used here:
  **2 chambers × 2–5 L/h = 4–10 L/h.**
- LNL run with gas flowing: installation 14 Jun → end of beam ~16 Jul (plan.py PHASES lines 74–75) ≈ 32 days ≈ 770 h.
  Consumption 4–10 L/h × 770 h = **3.1–7.7 m³**, plus a flush (30 L/h for a day ≈ 0.7 m³, GAS_PANEL §7).
- Bottle contents (GAS_STUDY §10, CERN store): **Ar/CO₂/iC₄H₁₀ 93/5/2 (SCEM 61.03.05.309.8): 5.5 m³, CHF 547, 35 wd lead
  time; Ar/CH₄/CO₂ 93/5/2 (SCEM 61.00.05.001.2): 10 m³, CHF 582, 25 wd.** Assume ~90 % usable (residual pressure; estimate).
- LNL run: 93/5/2 iso premix 3.8–8.4 m³ / 5 m³ = 1–2 bottles, **+1 spare = 2–3**; the methane premix 1 bottle + 1 spare = 2.
- Bench test M5 (chamber A, two gases, ~1 week each): **2 bottles**, one of each (plan.py M5 "~2 bottles").
- Cosmic bench M4 (Apr–mid-May, ~6 weeks) and full-chain cosmics I1 (17 May–11 Jun): 4–10 L/h × ~1,600 h ≈ 6–16 m³ if
  run in the chosen premix, so **0–3 bottles** (0 if CEA runs them on its own gas).
- **Total: 4–8 bottles, central 6** (3 run + 2 bench + 1 cosmics).

| # | item | exact spec | qty | why | source | price, basis | open question |
|---|---|---|---|---|---|---|---|
| 8.2 | Premix bottles, LNL run | Ar/CO₂/iC₄H₁₀ 93/5/2 or Ar/CH₄/CO₂ 93/5/2, CERN store (above); non-flammable by ISO 10156 (GAS_STUDY §2, §10) | 2–3 (iso) or 2 (CH₄) | chamber gas | buy, CERN store, ship ADR 2.2 (plan.py `gas`); or an Italian supplier (quote only, items.py `gas`) | CHF 547 / 582; 3 × 547 = CHF 1,641 = **€1,756** (2 bottles: €1,171) | Bottle water volume, fill pressure and valve outlet of these two SCEM codes (CERN gas store). Bottle deposit/rental and export to Italy (CERN store). LNL classification (L2) |
| 8.3 | Premix bottles, bench M5 at CEA | one of each premix | 2 | gas choice | buy | (547 + 582) CHF = **€1,208** | Can the CEA bench run our premix, and can CERN-store bottles go to Saclay, or must CEA order from a French supplier? (Stephan; GAS_STUDY §8.5) |
| 8.4 | Premix bottles, cosmic bench / full chain | chosen premix | 0–3 | M4, I1 | buy or CEA's gas | 0–3 × CHF 547 = €0–1,756 | Which gas on the CEA cosmic bench (Stephan) |
| 8.5 | Two-stage regulators | outlet ~2 bar gauge (the MFC wants ~3 bar-a in; at n_TOF 0.7 bar pinned the valve: GAS_PANEL §2.2, MIXER "Temporary argon cap"); HP gauge port; outlet 6 mm or ¼″ compression (open, items.py `gaslines`) | 2 (changeover pair, GAS_PANEL §1) + 0–1 for the CEA bench = 2–3 | pressure reduction | buy | ~£490 each, HPT601 (items.py `gas`) ≈ €564; 2 = **€1,127** (3 = €1,690) | **Inlet connection must match the premix bottle valve.** At n_TOF "the Iso bottle had flammable connector which turns the opposite way" (FEBLOG line 353): ask the CERN store which outlet these bottles have |
| 8.6 | HP gauges on the regulators (logged) | WIKA A-10, 0–250 bar (SENSOR_OPTIONS §3.4) | 2 | consumption, bottle change | buy | €140–260 each, €280–520 | Overlaps slow-control Tier 1 (SENSOR_OPTIONS §6 counts 2 WIKA): count once |
| 8.7 | Bottle restraint, trolley, storage | chain/bracket at the panel | 2–3 positions | safety | LNL (guess) | no price | LNL rules for bottles in the hall, O₂-deficiency monitor (plan.py L2, QUESTIONS line 443) |
| 8.8 | Bottle transport | ADR class 2.2 (non-flammable) | 2–6 bottles | to LNL / CEA | buy | inside plan.py `ship` (€2k guess)? not stated | Does `ship` cover gas bottles? |

## 9. Gas panel and lines (parallel feed, GAS_PANEL §2.5 scaled from 4 to 2 chambers)

Layout: bottle(s) → regulator → WIKA → 3A dryer → MFC (total flow) → inlet sensor → relief bubbler → manifold with
2 × (needle valve + rotameter) → chamber inlet (valve + filter) → chamber → exhaust sensor (directly on the outlet,
GAS_PANEL §7) → outlet valve + filter → exhaust manifold → O₂ cell → oil bubbler → vent to the hall extraction
(GAS_PANEL §1). Flushing bypass around the MFC (GAS_PANEL §7).

| # | item | exact spec | qty | why | source | price, basis | open question |
|---|---|---|---|---|---|---|---|
| 9.1 | Inlet mass-flow controller | 0–200 mln/min (0–12 L/h), Ar-premix gas factor; Vögtlin red-y GSC, Sensirion SFC5500 or Alicat MC (GAS_PANEL §6.1) | 1 | sets and logs the total flow (ENV_SENSORS #5) | buy (the n_TOF Bronkhorst MFCs belonged to the CERN gas group and cannot go to LNL: GAS_PANEL §6.1) | €0.8–2k (Vögtlin est. €0.8–1.2k, SFC5500 €1.4k, Alicat €1.95k), GAS_PANEL §6.1 | **Not in any plan.py line** |
| 9.2 | Exhaust flow meter (optional, option A) | same family as 9.1 | 0–1 | leak check: in − out | buy | €0.7–1.4k est. (GAS_PANEL §6.1) | Tier 2 |
| 9.3 | Needle valve + rotameter per chamber | rotameter RS 198-2903 (items.py `gas`) | 2 + 1 spare = 3 | splits the flow | buy | rotameter €114 (items.py `gas`); valve + rotameter €60–150 (SENSOR_OPTIONS §3.4); 3 × ~€164 ≈ €0.5k | — |
| 9.4 | Flushing bypass | needle valve + 0–60 L/h rotameter around the MFC | 1 | flushing at ~30 L/h | buy | ~€150 (GAS_PANEL §7) | — |
| 9.5 | 3A molecular-sieve trap | Restek or Agilent CP17971; **not 13X or 5A** (adsorb isobutane) | 1 (+1 cartridge for the bench) | bottle water | buy | €250–400 (SENSOR_OPTIONS §5) | CO₂ partly enters 3A: check the vendor data for 5 % CO₂ (SENSOR_OPTIONS §7.4) |
| 9.6 | Relief bubbler / relief valve on the inlet manifold | set ~10–20 hPa, below the window limit | 1 | protects the windows | buy/make | €50–150 (SENSOR_OPTIONS §3.4, bubbler) | Window max overpressure (ask CEA, GAS_PANEL §5.2) |
| 9.7 | Exhaust oil bubbler | a few hPa overpressure, stops back-diffusion | 1 | sets the chamber overpressure | buy/make | €50–150 (SENSOR_OPTIONS §3.4) | bubbler oil type (not documented) |
| 9.8 | Inline filters | at the chamber inlets, after the needle valve; none between chamber and exhaust sensor (GAS_PANEL §6.3) | 2 inlet (+2 outlet if kept) | protects the mesh | see §2.9 | no price | grade (7 µm vs 0.5 µm changes Δp from ~1 to ~10 hPa per cm², GAS_PANEL §6.3) |
| 9.9 | Low-permeation tube, near the arms | Synflex 1300-type Al-barrier composite, ~6 mm / ¼″ OD (SENSOR_OPTIONS §8) | panel → 2 chambers + 2 chambers → exhaust manifold = 4 runs × L. **LNL layout unknown**; n_TOF as built 5–10 m in and out + 0.5 m jumpers (SENSOR_OPTIONS §7.1); assume L = 3–10 m → **12–40 m** | water ingress | buy | ~€2.7/m (SENSOR_OPTIONS §8), €32–108 | Who stocks it at CERN / LNL (items.py `gaslines`) |
| 9.10 | Copper tube, fixed runs | annealed Cu 6 mm / ¼″ | bottle → panel 1–3 m + exhaust → vent 2–10 m = **3–13 m** (LNL layout unknown) | 0 permeation | buy | €3–6/m (SENSOR_OPTIONS §8), €10–80 | — |
| 9.11 | Short clear jumpers | PFA 4 × 6 mm, not a moisture-diffusing grade | 2–4 × 0.3 m (estimate) | where a flexible clear tube is needed | buy | £8.7–20.7/m (SENSOR_OPTIONS §8), < €30 | — |
| 9.12 | Compression fittings | brass compression with tube inserts for Synflex; Swagelok only on the stainless parts. **Size 6 mm or ¼″: open** (items.py `gaslines`) | panel ~10 ends + per chamber 6 ends × 2 + exhaust train 6 + bypass 4 + relief 2 + tees/unions ~5 = **~39, so 35–45** with spares (estimate) | joints | buy | €5–10 each (SENSOR_OPTIONS §8), €175–450 | The chamber fitting (§2.8) may need adapters |
| 9.13 | Exhaust vent line to the hall extraction | — | 1 | vent | LNL | in 9.10 | Is there an extraction point near the stand (PF) |
| 9.14 | Leak-test tools | pressure-decay test with both chamber valves closed, read by the exhaust-sensor barometer (GAS_PANEL §7); line pressure-hold as at n_TOF ("Opened to get ~60 bar … closed again", MAYLOG lines 434–436); a leak-detection spray (guess); optional NDIR hydrocarbon sniffer SGX IR12 / Dynament (SENSOR_OPTIONS §3.5) | 1 set | leaks were the May problem (MAYLOG line 740) | buy | spray: guess €20; sniffer €130–550 | — |

plan.py `gaslines` (€400, 250–700) covers 9.9–9.12 (sum €0.25–0.67k): consistent.

## 10. Slow control and sensors (Tier 1 scaled to two chambers, SENSOR_OPTIONS §6)

| # | item | exact spec | qty | why | source | price, basis | open question |
|---|---|---|---|---|---|---|---|
| 10.1 | Logger | Raspberry Pi 5 + PSU/case/SSD/PoE + QwiicBus pairs + USB-RS485; chrony to the DAQ PC (SENSOR_OPTIONS §4) | 1 | one UTC clock (ENV_SENSORS) | buy | ~€250 (SENSOR_OPTIONS §4) | — |
| 10.2 | Gas cells: SHT85 + BMP585 in a stainless ¼″ cell | inlet + 1 on each chamber outlet (GAS_PANEL §3) | 1 + 2 = **3** | water, pressure, overpressure per chamber | buy/make (exhaust module design in a private repo, GAS_PANEL intro) | €100–150 each, €300–450 (SENSOR_OPTIONS §3.2) | CO₂ cross-sensitivity of the SHT85 must be tested in the chosen premix (GAS_PANEL §6.2) |
| 10.3 | Per-chamber flow reading | small flow sensor in each exhaust cell (GAS_PANEL §3) | 2 | per-chamber flow | make | GAS_PANEL table: "€45 each" | — |
| 10.4 | Hall T/RH/p | Yocto-Meteo-V2 (USB) | 2 | hall humidity drove the water (ENV_SENSORS #4) | buy | €65 each, €130 (SENSOR_OPTIONS §3.1) | — |
| 10.5 | Chamber body temperature | Pt100 4-wire + MAX31865 | 2 (one per chamber) | gas T | buy | €19 + €46 each, €130 (SENSOR_OPTIONS §3.1) | — |
| 10.6 | Electronics air temperature | DS18B20 | 2–4 (estimate) | FEU crate air | buy | ~€5 each (SENSOR_OPTIONS §3.1) | MaxRead may replace it (§4.7) |
| 10.7 | Bottle HP gauges | §8.6 | (2) | — | — | counted in §8.6 | — |
| 10.8 | Water reference | DIY humidity generator (ice bath 6.11 hPa, diluted at a measured flow ratio) | 1 | anchors the SHT85 span | make | €0.1–0.3k (GAS_PANEL §6.2) | FA510 €1.4k if it misses ±5 % |
| 10.9 | Trace O₂ | **CO₂-tolerant** galvanic cell (AII XLT-12-333 class; both premixes contain CO₂), flow cell, amplifier, span cylinder | 1 at the exhaust | O₂ attaches 22–46 % of the electrons at 200 ppm (GAS_STUDY §6 item 6); leak vs permeation (SENSOR_OPTIONS §0) | buy | DIY €0.8–1.2k (SENSOR_OPTIONS §3.3, Tier 2) | **Not in plan.py** (`slow` is Tier 1 only) |
| 10.10 | ⁵⁵Fe gain monitor | Tier 2 (SENSOR_OPTIONS §3.5) | 0–1 | gain has no in-situ monitor | make | €0.5–1.5k est. | source paperwork at LNL |

Tier 1 for two chambers (10.1–10.6, without the gauges and bubbler counted in §8–9): €250 + 300–450 + 90 + 130 + 130 + 20 ≈
**€0.9–1.1k**, against plan.py `slow` €2,500 (2.0–3.2k), which is items.py `slowctl` option t1 for **four** chambers
**plus** the gas fixes (dryer, warm bottles).

## 11. Grounding, consumables and bench-test extras

### 11.1 Grounding and consumables that the n_TOF / CEA notes show were needed

| item | evidence | qty for 2 arms | source | price |
|---|---|---|---|---|
| Copper braid, chamber → rack ground | FEBLOG lines 31–35 (pedestals before/after the braid) | 2 × 2–3 m (estimate) | buy/borrow | guess €30–60 |
| Thin braid around each HV cable | FEBLOG line 279 | 4 × cable length | make | guess, in the braid |
| Ground straps for the stand (bolted, star washers) | MAYLOG lines 264, 294: anodised Al bars not conductive, "half our structure wasn't grounded" | ~8 (estimate) | buy | guess €50 |
| Mesh ground leads + clips | MAYLOG lines 197–203 ("paperclip and blue cable") | 2 + spares | make | guess |
| Ferrites for the FEU cables | FEBLOG line 399 | 0–32 | buy | no price |
| Aluminium foil (shielding tests) | FEBLOG lines 57, 396 | 1 roll | buy | guess €10 |
| Kapton tape | DOSSIER §3–4 (repairs, floating-mesh isolation); MAYLOG line 119 | 1–2 rolls | buy/CEA | no price |
| Silver paste (repair of strip contacts) | DOSSIER §4 item 1 | CEA's | CEA | — |
| Isopropanol / alcohol (connector cleaning) | MAYLOG line 85 ("cleaning … DREAMs 0 and 7 with alcohol") | 1 L | buy | guess €15 |
| Cable labels | MAYLOG line 123 ("Labeled the 16 2m cables") | 32 FEU + 6 HV + 5 LV | buy | guess €20 |
| Gloves, clean-room garments | **not documented** in the n_TOF logs; needed only if a chamber is opened (at CEA's clean room, MAYLOG line 177) | — | CEA | — |
| Copper tape | **not documented** in any file | — | — | — |

Total for 11.1: guess €0.15–0.5k.

### 11.2 Bench-test extras (M5: chamber A in two gases; M4: both chambers on the CEA cosmic bench)

The CEA cosmic bench provides its own CAEN HV crate (192.168.10.199, 6 cards), DREAM crate and Wiener LV (monitored by
`weiner_ps_monitor.py`), the M3 reference trackers, the scintillator trigger and the DAQ PC (BENCH README and
`run_config.json`). We need to bring:

| item | qty | price, basis | note |
|---|---|---|---|
| Premix bottles (one per gas) | 2 | €1,208 (§8.3) | logistics to Saclay to ask |
| Regulator matching each bottle valve | 0–1 (if CEA has none) | €564 (§8.5) | |
| Tier 1 cells: inlet + outlet SHT85, hall sensor, Pt100, Pi logger | the run's set, used first here | in §10 | M5 asks for "the water measured" (plan.py line 158); this is also the SHT85 CO₂ test (GAS_PANEL §6.2) |
| 3A dryer + low-permeation line bottle → chamber | 1 + ~5 m | in §9 | so the bench water is representative |
| Drift supply to ≥ 1.2 kV | CEA crate | €0 | A held 1200 V on this bench (HV_HISTORY §2) |
| Our 4 FEUs + 32 cables for M4 | if CEA's bench crate is busy | €0 (loan) | ask Stephan |

## 12. Cost summary for this scope (two arms; € ex VAT)

| block | low | central | high | basis |
|---|---|---|---|---|
| B drift repair | 0 | 300 | 1,000 | plan.py BUDGET line 402 |
| Gas bottles (run + bench + cosmics) | 1,831 (1 CH₄ + 2 bench) | 3,549 (3 iso + 2 bench + 1) | 4,720 (3 iso + 2 bench + 3) | §8.1, GAS_STUDY §10 |
| Regulators | 1,127 | 1,127 | 1,690 | items.py `gas` (£490) |
| HP gauges | 280 | 400 | 520 | SENSOR_OPTIONS §3.4 |
| 3A dryer | 250 | 300 | 400 | SENSOR_OPTIONS §5 |
| Flow controller (+ exhaust meter, high) | 800 | 1,200 | 3,400 | GAS_PANEL §6.1 |
| Needle valves + rotameters | 120 | 492 | 600 | items.py `gas` (rotameter €114), SENSOR_OPTIONS §3.4; high = 3 × €200 (estimate) |
| Flushing bypass | 150 | 150 | 150 | GAS_PANEL §7 |
| Bubblers (exhaust + relief) | 100 | 200 | 300 | SENSOR_OPTIONS §3.4 |
| Lines + fittings | 250 | 400 | 700 | plan.py line 408 |
| Slow control Tier 1, 2 chambers | 840 | 915 | 990 | §10 |
| Water reference (DIY) | 100 | 200 | 300 | GAS_PANEL §6.2 |
| O₂ cell (CO₂-tolerant) | 0 | 1,000 | 1,200 | SENSOR_OPTIONS §3.3 |
| HV cables (SHV 10 m) | 256 | 384 | 384 | items.py `cabling` |
| Grounding + consumables | 150 | 300 | 500 | guess |
| Ethernet cables | 50 | 100 | 150 | guess |
| LV cables + fuses | 50 | 100 | 200 | guess |
| **Total** | **~6.4k** | **~11.1k** | **~17.2k** | |

Not included: optional upgrades (windows €1,250; new M1 €8,000), rentals already in plan.py `cernrent` (LV €53 for 2
months), loan fallbacks (HV: N1470 rent ~€93 for 2 months or DT1471ET €6,260; FEU cables €8–17.6k if bought; LV €1,850).
Plan.py for the same scope: driftfix 300 + gas 3,000 + gaslines 400 + slow 2,500 = **€6.2k** (+ €53 LV rent).

## 13. Items a complete list needs that plan.py HARDWARE does not have

1. **HV cables** (6 × SHV, ~€384) and the HV connector at the chamber (HV box). items.py has a `cabling` item; plan.py does not.
2. **An HV fallback**: plan.py `hv` has no BUDGET line (`b=`), unlike every other loan. The n_TOF mainframe stays at n_TOF
   (inventory.py `hv_ntof`). Fallback: N1470 from the CERN pool (43.26 CHF/month) or DT1471ET €6,260.
3. **LV cables (5) and per-board fuses** for the FEUs and the TCM.
4. **TCM ↔ FEU links (4)** and whether "the fibres" come with the loan.
5. **FEU housing / crate** (what the "large NIM module" is).
6. **A spare FEU** (FEU 3 dropped out at n_TOF; 4 FEUs leave no margin).
7. **Network cabling**: 1 Cat6a uplink + 10–11 patch cables; the 10 GbE NIC status in the PC; LNL network registration.
8. **Grounding kit** (copper braid, HV-cable braid, stand ground straps), ferrites, consumables.
9. **Gas: a flow controller** (the n_TOF MFCs were borrowed from the CERN gas group, GAS_PANEL §6.1), the bottle count,
   regulators (count and valve connection), HP gauges, 3A dryer, needle valves + rotameters, flushing bypass, relief and
   exhaust bubblers, inline filters, the vent line, bottle restraint. plan.py `gas` is a single "1 panel" line.
10. **A CO₂-tolerant O₂ cell** (both premixes contain CO₂; GAS_STUDY §6 item 6 says O₂ must be kept low).
11. **A water reference** (DIY humidity generator) for the SHT85 span.
12. **Leak-test tools** (pressure-decay procedure, spray, optional hydrocarbon sniffer).
13. **Bench-test gas at CEA** (M5: 2 bottles, their transport to Saclay, a regulator) and the gas for the cosmic bench M4 and
    the full-chain test I1 (0–3 bottles), which no HARDWARE line holds.
14. **Gas-bottle shipping** (ADR 2.2) is not clearly inside `ship`.

## 14. Numbers in plan.py that this audit contradicts

1. **`hv` note "Micromegas ≤ 600 V" and part "drift + mesh"** (plan.py line 349–351). The drift needs 1000–1200 V
   (plan.py's own M5 and `gas` note; GAS_STUDY §11–12), negative; the mesh is at ground and the second channel is the
   **resist**, positive (rcb.json `hv_channels`; spec.py line 99; MAYLOG line 223). Only the resist is ≲ 600 V in 93/5/2.
2. **`gas` budget €3,000 (2–4.5k), basis items.py `gas`** (plan.py line 403). items.py priced Ar/iC₄H₁₀ 95/5 at CHF 262.50
   for 2.15 m³ and 4 chambers. The non-flammable premixes cost CHF 547 (5.5 m³) and CHF 582 (10 m³) (GAS_STUDY §10). The
   bottles alone are €1.8–4.7k for the campaign (§8.1), and the panel adds €2.8–7.1k (regulators, MFC, gauges, dryer,
   valves, bubblers), because the n_TOF MFCs cannot come (GAS_PANEL §6.1). This audit: **~€7.4k central (4.7–11.8k)** for
   bottles + panel, against €3k.
3. **`slow` €2,500, tier "low"** (plan.py line 409). The amount is for four chambers plus the gas fixes; two chambers need
   ~€0.9–1.1k of Tier 1 sensors. However, the tier is inconsistent with the plan's own risk text (line 455: "a dryer and a
   water sensor are critical") and GAS_STUDY §8.1. The water sensor and the dryer belong in "need".
4. **`gaslines` note "within the 700–800 V drift limit"** (plan.py line 359). The design limit moved to 1000–1200 V
   (GAS_STUDY §11–12). The conclusion still holds at 1200 V (no gas steady at 0.5–1 % water, GAS_STUDY §12 item 2), but
   the number is out of date.
5. **slot1_feasibility/PLAN.md line 66** (not plan.py, but the read-first plan) still gives the gas as Ar/iC₄H₁₀ 98.2/1.8
   or Ar/CH₄ 96/4 at ≤ 700 V. plan.py and GAS_STUDY §10–12 have moved to the two CERN-store 93/5/2 premixes at 1000–1200 V.
6. **inventory.py `dreamcab` "2 m"**: at n_TOF A, B and C used 1.5 m cables, only D used 2 m (rcb.json). Minor, but the
   FEU position at LNL must fit 1.5 m if the same cables come.
7. **inventory.py `hv_ntof` "(MM, PMTs)" and plan.py `hv` "1 CAEN unit"**: one unit must give 4 MM channels (mixed
   polarity) plus 8–12 PMT channels; a single 4-channel N1470 (the plan's pool fallback) covers only the Micromegas.
8. The items.py `lvfeu` name "5 V / 60 A" and the Wiener PL512 option are superseded by the SM3545-D (inventory.py
   `lv_dream`); plan.py already uses the SM3545-D, so no change in plan.py.

The DREAM numbers in plan.py (4 FEUs, 32 cables, 1 TCM, ~25 A) and the M1 count (8) **agree** with the n_TOF config.

## 15. Assumptions and open questions

| # | question | why it matters | who |
|---|---|---|---|
| 1 | Model, channel count, per-channel polarity, voltage/current range and connector of the LNL HV unit; can it serve 4 MM + 8–12 PMT channels? | HV is the one supply with no fallback line | Pierfrancesco |
| 2 | LNL layout: distance bottle store → panel → stand, rack/FEUs → chamber, rack → control room; extraction point; network | tube length (12–53 m), HV cable length, FEU cable length (1.5–2 m), Cat6a uplink | Pierfrancesco (task L3) |
| 3 | Bottles in the hall: storage, restraint, O₂-deficiency monitor, classification of the premix | safety file L2 | Pierfrancesco / LNL safety |
| 4 | HV box on A and B: filter fitted? connector type (SHV?) | HV cables, adapters, noise | Stephan |
| 5 | Chamber gas fittings (type, size) and the largest window overpressure | adapters, relief bubbler setting | Stephan |
| 6 | FEU↔M1 cable part number and spares; TCM↔FEU link type; FEU housing ("large NIM module"); LV cables and fuses: part of the loan? a spare FEU? | DREAM loan list | Stephan |
| 7 | Can the CEA bench run our premix, and from which supplier (CERN-store bottles to France, or Air Liquide)? Which gas on the cosmic bench M4? | bench bottles, logistics | Stephan |
| 8 | Bottle valve outlet, water volume and fill pressure for SCEM 61.03.05.309.8 and 61.00.05.001.2; deposit/rental; export to Italy and France | regulator inlet, bottle count | CERN gas store |
| 9 | Can the SM3545-D (and an N1470, if needed) leave CERN for LNL? | LV and HV fallback | CERN electronics pool |
| 10 | Is Dylan's switch the 10 GbE area switch of 22 Jul 2026 (model, MTU, ports)? Is the TX401 still in the CEA PC? | DREAM readout at low IPD | Dylan |
| 11 | n_TOF HV board models and HV cable lengths; who owned the LV cables, the chamber valves and filters | what must be bought | Dylan |
| 12 | Flow per chamber to plan for (2 vs 5 L/h) | bottle count 2–3 for the run | Dylan |
| 13 | Was any external HV filter or ferrite in use in July 2026? | noise kit | Dylan |
| 14 | Assumed: the chamber volume (5.9 L), 90 % of a bottle usable, gas flowing for ~32 days at LNL, the panel ~3–10 m from the chambers | §8.1, §9 | estimates (this audit) |
