# Thin scintillator layers behind a flat target: how to build them (agent B: mechanics and light)

16 December 2026. Part of run TAU3, brief in `BRIEF.md`. Geometry for the Geant4 runs of agent A: `geometry_proposal.json`.
Every number marked **ESTIMATE** comes from a model in this folder, every number marked **GUESS** has no source, **(ask)** means
a fact we must get from a vendor or from LNL. Kinematics only, no Geant4: the lepton directions come from `toy/veto_toy.py`
(⁸Be 1.10 MeV, m = 16.8 MeV), a 2 mm Gaussian beam spot and the X17 flight (τ = 4.9 ps).

## 0. Summary

1. **Recommended concept (R1): three sheets of 250 µm EJ-212 behind a 100 µm Al backing, in vacuum.**
   - Each sheet is an octagon: a square of half-side 17 mm with its four 45° corners cut flat. A 3×3 mm SiPM is glued on each 3 mm corner facet.
   - The faces are separated by an air gap of 50 µm, with an 8 µm aluminised PET foil behind each sheet.
   - The far faces lie at z = 0.41, 0.77 and 1.13 mm from the lithium (`geometry_proposal.json`, concept `S3_250`).
2. **Fallback 1 (F1): four sheets of 100 µm** (`S4_100`). It has 43 % less material (0.36 % X0 against 0.63 % X0 for a forward lepton), but at normal incidence it is the only
   concept whose tagging efficiency drops (to 64 % if the real light is four times lower than the model).
3. **Fallback 2 (F2): three layers of 250 µm scintillating fibres** (`F3_ribbon`), read at the ends in the diagonal gaps. It has the best published light-yield evidence (Mu3e), but
   the least mature mounting for a flat stack.
4. **Three or four layers?** The light and the material do not favour a fourth layer. With 250 µm sheets the efficiency per layer is above 99.7 % in the model, so a fourth layer does not buy redundancy.
   It costs another 0.19 % X0 at normal incidence (+30 % of the stack). Whether four layers sample the decay depth better is a question for agent A's Geant4 and for `toy/stack.py`.
5. **The mechanical weak point is not the sheets but the 100 µm backing.** A clamped 100 µm Al disc heated at its centre buckles (section 4.4). It must be stretched on a ring, and a
   common error of 50 µm in all layer depths biases τ by −5.6 % (section 4.2).
6. **The backing must be Al, not Cu or Ti.** The Cu and Ti K x-rays leaving the back of a thin Cu or Ti backing would give layer 1 ~10⁷ hits per second per µA (section 5.4), and Ti cannot carry the heat (section 5.2).
7. **The biggest uncertainty is the absolute light.** The ray trace agrees with the Mu3e fibre data to 17 % (nominal) but over-predicts a published Sr-90 disc by a factor 2 to 7 (section 2.4).
   We therefore also give every efficiency for a collection 2 and 4 times lower than the model. Bench test T1 (section 6.4) removes this uncertainty in the first week.

Key numbers (all ESTIMATE; "forward lepton" means a lepton of a pair with both cos θ > 0.1; light = sum of the 4 SiPMs of a layer, PDE 0.40):

| concept | x/X0 per forward lepton (mean) | θ0 per lepton (median) | p.e. at normal incidence | p.e. at 70° | efficiency at normal incidence, ≥ 2 of 4 SiPMs with ≥ 1 p.e., model / ÷2 / ÷4 | far faces (mm) |
|---|---|---|---|---|---|---|
| S4_100 (4 × 100 µm) | 0.36 % | 3.8° | 10.3 | 32 | 99.8 / 93 / 64 % | 0.26 / 0.47 / 0.68 / 0.89 |
| S3_200 (3 × 200 µm, custom) | 0.50 % | 4.6° | 30 | 93 | 100 / 100 / 98 % | 0.36 / 0.67 / 0.98 |
| **S3_250 (3 × 250 µm, R1)** | **0.63 %** | **5.2°** | **41** | **126** | **100 / 100 / 99.7 %** | **0.41 / 0.77 / 1.13** |
| S4_200 (4 × 200 µm, custom) | 0.70 % | 5.4° | 30 | 93 | 100 / 100 / 98 % | 0.36 / 0.67 / 0.98 / 1.29 |
| S2_500 (2 × 500 µm) | 0.83 % | 6.0° | 104 | 322 | 100 % | 0.66 / 1.27 |
| S3_500 (3 × 500 µm) | 1.32 % | 7.6° | 104 | 322 | 100 % | 0.66 / 1.27 / 1.88 |

The material includes the plastic, the foils and the Al backing for the leptons that cross it. θ0 is the Highland value for the projected angle at each lepton's own momentum (`out/material.csv`).
For comparison, the Al 100 µm backing alone is crossed by only 20 % of the forward-pair leptons (the other 80 % come from decays beyond it), with mean x/X0 = 0.065 %.

## 1. What can be bought

All thicknesses below are as quoted by the vendors. We did not contact any vendor.

