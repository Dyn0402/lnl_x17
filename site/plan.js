/* The plan tabs of the LNL page (site/plan.js, inlined by site/build_page.py into site/page_template.html).
   Data: planning/out/plan.json (planning/plan.py). Merged on 16 Dec 2026 from the old lnl-feasibility.html: the overview's
   plan block, Timeline, Beam & reach, Reach vs cost, Predictions, Tasks, Risks & questions and Phase 2. Everything here
   lives in this function so that its names do not clash with the item page's script; window.PL is its interface. */
(() => {
const D = /*__PLAN__*/null;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const NS = "http://www.w3.org/2000/svg";
function h(tag, attrs = {}, ...kids) {
  const e = tag.startsWith("svg:") ? document.createElementNS(NS, tag.slice(4)) : document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "on") for (const [ev, f] of Object.entries(v)) e.addEventListener(ev, f);
    else if (k === "html") e.innerHTML = v;
    else e.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k !== null && k !== undefined && k !== false) e.append(k instanceof Node ? k : document.createTextNode(k));
  return e;
}
const store = {   // the old page's keys, so that ticked tasks and asked questions survive the merge
  get(k, d) { try { const v = localStorage.getItem("lnl-feas-" + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem("lnl-feas-" + k, JSON.stringify(v)); } catch (e) {} },
};
const DAY = 864e5;
const parse = s => new Date(s.length === 10 ? s + "T12:00:00" : s);
const TODAY = new Date();
const fmt = (s, o = { day: "numeric", month: "short" }) => parse(s).toLocaleDateString("en-GB", o);
const fmtY = s => fmt(s, { day: "numeric", month: "short", year: "numeric" });
const WS = Object.fromEntries(D.workstreams.map((w, i) => [w.id, { ...w, col: `var(--s${i + 1})`, i }]));
const tip = $("#pltip");   // its own tooltip: the item page hides #tip on every mouse move off a [data-tip]
function showTip(ev, html) { tip.innerHTML = html; tip.style.display = "block"; moveTip(ev); }
function moveTip(ev) {
  const r = tip.getBoundingClientRect(); let x = ev.clientX + 14, y = ev.clientY + 14;
  if (x + r.width > innerWidth - 8) x = ev.clientX - r.width - 14;
  if (y + r.height > innerHeight - 8) y = ev.clientY - r.height - 14;
  tip.style.left = x + "px"; tip.style.top = y + "px";
}
function hideTip() { tip.style.display = "none"; }
function tipOn(el, html) {
  el.addEventListener("mouseenter", e => showTip(e, typeof html === "function" ? html() : html));
  el.addEventListener("mousemove", moveTip); el.addEventListener("mouseleave", hideTip);
  return el;
}
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();

/* external links (planning/plan.py LINKS): data-xlink, since data-link is the item page's copy-link button */
$$("[data-xlink]").forEach(a => { const u = D.links[a.dataset.xlink]; if (u) { a.href = u; a.target = "_blank"; a.rel = "noopener"; } });

/* ---------- overview: the phase strip (hover, click), the diagrams of what the run measures, the decisions ---------- */
const STEPS = [
  ["Proposal", "2026-11-18", "2026-12-10", "Write the proposal with the co-proponents and submit it on Indico (done 10 Dec, abstract #34)."],
  ["PAC", "2026-12-11", "2027-01-29", "The LNL technical review (feedback ~7 days before the PAC) and the PAC on 25–29 Jan: a 12 min talk. Meanwhile, ask for every loan and quote, so that the hardware can move right after."],
  ["Prepare", "2027-01-30", "2027-03-31", "Schedule the beam days with LNL. Loans and purchases: B's drift repair, the DREAM loan, PMTs, digitizers, the NIM logic, the calorimeter, the gas, the target holder and films."],
  ["Bench", "2027-04-01", "2027-06-11", "Bench tests of the trigger, the gas and the chambers; both arms on cosmic rays with the full chain. Go/no-go on 14 May: both arms work on cosmics."],
  ["Install", "2027-06-12", "2027-07-04", "Ship to LNL and install at the CN line. A week of cosmic nights with the arms vertical (the veto test), then turn the frame to horizontal."],
  ["9 beam days", "2027-07-05", "2027-07-17", "Day 1 energy calibration · day 2 current scan, then 1.10 MeV · day 3 441 keV (H₂⁺) · days 4–8 1.10 MeV · day 9 arms at 90°. The call's allocation period ends on 30 Jul."],
  ["Results", "2027-07-18", "2027-12-31", "Compare every distribution with Geant4, write the first results note, then the Phase 2 proposal for the next PAC."],
];
let phSel = null;
function phaseIdx() { const k = STEPS.findIndex(([, a, b]) => TODAY >= parse(a) && TODAY <= new Date(+parse(b) + DAY)); return k < 0 ? (TODAY < parse(STEPS[0][1]) ? 0 : STEPS.length - 1) : k; }
function phaseDetail() {
  const box = $("#phdet");
  if (phSel === null) { box.hidden = true; box.innerHTML = ""; return; }
  box.hidden = false;
  const k = phSel, [n, a, b, txt] = STEPS[k], A = parse(a), B = new Date(+parse(b) + DAY);
  const inWin = d => parse(d) >= A && parse(d) < B;
  const ph = D.phases.filter(p => parse(p.start) < B && parse(p.end) >= A).sort((x, y) => x.start.localeCompare(y.start));
  const ms = D.milestones.filter(m => inWin(m.date)).sort((x, y) => x.date.localeCompare(y.date));
  const tk = D.tasks.filter(t => inWin(t.due)).sort((x, y) => x.due.localeCompare(y.due));
  const dot = ws => h("span", { class: "dot", style: `background:${WS[ws].col}` });
  const short = t => t.length > 170 ? t.slice(0, 168).replace(/\s\S*$/, "") + " …" : t;
  const col = (title, rows) => h("div", {}, h("h4", {}, title), rows.length ? h("ul", {}, ...rows) : h("p", { class: "small muted", style: "margin:0" }, "none"));
  box.innerHTML = "";
  box.append(h("div", { style: "display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:baseline" },
      h("b", { style: "font-size:15px" }, n), h("span", { class: "small muted" }, `${fmtY(a)} → ${fmtY(b)}`)),
    h("p", { class: "small", style: "margin:4px 0 0" }, txt),
    h("div", { class: "cols" },
      col("On the timeline", ph.map(p => h("li", {}, h("span", { class: "dt" }, fmt(p.start)), h("span", { class: "tx" }, dot(p.ws), p.name, p.est ? h("span", { class: "muted" }, " (est.)") : null)))),
      col(`Tasks due (${tk.filter(t => !ticked(t.id)).length} open)`, tk.map(t => { const li = h("li", { class: ticked(t.id) ? "done" : "", title: t.t },
        h("span", { class: "dt" }, fmt(t.due)), h("span", { class: "tx" }, dot(t.ws), h("b", {}, `${t.id} · ${t.who}: `), ticked(t.id) ? t.t.slice(0, 60).replace(/\s\S*$/, "") + " … (done)" : short(t.t))); return li; })),
      col("Milestones", ms.map(m => h("li", { class: m.done ? "done" : "" }, h("span", { class: "dt" }, fmt(m.date)), h("span", { class: "tx", style: m.hard ? "color:var(--critical-ink)" : "" }, "◆ " + m.name + (m.est ? " (est.)" : "")))))));
}
function overview(lite) {   // lite: only the phase strip and its panel (a click on a phase)
  const st = $("#stepper"); if (!st) return; st.innerHTML = "";
  const now = phaseIdx(), sel = phSel;
  STEPS.forEach(([n, a, b, txt], k) => {
    const A = parse(a), B = new Date(+parse(b) + DAY);
    const open = D.tasks.filter(t => parse(t.due) >= A && parse(t.due) < B && !ticked(t.id)).length;
    const cls = TODAY > B ? "done" : k === now ? "now" : "";
    const el = h("button", { type: "button", class: "step " + cls, role: "tab", "aria-selected": k === sel, "aria-expanded": k === sel, on: { click: () => { phSel = phSel === k ? null : k; overview(true); } } },
      n, h("span", { class: "d" }, `${fmt(a)} – ${fmt(b, { day: "numeric", month: "short", year: "2-digit" })}`),
      h("span", { class: "n" }, k === now ? "we are here" : open ? `${open} open task${open > 1 ? "s" : ""}` : ""));
    tipOn(el, `<b>${n}</b> · ${fmtY(a)} → ${fmtY(b)}<br>${txt}<br><span style="color:var(--muted)">${open} open tasks due in it · click for the details</span>`);
    st.append(el);
  });
  phaseDetail();
  if (lite) return;
  ovDiagrams();
  const dc = $("#decisions"); dc.innerHTML = "";
  const DEC = [
    ["Machine and days", "The CN, 9 beam days of 18 h (8 + the energy calibration, PF 3 Dec). Open: H₂⁺ for 441 keV (LNL tests it), more than 1 µA (4 µA would give ~1.35 × R(ATOMKI)), which CN line."],
    ["Trigger", "PAIR = the SiPM walls of the two arms in coincidence, no plastic required (4 Dec); SINGLE keeps wall AND plastic. N1081B logic from the CERN pool, Carlo Gustavino's V2495 from LNGS as the fallback (11 Dec, Trigger and MM readout tabs)."],
    ["Micromegas readout", "DREAM on loan from CEA, not the APV25 + MPD (11 Dec): the APV25's 0.7 µs window is shorter than our 1–1.8 µs drift (MM readout tab)."],
    ["Gas", "Ar/CO₂/iC₄H₁₀ 93/5/2 (non-flammable premix) as the baseline, Ar/CO₂ 93/7 the cheaper backup (8 Dec), both to be tested on the bench (M5)."],
    ["Energy detector", "Baseline of 11 Dec: one 5 cm calorimeter per arm, the same unit later on four arms: a PVT plate 64 × 58 × 5 cm (preferred) or a LAB cell 64 × 58 × 4.5 cm from our 70 L of liquid. The TNE plate quote decides (S15). The item list still prices the small plastics (the default set-up) and the liquid as bars."],
    ["Stand", "The n_TOF frame on its side, turned by 90° with the arms in it between the vertical cosmic nights and the horizontal beam days (mechanics/STAND_REUSE.md)."],
    ["People", "Spokesperson and GLIMOS: D. Neff (10 Dec, at P. Mastinu's suggestion). 15 authors (INFN LNL, LNS, Torino, Roma, Bologna, Trieste, Bari; CERN; TUM; JGU Mainz)."],
  ];
  for (const [k, v] of DEC) dc.append(h("li", {}, h("b", {}, k + ". "), v));
}
// The four small plots of "What the run measures": the Predictions tab's data (sim2arm/out/predictions.json) and chart code
function ovDiagrams() {
  if (!$("#ov-d1") || !$("#ov-d1").offsetParent) return;
  const s = P.singles.ep, I = s["1100"].scan.map(r => r.I_uA);
  prLegend("ov-d1-l", [["441 keV", "var(--s2)", 1], ["1.10 MeV", "var(--s1)", 1]]);
  prLine("ov-d1", { x: I, series: [{ name: "441 keV", col: "var(--s2)", y: s["441"].scan.map(r => r.leg_hz) }, { name: "1.10 MeV", col: "var(--s1)", y: s["1100"].scan.map(r => r.leg_hz) }],
    xlab: "beam current (µA)", ylab: "trigger legs per s, one arm", H: 210 });
  const stack = (ref, keys, f) => keys.map(k => ({ name: P.comp_names[k], col: CC[k], y: ref[k][f].y, n: ref[k][f].n }));
  const O4 = ["M1", "epc", "g1", "E1", "cos"], r4 = P.pairs["441"].ref;
  prLegend("ov-d2-l", O4.map(k => [P.comp_names[k], CC[k]]));
  prHist("ov-d2", { edges: r4.M1.theta_win.edges, series: stack(r4, O4, "theta_win"), stacked: true, xr: [90, 180], band: [125, 160],
    xlab: "opening angle θ (°)", ylab: "pairs per 5° per beam day", xstep: 15, unit: "per beam day, 441 keV", xunit: "°", H: 210 });
  const c = P.cosmics.pairs, nk = P.night_h / 24, sc = x => x.y.map(v => (v || 0) * nk);
  prLegend("ov-d3-l", [["arms vertical (cosmic nights)", "var(--s1)", 1], ["arms horizontal (beam days)", "var(--s2)", 1]]);
  prHist("ov-d3", { edges: c.vert.theta.edges, series: [{ name: "vertical", col: "var(--s1)", y: sc(c.vert.theta) }, { name: "horizontal", col: "var(--s2)", y: sc(c.horiz.theta) }],
    log: true, band: [125, 160], xlab: "opening angle θ (°)", ylab: "pairs per 5° per night", xstep: 30, unit: "per 10 h night", xunit: "°", H: 210 });
  const O11 = ["E1", "g1", "M1", "epc", "cos", "sig"], r11 = P.pairs["1100"].ref;
  prLegend("ov-d4-l", O11.map(k => [P.comp_names[k], CC[k]]));
  prHist("ov-d4", { edges: r11.E1.theta_win.edges, series: stack(r11, O11, "theta_win"), stacked: true, xr: [90, 180], band: [125, 160],
    xlab: "opening angle θ (°)", ylab: "pairs per 5° per beam day", xstep: 15, unit: "per beam day, 1.10 MeV", xunit: "°", H: 210 });
}

/* ---------- timeline / gantt ---------- */
const tlRange = "year"; let tlOnly = null;
function legend() {
  const lg = $("#tl-legend"); lg.innerHTML = "";
  for (const w of D.workstreams) lg.append(h("button", { class: "chip btn", type: "button", "aria-pressed": tlOnly === w.id,
    on: { click: () => { tlOnly = tlOnly === w.id ? null : w.id; legend(); gantt(); } } }, h("span", { class: "dot", style: `background:${WS[w.id].col}` }), w.name));
}
function gantt() {
  const box = $("#gantt"); box.innerHTML = "";
  const [t0, t1] = tlRange === "sprint" ? [parse("2026-11-16"), parse("2027-02-07")] : [parse("2026-11-01"), parse("2027-12-31")];
  const W = Math.max(box.clientWidth || 900, 560), LW = Math.min(250, W * 0.34), RH = 22, GH = 24, PADT = 26;
  const rows = [];
  for (const w of D.workstreams) {
    if (tlOnly && tlOnly !== w.id) continue;
    const ph = D.phases.filter(p => p.ws === w.id && parse(p.end) >= t0 && parse(p.start) <= t1);
    const ms = D.milestones.filter(m => m.ws === w.id && parse(m.date) >= t0 && parse(m.date) <= t1);
    if (!ph.length && !ms.length) continue;
    rows.push({ g: w, ms }); ph.forEach(p => rows.push({ p, w }));
  }
  let y = PADT; rows.forEach(r => { r.y = y; y += r.g ? GH : RH; });
  const H = y + 8;
  const X = d => LW + (W - LW - 10) * (d - t0) / (t1 - t0);
  const svg = h("svg:svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Timeline of the LNL two-arm test and the four-arm experiment" });
  const defs = h("svg:defs"); svg.append(defs);
  D.workstreams.forEach((w, i) => {
    const pat = h("svg:pattern", { id: "hat" + i, width: 6, height: 6, patternUnits: "userSpaceOnUse", patternTransform: "rotate(45)" });
    pat.append(h("svg:rect", { width: 6, height: 6, fill: WS[w.id].col, opacity: 0.28 }), h("svg:line", { x1: 0, y1: 0, x2: 0, y2: 6, stroke: WS[w.id].col, "stroke-width": 2.2 }));
    defs.append(pat);
  });
  // ticks
  const ticks = [];
  if (tlRange === "sprint") { for (let d = new Date(t0); d <= t1; d = new Date(+d + 7 * DAY)) ticks.push([new Date(d), d.toLocaleDateString("en-GB", { day: "numeric", month: "short" })]); }
  else { for (let d = new Date(t0.getFullYear(), t0.getMonth(), 1); d <= t1; d = new Date(d.getFullYear(), d.getMonth() + 1, 1)) if (d >= t0) ticks.push([d, d.toLocaleDateString("en-GB", { month: "short" }) + (d.getMonth() === 0 ? " " + String(d.getFullYear()).slice(2) : "")]); }
  for (const [d, lab] of ticks) {
    svg.append(h("svg:line", { class: "gridl", x1: X(d), x2: X(d), y1: PADT - 6, y2: H }));
    svg.append(h("svg:text", { x: X(d) + 3, y: 14, "font-size": 11 }, lab));
  }
  rows.forEach(r => {
    if (r.g) {
      svg.append(h("svg:rect", { x: 0, y: r.y, width: W, height: GH, fill: "var(--hover)" }));
      svg.append(h("svg:circle", { cx: 9, cy: r.y + GH / 2, r: 4.5, fill: WS[r.g.id].col }));
      svg.append(h("svg:text", { x: 19, y: r.y + GH / 2 + 4, "font-size": 12.5, "font-weight": 600, style: "fill:var(--ink)" }, r.g.name));
      r.ms.forEach(m => {
        const cx = X(parse(m.date)), cy = r.y + GH / 2, s = 6;
        const dia = h("svg:path", { d: `M${cx} ${cy - s}L${cx + s} ${cy}L${cx} ${cy + s}L${cx - s} ${cy}Z`, fill: m.done ? "var(--good)" : m.hard ? "var(--critical)" : "var(--ink-2)", stroke: "var(--surface)", "stroke-width": 2, style: "cursor:default" });
        tipOn(dia, `<b>${m.name}</b><br>${fmtY(m.date)}${m.est ? " (est.)" : ""}${m.done ? " · done" : ""}`);
        svg.append(dia);
      });
    } else {
      const p = r.p, x1 = Math.max(X(parse(p.start)), LW), x2 = Math.min(X(+parse(p.end) + DAY / 2), W - 10);
      const lab = p.name.length > 44 && LW < 240 ? p.name.slice(0, 42) + "…" : p.name;
      svg.append(h("svg:text", { x: 19, y: r.y + RH / 2 + 4, "font-size": 12 }, lab.length * 6.1 > LW - 22 ? lab.slice(0, Math.floor((LW - 26) / 6.1)) + "…" : lab));
      const bar = h("svg:rect", { x: x1, y: r.y + 4, width: Math.max(x2 - x1, 3), height: RH - 8, rx: 4,
        fill: p.est ? `url(#hat${WS[r.w.id].i})` : WS[r.w.id].col, stroke: p.est ? WS[r.w.id].col : "none", "stroke-width": p.est ? 1 : 0 });
      tipOn(bar, `<b>${p.name}</b><br>${fmtY(p.start)} → ${fmtY(p.end)}<br><span style="color:var(--muted)">${WS[r.w.id].name}${p.est ? " · planned (est.)" : p.fixed ? " · fixed" : ""}</span>`);
      svg.append(bar);
    }
  });
  // hard lines: deadline, PAC, today
  const vline = (d, col, lab, dash) => {
    if (d < t0 || d > t1) return;
    svg.append(h("svg:line", { x1: X(d), x2: X(d), y1: PADT - 4, y2: H, stroke: col, "stroke-width": 1.5, "stroke-dasharray": dash || null }));
    svg.append(h("svg:text", { x: X(d) + 3, y: PADT - 8 + 12, "font-size": 10.5, style: `fill:${col}` }, lab));
  };
  vline(parse(D.pac[0]), "var(--critical)", "PAC");
  vline(TODAY, "var(--accent)", "today", "4 3");
  box.append(svg);
}

