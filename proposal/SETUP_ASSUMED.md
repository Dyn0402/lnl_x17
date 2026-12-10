# The set-up the proposal assumes, against the plan of 9 Dec, and what is left before submitting

*9 December 2026, the day before the deadline (10 Dec, 23:59 CET). The INFN co-proponents decided to submit, and Gigi
Cosentino asked Dylan to do it (`correspondence/2026-12-09_cosentino_go_ahead.md`). This note reads the proposal as it
stands and compares it with `planning/plan.py`. Nothing in the proposal was changed.*

## 1. Where the proposal stands

- The text is the version of 3 Dec (commit e3ab53e, Pierfrancesco's review round 2). Overleaf is identical: a fresh clone
  on 9 Dec gave Overleaf 8d5810a = repo e3ab53e for `abstract_content.tex`, `body_content.tex`, `macros.tex` and `main.tex`.
  For this reason nobody has edited the text on Overleaf since 3 Dec, Pierfrancesco included.
- It compiles. The abstract page is 1 page (limit 1) and the body is 5 pages (limit 5), with the end of page 5 used by
  the table, the readiness paragraph and the references. Any addition has to be paid for by a cut.
- Red draft markers remain only on the abstract page: the author list and the affiliations. `macros.tex` still has
  `\drafttrue`.

## 2. The set-up the proposal describes

| | what the proposal says | where the number comes from |
|---|---|---|
| arms | two opposite arms, TPC faces at 20 cm from the target | `sim2arm/TWO_ARM_STUDY.md` |
| tracking | Micromegas TPCs, 40 × 36 cm², 3 cm drift; A ready, B's drift window repaired at CEA in Feb 2027 | n_TOF |
| trigger | "As at n_TOF, the trigger is a 20 ns coincidence of the SiPM wall and a plastic scintillator. Every arm with such a coincidence triggers the readout." 0.8 % of X17 pairs triggered and tracked in both arms | Geant4, the n_TOF trigger |
| energy | the n_TOF list: SiPM wall, plastics with PMTs, "a liquid scintillator cell read out by PMT". Every pair count and Fig. 4 use the **liquid cells at their design response** (Geant4 config "LNL calibrated", 2 cm cells) | `planning/out/two_arm_reach.csv`, row "+ liquid working" |
| selection | pointing to the target, TOF between the arms, **E_sum 13–19 MeV**, θ > 90° | `sim2arm/PREDICTIONS.md` |
| target | metallic Li 10–12 µm on the built Cu hemisphere (300 µm wall); a new target "will probably be ready" | `holder`, `tgt` |
| γ monitor | Pierfrancesco's 2 cm BaF₂ at ~20 cm | `gmon` |
| gas | Ar/CO₂/iC₄H₁₀ 93/5/2 premix, non-flammable | `gas/COST_STUDY.md` (decided 8 Dec) |
| floor | ~1.5 × 1.5 m² at the end of a CN line | `line` |
| cosmics | one week before the beam, in another LNL laboratory, arms stacked vertically, no beam time | `stand` (frame turned by 90°) |
| beam | 9 beam days of 18 h: 1 calibration, 7 at 1.10 MeV (the day-2 current scan included, the last with the arms at 90°), 1 of H₂⁺ for 441 keV | Table I |
| reach | 260 beam days to 3σ; Al holder 28; four arms 15; large plastics ~1.4 | `two_arm_reach.csv`, all "liquid working" |

## 3. What has changed in the plan since the text was frozen

Three decisions of 4–8 Dec are not in the proposal.

1. **The energy detector (8 Dec).** The budget baseline is now the **small plastics, 4 per arm, with no liquid**
   (`test_items.py` `DEFAULT_CONFIG = "plast"`). The liquid is an upgrade of ~€7.1k, and its design has changed from
   the 2 cm cells of the simulation to 8 cm bars or one cell per arm (`liquid/LIQUID_PLAN.md` §9d). The proposal,
   however, quotes every number for the 2 cm liquid cells working.
2. **The pair trigger (4 Dec, plan.py S10).** The pair trigger is now the SiPM walls of the two arms alone. A wall AND
   a plastic in one arm remains as the single-arm trigger. The proposal still describes the n_TOF trigger (wall AND
   plastic in each arm). The new trigger keeps about ×5–7 more X17 pairs (estimate, S10), so the proposal's 0.8 % is
   conservative.
3. **Four plastics per arm instead of two (7 Dec).** All 8 n_TOF plastics can be had. The toy gives ×3.0 the pairs with
   an energy on both legs (`slot1_feasibility/PLASTICS_COUNT.md`).

## 4. What this does to the numbers

- **The headline survives roughly, but for a different reason.** With the liquid cells working (the proposal), a 3σ
  test needs 260 beam days (Geant4). With no liquid and 2 plastics per arm, it needs 735 (Geant4). With no liquid and
  4 plastics per arm, the scaling estimate gives 216 (`planning/reach_cost.py`, point B). The 260 days and the
  2.8 × R(ATOMKI) of the run are therefore about right for the budget baseline too. However, the 216 is a toy
  scaling, not Geant4.
- **The pair counts and the selection assume a calorimeter.** The 160 pairs at 441 keV, the 320 beam pairs and 300
  cosmic pairs at 1.10 MeV and the 13–19 MeV energy-sum window are the "liquid working" case. Without the liquid, the
  energy sum is a SiPM bar plus 2 cm of plastic. It does not contain the leptons, so the signal inside a 13–19 MeV window
  drops several-fold (TWO_ARM_STUDY.md, "Liquid cells"). The sentence "The energy sum of these IPC pairs calibrates our
  setup's energy scale" also needs the calorimeter.
- **The trigger rates stay valid for the single-arm trigger** (218 Hz per arm at 441 keV, 67 Hz at 1.10 MeV, wall AND
  plastic). The random rate of the wall-only pair trigger is not in the proposal (check S11).

My reading: the proposal is honest as a statement of what we plan to run with the liquid. Fig. 4's caption already
says "liquid cells at their design response". What a reviewer cannot see is that the liquid is now an upgrade and not
the baseline. The text never says which energy detector sits behind the wall at LNL.

## 5. Possible wording (not applied; for Dylan to decide)

Two small changes keep the numbers and make the set-up match the plan. Together they are about the same length as the
text they replace.

**(a) Trigger**, §II Apparatus. Replace "As at n\_TOF, the trigger is a 20~ns coincidence of the SiPM wall and a plastic
scintillator. Every arm with such a coincidence triggers the readout, so single-arm events are recorded too." with:

> The pair trigger is a 20~ns coincidence of the SiPM walls of the two arms. A coincidence of the SiPM wall and a
> plastic scintillator in one arm also triggers the readout, so single-arm events are recorded too.

**(b) Energy detector**, §II Apparatus, after the trigger sentences:

> Behind each SiPM wall, the energy of the leptons is measured by the n\_TOF plastic scintillators or by a liquid
> scintillator calorimeter now under development. The rates below assume the liquid calorimeter.

If (b) is used, the 0.8 % sentence in "Acceptance" ("the small plastics cover only part of the TPCs") still reads
correctly.

Gustavino's wording (`proposal/GUSTAVINO_POINTS.md`, on hold since 8 Dec) would add about 5 more lines, and page 5 has
little room for them.

## 6. Before submitting (10 Dec, 23:59 CET)

1. **INFN-AAI account and "Risorse IT"** (`STRUCTURE.md` §3). LNL warns that the IT request can take days. If Dylan
   has no INFN-AAI login today, ask Gigi or calcolo@lnl.infn.it now, or have an INFN co-proponent with a login submit.
2. **Authors and affiliations.** Done 9 Dec, with four still to confirm (`TEXT_CHANGES_2026-12-09.md` §0). Before that: Known: Massimi (Dept. of Physics and Astronomy, Univ. Bologna; INFN), Gervino
   (Dipartimento di Fisica and INFN Torino), Mastinu (INFN LNL). Missing: Mengoni, Gustavino, Cosentino, Manna,
   Milazzo, Mucciola, and Dylan's own affiliation **(ask)**. Who is on the list at all is also open (n_TOF, CEA).
3. **Spokesperson and GLIMOS** are both P. Mastinu. Decided (Dylan, 9 Dec): both stay Pierfrancesco. **Changed 10 Dec:** both D. Neff, at Pierfrancesco's suggestion (`correspondence/2026-12-10_spokesperson_neff.md`).
4. Decide on the wording changes A–G (all written out in `TEXT_CHANGES_2026-12-09.md`; §5 here is A and B), then set `\draftfalse`, run `make`, and check that the body is
   still 5 pages and the abstract 1.
5. Fill the online Beam Time Request, then the Targets Request Form. Keep the confirmation e-mail: it holds the password
   for later changes.
6. Upload the PDF on Indico (event 50487). `make` writes `abstract.pdf`, `body.pdf` and `proposal.pdf` (both parts).
7. Push the final text to Overleaf (`git.overleaf.com/6afdf0e8d237ac71ebb14b1f`) so the co-proponents see what went in.