| item | what the source says | source |
|---|---|---|
| Eljen thin film sheets (EJ-200, -204, -212, -228, -230, -232, -240, -260, -264, -280) | 0.1 mm ± 25 % (150 × 150 mm); 0.25 mm ± 15 % (200 × 200 mm) or ± 20 % (250 × 250 mm); 0.5 mm ± 10 % / ± 15 %; 1.0 mm ± 7.5 % / ± 10 %. The table is garbled in the text of the PDF; this is my reading of its row pairing. | [Eljen catalogue 2025](https://eljentechnology.com/images/technical_library/Eljen-Catalog-2025-01-web.pdf), p. 3 |
| EJ-212 | Made "for use in thin sheets (thickness less than 5 mm)". n = 1.58, 10,000 photons/MeV, emission peak 423 nm, decay 2.4 ns, attenuation length 250 cm. | [Eljen EJ-212 page](https://eljentechnology.com/products/plastic-scintillators/ej-200-ej-204-ej-208-ej-212) |
| EJ-214 ultra-thin film | 25 ± 7.5 µm, tiles up to 100 × 100 mm, rectangular only, 9,000 photons/MeV, emission 435 nm, high WLS content, for vacuum. | Eljen catalogue 2025, p. 19 |
| EJ-296 scintillator paint | Films "as thin as 0.1 µm" cast on water; spin casting "used successfully"; 9,000 photons/MeV. | Eljen catalogue 2025, p. 20 |
| Saint-Gobain (now Luxium) | 1 mm ± 0.1 mm standard cast sheet; the 2005 brochure lists thin films down to 0.010–0.039 mm at ± 20 %, BC-400 among them. Current minimum not found. | [brochure 2005](https://vepp2k.inp.nsk.su/~inest/halometer/SGC_OganicsBrochure2005.pdf), [brochure 2014 copy](https://hallaweb.jlab.org/experiment/PVDIS/SoLID/EC/meetings/20140923/SGC%20Organics%20Brochure.pdf) |
| Scintillating fibres, 250 µm | Kuraray SCSF-78MJ round double-clad, used by Mu3e (ribbon of 3 staggered layers = 720 µm, 0.2 % X0) and LHCb; trapping efficiency 5.4 %, attenuation > 4 m, 450 nm, decay 2.8 ns. Kuraray quotes ~14,000 photons/MeV (representative value). BCF-12 (Luxium): ~8,000 photons/MeV; square fibres 0.2–3 mm have 4 % cladding. | [Mu3e SciFi, arXiv:2208.09906](https://arxiv.org/abs/2208.09906) Tables 1 and 3; [Kuraray](https://methacrylate.kuraray.com/en/products/psf/scintillating-fiber/); [Luxium fibre brochure](https://zeus.phys.uconn.edu/wiki/images/Scintillating-Optical-Fibers-Brochure.pdf) |
| Mu3e ribbon mechanics | Fibre alignment better than 10 µm; thermal expansion (65 ± 16) × 10⁻⁶ /K; spring tension 8 N to avoid sag on a 300 mm ribbon. | arXiv:2208.09906, Sec. 2.1 and Fig. 7 |
| Aluminised PET foil | Eljen sells aluminised Mylar as a light-tight wrap; a search summary of arXiv:2407.10741 / 1707.06823 gives Claryl aluminised PET in 8–36 µm. Thinner foils exist but I found no sourced thickness. I take 8 µm. | [Eljen](https://siliconpr0n.org/media/camac/CAMAC3/Alpha%20window%20material.htm); [Wrappy ≈ aluminised Mylar, arXiv:1401.5161](https://arxiv.org/abs/1401.5161) |
| SiPM | Hamamatsu S14160-3050HS: PDE 50 % at 450 nm (Vov 2.7 V, 25 °C), 3 × 3 mm, 50 µm cells, typical crosstalk 7 %. I did not find the dark-count value; **I use 0.4 MHz per 3 × 3 mm at 25 °C as an ESTIMATE.** | [Hamamatsu S14160 datasheet (FNAL copy)](https://indico.fnal.gov/category/1299/attachments/140749/187460/s14160_s14161_series_kapd1064e.pdf); [S14160/S14161 (other copy)](https://cdn.shopify.com/s/files/1/1649/5353/files/S14160_S14161.pdf) |

What this means for us:

1. **The only catalogue thicknesses are 0.1, 0.25, 0.5 mm and so on.** 200 µm is a custom thickness (ask Eljen and Luxium).
2. **The thickness tolerance is large (± 25 µm for 0.1 mm, ± 37 µm for 0.25 mm).** This is not a systematic problem if each sheet is measured to ~2 µm with a micrometer
   before mounting, since the depth is then known. It is a problem if we rely on the nominal value.
3. **We found no sourced flatness or waviness value for thin cast sheets (ask).** Our tolerance budget (section 4.2) needs ±15 µm over 30 mm.
4. **Prices: none sourced for sheets, fibres or SiPMs. All entries in section 6.3 are GUESSES, except the CAEN FERS price, which is a quote in the repo.**
5. **Thin films and fibres are also an option for a custom stack: spin-coated EJ-296 films on a thin backing would be a 10–50 µm layer.** The light of such a film (≤ 50 µm = ≤ 5 keV at normal incidence) is
   far below our needs, so we do not pursue it.

## 2. Light

### 2.1 Model (`light.py`, `light_eff.py`)

1. The sheet is a convex prism: a square of half-side 17 mm with the four corners cut flat, the cut facet being 3 mm wide, where the SiPM is glued. (`light.Sheet`.)
2. A photon is emitted isotropically at the point where the lepton crosses the sheet. We trace it as a 2D billiard in the plane, because the faces are parallel and the edges vertical, so the polar angle never changes.
   The number of face reflections is counted analytically: N = (3D path) × |cos θ| / t.
3. On a face, a photon beyond the critical angle (θ > 39.3° from the normal) reflects with probability R_tir = 0.998 (scanned 0.995–0.9995, the same baseline as `thick_plastics/optics.py`).
   A photon inside the escape cone goes into the air gap and returns from the aluminised foil with R = 0.90, or is lost if there is no foil.
4. On a SiPM facet, the photon is transmitted into the epoxy (n = 1.5) with the Fresnel probability, and is counted.
5. Bulk attenuation is 250 cm. SiPM PDE is 0.40 (50 % at 450 nm, reduced for 425 nm; ESTIMATE).
6. The deposit is a Moyal (Landau-like) distribution around the PDG most probable value, for the path t / cos θ through the sheet. At normal incidence a 250 µm sheet gets 36 keV on average, at cos θ = 0.34 it gets 112 keV.
7. Not in the model: wavelength dependence, scratches, glue layers, SiPM angular response, afterpulse, crosstalk, the loss in a bent lug (section 3.5).

### 2.2 Result: photoelectrons and tagging efficiency

Sum of the four SiPMs of one layer, base scenario (foil, grease, 3 mm SiPM), mean over the lepton positions of the forward pairs (`out/light_eff.csv`, `out/light_scenarios.csv`).
"Collection ×0.25" means that the real collection is four times lower than the model.

| thickness | collection of all 4 SiPMs | p.e. normal, ×1 / ×0.5 / ×0.25 | p.e. at 70°, ×1 / ×0.25 | ≥ 2 SiPMs with ≥ 1 p.e., normal, ×1 / ×0.5 / ×0.25 | same, forward sample (cos 0.1–0.64), ×0.25 |
|---|---|---|---|---|---|
| 100 µm | 19 % | 10.3 / 5.2 / 2.6 | 32 / 8.1 | 99.8 / 92.7 / 64.3 % | 98.5 % |
| 200 µm | 26 % | 29.9 / 14.9 / 7.5 | 93 / 23 | 100 / 99.99 / 98.4 % | 100 % |
| 250 µm | 29 % | 40.6 / 20.3 / 10.2 | 126 / 31.5 | 100 / 100 / 99.75 % | 100 % |
| 500 µm | 35 % | 104 / 52 / 26 | 322 / 80 | 100 % | 100 % |

1. **The smallest signal is a lepton at normal incidence in a 100 µm sheet.** It deposits 13.6 keV, which gives ~10 p.e. in the model and ~2.6 p.e. if the real light is four times lower.
2. **A lepton at 70° to the normal deposits three times more** (path ×2.9), so for 100 µm the efficiency for the forward sample is above 98.5 % even at ×0.25.
3. **Figure `out/fig_light.png`** shows the efficiency against threshold. The left panel is the worst case (normal incidence): with a threshold of 3 p.e. on the sum of the four SiPMs, 250 µm is 100 % efficient and 100 µm at ×0.25 is 50 %.
4. **A pair is tagged in a layer if either lepton fires.** Even for the worst row (100 µm at ×0.25, forward sample, 98.5 % per lepton), the pair inefficiency is (1.5 %)² ≈ 2 × 10⁻⁴ per layer. No layer needs a fourth neighbour for redundancy.

Sensitivity of the collection (250 µm, all 4 SiPMs, `out/light_scenarios.csv`):

| scenario | collection | relative to base |
|---|---|---|
| base: foil, grease, 3 mm facet, R_tir 0.998 | 29 % | 1.00 |
| no foil (bare air gap) | 14 % | 0.48 |
| rougher faces, R_tir 0.995 | 19 % | 0.67 |
| smoother faces, R_tir 0.9995 | 40 % | 1.39 |
| dry SiPM contact (air gap, no grease) | 17 % | 0.58 |
| 1.3 mm SiPM facet | 16 % | 0.54 |
| 6 mm SiPM facet | 42 % | 1.45 |

The mismatch between the 0.25 mm edge and the 3 mm SiPM does not cost light by itself, because every photon that reaches the facet is counted wherever it lands on the SiPM window.
It costs dark counts (the SiPM is 12 times taller than the facet) and it forces the splay of section 3.5. A bigger facet helps little (6 mm gives ×1.45), because the foils and TIR already recycle the light.

### 2.3 Fibre ribbons

A single layer of 250 µm round fibres is estimated analytically (`light.fibre_check`): core path 0.185 mm at normal incidence and 0.54 mm at 70°, trapping 5.4 % per direction, attenuation 4 m, PDE 0.45, calibrated on Mu3e (next section).
The result is **~4 p.e. per fibre end at normal incidence and ~14 p.e. at 70°** (calibrated; range 4–9 and 14–29 before the calibration, depending on whether 8,000 or 14,000 photons/MeV is true).
Two ends per fibre make the sum twice larger. This is the same order as the sheets at ×0.25, but the photons are spread over a cluster of 2–4 fibres, so the per-channel thresholds matter more.

### 2.4 Tests against published data

1. **Mu3e fibre ribbon (arXiv:2208.09906, Table 3).** A 3-layer SCSF-78 ribbon gives a most probable value of 15.5 ± 0.7 detected photons per ribbon end for 210 MeV/c pions (dE/dx 20 % above the minimum), SiPM PDE 0.45.
   Our chain (core path 0.55 mm, MPV 0.72 × mean, 8,000 photons/MeV, trapping 5.4 %, attenuation 4 m at 15 cm) predicts 18.2: **+17 %**. With Kuraray's 14,000 photons/MeV it predicts 31.9: **+106 %**.
   So the accounting of photons, trapping and PDE works to within a factor 1.2–2.1. The test does not check the edge-readout of a sheet.
2. **Sr-90 disc (arXiv:2005.02620, Table 1).** A 30 mm × 4 mm plastic disc, Tyvek wrapped, one Hamamatsu S12575-015P on the rim, gives 23–34 p.e. for Sr-90 betas. The paper says the SiPM is attached "via dry contact with special spring and/or optical glue"; we cannot tell which.
   A 3D tracer with diffuse wrapping (`tracer3d.py`, `out/light_validation_disc.csv`) predicts, for 0.6 MeV deposited and PDE 0.30: **~100 p.e. for dry contact (a factor 3–4 above) and 350–450 p.e. for greased contact (a factor 10–15 above)**.
   The deposit is unknown (0.4–0.9 MeV), the SiPM PDE is a guess, and the disc has curved edges, so the test is at best an order-of-magnitude one.
   **Conclusion: our ray trace can over-predict the light of an edge-read plastic by a factor 3 to 10. This is why all efficiencies are also given for ×0.5 and ×0.25.**
3. **A third check we could not do:** no published number for a plastic sheet thinner than 1 mm read at its edge was found (SiPM-on-tile data, e.g. [arXiv:2410.23888](https://arxiv.org/abs/2410.23888), are 3 mm tiles read on the face).
   Bench test T1 (section 6.4) closes this.

### 2.5 Dark counts, γ rates and fake hits (`env_calc.py`, `out/env_dark.csv`, `out/env_gamma.csv`)

1. **Dark counts do not matter if we read the layers only in coincidence with the trigger.** With 0.4 MHz per SiPM (25 °C, ESTIMATE), requiring ≥ 1 p.e. in two of the four SiPMs inside 10 ns gives 19 kHz per layer, which is
   a fake hit in 1 × 10⁻³ of the events for a 50 ns gate. Requiring ≥ 2 p.e. in two SiPMs (crosstalk 7 %) gives 94 Hz and 5 × 10⁻⁶ per event. Cooling the boards to 0 °C reduces the first rule to 2 × 10⁻⁵.
2. **The 478 keV γ is the real fake-hit source.** Per µA, 5 × 10⁶ γ/s (BRIEF) give 1.9 × 10⁴ interactions per second in a 200 µm layer at z = 0.25 mm (r_active 15 mm), 1.3 × 10⁴ at z = 1 mm, 4.8 × 10⁴ and 3.2 × 10⁴ for 500 µm (ESTIMATE, 478 keV attenuation 0.093 cm⁻¹).
   In a 50 ns gate this is 0.05–0.1 % per layer for 200 µm. It is a fake hit in a deeper layer than the real decay, and so it feeds the late-decay bins by ~0.1 % per layer. It must be subtracted with a sideband in the gate.
3. **Pile-up:** the fake rates above are small compared with the lepton hit rate in the layers when the pair trigger fires, because the layers are not part of the trigger.

## 3. Where the supports go

All numbers in this section come from `support_map.py`, `support_hits.py`, `support_splay.py` and `material.py` (outputs `out/support_*.csv`, `out/material.csv`).

### 3.1 Which azimuth do the arms cover?

1. **The four-arm geometry has no real 45° gaps in the MM active area.** The Micromegas active area is |along beam| < 180 mm and |transverse| < 199.7 mm on a window front face at 204 mm from the centre
   (`liquid/sim/lxplus/r12z/lnl_merge_cell.py`; MX17_Full_Geant `SimConfig.hh`: 20.40 cm). Seen from the target, each arm covers ±44.4° in azimuth, so the four arms leave only 1.2° between neighbours.
2. **`toy/veto_toy.py` uses ±35° around each arm axis** (gaps of 20° at 45°, 135°, …). I found no source for 35° in the repo. It may represent the SiPM wall and the plastics. This is the number that matters for the diagonal supports (next sections).
3. **Hence two columns everywhere below: "toy" (±35°) and "MM" (±44.4°).** The first is optimistic, the second is the bound from the Micromegas alone. **(ask)** the true trigger-leg azimuth acceptance of the SiPM walls.

### 3.2 Where the leptons cross the layer planes (`out/support_radii.csv`)

Forward pairs (both cos θ > 0.1, toy window, 140,000 pairs of 1.16 million selected). Radius that contains the stated fraction of the crossings of one plane, including the 2 mm beam spot and the flight of the X17:

| plane z (mm) | r (50 %) | r (90 %) | r (99 %) | r (99.9 %) |
|---|---|---|---|---|
| 0.4 | 2.6 | 4.7 | 6.8 | 8.3 |
| 1.0 | 3.6 | 7.1 | 10.4 | 12.6 |
| 1.8 | 5.6 | 12.0 | 17.1 | 19.7 |

Per layer of the proposed concepts (`out/support_layer_radius.csv`, MM window; far face, which has the widest crossings):

| concept | layer | z far (mm) | r 99 % | r 99.9 % | radius used |
|---|---|---|---|---|---|
| S3_250 | 1 / 2 / 3 | 0.41 / 0.77 / 1.13 | 6.8 / 8.8 / 11.5 | 8.3 / 10.7 / 13.7 | 15 mm |
| S4_200 | 1 / 2 / 3 / 4 | 0.36 / 0.67 / 0.98 / 1.29 | 6.6 / 8.1 / 10.3 / 12.8 | 8.1 / 9.9 / 12.4 / 15.1 | 16 mm |
| S4_100 | 1 / 2 / 3 / 4 | 0.26 / 0.47 / 0.68 / 0.89 | 6.3 / 7.0 / 8.1 / 9.6 | 7.7 / 8.7 / 10.0 / 11.6 | 13 mm |
| S3_500 | 1 / 2 / 3 | 0.66 / 1.27 / 1.88 | 8.0 / 12.6 / 17.9 | 9.9 / 14.9 / 20.5 | 22 mm |

1. **The minimum useful radius of a layer is the 99.9 % radius of its far face, ~8 mm for the first layer and ~14 mm for the third of R1.** The beam spot is included in these numbers and adds ~1–2 mm to the pure-kinematics radius.
2. **A pair whose lepton misses a layer looks like a decay before that layer.** The active radius must therefore be larger than the radius of the track cut that we apply in the analysis. We take 15 mm, i.e. a 1.3 mm margin on the 99.9 % radius for the pointing resolution **(ask agent A: pointing resolution of the Micromegas at the layer plane)**.
3. **The sheets need not be circular.** The octagon (square of half-side 17 mm, 3 mm facets) contains the 15 mm disc and leaves the corners for the SiPMs.

### 3.3 Fraction of leptons that touch each support (`out/support_hits.csv`, `out/support_splay.csv`)

Percentage of the leptons (cos θ > 0.02) of the sample that cross the support volume. "fwd" = leptons of forward pairs. "any" = leptons of all selected pairs (the ordinary m_ee search); this sample contains the 16 % of leptons at cos θ < 0.1,
which run nearly along the plane and cross any in-plane object. Straight tracks, no scattering.

| support | fwd, toy | fwd, MM | any, toy | any, MM |
|---|---|---|---|---|
| in-plane ring at r = 12 mm, 1 mm wide, height of the stack | 0.90 | 0.94 | 13.7 | 13.9 |
| in-plane ring at r = 16 mm, 1 mm wide, height of the stack | 0.011 | 0.011 | 9.5 | 9.6 |
| in-plane ring at r = 20 mm, 1 mm wide, height of the stack | 0.0 | 0.0 | 7.0 | 7.1 |
| ring at r = 20 mm, 1 mm wide, 3 mm tall (z −1…2) (clamp ring of the backing) | 0.42 | 0.46 | 14.4 | 14.6 |
| octagon corners beyond r = 15 mm (plastic, extension of the sheet) | 0.004 | 0.010 | 1.2 | 2.6 |
| SiPM boards on the facets: 6 mm wide, r = 21–27 mm, z −1…2 | 0.006 | 0.031 | 0.58 | 2.3 |
| brackets in the diagonal gaps: 2 mm wide, r ≥ 27 mm, z −1…2 | 0.0 | 0.0 | 0.018 | 0.47 |
| lug splay: 3 mm wide, r = 21–40 mm, z 0…7.5 | 0.66 | 5.5 | 0.69 | 5.0 |
| SiPM boards for 3 layers: 6 mm wide, r = 38–46 mm, z 0…9 | 0.047 | 3.3 | 0.058 | 3.4 |
| SiPM boards for 4 layers: 6 mm wide, r = 38–46 mm, z 0…12 | 0.078 | 4.9 | 0.077 | 4.4 |
| brackets for the splay: 2 mm wide, r = 21–46 mm, z −1…13 | 0.55 | 6.1 | 0.61 | 5.4 |
| a flat holder arm 30 mm wide along each diagonal, r ≥ 15 mm | 2.9 | 3.5 | 17 | 18 |

1. **A frame lying in the plane of the layers is harmless for forward pairs if its inner radius is ≥ 16 mm** (0.01 % of forward leptons), because forward leptons have cos θ > 0.1 and reach r = 16 mm only above z = 1.6 mm.
   Below r = 12 mm it would catch ~1 % of them. A ring is, however, crossed by 7–14 % of the leptons of all selected pairs, since those with cos θ < 0.1 run along the stack. **Those leptons cross the stack plastic in any case** (section 3.4), so the ring adds little to what the sheets already do to them.
2. **The Cu clamp ring of the backing (r ≥ 20 mm, 3 mm tall) touches 0.4 % of the forward leptons** (the lowest forward leptons at the largest radius). Keep it ≤ 1 mm tall (0.0 % for the 1.2 mm height of the stack).
3. **The diagonal gaps are free only if the toy azimuth window is right.** With ±35°, the lug splay, the SiPM boards and the brackets touch 0.05–0.7 % of the leptons. With the full MM acceptance (±44.4°), the same objects touch 3–6 % of the leptons.
4. **Light guides and SiPMs in the gaps: yes, under the toy window; a 3–6 % loss at the MM-only bound.** Keeping the SiPMs on the corner facets (r = 21–27 mm, no splay) touches only 0.03 % (fwd, MM). That is the argument for placing SiPMs on the facets and avoiding long lugs (next section).

### 3.4 Material seen by the leptons (`out/material.csv`, `out/fig_material.png`)

Radiation lengths used: PVT 42.5 cm, Al 8.9 cm, Cu 1.44 cm, Ti 3.56 cm, Mylar 28.7 cm (the Al coat of 40 nm is negligible). The foils are 8 µm.
Leptons of forward pairs (cos θ > 0.1) see on average (x/X0, plastic + foils + backing; only the fraction of leptons whose decay is upstream of a layer crosses it):

| concept | plastic | foils | backing | total (mean) | fraction above 1 % X0 | θ0 median | θ0 90 % |
|---|---|---|---|---|---|---|---|
| S4_100 | 0.26 % | 0.035 % | 0.065 % | 0.36 % | 6 % | 3.8° | 6.8° |
| S3_200 | 0.41 % | 0.028 % | 0.065 % | 0.50 % | 12 % | 4.6° | 8.0° |
| **S3_250** | 0.54 % | 0.029 % | 0.065 % | **0.63 %** | 19 % | **5.2°** | 8.9° |
| S4_200 | 0.59 % | 0.039 % | 0.065 % | 0.70 % | 23 % | 5.4° | 9.3° |
| S2_500 | 0.74 % | 0.021 % | 0.065 % | 0.83 % | 31 % | 6.0° | 10.2° |
| S3_500 | 1.23 % | 0.032 % | 0.065 % | 1.32 % | 56 % | 7.6° | 12.8° |
| S4_200 with Cu 35 µm backing (not recommended, x-rays) | 0.56 % | 0.037 % | 0.069 % | 0.67 % | 21 % | 5.2° | 9.1° |

1. **The material is dominated by the plastic, and the foils add 5–10 % of it.** A fibre layer of round 250 µm fibres has a fill factor of π/4, so its plastic is ~20 % lower than the S3_250 row (~0.5 % X0 in total).
2. **For comparison, the baseline Al 300 µm + Cu 12 µm wall of R12 gives a σ68 of 10.5° (CU_LINER.md §0).** The projected Highland angle of one lepton in R1 is ~5°, which is in quadrature ~7° for the pair. This is an addition to the backing, not instead of it (the Geant4 run of agent A decides).
3. **A fourth 200 µm layer adds 0.19 % X0 at normal incidence** (0.7 % against 0.5 % in the forward mean, ×1.4). A 100 µm layer adds 0.09 %.
4. **The all-pairs sample is affected more:** the leptons at cos θ < 0.1 cross tens of mm of plastic at r < 15 mm, and the leptons with cos θ < 0.03 see > 3 % X0 (9.5 % of the all-pairs leptons for S3_250 are above 3 % X0). These are ~16 % of the forward-hemisphere leptons of the ordinary search; the Al backing alone already
   gives them 2 % X0 at cos θ = 0.05. A thinner stack improves this tail proportionally.

### 3.5 Shape of the layer and where the SiPMs go

1. **Shape: an octagon (square with the four 45° corners cut), not a disc and not a cross.** A disc has no flat facet for a SiPM and gives whispering-gallery photons that never reach it.
   ATOMKI's cross shape is not needed here, because our light source is a spot of 2 mm at the centre and the sheet is read at four corners.
2. **A 3 mm SiPM is 12 times taller than the facet, and the layer pitch is only 0.36 mm.** Three SiPMs on the same diagonal would therefore overlap. **The lug of each layer must be bent out of the plane in the diagonal gap, so that the SiPMs sit 3.5 mm apart** (a bend radius of ~90 mm over 25 mm gives 3.5 mm;
   this is 360 times the sheet thickness, so a bend loss is small, but it is not simulated).
3. **The alternative is a SiPM on the facet, and each layer using its own diagonal** (layer 1 on 45° and 225°, layer 2 on 135° and 315°, layer 3 on both again, staggered in r by 6 mm). This keeps all the light guides out of the plane but gives only two SiPMs per layer and no splay.
   It is the baseline if the splay turns out to be a problem (3–6 % of the leptons at the MM-only bound).
4. **Lug length:** we propose lugs of 0.5–6 mm at most beyond the facet radius (21.1 mm), so that the boards sit at r = 21–27 mm (0.03 % of the forward leptons even at the MM-only bound) for the two-diagonal scheme, or at r = 38–46 mm for the splay scheme.
5. **Light tightness and isolation between layers** are done by the foil (8 µm, 0.03 % X0 each). The SiPMs of the three layers see only their own sheet if their windows do not overlap in z (the splay), or in r (the staggered scheme).

## 4. Mechanics

### 4.1 Gaps and how to hold the layers

1. **Gap between the faces of neighbouring sheets: 108 µm (50 µm of air + 8 µm foil + 50 µm of air).** The gap does two things: it keeps the total-reflection condition (we need > 5 wavelengths = 2 µm of air everywhere, otherwise the TIR light leaks out), and it keeps the foil from touching the sheet.
   A smaller gap (25 µm) is possible if the sheet is flat to ± 10 µm; this is optimistic. The gap between the backing and layer 1 is 50 µm (the Al backing is itself the mirror).
2. **The pitch of R1 is 0.358 mm and the stack is 1.13 mm deep.** The gaps add dead depth in which no layer sees the decay: 3 × 0.108 mm of the 1.13 mm. This is a part of the stack that agent A can set; a smaller gap is better but only down to what the flatness allows.
3. **Holding:** each sheet is glued to its SiPM windows (4 corner facets, optical cement) and rests on three Kapton shims 50 µm thick at its corners, outside the active area. One corner is fixed and the others are sliding (spring), so that the sheet can expand freely (section 4.3).
   The foils are clamped at the four brackets and lie flat by their own tension (8 µm PET, 1–2 N/m). I would not stretch them with a ring in the lepton view.
4. **Why not spacers in the plane of the layers:** a spacer at r < 16 mm touches ~1 % of the forward leptons and would put a dead region in front of the hits.

### 4.2 Flatness, position tolerance, and what it means for τ (`env_calc.py`, `out/env_tau_sens.csv`, `out/fig_tolerance_heat.png`)

The fraction of forward pairs that decay beyond depth z is a steeply falling function, so an error in z is an error in the fitted τ.
We simulate the layer-depth fractions at the four far faces of S4_200, shift all depths by a common offset, and fit τ to the unshifted model (ESTIMATE, no background, equal weights):

| common offset of all depths | bias of the fitted τ at 2 / 4.9 / 10 ps |
|---|---|
| 20 µm | −2.1 / −2.4 / −2.3 % |
| 50 µm | −5.5 / −5.6 / −5.4 % |
| 100 µm | −11 / −10 / −10 % |

1. **The bias is 1.1 % of τ per 10 µm of common offset, nearly independent of τ.** The statistical error of τ is 10–20 % in 15 days (BRIEF §3). To keep the mechanical systematic below one third of it, the common offset must be known to ±30 µm and preferably ±15 µm.
2. **What this requires:** the thickness of each sheet measured to ~2 µm (the catalogue tolerance is ± 37 µm); the foil and gap known to ± 10 µm; the backing flat to ± 15 µm; the position of the lithium surface relative to the backing known to a few µm (11 µm film, measured by the deposition).
3. **A random error of each layer (not common)** averages out over the layers, but at 4 layers each 30 µm adds ~15 µm to the fit. The effect on the fit of a single layer is smaller.
4. **Self-weight sag is irrelevant** in the vertical orientation (the beam is horizontal, the sheets stand), and for the horizontal case a 250 µm sheet clamped at its edge sags 0.7 µm (100 µm: 4.5 µm; point-supported at 4 corners up to ~10 times more). ESTIMATE, E = 3 GPa, ρ = 1.03 g/cm³.

### 4.3 Thermal expansion and buckling

1. **The sheets must be free to expand.** Polystyrene expands 7 × 10⁻⁵ /K (GUESS from the typical value, not found in the PVT datasheet): 48 µm over the 34 mm span for a rise of 20 K. A sheet clamped at all four corners buckles at a strain of
   ~2.6 × 10⁻⁴ (ε_cr = 3.7 (t/L)² for t = 0.25 mm, L = 30 mm), i.e. at ~4 K. So one corner is fixed and three slide.
2. **The Mu3e ribbons use 8 N spring tension** for the same reason (their expansion 65 × 10⁻⁶ /K, 1 mm over 50 °C, arXiv:2208.09906). We use the opposite concept: free sheets, since a 250 µm sheet is stiff in the plane.
3. **The depth change from expansion of the thickness is negligible** (250 µm × 7 × 10⁻⁵ × 20 K = 0.35 µm).

### 4.4 The backing as the first reference surface

1. **Yes, the backing can be the first reference surface, but only if it is flat when hot.** A 100 µm Al disc of 20 mm radius clamped at the rim, heated by 21 K at the centre (1 µA, section 5.2), is in a compressive state ~17 MPa
   (α E ΔT / 2) against a buckling stress of ~2.4 MPa (σ_cr ≈ 1.22 E (t/a)² / (1 − ν²), ESTIMATE). **It would buckle, with a deflection of the order of 0.1 mm.**
2. **Remedy: pre-stretch the foil on the ring** to ≥ 40 MPa (a drum, like an X-ray window), by gluing the foil to a ring that is heated or by clamping it between two rings and stretching it by ~0.06 %. Then the thermal compression only reduces the tension.
   Such a drum is also the usual way to hold the thin Mylar foils.
3. **Then the layers are referenced from the rear face of the Cu ring that carries the backing** by three shims; the first gap (backing to layer 1, 50 µm) is set by these shims and the 100 µm backing thickness. The Li is evaporated on the front face before the stack is mounted.
4. **Monitoring in situ:** a laser or a capacitive sensor on the bracket measuring the gap between the backing and layer 1 would be useful (T3). A thicker backing (Al 300 µm as in the R12 design) is flat without tension but costs ×3 in scattering of the leptons that cross it (0.34 % X0 per normal crossing, against 0.11 % for 100 µm).

### 4.5 Assembly order, replacement

1. Measure the thickness of every sheet (micrometer, ± 2 µm) and its flatness; clean and mount the sheets and the foils into a **cartridge** (three sheets, 4 corner brackets with SiPM boards, shims).
2. Test the cartridge on the bench with Sr-90 and cosmics (T1–T4).
3. Mount the pre-tensioned Al backing on its Cu ring and evaporate the Li on the front face (target group).
4. In the glove box or argon bag, slide the cartridge on the rear face of the ring and tighten it (three screws). Pump down slowly (the sheets outgas water; section 5.3).
5. **Replacement:** the cartridge comes off the rear of the ring without touching the Li, if the downstream end cap is a removable flange. A sheet is replaceable on the bench; a damaged Li target is replaced with the cartridge staying where it is only if the ring is split. This needs the LNL chamber drawings **(ask)**.

### 4.6 Optional movable stage for a systematic check

1. A vacuum linear stage (piezo or flexure, ~1 mm travel, µm resolution; GUESS: a few k€) moving the whole cartridge along z by ±0.2 mm relative to the backing ring changes every layer depth by a known amount.
2. The fit must follow: a 100 µm shift moves the fitted τ by −10 % in our toy (previous table). This is a direct test of the whole analysis chain, and it also shifts the first gap from 50 to 150 µm, so the stage must stop before the foil touches the backing.
3. The 100 µm backing and the stage run in vacuum with the SiPM cables on a flexible loop. The extra material is only upstream or in the diagonal gaps. We recommend to **design the cartridge with the option and to decide on the stage after the first beam test**.

### 4.7 Light tightness and optical isolation

1. **The foils are opaque (40 nm of Al on 8 µm PET) and isolate the layers optically.** Each foil costs 0.03 % X0 (normal crossing). The photons that leave a sheet through its faces would otherwise cross the neighbouring sheets and reach their SiPMs: without the foil the signal of a lepton in layer 1 appears in layer 2 at the level of the escape-cone fraction (~23 % of the photons).
2. **The foil is also a mirror: it doubles the light** (collection ×2.1 with the foil, section 2.2). It is therefore both isolation and gain.
3. **Pinholes and the foil edge:** the foil covers the sheet except the facets. The SiPM windows are glued, so ambient light enters only through the vacuum chamber, which is opaque (CFRP 0.4 mm and an Al end cap).

## 5. Environment

### 5.1 Vacuum side or air side

1. **The stack must be in vacuum, with the backing being only the target backing.** If the backing were the vacuum window, a flat Ø20 Al disc at 1 bar would need ~0.6 mm to bow less than 10 µm
   (p a⁴ / (64 D) with D = E t³ / (12 (1 − ν²)), ESTIMATE), i.e. 0.7 % X0 at normal incidence; a 100 µm disc would bulge by 0.3 mm and no longer be flat. The 45° tilted window of TARGET_OPTIONS.md §18 has the same problem for another reason.
2. **In vacuum:** the SiPMs and the feedthroughs must be vacuum-compatible (a flange with 12 micro-coax lines and the bias, placed upstream along the beam pipe).
   SiPM boards dissipate only a few mW and are held by the Cu ring, so they stay close to the ring temperature; we would run them at ≤ 20 °C.
3. **Outgassing of the plastic is the main risk for the lithium** (section 5.3).

### 5.2 Heat path (`env_calc.py`, `out/env_heat.csv`, right panel of `out/fig_tolerance_heat.png`)

The beam power in the backing is ~0.98 W per µA (1.10 MeV minus ~0.12 MeV left in 11 µm of Li; ESTIMATE). With a Gaussian spot σ = 2 mm and the backing clamped at r = 20 mm,
the temperature rise at the centre of the spot is:

| backing | 0.5 µA | 1 µA | 2 µA | 4 µA |
|---|---|---|---|---|
| Al 6061, 100 µm (k = 167 W/m/K) | 10 K | **21 K** | 42 K | 84 K |
| Al 1050, 100 µm (k = 230) | 8 K | 15 K | 30 K | 61 K |
| Cu 35 µm (k = 390) | 13 K | 26 K | 51 K | 103 K |
| Ti 65 µm (k = 22) | 120 K | 250 K | 490 K | 980 K |

1. **Ti cannot be used as a thin backing at 1 µA** (250 K), because titanium conducts heat 8 times worse than aluminium. This also holds for a thicker Ti at the same X0.
2. **Al and Cu are both fine at 1 µA** (20–26 K). At 2–4 µA the spot goes above the ~60 K that PVT can take (softening ~ 70 °C **(ask Eljen)**), so the current is limited to ~2 µA with an Al backing unless the spot is wider.
3. **The scintillator is heated only by radiation.** With bare Al facing plastic (ε_eff ≈ 0.1) the radiative coupling is 0.8 W/m²/K, and layer 1 stays about half-way between the ambient and the backing:
   ~10 K above ambient at 1 µA at the centre of the spot (ESTIMATE). Conduction through the 50 µm gap is not available in vacuum.
4. **SiPM dark counts are not affected by the hot spot**, since the SiPMs are 20 mm from the spot and are cooled by the ring.

### 5.3 Outgassing and lithium contamination

1. Lithium is a getter. From TARGET_OPTIONS.md §6, 10⁻⁷ mbar of water turns ~1.4 µm of Li per day into LiOH (ESTIMATE of that report); 11 µm is gone in 8 days.
2. **PVT, PET and the SiPM boards outgas water.** For a typical polymer rate of 10⁻⁷ mbar l/s/cm² after a day of pumping (GUESS; not found for PVT) and ~70 cm² of sheet and foil, the partial pressure at 100 l/s is ~10⁻⁷ mbar of water.
   Thin sheets (0.25 mm) desorb in hours to days (diffusion time ~t²/D ≈ 10 h for D = 10⁻⁸ cm²/s, GUESS), so a **pre-pumping of the cartridge for several days at ≤ 40 °C (PVT must not be baked) is mandatory**, and the cold trap upstream (TARGET_OPTIONS §6) is needed.
3. **Optical grease outgasses; use a vacuum-rated optical cement or silicone (e.g. a two-component epoxy such as Eljen EJ-500; vacuum rating to check (ask)).**
4. **The Li is on the beam side of the backing and the stack is behind it.** The vapours have to go around the 100 µm backing through the ring. A thin ring with holes shields the Li film poorly; a solid backing with a tight clamp and the pumping port on the downstream side keeps the Li side cleaner. This is a design point for the chamber **(ask LNL)**.

### 5.4 Residual particles, γ and x-rays, damage

1. **α and protons:** 2.6 × 10⁶ α/s per µA (7.6–10.8 MeV) and the 1.10 MeV protons stop in 100 µm Al (BRIEF §4; estimate there). Nothing reaches the stack as long as the backing is intact. A pinhole in the backing would put 8 MeV α directly into layer 1 (a hit, then damage): **a leak test of the backing is part of T7.**
2. **Backing choice from the stack side: Al, clearly.** The reason is the K x-rays, not the scattering.
   - Al has the lowest X0 per stopping power (100 µm Al = 0.11 % X0, 35 µm Cu = 0.24 %, ~65 µm Ti = 0.18 %), the best heat spread among those of similar stopping power (Ti fails, section 5.2), and its K x-ray (1.5 keV) is absorbed completely in the backing.
   - **Cu and Ti make a forward x-ray flux that would make layer 1 fire continuously (ESTIMATE, mass attenuation coefficients from memory of NIST XCOM, not re-checked).** Cu: 2.15 × 10⁻⁴ K x-rays of 8.0 keV per proton (CU_LINER.md §6) = 1.3 × 10⁹ /s per µA.
     The protons stop at ~7 µm depth, so the x-rays cross ~28 µm of Cu (μ ≈ 460 cm⁻¹ just below the K edge), and ~13 % of those emitted into the forward hemisphere leave: ~8 × 10⁷ /s per µA. A 250 µm sheet absorbs ~20 % of them: **~2 × 10⁷ hits per second per µA in layer 1, each of 8 keV (≈ 5 p.e. in our model).**
     That is ~1 hit per 50 ns gate: layer 1 is useless. Ti: 1.7 × 10⁻³ K x-rays of 4.5 keV per proton (Geant4, CU_LINER §6), 65 µm of Ti transmits ~1–2 % of them: ~8 × 10⁷ /s per µA leave, ~40 % are absorbed in layer 1: again ~3 × 10⁷ /s.
   - **Therefore the `S4_200_Cu` concept in `geometry_proposal.json` is not recommended** (the Cu backing is kept only for Geant4 scattering comparisons). A Cu liner is acceptable only on the beam side of a thick Al wall, as in CU_LINER.md (each 0.1 mm of Al divides the 8 keV flux by ~3.7, so 0.3 mm gives a factor 50, still ~10⁶ /s per µA).
     **(ask agent A to include the Cu x-ray library in L-runs if a Cu liner is kept.)**
   - The α-stopping depth is ~27 mg/cm² for all three (100 µm Al, 35 µm Cu, ~65 µm Ti, ESTIMATE).
3. **478 keV γ:** 1.3–1.9 × 10⁴ interactions per second in each 200 µm layer per µA (section 2.5).
4. **Radiation damage:** the dose in the first layer over 30 days at 1 µA is of order 3 mGy (ESTIMATE, 50 keV per interaction, 478 keV γ only), against ~10 kGy at which PVT starts to yellow. SiPM damage from the 17.6 MeV γ and the neutron-free flux is also negligible for 30 days; the SiPM dark rate grows by < 1 % **(ask: no neutron source here)**.
5. **Contamination of the lithium:** see section 5.3. The plastic is not in the line of sight of the Li front surface.

## 6. Readout

### 6.1 Channels and sensors

1. **Channel count: 12 SiPMs for 3 layers (4 per layer), 16 for 4 layers, or 6 for the two-diagonal scheme.** 
2. **SiPM: 3 × 3 mm, 50 µm cells (Hamamatsu S14160-3050HS class; PDE 50 % at 450 nm).** The smaller 1.3 mm device halves the collection (section 2.2) but also the dark counts by 5; it is the choice if the splay is too wide.
3. **Layer logic:** a layer has a hit if at least two of its SiPMs exceed 1 p.e. in the 20 ns gate around the pair trigger (efficiency 99.8–100 %, fake 10⁻³ per event at 25 °C, 2 × 10⁻⁵ at 0 °C), or 2 p.e. in two SiPMs (fake 5 × 10⁻⁶).

### 6.2 How it joins the DAQ (`x17_facility_search/daq_trigger/PLAN.md`, `SIPM_READOUT.md`)

1. **The layers do not make the trigger.** They are read out together with the pair trigger: 12–16 channels on one CAEN FERS A5202 board (Citiroc, 64 ch, charge + time per channel, self-trigger out), as for the wall SiPMs of the plan.
2. **The DT5215 concentrator is already in the plan** (€8,990), and the FERS time stamps are synchronised with the trigger word. The layers add one FERS board (€5,810) and the signal cables (micro-coax).
3. **No digitiser waveform is needed:** the charge per channel and the time stamp (a few ns) give the p.e. count and the coincidence.
4. **Not simulated:** the Citiroc input range for the 70° lepton in 500 µm (100–300 p.e. per layer, 30–100 per SiPM) is fine for the 100–250 µm sheets but saturates the Citiroc low-gain path for 500 µm sheets. **(ask CAEN)**

### 6.3 Rough cost for R1 (3 layers, 12 SiPMs)

| item | quantity | unit price | total | source |
|---|---|---|---|---|
| EJ-212 thin film, 0.25 mm, 200 × 200 mm, cut to 3 + spares | 2 sheets | 150–300 € | 300–600 € | **GUESS** |
| aluminised PET foil, 8 µm | 1 roll | 50–100 € | 50–100 € | **GUESS** |
| SiPM 3 × 3 mm, 50 µm | 20 (12 + spares) | 20–40 € | 400–800 € | **GUESS** |
| SiPM boards, brackets, micro-coax, feedthrough flange | 1 set | | 2–4 k€ | **GUESS** |
| Al 100 µm foil, Cu ring, drum fixture | 1 | | 0.5–1 k€ | **GUESS** |
| optical cement, Kapton shims, micrometer, laser distance sensor | 1 | | 1–3 k€ | **GUESS** |
| CAEN FERS A5202, 64 ch | 1 | €5,810 | €5,810 | CAEN offer 26OFC.01101 (repo, `budget/items.py`) |
| vacuum linear stage (optional) | 1 | 3–8 k€ | 3–8 k€ | **GUESS** |
| **total without the stage** | | | **~10–17 k€** | |

The cost is dominated by the electronics board, which is already in the DAQ budget if the SiPM walls go per channel.

### 6.4 Bench tests, in order

1. **T1: one sheet, 4 SiPMs, foil, Sr-90 and cosmics (week 1).** Measure the p.e. per SiPM for 100 and 250 µm sheets, greased and dry, and compare with section 2.2. This fixes the "collection ×" factor. The source must be a coincidence with a thin scintillator behind the sheet (the electrons above ~1 MeV are close to minimum ionising).
2. **T2: coupling and facet options:** grease against optical cement against dry; 1.3 mm against 3 mm SiPM; bent lug against straight lug (splay loss).
3. **T3: flatness and gaps:** micrometer and laser scans of each sheet; stack in a vacuum chamber with a heater on the backing; laser distance sensor on the backing bow against heater power (0–2 W). Pass: bow ≤ 15 µm at 1 W with the pre-stretched drum.
4. **T4: crosstalk between layers:** Sr-90 on layer 1, count the signals in layer 2 and 3 (< 1 % wanted), and the light tightness against a lamp.
5. **T5: dark counts and FERS readout in vacuum, at 0, 10 and 20 °C**, with the gate logic of section 6.1.
6. **T6: outgassing:** the cartridge in a vacuum chamber with a residual gas analyser; pump for days at ≤ 40 °C; record the water partial pressure against time.
7. **T7: a leak and α test of the backing** (a pinhole test with an α source under vacuum).
8. **T8: cosmics through the full stack** with a trigger above and below: efficiency of each layer by tag and probe, the number of hits per muon, and a tilted setup at 70° to the normal.

## 7. Recommendation, fallback, and open points

1. **R1: three sheets of 250 µm EJ-212 (a catalogue thickness), octagons of half-side 17 mm, 3 mm SiPM on each of four corners, foil 8 µm with 50 µm air gaps, Al 100 µm pre-stretched backing, in vacuum.**
   Far faces 0.41, 0.77 and 1.13 mm, pitch 0.358 mm, 0.63 % X0 for a forward lepton, 41 p.e. at normal incidence in the model (10 p.e. if the real collection is 4 times lower), cost ~10–17 k€ (GUESS).
2. **F1: four sheets of 100 µm (S4_100)** if the Geant4 run of agent A shows that the scattering in 0.63 % X0 costs too much. It has 0.36 % X0, but needs a thickness tolerance of ± 25 % (catalogue), and bench test T1 must give ≥ 50 % of the modelled light. For the 100 µm sheet at normal incidence the margin is only a factor 2 to 4.
3. **F2: fibre layers (F3_ribbon)** if T1 shows that the sheets collect less than a quarter of the modelled light. Fibres have better published evidence and lower plastic mass, but the ribbons must run out through the diagonal gaps in 30 mm wide strips (3.5 % of forward leptons at the MM-only bound).
4. **Open points (ask):** the true trigger-leg azimuth acceptance of the arms (section 3.1); the flatness and thickness of thin cast sheets from Eljen and Luxium; PVT softening temperature; vacuum rating of the optical cement; the LNL chamber and end cap;
   the pointing resolution of the Micromegas at the layer plane (for the active radius); the Citiroc input range.
5. **Not done:** a lug-bend ray trace; layer-to-layer crosstalk; a full-stack Geant4 for the scattering of the leptons (agent A); the SiPM dark count of the chosen device; an in situ gap monitor design.

## 8. Files

| file | content |
|---|---|
| `geometry_proposal.json`, `make_geometry_proposal.py` | stacks for Geant4 (concepts S4_200, S3_250, S3_200, S4_100, S3_500, S2_500, S4_200_Cu, F3_ribbon), all provisional |
| `support_map.py`, `support_hits.py`, `support_splay.py`, `material.py` | where the leptons cross, support fractions, material (`out/support_*.csv`, `out/material.csv`) |
| `light.py`, `light_eff.py`, `tracer3d.py` | light model, efficiency, 3D check (`out/light_*.csv`) |
| `env_calc.py` | heat, γ, dark counts, τ sensitivity (`out/env_*.csv`) |
| `figs.py` | the figures |
| `out/fig_cross_section.png`, `out/fig_front_view.png`, `out/fig_material.png`, `out/fig_light.png`, `out/fig_tolerance_heat.png` | figures |
