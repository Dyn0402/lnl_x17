# The Micromegas gas for the LNL feasibility run

Started 2026-11-25, Magboltz study 2026-11-25/26 (dylan-MS-7C84). Status: **study done, choice not made yet** (§8 lists
what decides it). Scripts and outputs are in this folder (§9).

Interactive version (every curve explorable, 28 gases, water slider): <https://dylan-neff.web.cern.ch/notes/lnl-gas-study.html>,
built by `make_gas_note.py` (template in `note/`). Rebuild: `python3 gas/make_gas_note.py OUT.html`, then `add-note.py OUT.html --slug lnl-gas-study --force --date 2026-12-11 --tags "x17, lnl, gas, micromegas, magboltz"`
(pass the tags and date every time, or the note falls into "Unfiled")
in dylan-cern-site (rsync only `notes/lnl-gas-study.html`, `notes/index.html`, `hub/index.html`, `sw.js` if another session has builds pending).

## 1. The question and the constraints

At n_TOF we chose the gas to survive the gamma flash. At LNL there is no flash. The beam is 1.10 MeV protons, below the
⁷Li(p,n) threshold of 1.88 MeV, so there are no neutrons either. The gamma background is about 2 Hz/cm² per Micromegas
(`slot1_feasibility/GAMMA_478_ESTIMATE.md` §3.1), which the gas composition hardly changes. For this reason we choose the
gas for tracking and for convenience. We set four constraints.

1. **The drift voltage.** The drift cathodes of some chambers do not hold more than 800 V. At n_TOF, chamber A (det3)
   sparked at 800 V on 17 July 2026 (run_51 `run_config.json`: "det A drift 550 V (sparking at 800 V)"). It ran at
   550–600 V for runs 51–59. From run 77 to run 162 (production) all four chambers ran at 700 V. Chamber A had held
   1000–1100 V on the CEA bench in June, so the limit appeared after transport. Chamber B (det2) ran 800 V at n_TOF and
   now needs a drift repair. **We therefore design for at most 700 V on both chambers, and we treat 800 V as a stretch
   that may not be available.** The mesh is at ground, so the drift field is the drift voltage divided by the gap. The
   gaps are 28.1 mm for A and 31.3 mm for B (nTof_x17 `rerun/PAPER1_NUMBERS_2026-10-31.md`, DET4GAP row). Chamber B sets
   the limit: 700 V gives at most **224 V/cm**, and 800 V gives at most **256 V/cm**. Chamber A reaches 249 V/cm at 700 V.
2. **Water.** There will be water in the gas. At the SPS the gas fit found 1.5–1.8 % water, and n_TOF had about as much.
   We hope to keep it below 1 %, and ideally to drive it towards 0.1 %. We therefore look at three bands of water:
   "dry" (0–0.1 %), "target" (0.1–0.5 %) and "as at n_TOF" (0.5–1.0 %).
3. **The figures of merit.** We want a drift velocity v that stays stable, and a small transverse diffusion D_T. The
   number of primary electrons was the first idea, but §4 shows that it is the same for every candidate.
4. **Convenience.** A non-flammable premix avoids the flammable-gas safety file at LNL and the ADR rules for shipping a
   flammable gas. CF₄ has a global warming potential of about 7,400, and CERN is phasing it out. For these reasons we
   keep the CF₄ mixtures as references only.

## 2. Which mixtures are non-flammable (ISO 10156)

ISO 10156:2017 classifies a mixture of flammable and inert gases. By its formula (3), the mixture is not flammable in air if

  Σ A_i (100/T_ci − 1) ≤ Σ B_k K_k.

Here A_i is the percentage of each flammable gas and B_k the percentage of each inert gas. T_ci is the most of that gas
which, mixed with nitrogen, is still not flammable. It is 3.4 % for isobutane and 8.7 % for methane (Table 2). K_k is the
nitrogen equivalency of each inert gas. It is 0.55 for argon, 1.5 for CO₂ and 2 for CF₄ (Table 1).

Argon is a weak inert gas (K = 0.55). For this reason the limits are tight:

- **Ar/iC₄H₁₀ holds at most 1.9 % isobutane.** Ar/iC₄H₁₀ 98/2 is therefore flammable, by a small margin. 95/5 and 90/10
  are clearly flammable.
- **The NSW gas Ar/CO₂/iC₄H₁₀ 93/5/2 is non-flammable, but only just** (56.8 ≤ 58.7). The 5 % of CO₂ is what makes it
  pass. At 2 % isobutane, about 3 % of CO₂ is the least that is needed.
- **Ar/CH₄ holds at most about 5 % methane.** P10 (Ar/CH₄ 90/10) is therefore flammable by this rule.

`magboltz/mixtures.py` computes the margin for every candidate (the `flam_margin` column of `out/ranking.csv`). LNL's
safety office makes the final classification **(ask)**. The water in the gas counts as an inert gas, so leaving it out is
conservative.

## 3. Method

- **Magboltz** through Garfield++ (pin 927e5c21, the nTof_x17 install) computes v, D_T, D_L and the attachment
  coefficient η. Each table covers 40–600 V/cm (16 field points, 5 × 10⁷ collisions per point) at **760 Torr and 20 °C**.
  Legnaro is about 10 m above sea level.
- **18 mixtures** (§2 and `mixtures.py`): 14 that are non-flammable by ISO 10156, Ar/iC₄H₁₀ 95/5 and 90/10 as flammable
  references, and the two CF₄ mixtures as references.
- **Water** displaces argon at 0, 0.25, 0.5, 1.0 and 1.5 %. For the 10 most interesting gases we added 0.1, 0.375 and
  0.75 %. We also ran **200 ppm O₂** at 0.5 % water, since the n_TOF and SPS fits found 130–400 ppm.
