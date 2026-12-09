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
| Title | yes | "Test and calibration of the MX17 spectrometer on 7Li(p,e+e-)8Be, in preparation for an X17 search at LNL (MX17)" | acronym to confirm |
| Authors | yes | the submitter (spokesperson) plus co-proponents (Add myself / search / manual) | **(ask)** who submits |
| Comments | no | – | |
| Attachments | (yes) | abstract.pdf (1 p), body.pdf (≤ 5 p) | local PDFs are from 3 Dec, abstract still has \todo authors: build final from Overleaf |
| GLIMOS | yes | "Spokeperson is also GLIMOS" (only option) | |
| Experiment category | yes | "nuclear physics" (or "test of detectors") | choose |
| Accelerator | yes | CN | |
| Self service operations | yes | one of: group ready / needs training / no self service | **(ask)** PF |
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
| Targets from LNL Target Service? | yes | yes / no | **(ask)** PF: who makes the Li targets (CN glovebox?) |
| Other LNL services | no | none / Mechanical workshop / … | **(ask)** |
| Days for preparation | yes | ? (the cosmic-ray week uses no beam) | **(ask)** |
| Beam-time days | yes | 9 | |
| Privacy information | yes | yes (read agenda.infn.it/event/50487/privacy) | |
| Check pdf attached files | yes | "I'm ready to submit the proposal" | |
| Additional notes | no | e.g. June or July 2027; H2+ day falls back to 1.10 MeV if the beam test fails | |