/* ---------- beam & reach ---------- */
const ECOL = { "1.10 MeV": "var(--s1)", "0.441 MeV": "var(--s2)", "—": "var(--axis)" };
let daySel = 0;
function days() {
  const b = $("#days"); b.innerHTML = "";
  D.beam.forEach((d, i) => {
    const card = h("button", { class: "dcard", type: "button", "aria-pressed": i === daySel, style: `border-top-color:${ECOL[d.E_p] || "var(--s3)"};text-align:left;font:inherit;color:inherit`,
      on: { click: () => { daySel = i; days(); } } },
      h("div", { class: "muted small" }, d.day.includes("night") ? "nights" : "day " + d.day), h("div", { class: "e" }, d.E_p === "—" ? "beam off" : d.E_p),
      h("div", { class: "small muted" }, d.what.split(/[;:]/)[0].slice(0, 34)));
    b.append(card);
  });
  const d = D.beam[daySel];
  $("#dayinfo").innerHTML = "";
  $("#dayinfo").append(h("b", {}, (d.day.includes("night") ? "Nights / weekend" : "Day " + d.day) + " · " + (d.E_p === "—" ? "beam off" : "E_p = " + d.E_p)), h("p", { style: "margin:4px 0 0" }, d.what));
}
const M = D.reach_model;
const uniq = k => [...new Set(D.reach.map(r => r[k]))];
$("#r-tgt").append(...uniq("target").map(t => h("option", { value: t }, t)));
$("#r-stack").append(...uniq("energy_stack").map(s => h("option", { value: s }, s.replace(/^\+ /, "walls + plastics + "))));
$("#r-geom").append(...uniq("geometry").map(s => h("option", { value: s }, s)));
$("#r-film").append(...uniq("film").map(s => h("option", { value: s }, s)));
$("#r-veto").append(...uniq("veto").map(s => h("option", { value: s }, s + (s.includes("TOF") ? " (reference)" : ""))));
$("#r-stack").value = uniq("energy_stack").find(s => s.includes("working")) || uniq("energy_stack")[0];
let rArms = 2;
$$("#r-arms button").forEach(b => b.onclick = () => { rArms = +b.dataset.a; $$("#r-arms button").forEach(x => x.setAttribute("aria-pressed", x === b)); reach(); });
["r-tgt", "r-film", "r-stack", "r-geom", "r-veto", "r-days"].forEach(id => $("#" + id).addEventListener("input", reach));
function reachCfg() {
  const sel = r => r.target === $("#r-tgt").value && r.film === $("#r-film").value && r.energy_stack === $("#r-stack").value;
  const row = D.reach.find(r => sel(r) && r.geometry === $("#r-geom").value && r.veto === $("#r-veto").value)
    || D.reach.find(r => sel(r));
  const n = k => +row[k];
  const bd = k => n(k) / M.oper_eff;   // the fits' days of 24 h of beam -> beam days (18 h)
  return { row, d3: rArms === 2 ? [bd("d2_lo"), bd("d2_c"), bd("d2_hi")] : [bd("d4_lo"), bd("d4_c"), bd("d4_hi")] };
}
const Z = (d3, d) => 3 * Math.sqrt(d / d3);
const R90 = (d3, d) => 1.2816 / Z(d3, d) * M.r_atomki;
function reach() {
  const days = +$("#r-days").value; $("#r-days-v").textContent = days;
  const { d3 } = reachCfg();
  const r = R90(d3[1], days);
  const tl = $("#r-tiles"); tl.innerHTML = "";
  [["Days to 3σ at ATOMKI", d3[1].toFixed(1), `${d3[0].toFixed(0)}–${d3[2].toFixed(0)} beam days`],
   ["Z at R(ATOMKI)", Z(d3[1], days).toFixed(2) + "σ", `in ${days} beam days at 1 µA`],
   ["Expected 90 % limit", (r / 1e-6).toFixed(1) + "×10⁻⁶", `${(R90(d3[0], days) / 1e-6).toFixed(1)}–${(R90(d3[2], days) / 1e-6).toFixed(1)} ×10⁻⁶`],
   ["vs ATOMKI", (r / M.r_atomki).toFixed(2) + "×", r < M.r_atomki ? "tests the claim at 90 % CL" : "above the ATOMKI ratio"],
   ["vs MEG II", (r / M.r_megii).toFixed(2) + "×", "MEG II: R < 1.2×10⁻⁵"]].forEach(([k, v, s]) =>
    tl.append(h("div", { class: "tile" }, h("div", { class: "k" }, k), h("div", { class: "v" }, v), h("div", { class: "s" }, s))));
  reachChart(d3, days);
  const t = $("#r-table"); t.innerHTML = "";
  t.append(h("tr", {}, ...["target", "energy stack", "geometry", "cosmic veto", "4 arms: beam days to 3σ", "2 arms: beam days to 3σ", "Z in the run (5.9 beam days)", "limit / ATOMKI", "limit / MEG II"].map((x, i) => h("th", { class: i > 3 ? "num" : "" }, x))));
  const { row: cur } = reachCfg();
  D.reach.filter(x => x.target === $("#r-tgt").value && x.film === $("#r-film").value).forEach(x => t.append(h("tr", { class: x === cur ? "sel" : "", title: x.source },
    h("td", {}, x.target), h("td", {}, x.energy_stack), h("td", {}, x.geometry), h("td", {}, x.veto),
    h("td", { class: "num" }, `${x.four_arm_days} (${x.four_arm_range})`), h("td", { class: "num" }, `${x.two_arm_days} (${x.two_arm_range})`),
    h("td", { class: "num" }, x.z_run), h("td", { class: "num" }, x.r90_over_atomki), h("td", { class: "num" }, x.r90_over_megii))));
}
function reachChart(d3, dsel) {
  const box = $("#r-chart"); box.innerHTML = "";
  const W = Math.max(box.clientWidth || 800, 320), H = 300, L = 56, R = 16, T = 16, B = 40;
  const x0 = 0.5, x1 = 15, y0 = 1.5e-6, y1 = 6e-5;
  const X = d => L + (W - L - R) * (d - x0) / (x1 - x0);
  const Y = v => T + (H - T - B) * (Math.log(y1) - Math.log(v)) / (Math.log(y1) - Math.log(y0));
  const svg = h("svg:svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Expected 90 % CL limit versus days" });
  [2e-6, 3e-6, 5e-6, 1e-5, 2e-5, 5e-5].forEach(v => { svg.append(h("svg:line", { class: "gridl", x1: L, x2: W - R, y1: Y(v), y2: Y(v) })); svg.append(h("svg:text", { x: L - 6, y: Y(v) + 4, "text-anchor": "end", "font-size": 11 }, String(Math.round(v / 1e-7) / 10))); });
  for (let d = 1; d <= 15; d += (d < 2 ? 1 : 2)) svg.append(h("svg:text", { x: X(d), y: H - B + 16, "text-anchor": "middle", "font-size": 11 }, d));
  svg.append(h("svg:text", { x: (L + W - R) / 2, y: H - 6, "text-anchor": "middle", "font-size": 11.5 }, "beam days at 1.10 MeV, 1 µA"));
  svg.append(h("svg:text", { x: 12, y: T + (H - T - B) / 2, "font-size": 11.5, transform: `rotate(-90 12 ${T + (H - T - B) / 2})`, "text-anchor": "middle" }, "90 % limit on R (×10⁻⁶)"));
  svg.append(h("svg:line", { x1: L, x2: L, y1: T, y2: H - B, stroke: "var(--axis)" }), h("svg:line", { x1: L, x2: W - R, y1: H - B, y2: H - B, stroke: "var(--axis)" }));
  const pts = []; for (let d = x0; d <= x1 + 1e-9; d += 0.1) pts.push(d);
  const band = pts.map(d => `${X(d)},${Y(Math.min(Math.max(R90(d3[0], d), y0), y1))}`).concat(pts.slice().reverse().map(d => `${X(d)},${Y(Math.min(Math.max(R90(d3[2], d), y0), y1))}`));
  svg.append(h("svg:polygon", { points: band.join(" "), fill: "var(--s1)", opacity: 0.15 }));
  svg.append(h("svg:polyline", { points: pts.map(d => `${X(d)},${Y(Math.min(Math.max(R90(d3[1], d), y0), y1))}`).join(" "), fill: "none", stroke: "var(--s1)", "stroke-width": 2 }));
  [[M.r_atomki, "ATOMKI 5.8×10⁻⁶", "6 4"], [M.r_megii, "MEG II 90 % CL", "2 3"]].forEach(([v, lab, da]) => {
    svg.append(h("svg:line", { x1: L, x2: W - R, y1: Y(v), y2: Y(v), stroke: "var(--ink-2)", "stroke-dasharray": da, "stroke-width": 1.3 }));
    svg.append(h("svg:text", { x: W - R - 4, y: Y(v) - 5, "text-anchor": "end", "font-size": 11 }, lab));
  });
  const sx = X(dsel), sy = Y(R90(d3[1], dsel));
  svg.append(h("svg:line", { x1: sx, x2: sx, y1: T, y2: H - B, stroke: "var(--axis)" }));
  svg.append(h("svg:circle", { cx: sx, cy: sy, r: 5, fill: "var(--s1)", stroke: "var(--surface)", "stroke-width": 2 }));
  // crosshair hover
  const cross = h("svg:line", { y1: T, y2: H - B, stroke: "var(--ink-2)", "stroke-width": 1, opacity: 0 });
  const dot = h("svg:circle", { r: 4, fill: "var(--s1)", stroke: "var(--surface)", "stroke-width": 2, opacity: 0 });
  svg.append(cross, dot);
  const hit = h("svg:rect", { x: L, y: T, width: W - L - R, height: H - T - B, fill: "transparent" });
  hit.addEventListener("mousemove", e => {
    const rect = svg.getBoundingClientRect(); const px = (e.clientX - rect.left) * W / rect.width;
    const d = Math.min(x1, Math.max(x0, x0 + (px - L) / (W - L - R) * (x1 - x0)));
    const v = R90(d3[1], d);
    cross.setAttribute("x1", X(d)); cross.setAttribute("x2", X(d)); cross.setAttribute("opacity", 0.5);
    dot.setAttribute("cx", X(d)); dot.setAttribute("cy", Y(Math.min(Math.max(v, y0), y1))); dot.setAttribute("opacity", 1);
    showTip(e, `<b>${d.toFixed(1)} beam days</b><br>limit ${(v / 1e-6).toFixed(1)}×10⁻⁶ (${(R90(d3[0], d) / 1e-6).toFixed(1)}–${(R90(d3[2], d) / 1e-6).toFixed(1)})<br>${(v / M.r_atomki).toFixed(2)}× ATOMKI · ${(v / M.r_megii).toFixed(2)}× MEG II`);
  });
  hit.addEventListener("mouseleave", () => { cross.setAttribute("opacity", 0); dot.setAttribute("opacity", 0); hideTip(); });
  svg.append(hit);
  box.append(svg);
}