- **Temperature check.** Three gases were also run at 303 K. Their drift velocity agrees with the 293 K table read at
  E × 303/293 to 0.1 %. This means v depends only on E/N, as expected. Therefore the sensitivity to temperature and
  pressure follows from the slope S = d ln v / d ln E: a change of 1 K changes v by S × 0.34 %, and a change of 1 hPa
  changes v by −S × 0.10 %.
- **The operating field.** For each gas and each water band we choose the field, between 100 V/cm and the limit, where
  v changes least across the band. We also require that the slowest drift crosses B's gap within 1.9 µs (32 DREAM
  samples of 60 ns), so v ≥ 16.5 µm/ns. The "spread" is (v_max − v_min)/v_mean over the band.
- **HEED** gives the primary clusters for an 8 MeV electron (`magboltz/heed_primaries.py`).
- The desktop ran all 141 tables (about 60 core-hours, 14 at a time), so we did not need lxplus. No table failed.

## 4. Primary ionisation is not where the candidates differ

HEED gives **29–37 clusters/cm and 84–97 electrons/cm** for every candidate (`out/heed_primaries.json`). Over 3 cm this
is 90–110 clusters, and every argon mixture is within about ±10 % of the others. We therefore drop this criterion.

## 5. Water moves the velocity peak, and this decides the choice

Figure `figures/v_vs_E.png` shows v(E) for every candidate, from dry (dark) to 1.5 % water (light). The blue band is the
range we can reach with 700 V on B. Figure `figures/peak_vs_water.png` shows the field at which v peaks, against the water
fraction.

The main finding is simple. **Water hardly changes the height of the velocity peak, but it moves the peak to a higher
field.** Water is a strong inelastic scatterer at low electron energy. It cools the electrons, so the same velocity
needs a higher field. Near the peak, v does not depend on the field to first order, so v is also stable against
temperature, pressure and small changes in water. On the rising side of the curve, which is below the peak, v changes
almost in proportion to E/N and changes strongly with water.

| field of the v peak (V/cm) | dry | 0.25 % | 0.5 % | 1 % water |
|---|---|---|---|---|
| Ar/iC₄H₁₀ 98.2/1.8 | 99 | 170 | 243 | 415 |
| Ar/CH₄ 96/4 | 69 | 169 | 243 | 349 |
| Ar/iC₄H₁₀ 95/5 (flammable) | 204 | 291 | 415 | > 450 |
| Ar/CO₂ 97/3 | 245 | 349 | 415 | > 450 |
| Ar/CO₂/iC₄H₁₀ 96.5/2/1.5 | 243 | 294 | 415 | > 450 |
| Ar/CH₄/CO₂ 94/4/2 | 243 | 291 | 349 | > 450 |
| Ar/CO₂/iC₄H₁₀ 93/5/2 (NSW) | > 450 | > 450 | > 450 | > 450 |

What this shows:

- **Only gases with very little quencher keep the peak inside our window when wet.** These are Ar/iC₄H₁₀ 98.2/1.8 and
  Ar/CH₄ 96/4. Dry, they peak at 70–100 V/cm. With 0.25–0.5 % water they peak at 170–240 V/cm, which is within the
  700 V range of B.
- **The NSW gas never reaches its peak in our window.** In 93/5/2 the peak is above 450 V/cm even dry. At 222 V/cm it
  sits on the steep side: S ≈ 1.1, which means about 0.4 % of v per kelvin and about 10 % of v per 0.1 % of water.
  The NSW chambers run at 600 V/cm over a 5 mm gap. Our gap is 30 mm and our limit is 700–800 V, so this gas does not
  suit our chambers.
- **Gases with an intermediate quencher** (Ar/CO₂ 97/3, 96.5/2/1.5, Ar/CH₄/CO₂ 94/4/2, and the flammable 95/5) peak
  inside the window only when the gas is dry.

## 6. Results: stability against diffusion

Figure `figures/v_vs_water.png` shows v against water for six gases, each at its best field for the target band.
Figure `figures/tradeoff.png` shows every candidate's spread in the target band against its D_T. The full numbers are in
`out/ranking.csv` and `out/summary.json`. The table gives each band at the best field with 700 V on B.

| gas (non-flammable unless marked) | dry: field, spread, D_T | target 0.1–0.5 %: field (V on B), spread, v range, D_T | 0.5–1 %: spread | with 800 V on B: target spread |
|---|---|---|---|---|
| **Ar/iC₄H₁₀ 98.2/1.8** | 102 V/cm, 0 %, 654 | **181 V/cm (566 V), 7 %, 31–33 µm/ns, 518 µm/√cm** | 33 % | 7 % |
| **Ar/CH₄ 96/4** | 101 V/cm, 1 %, 732 | **174 V/cm (544 V), 8 %, 34–37 µm/ns, 569 µm/√cm** | 32 % | 8 % |
| Ar/CO₂/iC₄H₁₀ 96.5/2/1.5 | 222 V/cm, 2 %, 440 | 222 V/cm, 28 %, 29–38, 370 | 49 % | 17 % |
| Ar/CH₄/CO₂ 94/4/2 | 222 V/cm, 3 %, 455 | 222 V/cm, 30 %, 31–42, 383 | 53 % | 18 % |
| Ar/CO₂ 97/3 | 222 V/cm, 4 %, 436 | 222 V/cm, 32 %, 27–37, 359 | 50 % | 20 % |
| Ar/CO₂/iC₄H₁₀ 93/5/2 (NSW) | 222 V/cm, 9 %, 284 | 222 V/cm, 39 %, 18–26, 244 | 39 % | 35 % |
| Ar/iC₄H₁₀ 95/5 (flammable, current plan) | 222 V/cm, 1 %, 456 | 222 V/cm, 21 %, 33–41, 385 | 48 % | 12 % |
| Ar/iC₄H₁₀ 90/10 (flammable, n_TOF) | 222 V/cm, 6 %, 352 | 222 V/cm, 35 %, 27–39, 302 | 48 % | 28 % |
| Ar/CF₄/iC₄H₁₀ 95/3/2 (T2K, CF₄) | 222 V/cm, 13 %, 307 | 222 V/cm, 58 %, 37–66, 270 | 62 % | 48 % |

