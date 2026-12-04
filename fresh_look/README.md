# fresh_look: other ways to make the LNL X17 measurement

Started 2026-12-04 (Dylan: "take a fresh look at this experiment"). A broad survey of detector set-ups for
⁷Li(p,e⁺e⁻)⁸Be, with no budget limit and close to what we have. It is a study. Two decisions came out of it on 4 Dec and are in
`planning/plan.py` (S10 to S12): the PAIR trigger goes wall-only, and the energy is measured with plastic or the JUNO
liquid. The PAC proposal is unchanged.

**Read `FRESH_LOOK.md`.** Every number computed here is a scaling estimate (toy model, textbook formulas). No Geant4.

| path | what |
|---|---|
| `FRESH_LOOK.md` | the write-up: what limits the design, 13 concepts on one footing, the no-budget detector, ideas close to our hardware, ideas different in kind, next steps |
| `figures/` | its five figures |
| `toy/concepts_toy.py` | the toy that compares the concepts → `out/concepts.csv`, `out/concept_spectra.csv` |
| `toy/estimates.py` | hand estimates (scattering, mass terms, field, Helmholtz coils, inverse kinematics) → `out/est_*.csv` |
| `toy/make_figures.py` | the figures from those tables |
| `toy/wall_trigger.py` | the wall-only pair trigger: threshold, pair efficiency and 478 keV randoms (FRESH_LOOK §5.1.1) |
| `toy/calo_scan.py` | pair mass resolution against the light yield of the calorimeter (FRESH_LOOK §5.4.1, Table 7) |
| `research/01_x17_experiments.md` | how every other group measures X17 in nuclear transitions (detectors, status Dec 2026) |
| `research/02_detector_technologies.md` | detector technologies for 3 to 15 MeV e⁺e⁻ pairs |
| `research/03_reactions_and_methods.md` | other reactions, decay channels and methods; the literature check of the inverse-kinematics idea |
| `research/04_existing_equipment.md` | calorimeters, magnets, trackers and sites in our institutes' reach (public sources) |

```
~/PycharmProjects/nTof_x17/.venv/bin/python fresh_look/toy/concepts_toy.py   # about 1 min; needs x17_facility_search
python3 fresh_look/toy/estimates.py
python3 fresh_look/toy/make_figures.py
```

The four `research/` reports were written by literature-search agents on 2026-12-04. Each number has its reference, and
each report ends with what could not be found or opened. They were not re-read against the papers.
