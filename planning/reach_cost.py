"""Reach against cost for the whole programme: the two-arm test (slot 1) and the four-arm physics run (slot 2).

    python3 planning/reach_cost.py      # prints the table; plan.py puts data() into plan.json (page tab "Reach vs cost")

Dylan, 8 Dec 2026: "a plot of reach on y axis and cost on x axis for different scenarios (hopefully 5 or so). Let's factor
out all common costs like transport and such." Then: "extend this plot for the full program -- we're not even so concerned
with the reach for the 2 arm test, but good to put those points to show the improvements."

COST. Each stage has a COMMON cost that every scenario of the stage pays; it is not on the plot's axis.
  two arms   the item list (planning/test_items.py, needed items): for each item the smallest cash over its three set-ups.
  four arms  the Lean preset of the four-arm budget (x17_facility_search/budget/items.py: borrow all that can be borrowed;
             it has the small plastics borrowed, no liquid and LNL's own target holder).
A scenario's cost is what its energy detectors and its target holder add to the common cost. The four-arm liquid is
priced from the unit prices of the item list (bars, housings, PMTs ...), the big plastics from the four-arm budget.

REACH. Four numbers are Geant4: the days to 3 sigma at R(ATOMKI) with the SiPM walls and two small plastics per arm, no
liquid, for two arms and for four arms, on the built Cu hemisphere and on the Al ogive + Cu liner
(planning/two_arm_estimates.py: sim2arm pass 4 + L19, R10; 11 um Li, horizontal pair, MM pointing + 0.6 ns TOF).
Every other scenario is a SCALING ESTIMATE until a Geant4 run replaces it (plan.py S14):

  days = Geant4 anchor(arms, holder) x f_geo x f_E x K(holder)

  f_geo  the pairs with an energy on both legs, as B/S^2 in the 125-155 deg window of the geometric toy
         (slot1_feasibility/plastics_count.py, out/plastics_count.csv, days_rel, for 2 or 4 arms). 1 for two small
         plastics per arm (the anchor: its trigger asked for a plastic on both legs, so the same pairs).
  f_E    the energy response, from the liquid's pair toy (liquid/out/depth_scan.csv: days against depth and pe/MeV,
         over its row "2 cm, 10 pe/MeV"; liquid/out/liquid_builds.csv for the light of each build). 1 for the small
         plastics: 2 cm of plastic stops no X17 lepton, as in the anchor.
  K      the toy checked on the one upgrade that Geant4 has: the big plastics on four arms. Geant4 gives days x 0.031
         on the Cu ogive and x 0.013 on the Al ogive + Cu liner (FEASIBILITY_SIM.md section 19.3: big plastics,
         calibrated, over as built with the liquid off); the toy chain gives x 0.018 for the same plates. On the Cu
         holder the toy is therefore optimistic by x 1.7 (the holder's external conversions, which no energy cut
         removes) and K = 1.7. On the Al holder Geant4 is better than the toy; K = 1, and the Geant4 ratio is the
         near end of the bar. K applies only where f_E < 1.

The bar: near end = the low end of the Geant4 anchor times the toy at face value (times the Geant4 ratio on Al); far
end = twice the central days, never above the anchor (the pair toy was about x2 optimistic in days where Geant4 has
checked it: LIQUID_PLAN.md section 5, R10_AL_OGIVE.md section 0). For the big plastics the far end is x 2.5, the
"poor plates" row of section 19.3.
"""
from __future__ import annotations

import csv
import importlib.util
import math
from pathlib import Path

import test_items as TI
import two_arm_estimates as E

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FS = Path.home() / "PycharmProjects" / "x17_facility_search"

FILM = "11 µm Li (recommended)"
GEOM, VETO, STACK0 = "horizontal pair", "MM pointing + 0.6 ns TOF", "SiPM wall + small plastics (no liquid)"
HOLDERS = dict(cu=dict(name="Cu hemisphere (built)", target="Cu hemisphere (built)"),
               al=dict(name="Al end piece", target="Al ogive + Cu liner (lighter)"))