D_T is given in µm/√cm. Over the full 3 cm gap the transverse spread is D_T × 1.73, for example 0.9 mm for 518 µm/√cm
and 0.42 mm for 244 µm/√cm. The strip pitch is 0.78 mm.

What the table shows:

1. **With 0.1–0.5 % water, the two low-quencher gases are about 5× steadier than the NSW gas.** Both sit at about
   175–180 V/cm, which is about 550–570 V on B and well below the 700 V limit. In the middle of the band their drift
   velocity moves by only about 0.6 % per 0.1 % of water, and by less than 0.04 % per kelvin.
2. **Their cost is diffusion.** Their D_T is about 520–570 µm/√cm, against 244 for 93/5/2 and 385 for 95/5. Their D_L
   is about 300–310 µm/√cm, against 286 for 93/5/2, so the longitudinal diffusion is about the same.
3. **If the gas stays dry (≤ 0.1 %), the intermediate gases become the better choice.** 96.5/2/1.5, Ar/CH₄/CO₂ 94/4/2
   and Ar/CO₂ 97/3 then keep v within 2–4 % at 222 V/cm, with D_T of 440–455. They have more quencher than the
   low-quencher gases and less diffusion. However, a little water ruins them: at 0.1–0.5 % water their spread is 28–32 %.
4. **No candidate is stable at 0.5–1 % water within 256 V/cm.** Every spread is 32 % or more. Water at the n_TOF level
   would therefore make any of these gases a calibration problem, whichever we choose. **Keeping the water below 0.5 %
   matters more than the choice of gas.**
5. **The 800 V stretch helps only the intermediate gases** (28 → 17 % for 96.5/2/1.5). It does nothing for the
   low-quencher gases, which do not need it, and little for 93/5/2.
6. **Oxygen.** With 200 ppm O₂ and 0.5 % water, 54 % (93/5/2) to 78 % (Ar/CH₄ 96/4) of the electrons from the cathode
   survive the 3 cm drift. Water alone attaches nothing. The low-quencher gases lose the fewest electrons, but every gas
   loses a significant fraction. Therefore oxygen also has to be kept low: tight joints, metal lines and enough flow.
7. **The drift time** at the target field is about 0.9–1.0 µs for the low-quencher gases. This is less than n_TOF's
   20 samples × 60 ns (1.2 µs) window. For 93/5/2 the drift time is 1.8 µs, which needs 32 samples.

## 7. What Magboltz does not tell us

- **Gain and spark stability.** Both leaders have less than 2 % quencher. Gases with that little quencher can have
  photon feedback, a steep gain curve and sparks. We have run 95/5 and 90/10 (n_TOF), and 93/5/2 and 88/10/2 CF₄ (SPS),
  but never < 2 % quencher in these chambers. Garfield (nTof_x17 `garfield_sim/results/HV_EQUIVALENCE.md`) puts
  Ar/iC₄H₁₀ 98/2 about 65 V below 95/5 for the same gain, with a similar slope. That is only a simulation of the gain,
  not of the stability. **A bench test on cosmics decides this (§8).**
  **§14 (13 Dec) adds the gain of the NSW gas and of Ar/CO₂:** at the n_TOF working gain our chambers need about
  560–590 V in 93/5/2 and 625–655 V in Ar/CO₂ 93/7. The gain is reachable in both. The discharge rate is still open.
- **What the extra diffusion does to the angle resolution.** A larger D_T spreads each cluster over more strips. That
  gives more strips per track, but the strips are also more correlated and the per-strip timing is noisier. We have not
  simulated this. The MX17 response simulation (MX17_Geant `design/RESPONSE_SIM_PLAN.md`) with D_T and D_L as inputs could answer it. The
  SPS runs give one data point with these chambers: run 53 (93/5/2) and run 63 (CF₄ 88/10/2). However, they differ in
  water and field as well, so they do not isolate D_T.
- **The water we will actually have.** The study gives v for a given water fraction. The water fraction itself depends
  on the gas lines, the chambers' outgassing and the flow (x17_facility_search `slow_control/`).
- Magboltz cross-sections for water and isobutane carry their own uncertainty, typically a few percent on v. The trends
  across mixtures are more reliable than the absolute values.

## 8. Recommendation and the decisions left

The recommendation depends on how dry we can keep the gas, which we do not know yet.

1. **Fix the gas system first, whichever gas we choose.** Metal or low-permeation lines, parallel feeds, a dryer and a
   water sensor at the inlet and outlet (x17_facility_search `slow_control/SENSOR_OPTIONS.md` §6). The low-permeation
   lines (€0.4k) move from the "low-budget upgrade" tier to the critical tier.
2. **The baseline: Ar/iC₄H₁₀ 98.2/1.8 or Ar/CH₄ 96/4 at about 175–180 V/cm (550–570 V on B).** They are non-flammable,
   they are within the 700 V limit with margin, and they are the most stable from 0.1 to 0.5 % water. Of the two,
   isobutane is the better-known quencher in our chambers and has slightly less diffusion. Methane is cheaper, gives a
   slightly faster drift, and has a larger margin below its flammability limit (42 against 53, compared with 51 against
   54 for isobutane). A premix with 1.8 % isobutane needs a supplier who certifies it below the 1.9 % limit **(ask SIAD / Sapio /
   Air Liquide)**.
