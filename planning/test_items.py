"""The item list of the two-arm test at LNL (slot 1): every item, its count, who provides it, its state and its cost.

    python3 planning/test_items.py      # checks the list, prints the totals, writes planning/out/test_items.json and .csv

This is the detailed list behind plan.py HARDWARE and BUDGET. plan.py keeps one line per piece of hardware; here each of
those lines is split into what must be collected, down to the cables. An item's `hw` names its plan.py HARDWARE id, and
plan.py takes the cash of its BUDGET lines from here (plan.py `budget_from_items`), so the two cannot drift apart.

The page is built from this file by site/build_page.py (site/page_template.html -> facilities/lnl-run-plan.html).

Audit of 6 Dec 2026. The counts come from the n_TOF as-built configuration (nTof_x17_DAQ run_config_beam.json,
n1081b_module_map.py), x17_facility_search (daq_trigger/PLAN.md, slow_control/, inventory/, budget/items.py) and
liquid/LIQUID_PLAN.md. The three audit reports are in planning/audit_2026-12-06/. Rules:
  - a count shows its arithmetic in `calc`;
  - a price names its basis; "guess" means no quote and no catalogue price;
  - a fact nobody has written down is an open question (`ask`), not a number.
CHF -> EUR at 1.07 (as plan.py BUDGET).
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import test_items_core as K
from test_items_core import item, cable, cable_count, with_spares

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

# The liquid's face follows the n_TOF frame the arms sit in (mechanics/ntof_frame.py, mechanics/STAND_REUSE.md section 3):
# the liquid starts where its PMTs pass outside the frame's corner posts and its face keeps the angle of 55 cm at 37.4 cm.
import sys  # noqa: E402
sys.path.insert(0, str(HERE.parent / "mechanics"))
import ntof_frame as NF  # noqa: E402
LIQ_FACE = {2: NF.liquid_face(NF.liquid_start(80.0, 29.0)) / 10, 3: NF.liquid_face(NF.liquid_start(80.0, 41.0)) / 10}  # cm: 2" / 3" PMTs
LIQ_L = {n: 2 * 8 * LIQ_FACE[n] ** 2 / 1000 for n in (2, 3)}             # litres in two arms, 8 cm deep
LIQ_PROTO = LIQ_FACE[2] / 3 * LIQ_FACE[2] * 8 / 1000                     # a 3-bar-size prototype bar, extra in the 2-bar build
LIQ_TOT = {2: round(LIQ_L[2] + 5 + LIQ_PROTO), 3: round(LIQ_L[3] + 5)}
# Small plastics per arm (Dylan, 7 Dec: 6 or all 8 of the n_TOF plastics can be had). 4 per arm, as a 2 x 2 with the bars
# turned so that their light guides and PMTs leave sideways from the 20 cm edges: x3.2 the pairs with an energy on both
# legs against the 2 per arm of n_TOF, x0.28 the days (toy, slot1_feasibility/PLASTICS_COUNT.md). 3 per arm gives x1.8.
PLAST_ARM = 4
NPL = 2 * PLAST_ARM                # small plastics = their PMTs
FRAME_NOTE = "" if NF.MEASURED else " (n_TOF frame size estimated from photos)"
LIQ_MOVED = NF.liquid_start(80.0, 41.0) > NF.LIQ_R0_PLAN    # False with the frame from the CAD (10 Dec 2026)
UPDATED = "2026-12-16"
CHF = 1.07

# The comment backend of the general budget page (x17_facility_search/budget/feedback_apps_script.gs). This page writes
# its comments into the same sheet with item ids that start with "lnl:"; the budget page ignores those rows.
FEEDBACK_ENDPOINT = "https://script.google.com/macros/s/AKfycby6urhEQy27p2JtRg2o4W60exJZgpk1ALF-YGcUrHJQE2rBKHbfvmI3SJwzo_kET3Gt/exec"

# ----------------------------------------------------------------------------------------------
# The set-ups. They differ only in what sits behind the SiPM walls and in what that needs (PMTs, HV, cables, channels).
CONFIGS = [
    dict(id="plast", name="Small plastics",
         desc=f"{PLAST_ARM} small plastic scintillators (20 × 30 × 2 cm) behind each SiPM wall, one PMT each: {NPL} PMTs. No liquid. "
              "The n_TOF plastics (2 per arm there; all 8 can be had, Dylan 7 Dec), and the fallback if the liquid calorimeter is not built."),
    dict(id="liq2", name="Liquid, 2 bars per arm",
         desc="The plan of 4 Dec: a liquid calorimeter 55 × 55 × 8 cm behind each wall (58–60 cm since the arms sit in the n_TOF frame, 7 Dec), in place of the small plastics, made of "
              f"2 acrylic bars per arm with a PMT at each end: 8 PMTs (2″), {LIQ_L[2]:.0f} L of liquid. The bars are a placeholder: bars or one sealed cell per arm (liquid/CELL_DESIGN.md, PMTs along the beam; turnable full with a bellows, §7a) is not decided (Dylan, 10 Dec)."),
    dict(id="liq3", name="Liquid, 3 bars per arm",
         desc=f"The same calorimeter with 3 bars per arm and 3″ PMTs: 12 PMTs, {LIQ_L[3]:.0f} L of liquid. About twice the light (toy estimate)."),
]
DEFAULT_CONFIG = "plast"  # the set-up plan.py prices (budget baseline; small plastics since 8 Dec, Dylan)
PAGE_CONFIG = "plast"     # the set-up the item page opens on (Dylan, 7 Dec)
K.CONFIG_IDS[:] = [c["id"] for c in CONFIGS]
P, L2, L3 = K.CONFIG_IDS

SECTIONS = [
    dict(id="mm", name="Micromegas chambers", blurb="The two trackers, their repair and their readout cards"),
    dict(id="dream", name="DREAM readout", blurb="Front-end units, trigger module, cables and the DAQ PC, on loan from CEA"),
    dict(id="walls", name="SiPM walls", blurb="The two scintillator walls, their bias and their signal outputs"),
    dict(id="calo", name="Energy detectors and PMTs", blurb="Small plastics or the liquid calorimeter behind the walls, and the γ monitor"),
    dict(id="trig", name="Trigger logic", blurb="NIM modules that form SINGLE, PAIR and the busy veto"),
    dict(id="daq", name="Digitizers, computing and network", blurb="Scintillator digitizers, network and remote power"),
    dict(id="cab", name="Signal cables and connectors", blurb="LEMO cables by length, Ts, terminators and adapters; counted in the Cabling tab"),
    dict(id="power", name="High and low voltage", blurb="HV channels and cables for the chambers and PMTs, the DREAM supply"),
    dict(id="gas", name="Gas supply, table and lines", blurb="Premix bottles, regulators, flow control, bubbler, tubes and fittings"),
    dict(id="slow", name="Slow control and sensors", blurb="Water, pressure and temperature of the gas and of the hall"),
    dict(id="target", name="Target and beam line", blurb="Li films, the holder, the line end and the beam current"),
    dict(id="mech", name="Stand and mechanics", blurb="The two-arm stand that rolls by 90°, mounts and alignment"),
    dict(id="bench", name="Bench tests before the run", blurb="What the gas test, the cosmic bench and the liquid prototype need on top"),
    dict(id="log", name="Shipping, safety and consumables", blurb="Transport, access and safety items, tools and small parts"),
]

# Providers, in the order of the 'Who brings what' view.
MX17, CEA, LNL, INFN, NTOF, POOL, STORE, BUY, MAKE = (
    "MX17 collaboration (in hand)", "CEA Saclay (Stephan)", "INFN LNL (Pierfrancesco)", "INFN, other groups",
    "CERN n_TOF", "CERN electronics pool (rental)", "CERN stores", "To buy", "To make (our own work)")
ORGS = [LNL, CEA, NTOF, POOL, INFN, STORE, BUY, MAKE, MX17]

# ==============================================================================================
# 1. Micromegas chambers
item("mmA", "mm", "Micromegas A (det3)", spec="40 × 36 cm active, 30 mm drift, resistive bulk; at CEA Saclay",
     qty=1, unit="chamber", how="have", org=MX17, frm="MX17 collaboration, kept at CEA", who="Dylan", state="in hand", need="2027-04-01", hw="mmA",
     calc="1 chamber per arm × 2 arms = 2 (A and B)",
     note="The tracker of arm 1. Best chamber: 92.9 % efficiency within 5 mm on the cosmic bench. It runs as it is.")
item("mmB", "mm", "Micromegas B (det2)", spec="as A; its drift connection must be repaired first",
     qty=1, unit="chamber", how="have", org=MX17, frm="MX17 collaboration, kept at CEA", who="Dylan / Stephan", state="in hand", need="2027-03-31", hw="mmB",
     note="The tracker of arm 2. 91.3 % on the bench. Its drift was disconnected at n_TOF (next line).")
item("mmB_fix", "mm", "Repair of B's drift connection", spec="likely one electrical connection on the drift cathode",
     qty=1, unit="repair", how="buy", org=CEA, frm="CEA Saclay workshop", who="Stephan", state="to ask", need="2027-03-31", hw="mmB",
     lump=(300, 0, 1000), pconf="guess", basis="x17_facility_search budget/items.py driftfix (guess)",
     note="Needed: without it arm 2 has no drift field.", ask="What exactly is broken, and can it be done in February 2027?")
item("m1_cern", "mm", "M1 multiplexing cards, CERN design", spec="~450 × 50 mm, pogo pins to the chamber, 4 MEC8 outputs each",
     qty=4, unit="cards", how="have", org=MX17, frm="MX17 collaboration, at CEA", who="Dylan", state="in hand", need="2027-04-01", hw="m1",
     calc="4 cards per chamber; these 4 go on A", note="The clean cards that ran on A at n_TOF.")
item("m1_ital", "mm", "M1 multiplexing cards, Italian", spec="same function; noisier at n_TOF",
     qty=6, unit="cards", how="have", org=MX17, frm="MX17 collaboration, at CEA", who="Dylan", state="in hand", need="2027-04-01", hw="m1",
     calc="4 on B + 2 spares, of the 20 at CEA", note="B keeps its Italian cards for this test. The cosmic bench measures their noise.")
item("win", "mm", "New aluminised-mylar drift windows", spec="aluminised mylar only (the Al is the cathode), no 9 µm Cu",
     qty=2, unit="windows", how="buy", org=CEA, frm="CEA Saclay", who="Stephan", state="to ask", prio="upgrade", need="2027-03-31", hw="win",
     lump=(1250, 500, 2500), pconf="estimate", basis="budget/items.py windows: €2.5k for four, × 2/4",
     calc="1 per chamber × 2", note="Less material per crossing and a better water barrier. Not needed for the test.",
     ask="Largest overpressure the windows may see (sets the dip depth of the relief bubbler, now ~16 cm of oil ≈ 13 hPa)?")
item("m1_new", "mm", "New CERN-design M1 cards for B", spec="produced to order", qty=4, unit="cards", how="buy", org=BUY, frm="CERN design, produced to order",
     who="Dylan", state="to decide", prio="upgrade", need="2027-03-31", hw="m1new", each=(2000, 1500, 2500), pconf="estimate",
     basis="budget/items.py m1: 12 cards €24k", note="Removes the noise of B's Italian cards. A step toward the full experiment.")

# ==============================================================================================
# 2. DREAM readout (CEA)
item("feu", "dream", "DREAM front-end units (FEU)", spec="512 channels each (8 connectors × 64), 1 GbE copper link",
     qty=4, unit="FEUs", how="borrow", org=CEA, frm="CEA Saclay common pool", who="Stephan", state="to ask", need="2027-04-01", hw="dream",
     calc="2 chambers × 2 planes (X, Y) × 1 FEU per plane = 4 (n_TOF run config: A on FEU 3 + 4, B on FEU 5 + 6)",
     note="Half of the n_TOF system. They went back into CEA's common pool, so they must be asked for again.",
     ask="Loan dates: bench from April, beam in June–July 2027.")
item("feu_spare", "dream", "Spare FEU", qty=1, unit="FEU", how="borrow", org=CEA, frm="CEA Saclay common pool", who="Stephan", state="to ask", prio="spare",
     need="2027-06-01", hw="dream", note="FEU 3 dropped out at n_TOF on 24 July. With 4 FEUs, one loss blinds half a chamber.")
item("feu_cab", "dream", "FEU ↔ M1 signal cables", spec="MEC8 at the M1 end; 1.5 m (as on A and B at n_TOF)",
     qty=36, unit="cables", how="borrow", org=CEA, frm="CEA Saclay common pool", who="Stephan", state="to ask", need="2027-04-01", hw="dream",
     calc="2 chambers × (8 X + 8 Y connectors) = 32, + 4 spares", fb_each=400, fb_basis="budget/items.py dreamcab: €400 each (placeholder, 250–550)",
     note="At n_TOF A, B and C used 1.5 m cables and D used 2 m. The FEUs must therefore sit within 1.5 m of the chambers on the LNL stand.",
     ask="Cable part number, and how many spares can come?")
item("tcm", "dream", "DREAM trigger and clock module (TCM)", qty=1, unit="module", how="borrow", org=CEA, frm="CEA Saclay, kept for MX17", who="Stephan",
     state="agreed", conf="kept for us", need="2027-04-01", hw="dream", note="Takes the trigger, gives the busy. One input port per FEU.")
item("tcm_links", "dream", "TCM ↔ FEU links", spec="Ethernet (RJ45) patch cables, short: the FEUs and the TCM sit in one crate", qty=4, unit="cables", how="borrow", org=CEA,
     frm="CEA Saclay, with the FEUs", who="Stephan", state="to ask", need="2027-04-01", hw="dream", calc="1 per FEU × 4", fb_each=5,
     fb_basis="a Cat6 patch cable, ~€5",
     note="Trigger and clock to each FEU. They are plain Ethernet cables and come with the FEUs (Dylan, 8 Dec), so they are asked for with the FEU loan.")
item("feu_crate", "dream", "FEU housing / the large NIM module kept with DREAM", qty=1, unit="crate", how="borrow", org=CEA, frm="CEA Saclay, kept for MX17",
     who="Stephan", state="agreed", conf="kept for us", need="2027-04-01", hw="dream",
     note="Kept at CEA with the TCM, in the DREAM rack. The rack also has its own NIM bin (item 'NIM bin of the DREAM rack').")
item("busy", "dream", "LEMO connector on the TCM busy output", spec="LEMO 00 panel socket, soldered on", qty=1, unit="connector", how="make", org=MAKE,
     frm="our own work", who="Dylan", state="to make", need="2027-04-30", hw="busy", lump=(15, 5, 40), pconf="guess", basis="one connector",
     note="The TCM has a busy signal but no connector. The busy vetoes the trigger so that DREAM and the digitizer record the same events.",
     ask="Level, polarity and delay of the busy: to measure on the bench (test T2).")
item("pc", "dream", "DAQ PC (DREAM and run control)", spec="CEA's MX17 PC (Dell OptiPlex 7060 MT); Dylan's 10 GbE card goes in it (next line)",
     qty=1, unit="PC", how="borrow", org=CEA, frm="CEA Saclay, kept for MX17", who="Stephan", state="agreed", conf="agreed", need="2027-04-01", hw="pc",
     fb=4000, fb_basis="budget/items.py daqpc: €2–6k", note="Runs DREAM and the run control, as at n_TOF.",
     ask="How is a PC registered on the LNL network?")
item("dream_netcard", "dream", "DREAM network card (rack unit)", spec="the network unit just under the FEU crate in the DREAM rack",
     qty=1, unit="unit", how="borrow", org=CEA, frm="CEA Saclay, in the DREAM rack kept for MX17", who="Stephan", state="agreed", conf="kept for us",
     need="2027-04-01", hw="dream", note="The FEUs and the TCM plug into it; it comes with the DREAM rack (Dylan, 8 Dec).")
item("dream_netcab", "dream", "DREAM rack network cables", spec="Ethernet patch cables inside the rack: FEU → network card, TCM → network card",
     qty=5, unit="cables", how="borrow", org=CEA, frm="CEA Saclay, with the DREAM rack", who="Stephan", state="to ask", need="2027-04-01", hw="dream",
     calc="4 FEUs + 1 TCM, each to the network card. The 4 TCM ↔ FEU links are the item above", fb_each=5, fb_basis="a Cat6 patch cable, ~€5",
     note="Dylan, 8 Dec: 4 cables from the FEUs to the TCM, 4 from the FEUs to the network card and 1 from the TCM to the network card, all with the "
          "DREAM rack and the FEUs.")
item("nic", "dream", "10 GbE network card for the DAQ PC", spec="TP-Link TX401, PCIe ×4, 10GBASE-T (RJ45), Aquantia AQC113",
     qty=1, unit="card", how="have", org=MX17, frm="Dylan's own", who="Dylan", state="in hand", need="2027-04-01", hw="switch",
     note="Dylan's own card (Dylan, 8 Dec), fitted in the DAQ PC at n_TOF on 22 July 2026 for the raw DREAM data "
          "(nTof_x17_DAQ docs/network_upgrade_10g/). Dylan brings it to LNL with his switch; a Cat6a cable joins it to the switch.")
item("daq_disks", "dream", "Data disks for the DAQ PC (local buffer)", spec="2 × 1 TB internal drives (3.5″ HDD or 2.5″ SATA SSD), SATA, for the DAQ PC",
     qty=2, unit="disks", how="buy", org=BUY, frm="to order", who="Dylan", state="to order", need="2027-04-01", hw="pc",
     each=(60, 45, 90), pconf="guess", basis="1 TB internal drive, ~€45 (HDD) to ~€90 (SSD), no quote yet",
     note="A local buffer for the raw data before it goes to the n_TOF EOS space (Dylan, 18 Dec 2026, from the 'Computer storage' note item).",
     ask="Free drive bays and SATA ports in the OptiPlex 7060 MT? Which EOS space takes the data at LNL?")
item("daq_desk", "dream", "Desk, monitors, keyboard and chair for the DAQ PC", spec="a table ~1.6 × 0.8 m, two monitors, keyboard and mouse, a chair; a few metres from the racks",
     qty=1, unit="desk", how="borrow", org=LNL, frm="LNL", who="Pierfrancesco", state="to ask", need="2027-06-01", hw="", fb=500,
     fb_basis="two 24″ monitors ~€150 each + keyboard and mouse ~€50 + a folding table ~€150 (guess)",
     note="As at n_TOF, the PC sits away from the set-up on its own table, joined to the rack's switch by one network cable. The shifter works there.",
     ask="Is there a desk at the line end, or does the PC go to a control room? How long is the network run?")

# ==============================================================================================
# 3. SiPM walls
item("walls", "walls", "SiPM walls", spec="20 EJ-212 bars 3 × 26 × 500 mm each, SiPM arrays at both ends; all 20 bars read (16 at n_TOF)",
     qty=2, unit="walls", how="borrow", org=INFN, frm="INFN (bars bought by INFN Torino)", who="Pierfrancesco", state="agreed", conf="agreed",
     need="2027-04-01", hw="walls", calc="1 wall per arm × 2, of the 4 that exist. They come in the n_TOF frame, which comes assembled (Dylan, 10 Dec 2026); the bars of the 2 spare walls probably come out first, with the wall planes left in the frame, or else they stay and are not read out (Dylan, 10 Dec)",
     note="The trigger and the time of flight between the arms. Pierfrancesco confirmed on 18 Nov that they can be used. All 20 bars are read "
          "(Dylan, 8 Dec), with 2 boards at each end of the bars: with the wall-only PAIR trigger this gives about 7 times the X17 pairs of the old "
          "trigger, against 5 times with 16 bars (toy estimate, fresh_look/FRESH_LOOK.md §5.1).",
     ask="Working assumption (Dylan, 10 Dec 2026): the 4 walls are still in the n_TOF frame and come with it. Can the bars of the 2 spare walls be taken out without opening the box (the wall planes stay, they hold the posts and the chamber holders)? Do the 4 bars that were not read at n_TOF have their SiPM arrays and micro-coax connected?")
item("wall_boards", "walls", "Wall summing boards (INFN Milano \"SiPM gamma-flash recovery\")",
     spec="12 bar-end inputs (2 micro-coax each) summed in 3 groups of 4 bars: LEMO OUT1–OUT3, a LEMO input for the bias (70 V max, not an output) and an ENABLE input (TTL); needs +12 V; "
          "2 boards at each end of the bars give the 5 segments × 2 ends = 10 LEMO outputs per wall",
     qty=8, unit="boards", how="borrow", org=INFN, frm="INFN, with the walls (n_TOF had 12)", who="Pierfrancesco", state="agreed", conf="agreed", need="2027-04-01",
     hw="walls", calc="2 boards per end × 2 ends × 2 walls. n_TOF had 12 on its 4 walls, so the 8 exist",
     note="Read from Dylan's photos of 17 Jul 2026 at n_TOF and the n_TOF data. Each board sums 4 bar ends per output, 3 outputs per board. At n_TOF "
          "every wall gave 8 channels (4 segments of 4 bars, top and bottom: detn pairs (1,2)…(7,8), 32 channels for 4 walls, 16 bars per wall). Two walls "
          "had 2 boards at each end and two had 1; as Dylan recalls it, the second board of a 2-board wall also took one output of the neighbouring wall. A LEMO T "
          "sat on each output, on the board (Dylan, 8 Dec: the splitters go on the detectors). The ENABLE input blanked the SiPMs for 1 µs at the "
          "γ flash (an inverted TTL from N1081B M6.C); at LNL there is no flash, so ENABLE stays unplugged: open = on, 0 V or a 50 Ω terminator = blanked. "
          "Schematic from Ciro (15 Dec 2026), explained in MX17_Documentation/sipm_wall/summing_board/README.md.",
     ask="The KiCad project or Gerber files, in case we need more boards? The SiPM model?")
item("wall_lv", "walls", "+12 V supply for the wall summing boards", spec="12 V (not above), 0.5 A", qty=1, unit="supply", how="borrow", org=INFN, frm="INFN, with the walls",
     who="Pierfrancesco", state="to ask", need="2027-03-01", hw="walls", calc="8 boards × ~30 mA = ~0.25 A (estimate from the schematic); one supply, chained from board to board",
     note="The boards need +12 V besides the bias, and no ±6 V (Ciro's schematic, 15 Dec 2026, MX17_Documentation/sipm_wall/summing_board/README.md).",
     ask="Which supply fed the boards at n_TOF (the rented TTi TSX3510P?), and can it or a small bench supply come to LNL?")
item("wall_bias", "walls", "SiPM bias supply", spec="~54 V, ~0.2 mA per wall, stable", qty=1, unit="supply", how="borrow", org=INFN, frm="INFN Roma (lent it for n_TOF)",
     who="Pierfrancesco", state="to ask", conf="likely", need="2027-03-01", hw="walls", calc="one supply feeds both walls (2 × ~0.2 mA)",
     fb=750, fb_basis="EA-PS 3080-05 C, €700–1,000 (budget/items.py lvsipm)",
     note="Pierfrancesco (budget page, 21 Oct): the supply came from Rome and can probably be had again.", ask="Which supply was it, and can Rome lend it for February–July 2027?")
item("wall_bias_cab", "walls", "Bias cables, supply to wall", spec="connector not written down", qty=3, unit="cables", how="borrow", org=INFN, frm="INFN, with the walls",
     who="Pierfrancesco", state="to ask", need="2027-03-01", hw="walls", calc="1 per wall × 2, + 1 spare",
     note="On the photos each board has its own power lead (red and black, on a 2-pin connector at its corner).",
     ask="Connector type and length? One cable per wall, chained from board to board, or one per board (4 per wall)?")
item("wall_support", "walls", "Support sheet under the bars", spec="foam, or a 0.5 mm Al or CFRP skin", qty=2, unit="sheets", how="make", org=MAKE, frm="LNL workshop or us",
     who="Dylan / Pierfrancesco", state="to decide", need="2027-06-01", hw="walls", lump=(250, 100, 400), pconf="guess", basis="no quote",
     calc="1 per wall", note="For the cosmic week the arms are one above the other and the bars lie flat. A bar held only at its ends sags 0.9–4.4 mm "
     "(x17_facility_search mechanics/BRAINSTORM.md §3.2).", ask="How are the bars held in their enclosure now?")


# ==============================================================================================
# 4. Energy detectors and PMTs
item("plast", "calo", "Small plastic scintillators", spec="20 × 30 × 2 cm PVT, wrapped, with their light guides", qty={P: NPL}, unit="plastics", how="borrow", org=INFN,
     frm="INFN", who="Pierfrancesco", state="agreed", conf="agreed", need="2027-04-01", hw="plast", only="small plastics only",
     calc=f"{PLAST_ARM} per arm × 2 arms, of the 8 that exist",
     note=f"The energy behind the walls (the PAIR trigger is the walls alone since 4 Dec) and the SINGLE leg. Each bar's light guide and PMT are on a 20 cm "
          f"(short) edge (Dylan, 7 Dec). {PLAST_ARM} per arm, as a 2 × 2 turned so that the guides leave sideways: 60 × 40 cm per arm, "
          "×3.2 the pairs with an energy on both legs against n_TOF's 2 per arm and ×0.28 the days (toy; 3 per arm: ×1.8, ×0.49; "
          "slot1_feasibility/PLASTICS_COUNT.md). Not needed if the liquid calorimeter takes their place.")
item("pmt2", "calo", "2″ PMTs with bases", spec="fast 2″ tubes, negative HV, 1.2–1.5 kV at n_TOF; model not written down", qty={P: NPL, L2: 8}, unit="PMTs", how="borrow", org=INFN,
     frm="the lender of the n_TOF plastics' PMTs", who="Pierfrancesco", state="to find", need="2027-04-01", hw="pmt",
     calc=f"small plastics: 1 per plastic × {NPL}. Liquid: 2 bars × 2 ends × 2 arms = 8. Two of them are needed by mid-February for the prototype bar",
     fb_each=2200, fb_basis="x17_facility_search trigger_scint/costs.py: €1,600–3,000 per 2″ tube with divider (model, no quote)",
     note="The 8 tubes of the n_TOF plastics went back to their lender. Pierfrancesco (budget page, 16 Oct): they can be borrowed again.",
     ask="Who is the lender, which model are the tubes, and do bases, mu-metal shields and HV come with them?")
item("pmt3", "calo", "3″ PMTs with bases and mu-metal", spec="R6091 or ET 9305 class", qty={L3: 12}, unit="PMTs", how="buy", org=BUY, frm="Hamamatsu or ET Enterprises",
     who="Dylan / Pierfrancesco", state="to decide", need="2027-04-01", hw="pmt", only="3 bars per arm only", each=(3300, 2300, 4300), pconf="estimate",
     basis="trigger_scint/costs.py PMT 3″ (model, no quote)", calc="3 bars × 2 ends × 2 arms = 12",
     note="About twice the light of the 2″ tubes (23 against 11 pe/MeV in the toy). The largest single cost of this set-up.",
     ask="Does anybody have 3″ tubes to lend? One is wanted for the prototype bench.")
item("liquid", "calo", "Liquid scintillator", spec="LAB-based, from the German JUNO group; 70 L exist", qty={L2: LIQ_TOT[2], L3: LIQ_TOT[3]}, unit="litres", how="have", org=LNL,
     frm="the n_TOF liquid (70 L, Pierfrancesco 26 Nov)", who="Pierfrancesco", state="to ask", need="2027-02-15", hw="ls",
     calc=f"two arms of {LIQ_FACE[2]:.0f} × {LIQ_FACE[2]:.0f} × 8 cm (2 bars, 2″ PMTs) = {LIQ_L[2]:.1f} L or {LIQ_FACE[3]:.0f} × {LIQ_FACE[3]:.0f} × 8 cm "
          f"(3 bars, 3″ PMTs) = {LIQ_L[3]:.1f} L{FRAME_NOTE}, + ~5 L for risers and filling losses, + {LIQ_PROTO:.1f} L for the prototype bar when it is an "
          "extra bar (2 bars per arm). Was 48.4 L for 55 cm faces before the arms moved into the n_TOF frame (7 Dec).",
     note=f"Just enough on paper: {LIQ_TOT[2]} L of the 70 L with 2 bars per arm. Two doubts: 16–26 L sat in the n_TOF cans since July and should not be reused, "
          "and the June handling procedure names plain LAB with no fluor. Without that liquid the prototype bar would have to be one of the arm bars.",
     ask="Where is the liquid, how much never sat in a can, was it kept dark and under nitrogen, and is it LAB + PPO + bis-MSB or plain LAB?")
item("fluor", "calo", "Fluors, only if the liquid is plain LAB", spec="PPO 2.5 g/L and bis-MSB 3 mg/L (JUNO recipe)", qty={L2: 1, L3: 1}, qty_txt=f"{2.5 * LIQ_TOT[2]:.0f} g + 0.2 g", unit="PPO + bis-MSB",
     how="buy", org=BUY, frm="chemical supplier, or the German group", who="Pierfrancesco", state="to decide", need="2027-04-01", hw="ls",
     calc=f"2.5 g/L × {LIQ_TOT[2]} L ≈ {2.5 * LIQ_TOT[2]:.0f} g of PPO; 3 mg/L × {LIQ_TOT[2]} L ≈ 0.2 g of bis-MSB", note="Plain LAB gives far less light. Not needed if the liquid already has its fluors.")
item("bars", "calo", "Acrylic bars for the liquid", spec=f"clear cast PMMA, polished, bonded; inside {LIQ_FACE[2] / 2:.1f} × {LIQ_FACE[2]:.0f} × 8 cm (2 per arm) or "
     f"{LIQ_FACE[3] / 3:.1f} × {LIQ_FACE[3]:.0f} × 8 cm (3 per arm); PMT window at each end, riser and fill port", qty={L2: 4, L3: 6}, unit="bars", how="make", org=LNL, frm="LNL workshop or a plastics supplier", who="Pierfrancesco",
     state="to make", need="2027-04-01", hw="ls", lump=(2500, 1000, 5000), pconf="guess", basis="no quote. Material alone is ~€250–450 (about 2 m² of 10 mm cast sheet); the rest is machining, polishing and bonding",
     calc=f"bars per arm × 2 arms; {LIQ_FACE[2]:.0f} × {LIQ_FACE[2]:.0f} × 8 cm (2 bars) or {LIQ_FACE[3]:.0f} × {LIQ_FACE[3]:.0f} × 8 cm (3 bars) of "
          f"liquid per arm{FRAME_NOTE}: " + ("the planned 55 × 55 cm, moved out so that the PMTs pass the n_TOF frame's corner posts and enlarged to keep "
          "the same angle (mechanics/STAND_REUSE.md §3)" if LIQ_MOVED else "the planned 55 × 55 cm. With the n_TOF frame from the CAD of the arms "
          "(10 Dec 2026) the PMTs pass outside the frame's corner posts with the liquid where planned (mechanics/STAND_REUSE.md §3)"),
     note="Clear walls keep the light by total internal reflection: the n_TOF cans (aluminium liner, one PMT) collected about 1 pe/MeV (liquid/LIQUID_PLAN.md).",
     ask="Who builds, bonds and leak-tests them? Front wall 10 mm (LIQUID_PLAN) or 3 mm (the newer Geant4 study in nTof_x17/ntof_liquid_study says a 10 mm wall stops most 3 MeV electrons)?")
_WR = {L2: 2.3 * (LIQ_FACE[2] / 58) ** 2, L3: 2.2 * (LIQ_FACE[3] / 60) ** 2}   # m²: 2.3 / 2.2 m² for 58 / 60 cm faces, by area
item("wrap", "calo", "Wrap for the bars", spec="Tyvek or ESR reflector outside an air gap, then black film", qty={k: round(v, 1) for k, v in _WR.items()}, unit="m²", how="buy", org=BUY, frm="to order",
     who="Dylan", state="to order", need="2027-02-15", hw="ls", lump={k: (int(round(150 * v, -1)), int(round(60 * v, -1)), int(round(300 * v, -1))) for k, v in _WR.items()}, pconf="estimate",
     basis="trigger_scint/costs.py: €60–300 per m², reflector and black film",
     calc=f"the outer area of the bars ({LIQ_FACE[2]:.0f} or {LIQ_FACE[3]:.0f} cm faces), plus the prototype bar with 2 bars per arm")
item("housing", "calo", "Light-tight housing for the bars and PMTs", spec="one box per arm around the bars; the PMTs stay outside it, sealed at their windows", qty={L2: 2, L3: 2}, unit="boxes", how="make",
     org=MAKE, frm="LNL workshop or us", who="Dylan / Pierfrancesco", state="to make", need="2027-04-01", hw="ls", each=(800, 300, 2000), pconf="estimate",
     basis="trigger_scint/costs.py: €300–2,000 per housing", calc="1 per arm × 2", note="The PMTs stick out 20–25 cm at both ends and pass just outside the n_TOF frame's corner posts, so a box around "
     "them would hit the posts. The liquid holder carries the PMTs, so that no PMT hangs on a glued acrylic joint.")
item("grease", "calo", "Optical grease", spec="EJ-550, 150 g tube", qty={L2: 1, L3: 1}, unit="tube", how="buy", org=BUY, frm="TNE (Eljen in Italy); INFN Torino may have some left",
     who="Pierfrancesco", state="to ask", need="2027-02-15", hw="ls", lump=(590, 0, 600), pconf="quote", basis="TNE offer 00200-A/2026: €440 + €150 shipping",
     calc="one tube covers 8–14 PMT couplings and the bench", ask="Is there grease left from the wall bars in Torino?")
item("n2kit", "calo", "Nitrogen bubbling kit", spec="N₂ bottle, regulator, PTFE line, frit", qty={L2: 1, L3: 1}, unit="kit", how="buy", org=LNL, frm="LNL for the nitrogen; the rest to order",
     who="Pierfrancesco", state="to ask", need="2027-05-01", hw="ls", lump=(350, 200, 500), pconf="guess", basis="no quote",
     note="Bubbling nitrogen removes the oxygen before filling: about 11 % more light (LIQUID_PLAN §7.5).", ask="Is nitrogen available in the lab where the bars are filled?")
item("fillkit", "calo", "Filling kit and storage containers", spec="pump or funnel, PTFE or FEP tubing, sealed dark containers", qty={L2: 1, L3: 1}, unit="kit", how="buy", org=BUY, frm="to order",
     who="Pierfrancesco / Dylan", state="to order", need="2027-05-01", hw="ls", lump=(250, 100, 400), pconf="guess", basis="no quote", ask="In what containers is the liquid now?")
item("trays", "calo", "Retention trays", spec="sized for one arm's 27–29 L, on the floor between the trestles", qty={L2: 3, L3: 3}, unit="trays", how="buy", org=BUY, frm="to order or make", who="Dylan",
     state="to order", need="2027-05-01", hw="ls", each=(200, 100, 300), pconf="guess", basis="no quote", calc="1 under each arm + 1 for the bench",
     note="A leak would drip onto the target, the lower arm and the electronics.", ask="LNL rule for ~50 L of LAB in a laboratory and in the hall?")

# ==============================================================================================
# 8. High and low voltage  (the wall bias is with the walls)
item("hv_mm", "power", "HV channels for the Micromegas", spec="2 negative to ≥ 1.2 kV (drift), 2 positive to ≤ 0.8 kV (resistive strips); µA read-back; CAEN, for caen_hv_py",
     qty=4, unit="channels", how="borrow", org=LNL, frm="LNL pool (a CAEN unit)", who="Pierfrancesco", state="to ask", need="2027-04-01", hw="hv",
     calc="2 chambers × (1 drift + 1 resist) = 4. The mesh is at ground (n_TOF run config)", fb=6260,
     fb_basis="CAEN DT1471ET, 4 channels, offer 26OFC.01101; or rent an N1470 from the CERN pool at 43 CHF/month",
     note="The drift needs 1000–1200 V in the new premixes. The plan said '≤ 600 V, drift + mesh', which was wrong on both points.",
     ask="Which HV unit does LNL have: model, number of channels, polarity per channel, connector?")
item("hv_pmt", "power", "HV channels for the PMTs", spec="negative, up to 2 kV, ≥ 250 µA", qty={P: NPL + 1, L2: 9, L3: 13}, unit="channels", how="borrow", org=LNL, frm="LNL pool, or with the PMTs",
     who="Pierfrancesco", state="to ask", need="2027-04-01", hw="hv", calc=f"1 per PMT ({NPL}, 8 or 12) + 1 for the γ monitor",
     fb={P: 4780 * -(-(NPL + 1) // 4), L2: 14340, L3: 19120}, fb_basis=f"CAEN N1470 (4 channels) €4,780 each, offer 26OFC.01101: {-(-(NPL + 1) // 4)}, 3 or 4 units. Renting them from the CERN pool costs 43 CHF/month each",
     note="Two channels are needed by mid-February for the prototype bar.", ask="Does the PMT lender also lend the HV? How many free negative channels does LNL have?")
item("shv_mm", "power", "SHV cables for the Micromegas", spec="SHV–SHV, ~10 m (the length depends on the rack position); the chamber end is the printed SHV box with 2 SHV sockets (CEA CAD v1.3)",
     qty=6, unit="cables", how="borrow", org=LNL, frm="Pierfrancesco's own cables", who="Pierfrancesco", state="to ask", conf="likely", need="2027-04-01", hw="hv",
     calc="2 per chamber (drift, resistive strips; the mesh is at ground) × 2 chambers = 4, + 2 spares. Counted in the Cabling tab (high voltage)",
     fb_each=64, fb_basis="SHV–SHV RG58 10 m, €64 (DigiKey, budget/quotes/catalog_2026-10-30.md)",
     note="Pierfrancesco (budget page, 21 Oct): the SHV cables used with DREAM are his.", ask="Is the HV filter in the chambers' SHV box still fitted?")
item("shv_pmt", "power", "SHV cables for the PMTs", spec="SHV–SHV, ~10 m", qty={P: NPL + 2, L2: 10, L3: 14}, unit="cables", how="borrow", org=LNL, frm="LNL", who="Pierfrancesco",
     state="to ask", conf="likely", need="2027-04-01", hw="hv", calc=f"1 per PMT ({NPL}, 8 or 12) + 1 for the γ monitor + 1 spare. Counted in the Cabling tab (high voltage)", fb_each=64,
     fb_basis="SHV–SHV RG58 10 m, €64 (catalogue)",
     note="Pierfrancesco (21 Oct): 'the other [cables] can be found'. The PMT bases take SHV (Dylan, 8 Dec).")
item("lv", "power", "Low-voltage supply for DREAM", spec="Delta Elektronika SM 15-100, 0–15 V / 100 A, run at 5.4 V", qty=1, unit="supply", how="have", org=MX17,
     frm="Ours: found and tested by Dylan, 15 Dec 2026", who="Dylan", state="in hand", need="2027-04-01", hw="lv",
     calc="4 FEUs × ~5 A + TCM ~5 A ≈ 25 A",
     note="Same SM1500 family and ripple as the SM 35-45 rented at n_TOF. The 2-pin interlock CON A needs a wire link (plug to fit).",
     ask="Pedestal noise on the crate, compared with n_TOF at 5.4 V.")
item("lv_cab", "power", "DREAM low-voltage cables, supply to the FEUs and the TCM", spec="the LV leads on the DREAM rack, from the Delta supply to each FEU and to the TCM",
     qty=5, unit="cables", how="borrow", org=CEA, frm="CEA, on the DREAM rack (borrowed with the FEUs)", who="Stephan", state="to ask", need="2027-04-01", hw="lv",
     calc="4 FEUs + 1 TCM",
     note="These are the LV cables of the DREAM FEUs. They are on the DREAM rack and come with the FEU loan (Dylan, 8 Dec), so nothing is made or bought.")
item("mains", "power", "Mains distribution", spec="power strips and plug adapters for Italian sockets", qty=1, unit="set", how="buy", org=BUY, frm="to order", who="Dylan",
     state="to order", need="2027-06-01", hw="", lump=(100, 50, 200), pconf="guess", basis="no quote",
     calc="NIM bin, LV supply, HV, digitizers, PC, switch, logger: about 10 outlets", ask="Which sockets and how many circuits are there at the line end?")

# ==============================================================================================
# 9. Gas supply, table and lines
# The gas system of the test (Dylan, 7 Dec 2026): bottle - regulator on the bottle (borrowed from LNL) - 6 mm low-permeation
# tube - analog flow controller (borrowed from CEA Saclay) - gas sensor 1 - relief bubbler on a tee - chamber A - gas sensor 2 - chamber B - gas
# sensor 3 - oil bubbler (borrowed from CEA Saclay) - exhaust. The chambers are fed in series; the flow controller, the
# first sensor and the bubbler stand on a table next to the bottles. No dryer: most of the water comes in through the
# chambers' mylar windows (gas/GAS_STUDY.md §6, slow_control/SENSOR_OPTIONS.md §7.5), not through the lines.
# Optional upgrades (prio="upgrade", plan.py line "gasup"): a two-inlet change-over regulator, an electronic mass-flow
# controller (with its supply and a flush bypass), logged bottle gauges and parallel feeds. The relief bubbler on a tee of
# the supply line is needed (Dylan, 7 Dec, follow-up).
item("gas_run", "gas", "Premix bottles for the LNL run", spec="Ar/CO₂/iC₄H₁₀ 93/5/2, CERN store SCEM 61.03.05.309.8: 50 L at 107.5 bar, 5.5 m³, CHF 547; non-flammable",
     qty=2, unit="bottles", how="buy", org=STORE, frm="CERN gas store, shipped as ADR class 2.2; or an Italian supplier through LNL (not in the van, Dylan 7 Dec)", who="Dylan / LNL", state="to order",
     need="2027-06-01", hw="gas", lump=(1171, 1171, 1756), pconf="catalogue",
     basis="CERN store price (scrape of 29 Sep 2026; gas/GAS_STUDY.md §10): 2 × CHF 547 × 1.07; high 3 bottles. No supplier publishes a price for this mixture; "
           "Air Liquide Germany lists P10 (a simpler mixture) at €584 net per 50 L bottle, so the CERN store is likely the cheapest source",
     calc="4–10 L/h through the two chambers in series (B also gets A's water: the upper half of the range keeps it drier), "
          "× ~770 h of gas at LNL (14 June to mid-July) = 3–8 m³, + one day of flushing at 30 L/h (0.7 m³). "
          "Central 6 L/h: 5.3 m³ = 1 bottle in use + 1 to change to. High (10 L/h): 3 bottles",
     note="Gas fixed to Ar/CO₂/iC₄H₁₀ 93/5/2 for the budget (Dylan, 7 Dec 2026). The methane premix Ar/CH₄/CO₂ 93/5/2 holds 10 m³ for CHF 582 "
          "(half the price per m³). Cheaper backup (Dylan, 8 Dec; gas/COST_STUDY.md): Ar/CO₂ 93/7, CHF 169 for 7.5 m³ (€24/m³), or 92/8 at €6/m³; it drifts like 93/5/2 and lacks only the isobutane's quenching, so the bench test M5 tests it. The lead time is 35 working days: order by mid-April.",
     ask="May CERN-store bottles leave CERN, and is there a rental for the cylinder (the store page lists none)? Does LNL stock an argon premix?")
# A bottle of pure argon next to the premix (Dylan, 16 Dec 2026): to flush the chambers and the lines, and for other uses at the line.
item("gas_ar", "gas", "Pure argon bottle (flushing and utility)", spec="argon, 50 L at 200 bar, 10.6 m³; CERN store, CHF 77 (scrape of 29 Sep 2026)",
     qty=1, unit="bottle", how="buy", org=STORE, frm="CERN gas store; or an Italian supplier through LNL (not in the van)", who="Dylan / LNL", state="to order",
     need="2027-06-01", hw="gas", each=(82, 82, 160), pconf="catalogue",
     basis="CERN store price for pure argon, 50 L, 10.6 m³, CHF 77 × 1.07 (x17_facility_search budget/items.py gas, scrape of 29 Sep 2026); "
           "high: an Italian supplier with the cylinder rental (no quote)",
     calc="1 bottle: flushing both chambers and the lines at ~30 L/h uses ~0.7 m³ a day, so 10.6 m³ covers every flush of the run with plenty to spare",
     note="Added by Dylan on 16 Dec 2026, to flush the detectors and for other utility (purging lines, leak checks). "
          "It connects in place of a premix bottle, on its own regulator. Argon is cheap and inert, so the chambers are flushed with it "
          "before the premix goes in, which saves premix.",
     ask="Does LNL keep pure argon at the CN line? Then we only need the hose and a regulator.")
item("gas_reg", "gas", "Pressure regulators on the bottles", spec="two-stage, outlet ~1–2 bar to 6 mm tube; inlet W21.8 × 1/14″ left-hand (DIN 477 No. 1), as on the CERN-store premix bottle",
     qty=3, unit="regulators", how="borrow", org=LNL, frm="LNL", who="Pierfrancesco", state="to ask", need="2027-06-01", hw="gas",
     fb_each=564, fb_basis="HPT601, £490 (budget/items.py gas); a price reference only, since its UK BS 341 inlet does not fit the bottle",
     calc="1 on each premix bottle (when the bottle in use is empty, the line moves to the other bottle's regulator) + 1 on the pure argon bottle (16 Dec); "
          "the argon valve may differ from the premix valve",
     note="Assumed borrowed from LNL (Dylan, 7 Dec 2026). A two-inlet change-over regulator is an upgrade (gas_chg).",
     ask="Can LNL lend three regulators: two for the premix bottle valve (or for the valve of an Italian argon premix, if LNL supplies the gas) and one for pure argon?")
item("gas_chg", "gas", "Two-inlet change-over regulator", spec="manual or semi-automatic change-over for two inert-gas bottles: two inlets with high-pressure pigtails and check valves, one outlet at ~1–2 bar",
     qty=1, unit="regulator", how="buy", org=BUY, frm="to order", who="Dylan", state="to decide", prio="upgrade", need="2027-04-01", hw="gasup",
     lump=(1100, 700, 1800), pconf="estimate",
     basis="estimate, no quote: change-over regulators for inert gas ~€0.5–1.5k, + 2 pigtails with check valves at €90–250 each (guess)",
     note="Swaps to the full bottle with the gas flowing, so a bottle change lets no air into the line. Replaces the two borrowed regulators. "
          "The check valves stop the full bottle from venting through the empty side.")
item("gas_gauge", "gas", "Logged bottle-pressure gauges", spec="WIKA A-10, 0–250 bar", qty=2, unit="gauges", how="buy", org=BUY, frm="to order", who="Dylan", state="to decide",
     prio="upgrade", need="2027-04-01", hw="gasup", each=(200, 140, 260), pconf="catalogue", basis="x17_facility_search slow_control/SENSOR_OPTIONS.md §3.4", calc="1 per bottle",
     note="Upgrade: the regulators' own dials are read by eye; these log the consumption and the time to change a bottle.")
item("gas_flow", "gas", "Analog flow controller", spec="needle valve and flowmeter (rotameter class), free-standing; ~2–10 L/h of the premix",
     qty=1, unit="controller", how="borrow", org=CEA, frm="CEA Saclay", who="Stephan", state="to ask", need="2027-06-01", hw="gas",
     fb_each=164, fb_basis="rotameter €114 (budget/items.py gas) + needle valve",
     note="Sets the total flow, which goes through both chambers in series. It is read by eye; the gas sensors log the flow. "
          "An electronic mass-flow controller is an upgrade (gas_mfc).",
     ask="Which flowmeter is it (range, calibrated for which gas)? Does its range reach ~30 L/h for the flush? Can it travel to LNL for June–July?")
item("gas_mfc", "gas", "Electronic mass-flow controller", spec="0–200 mL/min (0–12 L/h), argon premix; Vögtlin red-y, Sensirion SFC5500 or Alicat", qty=1, unit="controller", how="buy", org=BUY,
     frm="to order", who="Dylan", state="to decide", prio="upgrade", need="2027-04-01", hw="gasup", lump=(1200, 800, 2000), pconf="estimate", basis="slow_control/GAS_PANEL.md §6.1",
     note="A very nice upgrade (Dylan, 7 Dec): it holds and logs the flow, and the flow can be changed from the PC. The n_TOF controllers belonged to "
          "the CERN gas group and cannot come.", ask="Does LNL have a flow controller to lend?")
item("gas_mfcpsu", "gas", "Supply and readout cable of the flow controller", spec="24 V DC supply and an RS-485 (or USB) cable to the sensor logger", qty=1, unit="set",
     how="buy", org=BUY, frm="to order", who="Dylan", state="to decide", prio="upgrade", need="2027-04-01", hw="gasup", lump=(60, 30, 100), pconf="guess", basis="no quote",
     note="Only with the electronic flow controller.")
item("gas_bypass", "gas", "Flushing bypass", spec="needle valve + 0–60 L/h rotameter around the flow controller", qty=1, unit="set", how="buy", org=BUY, frm="to order", who="Dylan",
     state="to decide", prio="upgrade", need="2027-04-01", hw="gasup", lump=(150, 100, 200), pconf="estimate", basis="slow_control/GAS_PANEL.md §7",
     note="Only with the electronic flow controller, whose range ends at 12 L/h: it flushes at ~30 L/h after a chamber was open. "
          "The analog flowmeter can do the flush itself if its range reaches 30 L/h.")
item("gas_rota", "gas", "Parallel feeds: needle valve and rotameter per chamber", spec="rotameter 0–10 L/h class; RS 198-2903 (the price basis) reads 6–72 L/h, too coarse for 2–5 L/h", qty=2, unit="sets",
     how="buy", org=BUY, frm="to order", who="Dylan", state="to decide", prio="upgrade", need="2027-04-01", hw="gasup", each=(164, 60, 200), pconf="catalogue",
     basis="rotameter €114 (budget/items.py gas) + needle valve", calc="1 per chamber",
     note="Upgrade: with parallel feeds each chamber gets fresh gas, so B no longer sees A's water. The test runs in series (Dylan, 7 Dec 2026): "
          "B then gets more water than A, which is also a good test of the sensors. The tube for parallel feeds is already in gas_tube.")
item("gas_relief", "gas", "Relief bubbler on the inlet", spec="a glass pot of oil on a tee of the supply line; the dip tube ~16 cm under the oil, so it opens at ~13 hPa; its outlet joins the exhaust",
     qty=1, unit="bubbler", how="buy", org=BUY, frm="to order or make", who="Dylan", state="to order", need="2027-04-01", hw="gas",
     lump=(100, 50, 150), pconf="estimate", basis="slow_control/SENSOR_OPTIONS.md §3.4: €50–150",
     calc="1, on the supply line before chamber A: in series it protects both chambers",
     note="Protects the glued mylar windows (Dylan, 7 Dec: needed). How it works: the supply line has a tee, and the side branch is a tube that dips "
          "into oil. In normal running the pressure in the line (a few hPa, set by the exhaust bubbler) cannot push the oil down the dip tube, so no gas "
          "goes this way. If a valve after the chambers is shut by mistake, the pressure rises until it equals the oil column (~1.2 cm of oil per hPa); "
          "the gas then pushes the oil out of the tube and bubbles through it to the exhaust, so the windows never see more than that.",
     ask="The dip depth comes from the largest overpressure the windows may take (asked under the windows). Can CEA lend one with the exhaust bubbler?")
item("gas_bubbler", "gas", "Oil bubbler on the exhaust", spec="analog oil bubbler, free-standing", qty=1, unit="bubbler", how="borrow", org=CEA, frm="CEA Saclay",
     who="Stephan", state="to ask", need="2027-06-01", hw="gas", fb_each=100, fb_basis="slow_control/SENSOR_OPTIONS.md §3.4: €50–150",
     note="Holds a few hPa of overpressure in the chambers (a dip tube 2–3 cm under the oil) and stops air from diffusing back up the exhaust. "
          "It also shows at a glance that gas flows. Its dip is shallower than the relief bubbler's, so the gas normally leaves here.",
     ask="Can the bubbler travel to LNL with the flow controller?")
item("gas_valves", "gas", "Chamber valves and inline filters", spec="a plastic inline filter and a plastic on/off valve on each inlet and each outlet, on a short tube",
     qty=8, unit="parts", how="have", org=MX17,
     frm="on the chambers at n_TOF; owner not written down", who="Dylan / Stephan", state="to find", need="2027-04-01", hw="gas", calc="2 chambers × (2 valves + 2 filters)",
     note="Dylan, 8 Dec: the inlet is just a tube with a plastic filter and a plastic on/off valve; the outlet is the same, with the gas sensor "
          "next to the chamber. The white plastic fittings show on the photo along the n_TOF beam (2 Jul 2026). The lines to them are the new "
          "aluminium-barrier tube (gas_tube).",
     ask="Do they stay with the chambers, or were they n_TOF line parts? Which fitting is on the chamber (6 mm or ¼″)?")
item("gas_tube", "gas", "Low-permeation tube, 6 mm", spec="Synflex 1300 type (aluminium barrier), 6 mm OD; enough for the final experiment", qty=100, unit="m", how="buy", org=BUY,
     frm="to order", who="Dylan", state="to order", need="2027-04-01", hw="gaslines", each=(2.7, 2.2, 4.5), pconf="catalogue",
     basis="~€2.7/m for the ¼″ size (slow_control/SENSOR_OPTIONS.md §8); high €4.5/m if the metric size costs more",
     calc="Bought once for the final experiment (slot 2: four chambers, fed in parallel): bottles to the table 2 × 3 m, table to each chamber and back "
          "4 × 2 × 8 m = 64 m, exhaust to the vent ~10 m: ~80 m, + 20 % = ~100 m. The test in series uses ~30 m of it: table → A 8 m, A → B 3 m, "
          "B → table 8 m, bottle to the table 3 m, the exhaust 5–10 m",
     note="All the lines in one size, 6 mm (Dylan, 7 Dec 2026), the size the gas sensors take. Also the exhaust after the bubbler. n_TOF and the SPS ran "
          "with ~1.5 % water, partly through the plastic lines.", ask="Distance from the bottles to the stand at the CN line? Which fitting is on the chambers?")
item("gas_fit", "gas", "Compression fittings, 6 mm", spec="brass compression fittings for 6 mm tube with tube inserts: unions, tees, adapters to the regulator and chamber ports",
     qty=25, unit="fittings", how="buy", org=BUY, frm="to order", who="Dylan", state="to order", need="2027-04-01", hw="gaslines", each=(8, 5, 12), pconf="catalogue",
     basis="€5–10 each (SENSOR_OPTIONS §8)",
     calc="2 regulators + flow controller 2 + chamber valves 4 + bubbler 2 + exhaust 1 + adapters and unions ~6 + spares ~8 = ~25. The gas sensors take 6 mm tube directly")
item("gas_leak", "gas", "Leak-test kit", spec="leak-detection spray; pressure-hold test with the chamber valves", qty=1, unit="kit", how="buy", org=BUY, frm="to order", who="Dylan",
     state="to order", need="2027-04-01", hw="gas", lump=(20, 10, 40), pconf="guess", basis="no quote", note="Leaks were the problem of the May 2026 test.")
item("gas_table", "gas", "Table for the gas", spec="a lab table ~1.2 × 0.6 m next to the bottles", qty=1, unit="table", how="borrow", org=LNL, frm="LNL",
     who="Pierfrancesco", state="to ask", need="2027-06-01", hw="gas",
     note="The flow controller, the first gas sensor and the bubbler are free-standing, so they stand on a table instead of a panel (Dylan, 7 Dec 2026).",
     ask="Is there a table we can use next to the bottles?")
item("gas_site", "gas", "Bottle stand, restraint and exhaust point in the hall", spec="chain or bracket for 2–3 bottles; a vent to the hall extraction", qty=1, unit="place", how="borrow", org=LNL,
     frm="LNL", who="Pierfrancesco", state="to ask", need="2027-06-01", hw="gas", note="Part of the gas safety file (task L2).",
     ask="What does LNL need for bottles in the hall: storage, exhaust, an oxygen-deficiency monitor?")

# ==============================================================================================
# 10. Slow control and sensors
item("sc_logger", "slow", "Sensor logger", spec="Raspberry Pi 5 with case, SSD, PoE and bus adapters", qty=1, unit="logger", how="buy", org=BUY, frm="to order", who="Dylan", state="to order",
     need="2027-03-01", hw="slow", lump=(250, 200, 300), pconf="catalogue", basis="slow_control/SENSOR_OPTIONS.md §4", note="One clock for all the sensors, synchronised to the DAQ PC.")
item("sc_cells", "slow", "Gas sensor modules", spec="our gas sensor module: water, pressure, temperature and flow of the gas in one small block, 6 mm tube in and out, "
     "read out over one RS-485 chain cable", qty=3, unit="modules", how="make", org=MAKE, frm="our own build: parts ordered through INFN, assembled by Dylan", who="Dylan",
     state="to make", need="2027-03-01", hw="slow", lump=(1150, 650, 1500), pconf="estimate",
     basis="the module's parts list (private repository gas_analyzer, 7 Dec 2026): ~€230 of parts per module (est. €170–300; the sensors and "
           "electronics are priced, the machined block and the boards are estimates) + ~€65 for the readout adapter, 24 V supply and chain cables, "
           "× 1.5 safety factor. Low: the parts with no margin",
     calc="1 at the start (after the flow controller) + 1 between the chambers (on A's outlet) + 1 at the end (on B's outlet) = 3. "
          "3 × €230 + €65 = €755, × 1.5 = ~€1,150",
     note="The water in the gas is the quantity that decides whether the chambers are stable. With the chambers in series, sensor 2 minus sensor 1 is the "
          "water that A adds and sensor 3 minus sensor 2 the water that B adds; the flow readings show a leak between them. B starts from A's water, so the "
          "chain is also a good test of the sensors (Dylan, 7 Dec). Used first in the bench test.",
     ask="The humidity chip must be checked in a gas with 5 % CO₂. A fourth module as a spare?")
item("sc_hall", "slow", "Hall temperature, humidity and pressure", spec="Yocto-Meteo-V2 (USB)", qty=2, unit="sensors", how="buy", org=BUY, frm="to order", who="Dylan", state="to order",
     prio="upgrade", need="2027-04-30", hw="slowup", each=(65, 60, 75), pconf="catalogue", basis="SENSOR_OPTIONS §3.1", note="The hall humidity drove the water in the gas at n_TOF.")
item("sc_pt100", "slow", "Chamber temperature", spec="Pt100, 4-wire, with a MAX31865 reader", qty=2, unit="sensors", how="buy", org=BUY, frm="to order", who="Dylan", state="to decide",
     prio="upgrade", need="2027-04-30", hw="slowup", each=(65, 55, 80), pconf="catalogue", basis="SENSOR_OPTIONS §3.1", calc="1 per chamber",
     note="Optional (Dylan, 7 Dec): not needed for the test. The gas sensors already read the temperature of the gas leaving each chamber.")
item("sc_o2", "slow", "Trace-oxygen cell", spec="galvanic cell that tolerates CO₂ (AII XLT-12-333 class), flow cell, amplifier", qty=1, unit="cell", how="buy", org=BUY, frm="to order",
     who="Dylan", state="to decide", prio="upgrade", need="2027-04-30", hw="slowup", lump=(1000, 800, 1200), pconf="estimate", basis="SENSOR_OPTIONS §3.3",
     note="200 ppm of oxygen attaches 22–46 % of the drifting electrons (GAS_STUDY §6). It also tells a leak from permeation.")
item("sc_ref", "slow", "Water reference", spec="home-made humidity generator (ice bath, diluted at a measured ratio)", qty=1, unit="set", how="make", org=MAKE, frm="our own build", who="Dylan",
     state="to make", prio="upgrade", need="2027-03-01", hw="slowup", lump=(200, 100, 300), pconf="estimate", basis="slow_control/GAS_PANEL.md §6.2", note="Anchors the scale of the SHT85 cells.")

# ==============================================================================================
# 11. Target and beam line
item("holder", "target", "Cu hemisphere target holder", spec="R 11 mm, 300 µm Cu, rim, on the grey tube flange", qty=1, unit="holder", how="borrow", org=LNL, frm="LNL, already built",
     who="Pierfrancesco", state="in hand", conf="agreed", need="2027-06-01", hw="holder", note="Backing, beam stop and current pick-up in one.", ask="Does it fit the end of the chosen CN line?")
item("films", "target", "Li target films", spec="metallic Li, 10–12 µm, pressed onto the Cu", qty=4, unit="films", how="make", org=LNL, frm="LNL CN target laboratory", who="Pierfrancesco",
     state="to make", need="2027-06-01", hw="tgt", calc="1 for the LiOH test week + 1 per week of beam + spares for a film found too thin on day 1: at least 4 (estimate)",
     note="Pierfrancesco (budget page, 21 Oct): made at LNL it is free.", ask="How many films, and can their thickness be mapped before the run (RBS, NRA, PIGE or weighing)?")
item("backings", "target", "Spare Cu hemispheres", spec="one backing per film, if a used one cannot be pressed again", qty=3, unit="holders", how="make", org=LNL, frm="LNL workshop",
     who="Pierfrancesco", state="to ask", need="2027-06-01", hw="tgt", calc="number of films − 1", ask="Does each film need its own Cu backing?")
item("transfer", "target", "Argon transfer container", spec="glovebox to beam line, without air", qty=1, unit="container", how="borrow", org=LNL, frm="LNL CN target laboratory",
     who="Pierfrancesco", state="to ask", need="2027-06-01", hw="tgt", note="Lithium turns into LiOH in air.")
item("line", "target", "CN beam-line end and floor space", spec="a −15°, 0° or +15° line; ~1.5 × 1.5 m of floor; beam height ~1.2 m", qty=1, unit="line", how="borrow", org=LNL,
     frm="LNL Accelerator Division", who="Pierfrancesco", state="to ask", need="2027-06-14", hw="line", note="Only the small-angle lines take the full current.",
     ask="Which line, and where do the racks and the control room sit (all cable lengths depend on it)?")
item("current", "target", "Target current integrator", spec="the insulated target is the Faraday cup", qty=1, unit="read-out", how="borrow", org=LNL, frm="LNL", who="Pierfrancesco",
     state="to ask", need="2027-06-01", hw="line", note="The γ yield per µC is the alarm for a film that is turning into LiOH.", ask="How is the current measured on a closed target, and is there electron suppression?")
item("pipe_stand", "target", "Beam-pipe support moved upstream", spec="from ~17 cm to ≥ 27 cm from the target (≥ ~50 cm with liquid bars along the beam)", qty=1, unit="support", how="make", org=LNL,
     frm="LNL workshop", who="Pierfrancesco", state="to ask", need="2027-06-01", hw="line", lump=(300, 100, 500), pconf="guess", basis="no quote",
     note="On the photographed line the pipe's floor stand goes through the lower arm (lnl/target/TARGET_OPTIONS.md §18).")
item("fastvalve", "target", "Fast-closing valve upstream of the target", spec="with its vacuum sensor", qty=1, unit="valve", how="borrow", org=LNL, frm="LNL Accelerator Division",
     who="Pierfrancesco", state="to ask", need="2027-06-01", hw="line", fb=7500, fb_basis="budget/items.py fastvalve: €5–10k (estimate)",
     note="The 300 µm target wall is the vacuum wall and the beam stop. A crack must not vent the accelerator.", ask="Does the CN line have a fast valve?")
item("gmon", "target", "γ-yield monitor", spec="Pierfrancesco's BaF₂, 2 cm thick, with its PMT; or a NaI(Tl) ≥ 3″ × 3″", qty=1, unit="detector", how="borrow", org=LNL, frm="Pierfrancesco",
     who="Pierfrancesco", state="to ask", need="2027-06-01", hw="gmon", note="Normalises every pair rate and gives the film thickness from the γ yield at 1.10 MeV and 441 keV.",
     ask="Diameter of the BaF₂ and its PMT, or the size of the NaI?")
item("gmon_mount", "target", "Mount for the γ monitor", spec="axis horizontal, ~20 cm from the target, fixed to the line and not to the arms", qty=1, unit="mount", how="make", org=MAKE,
     frm="LNL workshop or us", who="Dylan", state="to make", need="2027-06-01", hw="gmon", lump=(200, 100, 300), pconf="guess", basis="no quote",
     note="It must stay in place when the stand rolls.")
item("alcap", "target", "Lighter Al end piece", spec="Al ogive with a Cu liner, or a flat Al cap at 45°", qty=1, unit="holder", how="make", org=LNL, frm="LNL workshop", who="Pierfrancesco",
     state="to decide", prio="upgrade", need="2027-06-01", hw="", lump=(2000, 1000, 4000), pconf="estimate", basis="lnl/target/TARGET_REVIEW.md §4.8: €1–4k",
     note="In simulation it cuts the days to 3σ by about 7 (sim2arm/R10_AL_OGIVE.md).", ask="Can one exist before June 2027?")

# ==============================================================================================
# 12. Stand and mechanics
item("stand", "mech", "Two-arm stand: the n_TOF arm frame on its side, on a new base",
     spec="two opposite arms with their windows at ±204 mm from the beam (the n_TOF placement); two positions: arms left and right (beam) or top and bottom (cosmics), "
          "by turning the whole frame with the arms by 90° on its trestles (Dylan, 8 Dec; how it is lifted is to ask); beam at ~1.2 m; every support ≥ 27 cm from the target",
     qty=1, unit="stand", how="make", org=LNL, frm="the n_TOF frame as it is (assembled, with its 4 SiPM wall planes and its end squares) + two trestles of 45 × 45 profile built by us or the LNL workshop", who="Dylan / Pierfrancesco",
     state="to decide", need="2027-05-17", hw="stand", lump=(1300, 800, 3500), pconf="estimate",
     basis="mechanics/stand_reuse.py BOM (10 Dec 2026): the frame is reused as it is, with its own end squares (all profiles joined with L brackets, Dylan 10 Dec); "
           "new: two A-frame trestles of 45 × 45 profile, their brackets, levelling feet and Al saddle blocks, CHF ~1,210; 45 × 45 profile, brackets and plates guessed. "
           "High: a new profile frame and machined chamber brackets, if the n_TOF frame cannot come after all",
     calc="the n_TOF frame is reused (€0); the trestles and their fixings are bought",
     note="Dylan, 7 Dec 2026: reuse the n_TOF mechanics instead of a new rolling stand (the ring concept was €4k). Working assumption, Dylan 10 Dec 2026: the frame "
          "comes to LNL as it is, still assembled with its four SiPM wall planes. It is an aluminium profile box with four arm slots around the beam (CAD of the "
          "arms: 55 mm posts 68 cm over, 78 cm long) and its own end squares, all joined with L brackets. On its side the beam is horizontal, two opposite slots "
          "hold the arms and the other two keep their walls. Its long end points downstream, so that the short end clears the line's pumping branch. "
          "Concept and clash check: mechanics/STAND_REUSE.md.",
     ask="The profile of the end squares (55 mm as the posts?), and the frame's mass for the turn. Seismic and overhead-load rules at LNL?")
item("frames", "mech", "Holders for the liquid bars (30 × 30 profile, as the n_TOF liquid-cell holders)",
     spec="carry ~35 kg per arm (liquid + acrylic) and 4 PMTs, bolted to the outside of the frame's face", qty={L2: 2, L3: 2}, unit="holders", how="make", org=LNL,
     frm="the n_TOF Bosch 30 × 30 stock (order OC26-0450), recut by us or the LNL workshop", who="Dylan / Pierfrancesco", state="to decide", need="2027-05-17", hw="stand",
     each=(50, 0, 600), pconf="estimate",
     basis="mechanics/stand_reuse.py BOM (10 Dec): 2 rails, 2 cross bars, 4 stand-offs and 16 bracket sets per arm, all cut from the n_TOF stock (pieces of 600, 800 "
           "and 200 mm); ~€50 per arm of screws and nuts. Bought new at OC26-0450 prices: CHF ~200 per arm (if the stock is not found); high: 45 × 45 profile and machined plates",
     calc="1 per arm × 2",
     note=("The liquid sits just outside the frame: its PMTs must pass outside the frame's corner posts, so the liquid starts 1–5 cm further out than planned and "
           "its face grows to keep the same angle. " if LIQ_MOVED else
           "The liquid sits just outside the frame. With the frame from the CAD of the arms (10 Dec 2026: corner posts 68 cm over) its PMTs pass "
           "4 cm outside the corner posts with the liquid where planned (37.4 cm, 55 × 55 cm). ") +
          "The 30 × 30 profile and brackets come from the n_TOF stock of order OC26-0450 (all of it comes to LNL: Dylan's working assumption of 10 Dec 2026). "
          "Each arm weighs 40–45 kg; in the cosmic week one is overhead.")
item("plast_mount", "mech", "Mounts for the small plastics", spec=f"{PLAST_ARM} plastics behind each wall, a 2 × 2 with the guides and PMTs leaving sideways past the frame's corner posts" if PLAST_ARM == 4 else f"{PLAST_ARM} plastics behind each wall", qty={P: 2}, unit="sets", how="make", org=LNL, frm="the n_TOF Bosch 30 × 30 stock (order OC26-0450), cut by us or the LNL workshop", who="Dylan / Pierfrancesco",
     state="to decide", need="2027-05-17", hw="stand", only="small plastics only", lump=(50, 0, 300), pconf="estimate",
     basis="the profile and brackets from the n_TOF stock (all of it comes: Dylan, 10 Dec 2026), ~€25 per arm of screws and nuts; high: bought new at OC26-0450 prices",
     calc="1 set per arm × 2", note="Not designed yet. At n_TOF the plastics hung on holders of the same 30 × 30 profile, built on site (29–30 Jun 2026) with no drawing.")
item("survey", "mech", "Survey of the arms and the target", spec="in the final orientation and under load; target position under vacuum", qty=2, unit="surveys", how="borrow", org=LNL,
     frm="LNL survey service", who="Pierfrancesco", state="to ask", need="2027-06-20", hw="stand", calc="1 per orientation of the stand",
     note="The opening angle depends on where the arms are with respect to the target.", ask="Does LNL have a survey team or a laser tracker?")

# ==============================================================================================
# 13. Bench tests before the run
item("gas_bench", "bench", "Premix bottle for the CEA Saclay bench", spec="Ar/CO₂/iC₄H₁₀ 93/5/2 (5.5 m³, CHF 547), the same gas as the run", qty=1, unit="bottle", how="buy", org=STORE,
     frm="CERN gas store, or a French supplier through CEA", who="Dylan / Stephan", state="to order", need="2027-03-01", hw="gas", lump=(585, 585, 1171), pconf="catalogue",
     basis="CERN store price CHF 547 × 1.07 (gas/GAS_STUDY.md §10); high 2 bottles",
     calc="the drift-HV check (~1 week) + the cosmic bench (April–May) + the full chain (17 May–11 June) on one bottle: 5.5 m³ lasts ~1,400 h at 2 chambers × 2 L/h. "
          "Continuous flow from March to June (~2,400 h) would need a second bottle",
     note="Replaces the two bench bottles (one per candidate gas) and the separate cosmic-bench gas (Dylan, 7 Dec 2026). Chamber A on cosmics with the drift at 1000–1200 V "
          "(task M5), then the cosmic bench (M4) and the full chain (I1).",
     ask="Can CERN-store bottles go to Saclay, or does CEA order it from its own supplier? A regulator for this bottle at CEA?")
item("proto_bar", "bench", "Prototype acrylic bar", spec="18 × 55 × 8 cm (7.9 L), two PMTs", qty={L2: 1, L3: 1}, unit="bar", how="make", org=LNL, frm="as the production bars",
     who="Pierfrancesco", state="to make", need="2027-02-15", hw="ls", lump={L2: (550, 300, 800), L3: (0, 0, 0)}, pconf="guess", basis="no quote",
     note="Measures the light per MeV before the bars are built: target ≥ 10 pe/MeV with the two ends summed. With 3 bars per arm it becomes one of the six bars.")
item("bench_led", "bench", "LED pulser", spec="for the single-photoelectron amplitude", qty={L2: 1, L3: 1}, unit="pulser", how="borrow", org=LNL, frm="LNL", who="Pierfrancesco", state="to ask",
     need="2027-02-15", hw="ls", fb=300, fb_basis="guess, €100–500")
item("bench_cuvette", "bench", "Sample cell on a PMT", spec="small cuvette for a sample of each shipment and a fresh reference", qty={L2: 1, L3: 1}, unit="cell", how="make", org=LNL, frm="LNL laboratory",
     who="Pierfrancesco", state="to ask", need="2027-02-15", hw="ls", lump=(125, 50, 200), pconf="guess", basis="no quote",
     note="Light yield of each shipment against a reference, and the absorbance at 430 nm on a spectrophotometer (LNL or Padova).", ask="Who can supply a fresh reference sample?")
item("sources", "bench", "Radioactive check sources", spec="Cs-137 and Bi-207 (Compton edges)", qty=2, unit="sources", how="borrow", org=LNL, frm="LNL", who="Pierfrancesco", state="to ask",
     need="2027-02-15", hw="", note="Energy scale of the prototype bar, the plastics and the γ monitor.", ask="Who at LNL lends them, and what paperwork does radioprotection ask?")
item("scope", "bench", "Oscilloscope", spec="≥ 500 MHz, 4 channels", qty=1, unit="scope", how="borrow", org=LNL, frm="LNL", who="Pierfrancesco", state="to ask", need="2027-02-15", hw="",
     note="For the bench, and at the beam line for the trigger timing.")

# ==============================================================================================
# 14. Shipping, safety and consumables
item("ship", "log", "Transport to LNL and back: CEA shuttle to CERN, then two van trips driven by Dylan",
     spec="CEA's Saclay → CERN shuttle (2 shipments out, 2 back); an automatic van (under 2 m tall) hired near LNL for two 2–3-day round trips LNL ↔ CERN",
     qty=1, unit="4 shipments + 2 trips", how="buy", org=BUY, frm="CEA shuttle + van hire in Padova (or an LNL / INFN van: ask)", who="Dylan", state="to decide", need="2027-06-01", hw="ship",
     lump=(2200, 1600, 3000), pconf="estimate",
     calc="Load (Dylan, 7 Dec): the DREAM rack (~60 × 80 × 103 cm on castors, scaled from the n_TOF photos), Micromegas A and B, the n_TOF frame and "
          "trestles from CERN, the LV supply, the N1081Bs and the other NIM modules, the LEMO cables and many small items. "
          "Roughly 3 m³ packed (estimate, no packing list yet), so an 8–9 m³ van holds it with margin; the rack stands upright. "
          "Shuttle Saclay ↔ CERN (Dylan, 8 Dec): ~€100 a shipment, two shipments each way (the DREAM rack; the PC, chambers and the rest) ≈ €400. "
          "Each van round trip LNL → CERN → LNL (one night near CERN): hire 2–3 days, automatic, with the cross-border fee ~€320 (220–500; "
          "Padova vans ~€95–137 a day on aggregators, Dec 2026); diesel 1,240 km at ~8.5 L/100 km and €1.85/L ≈ €195; tolls for class 1 (under 2 m): "
          "Italian motorways ~€47 each way, Mont Blanc return ticket ~€90, French A40 ~€12 each way ≈ €210; night and meals ≈ €180. "
          "≈ €880 a trip, two trips (out in mid-June, back after the beam in July) ≈ €1,760. Total ≈ €2,200. "
          "Low €1,600: an LNL or INFN van (fuel, tolls and nights only). High €3,000: a dearer hire with a km limit, or a van over 2 m (Mont Blanc class 2).",
     basis="estimate, no quote: Kayak/Momondo van rates in Padova (Dec 2026); the shuttle price from Dylan (8 Dec). budget/items.py transport: a pallet France → Italy €134 (the carrier alternative)",
     note="Dylan's plan (8 Dec): CEA's shuttle takes everything to CERN in two shipments; Dylan hires a van near LNL, drives to CERN, sleeps there, loads "
          "the CEA and CERN items and drives back; after the run the same trip the other way, and the shuttle returns the CEA items to Saclay. "
          "No car is needed at LNL during the run (Dylan, 8 Dec). The gas bottles do not ride in the van. "
          "Load at Prévessin (France) if possible: the CEA items then never enter Switzerland, and the route Mont Blanc → Prévessin stays in France. "
          "Own-account transport by a non-professional driver is exempt from the EU tachograph rule for 2.5–3.5 t vans (1 Jul 2026), so a B licence is enough. "
          "The hire insurance does not cover the load. "
          "Replaces the 7 Dec plan (one van hired in France for ~5 weeks, Saclay → CERN → LNL and back, ≈ €2.4k). "
          "Pierfrancesco (21 Oct): LNL has a carrier, but its prices are high; (8 Dec) with an INFN contract Dylan can in principle rent a van and drive it.",
     ask="Can LNL / INFN lend a van for two 2-day trips to CERN? If not, may Dylan hire one on his INFN mission, and who insures the load? "
         "Can the CEA shuttle deliver to and collect from Prévessin, and on which dates? Where do the shipments wait at CERN? Who helps load the DREAM rack at each end?")
item("mission_cea", "log", "Stephan's mission to LNL, paid by INFN", spec="two trips by plane: installation (13–18 Jun 2027) and the beam with the teardown (4–17 Jul 2027)",
     qty=1, unit="mission, 20 days", how="buy", org=LNL, frm="INFN mission funds (which fund: ask)", who="Pierfrancesco / Stephan", state="to ask", need="2027-05-01", hw="mission",
     lump=(3600, 2600, 5600), pconf="estimate",
     calc="Trip 1: fly in 13 Jun, install 14–18 Jun, fly home 18 Jun: 6 days, 5 nights. "
          "Trip 2: fly in 4 Jul, 9 beam days (5–15 Jul), pack 16 Jul, fly home 17 Jul: 14 days, 13 nights. "
          "Meals 20 days × €61.10 (two meals, Italian research-institute cap for researcher grade) ≈ €1,200; "
          "lodging 18 nights × ~€90 ≈ €1,600; four one-way flights Venice ↔ Paris with the train and bus to the airports, 4 × ~€200 = €800. Total ≈ €3,600. "
          "Low €2,600: 18 days, the LNL guest house or a B&B at ~€60 and flights at ~€150. High €5,600: he stays the whole time (13 Jun – 17 Jul, 35 days, 34 nights, two flights).",
     basis="estimate. Meal cap €30.55 per meal, €61.10 for two (INAF and university mission rules; INFN's own rule not checked). Legnaro rooms €50–150 a night (booking sites, 7 Dec 2026)",
     note="Dylan (7 Dec): assume Stephan comes to run the Micromegas and DREAM, and INFN pays his mission. Dylan drives the van between CERN and LNL, so Stephan flies. "
          "He is not counted for the two weeks of cosmic commissioning (21 Jun – 2 Jul); staying through them is the high end.",
     ask="Which INFN fund pays, and does INFN reimburse documented costs (hotel, two meals a day) or a flat daily allowance? Has the LNL guest house rooms in June–July?")
item("customs", "log", "Export papers for the CERN items", spec="CERN to Italy crosses the Swiss border", qty=1, unit="file", how="make", org=MAKE, frm="our own paperwork, with CERN logistics",
     who="Dylan", state="to ask", need="2027-05-15", hw="ship", note="Pool modules, the LV supply and n_TOF's cables leave CERN for about two months.",
     ask="What does CERN need for rented and borrowed equipment to go to Italy and come back?")
item("insurance", "log", "Insurance of the borrowed equipment", spec="DREAM is valued at ~€72k for the full system", qty=1, unit="policy", how="buy", org=BUY, frm="INFN or CEA (ask)",
     who="Dylan / Pierfrancesco", state="to decide", need="2027-05-15", hw="ship", ask="Who insures DREAM, the pool modules and the PMTs in transit and at LNL?")
item("access", "log", "LNL access for each person", spec="registration ≥ 15 days ahead, radioprotection training certificate, dosimeter", qty=1, qty_txt="each", unit="person", how="make",
     org=MAKE, frm="our own paperwork, with the LNL radioprotection service", who="everyone on shift", state="to make", need="2027-05-30", hw="",
     note="The shift list goes to radioprotection at least 3 days before the beam.")
item("safety_file", "log", "Safety file and data sheets", spec="LNL safety data sheet for a new experiment; data sheets of the gas and of LAB (and its fluors)", qty=1, unit="file", how="make",
     org=MAKE, frm="our own paperwork", who="Pierfrancesco / Dylan", state="to make", need="2027-04-30", hw="", note="Reviewed by LNL before the PAC and again before the run (tasks L2, L3).")
item("spill", "log", "Spill kit", spec="absorbent pads, gloves, sealed waste bag", qty={L2: 1, L3: 1}, unit="kit", how="buy", org=BUY, frm="to order", who="Dylan", state="to order",
     need="2027-05-01", hw="ls", lump=(100, 50, 150), pconf="guess", basis="no quote")
item("ground", "log", "Grounding kit", spec="copper braid chamber to rack, thin braid around each HV cable, bolted straps for the stand, clip-on ferrites", qty=1, unit="kit", how="buy", org=BUY,
     frm="to order", who="Dylan", state="to order", need="2027-04-01", hw="", lump=(150, 80, 300), pconf="guess", basis="no quote",
     note="At n_TOF the braid lowered the pedestal noise, and anodised stand bars left half of the structure ungrounded (logbooks of February and May 2026).")
item("consum", "log", "Consumables", spec="Kapton tape, aluminium foil, black tape, isopropanol, cable labels and ties", qty=1, unit="lot", how="buy", org=BUY, frm="to order", who="Dylan",
     state="to order", need="2027-04-01", hw="", lump=(300, 150, 500), pconf="guess", basis="no quote", calc="labels for 36 FEU cables, ~16 HV cables and ~130 signal cables")
item("tools", "log", "Tools", spec="multimeter, spirit or laser level, hand tools", qty=1, unit="set", how="have", org=MX17, frm="Dylan's and LNL's", who="Dylan", state="in hand", need="2027-06-01", hw="")
item("travel", "log", "Travel and subsistence", spec="installation (from 14 June), the cosmic week, 9 beam days around the clock, the bench tests", qty=1, unit="budget", how="buy", org=BUY,
     frm="each institute", who="Dylan / Pierfrancesco", state="to decide", need="2027-05-01", hw="",
     note="Stephan's mission is priced on its own line. The travel of everyone else is not priced yet.", ask="Who pays the travel, and how many people are on shift?")

# ==============================================================================================
# 5. Trigger logic. Rental fees: CERN electronics-pool catalogue, read 25 Nov 2026 (x17_facility_search inventory/CERN_EPOOL.md),
#    2 months at the central value (mid-June to mid-August 2027) and 4 months at the high end, × 1.07 €/CHF.
def rent(chf_month):
    return tuple(round(chf_month * m * CHF) for m in (2, 2, 4))


item("n1081", "trig", "CAEN N1081B programmable logic units", spec="4 sections each; a section has 6 inputs and 4 outputs and runs one function; double-width NIM",
     qty=5, unit="units", how="rent", org=POOL, frm="CERN electronics pool, CEP-0594 (5 in stock on 25 Nov)", who="Dylan", state="to ask", conf="hopefully",
     need="2027-04-01", hw="n1081", cash_hw="cernrent", each=rent(70.30), pconf="rental", basis="70.30 CHF/month each",
     fb_each=6980, fb_basis="CAEN offer 26OFC.01101, €6,980 each",
     calc="17 sections in use: 2 wall ORs, 2 plastic or liquid ORs, 2 legs, SINGLE, PAIR, wall-only PAIR, prescaler, master OR with veto, busy OR, clock, "
          "master fan-out, 3 scaler sections. 17 / 4 → 5 units (3 spare sections); 4 units if one scaler section is dropped",
     note="The plan said 2 units. Two units have 8 sections, and the n_TOF logic for two arms with the wall-only PAIR, the prescaler, the busy and the "
          "scalers needs 17 (audit of 6 Dec, Cabling tab). n_TOF ran 6 units for four arms.",
     ask="Decision: 5 units, or a cut-down logic on 3–4? May all 5 pool units go to LNL for two months?")
item("n1081_spare", "trig", "Spare N1081B", qty=1, unit="unit", how="borrow", org=NTOF, frm="n_TOF's own units, the LNL pool or a CAEN loan (the CERN pool has only 5)",
     who="Dylan / Pierfrancesco", state="to ask", prio="spare", need="2027-06-01", hw="n1081",
     note="At n_TOF one input died and one unit went offline for three days.")
item("timer", "trig", "Dual timer", spec="CAEN N93B", qty=1, unit="unit", how="rent", org=POOL, frm="CERN electronics pool, CEP-4869", who="Dylan", state="to ask", conf="hopefully",
     need="2027-04-01", hw="timer", cash_hw="cernrent", each=rent(14.96), pconf="rental", basis="14.96 CHF/month", fb=2720, fb_basis="CAEN offer, €2,720",
     note="The hold gate after each trigger, ORed with DREAM's busy. It is also the fixed 330–350 µs busy if the TCM busy line cannot be used.")
item("fifo", "trig", "Linear fan-in/fan-outs", spec="LeCroy 428F (4 sections) or CAEN N625", qty={c: 3 for c in K.CONFIG_IDS}, unit="units", how="rent", org=POOL,
     frm="CERN electronics pool, CEP-4546 (16 in stock)", who="Dylan", state="to ask", conf="hopefully", need="2027-04-01", hw="fifo", cash_hw="cernrent",
     each=rent(14.76), pconf="rental", basis="14.76 CHF/month each", fb_each=2290, fb_basis="CAEN N625, €2,290 each (offer 26OFC.01101)",
     calc="one section per wall segment (sums its top and bottom ends): 5 per wall × 2 = 10 sections / 4 → 3 units (2 sections spare)",
     note="Only the walls use them. The PMTs are split by a BNC T on the base, at the detector (Dylan, 8 Dec). If the T's halving of the amplitude "
          "is a problem, the spare sections (and a fourth unit) can take the PMTs instead, as the n_TOF DAQ notes describe from 17 Jul 2026.")
item("nimbin_dream", "trig", "NIM bin of the DREAM rack", spec="12 slots, with its red supply and fan tray; in the DREAM rack under the FEU crate",
     qty=1, unit="bin", how="borrow", org=CEA, frm="CEA Saclay, in the DREAM rack kept for MX17", who="Stephan", state="agreed", conf="kept for us",
     need="2027-04-01", hw="nimbin", calc="the 5 N1081Bs × 2 slots = 10 of its 12 slots (as at n_TOF, where it held the N1081Bs)",
     note="The DREAM rack already has a NIM bin (Dylan, 8 Dec), so only one bin is rented. It travels in the van with the rack.")
item("nimbin", "trig", "NIM bin with supply and fan tray, for the main rack", spec="12 slots, 300 W", qty=1, unit="bin", how="rent", org=POOL, frm="CERN electronics pool: UEN01 + UEP22M + UEL02M",
     who="Dylan", state="to ask", conf="hopefully", need="2027-04-01", hw="nimbin", cash_hw="cernrent", each=rent(12.18 + 27.40 + 6.09), pconf="rental",
     basis="12.18 + 27.40 + 6.09 CHF/month each", fb_each=5110, fb_basis="CAEN NIM8303, €5,110 (offer 26OFC.01101)",
     calc="5 N1081B × 2 slots + 1 timer + 3 FIFOs = 14 slots: the N1081Bs go in the DREAM rack's bin (previous line), the timer and the FIFOs "
          "(and the HV, if it comes as N1470 modules) in this one",
     note="Was 2 rented bins until the DREAM rack's own bin was counted (Dylan, 8 Dec).",
     ask="Does the DREAM rack's supply give 7.5 A at 12 V for 5 N1081Bs?")
item("rack", "trig", "Rack or table next to the stand", spec="for 2 NIM bins, the digitizers, HV and LV; within ~3 m of the detectors", qty=1, unit="rack", how="borrow", org=LNL,
     frm="LNL", who="Pierfrancesco", state="to ask", need="2027-06-14", hw="",
     note="With the rack within ~3 m, n_TOF's 16 ns cables reach the detectors and only network cables go to the control room.",
     ask="Can the electronics sit next to the stand during beam?")

# ==============================================================================================
# 6. Digitizers, computing and network
item("dig", "daq", "Digitizer channels for the scintillators", spec="≥ 500 MS/s, 40 channels: five 8-channel desktop units, or a CAEN V1742 (32 channels, 5 GS/s) and one desktop unit",
     qty={P: 20 + NPL + 1 + 4, L2: 33, L3: 37}, unit="channels", how="borrow", org=LNL, frm="LNL pool and INFN groups", who="Pierfrancesco", state="to find", need="2027-04-01", hw="dig",
     calc=f"20 wall outputs (10 per wall) + {NPL}, 8 or 12 PMTs + 1 γ monitor + 4 trigger-word bits: 33 to 37, more than the 32 of a V1742",
     fb={P: 1331, L2: 1331, L3: 1331}, fb_basis="5 × CAEN DT5730SB (8 channels, 500 MS/s) rented from the CERN pool: 124.38 CHF/month each × 2 months. To buy: V1742 €9,500 (CAEN offer)",
     note="Pierfrancesco (budget page, 21 Oct): he has one 8-channel 500 MS/s desktop unit, some tens of channels are in the n_TOF group, one more is in Torino and maybe one in Rome.",
     ask="Which digitizers can be found, and what are their input connectors (MCX or LEMO) and input ranges?")
item("vme", "daq", "VME crate and optical bridge", spec="CAEN VME8004B + A4818; only for a VME digitizer such as the V1742", qty=1, unit="set", how="borrow", org=LNL, frm="LNL pool",
     who="Pierfrancesco", state="to ask", need="2027-04-01", hw="vme", fb=250, fb_basis="CERN pool VME64x tower + bridge, ~106 CHF/month; to buy €4,760 (CAEN offer)",
     note="Not needed with desktop digitizers.")
item("dig_link", "daq", "Digitizer read-out link", spec="optical fibre with the A4818, or one USB cable per desktop unit", qty=1, unit="set", how="borrow", org=LNL, frm="with the digitizer",
     who="Pierfrancesco", state="to ask", need="2027-04-01", hw="dig", note="USB reaches only a few metres. If the PC sits in the control room the link must be optical, or a small PC sits at the rack.",
     ask="Distance from the rack to the control room?")
item("gmon_daq", "daq", "Self-triggered channel for the γ monitor", spec="CAEN DT5720B with pulse-shape firmware, or a scaler input on its own threshold", qty=1, unit="channel", how="rent",
     org=POOL, frm="CERN electronics pool, CEP-0540 (5 in stock)", who="Dylan", state="to decide", need="2027-06-01", hw="gmon", cash_hw="cernrent", each=rent(54.08), pconf="rental",
     basis="54.08 CHF/month",
     note="The monitor counts ~7 γ per second at 1.10 MeV. A channel of the digitizer that is read only on a pair trigger records almost none of them, "
          "so the monitor needs its own trigger. One N1081B scaler input is already reserved for it.",
     ask="Is the γ count from a scaler enough, or do we want the spectrum (478 keV line, 17.6 against 18.15 MeV)?")
item("switch", "daq", "Network switch", spec="GiGaPlus S25-0802T: 10 RJ45 ports, 8 × 2.5 GbE + 2 × 10 GbE, unmanaged, metal desktop case", qty=1, unit="switch",
     how="have", org=MX17, frm="Dylan's own", who="Dylan", state="in hand", need="2027-04-01", hw="switch",
     calc="PC (10 GbE) + DREAM network card (10 GbE) + 5 N1081B + 2 HV units = 9 of its 10 ports (the FEUs and the TCM plug into the DREAM network card; "
          "the PC, not the switch, takes the LNL network). With the 2 optional switched PDUs it needs 11: one port short",
     note="Dylan's own switch, used at n_TOF from 22 July 2026 (Dylan, 8 Dec: amazon.fr B0FS5XS5M9, ~€105–130). Jumbo frames went through it there "
          "(36,920 jumbo frames, 0 errors; nTof_x17_DAQ docs/network_upgrade_10g/results_2026-07-22_switch_swap.md). Its two 10 GbE ports "
          "take the DAQ PC and the DREAM network card. Dylan brings it to LNL.",
     ask="If the PDUs are bought: a small second switch, or the PDUs on the LNL network?")
item("eth", "daq", "Network cables: from the DAQ PC, to the N1081Bs and the HV, and spares",
     spec="Cat6a: switch → DAQ PC (~10 m, 10 GbE) and DAQ PC → LNL network socket; Cat6 patch cables ~2 m from the switch to each N1081B and HV unit",
     qty=13, unit="cables", how="buy", org=BUY, frm="to order", who="Dylan", state="to order", need="2027-04-01", hw="", lump=(100, 70, 150), pconf="guess",
     basis="Cat6a 10 m ~€15–25, 2 m patch cables ~€5 (no quote)", calc="2 long runs from the PC + 5 N1081B + 2 HV units (1 each) + 4 spares",
     note="Dylan, 8 Dec: buy the long runs from the PC and a few spares; each N1081B needs one network cable, and so, probably, does each HV unit. "
          "The cables inside the DREAM rack come with it (DREAM rack network cables).",
     ask="Does each HV unit LNL lends have a network port (a CAEN mainframe or DT1471ET does; an N1470 has USB)? Does the sensor logger need a cable too?")
item("pdu", "daq", "Switched power distribution units", spec="NETIO PowerPDU 4KS class, switched over the network", qty=2, unit="units", how="buy", org=BUY, frm="to order", who="Dylan",
     state="to order", prio="upgrade", need="2027-04-30", hw="pdu", each=(290, 290, 400), pconf="catalogue", basis="x17_facility_search daq_trigger/PLAN.md §7.2",
     calc="1 per NIM bin, also switching the DREAM supply", note="The N1081B servers hang after a bad disconnect. At n_TOF somebody had to go and power-cycle them.")
item("ups", "daq", "Uninterruptible supply for the PC", qty=1, unit="unit", how="buy", org=BUY, frm="to order, or LNL's", who="Dylan", state="to decide", prio="upgrade",
     need="2027-06-01", hw="", lump=(750, 500, 1000), pconf="guess", basis="daq_trigger/PLAN.md §11")
item("pulser", "daq", "Pulse generator", spec="analog pulses for the FIFO and digitizer checks", qty=1, unit="unit", how="borrow", org=LNL, frm="LNL", who="Pierfrancesco",
     state="to ask", need="2027-04-01", hw="", note="Logic test pulses come from an N1081B section.")

# ==============================================================================================
# The connection table (Cabling tab). Kinds are length classes at ~5 ns per metre of LEMO 00 coax.
CABLE_KINDS = [
    dict(id="det", name="LEMO 00 cable, 16 ns (3.2 m): detector to rack", item="lemo16"),
    dict(id="5ns", name="LEMO 00 cable, 5 ns (1 m): NIM bin to digitizer", item="lemo5"),
    dict(id="2ns", name="LEMO 00 cable, 2 ns (40 cm): between modules in a bin", item="lemo2"),
    dict(id="1ns", name="LEMO 00 cable, 1 ns (20 cm): between sections of one module", item="lemo1"),
]
PM = {P: NPL, L2: 8, L3: 12}                      # PMTs behind the walls
WORD = {P: 4, L2: 4, L3: 4}                     # trigger-word bits (40 digitizer channels since 8 Dec)
DIG = "LEMO 00 → digitizer input (MCX on CAEN units: to check)"
G1, G2, G3, G4, G5 = ("SiPM walls to the digitizer and the trigger", "PMTs to the digitizer and the trigger", "γ monitor",
                      "Trigger logic, between N1081B sections", "Master trigger, busy and trigger word")
cable(G1, "wall output, copy 1 (10 per wall)", "LEMO T on the board's output, on the wall", "digitizer inputs 0–19", 20, "det", conn=DIG, matched=True,
      note="The Ts sit on the boards, as at n_TOF (Dylan, 8 Dec), so each output sends two 16 ns cables to the rack. All 40 the same length.")
cable(G1, "wall output, copy 2", "LEMO T on the board's output", "428F inputs (top and bottom of a segment into one section)", 20, "det", matched=True)
cable(G1, "segment sum (5 per wall)", "428F outputs", "N1081B wall OR, arm 1 and arm 2", 10, "2ns", note="Equal within an arm.")
cable(G2, "PMT, copy 1", "BNC T on the PMT base", "digitizer inputs 20–", PM, "det", conn="BNC T → BNC–LEMO adapter → LEMO 00 → " + DIG, matched=True,
      note="The PMTs are split at the detector by a BNC T on the base (Dylan, 8 Dec), so each PMT sends two 16 ns cables to the rack. Equal within an arm.")
cable(G2, "PMT, copy 2", "BNC T on the PMT base", "N1081B plastic or liquid OR, arm 1 and arm 2", PM, "det", conn="BNC T → BNC–LEMO adapter → LEMO 00", matched=True,
      note="With 12 PMTs each arm has 6 signals: the 6 inputs of one section. The OR takes all 6 inputs (n_TOF ORed input 5 alone on 13 Jul 2026); "
           "the scalers count only inputs 1–4. To check on the bench (test T1).")
cable(G3, "γ monitor", "PMT base", "T split at the rack", 1, "det", conn="to check → LEMO 00")
cable(G3, "γ monitor, copy 1", "T split", "digitizer (or its own self-triggered unit)", 1, "5ns", conn=DIG)
cable(G3, "γ monitor, copy 2", "T split", "N1081B scaler input, own threshold", 1, "2ns")
cable(G4, "wall OR → leg", "wall OR, each arm", "leg AND, each arm", 2, "1ns", note="Timing set by the input delay (+20 ns), not by the cable.")
cable(G4, "wall OR → wall-only PAIR", "wall OR, each arm", "wall-only PAIR AND", 2, "2ns", matched=True)
cable(G4, "wall OR → scaler", "wall OR, each arm", "scaler section A", 2, "2ns")
cable(G4, "plastic/liquid OR → leg", "plastic or liquid OR, each arm", "leg AND, each arm", 2, "1ns")
cable(G4, "plastic/liquid OR → scaler", "plastic or liquid OR, each arm", "scaler section A", 2, "2ns")
cable(G4, "leg → SINGLE", "leg AND, each arm", "SINGLE OR", 2, "2ns")
cable(G4, "leg → PAIR", "leg AND, each arm", "PAIR AND (50 ns)", 2, "2ns", matched=True)
cable(G4, "leg → scaler", "leg AND, each arm", "scaler section B", 2, "2ns")
cable(G4, "SINGLE → prescaler", "SINGLE OR (2 outputs)", "prescaler ÷P (2 inputs, for 2 divided outputs)", 2, "1ns", note="Two divided outputs from two inputs: to check on the bench (test T1).")
cable(G4, "SINGLE → scaler", "SINGLE OR", "scaler section B", 1, "2ns")
cable(G4, "PAIR", "PAIR AND", "master OR; scaler section B", 2, "2ns")
cable(G4, "wall-only PAIR", "wall-only PAIR AND", "master OR; scaler section C", 2, "2ns")
cable(G4, "SINGLE ÷ P", "prescaler", "master OR", 1, "1ns")
cable(G4, "1 Hz clock", "clock generator", "master OR; scaler section C", 2, "2ns", note="The n_TOF notes say a 150 ms period silently disabled this output: check 1 Hz on the bench.")
cable(G5, "trigger word", "PAIR, wall-only PAIR, SINGLE ÷ P, clock (stretched to 200 ns)", "digitizer inputs", WORD, "5ns", conn=DIG,
      note="An attenuator may be needed if the digitizer range is below the NIM level.")
cable(G5, "master trigger", "master OR", "DREAM TCM trigger input", 1, "det", note="Length set by where the TCM sits. Not timing-critical.")
cable(G5, "master trigger", "master OR", "digitizer TRG-IN", 1, "5ns")
cable(G5, "master trigger", "master OR", "fan-out section", 1, "1ns")
cable(G5, "fast trigger", "fan-out", "V1742 TR0 and TR1 (timing reference)", 2, "5ns", matched=True, note="Only with a V1742. Desktop units take 4 TRG-IN copies instead.")
cable(G5, "hold-gate start", "fan-out", "N93B start", 1, "2ns")
cable(G5, "accepted triggers", "fan-out", "scaler section C", 1, "2ns")
cable(G5, "DREAM busy", "TCM busy output (LEMO to fit)", "busy OR", 1, "det")
cable(G5, "hold gate", "N93B output", "busy OR", 1, "2ns")
cable(G5, "digitizer busy", "digitizer busy output", "busy OR", 1, "5ns", note="Optional: DREAM's busy is the longer one.")
cable(G5, "busy → veto", "busy OR", "master OR, veto input", 1, "1ns")
# High voltage (Dylan, 8 Dec: 2 HV cables per Micromegas and 1 per PMT). Not LEMO: they are counted apart from the LEMO totals.
G6 = "High voltage and bias"
cable(G6, "Micromegas drift", "HV channel (negative)", "SHV box of each chamber", 2, "shvmm", conn="SHV ↔ SHV", note="The mesh is at ground: no cable.")
cable(G6, "Micromegas resistive strips", "HV channel (positive)", "SHV box of each chamber", 2, "shvmm", conn="SHV ↔ SHV")
cable(G6, "PMT high voltage", "HV channel (negative)", "PMT base", PM, "shvpmt", conn="SHV ↔ SHV")
cable(G6, "γ monitor high voltage", "HV channel (negative)", "γ monitor PMT base", 1, "shvpmt", conn="SHV ↔ SHV (to check)")
cable(G6, "SiPM bias", "bias supply", "wall summing boards", 2, "bias", conn="not written down")

HV_KINDS = [
    dict(id="shvmm", name="SHV cable, ~10 m: Micromegas HV", item="shv_mm"),
    dict(id="shvpmt", name="SHV cable, ~10 m: PMT HV", item="shv_pmt"),
    dict(id="bias", name="SiPM bias cable", item="wall_bias_cab"),
]
NTOF_STOCK = {"det": 60, "5ns": 60, "2ns": 20, "1ns": 20}     # Dylan's estimate of 25 Nov (inventory lemo_ntof), not a count
SPLITS = {c: 21 for c in K.CONFIG_IDS}                         # 20 wall outputs (Ts on the boards) + the γ monitor
TERMS = {P: 12, L2: 14, L3: 16}                                # estimate: unused fan-out outputs
MCX = {c: 20 + PM[c] + 1 + WORD[c] for c in K.CONFIG_IDS}      # digitizer inputs in use
BNC = {c: 2 * PM[c] + 1 for c in K.CONFIG_IDS}                 # 2 per PMT (on the two outputs of its BNC T) + γ monitor
BNCT = {c: PM[c] for c in K.CONFIG_IDS}                         # a BNC T on each PMT base

# The N1081B sections (Cabling tab). Board.section, function, job.
LOGIC = [
    ("1.A / 1.B", "OR", "Wall OR of arm 1 / arm 2: the 5 segment sums of a wall on 5 of the section's 6 inputs, discriminated at 0.35–0.40 MeV"),
    ("1.C / 1.D", "OR", f"Plastic or liquid OR of arm 1 / arm 2: its {PLAST_ARM}, 4 or 6 PMTs, discriminated"),
    ("2.A / 2.B", "AND", "Leg of arm 1 / arm 2: wall AND plastic (or liquid) within 20 ns"),
    ("2.C", "OR", "SINGLE = leg 1 OR leg 2"),
    ("2.D", "AND", "PAIR = leg 1 AND leg 2 within 50 ns (never prescaled)"),
    ("3.A", "AND", "Wall-only PAIR = wall OR 1 AND wall OR 2 within ±20 ns (decided 4 Dec)"),
    ("3.B", "SCALER ÷ P", "Prescaler of SINGLE"),
    ("3.C", "OR + VETO", "Master trigger = PAIR OR wall-only PAIR OR SINGLE ÷ P OR clock, vetoed by BUSY"),
    ("3.D", "OR", "BUSY = DREAM busy OR hold gate (N93B) OR digitizer busy"),
    ("4.A", "PULSE GEN", "1 Hz clock (test pulser in test runs)"),
    ("4.B", "FANOUT", "Master trigger copies: digitizer fast triggers, N93B start, accepted-trigger scaler"),
    ("4.C / 4.D / 5.A", "COUNTER", "12 scalers: wall and plastic ORs, legs, SINGLE, PAIR, wall-only PAIR, clock, accepted, γ monitor"),
    ("5.B / 5.C / 5.D", "spare", "Spare sections"),
]
DIGMAP = [
    ("0–9", "wall of arm 1: segments 1–5, top and bottom", "same", "same"),
    ("10–19", "wall of arm 2", "same", "same"),
    ("20–27", "8 plastics", "liquid: 2 bars × 2 ends × 2 arms", "liquid arm 1: 3 bars × 2 ends; arm 2: bar 1"),
    ("28–31", "γ monitor; trigger word bits 1–3", "γ monitor; word bits 1–3", "liquid arm 2: bars 2–3"),
    ("32–39", "word bit 4; 7 spare", "word bit 4; 7 spare", "γ monitor; trigger word (4 bits); 3 spare"),
    ("in use", "33 of 40", "33 of 40", "37 of 40"),
]

# ==============================================================================================
# 7. Signal cables and connectors. The cable counts come from the connection table above, plus 20 % spares (at least 2).
def _need(kind):
    return {c: with_spares(n) for c, n in cable_count(kind).items()}


def _sp(d):
    return {c: with_spares(n) for c, n in d.items()}


LEMO = dict(how="borrow", org=NTOF, frm="n_TOF: the cables of the 2026 set-up, returned after the run", who="n_TOF (Dylan)", state="to ask", conf="very likely",
            need="2027-04-01", hw="lemo", fb_each=49, fb_basis="LEMO 00 cable made up, €49 (koax24, budget/quotes/catalog_2026-10-30.md)")
item("lemo16", "cab", "LEMO 00 cables, 16 ns", spec="~3.2 m; detector to rack", qty=_need("det"), unit="cables", **LEMO,
     calc="2 per wall output × 20 + 2 per PMT × 8 or 12 (both split at the detector, Dylan 8 Dec) + γ monitor + trigger to the TCM + busy from the TCM, "
          "+ 20 % spares: 71 or 81. n_TOF has about 60 (estimate), so ~10–20 may have to be bought (€49 each, ~€0.5–1k)",
     note="They reach only if the rack is within ~3 m of the stand. Otherwise the detector runs are longer BNC cables with adapters at both ends.",
     ask="Rack position at LNL? No file gives the n_TOF detector-to-rack lengths.")
item("lemo5", "cab", "LEMO 00 cables, 5 ns", spec="~1 m; NIM bin to digitizer", qty=_need("5ns"), unit="cables", **LEMO,
     calc="one per digitizer input in use except the walls (their 16 ns cables go straight in) + 4 trigger and busy lines, + 20 % spares. n_TOF has about 60")
item("lemo2", "cab", "LEMO 00 cables, 2 ns", spec="~40 cm; between modules in a bin", qty=_need("2ns"), unit="cables", **LEMO,
     calc="10 segment sums and ~22 logic links, + 20 % spares",
     note="n_TOF has only about 20 of this length. The links that are not timing-critical can use 5 ns cables; the matched groups must each be one length.",
     ask="A count of n_TOF's cables by length (the 60 / 60 / 20 / 20 are Dylan's estimate).")
item("lemo1", "cab", "LEMO 00 cables, 1 ns", spec="~20 cm; between sections of one module", qty=_need("1ns"), unit="cables", **LEMO, calc="9 links inside the N1081Bs, + spares. n_TOF has about 20")
item("lemo_t", "cab", "LEMO T connectors", spec="one input, two outputs", qty=_sp(SPLITS), unit="Ts", how="borrow", org=NTOF, frm="n_TOF (about 30)", who="n_TOF (Dylan)", state="to ask",
     conf="very likely", need="2027-04-01", hw="lemo", fb_each=20, fb_basis="€12–30 each", calc="20 wall outputs + 1 γ monitor = 21, + 20 % spares",
     note="Each wall signal goes to the digitizer and to the trigger. The wall's Ts sit on the boards' outputs, on the detector, as at n_TOF (Dylan, 8 Dec); "
          "the γ monitor's T is at the rack.")
item("term", "cab", "LEMO 50 Ω terminators", qty=_sp(TERMS), unit="terminators", how="borrow", org=NTOF, frm="n_TOF's small parts (count not known)", who="n_TOF (Dylan)",
     state="to ask", need="2027-04-01", hw="lemo", fb_each=20, fb_basis="guess, €15–30 each", calc="unused fan-in/fan-out outputs (estimate), + spares. The N1081B inputs are terminated inside")
item("bnc_lemo", "cab", "BNC → LEMO adapters", spec="for PMT bases with a BNC output", qty=_sp(BNC), unit="adapters", how="borrow", org=NTOF, frm="n_TOF's small parts", who="n_TOF (Dylan)",
     state="to ask", need="2027-04-01", hw="lemo", fb_each=24, fb_basis="€24 (Farnell, catalogue)", calc="2 per PMT (the two outputs of its BNC T) + 1 for the γ monitor, + spares",
     note="The PMT bases have a BNC output (Dylan, 8 Dec). The γ monitor's base connector is still to check.")
item("bnc_t", "cab", "BNC T connectors on the PMT bases", spec="BNC T, one plug and two sockets", qty=_sp(BNCT), unit="Ts", how="borrow", org=NTOF,
     frm="n_TOF's small parts", who="n_TOF (Dylan)", state="to ask", conf="very likely", need="2027-04-01", hw="lemo", fb_each=8, fb_basis="€5–10 each (catalogue class, no quote)",
     calc="1 per PMT, + spares", note="Each PMT is split at the detector, as at n_TOF (Dylan, 8 Dec): one copy to the digitizer, one to the trigger.")
item("mcx", "cab", "LEMO → MCX adapter cables", spec="for CAEN digitizer inputs, if they are MCX", qty=_sp(MCX), unit="cables", how="buy", org=BUY, frm="to order, or with the digitizers",
     who="Dylan / Pierfrancesco", state="to decide", need="2027-04-01", hw="adapt", each=(25, 15, 40), pconf="guess", basis="no catalogue price found",
     calc="one per digitizer input in use, + 20 % spares", note="n_TOF's set probably has none: its digitizers had other inputs.",
     ask="Input connector of the digitizers that will be used? Do they come with their adapter cables?")
item("split", "cab", "50 Ω resistive splitters for the wall signals", spec="matched splitters instead of the Ts", qty=20, unit="splitters", how="buy", org=BUY, frm="to order", who="Dylan",
     state="to decide", prio="upgrade", need="2027-04-01", hw="split", lump=(800, 200, 1700), pconf="catalogue", basis="budget/items.py splitters: €10–84 each",
     calc="20 wall outputs", note="A T reflects; a matched splitter does not. n_TOF's Ts do the job for the test.")

# ==============================================================================================
# Things nobody has decided or written down yet, shown on the Overview tab.
OPEN = [
    ("Dylan", "Which set-up is the baseline of the test: the small plastics as at n_TOF, or a 5 cm calorimeter per arm in their place (PVT plate or LAB cell, the baseline of 11 Dec; task S15)? The list still prices the liquid as bars."),
    ("Dylan", "Five N1081B units and two NIM bins (all the functions of the n_TOF logic), or a cut-down logic on three or four units?"),
    ("Dylan", "The newer Geant4 study of the n_TOF liquid cells (nTof_x17/ntof_liquid_study, 4 Dec) finds ~15 photoelectrons for a muon near the PMT and "
              "recommends a 3 mm front wall. liquid/LIQUID_PLAN.md used 2–4 photoelectrons and 10 mm walls. The two must be reconciled before the bars are drawn."),
    ("Pierfrancesco", "Where does the rack sit at the CN line, and how far is the control room? Every cable length on this page assumes a rack within ~3 m of the stand."),
    ("Pierfrancesco", "The liquid: where it is, how much never sat in a can, and whether it contains PPO and bis-MSB."),
    ("Pierfrancesco", "The PMTs: who lent the 8 tubes of the plastics, which model they are, and whether HV comes with them."),
    ("Pierfrancesco", "The HV unit at LNL: 4 channels for the Micromegas (2 negative to 1.2 kV, 2 positive) and 5 to 13 negative channels for the PMTs."),
    ("Pierfrancesco", "Which digitizers can be found (the test needs 33 to 37 channels, with all 20 bars of each wall read), and who builds the stand and the acrylic bars."),
    ("Stephan (CEA)", "The DREAM loan: 4 FEUs + 1 spare, 36 cables, the TCM links, the power cables. The repair of B's drift. The chambers' gas fittings and HV connectors."),
    ("Stephan (CEA)", "Can he come for the installation (13–18 June) and the beam (4–17 July), flying both trips? Can CEA lend a vehicle for the van trip?"),
    ("Pierfrancesco", "INFN pays Stephan's mission: which fund, documented costs or a daily allowance, and are there rooms in the LNL guest house?"),
    ("Stephan (CEA)", "The gas loan for June–July: the analog flow controller (which flowmeter, its range and gas) and the oil bubbler for the exhaust."),
    ("Pierfrancesco", "The gas at the line: two pressure regulators for the premix bottles (W21.8 LH valve), a table next to the bottles, and the exhaust point."),
    ("CERN electronics pool", "May 5 N1081B, the N93B, 3 linear fan-in/fan-outs, and 2 NIM bins go to LNL for about two months?"),
    ("n_TOF", "A count of the LEMO cables by length, the Ts, terminators and adapters that can be lent; and whether n_TOF's own N1081B units can be lent."),
    ("CERN gas store", "Valve outlet and fill pressure of the two premix bottles; can they be shipped to Italy and to Saclay?"),
]

# ==============================================================================================
# What one detector needs, from the detector to the rack: the "Detector detail" views of the 3D tab draw these, and
# chain_check() adds them up over the set-up and checks that the item list collects at least that many (Dylan, 8 Dec:
# "show all these and make sure we're accounting"). A step is (stage, what, item ids, count per detector, note); a step
# with no item is a fact to show (nothing to collect). The PMT signal: the base has an SHV input and a BNC output (Dylan, 8 Dec);
# a BNC T on the base splits it at the detector (Dylan, 8 Dec: "I know we split them directly at the detector"), and a
# BNC -> LEMO adapter (n_TOF's) on each of the T's outputs takes the two copies onto two 16 ns LEMO 00 cables to the rack:
# one to the digitizer, one to the trigger logic. The n_TOF DAQ notes (nTof_x17_DAQ n1081b/RUN_MODES_2026-07.md) say that
# from 17 Jul 2026 the plastics reached the trigger through a linear fan-in/fan-out instead, at ~2x the amplitude
# (x17_facility_search daq_trigger/PLAN.md, lesson 5); the 428F's spare sections can do that if needed. The LEMO Ts are for
# the 20 wall outputs (on the boards) and the γ monitor.
def ITEM_QTY(i, c):
    p = next(x for x in K.ITEMS if x["id"] == i)["per"][c]
    return p["n"] if p else 0


def _pmt_steps(k, what):
    """The steps of k PMTs (one per plastic, two per liquid bar)."""
    x = f" (× {k})" if k > 1 else ""
    return [
        ("PMT", f"{what}{x}", ["pmt2"] if what.startswith("2") else ["pmt3"], k, ""),
        ("High voltage", f"SHV cable, HV supply to the base{x}", ["shv_pmt"], k, "~10 m; SHV on the base."),
        ("High voltage", f"HV channel, negative, up to 2 kV{x}", ["hv_pmt"], k, ""),
        ("Split", f"BNC T on the base's BNC output{x}", ["bnc_t"], k, "Split at the detector (Dylan, 8 Dec). Each copy has half the amplitude."),
        ("Signal", f"BNC → LEMO adapters on the T's two outputs{x}", ["bnc_lemo"], 2 * k, "Borrowed from n_TOF, as there."),
        ("To the digitizer", f"LEMO 00 cable, 16 ns (3.2 m), T to the digitizer{x}", ["lemo16"], k, ""),
        ("To the digitizer", f"LEMO → MCX adapter cable at the digitizer input{x}", ["mcx"], k, "Only if the digitizer has MCX inputs (CAEN)."),
        ("To the digitizer", f"Digitizer channel{x}", ["dig"], k, ""),
        ("To the trigger", f"LEMO 00 cable, 16 ns (3.2 m), T to the N1081B OR{x}", ["lemo16"], k, "The OR of the arm's plastics or liquid ends."),
    ]


CHAINS = [
    dict(id="mm", name="Micromegas chamber", n={c: 2 for c in K.CONFIG_IDS}, steps=[
        ("Chamber", "Micromegas, with its printed SHV box (2 SHV sockets)", ["mmA", "mmB"], 1, "A and B."),
        ("High voltage", "SHV cable, drift (negative, 1.0–1.2 kV)", ["shv_mm"], 1, "~10 m."),
        ("High voltage", "SHV cable, resistive strips (positive, ≤ 0.8 kV)", ["shv_mm"], 1, "~10 m."),
        ("High voltage", "HV channels: drift and resistive strips", ["hv_mm"], 2, ""),
        ("High voltage", "Mesh at ground: no cable", [], 0, "n_TOF run config."),
        ("Readout", "M1 multiplexing cards (A: CERN design, B: Italian)", ["m1_cern", "m1_ital"], 4, ""),
        ("Readout", "FEU ↔ M1 cables, MEC8, 1.5 m (8 X + 8 Y)", ["feu_cab"], 16, "The FEUs must sit within 1.5 m of the chamber."),
        ("Readout", "FEUs (one per plane, X and Y)", ["feu"], 2, ""),
        ("Readout", "TCM ↔ FEU links (Ethernet)", ["tcm_links"], 2, "Come with the FEUs."),
        ("Readout", "Network cables, FEU to the DREAM network card", ["dream_netcab"], 2, "Inside the DREAM rack; they come with it."),
        ("Power", "Low-voltage cables, supply to FEU", ["lv_cab"], 2, "On the DREAM rack, borrowed with the FEUs."),
    ]),
    dict(id="wall", name="SiPM wall", n={c: 2 for c in K.CONFIG_IDS}, steps=[
        ("Wall", "SiPM wall: 20 bars, all read", ["walls"], 1, ""),
        ("Bias", "Bias cable, supply to the wall's boards", ["wall_bias_cab"], 1, "Connector not written down; one per board is possible."),
        ("Signal", "Summing boards, 2 at each end of the bars: 10 LEMO outputs (5 segments of 4 bars × the two ends)", ["wall_boards"], 4,
         "3 outputs per board, so one of the 12 is spare."),
        ("Split", "LEMO T on each board output, on the wall", ["lemo_t"], 10, "n_TOF's Ts, as at n_TOF. Matched splitters are an upgrade."),
        ("To the digitizer", "LEMO 00 cables, 16 ns (3.2 m), T to the digitizer", ["lemo16"], 10, "All 40 of the two walls the same length."),
        ("To the digitizer", "LEMO → MCX adapter cables", ["mcx"], 10, "Only if the digitizer has MCX inputs."),
        ("To the digitizer", "Digitizer channels", ["dig"], 10, ""),
        ("To the trigger", "LEMO 00 cables, 16 ns (3.2 m), T to the 428F", ["lemo16"], 10, "Top and bottom of a segment into one section."),
        ("To the trigger", "428F fan-in sections: sum the two ends of each segment", ["fifo"], 5 / 4, "5 sections per wall (a 428F has 4)."),
        ("To the trigger", "LEMO 00 cables, 2 ns, segment sums to the N1081B wall OR", ["lemo2"], 5, "5 of the OR section's 6 inputs."),
    ]),
    dict(id="plast", name="Small plastic with its PMT", n={P: NPL}, steps=[("Plastic", "Plastic, 20 × 30 × 2 cm, with its light guide", ["plast"], 1, "")]
         + _pmt_steps(1, "2″ PMT with its base")),
    dict(id="liq2", name="Liquid bar with its 2 PMTs (2 bars per arm)", n={L2: 4}, steps=[("Bar", "Acrylic bar filled with liquid", ["bars"], 1, "")]
         + _pmt_steps(2, "2″ PMT with its base")),
    dict(id="liq3", name="Liquid bar with its 2 PMTs (3 bars per arm)", n={L3: 6}, steps=[("Bar", "Acrylic bar filled with liquid", ["bars"], 1, "")]
         + _pmt_steps(2, "3″ PMT with its base")),
    dict(id="gmon", name="γ monitor", n={c: 1 for c in K.CONFIG_IDS}, steps=[
        ("Detector", "γ monitor: crystal on a PMT", ["gmon"], 1, ""),
        ("High voltage", "SHV cable to the base", ["shv_pmt"], 1, ""),
        ("High voltage", "HV channel", ["hv_pmt"], 1, ""),
        ("Signal", "BNC → LEMO adapter (the monitor's base connector is to check)", ["bnc_lemo"], 1, ""),
        ("Signal", "LEMO 00 cable, 16 ns, to the rack", ["lemo16"], 1, ""),
        ("Split", "LEMO T at the rack", ["lemo_t"], 1, "Its pulse is large, so the halving of a T does no harm."),
        ("To the digitizer", "LEMO 00 cable, 5 ns, T to the digitizer", ["lemo5"], 1, ""),
        ("To the digitizer", "LEMO → MCX adapter cable", ["mcx"], 1, ""),
        ("To the digitizer", "Digitizer channel", ["dig"], 1, ""),
        ("To the trigger", "LEMO 00 cable, 2 ns, T to an N1081B scaler input", ["lemo2"], 1, "Its own threshold."),
    ]),
]
for ch in CHAINS:
    ch["n"] = {c: ch["n"].get(c, 0) for c in K.CONFIG_IDS}


def chain_check() -> dict:
    """For each set-up and item: what the detector chains need (count per detector × detectors) against the list's count."""
    import math
    out = {}
    for c in K.CONFIG_IDS:
        need = {}
        for ch in CHAINS:
            for st, what, its, k, _ in ch["steps"]:
                if its and ch["n"][c]:
                    key = "+".join(its)
                    need[key] = need.get(key, 0) + k * ch["n"][c]
        rows = []
        for key, n in need.items():
            q = sum(ITEM_QTY(i, c) for i in key.split("+"))
            n = math.ceil(n - 1e-9)
            rows.append(dict(items=key.split("+"), need=n, qty=q, ok=q >= n))
        bad = [r for r in rows if not r["ok"]]
        assert not bad, (c, bad)
        out[c] = rows
    return out


