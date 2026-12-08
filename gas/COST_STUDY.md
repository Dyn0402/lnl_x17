# What the Micromegas gas costs, against what it does

Started 2026-12-08 (dylan-MS-7C84). It follows `GAS_STUDY.md`, which chose the gas on physics alone. Script:
`cost_study.py` (system python3). Note on the site: <https://dylan-neff.web.cern.ch/notes/lnl-gas-cost.html>.

**Decision (Dylan, 8 Dec 2026): the NSW gas Ar/CO₂/iC₄H₁₀ 93/5/2 stays the baseline, and an Ar/CO₂ mixture
(93/7, or the store's 92/8) is the cheaper backup.** The bench test M5 tests the backup next to the baseline. The
budget is unchanged (3 bottles of 93/5/2). §9 gives the recommendation this decision follows.

## 0. Summary

- **The gas we planned is the most expensive gas per m³ that we considered.** The isobutane premix 93/5/2 costs
  CHF 99/m³ (≈ €106/m³) at the CERN store. The methane premix Ar/CH₄/CO₂ 93/5/2 costs €62/m³. Ar/CO₂ 93/7 costs €24/m³,
  and the store's Ar/CO₂ 92/8 costs €6/m³. A mixer fed by pure gases makes any of these mixtures for about €8/m³.
- **For slot 1 the money at stake is small.** Slot 1 uses about 11 m³ (8–16 m³), and the planned premix costs €1.8k
  of the ~€23k test. The cheapest alternatives save €0.5k (methane premix) to €1.7k (Ar/CO₂).
- **Over slots 1 and 2 the money at stake is a few k€.** Both slots together use about 52 m³ (32–78 m³). The planned
  premix then costs €6.4k (€4.0k–9.4k).
- **In the drift, Ar/CO₂ 93/7 behaves almost like the planned gas.** At 1000–1200 V on the drift, its drift velocity
  moves by about the same amount when the water moves within 0.1–0.5 % (27 / 19 % against 24 / 15 %). Its transverse
  diffusion is also about the same (269–290 against 286–303 µm/√cm). However, it costs a quarter as much. What Ar/CO₂ lacks is the isobutane's
  quenching. ATLAS kept Ar/CO₂ 93/7 only as the backup gas of the NSW Micromegas, because 2 % isobutane lowered the
  amplification voltage by 55–70 V and removed the discharges. Only a bench test in our chambers can tell whether this
  matters for us.
- **The methane premix is the steadiest gas in stock, and it is 42 % cheaper than the planned gas.** Its cost is a
  larger diffusion (430–450 µm/√cm).
- **Our own mixer does not pay for itself on the gas price within slots 1 and 2.** A three-gas mixer
  (Ar + CO₂ + iC₄H₁₀, ~€9k with the safety parts) breaks even against the planned premix after about 75 m³. It breaks
  even against the methane premix after about 135 m³, and never against Ar/CO₂. It also puts a bottle of pure
  isobutane, a flammable gas, in the hall. A two-gas Ar + CO₂ mixer (~€5k) is cheaper. Its value is that it can make
  any Ar/CO₂ ratio, not that it saves money.
- **Cheap gas buys a drier gas.** The water falls as 1 / flow. With bare-mylar-like windows, doubling the flow from
  6 to 12 L/h takes the water at B's outlet from about 0.2 % to 0.1 %. With the planned premix this costs about
  €460 more per month. With Ar/CO₂ 92/8 it costs about €26 more per month.
- **The CERN store prices are correct and cheap.** We checked every store code in §3 on 8 Dec 2026. All agree with the
  September scrape except one welding mixture, whose price rose. The store's prices are at the level of the
  negotiated Italian and German university contracts, and 2–3.5× below the suppliers' list prices. No supplier
  publishes a price for the 93/5/2 isobutane premix.

## 1. The question

The gas runs through the chambers 24 hours a day, from the day they are installed until the end of the run, on the
bench as well as on the beam. At ~€100/m³ the premix we chose is not a negligible cost. Dylan asked us (8 Dec) to compare the cheaper gases against the
performance expected from `GAS_STUDY.md`. We also check the CERN store prices, record the prices of other suppliers,
and ask whether our own gas mixer would be cheaper in the long run.

We compare each option on four points.

1. **Cost:** € per m³, and the total for the volumes of slot 1 and slot 2, in whole bottles, with the mixer hardware.
2. **Drift performance:** from the Magboltz tables of `GAS_STUDY.md`. The figure of merit is the spread of the drift
   velocity v over 0.1–0.5 % water at 1000 and 1200 V on the drift, and the transverse diffusion D_T. The chambers have held 1200 V
   (`GAS_STUDY.md` §11).
3. **Quenching:** how much quencher the gas has, which sets the gain stability and the discharges. Magboltz does
   not compute this.
4. **Safety and effort:** whether a flammable gas comes into the hall, and how much work the option needs.

## 2. How much gas we use

| use | m³ (central, range) | basis |
|---|---|---|
| slot 1, LNL run | 5.3 (3.8–8.4) | 4–10 L/h (central 6 L/h) through A and B in series for ~770 h, + 0.7 m³ flush (`planning/test_items.py` gas_run) |
| slot 1, CEA bench (gas check M5 + cosmic bench) | 5.5 (4–8) | the one bottle in the budget; ~6 L/h for 6–8 weeks |
| slot 2, CEA preparation, 4 chambers | 12 (6–18) | estimate: 12 L/h for 500–1500 h |
| slot 2, LNL run, 4 chambers | 29 (18–44) | estimate: 4 × 3–5 L/h for 1500–2200 h (install, cosmics, 23–80 beam days as built) |
| **slot 1** | **10.8 (7.8–16.4)** | |
| **slots 1 + 2** | **51.8 (31.8–78.4)** | |

The slot-2 numbers are estimates, since slot 2 has no plan yet (`slot2_physics/PLAN.md`). A longer physics programme
after slot 2 would add to them.

## 3. CERN store prices (checked 8 Dec 2026)

We read every relevant code on EDH (the CERN Stores Catalogue) on 8 Dec 2026. The catalogue's "last updated" dates
run from August 2025 to September 2026. All prices agree with Dylan's scrape of 29 Sep 2026
(`~/PycharmProjects/Misc/cern_catalogue_scraper/cern_gases.csv`), except Ar/CO₂ 82/18 (61.00.05.001.8). Its price
rose from CHF 44.82 to CHF 62.40 (updated 22 Sep 2026). The euro values use CHF 1 = €1.07, as in the budget.

| gas | SCEM | bottle | CHF | m³ | CHF/m³ | €/m³ | lead time |
|---|---|---|---|---|---|---|---|
| **Ar/CO₂/iC₄H₁₀ 93/5/2** (planned) | 61.03.05.309.8 | 50 L, 107.5 bar | 546.77 | 5.5 | 99.4 | 106 | 35 wd |
| the same, bank of 12 × 50 L | 61.03.05.311.8 | bank, 96.5 bar | 1788.00 | 60 | 29.8 | 32 | 20 wd |
| Ar/CH₄/CO₂ 93/5/2 | 61.00.05.001.2 | 50 L, 150 bar | 581.74 | 10 | 58.2 | 62 | 25 wd |
| Ar/CO₂ 97.5/2.5 | 61.00.05.004.5 | 10 L | 225.37 | 2.1 | 107 | 115 | 2 wd |
| Ar/CO₂ 93/7, class 1 | 61.01.05.016.5 | 50 L | 169.03 | 7.5 | 22.5 | 24 | 30 wd |
| Ar/CO₂ 93/7, class 3 | 61.03.05.007.4 | 50 L | 271.47 | 7.5 | 36.2 | 39 | 30 wd |
| Ar/CO₂ 92/8 (grade not given) | 61.00.05.006.2 | 30 L, 300 bar | 48.66 | 8.7 | 5.6 | 6.0 | 20 wd |
| Ar/CO₂ 90/10 (Ar 4.8, CO₂ 4.8) | 61.02.05.009.8 | 50 L | 302.40 | 7.5 | 40.3 | 43 | 16 wd |
| Ar/CO₂ 82/18 (Ar 4.6, CO₂ 3.0, welding) | 61.00.05.001.8 | 50 L | 62.40 | 12 | 5.2 | 5.6 | 3 wd |
| Ar/CO₂ 80/20 (Ar 4.8, CO₂ 4.8) | 61.03.05.002.9 | 50 L | 271.47 | 10.35 | 26.2 | 28 | 30 wd |
| Ar/CH₄ 95/5 (P5) | 61.02.05.018.7 | 50 L | 197.20 | 7.5 | 26.3 | 28 | 30 wd |
| Ar/CH₄ 90/10 (P10, flammable) | 61.01.05.007.6 | 50 L | 169.03 | 7.5 | 22.5 | 24 | 30 wd |
| Ar/iC₄H₁₀ 98/2 (flammable, just) | 61.02.05.020.3 | 50 L | 288.11 | 5.45 | 52.9 | 57 | 30 wd |
| Ar 4.8 | 60.02.20.149.0 | 50 L, 200 bar | 76.80 | 10.6 | 7.2 | 7.8 | 3 wd |
| Ar 4.8, bank | 60.02.20.150.2 | 12 × 50 L | 622.08 | 127.2 | 4.9 | 5.2 | 3 wd |
| CO₂ 4.8 | 60.04.15.105.8 | 50 L, 30 kg | 120.00 | 16.1 | 7.5 | 8.0 | 3 wd |
| iC₄H₁₀ 3.5 | 60.26.80.550.2 | 50 L, 24.5 kg | 371.96 | 9.8 | 38 | 41 | 1 wd |
| iC₄H₁₀ 3.5 | 60.26.80.535.6 | 10 L, 5 kg | 253.44 | 2.0 | 127 | 135 | 2 wd |
| CH₄ 4.5 | 60.36.30.600.7 | 50 L, 200 bar | 216.21 | 12 | 18.0 | 19 | 1 wd |

The m³ of CO₂ and isobutane are converted from kg at 15 °C (0.535 and 0.40 m³/kg).

What this shows:

- **The planned premix is 4× the price of Ar/CO₂ 93/7 per m³, and 1.7× the methane premix.** A premix with isobutane
  is filled to a lower pressure (107.5 bar), so that the isobutane does not condense. A 50 L bottle of it therefore holds only 5.5 m³, against
  7.5–12 m³ for the others.
- **The bank of 12 bottles costs a third as much per m³**, but it is a 12-bottle frame that stays at CERN. Our bench is at
  CEA Saclay and our run at LNL, so we cannot use the bank.
- **Two Ar/CO₂ items are very cheap**: 92/8 (CHF 5.6/m³) and 82/18 (CHF 5.2/m³). Both are welding gases. The 82/18 is
  made from Ar 4.6 and CO₂ 3.0, and the store gives no grade for the 92/8. A welding gas typically has up to 40 ppm of
  water and 50 ppm of O₂ (Air Liquide ARCAL Speed, the same 92/8). This much water is small next to what the windows let
  in. The O₂, however, attaches electrons. Scaling the study's 200 ppm result (`GAS_STUDY.md` §6.6), 50 ppm of O₂ would
  let about 83 % of the electrons from the cathode survive the 3 cm drift in Ar/CO₂ 93/7, against about 98 % at the
  5 ppm of a detector grade. **(ask the store for the 92/8's grade and impurity spec)**
- **The "class" of a mixture is its filling tolerance.** Class 1 is the tightest. Class 1 93/7 is cheaper than class 3 93/7
  (CHF 169 against 271), which we cannot explain **(ask the store)**.
- The store lists no cylinder rental, and its bottles may not be allowed to leave CERN **(ask, already on `gas_run`)**.

## 4. Prices from other suppliers (searched 8 Dec 2026)

No supplier publishes a price for Ar/CO₂/iC₄H₁₀ 93/5/2 or for any argon–isobutane premix. Every supplier we found
quotes them on request, and a 2018 Praxair list marks its Ar/CO₂/iC₄H₁₀ ternary as a "spec order". The table lists
the prices we did find. "Net" means without VAT.

| supplier, source | country | gas, grade | bottle | price (net) | €/m³ | rental |
|---|---|---|---|---|---|---|
| Air Liquide, list ([wlw](https://www.wlw.com/en/company/air-liquide-deutschland-gmbh-291483/products/argonmethan-9010-p10-gasflasche-50l-200-bar-36403056)) | DE | P10 (H₂O ≤ 5, O₂ ≤ 5 ppm) | 50 L, 10.8 m³ | €583.75 | 54 | not stated |
| Air Liquide, list ([wlw](https://www.wlw.com/en/company/air-liquide-deutschland-gmbh-291483/products/argonmethan-955-ecd-gasflasche-50l-200-bar-36407420)) | DE | Ar/CH₄ 95/5 ECD | 50 L, 10.7 m³ | €571.20 | 53 | not stated |
| Air Liquide, list (wlw) | DE | ARCAL Speed, Ar/CO₂ 92/8 (H₂O ≤ 40, O₂ ≤ 50 ppm) | 50 L, 200 bar | €204.72 | ~19 | not stated |
| Air Liquide, list (wlw) | DE | CO₂ | 30 kg | €107.62 | ~6.7 | not stated |
| Messer, Uni Siegen framework ([list](https://www.uni-siegen.de/media/4864/download), from 1 Jan 2025) | DE | P10 | 50 L, 200 bar | €169.05 | ~16 | + €23.43 per bottle |
| the same | DE | Ar/CH₄ 95/5 ECD | 50 L | €267.40 | ~25 | the same |
| the same | DE | Ar 5.0 / welding Ar 4.6 | 50 L, 200 bar | €56.87 / €50.00 | ~5.3 / 4.7 | the same |
| the same | DE | Ferroline C8 (Ar/CO₂ 92/8) / C18 (82/18) | 50 L, 300 bar | €64.49 / €60.21 | ~4.6 / 4.3 | the same |
| the same | DE | CO₂ 4.5 | 37.5 kg | €236.57 | ~12 | the same |
| SIAD, offer to Univ. Trieste ([pdf](https://amm.units.it/sites/default/files/offerta_24-04923_0.pdf), May 2024) | IT | Ar 5.0 / Ar 5.5 | 40 L, ~8.8 m³ | €50.70 / €64.87 | 5.8 / 7.4 | included |
| the same | IT | CO₂ 4.8 | 40 L, 30 kg | €63.00 | 3.9 | included |
| Sapio, contract with UniFE Physics 2024–27 ([pdf](https://fst.unife.it/it/allegato-c-dettaglio-prezzi-gas-2024-2027.pdf)) | IT | Ar 5.0 / CO₂ 4.5 | 40 L | €38.42 / €141.32 | 4.4 / ~9 | €750 per year for all cylinders |
| Politecnico di Torino, tender ceiling ([pdf](https://www.swas.polito.it/_library/downloadfile.asp?id=280091), Apr 2025) | IT | Ar 5.0 / Ar/CH₄ 90/10 / CO₂ 4.0 | 40 L | €75 / €110 / €75 | ~8.5 / ~14 / ~4.7 | the highest bid allowed |
| SIAD rental, offers to OGS Trieste (2023, 2025) | IT | rental per cylinder | ≥ 10 L | €0.18 per day | | +20 % after 90 days; delivery ~€32 per cylinder |
| Nippon Gases (ex-Rivoira), offer to INAF ([pdf](https://acquisti.iaps.inaf.it/docs/Offerta_GS0818222025_0-638935425850677684.pdf), Oct 2024) | IT | rental per cylinder | | €100 per year | | + €13 handling and transport |
| BOC, list from 1 Jan 2027 ([pdf](https://www.bocgases.ie/files/industrial_gases_price_list_ie.pdf)) | IE | Pureshield Ar | ~11 m³ | €169.40 | ~15 | €14.55 per month; €80 per delivery |

The per-m³ values in the table are approximate where the supplier gives only the bottle. A 50 L bottle at 200 bar
holds about 10.7 m³ of argon, and a 40 L bottle about 8.8 m³.

What this shows:

- **The CERN store prices are institutional prices.** CERN's argon (€7.8/m³) and Ar/CO₂ 93/7 (€24/m³) are at the level
  of the negotiated contracts of SIAD, Sapio and Messer (argon €4.4–5.8/m³). Its P10 (€24/m³) is close to Messer's
  framework price (~€16/m³ + surcharge), and 2.3× below Air Liquide's list price (€54/m³).
- **Pure argon and CO₂ cost about the same in Italy as at CERN.** A mixer at LNL fed from LNL's supplier would therefore
  run at about the same €6–9/m³ as one fed from the CERN store.
- **Cylinder rental is small for us.** Two bottles for three months cost about €35–50 at SIAD's €0.18 per day.
- **Europe labels even Ar/CH₄ 95/5 as flammable.** Air Liquide France gives it UN 1954 (flammable gas), and Linde Germany
  paints it with the flammable shoulder colour. US suppliers class up to 10 % methane in argon as non-flammable. ISO 10156
  puts both the methane premix 93/5/2 and the isobutane premix 93/5/2 just inside the non-flammable limit (margins
  1.7 and 1.8, `GAS_STUDY.md` §2). Their own safety data sheets must therefore be checked before we call either one
  non-flammable at LNL **(ask the supplier for the SDS)**. Ar/CO₂ is inert under every rule.
- We found no price for isobutane outside CERN, and no European price for liquid argon.

## 5. What each gas does for its price

Figure `figures/cost_vs_stability.png` shows each supply option, with its cost per m³ on the horizontal axis and the
spread of v over 0.1–0.5 % water on the vertical axis. The left panel is at 1000 V on the drift and the right panel
at 1200 V. Colour gives the gas family: orange for Ar/CO₂/iC₄H₁₀, blue for Ar/CH₄/CO₂ and green for Ar/CO₂. A circle is a premixed bottle,
a diamond the bank, and a square our own mixer. The label gives D_T at 0.25 % water. The numbers are in
`out/cost_perf.csv`. The table gives v and D_T at 0.25 % water and the middle gap (29.65 mm).

| gas | €/m³ | 1000 V: v, D_T, spread 0.1–0.5 % / 0.5–1 % | 1200 V: v, D_T, spread 0.1–0.5 % / 0.5–1 % | quencher |
|---|---|---|---|---|
| **Ar/CO₂/iC₄H₁₀ 93/5/2** (planned) | 106 (8 mixed) | 36 µm/ns, 286, 24 / 35 % | 41, 303, 15 / 28 % | 5 % CO₂ + 2 % iC₄H₁₀ |
| Ar/CH₄/CO₂ 93/5/2 | 62 (8 mixed) | 44, 430, **4** / 25 % | 43, 448, **5** / 11 % | 5 % CH₄ + 2 % CO₂ |
| Ar/CO₂ 97/3 | 115 (10 L), 8 mixed | 39, 432, **3** / 24 % | 38, 463, 7 / 9 % | 3 % CO₂ |
| Ar/CO₂ 95/5 | mixed only (8) | 38, 327, 19 / 35 % | 42, 354, 9 / 25 % | 5 % CO₂ |
| Ar/CO₂ 93/7 | 24 | 32, 269, 27 / 35 % | 38, 290, 20 / 31 % | 7 % CO₂ |
| Ar/CO₂ 92/8 | 6.0 | 28, 242, 28 / 33 % | 35, 259, 22 / 31 % | 8 % CO₂ |
| Ar/CO₂ 90/10 | 43 | 22, 208, 27 / 29 % | 29, 224, 24 / 29 % | 10 % CO₂ |
| Ar/CO₂ 82/18 | 5.6 | 12, 157, 17 / 18 % | 15, 156, 17 / 18 % | 18 % CO₂ |
| Ar/CO₂ 80/20 | 28 | 11, 150, 15 / 16 % | 13, 150, 15 / 17 % | 20 % CO₂ |
| Ar/CO₂/iC₄H₁₀ 96.5/2/1.5 | mixed only (8) | 39, 433, 2 / 22 % | 38, 453, 7 / 8 % | 2 % CO₂ + 1.5 % iC₄H₁₀ |

What this shows:

1. **Removing the isobutane does not hurt the drift.** Ar/CO₂ 93/7 has nearly the same v, D_T and water spread as
   the planned 93/5/2, at a quarter of the price. The store's Ar/CO₂ 92/8 is close to 93/7, a little slower and with a
   little less diffusion (28–35 µm/ns, 242–259 µm/√cm, spread 28 / 22 %), at one eighteenth of the price of 93/5/2.
2. **The steadiest gases all have little quencher.** The methane premix, Ar/CO₂ 97/3 and Ar/CO₂/iC₄H₁₀ 96.5/2/1.5
   keep v within 2–4 % over 0.1–0.5 % water at 1000 V. They pay for it with D_T of 430–450 µm/√cm. Of these three, only
   the methane premix is sold in a 50 L bottle. The other two need a mixer, or a custom order.
3. **More CO₂ means less diffusion and less sensitivity to water, but a slow drift.** Ar/CO₂ 82/18 and 80/20 have
   the smallest diffusion of all (150–157 µm/√cm). Their spread is about 16 %, and it hardly changes between the
   0.1–0.5 % and the 0.5–1 % water bands. They are therefore the most robust gases if the water turns out as high as
   at n_TOF. However, they drift at only 11–15 µm/ns at 1000–1200 V. An electron from B's cathode then takes 2.1–2.9 µs
   to reach the mesh. This needs 35–50 DREAM samples of 60 ns, against the 20 used at n_TOF, and each event takes
   longer to read out. They also attach more electrons to O₂ (§3). At €5.6/m³, Ar/CO₂ 82/18 is the cheapest gas in
   the store.
4. **Quenching is the one property Magboltz does not give, and it decides between the cheap and the planned gas.**
    - ATLAS runs its NSW Micromegas with Ar/CO₂/iC₄H₁₀ 93/5/2, and keeps Ar/CO₂ 93/7 as the backup gas
      ([arXiv:2305.16623](https://arxiv.org/abs/2305.16623)). The 2 % isobutane lowered the voltage on the resistive strips by
      about 55–70 V for the same efficiency (500 against 570 V). In the GIF++ irradiation test it also removed the
      discharge spikes seen in Ar/CO₂.
    - In our own chambers at n_TOF, the drift discharged only in the least quenched gas, Ar/iC₄H₁₀ 95/5. It did not
      discharge in Ar/CO₂ 80/20 (`GAS_STUDY.md` §11).
    - At LNL there is no gamma flash, and the rate is about 2 Hz/cm². The discharge risk is therefore much lower
      than at n_TOF or in the NSW.
    - We have no measurement of the mesh gain or the discharge rate of our chambers in Ar/CO₂ 93/7 or 92/8.

## 6. Our own gas mixer

A mixer is a set of thermal mass-flow controllers (MFCs), one per gas, that sets the flow of each pure gas into a
common line. The n_TOF mixer (`~/PycharmProjects/nTof_x17_DAQ/gas_mixer_control/`) used two Bronkhorst MFCs, but they
were borrowed from the CERN gas group and cannot come to LNL (`x17_facility_search/slow_control/GAS_PANEL.md` §6.1).
We would therefore buy one.

### 6.1 What it costs to build (prices found 8 Dec 2026)

| part | price found | source |
|---|---|---|
| MFC, Alicat MC, any range 10–500 sccm, ±0.6 % of reading, multi-gas | $1,705 each | store.alicat.com |
| MFC, MKS GE50A, 10 or 500 sccm, ±1 % of set point | €2,040 each (15-week lead time) | mks.com |
| MFC, Sensirion SFC5500 (Ar, CO₂, CH₄; **no isobutane**) | £1,004 | Farnell UK |
| Bronkhorst EL-FLOW, Vögtlin red-y, Brooks; packaged mixers (Alicat, Environics, Sonimix) | on request | |
| two-stage Ar or CO₂ regulator | ~€366 | Messer (Greek reseller) |
| isobutane regulator (liquefied gas) | $437 | Airgas LC241 |
| flashback arrestor; check valve; 24 V solenoid valve | $130–175; $97; $174 | Airgas; Swagelok; Bürkert 6013 |
| fixed flammable-gas (LEL) detector | £578–1,009 | Honeywell Sensepoint XCL |
| gas cabinet for 2 × 50 L | €2,363 | asecos G-CLASSIC-30 |

We do not know whether Alicat's gas list includes isobutane **(check at order)**.

From these prices, we estimate:

- **Ar + CO₂ (two MFCs): €4.5–6k.** Two MFCs (~€3.0k), two regulators (~€0.7k), solenoid and check valves (~€0.5k),
  fittings, a mixing volume, a supply and the readout (~€0.5–1k, estimate). The high end uses MKS controllers.
- **Ar + CO₂ + iC₄H₁₀ (three MFCs): €6.5–11k.** Three MFCs (~€4.5k) and the parts above (~€1.5–2.5k), plus the
  flammable-gas parts: isobutane regulator, flashback arrestor, LEL detector, cabinet (~€4–5k). A wall bracket
  instead of the cabinet gives the low end. This does not include the labour of LNL's flammable-gas safety file, or
  hazardous-area (ATEX) versions of the parts if LNL requires them **(ask)**.

A mixer also replaces the electronic flow controller that is already a planned upgrade (`gas_mfc` + `gas_mfcpsu`,
~€1.26k). We subtract this from the mixer's cost.

### 6.2 What it costs to run

Fed from 50 L bottles of pure gas from the CERN store, the gas costs about €8.4/m³ for Ar/CO₂/iC₄H₁₀ 93/5/2, €8.3/m³ for
Ar/CH₄/CO₂ 93/5/2 and €7.8/m³ for Ar/CO₂ 97/3. The argon is 90 % of this. Pure isobutane is the only gas we would buy
in a larger bottle than we use: one 10 L bottle (5 kg, CHF 253) makes about 100 m³ of a 2 % mixture.

### 6.3 Cost against the volume

Figure `figures/cost_vs_volume.png` shows the total cost against the gas volume used, in whole bottles, with ~10 % left
in each bottle at the change. The mixer lines include the hardware (central estimate, minus the €1.26k flow
controller it replaces), and their bands span the hardware's low and high estimates. The grey bands are the volumes of slot 1 and of slots 1 + 2.

| option | € slot 1 (10.8 m³) | € slots 1 + 2 (51.8 m³) | € slots 1 + 2, high (78.4 m³) |
|---|---|---|---|
| Ar/CO₂/iC₄H₁₀ 93/5/2 premix (planned) | 1,755 | 6,435 | 9,361 |
| Ar/CH₄/CO₂ 93/5/2 premix | 1,245 | 3,735 | 5,602 |
| Ar/CO₂ 93/7 premix, class 1 | 362 | 1,447 | 2,170 |
| Ar/CO₂ 92/8 premix | 104 | 364 | 521 |
| Ar/CO₂ 82/18 premix | 67 | 334 | 534 |
| own mixer, Ar + CO₂ + iC₄H₁₀ | 8,304 | 8,550 | 8,797 |
| own mixer, Ar + CO₂ | 4,033 | 4,361 | 4,526 |

The **break-even volume** is the volume beyond which the mixer stays cheaper.

| mixer | against the 93/5/2 premix | against the methane premix | against Ar/CO₂ 93/7 | against Ar/CO₂ 92/8 or 82/18 |
|---|---|---|---|---|
| Ar + CO₂ + iC₄H₁₀ (~€9k) | 75 m³ | 135 m³ | > 400 m³ | never |
| Ar + CO₂ (~€5k) | 35 m³ | 64 m³ | 210 m³ | never |

What this shows:

- **For slot 1 no mixer pays.** Slot 1 uses about 11 m³, and even the cheaper mixer costs twice the planned premix.
- **Over slots 1 and 2, the three-gas mixer breaks even only at the high end of our volume estimate** (78 m³ against 75 m³),
  and only against the planned premix. Against the methane premix it would need about 135 m³. In other words, it pays
  only if the programme continues well beyond slot 2.
- **The two-gas mixer pays against the isobutane premix after 35 m³**, which is within slots 1 and 2. However, Ar/CO₂ from
  a premixed bottle is cheaper still. The case for the two-gas mixer is therefore not the price. It is that it makes any
  Ar/CO₂ ratio. With it we could, for example, run 97/3, which is as steady as the methane premix and has no hydrocarbon, or
  tune the CO₂ to the water we actually measure (`GAS_STUDY.md` §5). It also logs the flow, which the plan wants anyway.

## 7. A cheap gas buys a drier gas

`GAS_STUDY.md` showed that keeping the water below 0.5 % matters more than the choice of gas. The water that
permeates the chambers is diluted by the flow, so the water fraction falls as 1 / flow. Figure
`figures/flow_water_cost.png` shows, on the left, the water at B's outlet against the total flow through A then B. The
ingress per chamber is taken from `x17_facility_search/slow_control/SENSOR_OPTIONS.md` §2. One curve is a bare 60 µm
mylar window (~6000 ppm at 1 L/h, an estimate). The other is an aluminised window that is 10× better (a pessimistic
estimate for the new windows). The bare-window rate reproduces n_TOF: four chambers in series at 4.4 L/h give 0.55 %.
The right panel shows what a month of gas costs at each flow.

| total flow | water at B, bare windows | water at B, aluminised (×10) | € per 30 days: 93/5/2 premix | methane premix | Ar/CO₂ 92/8 | mixed 93/5/2 |
|---|---|---|---|---|---|---|
| 6 L/h | 0.20 % | 0.02 % | 460 | 270 | 26 | 36 |
| 12 L/h | 0.10 % | 0.01 % | 920 | 540 | 52 | 73 |
| 24 L/h | 0.05 % | 0.005 % | 1,840 | 1,070 | 104 | 145 |

What this shows:

- **If the new windows let in as much water as n_TOF's, the flow matters.** Going from 6 to 12 L/h brings the gas from
  the "target" band into the "dry" band (≤ 0.1 %), where the intermediate gases are steady (`GAS_STUDY.md` §6). With the
  planned premix this costs about €460 more per month. With Ar/CO₂ it costs about €26 more per month.
- **If the aluminised windows work, the water stays below 0.05 % at 3 L/h or more,** and the flow then hardly matters.
- The gas sensors at A's inlet, between A and B and at B's outlet (`slow`) measure which case we are in. The flow
  controller can then be turned up if needed. The first days of the bench test M5 already answer this.

## 8. The options weighed

| option | € slot 1 | € slots 1 + 2 | drift (1000 V, 0.1–0.5 % water) | quenching | safety at LNL | effort |
|---|---|---|---|---|---|---|
| A. Ar/CO₂/iC₄H₁₀ 93/5/2 premix (planned) | 1,755 | 6,435 | 24 % spread, D_T 286 | the most (2 % iC₄H₁₀); the NSW baseline | non-flammable by ISO 10156 by a margin of 1.8; no SDS found | none |
| B. Ar/CH₄/CO₂ 93/5/2 premix | 1,245 | 3,735 | **4 %**, D_T 430 | weak (CH₄) | ISO margin 1.7; European suppliers label Ar/CH₄ 95/5 flammable | none |
| C. Ar/CO₂ 93/7 premix | 362 | 1,447 | 27 %, D_T 269 | CO₂ only: the NSW backup gas, ~60 V more on the mesh | inert | none |
| D. Ar/CO₂ 92/8 or 82/18 welding premix | 67–104 | 334–364 | 92/8: 28 %, D_T 242; 82/18: 17 %, D_T 157 but 12 µm/ns | CO₂ only | inert | check the O₂ and water spec |
| E. own Ar + CO₂ mixer | 4,033 | 4,361 | any Ar/CO₂ ratio; 97/3: **3 %**, D_T 432 | CO₂ only, tunable | inert | build, calibrate, log |
| F. own Ar + CO₂ + iC₄H₁₀ mixer | 8,304 | 8,550 | any; 96.5/2/1.5: **2 %**, D_T 433 | tunable, isobutane available | **pure isobutane bottle in the hall**: flammable-gas file, LEL detector, cabinet | the most |
| G. bank of 93/5/2 | — | 1,913 | as A | as A | as A | stays at CERN: not usable at CEA or LNL |

## 9. Recommendation and decisions for Dylan

**Decided on 8 Dec (Dylan):** the NSW gas 93/5/2 is the baseline, and Ar/CO₂ is the cheaper backup. The points below
are the recommendation as written before that decision. Point 2 is how the backup gets tested.

1. **Slot 1: no mixer.** The gas is ~€1.8k of a ~€23k test, and no mixer pays back at 11 m³.
2. **Add Ar/CO₂ 93/7 (class 1, CHF 169) to the bench test M5**, next to 93/5/2 and the methane premix. It costs about
   €180 more. The bench test then measures the one thing that separates the cheap gas from the planned one: the mesh gain and the
   discharge rate without isobutane, with the drift at 1000–1200 V.
    - If 93/7 is stable, we use it at LNL. It drifts like 93/5/2 at a quarter of the price, it is inert under every rule, and it
      saves ~€1.4k in slot 1 and ~€5k over slots 1 and 2.
    - If 93/7 is not stable, the methane premix is the cheaper choice with a hydrocarbon. It saves €0.5k / €2.7k and is the
      steadiest gas in stock, but it is weakly quenched and may be labelled flammable.
    - The planned 93/5/2 stays the choice if the chambers need isobutane.
3. **Turn the flow up if the water is above ~0.1 %.** With an Ar/CO₂ premix, doubling the flow costs ~€26 a month.
4. **Slot 2: decide on a mixer after slot 1.**
    - A two-gas Ar + CO₂ mixer (~€5k) is worth building if the bench shows that an Ar/CO₂ ratio the store does not sell
      (97/3 or 95/5) works better, or if we want the flow control and logging anyway.
    - A three-gas mixer with isobutane pays only beyond ~75 m³ against the 93/5/2 premix, and ~135 m³ against the methane
      premix. It also needs LNL to accept a pure isobutane bottle in the hall. It is worth it only for a long programme
      that needs isobutane.
5. **Questions to ask.**
    - CERN store: the grade and impurities of the 92/8; why class 1 93/7 is cheaper than class 3; whether store
      bottles may leave CERN (already on `gas_run`).
    - LNL (Pierfrancesco): LNL's gas supplier and its price for Ar/CO₂ 93/7, Ar/CO₂/iC₄H₁₀ 93/5/2 and Ar/CH₄/CO₂ 93/5/2;
      the supplier's safety data sheet for the two 93/5/2 premixes (flammable or not); whether a small isobutane bottle
      is allowed in the hall (only if we consider option F).
    - CEA (Stephan): can the bench run a third gas (Ar/CO₂ 93/7)?

Not changed in this study: `planning/plan.py` and `planning/test_items.py` still budget 3 bottles of 93/5/2 (Dylan, 7 Dec).

## 10. Files

| path | what |
|---|---|
| `cost_study.py` | prices, supply options, performance at 700 / 1000 / 1200 V, volumes, break-even, figures |
| `out/cost_options.csv` | € per m³ of every option, flammability, hardware cost |
| `out/cost_perf.csv` | v, D_T, the water spreads and the drift time per gas and voltage |
| `out/cost_scenarios.csv` | € per option for slot 1, slots 1 + 2 and the high estimate |
| `figures/cost_vs_stability.png`, `cost_vs_volume.png`, `flow_water_cost.png` | the three figures |
| `magboltz/mixtures.py` | Ar/CO₂ 92/8, 82/18 and 80/20 added on 8 Dec (the store's cheap Ar/CO₂), and fine water steps for 93/7 and 90/10 |
