# Are the gas sensors worth their cost for the LNL test?

Written 2026-12-08 (dylan-MS-7C84), on Dylan's question. Status: **an analysis from existing notes and tables. No new
simulation and no bench measurement.** Estimates are marked as such.

## 0. The question and the answer

The cosmic bench and the n_TOF analyses showed that the Micromegas chambers respond to the water in the gas, and to a
smaller degree to its pressure and temperature. None of these was measured during those runs. The question is whether
about €2k of gas sensors (water, pressure, temperature and flow at the inlet, between the chambers and at the outlet)
would be worth the investment for the LNL test. The first idea was to calibrate the reconstruction with the sensor
data. A second worry was that a sensor on the exhaust lags behind the conditions in the chamber.

**The answer is yes, but not for the first idea.** At LNL the tracks calibrate the drift velocity better than any
sensor can, so the sensors add very little to the reconstruction. The sensors are worth their cost because they tell
us where the water comes from, which decides hardware that costs more than the sensors, and because they help us run
the 9 beam days. The minimal set costs about €1.5k, less than €2k.

One point is open. Dylan wrote on 8 Dec that he is "not planning" to build the sensors, but `planning/plan.py` carries
three gas sensor modules as tier "need" (`slow`, "Critical since 6 Dec"). The plan was not changed. **(ask Dylan)**

## 1. What the reconstruction needs from the drift velocity

The drift velocity v is the quantity of the gas that the reconstruction uses. It turns the drift time of each strip
into a depth, so the tangent of a segment's angle scales with v.

- **The opening angle does not use v to first order.** The opening angle is the chord from the beam spot to the charge
  centroids in the two Micromegas (`x17_facility_search/lnl/FEASIBILITY_SIM.md`, "Opening angle").
- **The segment angle uses v.** An error of 1 % on v turns a segment at 30° by 0.25°. An error of 5 % turns it by 1.2°
  (dθ = sin θ cos θ × δv/v).
- **The pointing cuts are wide.** They are 15° for the electron segments and 3° for the muon segments
  (`sim2arm/TWO_ARM_STUDY.md` §3). Slot 1 therefore needs v to a few percent. It does not need v to better than 1 %.

## 2. What the tracks give without any sensor

Every track that crosses the full drift gap gives v, since the duration of its charge column is the gap divided by v.

- **At n_TOF this worked.** It gave v per acquisition to ±1.1 % on chamber A and ±1.4 % on chamber C, with at least 40
  tracks per acquisition. Correcting the angles at table level was exact to 0.1–0.5 %, and the pass did not need a
  rerun (`nTof_x17/rerun/ntof/vt/README.md`).
- **LNL has many more tracks.** `sim2arm/PREDICTIONS.md` §3 predicts 66.6 Hz of beam legs per arm at 1.10 MeV, of which
  71 % have a Micromegas track. This is about 47 Hz per arm before any prescale. On the cosmic nights with the arms
  vertical, the PAIR trigger gives 1.9 Hz.
- **The statistics are therefore not a limit.** Chamber D at n_TOF had 15–45 tracks per acquisition and reached ±3.3 %
  per sub-run, which suggests a spread of 10–20 % per track (estimate). With that spread, 1 % on v needs 100–400
  tracks. Even with the single-arm trigger prescaled to a few Hz, this is a few minutes of beam.
- **Conclusion:** the tracks give v(t) to better than 1 % on a time scale of minutes, which is far better than slot 1
  needs. The sensors cannot improve on this.

The same holds, with more work, for the gain (the cluster charge of the tracks) and for the diffusion (the cluster
width). The tracks measure the effect in each case. They do not measure the cause.

## 3. Could the sensors calibrate v on their own?

- **The sensitivity at the operating point.** In Ar/CO₂/iC₄H₁₀ 93/5/2 with 0.1–0.5 % of water, v falls by 5.3–6.6 % per
  0.1 % of water at 1000 V on the drift, and by 3.1–4.5 % at 1200 V (`out/vdrift_table.csv`, Magboltz). Knowing v to
  1 % therefore needs the water to 150–300 ppm.