3. **If we can show that the gas stays below 0.1 % water,** move to Ar/CO₂/iC₄H₁₀ 96.5/2/1.5 or Ar/CH₄/CO₂ 94/4/2 at
   about 220 V/cm. They have less diffusion (about 440–455 µm/√cm dry) and more quencher.
4. **Not the NSW gas 93/5/2** with these drift cathodes. It needs about 500 V/cm to reach its peak.
5. **The bench test that decides between items 2 and 3.** At CEA, with chamber A on cosmics, we take a gain and spark
   scan in 98.2/1.8 (or Ar/CH₄ 96/4) and in 96.5/2/1.5. We take a drift scan at 100–250 V/cm in each, with the water
   measured. We compare the angle resolution and the efficiency with the June 95/5 runs.
   This needs about 2 bottles and ~1 week. **(ask CEA: can the bench run a premix of ours?)**
6. **Simulation follow-up:** the effect of D_T 250 against 550 µm/√cm on the angle resolution, in the MX17 response
   simulation.
7. **Questions for LNL:** the flammability classification of the chosen mixture, and whether LNL stocks argon premixes.

## 9. Files

| path | what |
|---|---|
| `magboltz/mixtures.py` | the candidates, the water and O₂ grid, the ISO 10156 calculation (`python3 mixtures.py` prints the flammability table) |
| `magboltz/drift_one.py` | one Magboltz table → `out/tables/<key>.json` |
| `magboltz/run_local.sh` | runs every missing table on the desktop (`./run_local.sh 14`; needs nTof_x17 `garfield_sim/setup_garfield.sh`) |
| `magboltz/heed_primaries.py` | HEED clusters per cm → `out/heed_primaries.json` |
| `analyze.py` | metrics, operating fields, ranking and figures (system python3) |
| `out/ranking.csv`, `out/summary.json` | every candidate's numbers per band and voltage limit |
| `out/metrics.csv` | v and D_T at 150 / 200 / 224 / 256 V/cm for every gas and water level |
| `figures/` | `v_vs_E`, `DT_vs_E`, `peak_vs_water`, `v_vs_water`, `tradeoff` |
| `voltage_plots.py` | §12: v, D_T and the water spread against the drift voltage (400–1200 V), every gas with ≥ 3 % quencher |
| `compare_gases.py` | §12: the hydrocarbon-quenched gases overlaid, at 0.25–1 % water |
| `hv_history/` | §11: the drift HV history of every chamber (`HV_HISTORY.md`, `scan_drift_hv.py`, CSVs) |
| `out/vdrift_table.csv` | v (gap range) and D_T at 500–1200 V for every gas and water fraction |

## 10. Which premixes can be ordered (added 2026-11-26)

The CERN store lists argon premixes with a code (SCEM), a price and a lead time. We took them from Dylan's scrape of
the store catalogue (`~/PycharmProjects/Misc/cern_catalogue_scraper/cern_gases.csv`, 29 Sep 2026, CHF).

| premix | SCEM | per bottle | CHF | lead time | ISO 10156 |
|---|---|---|---|---|---|
| Ar/iC₄H₁₀ 98/2 | 61.02.05.020.3 | 5.45 m³ | 288 | 30 wd | flammable, just (56.8 > 53.9) |
| Ar/iC₄H₁₀ 97.7/2.3 | 61.03.05.009.2 | 5.0 m³ | 287 | 30 wd | flammable |
| Ar/iC₄H₁₀ 95/5, 90/10 | 61.02.05.027.6, 61.01.05.013.8 | 2.15, 1.05 m³ | 263, 169 | 30 wd | flammable |
| Ar/CH₄ 95/5 (P5) | 61.02.05.018.7 | 7.5 m³ | 197 | 30 wd | at the limit (52.5 against 52.3) |
| Ar/CH₄ 90/10 (P10) | 61.01.05.007.6 | 7.5 m³ | 169 | 30 wd | flammable |
| **Ar/CH₄/CO₂ 93/5/2** | 61.00.05.001.2 | 10 m³ | 582 | 25 wd | **non-flammable** (52.5 ≤ 54.2) |
| **Ar/CO₂/iC₄H₁₀ 93/5/2** (NSW) | 61.03.05.309.8 | 5.5 m³ | 547 | 35 wd | **non-flammable** |
| Ar/CO₂/iC₄H₁₀ 86/10/4 | 61.03.05.003.8 | 2.35 m³ | 346 | 30 wd | flammable |
| Ar/CF₄/iC₄H₁₀ 95/3/2, 88/10/2 | 61.02.05.029.4, 61.01.05.035.2 | 2.5, 7.2 m³ | 302, 263 | 16, 11 wd | non-flammable (CF₄) |
| Ar/CO₂ 97.5/2.5 (10 L), 93/7, 90/10, 80/20, 70/30 | several | | 45–300 | 2–30 wd | non-flammable |

What this shows:

- **The non-flammable gases with a hydrocarbon that are in stock are Ar/CO₂/iC₄H₁₀ 93/5/2 and Ar/CH₄/CO₂ 93/5/2.**
  Every other mixture of §6 (96.5/2/1.5, 95.5/3/1.5, 94/4/2, Ar/CH₄/CO₂ 94/4/2, Ar/iC₄H₁₀ 98.2/1.8, Ar/CH₄ 96/4) would
  be a custom order.
- Outside CERN, the public catalogues list only P10 and P5 as standard detector gases (Air Liquide, Linde, Air
  Products). SIAD publishes no list, but its laboratory makes custom mixtures. A custom mixture is therefore a quote
  request to SIAD, Sapio or Air Liquide **(ask)**.
