# How many small plastics per arm?

*7 December 2026. Dylan's budget notes of the same day: "For the small scintillators, the light guide and PMT are on the
short edge not long. It's possible to get 6 (even all 8) of these total (3 per detector) for the test, can we see if
that changes anything significantly or if it roughly comes for free?" This is a toy estimate, not Geant4.*

*Updated 10 Dec 2026 with the n_TOF frame from the CAD of the arms (`mechanics/ntof_frame.py`). The frame's corner posts
are 68 cm over, not 80 cm as we estimated from the photos. The PMTs of the turned plastics therefore clear the posts at
the n_TOF depth, and the liquid keeps its planned 55 × 55 cm face. The numbers below are the new ones.*

## Detector description changed on 2026-12-14: what this folder still carries

- This is a toy estimate. It reuses `x17_facility_search/lnl/plastic_size.py` with `T_MM = 0.03 X0` and `E_TH = 5.25 MeV`, fitted to Geant4 runs with the 1.70 mm CAD board (`plastics_count.py`, line 37). The production board is 0.53 mm, so `T_MM` is probably too high. It is not refitted.
- Estimates from `MX17_Geant/reports/board_2026-12-14/REPORT.md` for single electrons. Above about 4 MeV the fraction that reaches the counters changes by less than 0.01. For legs of 1.5 to 2 MeV it rises by 0.07 to 0.1. The scattering behind the production board is 0.67 to 0.72 times the old one (8 MeV: 7.6° against 11.3°). No estimate exists for this study itself, so the direction is an inference.
- Still to do: refit `T_MM` in `plastic_size.py` and rerun `plastics_count.py`. The comparison between 2, 6 and 8 plastics is a ratio, so it is expected to change less than the absolute days. This is an inference.
- Ledger: `/home/dylan/PycharmProjects/nTof_x17/docs/detector_spec/CHANGES_2026-12-14.md`.

## 1. What the plastics do now

Since 4 December the PAIR trigger is the SiPM walls alone (`planning/plan.py` S10). The small plastics therefore no
longer decide which pairs are recorded. They measure the energy of each lepton, and they still form the SINGLE leg. A
pair has an energy sum only if both of its legs land on a plastic. For this reason the question is the following: of the
pairs the walls record, how many have both legs on a plastic?

## 2. How we estimated it

We reused the geometric toy of `x17_facility_search/lnl/plastic_size.py`. That toy is calibrated on the Geant4
pair-tags of the n_TOF arms (multiple scattering in the Micromegas 0.03 X₀, an effective threshold of 5.25 MeV for the
leptons that range out). A lepton goes straight from the beam spot, scatters in the Micromegas and in the SiPM wall, and
must cross the Micromegas active area and a read-out wall bar. We kept only the two opposite arms of the LNL test, and we
added the plastic layouts. The script is `slot1_feasibility/plastics_count.py`, and the numbers are in
`slot1_feasibility/out/plastics_count.csv`. It runs in about 20 s with 3 million pairs per sample.

Each n_TOF plastic is 20 cm across the arm, 30 cm along the beam and 2 cm thick, with its light guide and PMT on a 20 cm
edge. At n_TOF there were two per arm, side by side, so the guides pointed along the beam. The layouts we compared are
these:

- **as at n_TOF:** two bars side by side, 40 × 30 cm per arm, guides along the beam;
- **3 or 4 side by side:** 61 × 30 cm or 81 × 30 cm;
- **2 × 2:** two columns of two, 40 × 61 cm, guides out at both ends along the beam;
- **turned:** the bars turned by 90°, 30 cm across and 20 cm along the beam, so that the guides and PMTs leave
  sideways. Their PMTs pass outside the n_TOF frame's corner posts at the n_TOF depth (r = 41.4 cm). With our photo
  estimate of the frame they had to sit 1 cm further out (r = 42.4 cm).

## 3. What we found

Table 1 gives, for the X17 pairs that the walls record in the two arms, the fraction with both legs on a plastic and the
gain against the n_TOF layout. The last column gives the beam days needed to reach 3σ, relative to the n_TOF layout,
when the analysis requires the energy on both legs. It scales as B/S² in the 125–155° window, with the M1 and E1
internal pairs as the background B.

**Table 1.** Pairs with an energy on both legs, toy estimate.

