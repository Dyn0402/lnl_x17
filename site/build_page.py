"""Build the LNL run-plan page for dylan-cern-site: one page for the two-arm test and the outlook to Phase 2.

    python3 site/build_page.py [--site ~/PycharmProjects/dylan-cern-site]

History: until 16 Dec 2026 there were two pages, lnl-feasibility.html (the plan, the proposal, the reach) and
lnl-test-items.html (the items and budget, the 3D model). They were merged, and on 16 Dec moved to lnl-run-plan.html;
both old addresses were removed (Dylan).

1. runs planning/plan.py (which reruns two_arm_estimates.py) -> planning/out/plan.json, and planning/model3d.py;
2. writes site/out/lnl-run-plan.html: site/page_template.html with the item list (planning/out/test_items.json, written by
   planning/test_items.py), the 3D model, the Trigger tab, and the plan tabs (site/plan_panes.html + site/plan.js, with the
   Predictions tab of site/predict_pane.html + predict.js + predict3d.js inside them);
3. if the site checkout exists: copies it to pages/facilities/, and the submitted proposal PDFs (proposal/out/submit/)
   and the page's files to facilities/lnl/.

Then, in the site repo: python3 scripts/build.py && scripts/deploy-eos.sh (or rsync the files).
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "out"

PAGE = "lnl-run-plan.html"


def js(obj) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(Path.home() / "PycharmProjects" / "dylan-cern-site"))
    a = ap.parse_args()
    S = ROOT / "site"
    subprocess.run([sys.executable, str(ROOT / "planning" / "plan.py")], check=True, stdout=subprocess.DEVNULL)
    plan = json.loads((ROOT / "planning" / "out" / "plan.json").read_text(encoding="utf-8"))
    items = json.loads((ROOT / "planning" / "out" / "test_items.json").read_text(encoding="utf-8"))
    # The 3D model tab: planning/model3d.py -> planning/out/model3d.json, drawn by site/model3d.js
    subprocess.run([sys.executable, str(ROOT / "planning" / "model3d.py")], check=True, stdout=subprocess.DEVNULL)
    model = json.loads((ROOT / "planning" / "out" / "model3d.json").read_text(encoding="utf-8"))
    # Predictions tab: sim2arm/predictions.py and sim2arm/events3d.py outputs, inlined into the plan script
    pred = (ROOT / "sim2arm" / "out" / "predictions.json").read_text(encoding="utf-8")
    evd = (ROOT / "sim2arm" / "out" / "events3d.json").read_text(encoding="utf-8")
    predict_js = (S / "predict.js").read_text(encoding="utf-8").replace("__PRED__", pred.replace("</", "<\\/")).replace(
        "__EVENTS__", evd.replace("</", "<\\/"))
    plan_js = (S / "plan.js").read_text(encoding="utf-8").replace("/*__PLAN__*/null", js(plan)).replace("/* PREDICT_JS */", predict_js)

    tpl = (S / "page_template.html").read_text(encoding="utf-8")
    for key, val in [("/*__DATA__*/null", js(items)), ("/*__MODEL__*/null", js(model)),
                     ("/* MODEL_3D */", (S / "model3d.js").read_text(encoding="utf-8")),
                     ("<!-- TRIGGER_PANE -->", (S / "trigger_pane.html").read_text(encoding="utf-8")),
                     ("/* TRIGGER_JS */", (S / "trigger.js").read_text(encoding="utf-8")),
                     ("<!-- PLAN_PANES -->", (S / "plan_panes.html").read_text(encoding="utf-8")),
                     ("<!-- PREDICT_PANE -->", (S / "predict_pane.html").read_text(encoding="utf-8")),
                     ("/* PREDICT_3D */", (S / "predict3d.js").read_text(encoding="utf-8")),
                     ("/* PLAN_JS */", plan_js)]:
        assert tpl.count(key) == 1, key
        tpl = tpl.replace(key, val)
    html = tpl
    OUT.mkdir(parents=True, exist_ok=True)
    for old in ["lnl-test-items.html", "lnl-feasibility.html"]:
        (OUT / old).unlink(missing_ok=True)
    (OUT / PAGE).write_text(html, encoding="utf-8")
    print("wrote", OUT / PAGE)
    # Files the page loads next to itself (lnl/...): the Micromegas CAD mesh of the 3D model (planning/mx17_cad_mesh.py)
    assets = sorted((S / "assets").glob("*"))
    (OUT / "lnl").mkdir(exist_ok=True)
    for f in assets:
        shutil.copy2(f, OUT / "lnl" / f.name)

    site = Path(a.site).expanduser()
    if not site.is_dir():
        print("no site checkout at", site, "- skipped the copy")
        return
    (site / "pages" / "facilities" / PAGE).write_text(html, encoding="utf-8")
    dst = site / "facilities" / "lnl"
    dst.mkdir(parents=True, exist_ok=True)
    # Item pictures (planning/test_items.py SHOP): site/img/items -> facilities/lnl/items, next to the page.
    pics = sorted((S / "img" / "items").glob("*"))
    if pics:
        (dst / "items").mkdir(exist_ok=True)
        for f in pics:
            shutil.copy2(f, dst / "items" / f.name)
        print(f"copied {len(pics)} item picture(s) ->", dst / "items")
    for f in assets:
        shutil.copy2(f, dst / f.name)
        print("copied", f.name, "->", dst)
    # The proposal as submitted on Indico on 10 Dec 2026 (abstract #34)
    for name in ["MX17_LNL_Proposal.pdf", "MX17_LNL_Abstract.pdf"]:
        shutil.copy2(ROOT / "proposal" / "out" / "submit" / name, dst / name)
        print("copied", name, "->", dst)


if __name__ == "__main__":
    main()
