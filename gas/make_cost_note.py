#!/usr/bin/env python3
"""make_cost_note.py -- COST_STUDY.md as a self-contained HTML note for dylan-cern-site (/notes/lnl-gas-cost.html).

    python3 gas/make_cost_note.py OUT.html
    python3 ~/PycharmProjects/dylan-cern-site/scripts/add-note.py OUT.html --slug lnl-gas-cost --force

The figures are embedded as data: URIs, each placed after the paragraph that first names it. Needs python-markdown.
"""
import base64, re, sys
from pathlib import Path
import markdown

HERE = Path(__file__).resolve().parent
SRC = HERE / "COST_STUDY.md"
FIGS = {
    "cost_vs_stability": "Each supply option: its gas cost per m³ (horizontal, log scale) against the spread of the drift velocity "
                         "over 0.1–0.5 % water (vertical), at 1000 V (left) and 1200 V (right) on the drift. Colour is the gas family, "
                         "the marker the supply (circle: bottle, diamond: bank, square: own mixer). Labels give D_T in µm/√cm.",
    "cost_vs_volume": "Total cost against the gas used, in whole bottles, with the mixer hardware (bands: its low–high estimate). "
                      "Grey bands: the volumes of slot 1 and of slots 1 + 2.",
    "flow_water_cost": "Left: the water at B's outlet against the total flow through A then B, for bare-mylar-like windows (as at n_TOF) "
                       "and windows 10× better. Right: the gas cost of 30 days at that flow.",
}
CSS = """
:root{--ink:#191919;--ink2:#555;--muted:#777;--line:#e3e3e3;--bg:#fff;--card:#f7f7f5;--acc:#1b64be;--good:#0b7a3e}
@media (prefers-color-scheme:dark){:root{--ink:#eee;--ink2:#bbb;--muted:#999;--line:#333;--bg:#161616;--card:#1f1f1f;--acc:#6aabf1;--good:#4cc38a}
 figure img{background:#fff;border-radius:6px}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15.5px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
main{max-width:1040px;margin:0 auto;padding:28px 20px 80px}
h1{font-size:28px;line-height:1.2;margin:0 0 6px}
h2{font-size:21px;margin:38px 0 10px;padding-top:12px;border-top:1px solid var(--line)}
h3{font-size:17px;margin:24px 0 8px}
p,li{max-width:80ch}
a{color:var(--acc)}
code{font-size:.88em;background:var(--card);padding:1px 4px;border-radius:4px}
table{border-collapse:collapse;font-size:13.5px;margin:12px 0 18px;display:block;overflow-x:auto;max-width:100%}
th,td{border-bottom:1px solid var(--line);padding:5px 9px;text-align:left;vertical-align:top}
th{font-weight:600;background:var(--card);white-space:nowrap}
figure{margin:18px 0 24px}
figure img{width:100%;height:auto;display:block}
figcaption{font-size:13px;color:var(--ink2);margin-top:6px;max-width:90ch}
.meta{color:var(--muted);font-size:13.5px;margin:0 0 18px}
.decision{border-left:4px solid var(--good);background:var(--card);padding:12px 16px;margin:18px 0 8px;border-radius:0 8px 8px 0}
.decision b{color:var(--good)}
.links{font-size:14px;margin:6px 0 0}
"""


def main(out):
    md = SRC.read_text(encoding="utf-8")
    title = md.splitlines()[0].lstrip("# ").strip()
    body_md = "\n".join(md.splitlines()[1:])
    html = markdown.markdown(body_md, extensions=["tables", "sane_lists"])
    # one figure after the first paragraph (or list item) that names it
    for name, cap in FIGS.items():
        data = base64.b64encode((HERE / "figures" / f"{name}.png").read_bytes()).decode()
        fig = (f'<figure id="fig-{name}"><img alt="{name}" src="data:image/png;base64,{data}">'
               f'<figcaption><b>{name}.png.</b> {cap}</figcaption></figure>')
        m = re.search(rf"<code>figures/{name}\.png</code>", html)
        if not m:
            raise SystemExit(f"{name} is not named in COST_STUDY.md")
        end = html.find("</p>", m.end())
        html = html[:end + 4] + fig + html[end + 4:]
    head = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LNL X17: the Micromegas gas, cost against performance</title>
<meta name="description" content="CERN store prices checked 8 Dec 2026, other suppliers, an own gas mixer, and the Magboltz performance of each gas. Decision: the NSW gas Ar/CO2/iC4H10 93/5/2 stays the baseline, Ar/CO2 93/7 the cheaper backup.">
<style>{CSS}</style></head><body><main>
<h1>{title}</h1>
<p class="meta">The LNL X17 test run, 8 Dec 2026. Source: <code>lnl_x17/gas/COST_STUDY.md</code> and <code>cost_study.py</code>; it follows the gas study <code>gas/GAS_STUDY.md</code>.</p>
<p class="links">The performance side of this comparison, interactive: <a href="lnl-gas-study.html"><b>the gas study (drift velocity, diffusion, water)</b></a>.<br>LNL pages: <a href="../facilities/lnl-feasibility.html">the feasibility run</a> · <a href="../facilities/lnl-test-items.html">items and budget</a> · <a href="../facilities/lnl.html">the LNL study</a></p>
<div class="decision"><b>Decision (Dylan, 8 Dec 2026).</b> The NSW gas Ar/CO₂/iC₄H₁₀ 93/5/2 stays the baseline: it has the most quencher
and is the gas ATLAS runs its Micromegas on. An Ar/CO₂ mixture (93/7, or the store's 92/8) is the cheaper backup. It drifts almost like
93/5/2 at a quarter of the price or less, and lacks only the isobutane's quenching. The bench test M5 tests the backup next to the baseline.</div>
"""
    Path(out).write_text(head + html + "\n</main></body></html>\n", encoding="utf-8")
    print("wrote", out, f"({Path(out).stat().st_size / 1e3:.0f} kB)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(HERE / "out" / "lnl-gas-cost.html"))