AL_ITEM = "alcap"
#: the 4 extra plastics of the baseline cost EUR 157 of cash (slot1_feasibility/PLASTICS_COUNT.md section 4), so the
#: anchor (2 per arm, as at n_TOF) is the baseline minus that
PLAST2_SAVING = 157
TOY_OPTIMISM = 2.0      # days: the far end of the bar
#: FEASIBILITY_SIM.md section 19.3, four arms, days to 3 sigma: big plastics (calibrated, poor plates) over "as built,
#: liquid off" (two_arm_estimates.FOUR_ARM). The Cu row is the Cu ogive; we use it for the built Cu hemisphere.
BIG_G4 = dict(cu=(1.4, 3.5, "Cu hemisphere (built)"), al=(0.4, 0.9, "Al ogive + Cu liner (lighter)"))
#: the big plate as a layer of the liquid toy: 5 cm of plastic (1.032 g/cm3) = 6.0 cm of LAB (0.86), 21 pe/MeV with the
#: borrowed 2" PMTs (x17_facility_search trigger_scint/TRIGGER_OPTIONS.md section 8, toy)
BIG_LAYER = (5.0 * 1.032 / 0.86, 21.0)
PLAST_LAYOUT, BIG_LAYOUT = "2 per arm, as at n_TOF", "big plastic 78 x 80 cm"
#: the liquid's face as the item list sizes it (test_items.LIQ_FACE, from the n_TOF frame), as plastics_count.py names it
LIQ2_LAYOUT, LIQ3_LAYOUT = (f"liquid face {TI.LIQ_FACE[n]:.0f} x {TI.LIQ_FACE[n]:.0f} cm, {n} bars per arm" for n in (2, 3))

GROUPS = [dict(id="plast", name="Small plastics"), dict(id="liq2", name="Liquid, 2″ PMTs"),
          dict(id="liq3", name="Liquid, 3″ PMTs"), dict(id="big", name="Big plastics")]