LEN = {"det": "16 ns (3.2 m)", "5ns": "5 ns (1 m)", "2ns": "2 ns (40 cm)", "1ns": "1 ns (20 cm)", "shvmm": "~10 m", "shvpmt": "~10 m", "bias": "?"}


def cable_totals() -> dict:
    """Rows of the totals table of the Cabling tab, by set-up."""
    out = {}
    for c in K.CONFIG_IDS:
        rows = []
        for k in CABLE_KINDS:
            n = cable_count(k["id"])[c]
            rows.append(dict(name=k["name"], used=n, spare=with_spares(n) - n, total=with_spares(n), item=k["item"],
                             src=f"n_TOF has about {NTOF_STOCK[k['id']]} (estimate)"))
        n = sum(cable_count(k["id"])[c] for k in CABLE_KINDS)
        rows.append(dict(name="All LEMO 00 cables", used=n, spare=sum(r["spare"] for r in rows), total=sum(r["total"] for r in rows), item="",
                         src=f"n_TOF has about {sum(NTOF_STOCK.values())} in all", note="The plan of 25 Nov estimated ~110 for two arms."))
        for name, d, it, src in [("LEMO T connectors", SPLITS, "lemo_t", "n_TOF has about 30"), ("LEMO 50 Ω terminators", TERMS, "term", "n_TOF, count not known"),
                                 ("BNC T connectors", BNCT, "bnc_t", "n_TOF, count not known"), ("BNC → LEMO adapters", BNC, "bnc_lemo", "n_TOF, count not known"), ("LEMO → MCX adapter cables", MCX, "mcx", "to buy, or with the digitizers")]:
            rows.append(dict(name=name, used=d[c], spare=with_spares(d[c]) - d[c], total=with_spares(d[c]), item=it, src=src))
        for k in HV_KINDS:      # the HV items keep their own spares: the total is the item's count
            n, q = cable_count(k["id"])[c], ITEM_QTY(k["item"], c)
            assert q >= n, (k["id"], c, n, q)
            rows.append(dict(name=k["name"], used=n, spare=q - n, total=q, item=k["item"], src=next(i["frm"] for i in K.ITEMS if i["id"] == k["item"])))
        out[c] = rows
    return out


