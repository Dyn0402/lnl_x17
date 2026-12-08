"""Reach against cost for the two-arm test: a handful of set-ups, each with its cash and its reach (8 Dec 2026, Dylan).

    python3 planning/reach_cost.py      # prints the table; plan.py puts data() into plan.json (page tab "Reach vs cost")

Dylan, 8 Dec: "a plot of reach on y axis and cost on x axis for different scenarios (hopefully 5 or so). Let's factor
out all common costs like transport and such."

COST. The cash of a set-up comes from the item list (planning/test_items.py, needed items only). The part that every
set-up pays (shipping, mission, gas, stand, rentals ...) is the COMMON cost: for each item, the smallest cash over the
set-ups. A scenario's cost is its total minus the common cost, plus the Al end piece if it has one.

REACH. Only two numbers per holder are Geant4: the two-arm days to 3 sigma at R(ATOMKI) with the SiPM walls and two small
plastics per arm, no liquid (planning/two_arm_estimates.py: sim2arm pass 4 + L19 for the built Cu hemisphere, R10 for
the Al ogive + Cu liner; 11 um Li, horizontal pair, MM pointing + 0.6 ns TOF). Every other scenario is that anchor times
toy factors, so it is a SCALING ESTIMATE until the Geant4 run of plan.py task S14 replaces it:

  days = Geant4 anchor(holder) x f_geo x f_E

  f_geo  the pairs with an energy on both legs, as B/S^2 in the 125-155 deg window of the geometric toy
         (slot1_feasibility/plastics_count.py, out/plastics_count.csv, column days_rel; PLASTICS_COUNT.md section 3).
         1 for two plastics per arm (the anchor: its trigger asked for a plastic on both legs, so the same pairs).
  f_E    the energy response behind the walls, from the liquid's pair toy (liquid/out/liquid_builds.csv over the
         depth-scan row "2 cm, 10 pe/MeV" of liquid/out/depth_scan.csv, two arms; LIQUID_PLAN.md sections 4-5).
         1 for the small plastics: 2 cm of plastic stops no X17 lepton, as in the anchor ("LS off": the 18.15 and
         15.1 MeV pairs have the same energy sum, x17_facility_search lnl/FEASIBILITY_SIM.md section 14).

The marker is the toy at face value. The bar's far end has the toy's gain halved (days x 2, never above the anchor):
the pair toy has no cosmics and no external conversions and was about x2 optimistic in days where Geant4 has checked it
(LIQUID_PLAN.md section 5, R10_AL_OGIVE.md section 0). The near end is the Geant4 anchor's low end times the factors.
"""
from __future__ import annotations

import csv
from pathlib import Path

import test_items as TI
import two_arm_estimates as E

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

FILM = "11 µm Li (recommended)"
GEOM, VETO, STACK0 = "horizontal pair", "MM pointing + 0.6 ns TOF", "SiPM wall + small plastics (no liquid)"
HOLDERS = dict(cu=dict(name="Cu hemisphere (built)", target="Cu hemisphere (built)", cash=0),
               al=dict(name="Al end piece", target="Al ogive + Cu liner (lighter)", item="alcap"))
#: the 4 extra plastics of the baseline cost EUR 157 of cash (slot1_feasibility/PLASTICS_COUNT.md section 4), so the
#: anchor (2 per arm, as at n_TOF) is the baseline minus that
PLAST2_SAVING = 157
TOY_OPTIMISM = 2.0      # days: the far end of the bar