#: (id, arms, name, short label, holder, group, layout of the geometric toy, energy layer, what it is)
#: energy layer: None (small plastics), a label of liquid/out/liquid_builds.csv, or "big"
SCENARIOS = [
    ("p2", 2, "2 small plastics per arm", "2 small plastics per arm", "cu", "plast", PLAST_LAYOUT, None,
     "The set-up of the Geant4 study: the n_TOF arms as they ran, two plastics behind each wall, no liquid."),
    ("p4", 2, "4 small plastics per arm (budget baseline)", "4 small plastics per arm, the baseline", "cu", "plast", "4 per arm, turned 2 x 2", None,
     "All 8 n_TOF plastics, as a turned 2 × 2 behind each wall. The plastics and their PMTs are borrowed."),
    ("p4al", 2, "4 small plastics + Al end piece", "+ Al", "al", "plast", "4 per arm, turned 2 x 2", None,
     "The baseline with the lighter aluminium end piece in place of the built Cu hemisphere."),
    ("l2", 2, "Liquid, 2 bars per arm", "liquid, 2 bars per arm", "cu", "liq2", LIQ2_LAYOUT, "55x55x8, 2 bars, the plastics' 2\" PMTs",
     "The JUNO liquid, 8 cm deep in 2 acrylic bars per arm, in place of the plastics, read by the 8 borrowed 2″ PMTs."),
    ("l2al", 2, "Liquid, 2 bars + Al end piece", "+ Al", "al", "liq2", LIQ2_LAYOUT, "55x55x8, 2 bars, the plastics' 2\" PMTs",
     "The liquid with 2 bars per arm and the lighter aluminium end piece."),
    ("l3", 2, "Liquid, 3 bars per arm, 3″ PMTs", "liquid, 3 bars, 3″ PMTs", "cu", "liq3", LIQ3_LAYOUT, "55x55x8, 3 bars, 3\" PMTs",
     "The liquid in 3 bars per arm with 12 new 3″ PMTs: about twice the light of the 2″ tubes."),
    ("l3al", 2, "Liquid, 3 bars, 3″ PMTs + Al end piece", "+ Al", "al", "liq3", LIQ3_LAYOUT, "55x55x8, 3 bars, 3\" PMTs",
     "The liquid with 3 bars per arm, 3″ PMTs and the lighter aluminium end piece."),
    ("q2", 4, "Four arms, 2 small plastics per arm", "2 small plastics per arm", "cu", "plast", PLAST_LAYOUT, None,
     "The four arms as they ran at n_TOF, with C and D re-bulked: the 8 plastics that exist, two behind each wall."),
    ("q2al", 4, "Four arms, small plastics + Al end piece", "+ Al", "al", "plast", PLAST_LAYOUT, None,
     "The same with the lighter aluminium end piece."),
    ("qb", 4, "Four arms, big plastics", "big plastics", "cu", "big", BIG_LAYOUT, "big",
     "One 78 × 80 × 5 cm plate behind each wall, built in-house from raw slabs, read by the 8 borrowed PMTs; reworked arm frames."),
    ("qbal", 4, "Four arms, big plastics + Al end piece", "+ Al", "al", "big", BIG_LAYOUT, "big",
     "The big plastics with the lighter aluminium end piece."),
    ("q5", 4, "Four arms, liquid 5 cm, 2″ PMTs", "liquid 5 cm (the 70 L), 2″ PMTs", "cu", "liq2", LIQ2_LAYOUT, "4 arms: 55x55x5, 3 bars, 2\" PMTs",
     "The 70 L spread over four arms: 5 cm deep, 3 bars per arm, 24 PMTs of 2″ (the 8 borrowed ones and 16 more, priced as bought)."),
    ("q5al", 4, "Four arms, liquid 5 cm, 2″ PMTs + Al end piece", "+ Al", "al", "liq2", LIQ2_LAYOUT, "4 arms: 55x55x5, 3 bars, 2\" PMTs",
     "The 5 cm liquid on four arms with the lighter aluminium end piece."),
    ("q8", 4, "Four arms, liquid 8 cm, 3″ PMTs", "liquid 8 cm, 3″ PMTs", "cu", "liq3", LIQ3_LAYOUT, "4 arms: 55x55x8, 4 bars, 3\" (+30 L liquid)",
     "The full depth on four arms: 8 cm, 4 bars per arm, 32 new 3″ PMTs. It needs about 30 L more liquid, which has no price yet."),
    ("q8al", 4, "Four arms, liquid 8 cm, 3″ PMTs + Al end piece", "+ Al", "al", "liq3", LIQ3_LAYOUT, "4 arms: 55x55x8, 4 bars, 3\" (+30 L liquid)",
     "The 8 cm liquid on four arms with the lighter aluminium end piece."),
]


def _csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------------------------------------- reach
def anchors() -> dict:
    """Geant4 days of 24 h to 3 sigma (lo, central, hi) by (arms, holder), no liquid; and the proposal's reference rows."""
    rows = E.film_rows(FILM, E.sim_rows("li11"), E.sim_rows(""), E.sim_rows("li11", E.OG_TAG), E.sim_rows("", E.OG_TAG),
                       *next(((t, tag) for tag in E.AL_TAGS if (t := E.sim_rows("li11", tag))), (None, None)))
    out, ref = {}, {}
    for h, d in HOLDERS.items():
        sel = [r for r in rows if r["target"] == d["target"] and r["geometry"] == GEOM and r["veto"] == VETO]
        r = next(r for r in sel if r["energy_stack"] == STACK0)
        assert r["source"].startswith("Geant4") and r["four_arm_source"].startswith("Geant4"), (h, r["source"], r["four_arm_source"])
        out[2, h] = dict(d=(r["d2_lo"], r["d2_c"], r["d2_hi"]), source=r["source"])
        out[4, h] = dict(d=(r["d4_lo"], r["d4_c"], r["d4_hi"]), source=r["four_arm_source"])
        w = next(r for r in sel if r["energy_stack"] == "+ liquid working")
        ref[h] = {2: w["two_arm_days"], 4: w["four_arm_days"], "lim2": w["r90_over_atomki"]}
    return out, ref