# ----------------------------------------------------------------------------------------------
# Where to buy or read about an item: store and maker pages (checked 7 Dec 2026), and an optional picture.
# A picture lives in site/img/items/<file> and is served at facilities/lnl/items/<file> (site/build_page.py copies it);
# `src` names where it was taken from. Only the item's detail panel shows these.
EDH = "https://edh.cern.ch/edhcat/Browser?command=searchItems&scem="
SHOP = {
    "gas_run": dict(links=[("CERN store 61.03.05.309.8 (CERN login)", EDH + "61.03.05.309.8")]),
    "gas_bench": dict(links=[("CERN store 61.03.05.309.8 (CERN login)", EDH + "61.03.05.309.8")]),
    "gas_reg": dict(links=[("Spec Master HPT601, price reference only: its BS 341 inlet does not fit the bottle",
                            "https://www.weldingandwelder.com/product/specmaster-hpt601-inert-gas-regulator/")]),
    "gas_gauge": dict(links=[("WIKA A-10", "https://www.wika.com/en-en/a_10.WIKA")]),
    "gas_mfc": dict(links=[("Vögtlin red-y smart", "https://www.voegtlin.com/en/mass-flow-meters-and-controllers-for-gases/red-y-smart-series/"),
                           ("Sensirion SFC5500 at RS (this listing is the 10 L/min version)", "https://befr.rs-online.com/web/p/flow-controllers/2211595")]),
    "gas_rota": dict(links=[("Key MR3000 at RS, 198-2903 (6–72 L/h)", "https://ie.rs-online.com/web/p/flow-sensors/1982903")]),
    "gas_tube": dict(links=[("Synflex 1300-04403 at Motion", "https://www.motion.com/products/sku/06328680"),
                            ("Synflex 75 m coils at Flowtech (UK)", "https://punchout.flowtech.co.uk/category/section-12-hose-tubing-couplings/eaton-synflex-pneumatic-tubing/imperial-eaton-synflex/75-metre-coils")]),
    "sc_logger": dict(links=[("Raspberry Pi 5", "https://www.raspberrypi.com/products/raspberry-pi-5/")]),
    "sc_hall": dict(links=[("Yoctopuce Yocto-Meteo-V2", "https://www.yoctopuce.com/EN/products/usb-environmental-sensors/yocto-meteo-v2")]),
    "sc_pt100": dict(links=[("RS PRO Pt100, 4-wire, 123-5589", "https://uk.rs-online.com/web/p/platinum-resistance-temperature-sensors/1235589/"),
                            ("Adafruit MAX31865 board", "https://www.adafruit.com/product/3328")]),
    "sc_o2": dict(links=[("AII XLT-12-333", "https://www.processsensing.com/en-us/sensors/XLT-12-333.htm")]),
    "pdu": dict(links=[("NETIO PowerPDU 4KS", "https://www.netio-products.com/en/device/powerpdu-4ks")]),
    "n1081": dict(links=[("CAEN N1081B", "https://www.caen.it/products/n1081b/")]),
    "timer": dict(links=[("CAEN N93B", "https://www.caen.it/products/n93b/")]),
    "fifo": dict(links=[("CAEN N625", "https://www.caen.it/products/n625/")]),
    "nimbin": dict(links=[("CAEN NIM8303 (to buy)", "https://www.caen.it/products/nim8303/")]),
    "gmon_daq": dict(links=[("CAEN DT5720", "https://www.caen.it/products/dt5720/")]),
    "lv": dict(links=[("Delta Elektronika SM1500 series (SM 15-100)", "https://www.deltaelektronika.com/en/products/sm1500-series"),
                      ("TDK-Lambda GEN6-100 (to buy)", "https://www.datatec.eu/de/en/tdk-lambda-gen6-100-ln")]),
    "dig": dict(links=[("CAEN V1742", "https://www.caen.it/products/v1742/"), ("CAEN DT5730", "https://www.caen.it/products/dt5730/")]),
    "vme": dict(links=[("CAEN VME8004B", "https://www.caen.it/products/vme8004b/"), ("CAEN A4818", "https://www.caen.it/products/a4818/")]),
    "hv_mm": dict(links=[("CAEN DT1471ET (to buy)", "https://www.caen.it/products/dt1471et/")]),
    "hv_pmt": dict(links=[("CAEN N1470", "https://www.caen.it/products/n1470/")]),
    "grease": dict(links=[("Eljen EJ-550", "https://eljentechnology.com/products/accessories/ej-550-ej-552")]),
    "pmt3": dict(links=[("Hamamatsu R6091", "https://www.hamamatsu.com/eu/en/product/optical-sensors/pmt/pmt_tube-alone/head-on-type/R6091.html")]),
    **{k: dict(links=[("LEMO 00 cables made to length, koax24", "https://www.koax24.de/en/assembled-cables/lemo-00-plug/lemo-00-plug.html")])
       for k in ("lemo16", "lemo5", "lemo2", "lemo1")},
}