#: (id, name, item-list set-up, holder, energy group, geometric-toy layout, liquid build, what changes)
SCENARIOS = [
    ("p2", "2 small plastics per arm", "plast", "cu", "plast", "2 per arm, as at n_TOF", None,
     "The set-up of the Geant4 study: the n_TOF arms as they ran, two plastics behind each wall, no liquid."),
    ("p4", "4 small plastics per arm (budget baseline)", "plast", "cu", "plast", "4 per arm, turned 2 x 2", None,
     "All 8 n_TOF plastics, as a turned 2 × 2 behind each wall. The plastics and their PMTs are borrowed."),
    ("p4al", "4 small plastics + Al end piece", "plast", "al", "plast", "4 per arm, turned 2 x 2", None,
     "The baseline with the lighter aluminium end piece in place of the built Cu hemisphere."),
    ("l2", "Liquid, 2 bars per arm", "liq2", "cu", "liq2", "liquid face 58 x 58 cm, 2 bars per arm", "55x55x8, 2 bars, the plastics' 2\" PMTs",
     "The JUNO liquid, 8 cm deep in 2 acrylic bars per arm, in place of the plastics, read by the 8 borrowed 2″ PMTs."),
    ("l2al", "Liquid, 2 bars + Al end piece", "liq2", "al", "liq2", "liquid face 58 x 58 cm, 2 bars per arm", "55x55x8, 2 bars, the plastics' 2\" PMTs",
     "The liquid with 2 bars per arm and the lighter aluminium end piece."),
    ("l3", "Liquid, 3 bars per arm, 3″ PMTs", "liq3", "cu", "liq3", "liquid face 60 x 60 cm, 3 bars per arm", "55x55x8, 3 bars, 3\" PMTs",
     "The liquid in 3 bars per arm with 12 new 3″ PMTs: about twice the light of the 2″ tubes."),
    ("l3al", "Liquid, 3 bars, 3″ PMTs + Al end piece", "liq3", "al", "liq3", "liquid face 60 x 60 cm, 3 bars per arm", "55x55x8, 3 bars, 3\" PMTs",
     "The liquid with 3 bars per arm, 3″ PMTs and the lighter aluminium end piece."),
]
GROUPS = [dict(id="plast", name="Small plastics"), dict(id="liq2", name="Liquid, 2 bars per arm (2″ PMTs)"),
          dict(id="liq3", name="Liquid, 3 bars per arm (3″ PMTs)")]


def _csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def anchors() -> dict:
    """Geant4 two-arm days of 24 h to 3 sigma (lo, central, hi) per holder, no liquid."""
    rows = E.film_rows(FILM, E.sim_rows("li11"), E.sim_rows(""), E.sim_rows("li11", E.OG_TAG), E.sim_rows("", E.OG_TAG),
                       *next(((t, tag) for tag in E.AL_TAGS if (t := E.sim_rows("li11", tag))), (None, None)))
    out = {}
    for h, d in HOLDERS.items():
        r = next(r for r in rows if r["target"] == d["target"] and r["energy_stack"] == STACK0 and r["geometry"] == GEOM and r["veto"] == VETO)
        assert r["source"].startswith("Geant4"), (h, r["source"])
        out[h] = dict(d=(r["d2_lo"], r["d2_c"], r["d2_hi"]), source=r["source"])
    return out


def toy_factors() -> tuple[dict, dict, float]:
    geo = {r["layout"]: dict(f=float(r["days_rel"]), frac=float(r["frac_both"]))
           for r in _csv(ROOT / "slot1_feasibility" / "out" / "plastics_count.csv") if r["sample"] == "X17"}
    builds = {r["label"]: dict(days_rel=float(r["days_rel"]), pe=float(r["pe_per_MeV"])) for r in _csv(ROOT / "liquid" / "out" / "liquid_builds.csv")}
    ref = next(float(r["days_rel"]) for r in _csv(ROOT / "liquid" / "out" / "depth_scan.csv")
               if r["geom"] == "arms2" and float(r["pe_per_MeV"]) == 10 and r["D_cm"] != "inf" and float(r["D_cm"]) == 2)
    return geo, builds, ref


def costs() -> dict:
    """Needed cash per set-up split into the common part (every set-up pays it) and the rest."""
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


