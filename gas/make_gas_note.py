#!/usr/bin/env python3
"""make_gas_note.py -- the Magboltz gas study (GAS_STUDY.md) as one interactive, self-contained HTML note.

    python3 gas/make_gas_note.py OUT.html
    python3 ~/PycharmProjects/dylan-cern-site/scripts/add-note.py OUT.html --slug lnl-gas-study --force --deploy

Reads out/tables/*.json (every Magboltz table), out/ranking.csv, out/heed_primaries.json and the tables of GAS_STUDY.md.
The page is note/head.html + body.html + app.js (CSS and JS inline, no external resources). Four static figures are embedded
as small quantised PNGs. Needs Pillow only for the figures.
"""
import base64, csv, io, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "magboltz"))
import mixtures  # noqa: E402

NAMES = {"ar": "Ar", "co2": "CO₂", "ic4h10": "iC₄H₁₀", "ch4": "CH₄", "c2h6": "C₂H₆", "cf4": "CF₄"}
STORE = {"ArCO2Iso_93_5_2", "ArCH4CO2_93_5_2", "ArIso_98_2", "ArCH4_95_5", "ArCH4_90_10", "ArCO2Iso_86_10_4",
         "ArCO2_82_18", "ArCO2_92_8", "ArCO2_80_20", "ArCO2_93_7", "ArCO2_90_10", "ArCF4Iso_95_3_2", "ArCF4Iso_88_10_2"}
FIGS = {
    "v_vs_E": "Drift velocity against field, one panel per gas, dark = dry, light = 1.5 % water. The blue band is the range reachable with 700 V on chamber B.",
    "DT_vs_E": "Transverse diffusion against field, one panel per gas, same colours.",
    "tradeoff": "Every candidate: the spread of v in the target water band against its transverse diffusion.",
    "stability_vs_Vdrift": "How much v changes when the water moves within 0.1–0.5 % (top) and 0.5–1.0 % (bottom), against the drift voltage.",
    "compare_band": "The hydrocarbon-quenched gases overlaid. The line is 0.75 % water and the band 0.5–1.0 %.",
}


def label(comps):
    names = "/".join(NAMES[c] for c, _ in comps)
    pct = "/".join(f"{p:g}" for _, p in comps)
    return f"{names} {pct}"


def family(comps):
    s = {c for c, _ in comps}
    if "cf4" in s: return "CF₄ (reference)"
    if "c2h6" in s: return "Ar/CO₂/C₂H₆"
    if "ch4" in s and "co2" in s: return "Ar/CH₄/CO₂"
    if "ch4" in s: return "Ar/CH₄"
    if "ic4h10" in s and "co2" in s: return "Ar/CO₂/iC₄H₁₀"
    if "ic4h10" in s: return "Ar/iC₄H₁₀"
    return "Ar/CO₂"


def margin(comps):
    """ISO 10156:2017 formula (3): right side minus left side, in percent. >= 0 means not flammable in air."""
    lhs = sum(p * (100 / mixtures.TCI[c] - 1) for c, p in comps if c in mixtures.TCI)
    rhs = sum(p * mixtures.KK[c] for c, p in comps if c in mixtures.KK)
    return rhs - lhs


def load_data():
    tables = {}
    egrid = None
    for f in sorted((HERE / "out" / "tables").glob("*.json")):
        d = json.loads(f.read_text())
        if d["o2_ppm"] != 0:
            continue
        pts = d["points"]
        e = [round(p["E_Vcm"], 2) for p in pts]
        if egrid is None:
            egrid = e
        assert e == egrid, f"{f.name}: field grid differs"
        tables.setdefault(d["base"], {})[d["water_pct"]] = [
            [round(p["v_um_per_ns"], 2) for p in pts],
            [round(p["dT_sqrtcm"] * 1e4) for p in pts],
            [round(p["dL_sqrtcm"] * 1e4) for p in pts],
        ]
    gases = []
    rank = {r["base"]: r for r in csv.DictReader(open(HERE / "out" / "ranking.csv"))}
    for k, (comps, role) in mixtures.BASES.items():
        comps = [(c, p) for c, p in comps]
        r = rank.get(k)
        g = {
            "k": k, "label": label(comps), "fam": family(comps), "role": role,
            "quench": round(sum(p for c, p in comps if c != "ar"), 2),
            "margin": round(margin(comps), 1),
            "store": k in STORE,
            "comp": comps,
            "w": {str(w): v for w, v in sorted(tables[k].items())},
        }
        if r:
            g["surv"] = float(r["surv_3cm_w0.5_o200"])
            g["clusters"] = float(r["clusters_per_cm"])
            g["rank"] = {c: (float(r[c]) if r[c] not in ("", None) else None) for c in r
                         if re.match(r"(dry|target|ntof)_(700|800)_(E|V_B|spread_pct|v_min|v_max|DT_um|DL_um|t_max_ns)$", c)}
        gases.append(g)
    return {"E": egrid, "gases": gases}