/* ---------- reach vs cost (planning/reach_cost.py) ---------- */
const RC = D.reach_cost;
const RC_COL = { plast: "var(--s1)", liq2: "var(--s2)", liq3: "var(--s3)", big: "var(--s4)" };
const RC_LET = "ABCDEFGHIJKLMNOPQRST";
RC.scenarios.forEach((s, i) => { s.let = RC_LET[i]; });
let rcMetric = "days";
$$("#c-metric button").forEach(b => b.addEventListener("click", () => {
  rcMetric = b.dataset.m; $$("#c-metric button").forEach(x => x.setAttribute("aria-pressed", x === b)); reachCost();
}));
const keur = v => "€" + (v / 1e3).toFixed(1) + "k";
const rcE = v => "€" + Math.round(v).toLocaleString("en-GB");
const rcNum = v => v >= 10 ? v.toFixed(0) : v >= 1 ? v.toFixed(1) : v.toFixed(2);
function rcMark(s, x, y, r = 6, col = RC_COL[s.grp]) {
  // circle: the built Cu hemisphere; diamond: with the Al end piece. Solid: Geant4; open: scaling estimate.
  const a = { fill: s.est ? "var(--surface)" : col, stroke: col, "stroke-width": 2 };
  return s.holder === "al" ? h("svg:path", { d: `M${x},${y - r - 1.5} L${x + r + 1.5},${y} L${x},${y + r + 1.5} L${x - r - 1.5},${y} Z`, ...a })
    : h("svg:circle", { cx: x, cy: y, r, ...a });
}
/* label placement per scenario, checked by eye: [dx, dy, anchor] from the marker, or "top": above the bar */
const RC_LAB = { p4al: ["top", 6, "start"], qb: [-12, 0, "end"], l3: [-12, 0, "end"], l3al: [-12, 0, "end"], q8: [-12, 0, "end"], q8al: [-12, 0, "end"] };
function rcPanel(st, W, H, yr) {
  const lim = rcMetric === "lim", val = s => (lim ? s.lim : s.days);
  const S = RC.scenarios.filter(s => s.arms === st.arms);
  const L = 50, R = 14, T = 14, B = 44, pw = W - L - R, names = pw >= 330;
  const top = Math.max(...S.map(s => s.cost)), stepx = top > 8e4 ? 2e4 : 1e4;
  const xmax = Math.ceil(top * 1.02 / (stepx / 2)) * (stepx / 2);
  const [y0, y1] = yr;
  const X = c => L + pw * c / xmax;
  const Y = v => T + (H - T - B) * (Math.log(y1) - Math.log(Math.min(Math.max(v, y0), y1))) / (Math.log(y1) - Math.log(y0));
  const svg = h("svg:svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img",
    "aria-label": `${st.name}: reach against the cash on top of the common cost, one point per scenario; the table below holds the same numbers` });
  (lim ? [0.1, 0.2, 0.5, 1, 2, 5] : [0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]).forEach(v => {
    svg.append(h("svg:line", { class: "gridl", x1: L, x2: W - R, y1: Y(v), y2: Y(v) }), h("svg:text", { x: L - 7, y: Y(v) + 4, "text-anchor": "end", "font-size": 11 }, String(v)));
  });
  for (let c = 0; c <= xmax; c += (pw < 330 ? 2 : 1) * stepx) {
    svg.append(h("svg:line", { x1: X(c), x2: X(c), y1: H - B, y2: H - B + 4, stroke: "var(--axis)" }), h("svg:text", { x: X(c), y: H - B + 17, "text-anchor": "middle", "font-size": 11 }, c ? c / 1e3 : "0"));
  }
  svg.append(h("svg:text", { x: L + pw / 2, y: H - 8, "text-anchor": "middle", "font-size": 11.5 }, `cash on top of the common ${keur(st.common)} (k€)`));
  const ym = T + (H - T - B) / 2;
  svg.append(h("svg:text", { x: 12, y: ym, "font-size": 11.5, transform: `rotate(-90 12 ${ym})`, "text-anchor": "middle" },
    lim ? `90 % limit after ${RC.run_beam_days} beam days / R(ATOMKI)   (lower is better)` : "beam days to 3σ at R(ATOMKI)   (lower is better)"));
  svg.append(h("svg:line", { x1: L, x2: L, y1: T, y2: H - B, stroke: "var(--axis)" }), h("svg:line", { x1: L, x2: W - R, y1: H - B, y2: H - B, stroke: "var(--axis)" }));
  /* reference lines */
  const refs = lim ? [[1, "ATOMKI", "6 4"], [RC.megii, "MEG II, 90 % CL", "2 3"]]
    : [[RC.run_beam_days, `${RC.run_beam_days} beam days: the two-arm test at 1.10 MeV`, "6 4"]];
  refs.forEach(([v, lab, da]) => {
    svg.append(h("svg:line", { x1: L, x2: W - R, y1: Y(v), y2: Y(v), stroke: "var(--ink-2)", "stroke-dasharray": da, "stroke-width": 1.2 }));
    svg.append(h("svg:text", { x: X(xmax * (lim && st.arms === 2 ? 0.78 : 0.6)), y: Y(v) - 5, "text-anchor": "middle", "font-size": 11, style: "paint-order:stroke;stroke:var(--surface);stroke-width:3px" }, lab));
  });
  /* the Al end piece as a step: a thin line from each set-up to the same set-up with the end piece */
  S.filter(s => s.holder === "al").forEach(s => {
    const o = S.find(t => t.id + "al" === s.id);
    if (o) svg.append(h("svg:line", { x1: X(o.cost), y1: Y(val(o)[1]), x2: X(s.cost), y2: Y(val(s)[1]), stroke: RC_COL[s.grp], "stroke-width": 1.2, opacity: 0.45 }));
  });
  S.forEach(s => {
    const x = X(s.cost), v = val(s), y = Y(v[1]);
    if (s.est) {
      svg.append(h("svg:line", { x1: x, x2: x, y1: Y(v[2]), y2: Y(v[0]), stroke: RC_COL[s.grp], "stroke-width": 2, opacity: 0.55 }));
      svg.append(h("svg:line", { x1: x - 4, x2: x + 4, y1: Y(v[2]), y2: Y(v[2]), stroke: RC_COL[s.grp], "stroke-width": 2, opacity: 0.55 }));
    }
    svg.append(rcMark(s, x, y));
    let [dx, dy, anc] = RC_LAB[s.id] || [12, 0, "start"], ty = y + 4;
    if (!names && dx === "top") [dx, dy, anc] = [-8, 20, "start"];
    if (dx === "top") { ty = Y(v[2]) - 8; dx = dy; } else ty += dy;
    const t = h("svg:text", { x: x + dx, y: ty, "text-anchor": anc, "font-size": 12, style: "paint-order:stroke;stroke:var(--surface);stroke-width:4px;stroke-linejoin:round" });
    t.append(h("svg:tspan", { "font-weight": 700, fill: "var(--ink)" }, s.let));
    if (names) t.append(h("svg:tspan", {}, "  " + s.short + (s.est ? "" : " (Geant4)") + "  "));
    if (names || pw >= 250) t.append(h("svg:tspan", { fill: "var(--ink)", "font-weight": 600 }, (names ? "" : " ") + (lim ? rcNum(v[1]) + " ×" : rcNum(v[1]) + " d")));
    svg.append(t);
    const hit = h("svg:circle", { cx: x, cy: y, r: 16, fill: "transparent", style: "cursor:default" });
    tipOn(hit, () => `<b>${s.let}. ${s.name}</b><br>${s.what}<br>` +
      `on top of the common cost: <b>${rcE(s.cost)}</b> (${keur(s.cost_lo)}–${keur(s.cost_hi)}); with the common cost ${rcE(s.total)}<br>` +
      `beam days to 3σ: <b>${rcNum(s.days[1])}</b> (${rcNum(s.days[0])}–${rcNum(s.days[2])})<br>` +
      `limit after ${RC.run_beam_days} beam days: <b>${rcNum(s.lim[1])} × R(ATOMKI)</b> (${rcNum(s.lim[0])}–${rcNum(s.lim[2])})<br><span class="muted">${s.src}</span>`);
    svg.append(hit);
  });
  return svg;
}
function reachCost() {
  const S = RC.scenarios, by = Object.fromEntries(S.map(s => [s.id, s])), lim = rcMetric === "lim";
  const pct = s => Math.round(s.frac_both * 100) + " %";
  $("#c-run").textContent = RC.run_beam_days;
  $("#c-arms").textContent = `${rcNum(by.p2.days[1])} beam days to 3σ become ${rcNum(by.q2.days[1])} on the Cu hemisphere (÷${(by.p2.days[1] / by.q2.days[1]).toFixed(1)}) and ` +
    `${rcNum(RC.anchor2_al)} become ${rcNum(by.q2al.days[1])} with the Al end piece (÷${(RC.anchor2_al / by.q2al.days[1]).toFixed(1)})`;
  $("#c-frac").textContent = `on two arms ${pct(by.p2)} with 2 small plastics per arm, ${pct(by.p4)} with 4 and ${pct(by.l2)} with the liquid's face; on four arms ${pct(by.q2)} with 2 small plastics per arm, ` +
    `${pct(by.q5)} with the liquid and ${pct(by.qb)} with the big plastics. In days this is ×${by.p4.f_geo.toFixed(2)} for 4 small plastics, ×${by.l2.f_geo.toFixed(2)} for the liquid on two arms, ×${by.q5.f_geo.toFixed(2)} for the liquid on four arms and ×${by.qb.f_geo.toFixed(2)} for the big plastics`;
  $("#c-fe").textContent = `on two arms ×${by.l2.f_e.toFixed(2)} for 8 cm in 2 bars with the 2″ PMTs (${by.l2.pe} pe/MeV) and ×${by.l3.f_e.toFixed(2)} for 3 bars with 3″ PMTs (${by.l3.pe} pe/MeV); ` +
    `on four arms ×${by.q5.f_e.toFixed(2)} for 5 cm with 2″ PMTs, ×${by.q8.f_e.toFixed(2)} for 8 cm with 3″ PMTs and ×${by.qb.f_e.toFixed(2)} for the big plastics (5 cm of plastic, ${by.qb.pe} pe/MeV)`;
  const c = RC.calib;
  $("#c-calib").textContent = `There the plates cut the days by ×${c.cu.toFixed(3)} on the Cu ogive and by ×${c.al.toFixed(3)} on the Al ogive + Cu liner. The toy of items 4 and 5 gives ×${c.toy.toFixed(3)} for the same plates. ` +
    `The toy is therefore ×${c.k_cu.toFixed(1)} too optimistic on the Cu holder, and we multiply every liquid and big-plastics estimate on the Cu holder by ${c.k_cu.toFixed(1)}. On the Al holder Geant4 is better than the toy (×${c.k_al.toFixed(2)}), and we keep the toy.`;

  /* tiles: what each step buys */
  const tl = $("#c-tiles"); tl.innerHTML = "";
  const fac = (a, b) => a.days[1] >= b.days[1] ? `÷${rcNum(a.days[1] / b.days[1])} days` : `×${rcNum(b.days[1] / a.days[1])} days`;
  const dd = (a, b) => `${rcNum(a.days[1])} → ${rcNum(b.days[1])} beam days`;
  const pm = v => (v < 0 ? "−" : "+") + keur(Math.abs(v));
  [["Four arms instead of two, same detectors (Geant4)", `÷${(by.p2.days[1] / by.q2.days[1]).toFixed(1)}–${(RC.anchor2_al / by.q2al.days[1]).toFixed(1)} days`, `Cu and Al holders; ${keur(RC.stages[1].common)} of common cost`],
   ["Al end piece on four arms (Geant4)", fac(by.q2, by.q2al), `${pm(by.q2al.cost - by.q2.cost)}: ${dd(by.q2, by.q2al)}`],
   ["Big plastics on four arms, Al holder (estimate)", fac(by.q2al, by.qbal), `${pm(by.qbal.cost - by.q2al.cost)}: ${dd(by.q2al, by.qbal)}`],
   ["Liquid, 5 cm, instead of big plastics (estimate)", fac(by.qbal, by.q5al), `${pm(by.q5al.cost - by.qbal.cost)}: ${dd(by.qbal, by.q5al)}`],
   ["Two-arm test: liquid and Al end piece (estimate)", fac(by.p4, by.l2al), `${pm(by.l2al.cost - by.p4.cost)}: ${dd(by.p4, by.l2al)}`]].forEach(([k, v, s]) =>
    tl.append(h("div", { class: "tile" }, h("div", { class: "k" }, k), h("div", { class: "v" }, v), h("div", { class: "s" }, s))));

  /* legend */
  const lg = $("#c-legend"); lg.innerHTML = "";
  const mini = s => { const g = h("svg:svg", { width: 18, height: 18, viewBox: "0 0 18 18" }); g.append(rcMark(s, 9, 9, 5, "var(--ink-2)")); return g; };
  RC.groups.forEach(g => lg.append(h("span", { class: "chip" }, h("span", { class: "dot", style: `background:${RC_COL[g.id]}` }), g.name)));
  lg.append(h("span", { class: "chip" }, mini({ holder: "cu", est: true }), "built Cu hemisphere", mini({ holder: "al", est: true }), "with the Al end piece (+ Al)"),
    h("span", { class: "chip" }, mini({ holder: "cu", est: false }), "Geant4", mini({ holder: "cu", est: true }), "scaling estimate, with its range"));

  /* the two panels, one vertical axis */
  const box = $("#c-panels"); box.innerHTML = "";
  const BW = Math.max(box.clientWidth || 1000, 300), side = BW >= 900;
  box.style.gridTemplateColumns = side ? "minmax(0,5fr) minmax(0,7fr)" : "minmax(0,1fr)";
  const yr = lim ? [0.1, 7] : [0.5, 1500];
  RC.stages.forEach((st, i) => {
    const card = h("div", { class: "card", style: "padding:10px 8px" },
      h("div", { style: "font-weight:600;padding:0 6px" }, st.name),
      h("div", { class: "small muted", style: "padding:0 6px 4px" }, `common cost ${rcE(st.common)}, not on the axis`));
    box.append(card);
    const W = Math.max(card.clientWidth - 16, 280);
    card.append(rcPanel(st, W, side ? 470 : 400, yr));
  });

  /* table: the same numbers */
  const t = $("#c-table"); t.innerHTML = "";
  t.append(h("tr", {}, ...["", "scenario", "what it is", "on top of the common cost", "beam days to 3 sigma", `limit after ${RC.run_beam_days} beam days / ATOMKI`, "basis"].map((x, i) => h("th", { class: i > 2 && i < 6 ? "num" : "" }, x))));
  RC.stages.forEach(st => {
    t.append(h("tr", { class: "tier" }, h("td", { colspan: 7 }, h("b", {}, st.name), ` · common cost ${rcE(st.common)} (${st.common_src})`)));
    S.filter(s => s.arms === st.arms).forEach(s => {
      const m = h("svg:svg", { width: 18, height: 18, viewBox: "0 0 18 18", style: "display:inline-block;vertical-align:-4px" }); m.append(rcMark(s, 9, 9, 5));
      t.append(h("tr", { title: s.src },
        h("td", { style: "white-space:nowrap" }, m, " ", h("b", {}, s.let)), h("td", {}, s.name), h("td", { class: "small" }, s.what + (s.front ? "" : " On the central values, a cheaper scenario of this stage does as well.")),
        h("td", { class: "num" }, rcE(s.cost), h("div", { class: "small muted" }, `${keur(s.cost_lo)}–${keur(s.cost_hi)}`)),
        h("td", { class: "num" }, rcNum(s.days[1]), h("div", { class: "small muted" }, `${rcNum(s.days[0])}–${rcNum(s.days[2])}`)),
        h("td", { class: "num" }, rcNum(s.lim[1]) + " ×", h("div", { class: "small muted" }, `${rcNum(s.lim[0])}–${rcNum(s.lim[2])}`)),
        h("td", { class: "small" }, s.est ? `estimate: anchor × ${s.f_geo.toFixed(2)}${s.f_e !== 1 ? " × " + s.f_e.toFixed(2) : ""}${s.k > 1 ? " × " + s.k.toFixed(1) : ""}` : "Geant4")));
    });
  });

  /* cards: the common costs, the four-arm lines, the upgrades with no reach number */
  const cards = $("#c-cards"); cards.innerHTML = "";
  const tab = (rows, total) => { const x = h("table", {}); rows.forEach(([a, b]) => x.append(h("tr", {}, h("td", {}, a), h("td", { class: "num" }, b))));
    if (total) x.append(h("tr", {}, h("td", {}, h("b", {}, total[0])), h("td", { class: "num" }, h("b", {}, total[1])))); return x; };
  RC.stages.forEach(st => cards.append(h("div", { class: "card" }, h("h3", { style: "margin-top:0" }, `Common cost, ${st.arms === 2 ? "two arms" : "four arms"}`),
    h("p", { class: "small muted", style: "margin:0 0 6px" }, st.common_src.charAt(0).toUpperCase() + st.common_src.slice(1) + ". Not on the plot."),
    tab(st.common_secs.map(x => [x.name, rcE(x.eur)]), ["Common cost", rcE(st.common)]))));
  const st4 = RC.stages[1], gname = Object.fromEntries(RC.groups.map(g => [g.id, g.name]));
  const c4 = h("div", { class: "card" }, h("h3", { style: "margin-top:0" }, "The four-arm energy detectors, line by line"),
    h("p", { class: "small muted", style: "margin:0 0 6px" }, "Central values. The liquid lines use the unit prices of the two-arm item list; the big plastics come from the four-arm budget. The 30 L of extra liquid for 8 cm on four arms has no price yet."));
  [["big", "qb"], ["liq2", "q5"], ["liq3", "q8"]].forEach(([g, id]) => c4.append(h("div", { style: "font-weight:600;margin:8px 0 2px" }, `${by[id].let}. ${by[id].name}`),
    tab(st4.spec[g].map(x => [x.name, rcE(x.eur)]), ["Sum", rcE(by[id].cost)])));
  cards.append(c4);
  cards.append(h("div", { class: "card" }, h("h3", { style: "margin-top:0" }, "Upgrades with no reach number"),
    h("p", { class: "small muted", style: "margin:0 0 6px" }, "Optional items of the two-arm test. They make the run safer or easier to operate. No study gives them a gain in beam days, so they are not on the plot."),
    tab(RC.other_upgrades.slice().sort((a, b) => b.eur - a.eur).map(x => [x.name, rcE(x.eur)]), ["All of them", rcE(RC.other_total)])));
}