def data() -> dict:
    A = anchors()
    geo, builds, e_ref = toy_factors()
    C = costs()
    byid = {it["id"]: it for it in TI.K.ITEMS}
    al = byid[HOLDERS["al"]["item"]]["per"][TI.DEFAULT_CONFIG]
    rows = []
    for sid, name, cfg, holder, grp, layout, build, what in SCENARIOS:
        f_geo = geo[layout]["f"]
        f_e = builds[build]["days_rel"] / e_ref if build else 1.0
        f = f_geo * f_e
        lo, c, hi = A[holder]["d"]
        est = f != 1.0
        d = (lo * f, c * f, min(hi * f * TOY_OPTIMISM, hi) if est else hi)
        sp = C["spec"][cfg]
        cost = [sp["c"], sp["lo"], sp["hi"]]
        if sid == "p2":
            cost = [max(0, v - PLAST2_SAVING) for v in cost]
        if holder == "al":
            cost = [cost[0] + al["eur"], cost[1] + al["lo"], cost[2] + al["hi"]]
        lim = [E.r90(v, E.DAYS_ON_RES) / E.R_ATOMKI for v in d]
        rows.append(dict(
            id=sid, name=name, cfg=cfg, holder=holder, grp=grp, what=what, est=est,
            cost=cost[0], cost_lo=cost[1], cost_hi=cost[2], total=C["common"] + cost[0],
            f_geo=round(f_geo, 3), f_e=round(f_e, 3), frac_both=round(geo[layout]["frac"], 3), pe=builds[build]["pe"] if build else None,
            days=[round(E.beam_days(v), 2) for v in d], lim=[round(v, 3) for v in lim],
            src=("Geant4: " + A[holder]["source"]) if not est else
                (f"scaling estimate: Geant4 anchor ({HOLDERS[holder]['name']}, no liquid) × {f_geo:.2f} (pairs with an energy on both legs, geometric toy)"
                 + (f" × {f_e:.2f} (energy response, liquid pair toy)" if build else ""))))
    # the cost-efficient frontier: the scenarios that no cheaper scenario beats
    best = None
    for r in sorted(rows, key=lambda r: (r["cost"], r["days"][1])):
        r["front"] = best is None or r["days"][1] < best
        if r["front"]:
            best = r["days"][1]
    ref = next(r for r in E.film_rows(FILM, E.sim_rows("li11"), E.sim_rows(""), None, None)
               if r["target"].startswith("Cu") and r["energy_stack"] == "+ liquid working" and r["geometry"] == GEOM and r["veto"] == VETO)
    other = [dict(name=it["name"], eur=it["per"][TI.DEFAULT_CONFIG]["eur"], sec=next(s["name"] for s in TI.SECTIONS if s["id"] == it["sec"]),
                  note=it["note"]) for it in TI.K.ITEMS
             if it["prio"] == "upgrade" and it["id"] != HOLDERS["al"]["item"] and it["per"][TI.DEFAULT_CONFIG]]
    return dict(
        updated=TI.UPDATED, scenarios=rows, groups=GROUPS, common=C["common"], common_secs=C["common_secs"],
        spec={c: C["spec"][c]["items"] for c in TI.K.CONFIG_IDS}, al=dict(name=byid["alcap"]["name"], eur=al["eur"], lo=al["lo"], hi=al["hi"]),
        run_beam_days=round(E.RUN_BEAM_DAYS, 1), megii=round(E.R_MEG2_90 / E.R_ATOMKI, 2),
        proposal=dict(days=ref["two_arm_days"], lim=ref["r90_over_atomki"]), toy_optimism=TOY_OPTIMISM, e_ref=round(e_ref, 2),
        other_upgrades=other, other_total=sum(o["eur"] for o in other))


def main() -> None:
    d = data()
    print(f"common cash (every set-up): €{d['common']:,}   run: {d['run_beam_days']} beam days at 1.10 MeV")
    print(f"{'scenario':44s} {'+cost':>8s} {'total':>8s} {'f_geo':>6s} {'f_E':>6s} {'beam days to 3σ':>22s} {'limit/ATOMKI':>18s}  front")
    for r in d["scenarios"]:
        print(f"{r['name']:44s} {r['cost']:8,d} {r['total']:8,d} {r['f_geo']:6.2f} {r['f_e']:6.2f} "
              f"{r['days'][1]:8.1f} ({r['days'][0]:.0f}–{r['days'][2]:.0f}){'':4s} {r['lim'][1]:6.2f} ({r['lim'][0]:.2f}–{r['lim'][2]:.2f})  "
              f"{'*' if r['front'] else ''} {'' if r['est'] else 'Geant4'}")
    print(f"proposal's reference row (Geant4, 2 cm liquid cells working): {d['proposal']['days']} beam days, {d['proposal']['lim']} ×")
    print(f"other upgrades with no reach number: €{d['other_total']:,}")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(HERE))
    main()
