"""How much do 3 or 4 small plastics per arm give over 2? (Dylan, budget notes of 7 Dec 2026)

    python3 slot1_feasibility/plastics_count.py      # ~1 min; writes slot1_feasibility/out/plastics_count.csv

A toy, not Geant4. It reuses the geometric toy of x17_facility_search/lnl/plastic_size.py, which is calibrated on the
Geant4 pair-tags of the n_TOF arms (T_MM = 0.03 X0, E_TH = 5.25 MeV, out/plastics/calib.csv there): straight leptons
from the beam spot, Highland scattering in the Micromegas and the SiPM wall, a leg needs the MM active area, a read-out
SiPM bar and (here) the face of a plastic. Only the two opposite arms of the LNL test are kept (toy arms 0 and 1).

Since 4 Dec the PAIR trigger is the SiPM walls alone (plan.py S10), so the plastics no longer decide which pairs are
recorded. They measure the energy: a pair has its energy sum only if both legs hit a plastic. The question is therefore
the fraction of the recorded pairs (wall-only, opposite arms) whose two legs both land on a plastic.

Each bar is 20 cm across (u) x 30 cm along the beam (v) x 2 cm, with its light guide and PMT on a 20 cm edge (the short
edge, Dylan, 7 Dec), so the guide points along the beam. Bars sit 3 mm apart (SimConfig backscint_gap_cm). Layouts:
  2 per arm   two bars side by side across the arm, as at n_TOF: 40 x 30 cm
  3 per arm   three bars side by side across the arm: 60.6 x 30 cm (guides all on one end, or alternating)
  4 per arm   two columns of two, guides out at both ends along the beam: 40 x 60.6 cm
  4 across    four bars side by side: 80.9 x 30 cm (wider than the wall's shadow; for comparison)
  liquid      the liquid calorimeter's face in place of the plastics, 58 x 58 cm (2 bars) or 60 x 60 cm (3 bars)
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path.home() / "PycharmProjects" / "x17_facility_search" / "lnl"))
import plastic_size as PS  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanics"))
import ntof_frame as NF  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
T_MM, E_TH = 0.03, 5.25          # the toy's calibration (plastic_size.py out/plastics/calib.csv)
DEPTH = 210.0                     # plastic front behind the MM window, as at n_TOF (PLASTIC_DW_ASBUILT 205-209 mm)
G = 3.0                           # gap between wrapped bars
W, L = 200.0, 300.0               # one bar: across (u), along the beam (v)


def span(n, w):                   # the intervals of n pieces of width w in a row, centred, 3 mm apart
    tot = n * w + (n - 1) * G
    return [(-tot / 2 + i * (w + G), -tot / 2 + i * (w + G) + w) for i in range(n)]


# Guides along the beam ("beam"): the bars as at n_TOF, 20 cm across and 30 cm along the beam, at the n_TOF depth.
# Guides across the arm ("side"): the bars turned by 90 degrees, 30 cm across and 20 cm along the beam; their PMTs run
# across the arm past the n_TOF frame's corner posts. With the frame from the CAD (10 Dec 2026, mechanics/ntof_frame.py)
# they clear the posts at the n_TOF depth, so the plastics stay at r = 414 mm (with the photo estimate of the frame
# they had to start at 424 mm, 10 mm deeper). name: (bars per arm, u intervals, v intervals, depth, guides)
BASE = "2 per arm, as at n_TOF"
D_SIDE = DEPTH + NF.plastics_start(20.0, 29.0) - 414.0
LAYOUTS = {
    "2 per arm, as at n_TOF": (2, span(2, W), span(1, L), DEPTH, "beam"),
    "3 per arm, side by side": (3, span(3, W), span(1, L), DEPTH, "beam"),
    "4 per arm, 2 x 2": (4, span(2, W), span(2, L), DEPTH, "beam"),
    "4 per arm, side by side": (4, span(4, W), span(1, L), DEPTH, "beam"),
    "2 per arm, turned": (2, span(1, L), span(2, W), D_SIDE, "side"),
    "3 per arm, turned": (3, span(1, L), span(3, W), D_SIDE, "side"),
    "4 per arm, turned 2 x 2": (4, span(2, L), span(2, W), D_SIDE, "side"),
}
# The liquid calorimeter in place of the plastics (8 Dec, for planning/reach_cost.py): one square face per arm, where the
# item list puts it (planning/test_items.py LIQ_FACE: it starts where its PMTs pass the frame's corner posts, and its
# face keeps the angle of 55 cm at 37.4 cm). per_arm = the number of bars; the bars leave no gap in this toy.
R_PLAST = 414.0                   # the n_TOF plastics' front (mm from the beam), which is DEPTH behind the MM window
for _n, _rb in ((2, 29.0), (3, 41.0)):   # 2 bars with 2" PMTs, 3 bars with 3" PMTs
    _r0 = NF.liquid_start(80.0, _rb)
    _f = NF.liquid_face(_r0)
    LAYOUTS[f"liquid face {_f / 10:.0f} x {_f / 10:.0f} cm, {_n} bars per arm"] = (
        _n, [(-_f / 2, _f / 2)], [(-_f / 2, _f / 2)], DEPTH + _r0 - R_PLAST, "liquid")
# The big plastics of slot 2 (one 78 x 80 x 5 cm plate per arm, where the bars were), to check the toy against the
# Geant4 big-plastics rows of FEASIBILITY_SIM section 19.3.
LAYOUTS["big plastic 78 x 80 cm"] = (1, [(-390.0, 390.0)], [(-400.0, 400.0)], DEPTH, "plate")
# Arm sets: the two opposite arms of the LNL test (toy arms 0 and 1), and all four arms (slot 2), where a pair may also
# have its legs in two adjacent arms.
ARMS = {2: (0, 1), 4: (0, 1, 2, 3)}


def on_plastic(Lp, us, vs, depth):
    u, v = Lp.at_plastic(depth)
    inu = np.zeros(len(u), bool)
    for a, b in us:
        inu |= (u > a) & (u < b)
    inv = np.zeros(len(v), bool)
    for a, b in vs:
        inv |= (v > a) & (v < b)
    return inu & inv


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    N = 3_000_000
    S = {k: PS.Sample(k, N, 20 + i, T_MM) for i, k in enumerate(("X17", "M1", "E1"))}
    rng = np.random.default_rng(7)
    res = []
    th = {k: PS.smear(s.theta, rng) for k, s in S.items()}     # one smearing per sample, drawn in the order of the samples
    for na, arms in ARMS.items():
        for k, s in S.items():
            a0, a1 = s.L[0].arm, s.L[1].arm
            opp = s.mm2 & np.isin(a0, arms) & np.isin(a1, arms)                  # one lepton in each of two arms of the set
            wall = opp & PS.leg(s.L[0], E_TH, ("none",), DEPTH, 20) & PS.leg(s.L[1], E_TH, ("none",), DEPTH, 20)
            win = (th[k] >= 125) & (th[k] < 155)
            for name, (n, us, vs, dep, gd) in LAYOUTS.items():
                p0, p1 = on_plastic(s.L[0], us, vs, dep), on_plastic(s.L[1], us, vs, dep)
                both, one = wall & p0 & p1, wall & (p0 | p1)
                res.append(dict(sample=k, layout=name, per_arm=n, guides=gd, depth_mm=dep, recorded=wall.sum() / N, both=both.sum() / N,
                                one=one.sum() / N, both_win=(both & win).sum() / N, recorded_win=(wall & win).sum() / N, arms=na))
    for na in ARMS:
        sel = [r for r in res if r["arms"] == na]
        base = {r["sample"]: r for r in sel if r["layout"] == BASE}
        for r in sel:
            b = base[r["sample"]]
            r["frac_both"] = r["both"] / r["recorded"]
            r["gain_both"] = r["both"] / b["both"]
            r["gain_both_win"] = r["both_win"] / b["both_win"]
        # days to 3 sigma with the energy sum on both legs: B / S^2 in the 125-155 deg window (X17 signal, M1 + E1 IPC)
        print(f"--- {na} arms ---")
        print(f"{'layout':40s} {'X17 both/recorded':>18s} {'X17 gain':>9s} {'X17 gain 125-155':>17s} {'IPC gain':>9s} {'days rel.':>9s}")
        for name in LAYOUTS:
            x = next(r for r in sel if r["sample"] == "X17" and r["layout"] == name)
            bm = sum(r["both_win"] for r in sel if r["sample"] in ("M1", "E1") and r["layout"] == name)
            bm0 = sum(r["both_win"] for r in sel if r["sample"] in ("M1", "E1") and r["layout"] == BASE)
            days = (bm / x["both_win"] ** 2) / (bm0 / base["X17"]["both_win"] ** 2)
            for r in sel:
                if r["layout"] == name:
                    r["days_rel"] = days
            print(f"{name:40s} {x['frac_both']:18.2f} {x['gain_both']:9.2f} {x['gain_both_win']:17.2f} {bm / bm0:9.2f} {days:9.2f}")
    cols = [c for c in res[0] if c != "arms"] + ["arms"]      # the column of 8 Dec (2 or 4 arms) goes last
    with open(OUT / "plastics_count.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(res)
    print("->", OUT / "plastics_count.csv")


if __name__ == "__main__":
    main()
