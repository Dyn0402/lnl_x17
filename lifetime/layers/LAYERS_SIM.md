# Thin scintillator layers behind a flat target: the Geant4 result (run TAU3)

17 December 2026. The idea and the questions are in `BRIEF.md`, the mechanics and the light in `MECHANICS.md`.
Numbers marked **ESTIMATE** are not simulated.

## 0. Summary

1. **The layers measure the lifetime.** If τ = 4.9 ps and the X17 rate is the ATOMKI rate, 15 live days at 1 µA give an
   uncertainty on τ of about 0.9 to 1.0 ps with the target holder as we simulated it.
2. **The copper clamp ring of the target is the main background.** Photons convert in the ring and give pairs that never cross
   the layers. The ring makes about 70 of the 77 background pairs per day in the interval "no layer hit". With an aluminium ring the
   uncertainty on τ would be about 0.6 to 0.8 ps (**ESTIMATE**, scaled with the radiation length).
3. **Three layers are enough.** With two layers, the loss of the second layer makes the uncertainty 1.4 to 4 times larger (100 to 250 µm).
   With three layers, the loss of any one layer costs at most a factor of about 1.5. A fourth layer does not improve the result
   beyond the uncertainty of the simulation.
4. **Thin is better than thick.** Layers of 500 µm are clearly worse. Between 100 and 250 µm the difference is small (0.6 ps
   against 0.8 ps with the aluminium ring), and it is in favour of a thin first layer.
5. **The stack costs the ordinary X17 search 17 % to 40 % more beam days** for layers of 100 to 250 µm.

## 1. What was simulated

The target is 11 µm of Li on a flat backing of 100 µm Al. A Cu clamp ring (1 mm thick, r = 20 to 26 mm) holds the backing.
The layers are PVT discs with an 8 µm aluminised PET foil behind each one. The end cap is 0.4 mm of Al at 30 mm. The four arms
are those of run R12n with the 5 cm PVT plate (`pvt5n`). Five stacks were simulated (4 × 100, 4 × 200, 4 × 500, 3 × 250 and
100/100/250/250 µm), and also the same target without layers. The stacks with fewer layers come from the same events, without
the deeper layers.

Each geometry has X17 samples at τ = 0, 2, 4.9 and 10 ps, the prompt pairs (IPC), and two samples of ⁸Be photons that convert in
the material (EPC). The first photon sample is a plain simulation. In the second one the conversions in the target region are
made more frequent and carry a weight. All 7,020 jobs ended well. One of them was removed at its 2 h limit after its
output was already complete on EOS.

## 2. How the lifetime is measured

We select pairs in the X17 window (E_sum 9 to 16 MeV, θ 125° to 160°, |y| < 0.6) whose two leptons go forward (cos θ > 0.17 to
the beam). A pair from the target crosses every layer. An X17 that flies through layer 1 before it decays leaves no hit in layer
1. The first layer with a hit therefore gives the interval in which the X17 decayed. The uncertainty on τ comes from the counts in
the intervals. The X17 rate is free, and the background is measured in a sideband of the same size. A layer has a hit when at least
two of its four SiPMs see a photoelectron, with the light taken four times lower than the model of `MECHANICS.md`.

*Table 1. Forward pairs per live day for 3 × 250 µm (1 µA, R(ATOMKI)).*

| first layer with a hit | X17, 2 ps | X17, 4.9 ps | X17, 10 ps | background, Cu ring | background, Al ring (ESTIMATE) |
|---|---|---|---|---|---|
| layer 1 | 48.8 | 37.1 | 25.5 | 1,908 | 1,908 |
| layer 2 | 4.9 | 11.5 | 11.5 | 4.4 | 4.4 |
| layer 3 | 0.9 | 5.1 | 7.2 | 1.1 | 1.1 |
| no layer | 0.2 | 4.6 | 14.8 | 77.3 | 18.9 |