/* ---------- tasks ---------- */
let ticks = store.get("ticks", {});
// a task is ticked when plan.py marks it done, or when this browser ticked it
const DONE = new Set(D.tasks.filter(t => t.status === "done").map(t => t.id));
const ticked = id => DONE.has(id) || !!ticks[id];
let tkWs = "all", tkWho = "all", tkHide = store.get("hidedone", false);
function tasks() {
  const f = $("#tk-filter"); f.innerHTML = "";
  const wsSel = h("select", { on: { change: e => { tkWs = e.target.value; tasks(); } } }, h("option", { value: "all" }, "all workstreams"), ...D.workstreams.map(w => h("option", { value: w.id, selected: tkWs === w.id }, w.name)));
  const whos = [...new Set(D.tasks.map(t => t.who))];
  const whoSel = h("select", { on: { change: e => { tkWho = e.target.value; tasks(); } } }, h("option", { value: "all" }, "everyone"), ...whos.map(w => h("option", { value: w, selected: tkWho === w }, w)));
  const hide = h("input", { type: "checkbox", checked: tkHide, on: { change: e => { tkHide = e.target.checked; store.set("hidedone", tkHide); tasks(); } } });
  const n = D.tasks.length, nd = D.tasks.filter(t => ticked(t.id) || t.status === "done").length;
  f.append(h("label", {}, "Workstream ", wsSel), h("label", {}, "Owner ", whoSel), h("label", {}, hide, "hide ticked"),
    h("span", { class: "muted" }, `${nd} of ${n} ticked`));
  const list = $("#tk-list"); list.innerHTML = "";
  for (const w of D.workstreams) {
    if (tkWs !== "all" && tkWs !== w.id) continue;
    const ts = D.tasks.filter(t => t.ws === w.id && (tkWho === "all" || t.who === tkWho) && !(tkHide && ticked(t.id))).sort((a, b) => a.due.localeCompare(b.due));
    if (!ts.length) continue;
    list.append(h("h3", {}, h("span", { class: "chip" }, h("span", { class: "dot", style: `background:${WS[w.id].col}` }), w.name)));
    ts.forEach(t => {
      const late = !ticked(t.id) && parse(t.due) < TODAY;
      const days = Math.round((parse(t.due) - TODAY) / DAY);
      const cb = h("input", { type: "checkbox", checked: ticked(t.id), "aria-label": "done: " + t.id,
        on: { change: e => { if (e.target.checked) ticks[t.id] = new Date().toISOString().slice(0, 10); else delete ticks[t.id]; store.set("ticks", ticks); tasks(); overview(); } } });
      list.append(h("div", { class: "task" + (ticked(t.id) ? " ticked" : "") }, cb, h("span", { class: "id" }, t.id),
        h("div", { class: "txt" }, t.t, t.dep ? h("span", { class: "muted small" }, "  ← after " + t.dep.join(", ")) : null),
        h("div", { class: "meta" }, h("b", {}, t.who), " · ", h("span", { class: late ? "late" : "" }, fmt(t.due) + (ticked(t.id) ? "" : late ? " · late" : days <= 14 ? ` · ${days} d` : "")))));
    });
  }
}