- We added the store premixes that were not yet simulated (98/2, P5, P10, Ar/CH₄/CO₂ 93/5/2, 86/10/4) to
  `mixtures.py`, together with two ethane mixtures (Ar/CO₂/C₂H₆ 93/5/2 and 92/4/4). The ethane T_ci of 7.6 % is
  recalled, not read from the standard **(check ISO 10156 Table 2)**.

**Cost study (added 2026-12-08):** `COST_STUDY.md` compares the cost per m³ of every option (store prices checked on
8 Dec, other suppliers, an own mixer) with the performance of this study. Ar/CO₂ 93/7 drifts like 93/5/2 at a quarter
of the price. Decided (Dylan, 8 Dec): 93/5/2 stays the baseline and Ar/CO₂ 93/7 (or 92/8) is the cheaper backup,
tested in M5.

**Price check and budget choice (added 2026-12-07).** For the budget we assume Ar/CO₂/iC₄H₁₀ 93/5/2 (Dylan, 7 Dec).
We searched for a supplier price outside CERN. No supplier publishes a price for this ternary mixture, so it is a quote
request **(ask)**. The closest public price is Air Liquide Germany's P10 (Ar/CH₄ 90/10), at €584 net for a 50 L bottle
of 10.8 m³. A mixture with isobutane is filled to a lower pressure, so it holds fewer m³ per bottle and is unlikely to be
cheaper. For this reason we keep the CERN store price, CHF 547 (≈ €585) for 5.5 m³, as the realistic price. The budget
counts 2 bottles for the LNL run and 1 at CEA Saclay for the drift-HV check and the cosmic bench. The methane premix
Ar/CH₄/CO₂ 93/5/2 costs about half as much per m³ (CHF 582 for 10 m³) and stays the fallback.

## 11. The drift voltage our chambers can hold (added 2026-11-26)

`hv_history/HV_HISTORY.md` reads every CAEN monitor log on EOS (14,923 chamber sub-runs). The present chambers have
held **1200 V**: A on the bench on 26 June (4.2 h, Ar/iC₄H₁₀ 95/5) and A and C at n_TOF on 3 July (1.9 h, Ar/CO₂
70/30, with an ohmic 0.36 µA). D held 1200 V but leaked 8–25 µA. At 1000 V, A ran about 20 h and B 13 h with almost
no discharges. Nobody tried more than 1200 V on these chambers.

At n_TOF, with 800 V on the drift, the drift current spiked above 2 µA only in Ar/iC₄H₁₀ 95/5: 0.39 per hour on A and
2.2 per hour on D. There were none in 88/10/2 CF₄, 80/20 or 90/10, and 0.11 per hour on D in 90/10. The spikes came back
when the gas returned to 95/5 on 16–17 July. **Therefore, in the n_TOF beam, the least quenched gas we ran was the one
that made the drift discharge.** This supports keeping at least about 5 % quencher, or testing the drift to 1200 V on
the bench in every candidate gas (task M5).

For these reasons the plots of §12 run from 400 to 1200 V. Green marks the design limit (≤ 700 V), orange 700–800 V,
and purple 800–1200 V, which assumes that A's July problem and B's drift can be repaired.

## 12. The quenched gases against the drift voltage (added 2026-11-27)

Dylan asked for v and D_T against the drift voltage, not the field, for the gases we would actually consider:
non-flammable, without fluorine, and with at least 3 % quencher. The mesh is at ground, so E = V / gap. Our chambers'
gaps run from 28.0 mm (A, det6) to 31.3 mm (B), so one voltage gives a range of fields. The figures draw each curve at
the middle gap (29.6 mm) with a band for the gap range.

- `figures/v_vs_Vdrift.png` and `figures/DT_vs_Vdrift.png`: one panel per gas, one colour per water fraction (0–1.5 %).
- `figures/compare_band.png`: the hydrocarbon gases overlaid. The line is 0.75 % water and the band 0.5–1.0 %.
- `figures/compare_by_water.png`: the same gases at 0.25, 0.5, 0.75 and 1 % water.
- `figures/stability_vs_Vdrift.png`: how much v changes when the water moves within 0.1–0.5 % (top) and 0.5–1.0 %
  (bottom), at each voltage. We leave the gap out of this spread, since each chamber's gap is fixed and calibrated.

The table gives v (µm/ns) and D_T (µm/√cm) at 0.75 % water, and the spread of v over each water band.

| gas | 700 V: v, D_T | 1000 V | 1200 V | spread, 0.5–1 % water, at 700 / 1000 / 1200 V | spread, 0.1–0.5 % |
|---|---|---|---|---|---|
| Ar/CO₂/iC₄H₁₀ 96.5/2/1.5 | 25, 279 | 36, 325 | 39, 356 | 47 / 22 / 8 % | 23 / 2 / 7 % |
| Ar/CO₂/iC₄H₁₀ 95.5/3/1.5 | 21, 248 | 33, 300 | 38, 325 | 47 / 30 / 17 % | 33 / 10 / 2 % |
| Ar/CO₂/iC₄H₁₀ 94/4/2 | 18, 220 | 29, 252 | 35, 273 | 43 / 34 / 24 % | 37 / 19 / 10 % |
| **Ar/CO₂/iC₄H₁₀ 93/5/2** (store) | 15, 206 | 26, 229 | 32, 252 | 40 / 35 / 28 % | 37 / 24 / 15 % |
| Ar/CO₂/iC₄H₁₀ 90/8/2 | 11, 182 | 18, 185 | 24, 195 | 30 / 31 / 29 % | 31 / 27 / 22 % |
| Ar/CO₂/iC₄H₁₀ 88/10/2 | 10, 172 | 16, 167 | 20, 174 | 26 / 27 / 27 % | 26 / 25 / 23 % |
| Ar/CH₄/CO₂ 94/4/2 | 26, 292 | 38, 349 | 41, 381 | 50 / 23 / 8 % | 24 / 2 / 7 % |
| **Ar/CH₄/CO₂ 93/5/2** (store) | 26, 285 | 38, 339 | 42, 367 | 50 / 25 / 11 % | 27 / 4 / 5 % |
| Ar/CH₄/CO₂ 91/5/4 | 19, 226 | 31, 266 | 38, 294 | 46 / 36 / 26 % | 40 / 20 / 10 % |
| Ar/CO₂/C₂H₆ 93/5/2 | 16, 210 | 27, 242 | 34, 270 | 41 / 35 / 27 % | 38 / 22 / 13 % |
| Ar/CO₂/C₂H₆ 92/4/4 | 18, 227 | 30, 259 | 36, 277 | 44 / 34 / 24 % | 37 / 18 / 9 % |
| Ar/CO₂ 97/3 (no hydrocarbon) | 23, 276 | 34, 340 | 38, 374 | 48 / 24 / 9 % | 26 / 3 / 7 % |