Table 1 and Figure 1 (`out/fig_sim_intervals.png`) show three things. First, layer 1 contains almost all the prompt pairs, so
it carries little information. Second, the intervals of layers 2 and 3 have more X17 than background. Third, the interval
without a hit is dominated by the clamp ring. The cosmic muons give 4.9 pairs per day there. Prompt pairs almost never
miss a layer of 200 or 250 µm (no miss in about 29,000 simulated IPC pairs of each stack).

![Figure 1](out/fig_sim_intervals.png)

## 3. How many layers, and how thick?

*Table 2. Uncertainty on τ (ps) for τ = 4.9 ps and 15 live days. In brackets: the 68 % range from the background statistics of
the simulation. "Worst dead layer" is the uncertainty when the most important layer does not work.*

| stack | Cu ring | Al ring (ESTIMATE) | worst dead layer, Cu / Al ring |
|---|---|---|---|
| 2 × 100 µm | 0.89 (0.80–0.99) | 0.60 (0.57–0.63) | 2.60 / 2.56 |
| 3 × 100 µm | 0.89 (0.80–0.96) | 0.58 (0.54–0.62) | 1.20 / 0.80 |
| 4 × 100 µm | 0.89 (0.82–0.94) | 0.66 (0.62–0.69) | 1.23 / 0.86 |
| 2 × 200 µm | 1.11 (0.97–1.22) | 0.71 (0.67–0.76) | 1.88 / 1.82 |
| 3 × 200 µm | 1.04 (0.94–1.10) | 0.74 (0.68–0.77) | 1.39 / 0.94 |
| 4 × 200 µm | 0.85 (0.77–0.90) | 0.75 (0.69–0.79) | 1.14 / 0.98 |
| 2 × 250 µm | 1.22 (1.08–1.33) | 0.75 (0.69–0.80) | 1.71 / 1.64 |
| **3 × 250 µm** | 0.98 (0.90–1.02) | 0.77 (0.72–0.81) | 1.50 / 0.97 |
| 100/100/250 µm | 0.92 (0.83–0.97) | 0.64 (0.59–0.68) | 1.29 / 0.81 |
| 100/100/250/250 µm | 0.86 (0.75–0.93) | 0.69 (0.62–0.73) | 1.22 / 0.89 |
| 2 × 500 µm | 1.53 (1.45–1.58) | 1.18 (1.11–1.23) | 1.96 / 1.31 |
| 4 × 500 µm | 1.01 (0.74–1.07) | 1.00 (0.73–1.06) | 1.22 / 1.14 |

![Figure 2](out/fig_sim_sigma.png)

Figure 2 shows the same numbers. Figure 3 (`out/fig_sim_dead.png`) shows the effect of one dead layer.

**The number of layers.** With every layer working, two, three and four layers give similar results. The reason for a third
layer is redundancy. With two layers of 100 µm, the loss of the second one raises the uncertainty from 0.6 to 2.6 ps (Al ring),
because only one layer is left. With three layers, two remain, and the lifetime is still measured. A fourth layer adds material
in which photons convert. Its largest gain is for 200 µm with the Cu ring (1.04 to 0.85 ps), and it disappears with the Al ring.

**The thickness.** A thin first layer lets more X17 decay behind it. However, a 100 µm layer gives little light. If the threshold
had to be 75 keV or higher, the uncertainty of the 100 µm stacks would rise to 1.6 ps or more with the Cu ring, while the 250 µm
stack would not change. For this reason 3 × 250 µm stays the safe choice of `MECHANICS.md`. The stack 100/100/250 µm is the
better one if a bench test shows enough light from a 100 µm sheet.

**Other lifetimes.** For 3 × 250 µm the uncertainty in 15 live days is 0.33 ps at τ = 2 ps and 1.7 ps at τ = 10 ps (Cu ring).

**Inefficient layers.** An efficiency of 99 % per layer instead of 100 % raises the uncertainty by about 10 % for 3 × 250 µm.

## 4. Do we see that the X17 flies at all?