/* ---------- risks & questions ---------- */
let rSel = 0, asked = store.get("asked", {});
function risks() {
  const m = $("#rmat"); m.innerHTML = "";
  const L = ["high", "med", "low"], I = ["low", "med", "high"];
  m.append(h("div", { class: "lab" }, "likelihood ↓ / impact →"), ...I.map(i => h("div", { class: "lab" }, i)));
  L.forEach((l, li) => {
    m.append(h("div", { class: "lab" }, l));
    I.forEach((im, ii) => {
      const heat = Math.min(4, (2 - li) + ii);
      const cell = h("div", { class: "c heat" + Math.max(1, heat) });
      D.risks.forEach((r, k) => { if (r.l === l && r.i === im) { const b = h("span", { class: "r", style: k === rSel ? "outline:2px solid var(--accent);outline-offset:1px" : "", on: { click: () => { rSel = k; risks(); } } }, k + 1); tipOn(b, `<b>${k + 1}. ${r.r}</b>`); cell.append(b); } });
      m.append(cell);
    });
  });
  const r = D.risks[rSel];
  $("#risk-h").textContent = `${rSel + 1}. ${r.r}`;
  $("#risk-info").innerHTML = "";
  $("#risk-info").append(h("p", {}, h("span", { class: "chip" }, "likelihood " + r.l), " ", h("span", { class: "chip" }, "impact " + r.i)), h("p", {}, h("b", {}, "Mitigation. "), r.m),
    h("ol", { class: "small", style: "padding-left:18px;margin:8px 0 0" }, ...D.risks.map((x, k) => h("li", { style: k === rSel ? "font-weight:600" : "cursor:pointer", on: { click: () => { rSel = k; risks(); } } }, x.r))));
  const q = $("#questions"); q.innerHTML = "";
  // the plan's questions (plan.py QUESTIONS) and the item list's (test_items.py OPEN, the item page's DATA.open), by who answers
  const WHO = { "Stephan (CEA)": "CEA (Stephan, DREAM)" };
  const all = D.questions.map((x, i) => ({ who: x.who, q: x.q, k: "q:" + x.q.slice(0, 48), src: "" }));
  const open = (typeof DATA !== "undefined" && DATA.open) || [];
  open.forEach((x, i) => all.push({ who: WHO[x.who] || x.who, q: x.q, k: "q:" + x.q.slice(0, 48), src: "item list" }));
  const by = {}; all.forEach(x => (by[x.who] = by[x.who] || []).push(x));
  for (const [who, qs] of Object.entries(by)) {
    const card = h("div", { class: "card" }, h("h3", { style: "margin-top:0" }, who));
    qs.forEach(x => card.append(h("label", { style: "display:flex;gap:8px;align-items:flex-start;padding:4px 0;font-size:13.5px" + (asked[x.k] ? ";color:var(--muted)" : "") },
      h("input", { type: "checkbox", checked: !!asked[x.k], style: "margin-top:4px", on: { change: e => { if (e.target.checked) asked[x.k] = 1; else delete asked[x.k]; store.set("asked", asked); risks(); } } }),
      h("span", {}, x.q, x.src ? h("span", { class: "qsrc" }, x.src) : null))));
    q.append(card);
  }
}