def hw_sums(cfg: str = DEFAULT_CONFIG) -> tuple[dict, dict]:
    """For plan.py: cash (central, low, high, [prios], n) by `cash_hw`, and the loan fallback by `hw`, for one set-up."""
    cash, fb = {}, {}
    for it in K.ITEMS:
        p = it["per"][cfg]
        if not p:
            continue
        if p["eur"] or p["hi"]:
            c = cash.setdefault(it["cash_hw"], [0, 0, 0, set(), 0])
            c[0] += p["eur"]; c[1] += p["lo"]; c[2] += p["hi"]; c[3].add(it["prio"]); c[4] += 1
        if p["fallback"]:
            f = fb.setdefault(it["hw"], [0, 0])
            f[0] += p["fallback"]; f[1] += 1
    return cash, fb


def totals(cfg: str) -> dict:
    t = dict(n=0, need=0, need_lo=0, need_hi=0, up=0, up_lo=0, up_hi=0, fb=0, secured=0)
    for it in K.ITEMS:
        p = it["per"][cfg]
        if not p:
            continue
        t["n"] += 1
        t["secured"] += it["state"] in ("in hand", "agreed")
        k = "need" if it["prio"] == "need" else "up"
        t[k] += p["eur"]; t[k + "_lo"] += p["lo"]; t[k + "_hi"] += p["hi"]; t["fb"] += p["fallback"]
    return t