This question is easier than the value of τ. We count the pairs without a hit in layer 1 and subtract a sideband of the same size.
If τ = 4.9 ps, 3 × 250 µm gives 21 X17 per day on 83 background pairs, and 3σ takes about 4 live days (1.4 with the Al ring,
**ESTIMATE**). With a 100 µm first layer it takes about 2 live days. If τ = 2 ps, 3 × 250 µm needs about 43 live days by simple
counting, but about 5 days when the intervals are used separately.

## 5. What the stack costs the ordinary X17 search

*Table 3. Live days to 3σ for the ordinary search (all pairs, the fit of `liquid/CELL_DESIGN.md` §11, Cu ring).*

| stack | τ = 4.9 ps | change | prompt |
|---|---|---|---|
| no layers | 0.50 | | 0.54 |
| 4 × 100 µm | 0.59 | +17 % | 0.63 |
| 3 × 250 µm | 0.68 | +35 % | 0.69 |
| 100/100/250/250 µm | 0.68 | +35 % | 0.69 |
| 4 × 200 µm | 0.71 | +40 % | 0.71 |
| 4 × 500 µm | 0.96 | +90 % | 0.90 |

The two random halves of the simulation agree within about 6 %. The stack can stay in place during the search.

These days are much shorter than the 22.5 days of the built Cu hemisphere with the same calorimeter (R12n, prompt, 20 µm of
Li). The flat Al target scatters the leptons much less: the opening angle of the selected X17 is measured to 4.6° (68 % half-width),
while the R12 cells with the hemisphere have 18.6° for a prompt decay. The direction is the one we found for the Al ogive (§6.1 of the
lifetime plan). However, **the size of this gain has not been checked independently**, and it should be before we quote it.

## 6. Checks, and what was corrected in the analysis

1. The plain and the biased photon samples agree in every volume (G0, S200 and S500, loose selection).
2. The first version added the two photon samples by their number of photons. One plain event could then count as 23 events per day,
   and the result of a stack changed by up to a factor of two between the halves of the sample. Now each volume has a
   fixed share of the two samples, set from the loose selection (`layers_an.A_ANALOG`).
3. The search fit would have lost the weights of the biased sample without a message, because the function that joins the tables
   keeps only the columns that all tables have. Both tables now carry their weight.
4. The 10 ps result was made from the 4.9 ps sample with weights that have an infinite variance. Each lifetime now uses its own sample.
   For 2 ps, the reweighted and the direct sample agree (pulls with an rms of 1.03).

## 7. Limits

- The ring background comes from 18 simulated conversions with a large weight in the five stacks together, and the stacks share their
  random seeds. Its statistical uncertainty is therefore at least 25 %.
- The Al ring is scaled and not simulated. The background from conversions in the layers comes from 4 to 10 events per interval.
- A fit to pairs without any hit was also tried. The two halves of the simulation do not agree, so we do not use it.
- Random hits in the layers (SiPM dark counts, 478 keV photons) are not in the simulation. They are at most about 0.2 % per layer and
  event for 250 µm (`out/env_gamma.csv`, `out/env_dark.csv`).
- All rates assume R(ATOMKI), 1 µA and 11 µm of Li, and they are per live day.

## 8. What to do next

On 17 December we decided to keep the layers for the final measurement (the Physics Run). These steps wait until then.

1. **Change the clamp ring.** Simulate an Al ring, and a ring at a larger radius, with conversions biased in the ring only
   (a few hundred core-hours, **ESTIMATE**). This is the cheapest improvement.
2. **Bench test of the light** of a 100 µm and a 250 µm sheet with four SiPMs and a Sr-90 source.
3. **Check the gain of the flat Al target** for the ordinary search (§5) with an independent selection.

Code: `layers_an.py`, `layers_search.py`, `figs_sim.py` (with `~/PycharmProjects/nTof_x17/.venv/bin/python`). Combined tables:
`/eos/experiment/ntof/data/x17/lnl/TAU3/sel/` (11 GB; copy them to `$WORK_DATA/x17_facility_search/sel_tau3/` to rerun).