/* PREDICT_JS */

/* ---------- phase 2 (planning/plan.py SLOT2) ---------- */
function slot2() {
  const s = D.slot2, b = $("#s2-main"); b.innerHTML = "";
  const ul = xs => h("ul", { class: "small", style: "margin:4px 0 12px;padding-left:18px" }, ...xs.map(x => h("li", { style: "margin:3px 0" }, x)));
  b.append(h("h3", { style: "margin-top:0" }, s.name), h("p", { class: "small", style: "margin:0 0 10px" }, s.aim),
    h("p", { class: "small muted", style: "margin:0 0 10px" }, "When: " + s.when),
    h("b", {}, "Set-up"), ul(s.setup), h("b", {}, "Programme"), ul(s.programme),
    h("p", { class: "small", style: "margin:0" }, h("b", {}, "Budget. "), s.budget, " ", h("a", { href: "budget.html?preset=self" }, "Four-arm budget page →")));
  const t = $("#s2-hand"); t.innerHTML = "";
  t.append(h("tr", {}, h("th", {}, "measured in the two-arm test"), h("th", {}, "decides for Phase 2")));
  s.handover.forEach(([a, c]) => t.append(h("tr", {}, h("td", {}, a), h("td", {}, c))));
  const r = $("#s2-reach"); r.innerHTML = "";
  const tb = h("table", { class: "small" }, h("tr", {}, h("th", {}, "set-up"), h("th", { class: "num" }, "beam days to 3σ"), h("th", { style: "width:26%" }, "log scale, 1 to 1000 days"), h("th", {}, "basis")));
  const lw = d => Math.max(2, 100 * Math.log10(Math.max(1, d)) / 3);   // bar width in %: 1 day = 0, 1000 days = 100
  let col = 0;
  s.road.forEach(x => {
    if (x.sec) { col++; tb.append(h("tr", { class: "tier" }, h("td", { colspan: 4 }, x.sec))); return; }
    const d = parseFloat(String(x.days).replace("~", ""));
    tb.append(h("tr", {}, h("td", {}, x.what), h("td", { class: "num" }, x.days),
      h("td", {}, h("span", { style: `display:block;height:12px;border-radius:0 4px 4px 0;background:var(--s${col});width:${lw(d)}%;opacity:${/estimate/.test(x.basis) ? 0.45 : 1}` })),
      h("td", { class: "small muted" }, x.basis)));
  });
  r.append(h("div", { class: "tscroll" }, tb), ul(s.notes));
}

/* ---------- draw ---------- */
const PANES = { timeline: () => { legend(); gantt(); }, reach: () => { days(); reach(); }, cost: () => reachCost(), predict: () => predict(),
  tasks: () => tasks(), risks: () => risks(), phase2: () => slot2(), overview: () => overview() };
let cur = "overview";
function show(id) { cur = id; if (PANES[id]) PANES[id](); }
let rz; addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(() => show(cur), 150); });
window.PL = { show, redraw: () => show(cur), tabs: Object.keys(PANES) };
})();