def data() -> dict:
    secs = {s["id"] for s in SECTIONS}
    ids = [it["id"] for it in K.ITEMS]
    assert len(ids) == len(set(ids)), "duplicate item id"
    for it in K.ITEMS:
        assert it["sec"] in secs, it["id"]
        assert it["org"] in ORGS, it["id"]
        assert all(len(it["id"]) <= 30 for it in K.ITEMS)
    assert all(k in ids for k in SHOP), [k for k in SHOP if k not in ids]
    for k, v in SHOP.items():
        assert set(v) <= {"links", "img"}, k
        assert all(u.startswith("https://") for _, u in v.get("links", [])), k
        assert "img" not in v or (HERE.parent / "site" / "img" / "items" / v["img"][0]).exists(), k
    kinds = {k["id"] for k in CABLE_KINDS + HV_KINDS}
    assert all(c["kind"] in kinds for c in K.CABLES)
    assert all(k["item"] in ids for k in CABLE_KINDS + HV_KINDS)
    return dict(
        updated=UPDATED, feedback_endpoint=FEEDBACK_ENDPOINT, configs=CONFIGS, default_config=PAGE_CONFIG, sections=SECTIONS, orgs=ORGS,
        items=[dict({k: v for k, v in it.items() if k != "cash_hw"}, links=[dict(t=t, u=u) for t, u in SHOP.get(it["id"], {}).get("links", [])],
                    img=(dict(f=SHOP[it["id"]]["img"][0], t=SHOP[it["id"]]["img"][1], u=SHOP[it["id"]]["img"][2]) if "img" in SHOP.get(it["id"], {}) else None))
               for it in K.ITEMS],
        cables=[dict(c, len=LEN[c["kind"]]) for c in K.CABLES], cable_totals=cable_totals(), logic=LOGIC, digmap=DIGMAP,
        chains=[dict(id=ch["id"], name=ch["name"], n=ch["n"], steps=[dict(stage=a, what=b, items=i, per=k, note=nt) for a, b, i, k, nt in ch["steps"]])
                for ch in CHAINS], chain_check=chain_check(),
        open=[dict(who=w, q=q) for w, q in OPEN],
        # The DREAM loan from CEA: no cash if all goes well, but the value we answer for if it breaks or is lost. Assumed the same
        # as at n_TOF (x17_facility_search budget/items.py `dream`: liability €72k for the full 8-FEU system; Dylan, 7 Dec).
        dream_loan=dict(value=72000, basis="as at n_TOF: the full DREAM system (8 FEUs, TCM, cables) was lent with a liability of €72k "
                                           "(x17_facility_search budget/items.py). This test takes 4 FEUs + a spare, the TCM and 36 cables."),
        tagline="Two MX17 arms on ⁷Li(p,e⁺e⁻)⁸Be at the LNL CN, June–July 2027: the plan, the items and their cost, then the Physics Run.",
        config_note="The submitted proposal (10 Dec) gives its rates for the plastics followed by a liquid calorimeter at its design response. "
                    "The baseline calorimeter since 11 Dec is one 5 cm unit per arm, a PVT plate 64 × 58 × 5 cm or a LAB cell 64 × 58 × 4.5 cm, chosen when the TNE plate quote "
                    "comes in (task S15). Until then the list prices the small plastics, and the liquid as bars (a placeholder).",
        cable_note="One row per group of identical cables, for two arms. Lengths are delays at about 5 ns per metre. The detector runs assume that the rack stands "
                   "within about 3 m of the detectors: the LNL layout is not known yet, and no file gives the n_TOF lengths. "
                   "The totals add 20 % spares, at least 2 of each.",
        budget_note="Cash is what must be paid if every loan and rental comes through. A borrowed item costs nothing here; what it would cost to buy or rent it "
                    "instead is in the last table. Rentals from the CERN electronics pool are counted for 2 months (4 months at the high end). "
                    "Prices are without VAT. A price marked 'guess' has no quote and no catalogue price behind it. Stephan's mission and the van are priced; the other travel and the insurance are not yet.",
        foot="The counts come from the n_TOF as-built configuration and the studies in x17_facility_search; the three audit reports are in lnl_x17/planning/audit_2026-12-06/.",
    )