- **An absolute calibration is not realistic.** The SHT85 humidity chip is accurate to about ±1.5 % RH, which is ±350
  ppm, and it has a hysteresis of 190–250 ppm after humid gas (`x17_facility_search/slow_control/research/B_trace_H2O.md`).
  The Magboltz cross-sections add a few percent on v (`GAS_STUDY.md` §7). The chip's offset in a gas with 5 % CO₂ and
  2 % isobutane has not been measured. Together these give a few percent on v at best.
- **A relative calibration is realistic, once it is anchored on the tracks.** After zeroing on dry gas and
  cross-calibrating the chips in series, the differences should be good to about ±50 ppm
  (`slow_control/SENSOR_OPTIONS.md` §3.2, from datasheets, not bench-tested). This is ±0.2–0.4 % on v. The sensors
  can then carry v across a time without tracks, as the outdoor water vapour and the mixer temperature did at n_TOF.
  That model reached ±1.2–1.8 % over held-out blocks of 24 h with an airport 5 km away as its water sensor. We have no
  measurement of how much better a direct sensor does.
- **Temperature and pressure.** The slope S = d ln v / d ln E is 0.5–1.2 at this operating point. A change of 1 K
  therefore changes v by 0.2–0.4 %, and a change of 10 hPa changes v by 0.5–1.2 %. A weather front moves the pressure
  by about 10 hPa. These two quantities are easy to measure, and the pressure is the same everywhere in the hall.

In short, the sensors can support the track calibration as regressors and as a cross-check. They cannot replace it.

## 4. The lag of an exhaust sensor

- **The outlet sensor reads the gas that was in the chamber.** A chamber holds about 5.9 L
  (`planning/audit_2026-12-06/audit_mm_gas.md` §8.1) and the planned flow is 6–12 L/h (`COST_STUDY.md` §7), so the gas
  stays 0.5–1 h in a chamber. The chamber smooths the changes of the hall over this time. The sensor sits after this
  smoothing, so it sees the state of the chamber. It is the chamber that lags the hall, not the sensor that lags the
  chamber.
- **The delays of the sensor itself are short.** A module directly on the outlet has a few mL of tube before it, which
  is seconds at this flow. The chip responds in about 4 s. The walls of the cell need minutes to follow a change of
  10 % at a few thousand ppm. The 2 h settling time that CERN reported was a dry-down to 75 ppm, which is a different
  regime (`SENSOR_OPTIONS.md` §3.2).
- **The signals are slow.** At n_TOF v followed the hall temperature with a time constant of about 2 h and the outdoor
  water vapour smoothed over about 24 h. A lag of minutes is small against these. A constant lag can also be fitted
  against the track v.
- **The real limit is in space, not in time.** If the water enters along the chamber and the gas moves as a plug, the
  water rises from the inlet to the outlet, and the mean over the chamber is the average of the two readings. If the
  chamber is well mixed, the mean is the outlet reading. Water vapour diffuses across 40 cm in roughly an hour
  (D ≈ 0.25 cm²/s in argon, from memory, not checked), which is similar to the time the gas stays in the chamber, so
  the truth is probably in between. **We have no measurement of the mixing.** A sensor before and after each chamber
  brackets the mean, and the constant factor is absorbed when the sensors are anchored on the track v. In the series
  chain the middle sensor is both A's outlet and B's inlet.
- A gradient of water across a chamber also means a gradient of v across it. With 0.1 % of water added in one chamber
  this could be a few percent from one side to the other (estimate). The inlet and outlet readings give its size.

## 5. What only the sensors give

1. **The source of the water.** No gas property was measured at n_TOF, at the SPS or on the bench. The whole picture
   (the window as the source, water falling as 1/flow, the growth along the chain) is inferred from v through Magboltz
   (`nTof_x17/docs/WATER_INGRESS.md`). With three sensors in series, sensor 2 minus sensor 1 is the water that A adds,
   and sensor 3 minus sensor 2 the water that B adds, in mg per hour, within a day on the bench. This decides:
   - the new aluminised windows (€1,250, plan.py BUDGET);
   - series or parallel feeds;
   - the flow: going from 6 to 12 L/h costs about €460 more per month in 93/5/2 (`COST_STUDY.md` §7);
   - a mixer for slot 2 (€4.5–11k, `COST_STUDY.md`), and a double window.
