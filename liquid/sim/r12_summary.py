"""Figure 6 of CELL_DESIGN.md: the beam days to 3 sigma of runs R12n (13 Dec) and R12, for the ten calorimeters, and the two baseline options
against their cost.

    python3 liquid/sim/r12_summary.py     # reads liquid/out/cell_nd_reach_v1.csv, writes liquid/out/fig6_r12_reach.{png,csv}

Costs (four arms, k EUR, central (low-high)) are those of x17_facility_search/trigger_scint/SCINT_OPTIONS.md Table 1
(9 Dec 2026); the PVT plate also at TNE's raw-plate price. No quote exists for either.
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parents[1] / "out"
ORDER = [("pvt5n", "R12n: PVT plate 5 cm"), ("pvt8n", "R12n: PVT plate 8 cm"), ("lab8n", "R12n: LAB 8 cm, 4 mm window"),
         ("lab45n", "R12n: LAB 4.5 cm, 4 mm window"),
         ("pvt5", "R12: PVT plate 5 cm"), ("pvt8", "R12: PVT plate 8 cm"), ("thin8", "R12: LAB 8 cm, 2 mm window"),
         ("lab8", "R12: LAB 8 cm, 4 mm window"), ("thin5", "R12: LAB 5 cm, 2 mm window"), ("lab5", "R12: LAB 5 cm, 4 mm window")]
COST4 = {"lab45n": (9, 4, 21, None), "pvt5n": (16, 9, 62, 30)}   # four arms: central, low, high, central at TNE's price
# R12n (13 Dec): the 64 x 58 cm plate holds 10 % more PVT than 58 x 58; only the raw-plate part of the cost is scaled
# (+0.5 k EUR at Pierfrancesco's price, +1.8 k EUR at TNE's).  The LAB cell keeps its cost (same liquid, a little more
# acrylic).  Scaling estimates, not quotes.

rows = list(csv.DictReader(open(OUT / "cell_nd_reach_v1.csv")))
get = {(r["variant"], r["pair"], r["resp"]): r for r in rows}
table = []
for v, name in ORDER:
    for resp in ("LNL calibrated", "big plates, poor"):
        r = get[(v, "all", resp)]
        table.append(dict(variant=v, name=name, resp=resp, ecut=r["ecut"], days=float(r["days_floor1"]),
                          half_a=float(r["half_a_floor1"]), half_b=float(r["half_b_floor1"]),
                          days_horiz=float(get[(v, "horiz", resp)]["days_floor1"]),
                          days_vert=float(get[(v, "vert", resp)]["days_floor1"]),
                          S_win=float(r["S_win"]), Bbeam_win=float(r["Bbeam_win"]), Bcos_win=float(r["Bcos_win"])))
with open(OUT / "fig6_r12_reach.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(table[0]))
    w.writeheader()
    w.writerows(table)

fig, (a, b) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw=dict(width_ratios=[1.5, 1]))
y = range(len(ORDER))
for k, (resp, col, lab) in enumerate((("LNL calibrated", "#2a6fb0", "calibrated (0.20 √MeV, 5 %)"),
                                      ("big plates, poor", "#d08a2b", "poor (0.35 √MeV, 15 %)"))):
    d = [next(t for t in table if t["variant"] == v and t["resp"] == resp) for v, _ in ORDER]
    yy = [i + (k - 0.5) * 0.36 for i in y]
    a.barh(yy, [t["days"] for t in d], height=0.34, color=col, label=lab)
    for yi, t in zip(yy, d):
        a.plot([t["half_a"], t["half_b"]], [yi, yi], "k|", ms=9)
        a.text(t["days"] + 2, yi, f"{t['days']:.0f}", va="center", fontsize=8)
a.set_yticks(list(y))
a.set_yticklabels([n for _, n in ORDER])
a.invert_yaxis()
a.set_xlabel("beam days to 3σ at 1 µA (four arms, all pairs)")
a.set_title("R12n (n_TOF distance, 64 × 58 cm) and R12 (closer, 58 × 58 cm)")
a.axhline(3.5, color="0.6", lw=0.8)
a.plot([], [], "k|", ms=9, label="the two MC halves")
a.set_xlim(0, max(t["days"] for t in table) * 1.15)
a.legend(loc="upper right", fontsize=8, title="energy response", title_fontsize=8)

for v, name, col in (("lab45n", "LAB cell 64 × 58 × 4.5 cm (fits the 70 L)", "#2a6fb0"),
                      ("pvt5n", "PVT plate 64 × 58 × 5 cm", "#b03a2e")):
    c, lo, hi, tne = COST4[v]
    d = next(t for t in table if t["variant"] == v and t["resp"] == "LNL calibrated")["days"]
    b.errorbar([c], [d], xerr=[[c - lo], [hi - c]], fmt="s", color=col, capsize=4, label=name)
    if tne:
        b.plot([tne], [d], "|", color=col, ms=14, mew=2)
        b.annotate("at TNE's\nplate price", (tne, d), xytext=(tne + 1, d + 3), fontsize=8, color=col)
b.set_xlabel("cost of the calorimeters, four arms (k€)")
b.set_ylabel("beam days to 3σ (calibrated)")
b.set_xlim(0, 66)
b.set_ylim(0, 60)
b.set_title("The two baseline options (R12n)")
b.legend(loc="lower right", fontsize=8)
fig.tight_layout()
fig.savefig(OUT / "fig6_r12_reach.png", dpi=130)
print("wrote", OUT / "fig6_r12_reach.png")
