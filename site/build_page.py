"""Build the feasibility-run page for dylan-cern-site.

    python3 site/build_page.py [--site ~/PycharmProjects/dylan-cern-site]

1. runs planning/plan.py (which reruns two_arm_estimates.py) -> planning/out/plan.json;
2. writes site/out/lnl-feasibility.html (template + data) and site/out/lnl-test-items.html (the item list of the
   two-arm test: site/items_template.html + planning/out/test_items.json, written by planning/test_items.py);
3. if the site checkout exists: copies both to pages/facilities/ and the proposal
   PDF + LaTeX zip to facilities/lnl/ (served next to the page; the Overleaf project is linked from plan.py LINKS).

Then, in the site repo: python3 scripts/build.py && scripts/deploy-eos.sh (or rsync the three files).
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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default=str(Path.home() / "PycharmProjects" / "dylan-cern-site"))
    a = ap.parse_args()
    subprocess.run([sys.executable, str(ROOT / "planning" / "plan.py")], check=True, stdout=subprocess.DEVNULL)
    data = json.loads((ROOT / "planning" / "out" / "plan.json").read_text(encoding="utf-8"))
    tpl = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
    html = tpl.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    # Predictions tab: sim2arm/predictions.py and sim2arm/events3d.py outputs, inlined
    S = ROOT / "site"
    pred = (ROOT / "sim2arm" / "out" / "predictions.json").read_text(encoding="utf-8")
    evd = (ROOT / "sim2arm" / "out" / "events3d.json").read_text(encoding="utf-8")
    js = (S / "predict.js").read_text(encoding="utf-8").replace("__PRED__", pred.replace("</", "<\\/")).replace(
        "__EVENTS__", evd.replace("</", "<\\/"))
    html = html.replace("<!-- PREDICT_PANE -->", (S / "predict_pane.html").read_text(encoding="utf-8"))
    html = html.replace("/* PREDICT_JS */", js)
    html = html.replace("/* PREDICT_3D */", (S / "predict3d.js").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "lnl-feasibility.html").write_text(html, encoding="utf-8")
    print("wrote", OUT / "lnl-feasibility.html")

    # The item list of the two-arm test: planning/test_items.py -> lnl-test-items.html
    items = json.loads((ROOT / "planning" / "out" / "test_items.json").read_text(encoding="utf-8"))
    # The 3D model tab: planning/model3d.py -> planning/out/model3d.json, drawn by site/model3d.js
    subprocess.run([sys.executable, str(ROOT / "planning" / "model3d.py")], check=True, stdout=subprocess.DEVNULL)
    model = json.loads((ROOT / "planning" / "out" / "model3d.json").read_text(encoding="utf-8"))
    ihtml = (S / "items_template.html").read_text(encoding="utf-8").replace(
        "/*__DATA__*/null", json.dumps(items, ensure_ascii=False).replace("</", "<\\/")).replace(
        "/*__MODEL__*/null", json.dumps(model, ensure_ascii=False).replace("</", "<\\/")).replace(
        "/* MODEL_3D */", (S / "model3d.js").read_text(encoding="utf-8")).replace(
        "<!-- TRIGGER_PANE -->", (S / "trigger_pane.html").read_text(encoding="utf-8")).replace(
        "/* TRIGGER_JS */", (S / "trigger.js").read_text(encoding="utf-8"))   # the Trigger tab (site/trigger_pane.html + trigger.js)
    (OUT / "lnl-test-items.html").write_text(ihtml, encoding="utf-8")
    print("wrote", OUT / "lnl-test-items.html")
    # Files the item page loads next to itself (lnl/...): the Micromegas CAD mesh of the 3D model (planning/mx17_cad_mesh.py)
    assets = sorted((S / "assets").glob("*"))
    (OUT / "lnl").mkdir(exist_ok=True)
    for f in assets:
        shutil.copy2(f, OUT / "lnl" / f.name)

    site = Path(a.site).expanduser()
    if not site.is_dir():
        print("no site checkout at", site, "- skipped the copy")
        return
    (site / "pages" / "facilities" / "lnl-feasibility.html").write_text(html, encoding="utf-8")
    (site / "pages" / "facilities" / "lnl-test-items.html").write_text(ihtml, encoding="utf-8")
    dst = site / "facilities" / "lnl"
    dst.mkdir(parents=True, exist_ok=True)
    pdf = ROOT / "proposal" / "latex" / "proposal.pdf"
    zp = ROOT / "proposal" / "out" / "lnl_x17_pac_proposal.zip"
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
    for src, name in [(pdf, "lnl_x17_pac_proposal.pdf"), (zp, "lnl_x17_pac_proposal.zip")]:
        if src.exists():
            shutil.copy2(src, dst / name)
            print("copied", name, "->", dst)
        else:
            print("missing", src, "(run make zip in proposal/latex)")


if __name__ == "__main__":
    main()