2. **The water when v is blind to it.** A good operating point is one where v hardly depends on the water. In the
   methane premix Ar/CH₄/CO₂ 93/5/2 at 1000–1200 V, v changes by less than about 3 % per 0.1 % of water below 0.5 %
   water. The tracks then cannot infer the water from v. However, the gain and the diffusion still depend on it. The
   better the gas choice works, the less the tracks tell us about the gas.
3. **Separating the causes.** A change of v can come from the water, from the bottle (composition, a bottle change,
   condensed isobutane), from the temperature, from the pressure or from the HV. With the water, the temperature and
   the pressure measured, what is left over points at the bottle or the hardware. Without sensors these cannot be told
   apart, as at n_TOF.
4. **Operations.** The run has 9 beam days of 18 h. A live reading says when a chamber is dry after the installation, a
   flush or a bottle change. On the bench night of 26–27 June the water in chamber C fell from 1.47 to 0.76 % over the
   night. The flow readings show a leak between two sensors. One lost beam day is a ninth of the allocation. To be
   fair, cosmic tracks with the HV on would also show a wet chamber within about an hour.

## 6. The arguments against

- **The sensors do not remove the water.** The windows, the lines and the flow do. If only one of the two can be paid,
  the fix comes first. However, the sensors are how we learn whether the fix worked.
- **The module is unproven.** The humidity chip has not been tested in 5 % CO₂ and 2 % isobutane, and so far only the
  jar prototype exists (private repository `gas_analyzer`). The real cost is the time to build three modules before
  March 2027, not the money.
- **No oxygen measurement.** The module does not measure oxygen, so the attachment stays unmonitored. The
  CO₂-tolerant oxygen cell costs about €1k more.
- **We are not neutral.** The module is also a possible product, so we are inclined to want it in the run. The verdict
  here was made without counting that.
- **The value may shrink.** If the bench test M5 shows that the aluminised windows keep the water below 0.05 %, the
  sensors matter less during the run itself. They are what M5 needs to show it.

## 7. Recommendation

1. **Build the three modules and the logger.** The modules cost about €1.15k with a safety factor of 1.5 (plan.py
   `slow`, test_items.py `sc_cells`) and the logger about €250 (`sc_logger`).
2. **Add the two hall sensors** (`sc_hall`, €130). The hall humidity drove the water at n_TOF, and we had only an
   airport 5 km away.
3. **Skip the oxygen cell and the Pt100s for slot 1.** The modules already read the temperature of the gas.
4. **Keep the track-based v(t) as the calibration from the first day**, as recommended in
   `slow_control/ENVIRONMENT_SENSORS.md`. Use the sensors as regressors and as a cross-check. Do not plan analysis
   effort around a v calibration driven by the sensors.
5. **Use the modules first in the bench test M5**, where they answer the window question before the run.
6. **Fallback if the build time runs short:** borrow the CERN EP-DT DRD1 gas monitor (€0), or buy one dew-point
   transmitter (CS FA510, €1.4k) for the outlet of the chain (`SENSOR_OPTIONS.md` §3.2). Either gives one point and no
   information per chamber.

## 8. What this analysis does not establish

- The per-track precision of v at LNL. It is scaled from chamber D at n_TOF, in another gas and at another field.
- The relative precision of the humidity chips (±50 ppm). It comes from datasheets.
- How well the gas mixes inside a chamber.
- The sensitivities of §3. They are Magboltz values for 93/5/2 at the middle gap; the measured n_TOF sensitivity was for
  Ar/iC₄H₁₀ 90/10 at 233 V/cm.
- Whether water is the cause at all. The n_TOF evidence is a correlation with outdoor air. A gas measurement is
  exactly what would settle it.