def fmt_inline(s):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s


def md_tables(section_header):
    """All pipe tables of the GAS_STUDY.md section whose header starts with section_header, as lists of rows."""
    lines = (HERE / "GAS_STUDY.md").read_text().splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(section_header))
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    out, cur = [], []
    for l in lines[start:end]:
        if l.startswith("|"):
            cur.append([c.strip() for c in l.strip().strip("|").split("|")])
        elif cur:
            out.append(cur); cur = []
    if cur: out.append(cur)
    return [[r for r in t if not all(re.fullmatch(r":?-+:?", c) for c in r)] for t in out]


def heat(n):
    return "hot" if n >= 25 else "warm" if n >= 12 else "cool"


def table_html(rows, spread_cols=(), flam_col=None, cls=""):
    h = [f'<div class="tablewrap"><table class="{cls}"><thead><tr>' + "".join(f"<th>{fmt_inline(c)}</th>" for c in rows[0]) + "</tr></thead><tbody>"]
    for r in rows[1:]:
        h.append("<tr>")
        for j, c in enumerate(r):
            t = fmt_inline(c)
            if j in spread_cols:
                t = re.sub(r"(\d+)(?=\s*(?:/|%|$))", lambda m: f'<span class="heat {heat(int(m.group(1)))}">{m.group(1)}</span>', t)
            if flam_col is not None and j == flam_col:
                cl = "ok" if re.search(r"non-flammable", c) else "bad"
                t = f'<span class="flag {cl}">{t}</span>'
            h.append(f"<td>{t}</td>")
        h.append("</tr>")
    h.append("</tbody></table></div>")
    return "".join(h)


def figure_b64(name, width=1300, colors=96):
    from PIL import Image
    im = Image.open(HERE / "figures" / f"{name}.png").convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    im = bg.convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im = im.quantize(colors=colors, method=Image.MEDIANCUT, dither=Image.NONE)
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def main(out):
    data = load_data()
    t5 = md_tables("## 5.")[0]
    t6 = md_tables("## 6.")[0]
    t10 = md_tables("## 10.")[0]
    t12 = md_tables("## 12.")[0]
    t14 = md_tables("## 14.")
    gfig = {"gain_ladder": "The mesh voltage each gas needs in our chambers for the n_TOF working gain. Bars: the 95/5 working point (460–490 V) plus the simulated shift; the NSW bar includes the Penning band r = 0.19–0.23. Black lines: what the chambers ran at n_TOF.",
            "gain_vs_V": "Left: simulated gain against mesh voltage, 150 µm gap. Right: the calibration of the NSW gas, the simulated voltage difference to Ar/CO₂ 93/7 at 128 µm against the Penning transfer r, with the ATLAS 55 ± 10 V."}
    gain_figs = "".join(
        f'<figure class="zoomable"><img alt="{n}" src="data:image/png;base64,{figure_b64(n, colors=256)}">'
        f"<figcaption><b>{n}.png</b> {c}</figcaption></figure>" for n, c in gfig.items())
    figs = "".join(
        f'<figure class="zoomable"><img alt="{n}" src="data:image/png;base64,{figure_b64(n)}">'
        f"<figcaption><b>{n}.png</b> {c}</figcaption></figure>" for n, c in FIGS.items())
    repl = {
        "/*DATA*/null": json.dumps(data, separators=(",", ":"), ensure_ascii=False),
        "<!--TABLE_PEAK-->": table_html(t5),
        "<!--TABLE_RESULTS-->": table_html(t6),
        "<!--TABLE_PREMIX-->": table_html(t10, flam_col=len(t10[0]) - 1),
        "<!--TABLE_VOLT-->": table_html(t12, spread_cols=(4, 5)),
        "<!--FIGURES-->": figs,
        "<!--GAIN_FIGS-->": gain_figs,
        "<!--TABLE_GAIN-->": table_html(t14[0]),
        "<!--TABLE_GAINCHECK-->": table_html(t14[1]),
        "<!--HEED-->": "29–37 clusters/cm and 84–97 electrons/cm",
    }
    note = HERE / "note"
    html = (note / "head.html").read_text(encoding="utf-8") + (note / "body.html").read_text(encoding="utf-8") \
        + "<script>\n" + (note / "app.js").read_text(encoding="utf-8") + "\n</script>\n</body></html>\n"
    for k, v in repl.items():
        assert k in html, f"{k} missing from the template"
        html = html.replace(k, v)
    Path(out).write_text(html, encoding="utf-8")
    print("wrote", out, f"({Path(out).stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(HERE / "out" / "lnl-gas-study.html"))