| plastics per arm | layout | both legs on a plastic (of the recorded pairs) | gain | days to 3σ |
|---|---|---|---|---|
| 2 | as at n_TOF, guides along the beam | 15 % | 1 | 1 |
| 2 | turned, guides sideways | 15 % | 1.0 | 0.95 |
| 3 | side by side, guides along the beam | 27 % | 1.8 | 0.52 |
| 3 | turned, one column, guides sideways | 27 % | 1.8 | 0.49 |
| 4 | side by side | 29 % | 2.0 | 0.48 |
| 4 | 2 × 2, guides along the beam | 47 % | 3.2 | 0.27 |
| **4** | **2 × 2 turned, guides sideways (the new plan)** | **48 %** | **3.2** | **0.28** |

**Added 8 Dec 2026: the liquid's face in the same toy.** The liquid calorimeter replaces the plastics with one square
face per arm, 55 × 55 cm for both 2 and 3 bars since the CAD of the frame (58 × 58 and 60 × 60 cm before; see the note
at the top; `planning/test_items.py` `LIQ_FACE`). In the same toy, 90 % of the recorded pairs have both legs on this
face. The gain is 6.1 against the n_TOF layout, and the days to 3σ are 0.14 of the n_TOF layout, from the coverage
alone. The face is smaller than before but closer to the target, so it covers the same angle. The energy response of the liquid is a separate factor
(`liquid/LIQUID_PLAN.md` §4–5). `planning/reach_cost.py` multiplies the two for the "Reach vs cost" tab of the page.

The script now also runs the four arms of slot 2 (column `arms` of the CSV), where a pair may have its legs in two
adjacent arms, and the big plastics (one 78 × 80 cm plate per arm). On four arms, 13 % of the recorded pairs have both
legs on a plastic with 2 small plastics per arm, 88 % with the liquid's face and 99 % with the big plastics. The days
are ×0.12 and ×0.11 of the 2-per-arm layout. The gain of 7.7 for the big plastics agrees with the "×7 X17 per day" of
the Geant4 big-plastics runs (`x17_facility_search/lnl/FEASIBILITY_SIM.md` §9).

The background grows about as fast as the signal, so the days fall roughly as one over the gain. A third plastic per arm
almost doubles the pairs with an energy sum. A fourth, in a 2 × 2, triples them. Four side by side do little better than
three, because the outer bars lie beyond the shadow of the 50 × 50 cm wall. The 2 × 2 works because it covers both
directions of the wall's shadow (about ±31 cm at the plastics).

**So it is not a small effect.** With all 8 plastics, about 3 times more of the recorded pairs have their energy
measured, and the days to 3σ fall to about 0.3 of the n_TOF layout. This holds for the analysis that requires the
energy on both legs. The PAIR rate itself does not change.

## 4. What it costs

With 8 plastics the plastic set-up needs 8 PMTs, which is the same electronics as the liquid with 2 bars per arm. The item
list already prices that set-up. Against 2 per arm, the changes are these (`planning/test_items.py`, constant `PLAST_ARM`):

- 4 more plastics and 4 more 2″ PMTs: borrowed. The 8 plastics and the 8 tubes of n_TOF exist (inventory `plast_small`,
  `pmt_small`). A PMT costs €2.2k only if the loan fails.
- HV: 9 channels instead of 5, so 3 N1470 instead of 2 if the HV must be rented (CERN pool) or bought.
- 4 more SHV cables, 4 more 16 ns LEMO cables and their copies, one more FIFO (a CERN-pool rental).
- Digitizer: 29 channels instead of 25, still within 32.

**Cash needed: €15,154 → €15,311 (+€157). What is at risk if the loans fail: +€16.9k**, mostly the 4 extra PMTs and one more
N1470. So in cash it comes nearly for free. The real price is that the lender must lend all 8 plastics and 8 PMTs.

## 5. Why the bars are turned

At n_TOF the guides pointed along the beam. With 2 × 2 the PMTs would then reach ±62 cm along the beam, and ±47 cm with
2 per arm. In the cosmic position the lower arm hangs between the two trestles, which leave about ±43 cm (since the CAD
of the frame; ±36 cm before). Turned by 90°, the bars keep the light guide on their short edge, but the PMTs leave
sideways and pass outside the frame's corner posts, as the liquid's PMTs do. The 3D model checks both positions: nothing
touches. Turning costs nothing: ×3.2 both ways (×3.0 with the photo estimate of the frame, which pushed the turned bars
1 cm out).

## 6. Limits

- This is a geometric toy. It has no energy resolution and no light collection, and its threshold stands for the n_TOF
  conditions. A Geant4 run with the 2 × 2 plastics (MX17_Full_Geant `backscint_*`) would replace it.
- The light-guide length (11 cm) is a guess. Nobody has measured the guides yet.
- We have not checked that the n_TOF mounts can hold the bars turned. The mounts are a new item in any case
  (`plast_mount`).