class Toy:
    """The two toys: the geometric factor by (arms, layout) and the energy factor of a layer (depth, pe/MeV)."""

    def __init__(self):
        self.geo = {(int(r["arms"]), r["layout"]): dict(f=float(r["days_rel"]), frac=float(r["frac_both"]))
                    for r in _csv(ROOT / "slot1_feasibility" / "out" / "plastics_count.csv") if r["sample"] == "X17"}
        self.builds = {r["label"]: dict(days_rel=float(r["days_rel"]), pe=float(r["pe_per_MeV"]), depth=float(r["depth_cm"]))
                       for r in _csv(ROOT / "liquid" / "out" / "liquid_builds.csv")}
        self.grid = {}
        for r in _csv(ROOT / "liquid" / "out" / "depth_scan.csv"):
            d = 12.0 if r["D_cm"] == "inf" else float(r["D_cm"])
            self.grid[int(r["geom"][-1]), float(r["pe_per_MeV"]), d] = float(r["days_rel"])

    def e_ref(self, arms):
        return self.grid[arms, 10.0, 2.0]

    def layer(self, arms, depth, pe):
        """days_rel of a layer: bilinear in (log pe, depth) on the depth_scan grid, as liquid/toy/builds.py."""
        pes = sorted({k[1] for k in self.grid if k[0] == arms})
        ds = sorted({k[2] for k in self.grid if k[0] == arms})

        def at_depth(p):
            d = min(depth, ds[-1])
            j = max(i for i, x in enumerate(ds) if x <= d)
            if j == len(ds) - 1:
                return self.grid[arms, p, ds[j]]
            t = (d - ds[j]) / (ds[j + 1] - ds[j])
            return self.grid[arms, p, ds[j]] * (1 - t) + self.grid[arms, p, ds[j + 1]] * t

        i = max(i for i, x in enumerate(pes) if x <= pe)
        if i == len(pes) - 1:
            return at_depth(pes[i])
        t = (math.log(pe) - math.log(pes[i])) / (math.log(pes[i + 1]) - math.log(pes[i]))
        return at_depth(pes[i]) * (1 - t) + at_depth(pes[i + 1]) * t

    def f_e(self, arms, layer):
        if layer is None:
            return 1.0, None
        if layer == "big":
            return self.layer(arms, *BIG_LAYER) / self.e_ref(arms), BIG_LAYER[1]
        b = self.builds[layer]
        # the builds table lists four-arm builds under their own labels and the slot-1 builds for two arms
        return b["days_rel"] / self.e_ref(arms), b["pe"]


def calibration(toy: Toy) -> dict:
    """K(holder): the Geant4 big-plastics ratio of FEASIBILITY_SIM section 19.3 over the toy chain for the same plates."""
    t_big = toy.geo[4, BIG_LAYOUT]["f"] * toy.f_e(4, "big")[0]
    out = dict(toy=t_big)
    for h, (cal, poor, tgt) in BIG_G4.items():
        off = E.FOUR_ARM[(tgt, "off")][0]
        out[h] = dict(g4=cal / off, k=(cal / off) / t_big, poor=poor / cal)
    return out


