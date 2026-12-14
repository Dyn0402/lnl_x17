# sim2arm: the two-arm set-up simulated (2026-11-19)

The study behind the slot-1 run plan: what two Micromegas arms can see in 8 days at LNL, which geometry to use, and
what to measure. Write-up: [`TWO_ARM_STUDY.md`](TWO_ARM_STUDY.md).

## Detector description changed on 2026-12-14: what this folder still carries

- Every Geant4 table of this folder (L15 to L20, R10, R11, the cosmic runs and the tables on EOS `lnl/target/sel_l1{1,3}`, `sel_v3`, `L15/`, `L16/`) was made with MX17_Full_Geant (branches `lnl_twoarm`, `lnl_cell`) on the 1.70 mm CAD board. The mesh is most likely the placeholder weave (0.0067 g/cm²). The lxplus copy that these runs build from (`/afs/cern.ch/work/d/dneff/git/x17_lnl/MX17_Geant`) still had the placeholder weave when it was read on 2026-12-14, in a module header dated 2026-10-08.
- Estimates from `MX17_Geant/reports/board_2026-12-14/REPORT.md` for single electrons. Above about 4 MeV the fraction that reaches the counters changes by less than 0.01. For legs of 1.5 to 2 MeV it rises by 0.07 to 0.1. The scattering behind the production board is 0.67 to 0.72 times the old one (8 MeV: 7.6° against 11.3°). No estimate exists for this study itself, so the direction is an inference.
- Still to do: nothing is rerun. `leg_layout.py` carries the note on `T_MM`. Rerun the fits only on tables made with a rebuilt binary.
- Ledger: `/home/dylan/PycharmProjects/nTof_x17/docs/detector_spec/CHANGES_2026-12-14.md`.

| file | what |
|---|---|
| `two_arm_nd.py` | the FEASIBILITY_SIM §19 reference fit (x17_facility_search `lnl/target/shapes/shapes_nd.py`) cut to one arm pair; tasks `reach`, `spectra` |
| `summarize.py` | tables (`out/summary_*.csv`) and figures (`out/figures/`) |
| `EPC_L19.md`, `epc_l19.py`, `combine_l19.py` | run L19: the external conversions at ×100 L18 (26 Nov); `TA_EPC_RUN=L19` adds its table to the fit |
| `run_l19.sh`, `run_l19_full.sh`, `run_l19_all.sh` | the L19 fits: reference rows + spectra; the full reach grid (tags `_pass4li11_l19`, `_pass4_l19`, read by `planning/two_arm_estimates.py`) |
| `run_l19_checks.sh` | cosmic rate × 2.5 (`TA_COS_SCALE`, tag `_pass4li11_l19_cos2p5`) and 4 µA (`_cn4li11_l19`) |
| `li_thickness.py` | the Li film scan (slot1_feasibility/LI_THICKNESS.md) |
| `lxplus/` | copies of lxplus `/afs/cern.ch/work/d/dneff/git/x17_lnl/analysis/l15/`: the condor jobs of runs L15 (`submit_l15.sh` + `run_l15.sh`, cosmics, disk generator) and L16 (`submit_ta.sh`, arms rotated about the beam), the merge scripts, the Geant4 patch notes; `TWOARM_BIN` names the binary (MX17_Full_Geant branch `lnl_twoarm`) |
| `out/` | CSVs and figures |

Data: the merged tables are on EOS (`/eos/experiment/ntof/data/x17/lnl/target/sel_l1{1,3}`, `sel_v3`, `L15/`, `L16/`); the
local copies live in `$WORK_DATA/x17_facility_search/` (laptop: `/media/dylan/data/work/...`).

```
WORK_DATA=/media/dylan/data/work ~/PycharmProjects/nTof_x17/.venv/bin/python sim2arm/two_arm_nd.py reach --pairs vert horiz adj all -j 3 --tag _pass2
WORK_DATA=/media/dylan/data/work ~/PycharmProjects/nTof_x17/.venv/bin/python sim2arm/two_arm_nd.py spectra --pairs vert horiz adj all -j 3 --tag _pass2
python3 sim2arm/summarize.py --tag _pass2
```
