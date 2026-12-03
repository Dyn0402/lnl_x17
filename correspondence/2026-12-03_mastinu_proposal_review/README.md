# 3 Dec 2026: Pierfrancesco's comments on the proposal draft

Pierfrancesco Mastinu annotated the 6-page PAC proposal PDF (sent by e-mail on 3 Dec). The annotated PDF is
`lnl_x17_pac_proposal_PF_annotated.pdf` in this folder. It has 13 sticky notes and 8 strike-outs (two of the strike-outs carry a note), all on pages 1–5.
The list below gives each comment in page order, with the text it is attached to. His notes are quoted with only
spelling fixed. Nothing has been changed in the proposal yet.

## Page 1: abstract

1. After "a 2026 study showed that cosmic rays alone can produce a peak near 140° in ATOMKI-type spectrometers":
   **"add PADME results"**.
2. Same place (on "The MX17 apparatus"), apparently completing the cosmic-ray sentence: **"once the same data selection
   is applied"**.
3. On "MX17 therefore measures the opening angle … rejects cosmic rays by their straight tracks and their time of
   flight": **"moreover, as stated in the arXiv manuscript, the large angular acceptance of each arm (around 90°)
   prevents the appearance of peaks in the angular distribution"**.
4. On "a thin metallic lithium target. It prepares for a four-arm X17 experiment": **"we are developing [it] and
   tailored for such measurement. The use of metallic lithium would avoid the presence of competing reactions used in
   all other experiments."**
5. Strike-out of item (i), "the cosmic rays and their rejection, during nights without beam". Note: **"we can measure
   the cosmic background after or before the experiment in my lab, which is 20 m from the experimental hall. So we can
   even ask 5 days plus the weekend."**
6. Strike-out of "if the CN can provide one" (after "reached with an H₂⁺ beam"). Note: **"It can, but we need to test
   since we are at the limit of the bias of the accelerator."**
7. On the beam-request table: **"move this table out of the abstract"**.

## Page 2: introduction

8. Strike-out of "The lepton directions must be measured. The rejection of cosmic rays must be strong, and it must be
   demonstrated with data." Note on "… calibrated on a transition with no anomaly": **"nevertheless, not all results
   can be explained by the cosmic-ray simulations, and this effect is strongly related to the ATOMKI apparatus
   geometry and event selection"**.
9. On "Finally, the acceptance must be large …": **"properly accounting for the cosmic-ray background"**.
10. Same place: **"the apparatus must be different from the ATOMKI one and needs to have a different regular
    structure"**.
11. Strike-out of "Before that, we must show with a proton beam and a lithium target that we understand the
    apparatus." and of both bracketed placeholders (complementarity with the AN2000 scintillator-telescope
    spectrometer [10], and "one sentence after talking to the LNL ⁸Be group (T. Marchi et al.)"). No note.

## Page 3: the apparatus

12. Strike-outs of "so the physics result is only as good as this simulation" and "The aim of this run is to test it."
    No note.
13. Strike-out of "showing early evidence that the system works as intended as analysis is ongoing". Note, attached to
    "The tracks point back to the target": **"so cosmic rays can be effectively recognized"**.
14. Strike-out of "pressed in the argon glovebox of the LNL CN target laboratory". Note on the copper-hemisphere
    holder: **"and it is routinely used at the BELINA facility at LNL for neutron production. A new optimized target is
    under development and will probably be ready for the measurement."**

## Page 4: the three measurements

15. On the 441 keV opposite-arm rates (160 beam pairs, 51 cosmic pairs per beam day): **"A question for you, Dylan: why,
    if they apply the same energy and asymmetry cut, does the peak at around 140° not come out [at 17.64 MeV]? The peak
    is due to the cosmic rays and the geometry of the apparatus, which are both the same at both resonances."**
16. On the H₂⁺ paragraph (D⁺ contamination to be studied): **"to this purpose, a one-day test at the 15° line is
    already planned"**.

## Page 5: beam time request

17. On "Use of the beam time … On day 1 we scan": **"for you Dylan: you must add one day for energy calibration of the
    accelerator"**.

## What follows from it (to decide with Dylan)

- Beam request: +1 day for the accelerator energy calibration (17). The cosmic-ray nights may move to PF's lab, before
  or after the run (5). The H₂⁺ beam is possible but must be tested (6), and a 15° line test is planned (16).
- Abstract: drop the cosmic item and the table, add PADME, the 90° acceptance argument and the metallic-Li argument.
- Introduction: the "four things" paragraph is reframed around cosmics + ATOMKI geometry and selection; the AN2000 and
  Marchi placeholders go.
- Target: the existing Cu holder is the BELINA one; a new optimised target may be ready.
- Open physics question for Dylan (15): why the cosmic peak would appear at 18.15 MeV but not at 17.64 MeV with the
  same cuts.

## Applied on 3 Dec (the straightforward comments)

- Comments 1, 2, 5, 6, 7 (abstract): PADME and "once the same data selection is applied" added, item (i) on cosmic
  rays removed (items renumbered), "if the CN can provide one" removed. The beam-request table is now Table I in the
  body, §III. "June or July 2027" moved into the abstract text.
- Comments 8, 11 (introduction): the two struck requirements removed. The paragraph now says that the measurement must
  calibrate its angular response on a transition with no anomaly and needs a large acceptance. "Before that …", the
  AN2000 placeholder (and its reference [GS25]) and the Marchi placeholder removed.
- Comments 12, 13, 14 (page 3): struck text removed; "so cosmic rays, whose tracks miss the target, can be recognised
  effectively"; the holder is used routinely at BELINA, and a new optimised target will probably be ready.
- Comments 6, 16 (H₂⁺): the CN can provide it, 0.883 MV is at the machine's limit, so it must be tested; a one-day
  test on the 15° line is planned. Also in `planning/plan.py` (question to the Accelerator Division, risk).
- Still open: comments 3, 4, 9, 10 (new arguments to write), 5 (cosmics in PF's lab, "5 days plus the weekend"),
  15 (question to Dylan), 17 (+1 day for the energy calibration).

## Applied on 3 Dec, second round (Dylan's decisions)

- Comment 17: 9 beam days (day 1 = energy calibration of the accelerator); Table I, §III, plan and page.
- Comment 5: cosmic rays for one week before the beam time in another LNL laboratory, no beam time (abstract, §II(1), §III).
- Comments 3, 9, 10 and 8's note: geometry paragraph in §I (ring of small telescopes → cosmic peak and sharp acceptance
  structure, [MEG26], [Gul16]; MX17 arms of ~90° → smooth acceptance, broad cosmic distribution, Figs. 2(a) and 3(a)),
  one sentence in the abstract.
- Comment 4: one general sentence on metallic Li (abstract, target paragraph).
- Comment 15 and the open questions: draft reply in `../2026-12-03_DRAFT_reply_mastinu_review.md` (not sent).
