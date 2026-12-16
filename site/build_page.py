"""Build the LNL page for dylan-cern-site: one page for the two-arm test and the outlook to Phase 2.

    python3 site/build_page.py [--site ~/PycharmProjects/dylan-cern-site]

Until 16 Dec 2026 there were two pages, lnl-feasibility.html (the plan, the proposal, the reach) and lnl-test-items.html
(the items and budget, the 3D model). They are now one page, served at lnl-test-items.html (the address collaborators
already have, with its comments); lnl-feasibility.html redirects to it, tab by tab.

1. runs planning/plan.py (which reruns two_arm_estimates.py) -> planning/out/plan.json, and planning/model3d.py;
2. writes site/out/lnl-test-items.html: site/page_template.html with the item list (planning/out/test_items.json, written by
   planning/test_items.py), the 3D model, the Trigger tab, and the plan tabs (site/plan_panes.html + site/plan.js, with the
   Predictions tab of site/predict_pane.html + predict.js + predict3d.js inside them); and site/out/lnl-feasibility.html,
   the redirect;
3. if the site checkout exists: copies both to pages/facilities/ and the submitted proposal PDFs (proposal/out/submit/)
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

# lnl-feasibility.html: the old page's tabs map onto the merged page's (OLD_TAB in page_template.html does the rest)
REDIRECT = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">
<title>LNL X17: moved</title>
<meta http-equiv="refresh" content="0; url=lnl-test-items.html">
<script>location.replace("lnl-test-items.html" + (location.hash || ""));</script>
</head><body style="font-family:system-ui,sans-serif;padding:2em">
<p>The LNL feasibility page and the item list are now one page: <a href="lnl-test-items.html">LNL X17: two-arm test and Phase 2</a>.</p>
</body></html>
"""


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
    (OUT / "lnl-test-items.html").write_text(html, encoding="utf-8")
    (OUT / "lnl-feasibility.html").write_text(REDIRECT, encoding="utf-8")
    print("wrote", OUT / "lnl-test-items.html", "and the redirect", OUT / "lnl-feasibility.html")
    # Files the page loads next to itself (lnl/...): the Micromegas CAD mesh of the 3D model (planning/mx17_cad_mesh.py)
    assets = sorted((S / "assets").glob("*"))
    (OUT / "lnl").mkdir(exist_ok=True)
    for f in assets:
        shutil.copy2(f, OUT / "lnl" / f.name)

    site = Path(a.site).expanduser()
    if not site.is_dir():
        print("no site checkout at", site, "- skipped the copy")
        return
    (site / "pages" / "facilities" / "lnl-test-items.html").write_text(html, encoding="utf-8")
    (site / "pages" / "facilities" / "lnl-feasibility.html").write_text(REDIRECT, encoding="utf-8")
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