def main() -> None:
    d = data()
    OUT.mkdir(exist_ok=True)
    (OUT / "test_items.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(OUT / "test_items.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["section", "id", "item", "spec", "unit", "how", "from", "contact", "status", "priority"] +
                   [f"{x}_{c}" for c in K.CONFIG_IDS for x in ("qty", "cash_eur", "low", "high", "if_loan_fails")] + ["price_basis", "needed_by", "count", "open_question"])
        names = {s["id"]: s["name"] for s in SECTIONS}
        for s in SECTIONS:
            for it in K.ITEMS:
                if it["sec"] != s["id"]:
                    continue
                per = [v for c in K.CONFIG_IDS for v in ((it["per"][c][k] for k in ("qty", "eur", "lo", "hi", "fallback")) if it["per"][c] else ("", "", "", "", ""))]
                w.writerow([names[it["sec"]], it["id"], it["name"], it["spec"], it["unit"], it["how"], it["frm"], it["who"], it["state"], it["prio"]] + per +
                           [it["basis"], it["need"], it["calc"], it["ask"]])
    print(f"{len(K.ITEMS)} items in {len(SECTIONS)} sections, {len(K.CABLES)} cable groups. Written: out/test_items.json, out/test_items.csv")
    for c in CONFIGS:
        t = totals(c["id"])
        n = sum(cable_count(k["id"])[c["id"]] for k in CABLE_KINDS)
        print(f"  {c['name']:24s} {t['n']:3d} items, {t['secured']:2d} secured | needed €{t['need']:,} ({t['need_lo']:,}–{t['need_hi']:,}) | "
              f"upgrades €{t['up']:,} | if loans fail +€{t['fb']:,} | {n} LEMO cables")


if __name__ == "__main__":
    main()
