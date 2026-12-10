# Indico submission form: dry run (2026-12-09)

Dry run on the laptop's Chrome, logged in to agenda.infn.it as D. Neff. The "Submit new abstract" form of event 50487
opens. Nothing was typed, uploaded or submitted. The Submit button stays disabled until the required fields are filled.

## 1. What the page says

- Deadline on the event page: **15 Dec 2026, 23:59 CET** (`planning/plan.py` still says 10 Dec).
- Title: the experiment title with the acronym in brackets.
- Authors: "the submitter is the spokesperson and the GLIMOS of the experiment". The GLIMOS menu has one choice,
  "Spokeperson is also GLIMOS".
- Attachments: two PDFs, the Abstract (1 page) and the Proposal (at most 5 pages), from the templates.
- There is no separate Beam Time Request page any more. The beam, target and days questions are in this form.

## 2. The fields, and what we would enter (from `latex/body_content.tex` §3, Table I)

| Field | Required | Proposed value | Status |
|---|---|---|---|
| Title | yes | "Test and calibration of the MX17 spectrometer on 7Li(p,e+e-)8Be, in preparation for an X17 search at LNL (MX17)" | Dylan, 9 Dec |
| Authors | yes | Add myself (D. Neff, submitter), then Mastinu and the co-proponents of the abstract page | Dylan submits (9 Dec) |
| Comments | no | – | |
| Attachments | (yes) | `out/submit/MX17_LNL_Abstract.pdf` (1 p), `out/submit/MX17_LNL_Proposal.pdf` (5 p) | built 9 Dec |
| GLIMOS | yes | "Spokeperson is also GLIMOS" (only option) | |
| Experiment category | yes | nuclear physics | Dylan, 9 Dec |
| Accelerator | yes | CN | |
| Self service operations | yes | I understand and the group is ready | Dylan, 9 Dec |
| Single or multiple beams | yes | "different beam during data taking period" (p, then H2+) | |
| Ion Beam | yes | p | |
| Ion beam (bis) | no | H2+ | |
| Ion beam (ter) | no | – | |
| Charge state | no | 1+ | |
| Beam energy (MeV) | yes | 1.10 (p); 0.883 (H2+, 0.441 MeV per proton) | one text field: write both |
| Intensity (pnA) | yes | ≤ 1000 (p, 1 µA); ≤ 500 (H2+, 0.5 µA) | |
| Beam type | yes | continuous | |
| Change of beam energy | yes | yes | |
| Targets to be used | yes | metallic Li (natural, 92.4 % 7Li), 10–12 µm (0.6 mg/cm²), on a 300 µm Cu backing | |
| Targets from LNL Target Service? | yes | yes | Dylan, 9 Dec |
| Other LNL services | no | none | Dylan, 9 Dec |
| Days for preparation | yes | 0 | Dylan, 9 Dec |
| Beam-time days | yes | 9 | |
| Privacy information | yes | yes (read agenda.infn.it/event/50487/privacy) | |
| Check pdf attached files | yes | "I'm ready to submit the proposal" | |
| Additional notes | no | empty (the note of §3 was removed on 10 Dec evening) | |

## 3. Who submits, and the note (Dylan, 9 Dec)

**Superseded 10 Dec (evening):** Pierfrancesco asked that Dylan be the spokesperson. D. Neff is now spokesperson and
GLIMOS on both PDFs and on Indico #34, and the note below was deleted from the form
(`correspondence/2026-12-10_spokesperson_neff.md`).

The page asks that the submitter be the spokesperson and the GLIMOS. Pierfrancesco Mastinu, the spokesperson and GLIMOS
on the abstract page, is ill and cannot submit. Dylan submits instead, and the form gets this note (Comments or
Additional notes):

> This proposal is submitted by D. Neff on behalf of the spokesperson and GLIMOS, P. Mastinu (INFN LNL), who is ill and
> cannot submit it himself. P. Mastinu remains the spokesperson and the GLIMOS of the experiment, as stated on the
> abstract page.

## 4. The two PDFs

Built 9 Dec from the Overleaf project (same text as `latex/`, Overleaf b723456 = repo 54f3f24), with `\draftfalse` so the red
markers are hidden. Overleaf keeps the single combined `main.tex` and `\drafttrue`. To rebuild: copy `latex/`, set
`\draftfalse` in `macros.tex`, run `pdflatex` twice on `abstract.tex` and on `body.tex`.
Two markers were still open in the abstract's author list: A. Manna [?] and A. Mengoni [?].
10 Dec: Manna is now CERN (her e-mail), five authors added (Monetti, Steiger, Walter, Kowalewicz, Böhles), and the
abstract PDF rebuilt; only A. Mengoni [?] is still open. In the Indico Authors field, enter all 15 authors
(`correspondence/2026-12-10_author_list_replies.md`).
10 Dec (afternoon): Mengoni's e-mail gives 8,9 (same as Massimi) and "More recently" for "In addition" in the abstract.
Both applied, the abstract PDF rebuilt with `\draftfalse` (1 page; the body PDF is unchanged, 5 pages). **No marker is
open: the two PDFs in `out/submit/` are the ones to upload.**
10 Dec (evening): Dylan asked to add the new ATOMKI X17 lifetime (τ = 4.9 ± 1.2 ps, arXiv:2612.11335), framed as a new
result that makes the test more interesting. Added: two sentences at the end of the abstract's first paragraph, three at
the end of the motivation's first paragraph, and the reference Kra26 [9]. Numbers from `lifetime/X17_LIFETIME_PLAN.md`
Tables 1 and 2 (0.6 mm at 18.15 MeV; 18 % of the X17 decay beyond the Cu in Geant4, dome300). To fit the page limits,
the abstract lost the sentence "The goal of this beam time is to commission the setup at LNL and validate the simulation
expectations" (it repeated "The aim of this run …"), and the title block's two 0.4 cm gaps became 0.25 cm. Abstract 1 page,
body 5 pages. **The co-proponents have not seen this addition.** The PDFs without it are kept in
`out/submit/without_lifetime/`.

## 5. Submitted (10 Dec 2026)

Submitted from the laptop's Chrome as filled in §2, with the 15 authors and the note of §3 in both Comments and
Additional notes. Indico abstract **#34**. Record: `correspondence/2026-12-10_indico_submission.md`.