What this shows:

1. **A higher drift voltage helps every gas, and it helps the lightly quenched ones most.** The velocity peak moves to
   a higher field when the gas is wet (§5). Going from 700 to 1000–1200 V brings the gases with 3–5 % quencher close to
   their peak at 0.1–0.5 % water. Their spread then falls from 25–40 % to 2–15 %.
2. **At 0.5–1 % water no gas is steady, even at 1200 V.** The best are the gases with the least quencher (96.5/2/1.5,
   Ar/CH₄/CO₂ 94/4/2 and 93/5/2, Ar/CO₂ 97/3) at 8–11 %. The gases with 2 % isobutane or more stay at 24–29 %. Keeping
   the water below 0.5 % therefore still matters more than the choice of gas (§6).
3. **The trade-off with diffusion stays.** At 1200 V and 0.75 % water, the steadiest gases have D_T of 355–380 µm/√cm,
   against 250–275 for 93/5/2 and 94/4/2, and 175–195 for the gases with 8–10 % CO₂.
4. **The store's Ar/CH₄/CO₂ 93/5/2 behaves like a low-quencher gas.** Methane is a weak quencher. This premix is fast
   (38–42 µm/ns at 1000–1200 V) and steady at 0.1–0.5 % water (4–5 %), with D_T near 340–370 µm/√cm. It is in stock and
   non-flammable. Whether 5 % methane plus 2 % CO₂ quenches the mesh and the drift well enough is what the bench must
   show (§11).
5. **Ethane behaves like isobutane.** Ar/CO₂/C₂H₆ 93/5/2 is within 1–2 µm/ns and 5–20 µm/√cm of Ar/CO₂/iC₄H₁₀ 93/5/2,
   and 92/4/4 is close to 94/4/2. With four times less flammability per percent than isobutane (T_ci 7.6 against 3.4,
   to be checked), ethane allows more quencher in a non-flammable mixture. However, no ethane premix is in the CERN store.
6. **The NSW gas (93/5/2, in stock) becomes usable at 1000–1200 V if the gas is dry.** At 0.1–0.5 % water its spread is
   15–24 %, with the smallest diffusion of the fast gases (229–252 µm/√cm). Within the 700 V design limit it is too
   slow (15 µm/ns at 0.75 % water).

In short: if the drift cathodes can be brought back to 1000–1200 V, the two premixes in stock bracket the choice.
Ar/CH₄/CO₂ 93/5/2 is the steady choice, and Ar/CO₂/iC₄H₁₀ 93/5/2 has more quencher and less diffusion. Both need the
water below 0.5 %.

## 13. What the n_TOF temperature dependence tells us (added 2026-11-26)

At n_TOF the drift velocity followed both the humidity and the hall temperature (nTof_x17 `rerun/ntof/vt/README.md`).
The outdoor water vapour alone correlates with chamber C's v at r = −0.84 (−1.9 % per hPa). A hall thermometer adds
−0.8 %/K on A, −2.4 %/K on C and −2.2 %/K on D, with a response time of about 2 hours. The gas mixer is not the cause:
its log shows 9.999 % isobutane and a constant flow.

**The direct effect of temperature is small and has the opposite sign.** A warmer gas is less dense, so E/N rises. In
Ar/iC₄H₁₀ 90/10 at about 230 V/cm this makes v faster by about +0.4 %/K (§3: S × 0.34 %/K, S ≈ 1.2). The measured
slope is about six times larger and negative. For the gases near their velocity peak the direct effect is only about
0.02–0.1 %/K.

**Temperature acts through the water.** Two facts point to this.

1. The temperature slopes scale along the gas chain like the water swings (A 1, C 3.0, D 2.9). A gas-density effect
   would be the same in every chamber. Water that enters at each chamber and adds up down the line gives this pattern.
2. The size is reasonable. At n_TOF 0.1 % of water changes v by about 9 %, so −2.4 %/K on C is about +0.025 % of water
   per kelvin, which is about +5 % per kelvin of C's water inflow. A thermally activated process with an activation
   energy near 35 kJ/mol gives about 5 %/K at room temperature. This is typical of water diffusing through polymers and
   leaving surfaces (from memory, not checked).

Condensation inside the chamber is unlikely. With 0.5 % of water the gas has a dew point near −2 °C, and the chambers
were at 20–25 °C. The likely mechanisms are permeation through the 60 µm Mylar window or the tubing, which rises with
temperature at a fixed outside vapour pressure, and water released by the chamber materials (FR4, epoxy, photoresist,
the resistive layer) as they warm. The data cannot tell these apart. We also had no hygrometer in the hall, so part of
the temperature term may be the hall's own humidity cycle.