# ---------------------------------------------------------------------------------------------- cost
def costs2() -> dict:
    """Two arms: needed cash per set-up of the item list, split into the common part and the rest."""
    items = [it for it in TI.K.ITEMS if it["prio"] == "need"]
    common, by_sec, spec = 0, {}, {c: dict(c=0, lo=0, hi=0, items=[]) for c in TI.K.CONFIG_IDS}
    for it in items:
        per = it["per"]
        m = min((per[c]["eur"] if per[c] else 0) for c in TI.K.CONFIG_IDS)
        mlo = min((per[c]["lo"] if per[c] else 0) for c in TI.K.CONFIG_IDS)
        mhi = min((per[c]["hi"] if per[c] else 0) for c in TI.K.CONFIG_IDS)
        if m:
            common += m
            by_sec[it["sec"]] = by_sec.get(it["sec"], 0) + m
        for c in TI.K.CONFIG_IDS:
            p = per[c]
            if p and p["hi"] - mhi > 0:
                s = spec[c]
                s["c"] += p["eur"] - m; s["lo"] += p["lo"] - mlo; s["hi"] += p["hi"] - mhi
                s["items"].append(dict(name=it["name"], eur=p["eur"] - m))
    for c in TI.K.CONFIG_IDS:
        assert common + spec[c]["c"] == TI.totals(c)["need"], (c, common, spec[c]["c"], TI.totals(c))
    names = {s["id"]: s["name"] for s in TI.SECTIONS}
    secs = sorted(({"name": names[k], "eur": v} for k, v in by_sec.items()), key=lambda x: -x["eur"])
    return dict(common=common, common_secs=secs, spec=spec)


