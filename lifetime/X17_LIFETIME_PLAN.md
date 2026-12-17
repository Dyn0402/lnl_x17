# The X17 lifetime in our simulations and estimates: plan

Dylan Neff, 9 December 2026. Status (10 Dec): generator done and validated (§5); runs TAU1/TAU2 finished, reach vs τ for
the as-built four arms in §6.1 (the R12 cells wait for R12's own tables); first answer to "can LNL measure τ" in §7.1.

## Detector description changed on 2026-12-14: what this folder still carries

- The signal samples TAU1 and TAU2 (generator `--x17-tau`, branch `x17_tau`, binary `mx17_full_sim_tau_bcce414`, 9 December 2026) were made from lxplus on the 1.70 mm CAD board. The mesh is most likely the placeholder weave (0.0067 g/cm²). The lxplus copy that these runs build from (`/afs/cern.ch/work/d/dneff/git/x17_lnl/MX17_Geant`) still had the placeholder weave when it was read on 2026-12-14, in a module header dated 2026-10-08. The decay-length effect on the acceptance (about 20 % at 4.9 ps in §6) depends on the Cu and the gas, not on the board.
- Estimates from `MX17_Geant/reports/board_2026-12-14/REPORT.md` for single electrons. Above about 4 MeV the fraction that reaches the counters changes by less than 0.01. For legs of 1.5 to 2 MeV it rises by 0.07 to 0.1. The scattering behind the production board is 0.67 to 0.72 times the old one (8 MeV: 7.6° against 11.3°). No estimate exists for this study itself, so the direction is an inference.
- Still to do: nothing is required. Rerun TAU1 on the current build when the acceptance is next recomputed, and say which board each table used.
- Not affected: the generator and its validation (§5).
- Ledger: `/home/dylan/PycharmProjects/nTof_x17/docs/detector_spec/CHANGES_2026-12-14.md`.

## 1. Why this plan

On 7 December 2026 the ATOMKI group posted a measurement of the X17 lifetime, τ = 4.9 ± 1.2 ps
(Krasznahorkay et al., arXiv:2612.11335). Until now every one of our simulations and estimates has assumed that the
X17 decays at the point where it is produced. Since the decay length is comparable to our target backings, this
assumption is no longer safe. From now on, every new X17 signal simulation and every new estimate includes the decay
length. This plan says how we do that and which simulations we run first.

## 2. What the paper measures

The reaction is ³H(p,e⁺e⁻)⁴He at E_p = 900 keV, so the transition energy is about 20.5 MeV. The tritium target sits on
a 0.4 mm thick Mo disk, and the pairs must cross this backing to reach the COPE spectrometer.

The argument has two steps. First, an X17 that decays inside the Mo gives a pair that scatters in the Mo. In the ATOMKI
simulation this scattering removes the 110° peak completely for a prompt decay. The peak is seen with the same width
as in their thin-target data of 2021, so most X17 must decay behind the backing. This gives τ > 2 ps. Second, two
1 mm thick plastic scintillators behind the backing tag the pairs that cross them. The fraction of the anomaly in
coincidence with each scintillator is compared with simulations at several lifetimes. The two scintillators give
4.9(13) ps and 5.0(26) ps, and the average is τ = 4.9 ± 1.2 ps. The paper converts this to ε_e = 5.7×10⁻⁵ for a
protophobic vector, just below the FASER exclusion (6×10⁻⁵ < ε_e < 1.2×10⁻⁴).

We should treat the number with care, for three reasons:

1. It is one preprint from the group that claims the anomaly. It has not been reproduced.
2. The energy-sum resolution is poor because of the thick backing, so the X17 pairs are not separated from the
   external pairs by energy. The result rests on the 100°–125° excess, the cosmic subtraction and the simulation of
   the scintillator efficiencies.
3. ATOMKI's own preliminary 8Be number from the COPE slides is a decay length of 2.9 ± 1.0 mm, or τ = 26 ± 9 ps
   (`fresh_look/research/01_x17_experiments.md` §COPE). The new value is about 2σ shorter. The paper does not
   mention the slide value.

For these reasons we do not replace the prompt decay by τ = 4.9 ps. We add the lifetime as a parameter, with 4.9 ps as
the baseline, and we always keep the prompt case next to it.

## 3. What the lifetime changes, and what it does not

The lifetime does not change how many X17 are produced. The ratio R = Γ_X/Γ_γ, the X17/IPC normalisation and the
branching ratio to e⁺e⁻ stay as they are. The lifetime only moves the point where the X17 decays.

The mean decay length in the laboratory is L = βγ·cτ, with βγ = p/m. For τ = 4.9 ps, cτ = 1.47 mm. The X17 takes
almost the whole transition energy. Since its mass is fixed near 17 MeV, a lower transition energy leaves it slower,
and it decays sooner. The recoil of the compound nucleus changes these numbers by about 1 %.

Table 1. Mean decay length for τ = 4.9 ps, and for τ from 3.7 to 6.1 ps (the ±1σ range).

| Transition | E (MeV) | βγ (m = 16.7–16.94 MeV) | L at 4.9 ps | L for 3.7–6.1 ps |
|---|---|---|---|---|
| ⁴He, ATOMKI (E_p = 0.90 MeV) | 20.49 | 0.68–0.71 | 1.0 mm | 0.75–1.3 mm |
| ⁸Be 18.15 (E_p = 1.03–1.10 MeV) | 18.15–18.22 | 0.39–0.44 | 0.6 mm | 0.43–0.80 mm |
| ⁸Be, E_p = 1.225 MeV | 18.33 | 0.41–0.45 | 0.63 mm | 0.46–0.83 mm |
| ⁸Be 17.64 | 17.64 | 0.29–0.34 | 0.46 mm | 0.32–0.62 mm |

In ⁸Be the X17 is produced close to threshold. For this reason the decay length in ⁸Be depends more on the assumed
mass than in ⁴He.

What this means for each set-up:

- **LNL (Li film on the 300 µm Cu hemisphere).** The decay length is twice the Cu thickness. However, the Li film
  lines the inside of the hemisphere, so an X17 that flies outward crosses the curved Cu wall at an angle, and an X17
  that flies inward decays in the vacuum inside the hemisphere. Table 2 gives where the X17 decay in the Geant4
  geometry (3,000 events per lifetime, 9 Dec). At 4.9 ps only 18 % of the X17 decay beyond the Cu, and a third of the
  X17 that fly outward. At 26 ps the fraction beyond the Cu is 44 %. The pairs from these decays do not scatter in
  the Cu and do not lose energy in it, so the X17 peak in θ and in E_sum should be somewhat sharper than in our prompt
  simulations. The external conversions and the IPC pairs do not get this benefit, because they start in the Cu or in
  the Li film. This is the set-up where the lifetime matters most.

  Table 2. Where the X17 decays in the built Cu hemisphere (dome300), X17 at 18.15 MeV, m = 16.8 MeV.

  | τ | inside the hemisphere (vacuum) | in the Li film | in the Cu | beyond the Cu |
  |---|---|---|---|---|
  | 4.9 ps | 43.5 % | 6.9 % | 31.9 % | 17.7 % |
  | 26 ps | 40.9 % | 1.8 % | 13.4 % | 43.9 % |

  An earlier estimate in this plan (about 60 % beyond the Cu at normal incidence) ignored the curved wall and the X17
  that fly inward. It was too optimistic.
- **n_TOF and the ILL (³He gas in a capsule of radius 10 mm).** The decay length (1.0 mm) is short compared with the
  gas volume. A quick toy (vertices uniform in the capsule, isotropic X17) gives 5.6 % of the X17 decaying outside the
  gas at 4.9 ps, and 26 % at 26 ps. The effect on the acceptance is small, but it should be checked once.
- **The other facility estimates (`x17_facility_search`).** A solid target with a backing behaves like LNL. A gas
  cell behaves like n_TOF.
- **High-energy set-ups (the collider and beam-dump toys in `x17_facility_search/colliders/`).** There the boost is
  large and the decay length decides whether the X17 decays inside the detector at all. In these set-ups the lifetime
  is the main question, not a correction.

## 4. The rule for every new simulation and estimate

1. The X17 lifetime is a parameter of every new X17 signal sample and every new estimate.
2. The baseline is τ = 4.9 ps (arXiv:2612.11335). The prompt decay (τ = 0) is always shown next to it.
3. A lifetime scan uses τ = 0, 2, 4.9, 10 and 26 ps. Here 2 ps is ATOMKI's lower limit and 26 ps is their preliminary
   ⁸Be value.
4. The decay length is computed from the transition energy and the mass of the run, never taken from ⁴He.
5. The backgrounds (IPC, external conversions, cosmics, neutrons) are prompt. Their samples do not change, so we only
   re-run the X17 signal samples.
6. Every result that depends on the lifetime says which τ it used.

## 5. The generator: `--x17-tau` in MX17_Full_Geant

**Done 9 Dec.** MX17_Full_Geant branch `x17_tau` (commit bcce414, from `lnl_cell`), binary
`MX17_Full_Geant/bin/mx17_full_sim_tau_bcce414` on lxplus. The EventTree gains `prod_x/y/z` (production vertex) and
`x17_ell_mm`; `vtx_x/y/z` is now the decay vertex. Validation (3,000 X17 in dome300, same seed):

1. Without the option, the new binary gives the same events as the old one (`cell_4a72e69`): identical kinematics
   and the same 698,581 hits.
2. For the same seed, the X17 kinematics are identical at every τ. Only the decay vertex moves.
3. The mean decay length is 0.591 ± 0.011 mm at 4.9 ps (expected 0.601 mm) and 3.14 ± 0.06 mm at 26 ps (expected
   3.19 mm). The vertex moves exactly along the X17 direction.

We did not build the mixture option (step 4 below). Since the X17 samples are cheap, a separate sample per τ is
simpler, and it needs no change in the reduction. Because every τ uses the same seeds, the comparison between two
lifetimes is made on the same X17 kinematics, which removes most of the statistical noise.

The original design:

All our Geant4 signal samples come from `X17PrimaryGenerator::GeneratePair` in MX17_Full_Geant
(`src/X17PrimaryGenerator.cc:265`). It samples a vertex and calls `GeneratePairFromParent`, which emits the X17
isotropically, boosts it with `--cm-beta`, and fires the e⁻ and e⁺ from that same vertex. The change is small:

1. New options. `--x17-tau <ps>` (default 0, which is the present behaviour) and `--x17-tau-mix <ps,ps,...>` (see
   step 4).
2. In `GeneratePairFromParent`, for the X17 only (not for the IPC call), draw the decay distance
   ℓ = −βγ·cτ·ln(u) in the laboratory. Use the X17 momentum after the `--cm-beta` boost. Move the e⁺e⁻ vertex by ℓ
   along the X17 direction. The X17 itself is not tracked, since it does not interact with matter.
3. Write the truth to the output: the production vertex, the decay vertex and ℓ. The reduction scripts then have what
   they need to reweight and to study where the X17 decays.
4. Reweighting, so that one sample serves every τ. Draw ℓ from a mixture of exponentials with lifetimes
   τ_k = 0.5, 1.5, 5, 15 and 40 ps. Each event then gets the weight w(τ) = f_τ(ℓ) / g(ℓ), where f_τ is the exponential
   for the τ we want and g is the mixture. The weights stay moderate for any τ from about 1 ps to 30 ps. The prompt case
   comes from the samples we already have (R12 and the L runs), which are all prompt.
5. Validation. With `--x17-tau 0` the output must be identical to the present binary for the same seed. With
   `--x17-tau 4.9` the ℓ distribution must be an exponential with the mean of Table 1. The reweighted mixture must
   reproduce a dedicated sample at 4.9 ps within statistics.

The change goes on a branch from `main`, is merged into `main`, and then into `lnl_cell` so that the R12 geometries
can use it. Geant4 is not installed on the desktop, so the build and the tests run on lxplus.

## 6. The first Geant4 runs (LNL)

The X17 samples are a small part of a campaign. In R12 they were 20 jobs per geometry (3.9 million X17 events), about
2 % of the cores. A lifetime run is therefore cheap, but it still goes through `condor_budget size` with a test cluster
first.

**Run TAU1: the proposal target and the Al holder.** The as-built four arms (as L18) with the built Cu hemisphere
(dome300) and with the Al ogive + Cu liner (ogAl300cu12r8m4, as L13/R10). X17 at 18.15 MeV, m = 16.8 MeV, τ = 0, 2,
4.9, 10 and 26 ps, 3 million X17 per sample (as L18). The τ = 0 sample is new too: it uses the same seeds as the other
lifetimes, and for ogAl no X17 sample existed. Scripts: `lifetime/lxplus/submit_tau.sh` and `run_job_tau.sh` (L18's
reducers, sub-runs of 25,000 events so that a job stays under 3 GB). Outputs, all as a function of τ:

1. the fraction of X17 decaying in the Li, in the Cu and behind the Cu;
2. the pair acceptance;
3. the width of the θ peak and the E_sum distribution of the selected pairs;
4. the reach (days to 3σ and the limit in units of R(ATOMKI)), using the existing prompt background samples.

We expect a sharper peak and a better reach at 4.9 ps than for a prompt decay. If this is confirmed, the proposal
numbers (prompt) are conservative. The PAC talk in January could then say so.

**Run TAU2: the R12 geometries.** The same X17 samples for `lab8`, `pvt8` and `thin8` with dome300, as R12's X17
sample (20 jobs × 13 sub-runs × 15,000 events), through R12's job script. They run in the same campaign as TAU1.

The X17 at 17.64 MeV (the 441 keV resonance) is not in this campaign. No prompt X17 sample at 17.64 MeV exists yet,
so it would be a new sample for every lifetime. The cell
comparison of `liquid/CELL_DESIGN.md` §11 is then quoted at 4.9 ps and at τ = 0.

### 6.1 Results (10 December 2026)

**The runs.** Runs TAU1 and TAU2 finished on 10 Dec at 03:30. All 850 jobs started once and ended with exit code 0,
with no hold, no eviction and no retry (the `001` and `005` events of every `condor.log` agree). Every sample is complete:
6 million X17 per lifetime for the as-built four arms, and 7.8 million per lifetime for each R12 cell. All the numbers
below compare lifetimes within these samples, which share their seeds. They use the prompt backgrounds of the reference
fit, as the rule of §4 says.

**Where the selected pairs come from.** Table 3 follows the selected pairs of the two horizontal arms
(`lifetime/tau_shape.py`, no detector response). For dome300 the decay vertex says where the X17 decayed. The
pairs of the X17 that decay beyond the Cu are very different from the others. Their reconstructed opening angle is
within 2° of the true one (68 % half-width), against 14–16° for the pairs that cross the Cu wall. Their deposited
energy sum has a median of 13.5 MeV, against 11 MeV. The reason is the geometry of the hemisphere. The beam runs along
the hemisphere's axis, and the arms sit at 90° to it, so the arms see the Cu wall almost edge-on. A lepton that starts
in the Li film near the apex and flies towards an arm crosses the Cu at a grazing angle. Its path in the Cu can then
reach a few millimetres (a chord of 2√(2Rt) ≈ 5 mm for R = 11 mm and t = 0.3 mm), instead of 0.3 mm. An X17 that
decays beyond the Cu avoids this path completely.

Table 3. Selected X17 pairs of the horizontal arms as a function of τ (X17 at 18.15 MeV, m = 16.8 MeV, no response).
Acceptance relative to τ = 0. Δθ = reconstructed minus true opening angle, 68 % half-width.

| τ (ps) | dome300: acceptance | dome300: decayed beyond the Cu | dome300: Δθ | dome300: E1 + E2 > 13 MeV | ogAl: acceptance | ogAl: Δθ | R12 cells: acceptance | R12 cells: Δθ |
|---|---|---|---|---|---|---|---|---|
| 0 | 1 | 0 % | 15.5° | 9 % | 1 | 9.9° | 1 | 18.6° |
| 2 | 1.06 | 6 % | 14.7° | 15 % | 0.98 | 9.5° | 1.08 | 17.5° |
| 4.9 | 1.20 | 19 % | 13.7° | 23 % | 0.98 | 8.8° | 1.20 | 15.1° |
| 10 | 1.34 | 33 % | 12.5° | 31 % | 0.99 | 8.0° | 1.30 | 12.7° |
| 26 | 1.50 | 49 % | 11.1° | 41 % | 0.98 | 6.7° | 1.40 | 9.1° |

Figure `lifetime/out/tau_shape.png` shows the same three quantities (acceptance, Δθ and the median E1 + E2) as a
function of τ for every set-up. With dome300 and in the R12 cells (also dome300) the acceptance increases by 20 % at
4.9 ps, the angle gets sharper and the energy sum gets closer to the transition energy. With the Al ogive + Cu liner
(ogAl) the acceptance does not change. Only the angle gets sharper, since the ogive's wall is light and the prompt peak
is already narrow.

**The reach.** Table 4 gives the days of beam to a 3σ signal at R(ATOMKI) on the reference row (horizontal pair,
1.10 MeV, 1 µA, Li 11 µm, MM 15° + TOF, the L19 external conversions for dome300), from `lifetime/run_tau_fits.sh`
and `lifetime/out/tau_reach.csv`.

Table 4. Days to 3σ (days_floor1, direct MC) as a function of τ. S = selected X17 per day in the E_sum window.

| τ (ps) | dome300, LNL calibrated | S per day | dome300, LS off | ogAl, LNL calibrated | S per day | ogAl, LS off |
|---|---|---|---|---|---|---|
| 0 | 267 | 1.80 | 645 | 32 | 11.7 | 157 |
| 2 | 134 | 2.74 | 563 | 28 | 12.2 | 140 |
| 4.9 | **32** | 4.63 | 247 | **23** | 12.9 | 105 |
| 10 | 14 | 6.55 | 133 | 17 | 13.4 | 76 |
| 26 | 6.3 | 8.84 | 70 | 13 | 14.0 | 57 |

With dome300 the lifetime changes the reach by a large factor. At τ = 4.9 ps the days to 3σ fall from 267 to 32, a
factor 8. The signal in the E_sum window (13–19 MeV) increases by a factor 2.6. This is much more than the 20 % gain in
acceptance, because the window sits on the upper tail of the prompt E_sum distribution. The X17 that decay beyond the Cu
keep their energy and land in the window, and their sharp angle helps the fit further. With ogAl the gain is modest
(32 to 23 days at 4.9 ps), since the ogive's pairs already keep most of their energy.

This means that the proposal's numbers (prompt decay) are conservative if the ATOMKI lifetime is right. It also means
that the built hemisphere loses most of its disadvantage against the Al ogive: the ratio of the days is 8 for a prompt
decay and 1.4 at 4.9 ps. A limit in units of R(ATOMKI) scales roughly as the square root of the days, so at 4.9 ps the
limit of a fixed beam time with dome300 would be about √(267/32) ≈ 2.9 times lower than the prompt number
(**ESTIMATE**: the limit was not refitted).

Three checks were made on the dome300 numbers. First, the τ = 0 fit without the cache gives 267 days again. Second,
the two random halves of the 4.9 ps X17 sample give 29.6 and 31.7 days, against 31.8 days for the full sample, so the
X17 template statistics are not the limit. Third, without the L19 external conversions the gain is the same factor
(205 to 24.8 days).

The E_sum window stays the one of the prompt reference (13–19 MeV) at every τ. A window optimised for 4.9 ps could do
somewhat better. The R12 cells (TAU2) are not fitted yet. `cell_nd.py` needs R12's own background tables in `sel_r12`,
and R12 is still running (12,763 of 13,721 jobs on 10 Dec, 15:30). Table 3 already shows the X17 side. The cells gain the same
20 % in acceptance at 4.9 ps as the as-built arms, and their angle sharpens more (18.6° to 15.1°).

## 7. Can LNL measure the lifetime?

This is the exciting part. If the X17 exists in ⁸Be, the lifetime changes how its peak looks in our data. We can
therefore test the ATOMKI lifetime with the same set-up. There are four ways to do it, from cheapest to most work:

1. **The shape of the peak.** At 4.9 ps the θ peak is narrower and E_sum is closer to the full transition energy than
   for a prompt decay. The run TAU1 gives the templates. The question is how many signal events are needed to tell
   4.9 ps from 0 and from 26 ps.
2. **Two backings.** Take data with the 300 µm Cu hemisphere and with a thicker one (for example 1 mm). For a prompt
   decay both peaks are blurred. For τ = 4.9 ps, 18 % of the X17 decay beyond 300 µm of Cu (Table 2), and fewer
   beyond 1 mm.
   The ratio of the two peak yields measures the decay length, and most systematics cancel in the ratio. The cost is
   beam time split between two targets.
3. **ATOMKI's method.** Thin scintillators right behind the backing tag the pairs that cross them. This needs new
   hardware near the target.
4. **The vertex from the Micromegas.** A test of a 0.6 mm decay length needs a vertex resolution well below 1 mm.
   After the scattering in the Cu, this is probably out of reach for our chambers. TAU1 will give the distance of
   closest approach to check it.

### 7.1 First answer: the shape of the peak (10 December 2026)

We tested method 1 with an Asimov calculation (`lifetime/tau_measure.py`). The data are the prompt backgrounds of the
reference fit plus the X17 at R(ATOMKI) with a true lifetime τ_true. The model is the same background plus the X17
template of another lifetime τ_test, with the X17 rate free. The rate is free because we do not know it, so only the
shape of the peak in (E_sum, θ) can separate the two lifetimes. The background is fixed. We count the live days for
the likelihood ratio to exclude τ_test at 3σ.

The X17 templates are binned Monte Carlo, and the binned MC noise can look like a difference between two lifetimes.
For this reason the X17 of the data come from one half of the MC and the X17 of the model from the other half, and the
value for two equal lifetimes (the noise floor) is subtracted. With bins of 1–2 MeV × 5–10° the days agree within
about 20 %. With 2.5° bins the result is unstable: the 2° peak of the X17 that decay beyond the Cu falls on background
bins with no MC. The numbers below use 2 MeV × 5°. The MC noise floor corresponds to roughly 150–200 days, so longer
times mean "not separable with these samples".

Table 5. Live days to exclude τ_test at 3σ if τ_true is right (horizontal pair, LNL calibrated, MM 15° + TOF).

| τ_true → τ_test | dome300 | ogAl |
|---|---|---|
| 4.9 ps → prompt | 82 (69 with 1 MeV bins) | 440 |
| 4.9 ps → 26 ps | 190 | 250 |
| 4.9 ps → 2 or 10 ps | not separable | not separable |
| prompt → 4.9 ps | 150 | 650 |
| 26 ps → prompt | 13 | 83 |

With the built hemisphere, if τ = 4.9 ps, the prompt decay is excluded at 3σ in about 80 live days. That is about
2.5 times the 32 days needed to see the X17 itself at 3σ with the same lifetime. The Al ogive is a poor lifetime meter,
because its prompt peak is already sharp and the lifetime changes it little. The 300 µm Cu wall seen edge-on is
therefore what makes the lifetime visible. This also supports method 2: a second backing changes exactly the fraction
of X17 that decay beyond the wall. Separating 4.9 ps from 2 or 10 ps needs much more than a slot-1 run.

Limits of this estimate: the background normalisations are fixed (free ones would cost some sensitivity), the E_sum
window and binning were not optimised for the lifetime, and only the horizontal pair is used.

None of this is needed before the X17 is seen. However, the target holder for the beam run is being designed now
(Pierfrancesco), and a second backing thickness costs little if it is planned early. The decision belongs to slot 1;
the measurement itself is more likely a slot-2 goal.

### 7.2 Thin scintillator layers behind a flat target (17 December 2026)

We simulated method 3 with stacks of 2 to 4 thin scintillator layers behind a flat Li target on 100 µm of Al (run TAU3,
`layers/LAYERS_SIM.md`). If τ = 4.9 ps and the rate is R(ATOMKI), three layers of 250 µm measure τ with an uncertainty of about
1.0 ps in 15 live days at 1 µA. The main background is photon conversion in the Cu clamp ring of the target. With an Al ring the
uncertainty would be about 0.8 ps (**ESTIMATE**). Three layers are enough: the third one protects the measurement against a dead
layer, and a fourth one gives no clear gain. The stack costs the ordinary search 17 % to 40 % more beam days for layers
of 100 to 250 µm. This method needs a flat target and new hardware, so we keep it for the final measurement, the Physics Run (decided 17 December).

## 8. Outside LNL

1. **n_TOF (`nTof_x17`).** One check: an X17 sample at 4.9 ps and at τ = 0 in the n_TOF geometry, and the change in
   the acceptance of the paper's selection. If the change is a few percent, we quote it as a systematic in the paper.
2. **The facility estimates (`x17_facility_search`).** The analytic estimates get a factor for the fraction of X17 that
   decay behind the backing, where a backing exists. The physics constants list in that repo's `CLAUDE.md` gets the
   lifetime and the decay lengths of Table 1.
3. **The collider and beam-dump toys.** The decay length is the main parameter there. Before quoting any number, these
   toys must use βγ·cτ with the real boost.

## 9. Order of work

| Step | What | Where | Depends on |
|---|---|---|---|
| 1 | `--x17-tau` and `--x17-tau-mix`, truth output, validation | MX17_Full_Geant, lxplus | |
| 2 | TAU1 on the proposal target: decay fractions, acceptance, peak shape, reach vs τ | lnl_x17 `lifetime/` | 1 |
| 3 | Measuring the lifetime at LNL: templates, statistics needed, the two-backing option | lnl_x17 `lifetime/` | 2 |
| 4 | TAU2 on the R12 geometries | lnl_x17 `liquid/` | 1, R12 combined |
| 5 | n_TOF check, facility estimates, collider toys | nTof_x17, x17_facility_search | 1 |

## References

- A.J. Krasznahorkay et al., "Measuring the lifetime of the X17 particle", arXiv:2612.11335 (7 Dec 2026).
- FASER Collaboration, "Constraints on a Long-Lived X17 Vector Boson with FASER", arXiv:2611.03904 (2026).
- ATOMKI COPE slides with the preliminary ⁸Be decay length: see `fresh_look/research/01_x17_experiments.md`.