What this means for LNL: choosing a gas at its velocity peak removes the direct temperature effect, but not the
effect through the water. Keeping the water low (metal lines, parallel feeds, an aluminised or double window) also
makes it swing less. A hygrometer at the inlet and outlet, and a thermometer and hygrometer in the hall, would separate
the mechanisms. The bench test M5 should log them through a day–night cycle.

## 14. The gain in the amplification gap: the NSW gas against Ar/CO₂ (added 2026-12-13)

Dylan asked whether the gases differ in gain, in particular the NSW gas Ar/CO₂/iC₄H₁₀ 93/5/2 (the baseline) and a pure
Ar/CO₂ mixture (the cheaper backup). The worry is that Ar/CO₂ has less gain without the isobutane. The Magboltz tables
of §3 cannot answer this. They stop at 600 V/cm, and the amplification gap runs at about 30–45 kV/cm. Their Townsend
coefficient is therefore zero everywhere. We ran a new simulation for this question.

### 14.1 Method

- **Avalanche simulation.** Garfield++ (pin 927e5c21) tracks single electrons through the gap with
  `AvalancheMicroscopic`, in a uniform field over a 150 µm parallel-plate gap at 746 Torr and 20 °C. This is the setup of
  the existing nTof_x17 gain scans (`garfield_sim/`, Ar/iC₄H₁₀ 95/5, 90/10, 98/2, 80/20, Ar/CO₂ 70/30, 93/5/2), so the
  new curves sit next to them. Each point is the mean gain of 200–300 electrons (5 % statistical uncertainty or better),
  every 10 V. The gases are dry. We fit ln G with a parabola in V and read the voltage at a given gain.
- **New gases.** Ar/CO₂ 97/3, 95/5, 93/7, 90/10 and 80/20, with Garfield's built-in Penning transfer for Ar/CO₂. That
  parameterisation was fitted to measured gain curves (Şahin et al.). It gives r = 0.27 at 3 % CO₂ and 0.38 at 7 %.
- **The NSW gas needs a calibration.** Garfield has no Penning value for the ternary. The old nTof scan assumed
  r = 0.40 for all argon levels. However, the simulated voltage depends strongly on r: at 150 µm, G = 10⁴ needs 614 V
  at r = 0.1, 545 V at r = 0.2, 488 V at r = 0.3 and 442 V at r = 0.4. We therefore fix r with the one measurement we
  have. ATLAS measured equal gains at 570 V in Ar/CO₂ 93/7 and at 515 V in 93/5/2, on the NSW Micromegas (128 µm gap,
  ramp-up scans under AmBe neutrons; F. Vogel, PoS(EPS-HEP2021)757). We simulated both gases at 128 µm. The simulated
  difference is −12, 50, 103 and 146 V for r = 0.1, 0.2, 0.3 and 0.4. The measured 55 V gives **r = 0.21**, and ±10 V
  on the measurement gives r = 0.19–0.23.
- **The anchor in our chambers.** At n_TOF (July 2026) chambers A–C ran Ar/iC₄H₁₀ 95/5 with the mesh at 460–490 V
  (run_config.json of runs 14–28 and 43–51, D 10–30 V lower). We take this as the working gain. The voltage another gas needs is
  this range plus the simulated difference at equal gain.

### 14.2 Result

Figure `figures/gain_vs_V.png` shows the simulated gain against the mesh voltage (left), and the calibration of the NSW
gas (right). Figure `figures/gain_ladder.png` shows the mesh voltage each gas needs in our chambers. The table gives
the numbers (150 µm, G = 10⁴, `out/gain/gain_summary.json`).

| gas | V at G = 10⁴ (sim) | voltage per doubling of the gain | shift from 95/5 at equal gain | mesh voltage in our chambers (n_TOF gain) |
|---|---|---|---|---|
| Ar/iC₄H₁₀ 95/5 (n_TOF) | 442 V | 22 V | 0 | 460–490 V (measured) |
| **Ar/CO₂/iC₄H₁₀ 93/5/2 (NSW), r = 0.21** | **540 V** (529–551) | 26 V | **+98 to +101 V** | **~560–590 V** (550–600 with the r band) |
| 93/5/2 at the old r = 0.40 | 442 V | 23 V | 0 | 460–490 V (not supported by ATLAS) |
| Ar/CO₂ 97/3 | 594 V | 28 V | +152 V | ~620–650 V |
| Ar/CO₂ 95/5 | 597 V | 27 V | +154 V | ~620–650 V |
| **Ar/CO₂ 93/7** | **602 V** | 27 V | **+160 to +164 V** | **~625–655 V** |
| Ar/CO₂ 90/10 | 615 V | 28 V | +173 V | ~640–670 V |
| Ar/CO₂ 80/20 | 674 V | 28 V | +232 V | ~700–730 V |
| Ar/CO₂ 70/30 | 736 V | 28 V | +293 V | ~755–785 V |

What this shows:

1. **The worry is right in one sense.** At the same voltage, Ar/CO₂ 93/7 gives less gain than the NSW gas. Over the
   whole range it needs about 62 V more for the same gain (ATLAS: 55 V at 128 µm). With 26–27 V per doubling, this is a
   factor of about 5 in gain at a fixed voltage.
2. **However, the missing gain is recovered by raising the mesh voltage by about 60 V.** The NSW gas needs about
   560–590 V in our chambers and Ar/CO₂ 93/7 about 625–655 V, both at the n_TOF working gain. The chambers held 680–790 V
   in Ar/CO₂ 70/30 at n_TOF (runs 1–4, 17 hours with the mesh on), and the HV request in `plan.py` (resistive strips up
   to ~0.8 kV) covers both. Therefore Ar/CO₂ can reach the gain. What limits it is the discharge rate, not the voltage.