def budget4():
    """The four-arm budget module (x17_facility_search/budget/items.py)."""
    spec = importlib.util.spec_from_file_location("mx17_budget_items", FS / "budget" / "items.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def costs4() -> dict:
    """Four arms: the Lean preset as the common cost, and the energy-detector options on top of it (c, lo, hi), with their lines."""
    B = budget4()
    it = {x["id"]: x for x in B.ITEMS}
    o = lambda i, k: next(x for x in it[i]["options"] if x["id"] == k)
    groups = {g["id"]: g["name"] for g in B.GROUPS}
    common, by_grp = [0, 0, 0], {}
    for x in B.ITEMS:
        c = o(x["id"], x["presets"]["lean"])["cost"]
        if c:
            lo, cc, hi = c
            common[0] += cc; common[1] += lo; common[2] += hi
            if cc:
                by_grp[groups[x["group"]]] = by_grp.get(groups[x["group"]], 0) + cc
    for i in ("plastics", "frames", "ls"):                       # Lean has no cash in what the scenarios change
        assert not any(o(i, it[i]["presets"]["lean"])["cost"]), i
    assert o("chamber", it["chamber"]["presets"]["lean"])["cost"] is None

    t = {x["id"]: x["per"] for x in TI.K.ITEMS}
    L2, L3 = "liq2", "liq3"
    u = lambda i, cfg, n: tuple(t[i][cfg][k] / n for k in ("eur", "lo", "hi"))      # unit price from the item list
    pmt2 = (t["pmt2"][L2]["fallback"] / 8, 1600, 3000)          # item list: EUR 2,200 with divider, costs.py EUR 1,600-3,000 (model)

    def total(lines):
        return dict(c=round(sum(n * p[0] for _, n, p in lines)), lo=round(sum(n * p[1] for _, n, p in lines)),
                    hi=round(sum(n * p[2] for _, n, p in lines)),
                    items=[dict(name=f"{name}" + (f" × {n:g}" if n != 1 else ""), eur=round(n * p[0])) for name, n, p in lines])

    def liquid(bars, pmt_name, n_pmt, pmt, tubes, proto):
        cfg = L2
        lines = [("Acrylic bars", bars, u("bars", cfg, 4)), ("Wrap, four arms", 2, u("wrap", cfg, 1)), ("Light-tight housings", 4, u("housing", cfg, 2)),
                 ("Optical grease, tubes", tubes, u("grease", cfg, 1)), ("Nitrogen bubbling kit", 1, u("n2kit", cfg, 1)),
                 ("Filling kit and containers", 1, u("fillkit", cfg, 1)), ("Retention trays", 5, u("trays", cfg, 3)),
                 ("Holders for the bars", 4, u("frames", cfg, 2)), ("Sample cell", 1, u("bench_cuvette", cfg, 1)), ("Spill kit", 1, u("spill", cfg, 1))]
        if proto:
            lines.append(("Prototype bar", 1, u("proto_bar", cfg, 1)))
        lines.append((pmt_name, n_pmt, pmt))
        return total(lines)

    lo_c_hi = lambda c: (c[1], c[0], c[2])                      # budget/items.py costs are (low, central, high)
    big = [("Big plates, built in-house: 4 × 78 × 80 × 5 cm, bought guides", 1, lo_c_hi(o("plastics", "diy5")["cost"])),
           ("Arm frames reworked for the plates", 1, lo_c_hi(o("frames", "do")["cost"]))]
    pmt2_cash = round(16 * pmt2[0])
    spec = dict(
        plast=dict(c=0, lo=0, hi=0, items=[]),
        big=total(big),
        liq2=liquid(12, "2″ PMTs to add to the 8 borrowed ones, priced as bought", 16, pmt2, 2, True),
        liq3=liquid(16, "3″ PMTs with bases and mu-metal", 32, u("pmt3", L3, 12), 3, False))
    secs = sorted(({"name": k, "eur": round(v)} for k, v in by_grp.items()), key=lambda x: -x["eur"])
    return dict(common=round(common[0]), common_lo=round(common[1]), common_hi=round(common[2]), common_secs=secs, spec=spec, updated=B.UPDATED,
                pmt2_cash=pmt2_cash)


# ---------------------------------------------------------------------------------------------- the table
def data() -> dict:
    A, REF = anchors()
    toy = Toy()
    K = calibration(toy)
    C = {2: costs2(), 4: costs4()}
    byid = {it["id"]: it for it in TI.K.ITEMS}
    al = byid[AL_ITEM]["per"][TI.DEFAULT_CONFIG]
    cfg2 = dict(plast="plast", liq2="liq2", liq3="liq3")
    rows = []
    for sid, arms, name, short, holder, grp, layout, layer, what in SCENARIOS:
        g = toy.geo[arms, layout]
        f_geo = g["f"]
        f_e, pe = toy.f_e(arms, layer)
        k = K[holder]["k"] if layer else 1.0
        kc = max(1.0, k)
        f = f_geo * f_e
        lo, c, hi = A[arms, holder]["d"]
        est = f != 1.0
        far = K[holder]["poor"] if layer == "big" else TOY_OPTIMISM
        d = (lo * f * min(1.0, k), c * f * kc, min(hi * f * kc * far, hi) if est else hi)
        sp = C[arms]["spec"][cfg2[grp] if arms == 2 else grp]
        cost = [sp["c"], sp["lo"], sp["hi"]]
        if sid == "p2":
            cost = [max(0, v - PLAST2_SAVING) for v in cost]
        if holder == "al":
            cost = [cost[0] + al["eur"], cost[1] + al["lo"], cost[2] + al["hi"]]
        if arms == 4 and grp == "liq2":      # the 16 extra 2" PMTs are the largest line, and they may be lent
            what += f" If the 16 PMTs can be borrowed, the cost is €{cost[0] - C[4]['pmt2_cash']:,}."
        lim = [E.r90(v, E.DAYS_ON_RES) / E.R_ATOMKI for v in d]
        fac = f"× {f_geo:.2f} (pairs with an energy on both legs, geometric toy)" + (f" × {f_e:.2f} (energy response, pair toy)" if layer else "") + \
              (f" × {kc:.1f} (toy checked on the Geant4 big plastics, Cu holder)" if layer and kc > 1 else "")
        rows.append(dict(
            id=sid, arms=arms, name=name, short=short, holder=holder, grp=grp, what=what, est=est,
            cost=cost[0], cost_lo=cost[1], cost_hi=cost[2], total=C[arms]["common"] + cost[0],
            f_geo=round(f_geo, 3), f_e=round(f_e, 3), k=round(kc, 2), frac_both=round(g["frac"], 3), pe=pe,
            days=[round(E.beam_days(v), 2) for v in d], lim=[round(v, 3) for v in lim],
            src=("Geant4: " + A[arms, holder]["source"]) if not est else
                f"scaling estimate: Geant4 anchor ({arms} arms, {HOLDERS[holder]['name']}, no liquid) {fac}"))
    for arms in (2, 4):      # per stage: the scenarios that no cheaper scenario of the stage beats
        best = None
        for r in sorted((r for r in rows if r["arms"] == arms), key=lambda r: (r["cost"], r["days"][1])):
            r["front"] = best is None or r["days"][1] < best
            if r["front"]:
                best = r["days"][1]
    other = [dict(name=it["name"], eur=it["per"][TI.DEFAULT_CONFIG]["eur"], note=it["note"]) for it in TI.K.ITEMS
             if it["prio"] == "upgrade" and it["id"] != AL_ITEM and it["per"][TI.DEFAULT_CONFIG]]
    stages = [
        dict(arms=2, name="Two arms: the feasibility test (slot 1)", common=C[2]["common"], common_secs=C[2]["common_secs"],
             common_src="the item list: for each needed item, the smallest cash over the three set-ups",
             spec={c: C[2]["spec"][c]["items"] for c in TI.K.CONFIG_IDS}),
        dict(arms=4, name="Four arms: the physics run (slot 2)", common=C[4]["common"], common_lo=C[4]["common_lo"], common_hi=C[4]["common_hi"],
             common_secs=C[4]["common_secs"],
             common_src=f"the Lean preset of the four-arm budget ({C[4]['updated']}): everything borrowed that can be borrowed",
             spec={g: C[4]["spec"][g]["items"] for g in C[4]["spec"]}),
    ]
    return dict(
        updated=TI.UPDATED, scenarios=rows, groups=GROUPS, stages=stages,
        al=dict(name=byid[AL_ITEM]["name"], eur=al["eur"], lo=al["lo"], hi=al["hi"]),
        run_beam_days=round(E.RUN_BEAM_DAYS, 1), megii=round(E.R_MEG2_90 / E.R_ATOMKI, 2),
        proposal=dict(days=REF["cu"][2], lim=REF["cu"]["lim2"]),
        anchor2_al=round(E.beam_days(A[2, "al"]["d"][1]), 1),
        g4_liquid_working={h: {a: REF[h][a] for a in (2, 4)} for h in REF},
        toy_optimism=TOY_OPTIMISM, e_ref={a: round(toy.e_ref(a), 2) for a in (2, 4)},
        calib=dict(toy=round(K["toy"], 4), cu=round(K["cu"]["g4"], 4), al=round(K["al"]["g4"], 4), k_cu=round(K["cu"]["k"], 2), k_al=round(K["al"]["k"], 2),
                   poor=round(K["cu"]["poor"], 1)),
        other_upgrades=other, other_total=sum(o["eur"] for o in other))


def main() -> None:
    d = data()
    c = d["calib"]
    print(f"toy checked on the big plastics, four arms: toy × {c['toy']:.3f}; Geant4 × {c['cu']:.3f} (Cu ogive), × {c['al']:.3f} (Al): K = {c['k_cu']}, {c['k_al']}")
    for st in d["stages"]:
        print(f"\n{st['name']}: common cash €{st['common']:,} ({st['common_src']})")
        print(f"  {'scenario':48s} {'+cost':>8s} {'f_geo':>6s} {'f_E':>6s} {'K':>5s} {'beam days to 3σ':>22s} {'limit/ATOMKI':>18s}")
        for r in (r for r in d["scenarios"] if r["arms"] == st["arms"]):
            print(f"  {r['name']:48s} {r['cost']:8,d} {r['f_geo']:6.2f} {r['f_e']:6.2f} {r['k']:5.2f} "
                  f"{r['days'][1]:8.1f} ({r['days'][0]:.1f}–{r['days'][2]:.1f}){'':3s} {r['lim'][1]:6.2f} ({r['lim'][0]:.2f}–{r['lim'][2]:.2f})  "
                  f"{'' if r['front'] else 'beaten '}{'' if r['est'] else 'Geant4'}")
    print(f"\nGeant4 with the 2 cm liquid cells working (beam days, 2 / 4 arms): {d['g4_liquid_working']}")
    print(f"other upgrades with no reach number: €{d['other_total']:,}")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(HERE))
    main()