3. **The gain curves are not steeper without isobutane.** Ar/CO₂ needs 27–28 V per doubling of the gain, and the NSW gas
   26 V. Both are flatter than Ar/iC₄H₁₀ 95/5 (22 V). A flatter curve means the gain moves less with the HV, the
   pressure and the temperature.
4. **Less CO₂ does not help.** Ar/CO₂ 97/3 needs only 8 V less than 93/7. With less CO₂ the Penning transfer also falls,
   which almost cancels the weaker quenching. If we use Ar/CO₂, 93/7 is the right mixture. The store's 92/8 sits about
   4 V above 93/7 (interpolated).
5. **The NSW gas needs about 100 V more than 95/5, not the same voltage.** The old nTof scan (r = 0.40) put 93/5/2 at the
   95/5 voltage. With r calibrated on ATLAS, it sits about 100 V higher. The SPS runs agree roughly: det4 ran 93/5/2 at
   505–625 V with 99 % detection at 550–625 V (nTof_x17 `rerun/paper1_ops/README.md`). However, det4's gain barely
   followed its HV at the SPS, so this is not a clean check.

### 14.3 The check against our own chambers

The simulation reproduces the voltage steps our chambers needed at n_TOF, with the same chambers and four gases. The
predicted ranges below are the 95/5 working point plus the simulated shift. The measured ranges are the set values
while running.

| gas | predicted | measured at n_TOF |
|---|---|---|
| Ar/iC₄H₁₀ 90/10 | 536–566 V | 525–560 V (runs 32–162) |
| Ar/iC₄H₁₀ 80/20 | 652–682 V | 650–700 V (run 30) |
| Ar/CO₂ 70/30 | 753–783 V | 680–790 V (runs 1–4; scans from 790 V downwards) |

The gains at n_TOF were not tuned to be equal in each gas, so this check is good to about ±20–30 V. It is still the
main reason to trust the Ar/CO₂ numbers. The Ar/CO₂ Penning transfer is measured, and the 70/30 step from 95/5 agrees
with our data. The NSW gas rests on one external number (the ATLAS 55 V), and we have not run it at n_TOF.

### 14.4 What the simulation does not tell us: discharges

The gain is not the problem. The open question is the discharge rate at the working gain.

- **ATLAS changed gas because of discharges.** In 93/7 at 570 V, five sectors of an NSW layer under GIF++ irradiation
  discharged. In 93/5/2 at 520 V they did not (Vogel, Fig. 3). ATLAS lists the gas change, with edge passivation, among
  the measures against HV instabilities in the NSW (P. Iengo, MPGD in HEP, 24 Sep 2025, slide 20). Their chambers are
  m²-size under a high background rate.
- **LNL is gentler.** The gamma background is about 2 Hz/cm² per chamber (`slot1_feasibility/GAMMA_478_ESTIMATE.md`), and
  there are no neutrons below the ⁷Li(p,n) threshold. Neutron-induced recoils are the main source of large charges in a
  Micromegas, and LNL has none.
- **Our HV logs cannot count mesh discharges.** We counted vmon dips of more than 4 V on the resistive-strip channels at
  n_TOF, per gas (`hv_history/scan_mesh_dips.py`, `mesh_dips_subruns.csv`). We found none in Ar/CO₂ 70/30 (17 h, 610–790 V),
  and almost none in any gas: 0–0.03 per hour. The 1 Hz log does not see the small, fast discharges of a resistive
  Micromegas. For this reason the absence of dips is weak evidence. Discharges seen in the strip data (the spark veto of
  `rerun/paper1_ops`) would be the right measure.
- **Water lowers the gain a little in every gas.** We simulated dry gas. The shifts between gases should change much less
  than the absolute voltages.

### 14.5 What this changes

- **The bench test M5 now has its HV ranges:** 93/5/2 from about 520 to 620 V, Ar/CO₂ 93/7 from about 580 to 680 V
  (150 µm, CEA pressure), each with a gain and discharge scan. The decision between them is the discharge rate at equal
  gain, measured on cosmics and, if possible, with a source that makes large charges (an alpha or an X-ray tube).
- **The resistive-strip HV must reach about 700 V with margin** if Ar/CO₂ is kept as the backup. The current request (up
  to ~0.8 kV) is enough.
- **The proposal needs no change.** It names the gas but no mesh voltage (`proposal/latex/body_content.tex`).

### 14.6 Files

| path | what |
|---|---|
| `gain/gain_mixtures.py` | the gases, the gaps, the Penning settings, the pressure |
| `gain/aval_scan.py` | the avalanche scans (`prescan`, and `scan PLAN.json` in 50-electron chunks, resumable) |
| `gain/analyze_gain.py` | the fits, the voltage table, the NSW calibration, the n_TOF check and the two figures |
| `out/gain/gain_summary.json`, `out/gain/analyze_stdout.txt` | every curve, the voltages at G = 5·10³–4·10⁴, the calibration |
| `out/gain/frag/` | the raw avalanches (one JSON per 50 electrons) |
| `out/gain/plan_*.json`, `out/gain/prescan_*.json` | the voltage plans and the 20-electron prescans |
| `hv_history/scan_mesh_dips.py`, `mesh_dips_subruns.csv` | the mesh dips per gas at n_TOF (§14.4) |

The desktop ran it in about 2 hours on 8–14 cores (13 Dec). `gain/gen_tables.py` (Magboltz tables at 5–60 kV/cm) was
stopped unfinished, since the avalanches use the cross sections directly and do not need the tables.
