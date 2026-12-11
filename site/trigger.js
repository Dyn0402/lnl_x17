/* The Trigger tab of lnl-test-items.html (site/trigger_pane.html), inlined by site/build_page.py.
   1. an event viewer: the two arms drawn in 3D (own projection, SVG), a track per particle, the hit parts light up;
   2. the trigger logic (N1081B sections of planning/test_items.py LOGIC), lit in step with the event;
   3. singles vs pairs, a rate and live-time calculator;
   4. the hardware block diagram; 5. the busy lock; 6. clusters of adjacent bars (Carlo Gustavino, 11 Dec 2026); 7. bench tests.
   Geometry (mm, from planning/model3d.py): Micromegas window at r = 204, drift gap to 239, active 400 x 400; SiPM wall bars at
   r = 330-333, 20 bars of 25 x 500 mm along the beam, ganged by 4 into 5 segments read at both ends; small plastics 2 x 2 of
   30 x 20 x 2 cm at r = 414; liquid (placeholder) 2 bars of 27.5 x 55 x 8 cm at r = 414. */
(function () {
  "use strict";
  const $t = id => document.getElementById(id);
  const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const escT = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  function rgbOf(c) {
    c = (c || "").trim();
    if (c[0] === "#") { const h = c.length === 4 ? c.slice(1).split("").map(x => x + x).join("") : c.slice(1); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); }
    const m = c.match(/[\d.]+/g); return m ? m.slice(0, 3).map(Number) : [128, 128, 128];
  }
  const mix = (a, b, f) => a.map((x, i) => x + (b[i] - x) * f);
  const rgbS = (c, a) => a == null ? `rgb(${c.map(x => Math.round(Math.max(0, Math.min(255, x)))).join(",")})` : `rgba(${c.map(x => Math.round(Math.max(0, Math.min(255, x)))).join(",")},${a})`;
  let C = {};
  function readColours() {
    const dark = rgbOf(css("--plane"))[0] < 80;
    C = { dark, s1: rgbOf(css("--s1")), s2: rgbOf(css("--s2")), s3: rgbOf(css("--s3")), s4: rgbOf(css("--s4")), s7: rgbOf(css("--s7")), s8: rgbOf(css("--s8")),
      ink: rgbOf(css("--ink")), ink2: rgbOf(css("--ink-2")), muted: rgbOf(css("--muted")), plane: rgbOf(css("--plane")), panel: rgbOf(css("--panel")),
      warn: rgbOf(css("--warning")), alu: dark ? [92, 97, 106] : [196, 200, 207], pmt: dark ? [70, 70, 74] : [88, 88, 92] };
  }

  // ------------------------------------------------------------------ geometry
  const G = { mm0: 204, mm1: 239, mmA: 200, w0: 330, w1: 333, wbar: 25, wlen: 250, pl0: 414, pl1: 434, liq0: 414, liq1: 494 };
  const THR = { wall: 0.35, plast: 2.0 };   // MeV: wall threshold for the wall-only PAIR (FRESH_LOOK §5.1.1), ½ MIP in 2 cm of plastic
  let calo = "plast";
  let armPhi = 0, armTarget = 0;            // 0 = arms left/right of the beam (beam days), 1 = top/bottom (cosmic nights)
  function armFrame(a) {                    // outward normal n and the across direction t of arm a (0 or 1)
    const th = (a === 0 ? 0 : Math.PI) + armPhi * Math.PI / 2;
    return { n: [Math.cos(th), Math.sin(th), 0], t: [-Math.sin(th), Math.cos(th), 0] };
  }
  const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
  const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const norm = a => mul(a, 1 / Math.hypot(a[0], a[1], a[2]));
  const Z = [0, 0, 1];

  // A box in an arm's frame: radial range r0..r1, across u0..u1, along the beam z0..z1.
  function armBox(a, r0, r1, u0, u1, z0, z1, col, id, op) {
    const f = armFrame(a), c = add(add(mul(f.n, (r0 + r1) / 2), mul(f.t, (u0 + u1) / 2)), mul(Z, (z0 + z1) / 2));
    return { c, ax: [f.n, f.t, Z], h: [(r1 - r0) / 2, (u1 - u0) / 2, (z1 - z0) / 2], col, id, op: op == null ? 1 : op };
  }
  function scene() {
    const B = [];
    for (const a of [0, 1]) {
      B.push(armBox(a, G.mm0, G.mm1, -G.mmA, G.mmA, -G.mmA, G.mmA, "mm", `mm${a}`, 0.5));
      B.push(armBox(a, G.mm1, G.mm1 + 10, -235, 235, -235, 235, "alu", `mmb${a}`, 0.35));   // readout board + support plate
      for (let i = 0; i < 20; i++) {
        const u0 = -250 + i * G.wbar;
        B.push(armBox(a, G.w0, G.w1, u0 + 0.6, u0 + G.wbar - 0.6, -G.wlen, G.wlen, Math.floor(i / 4) % 2 ? "barB" : "barA", `w${a}b${i}`));
      }
      for (let s = 0; s < 5; s++) for (const e of [-1, 1])   // the summing boards: 5 segment outputs at each end of the bars
        B.push(armBox(a, G.w0 - 4, G.w1 + 4, -250 + s * 100 + 8, -250 + s * 100 + 92, e > 0 ? 262 : -274, e > 0 ? 274 : -262, "pcb", `e${a}s${s}${e > 0 ? "d" : "u"}`));
      if (calo === "plast") {
        for (const [i, u0, z0] of [[0, -300, -200], [1, 0, -200], [2, -300, 0], [3, 0, 0]]) {
          B.push(armBox(a, G.pl0, G.pl1, u0 + 2, u0 + 298, z0 + 2, z0 + 198, "plast", `p${a}q${i}`, 0.6));
          const ue = u0 < 0 ? -1 : 1;   // light guide and PMT leave sideways, on the 20 cm edge
          B.push(armBox(a, G.pl0 + 2, G.pl1 - 2, ue * 300, ue * 345, z0 + 70, z0 + 130, "guide", `g${a}q${i}`, 0.7));
          B.push(armBox(a, G.pl0 - 9, G.pl1 + 9, ue * 345, ue * 470, z0 + 72, z0 + 128, "pmt", `pm${a}q${i}`));
        }
      } else {
        for (const [i, u0] of [[0, -275], [1, 0]]) {
          B.push(armBox(a, G.liq0, G.liq1, u0 + 3, u0 + 272, -275, 275, "liq", `p${a}q${i}`, 0.55));
          for (const e of [-1, 1]) B.push(armBox(a, G.liq0 + 12, G.liq1 - 12, u0 + 100, u0 + 175, e > 0 ? 275 : -400, e > 0 ? 400 : -275, "pmt", `pm${a}q${i}${e}`));
        }
      }
    }
    return B;
  }

  // ------------------------------------------------------------------ camera
  const VW = 900, VH = 560;
  let az = -0.55, el = 0.5, S = 0.43, CX = VW / 2, CY = VH / 2 + 8;
  const AZ0 = -0.55, EL0 = 0.5;
  function cam(p) {
    const ca = Math.cos(az), sa = Math.sin(az), ce = Math.cos(el), se = Math.sin(el);
    const x = ca * p[0] + sa * p[2], z = -sa * p[0] + ca * p[2], y = p[1];
    return [x, ce * y - se * z, se * y + ce * z];
  }
  const proj = p => { const q = cam(p), k = S * (1 - 0.1 * armPhi); return [CX + k * q[0], CY - k * q[1], q[2]]; };
  const LGT = norm([-0.35, 0.75, 0.55]);

  function boxFaces(b) {
    const F = [];
    for (let k = 0; k < 3; k++) for (const sgn of [-1, 1]) {
      const nW = mul(b.ax[k], sgn), nC = cam(nW);
      if (nC[2] <= 0.0005) continue;
      const i = (k + 1) % 3, j = (k + 2) % 3, c0 = add(b.c, mul(b.ax[k], sgn * b.h[k]));
      const pts = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([s1, s2]) => proj(add(add(c0, mul(b.ax[i], s1 * b.h[i])), mul(b.ax[j], s2 * b.h[j]))));
      const depth = proj(c0)[2];
      F.push({ pts, depth, light: Math.max(0, dot(nC, LGT)), b });
    }
    return F;
  }
  function baseCol(b) {
    switch (b.col) {
      case "mm": return mix(C.s1, C.panel, 0.68);
      case "alu": return C.alu;
      case "barA": return mix(C.s3, C.panel, 0.25);
      case "barB": return mix(C.s3, C.panel, 0.5);
      case "pcb": return C.dark ? [40, 90, 60] : [60, 130, 85];
      case "plast": return mix(C.s2, C.panel, 0.45);
      case "guide": return mix(C.s2, C.panel, 0.7);
      case "liq": return mix(C.s4, C.panel, 0.45);
      case "pmt": return C.pmt;
      default: return C.muted;
    }
  }

  // ------------------------------------------------------------------ events
  // A track: p0 -> p1 (mm), kind e+ / e- / mu / gamma; dep: energy left per layer (MeV); t0/t1: start and end of its drawing (fraction of the particle phase).
  const ray = (d, rmax, p0) => { d = norm(d); p0 = p0 || [0, 0, 0]; const r = Math.max(Math.abs(d[0]), Math.abs(d[1])); return { p0, p1: add(p0, mul(d, rmax / r)) }; };
  const LEP = { wall: 0.6, plast: 4.0, liq: 9.0, mm: 1 };
  const CV = [9, -2, 3];   // the conversion point in the Cu holder (shared by the γ and its leptons)
  const EVENTS = [
    { id: "pair", ic: "2", col: "--s8", name: "X17 → e⁺e⁻, both arms", out: ["pair", "PAIR"], arms: 0,
      tracks: [{ ...ray([1, 0.18, 0.1], 470), kind: "e+", dep: LEP }, { ...ray([-1, -0.12, 0.24], 470), kind: "e-", dep: LEP }],
      text: "Each lepton crosses a Micromegas, a bar of the SiPM wall and a plastic. In each arm the wall and the plastic fire within 20 ns, so each arm makes a <b>leg</b>. Two legs make a <b>PAIR</b>, which is never prescaled. The same event also fires the wall-only PAIR and SINGLE: the trigger word records all three.",
      rate: "Pairs of every kind reaching both arms: ~3,300 per day at 1.10 MeV, 1 µA (Geant4, sim2arm/PREDICTIONS.md §4). X17 at R(ATOMKI): ~33 per day before cuts." },
    { id: "pairw", ic: "W", col: "--s7", name: "Pair outside the plastics", out: ["pairw", "PAIR-W"], arms: 0,
      tracks: [{ ...ray([1, 0.05, 0.62], 470), kind: "e+", dep: LEP }, { ...ray([-1, -0.15, -0.58], 470), kind: "e-", dep: LEP }],
      text: "Both leptons cross a wall but miss the plastics, which cover only part of the Micromegas cone. Neither arm makes a leg. The <b>wall-only PAIR</b> (PAIR-W) needs only the two wall ORs within ±20 ns, at a threshold of 0.35–0.40 MeV, so it takes this pair. It keeps about 5 to 7 times more pairs than PAIR. These pairs have the opening angle but no energy sum.",
      rate: "Random wall pairs from the 478 keV line: 0.006–0.35 Hz at 1.10 MeV, 1 µA, depending on the light yield and the threshold (estimate, FRESH_LOOK §5.1.1)." },
    { id: "single", ic: "1", col: "--s1", name: "γ conversion: one lepton", out: ["single", "SINGLE ÷ P"], arms: 0,
      tracks: [{ p0: [0, 0, 0], p1: CV, kind: "gamma", dep: {} }, { ...ray([1, -0.22, 0.28], 470, CV), kind: "e-", dep: LEP }, { p0: CV, p1: [40, 70, -30], kind: "e+", dep: {} }],
      text: "A 17.6 MeV γ converts in the target holder. One lepton reaches an arm and makes a leg; the other is soft or goes elsewhere. One leg is a <b>SINGLE</b>. The prescaler keeps one SINGLE in P (P = 1 keeps all of them at 1 µA). Singles calibrate each arm (cosmic MIPs, the 17.6 MeV γ spectrum), map the efficiency, and give the event-mixing acceptance.",
      rate: "~70 legs per arm at 1.10 MeV, 1 µA (Geant4 with 2 plastics per arm; about twice that with 4 plastics, estimate). 220 per arm on the 441 keV day." },
    { id: "compton", ic: "γ", col: "--s4", name: "478 keV γ: Compton electron in a wall", out: ["none", "nothing"], arms: 0,
      tracks: [{ p0: [0, 0, 0], p1: [-331.5, 118, -70], kind: "gamma", dep: { wall: 0.2 } }],
      text: "The ⁷Li(p,p′γ) line gives 10⁷ photons of 478 keV per second at 1.10 MeV, 1 µA. A photon that scatters in a 3 mm bar leaves at most 0.311 MeV (the Compton edge). The wall threshold of 0.35–0.40 MeV sits above that edge and below the leptons (0.45 MeV and more), so nothing fires. One threshold is enough: no upper threshold is needed.",
      rate: "~3–4 × 10⁴ scatters per wall per second; 0.05–3 kHz per wall pass the threshold through the resolution tail (estimate)." },
    { id: "lone", ic: "×", col: "--muted", name: "One lepton, plastic missed", out: ["none", "nothing"], arms: 0,
      tracks: [{ ...ray([1, 0.1, 0.62], 470), kind: "e-", dep: LEP }],
      text: "A lepton crosses one wall and misses the plastic. The wall OR fires, but there is no leg and no second arm, so nothing is recorded. This is on purpose: a wall alone counts 1–3 kHz from the 478 keV line, which would swamp SINGLE. Therefore SINGLE keeps the plastic, and only the PAIR-W drops it.",
      rate: "" },
    { id: "cosmic", ic: "μ", col: "--ink-2", name: "Cosmic muon, arms turned vertical", out: ["pair", "PAIR"], arms: 1,
      tracks: [{ p0: [40, 620, -70], p1: [-55, -620, 95], kind: "mu", dep: { ...LEP, liq: 16 } }],
      text: "On the cosmic nights the frame is turned by 90°, so one arm is above the target and one below. A muon crosses both arms: two legs, a PAIR. The wall times differ by ~2.3 ns (the muon goes down), which is how we separate cosmics from beam pairs. These events calibrate each arm (MIP peak), measure the chamber efficiency and the segment angles.",
      rate: "1.9 PAIR triggers per second with the arms vertical, 68,000 per 10 h night (Geant4)." },
    { id: "clock", ic: "⏱", col: "--muted", name: "1 Hz clock", out: ["clock", "CLOCK"], arms: 0, tracks: [],
      text: "A clock in one N1081B section fires once per second, whatever the detectors do. These random triggers give the pedestals, the noise and the occupancy of every channel, and the random-coincidence rate under the beam.",
      rate: "1 Hz, never prescaled." },
    { id: "random", ic: "≈", col: "--s7", name: "Accidental: two 478 keV hits", out: ["pairw", "PAIR-W"], arms: 0,
      tracks: [{ p0: [0, 0, 0], p1: [331.5, -60, 160], kind: "gamma", dep: { wall: 0.42 } }, { p0: [0, 0, 0], p1: [-331.5, 140, -120], kind: "gamma", dep: { wall: 0.38 } }],
      text: "Two 478 keV photons, each in the resolution tail above the threshold, hit the two walls within 20 ns. This fires PAIR-W by accident. It is rare, and it is recognised offline: no Micromegas track points to either bar. Its rate is what sets the wall threshold.",
      rate: "0.006–0.35 Hz for two arms (estimate, Table 6 of FRESH_LOOK §5.1.1)." },
  ];

  // Hits of a track: the parts it crosses, with the fraction along the track where it enters them.
  function hitsOf(tr) {
    const out = [], d = [tr.p1[0] - tr.p0[0], tr.p1[1] - tr.p0[1], tr.p1[2] - tr.p0[2]];
    for (const a of [0, 1]) {
      const f = armFrame(a), dn = dot(d, f.n);
      if (Math.abs(dn) < 1e-9) continue;
      const at = r => { const s = (r - dot(tr.p0, f.n)) / dn; if (s < 0 || s > 1) return null; const q = add(tr.p0, mul(d, s)); return { s, q, u: dot(q, f.t), z: q[2] }; };
      const lay = (r, ok, id, kind, e) => { const h = at(r); if (h && ok(h)) out.push({ a, s: h.s, q: h.q, id: id(h), kind, E: e }); };
      if (tr.kind !== "gamma") lay((G.mm0 + G.mm1) / 2, h => Math.abs(h.u) < G.mmA && Math.abs(h.z) < G.mmA, () => `mm${a}`, "mm", 0);
      if (tr.dep.wall != null) lay((G.w0 + G.w1) / 2, h => Math.abs(h.u) < 250 && Math.abs(h.z) < G.wlen, h => `w${a}b${Math.min(19, Math.floor((h.u + 250) / G.wbar))}`, "wall", tr.dep.wall);
      if (tr.kind !== "gamma") {
        if (calo === "plast") lay(G.pl0 + 1, h => Math.abs(h.u) < 300 && Math.abs(h.z) < 200, h => `p${a}q${(h.u < 0 ? 0 : 1) + (h.z < 0 ? 0 : 2)}`, "plast", tr.dep.plast);
        else lay(G.liq0 + 1, h => Math.abs(h.u) < 275 && Math.abs(h.z) < 275, h => `p${a}q${h.u < 0 ? 0 : 1}`, "plast", tr.dep.liq);
      }
    }
    return out;
  }
  function evaluate(ev) {
    const H = ev.tracks.flatMap((tr, i) => hitsOf(tr).map(h => ({ ...h, tr: i })));
    const L = { in_w: [0, 0], in_p: [0, 0], or_w: [0, 0], or_p: [0, 0], leg: [0, 0], mm: [0, 0] };
    for (const h of H) {
      if (h.kind === "wall") { L.in_w[h.a] = 1; if (h.E >= THR.wall) L.or_w[h.a] = 1; }
      if (h.kind === "plast") { L.in_p[h.a] = 1; if (h.E >= THR.plast) L.or_p[h.a] = 1; }
      if (h.kind === "mm") L.mm[h.a] = 1;
    }
    L.leg = [0, 1].map(a => L.or_w[a] && L.or_p[a] ? 1 : 0);
    L.single = L.leg[0] || L.leg[1] ? 1 : 0;
    L.pair = L.leg[0] && L.leg[1] ? 1 : 0;
    L.pairw = L.or_w[0] && L.or_w[1] ? 1 : 0;
    L.clock = ev.id === "clock" ? 1 : 0;
    L.master = L.pair || L.pairw || L.single || L.clock ? 1 : 0;
    L.onlyP = L.single && !L.pair && !L.pairw && !L.clock;   // accepted only if the ÷P counter says so
    return { H, L };
  }

  // ------------------------------------------------------------------ animation state
  let cur = EVENTS.find(e => e.id === new URLSearchParams(location.search).get("ev")) || EVENTS[0], res = null, t0 = 0, raf = 0, visible = false, auto = false, autoT = 0;
  const PH = { arms: 700, part: 1300, logic0: 1450, step: 230 };   // ms
  const TRK = { "e+": "--s8", "e-": "--s7", mu: "--ink", gamma: "--s4" };
  function play(ev) {
    cur = ev; armTarget = ev.arms; res = null; t0 = performance.now();
    $t("tg-evs").querySelectorAll(".tg-ev").forEach(b => b.setAttribute("aria-pressed", b.dataset.ev === ev.id));
    if (!raf) raf = requestAnimationFrame(frame);
  }
  function frame(now) {
    raf = 0; if (!visible) return;
    let t = now - t0;
    const armDone = Math.abs(armPhi - armTarget) < 1e-3;
    if (!armDone) {   // turn the arms first (cosmic nights), then play the particles
      const k = Math.min(1, t / PH.arms), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      armPhi = armTarget ? e : 1 - e;
      if (k >= 1) { armPhi = armTarget; t0 = now; t = 0; res = null; }
      draw(-1); logicState(null, 0); raf = requestAnimationFrame(frame); return;
    }
    if (!res) { res = evaluate(cur); describe(); }
    draw(t); logicState(res, t);
    const end = PH.logic0 + 9 * PH.step + 400;
    if (auto && t > end + 1800) { const i = EVENTS.indexOf(cur); play(EVENTS[(i + 1) % EVENTS.length]); return; }
    if (t < end || auto) raf = requestAnimationFrame(frame);
  }
  const redraw = () => { if (!raf) raf = requestAnimationFrame(frame); };

  // ------------------------------------------------------------------ 3D drawing
  function draw(t) {
    const B = scene(), H = res ? res.H : [], tp = t < 0 ? -1 : Math.min(1, t / PH.part);
    const lit = {};   // part id -> {kind, E, k}: k = how long ago (fraction) it was hit
    for (const h of H) { const lo = trackStart(h.tr); if (tp >= 0 && tp >= lo + h.s * (trackFrac(h.tr) - lo)) lit[h.id] = h; }
    // the segment boards light when their segment fires (above threshold), at both ends
    for (const h of H) if (h.kind === "wall" && lit[h.id] && h.E >= THR.wall) { const s = Math.floor(+h.id.split("b")[1] / 4); lit[`e${h.a}s${s}u`] = lit[`e${h.a}s${s}d`] = { kind: "board" }; }
    let faces = [];
    for (const b of B) faces = faces.concat(boxFaces(b));
    faces.sort((x, y) => x.depth - y.depth);
    const parts = [];
    // floor shadow and the beam line
    const sh = [[-650, -560, -650], [650, -560, -650], [650, -560, 650], [-650, -560, 650]].map(proj);
    parts.push(`<polygon points="${sh.map(p => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ")}" fill="${rgbS(C.ink, C.dark ? 0.05 : 0.035)}"/>`);
    const bl0 = proj([0, 0, -1100]), bl1 = proj([0, 0, 0]);
    parts.push(`<line x1="${bl0[0]}" y1="${bl0[1]}" x2="${bl1[0]}" y2="${bl1[1]}" stroke="${rgbS(C.s8)}" stroke-width="2" stroke-dasharray="7 5" opacity="0.8"/>`);
    const pipeA = proj([0, 22, -1100]), pipeB = proj([0, 22, -30]), pipeC = proj([0, -22, -1100]), pipeD = proj([0, -22, -30]);
    parts.push(`<polygon points="${[pipeA, pipeB, pipeD, pipeC].map(p => p[0] + "," + p[1]).join(" ")}" fill="${rgbS(C.alu, 0.35)}" stroke="${rgbS(C.alu)}" stroke-width="0.8"/>`);
    for (const f of faces) {
      const b = f.b, L = lit[b.id];
      let col = baseCol(b), k = 0.62 + 0.38 * f.light, stroke = rgbS(mix(col, C.ink, 0.25), 0.5), sw = 0.6, op = b.op;
      if (L) {
        const sub = (L.kind === "wall" && L.E < THR.wall) || (L.kind === "plast" && L.E != null && L.E < THR.plast);
        const hc = sub ? C.warn : L.kind === "mm" ? C.s1 : L.kind === "wall" ? [255, 238, 120] : L.kind === "board" ? [120, 255, 150] : [255, 200, 110];
        col = mix(col, hc, sub ? 0.6 : 0.85); k = Math.max(k, 0.95); stroke = rgbS(sub ? C.warn : C.ink, 0.9); sw = 1.4; op = L.kind === "mm" ? 0.62 : Math.max(op, 0.95);
      }
      parts.push(`<polygon points="${f.pts.map(p => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ")}" fill="${rgbS(mul(col, k))}" fill-opacity="${op}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round"${L ? ' filter="url(#tgglow)"' : ""}/>`);
    }
    // the target: Cu hemisphere
    const tc = proj([0, 0, 0]);
    parts.push(`<circle cx="${tc[0]}" cy="${tc[1]}" r="${(14 * S + 3).toFixed(1)}" fill="${rgbS(mix([184, 115, 51], C.panel, 0.2))}" stroke="${rgbS(C.ink, 0.5)}" stroke-width="0.8"/>`);
    // tracks
    if (tp >= 0) cur.tracks.forEach((tr, i) => {
      const fr = trackFrac(i), lo = trackStart(i);
      const k = Math.max(0, Math.min(1, (tp - lo) / Math.max(1e-6, fr - lo)));
      if (k <= 0) return;
      const pe = add(tr.p0, mul([tr.p1[0] - tr.p0[0], tr.p1[1] - tr.p0[1], tr.p1[2] - tr.p0[2]], k));
      const a = proj(tr.p0), b = proj(pe), col = rgbS(rgbOf(css(TRK[tr.kind])));
      if (tr.kind === "gamma") parts.push(`<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${col}" stroke-width="2.2" stroke-dasharray="2 5" stroke-linecap="round"/>`);
      else parts.push(`<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="${col}" stroke-width="3" stroke-linecap="round" filter="url(#tgglow)"/>`);
      if (k < 1) parts.push(`<circle cx="${b[0]}" cy="${b[1]}" r="4.5" fill="${col}" filter="url(#tgglow)"/>`);
      else if (i === 0 || tr.kind !== cur.tracks[0].kind) {
        const lab = { "e+": "e⁺", "e-": "e⁻", mu: "μ", gamma: "γ" }[tr.kind];
        if (Math.hypot(b[0] - a[0], b[1] - a[1]) > 30) parts.push(`<text x="${b[0] + 6}" y="${b[1] - 6}" font-size="15" font-weight="700" fill="${col}">${lab}</text>`);
      }
    });
    // energy labels at the hits
    if (tp >= 0) for (const h of H) if (lit[h.id] && h.E != null && (h.kind === "wall" || h.kind === "plast")) {
      const p = proj(h.q), sub = h.kind === "wall" ? h.E < THR.wall : h.E < THR.plast;
      const txt = h.kind === "wall" ? `${h.E.toFixed(2)} MeV ${sub ? "< 0.35" : "✓"}` : `${h.E.toFixed(0)} MeV ✓`;
      parts.push(`<g transform="translate(${(p[0] + 10).toFixed(1)},${(p[1] + (h.kind === "wall" ? 18 : -12)).toFixed(1)})"><rect x="-3" y="-11" width="${txt.length * 6.6 + 6}" height="15" rx="4" fill="${rgbS(C.panel, 0.88)}" stroke="${rgbS(sub ? C.warn : C.muted, 0.7)}"/><text font-size="11" fill="${rgbS(sub ? rgbOf(css("--warn-ink")) : C.ink)}">${txt}</text></g>`);
    }
    // labels for one arm
    const f0 = armFrame(0);
    const lab = (p, txt) => {
      const q = proj(p), vx = q[0] - CX, vy = q[1] - CY, r = Math.hypot(vx, vy) || 1;
      let x = q[0] + 70 * vx / r, y = q[1] + 55 * vy / r;
      const w = txt.length * 6.4 + 12; x = Math.max(6, Math.min(VW - w - 6, vx < 0 ? x - w : x)); y = Math.max(16, Math.min(VH - 8, y));
      const ax = vx < 0 ? x + w : x;
      return `<g><line x1="${q[0]}" y1="${q[1]}" x2="${ax}" y2="${y - 4}" stroke="${rgbS(C.muted)}" stroke-width="0.9"/><circle cx="${q[0]}" cy="${q[1]}" r="2.2" fill="${rgbS(C.muted)}"/>
        <rect x="${x}" y="${y - 15}" width="${w}" height="20" rx="10" fill="${rgbS(C.panel, 0.9)}" stroke="${rgbS(C.muted, 0.5)}"/><text x="${x + 6}" y="${y - 1}" font-size="12" fill="${rgbS(C.ink2)}">${txt}</text></g>`; };
    const P = (r, u, z) => add(add(mul(f0.n, r), mul(f0.t, u)), mul(Z, z));
    if (t < 0 || t > PH.part * 0.15 || !res) {
      parts.push(lab(P(221, 150, -200), "Micromegas, 3 cm drift"));
      parts.push(lab(P(331, -240, 150), "SiPM wall: 20 bars → 5 segments"));
      parts.push(lab(P(434, 280, 180), calo === "plast" ? "4 small plastics + PMTs" : "liquid, 2 bars + PMTs"));
      parts.push(lab(P(331, 200, 268), "segment outputs, both ends"));
      parts.push(lab([0, 0, -800], "proton beam"));
      parts.push(lab([0, 10, 0], "Li target, Cu holder"));
    }
    $t("tg-svg").innerHTML = `<defs><filter id="tgglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>` + parts.join("");
    $t("tg-hud").innerHTML = `<b>${armPhi > 0.5 ? "Cosmic night: arms above and below the target" : "Beam day: arms left and right of the beam"}</b> · drag to turn · double-click to reset`;
  }
  // Tracks are drawn one after another only when they share a start (γ, then its lepton); otherwise together.
  function trackStart(i) { const tr = cur.tracks[i]; return tr.kind !== "gamma" && cur.tracks.some(o => o.kind === "gamma" && o.p1 === tr.p0) ? 0.25 : 0; }
  function trackFrac(i) { const tr = cur.tracks[i]; return tr.kind === "gamma" && cur.tracks.some(o => o.p0 === tr.p1) ? 0.25 : 1; }

  // ------------------------------------------------------------------ the event list and its description
  function evList() {
    $t("tg-evs").innerHTML = EVENTS.map(ev => `<button class="tg-ev" data-ev="${ev.id}" aria-pressed="${ev === cur}">
      <span class="ic" style="background:var(${ev.col})">${ev.ic}</span><span>${escT(ev.name)}</span><span class="out tg-out-${ev.out[0]}">${ev.out[1]}</span></button>`).join("");
  }
  function describe() {
    const L = res.L;
    const chip = (on, txt, col, sub) => `<span class="tg-chip${on ? " on" : sub ? " sub" : ""}" style="${on ? `background:var(${col})` : ""}">${txt}</span>`;
    const ang = cur.tracks.length >= 2 && cur.tracks[0].kind !== "gamma" ? (() => { const d = cur.tracks.map(t => norm([t.p1[0] - t.p0[0], t.p1[1] - t.p0[1], t.p1[2] - t.p0[2]])); return Math.acos(Math.max(-1, Math.min(1, dot(d[0], d[1])))) * 180 / Math.PI; })() : null;
    $t("tg-desc").innerHTML = `<h3>${escT(cur.name)}</h3><div>${cur.text}</div>
      <div class="tg-chips">${[0, 1].map(a => chip(L.or_w[a], `wall ${a + 1}`, "--s3", L.in_w[a] && !L.or_w[a]) + chip(L.or_p[a], `plastic ${a + 1}`, "--s2", L.in_p[a] && !L.or_p[a]) + chip(L.leg[a], `leg ${a + 1}`, "--s1")).join("")}</div>
      <div class="tg-chips">${chip(L.pair, "PAIR", "--s8")}${chip(L.pairw, "PAIR-W", "--s7")}${chip(L.single, L.onlyP ? "SINGLE (kept 1 in P)" : "SINGLE", "--s1")}${chip(L.clock, "CLOCK", "--ink-2")}${chip(L.master, L.master ? "→ recorded" : "not recorded", "--good")}</div>
      ${ang && cur.id !== "random" ? `<div class="small muted">Opening angle of this pair: ${ang.toFixed(0)}°.</div>` : ""}
      ${cur.rate ? `<div class="small muted" style="margin-top:4px">${cur.rate}</div>` : ""}`;
  }

  // ------------------------------------------------------------------ logic diagram
  // Nodes: [id, x, y, w, h, title, sub, section]. Section labels follow planning/test_items.py LOGIC.
  const ND = [
    ["in_w0", 20, 30, 150, 52, "Wall 1", "5 segment sums (428F)", "", "--s3"],
    ["in_p0", 20, 100, 150, 52, "Plastics 1", "4 PMTs, BNC T on base", "", "--s2"],
    ["in_w1", 20, 300, 150, 52, "Wall 2", "5 segment sums (428F)", "", "--s3"],
    ["in_p1", 20, 370, 150, 52, "Plastics 2", "4 PMTs, BNC T on base", "", "--s2"],
    ["or_w0", 220, 30, 150, 52, "Wall OR 1", "≥ 0.35–0.40 MeV", "1.A"],
    ["or_p0", 220, 100, 150, 52, "Plastic OR 1", "≥ ½ MIP", "1.C"],
    ["or_w1", 220, 300, 150, 52, "Wall OR 2", "≥ 0.35–0.40 MeV", "1.B"],
    ["or_p1", 220, 370, 150, 52, "Plastic OR 2", "≥ ½ MIP", "1.D"],
    ["leg0", 420, 65, 140, 52, "Leg 1", "wall AND plastic, 20 ns", "2.A"],
    ["leg1", 420, 335, 140, 52, "Leg 2", "wall AND plastic, 20 ns", "2.B"],
    ["pairw", 420, 200, 140, 52, "PAIR-W", "wall 1 AND wall 2, ±20 ns", "3.A"],
    ["single", 610, 30, 130, 52, "SINGLE", "leg 1 OR leg 2", "2.C"],
    ["presc", 610, 100, 130, 46, "÷ P", "prescaler", "3.B"],
    ["pair", 610, 200, 130, 52, "PAIR", "leg 1 AND leg 2, 50 ns", "2.D"],
    ["clock", 610, 300, 130, 46, "Clock 1 Hz", "pulse generator", "4.A"],
    ["master", 780, 175, 140, 100, "Master OR", "PAIR | PAIR-W|SINGLE÷P | clock|vetoed by BUSY", "3.C"],
    ["busy", 780, 400, 140, 62, "BUSY", "DREAM busy OR hold|OR digitizer busy", "3.D"],
    ["n93", 960, 300, 145, 52, "Hold gate", "N93B, a few µs", "", "--critical"],
    ["tcm", 960, 20, 145, 52, "DREAM TCM", "2048 strips, 20 × 60 ns", "", "--s1"],
    ["dig", 960, 90, 145, 52, "Digitizer TRG-IN", "33–37 channels", "", "--s7"],
    ["word", 960, 160, 145, 52, "Trigger word", "4 bits → digitizer", "", "--s7"],
    ["sca", 960, 230, 145, 52, "Scalers", "12 counters", "4.C–5.A"],
    ["dbusy", 960, 430, 145, 52, "DREAM busy", "TCM output, 298 µs", "", "--critical"],
  ];
  const NI = Object.fromEntries(ND.map(n => [n[0], n]));
  // Edges: [from, to, kind, (optional) explicit path]; kind: a = analog (detector colour), l = logic, b = busy
  const ED = [["in_w0", "or_w0", "a", "--s3"], ["in_p0", "or_p0", "a", "--s2"], ["in_w1", "or_w1", "a", "--s3"], ["in_p1", "or_p1", "a", "--s2"],
    ["or_w0", "leg0", "l"], ["or_p0", "leg0", "l"], ["or_w1", "leg1", "l"], ["or_p1", "leg1", "l"], ["or_w0", "pairw", "l"], ["or_w1", "pairw", "l"],
    ["leg0", "single", "l"], ["leg1", "single", "l"], ["single", "presc", "l", null, "v"], ["leg0", "pair", "l"], ["leg1", "pair", "l"],
    ["presc", "master", "l"], ["pair", "master", "l"], ["pairw", "master", "l", null, "pw"], ["clock", "master", "l"],
    ["master", "tcm", "l"], ["master", "dig", "l"], ["master", "word", "l"], ["master", "sca", "l"],
    ["master", "n93", "l"], ["n93", "busy", "b", null, "n93"], ["dbusy", "busy", "b", null, "db"], ["busy", "master", "b", null, "veto"]];
  // Lanes: the x of the vertical part of each left-to-right edge, so that edges do not share a line
  const LANE = { "or_w0>leg0": 392, "or_p0>leg0": 392, "or_w1>leg1": 392, "or_p1>leg1": 392, "or_w0>pairw": 402, "or_w1>pairw": 402,
    "leg0>single": 585, "leg1>single": 595, "leg0>pair": 585, "leg1>pair": 595, "presc>master": 758, "pair>master": 758, "pairw>master": 580, "clock>master": 758 };
  function port(n, side) { const [, x, y, w, h] = n; return side === "r" ? [x + w, y + h / 2] : side === "l" ? [x, y + h / 2] : side === "t" ? [x + w / 2, y] : [x + w / 2, y + h]; }
  function edgePath(e) {
    const A = NI[e[0]], B = NI[e[1]], how = e[4];
    if (how === "v") { const p = port(A, "b"), q = port(B, "t"); return `M${p[0]},${p[1]} L${q[0]},${q[1]}`; }
    if (how === "veto") { const p = port(A, "t"), q = port(B, "b"); return `M${p[0]},${p[1]} L${q[0]},${q[1]}`; }
    if (how === "pw") { const p = port(A, "r"); return `M${p[0]},${p[1]} L575,${p[1]} L575,268 L760,268 L760,258 L780,258`; }
    if (how === "n93") { const p = port(A, "l"); return `M${p[0]},${p[1]} L945,${p[1]} L945,420 L920,420`; }
    if (how === "db") { const p = port(A, "l"); return `M${p[0]},${p[1]} L938,${p[1]} L938,442 L920,442`; }
    const p = port(A, "r"), q = port(B, "l"), mx = LANE[e[0] + ">" + e[1]] || (p[0] + q[0]) / 2;
    return `M${p[0]},${p[1]} L${mx},${p[1]} L${mx},${q[1]} L${q[0]},${q[1]}`;
  }
  const NJOB = {
    in_w0: "The 20 bars of a wall are summed by 4 on INFN Milano's boards, at both ends: 10 outputs per wall. Each output is split by a LEMO T on the board: one copy to the digitizer, one into a 428F section that adds the two ends of a segment (5 sums per wall).",
    in_p0: "Each PMT is split by a BNC T on its base: one copy to the digitizer, one straight into the plastic OR (4 PMTs per arm; 2 or 3 bars × 2 ends with the liquid).",
    or_w0: "N1081B section 1.A (arm 2: 1.B), OR function: the 5 segment sums on 5 inputs, each with its own discriminator. Threshold 0.35–0.40 MeV: above the 0.311 MeV Compton edge of the 478 keV line, below the leptons (≥ 0.45 MeV). n_TOF ran at ½ MIP (0.30 MeV).",
    or_p0: "N1081B section 1.C (arm 2: 1.D): OR of the arm's PMTs, discriminated at ½ MIP.",
    leg0: "N1081B section 2.A (arm 2: 2.B), AND: wall OR AND plastic OR within 20 ns, the wall input delayed by +20 ns as at n_TOF. A leg is one arm with a charged particle that reached the energy detector.",
    pairw: "N1081B section 3.A, AND: wall OR 1 AND wall OR 2 within ±20 ns, no plastic needed (decided 4 Dec). It takes the pairs that miss the plastics: ~5–7 × more pairs than PAIR.",
    single: "N1081B section 2.C: SINGLE = leg 1 OR leg 2. One arm is enough.",
    presc: "N1081B section 3.B, SCALER function as a frequency divider: keeps 1 SINGLE in P (P a run setting, 1 at 1 µA). The scalers count SINGLE before and after ÷P, so the singles are exactly normalised for any P. Even P only, per the manual (to check, test T1).",
    pair: "N1081B section 2.D: PAIR = leg 1 AND leg 2 within 50 ns. Never prescaled.",
    clock: "N1081B section 4.A, pulse generator: 1 Hz random trigger for pedestals and occupancy (the n_TOF notes say a 150 ms period silently disabled this output: check 1 Hz on the bench).",
    master: "N1081B section 3.C, OR with VETO: master trigger = PAIR OR PAIR-W OR SINGLE÷P OR clock, vetoed while BUSY. Its copies go out through the fan-out (4.B).",
    busy: "N1081B section 3.D, OR: BUSY = DREAM's busy OR the hold gate OR the digitizer's busy. It vetoes the master OR, so DREAM never sees a trigger it would drop.",
    n93: "CAEN N93B dual timer (rented): a short hold gate started by every trigger, covering the µs before DREAM's busy rises. Fallback: a fixed 330–350 µs busy if the TCM busy line cannot be used.",
    tcm: "The DREAM trigger and clock module: one trigger in, the 4 FEUs read 2048 strips, 20 samples of 60 ns (32 for the 93/5/2 gas).",
    dig: "The scintillator digitizer (V1742 + one desktop unit, or five 8-channel units): 20 wall outputs, the PMTs, the γ monitor and the trigger word.",
    word: "Copies of PAIR, PAIR-W, SINGLE÷P and the clock, stretched to 200 ns, in 4 spare digitizer channels: every event says which trigger fired it.",
    sca: "Sections 4.C, 4.D, 5.A as counters: wall and plastic ORs, legs, SINGLE before and after ÷P, PAIR, PAIR-W, clock, offered and accepted triggers, the γ monitor. Live time = accepted / offered, measured.",
    dbusy: "DREAM's TCM has a busy output, but its LEMO is not fitted: to solder before the run, then measure its level, polarity and delay (test T2).",
  };
  NJOB.in_w1 = NJOB.in_w0; NJOB.in_p1 = NJOB.in_p0; NJOB.or_w1 = NJOB.or_w0; NJOB.or_p1 = NJOB.or_p0; NJOB.leg1 = NJOB.leg0;
  function logicDraw() {
    const s = [];
    s.push(`<defs><marker id="tgarr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--axis)"/></marker>
      <marker id="tgarr-on" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--accent)"/></marker></defs>`);
    s.push(`<text x="20" y="18" font-size="11" fill="var(--muted)" letter-spacing=".05em">ARM 1</text><text x="20" y="290" font-size="11" fill="var(--muted)" letter-spacing=".05em">ARM 2</text>`);
    s.push(`<line x1="10" y1="262" x2="580" y2="262" stroke="var(--grid)" stroke-dasharray="3 4"/>`);
    ED.forEach((e, i) => s.push(`<path id="tge${i}" class="ed${e[2] === "b" ? " busy" : ""}" d="${edgePath(e)}" marker-end="url(#tgarr)"${e[2] === "a" ? ` style="stroke:var(${e[3]})"` : e[2] === "b" ? ' style="stroke:var(--critical)"' : ""}/>`));
    s.push(`<text x="${NI.busy[1] + 78}" y="${NI.busy[2] - 50}" font-size="10.5" fill="var(--critical-ink)">VETO</text>`);
    for (const n of ND) {
      const [id, x, y, w, h, t, sub, sec, col] = n;
      s.push(`<g class="nd" id="tgn-${id}" data-nd="${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="9"${col ? ` style="stroke:var(${col})"` : ""}/>
        ${col ? `<rect x="${x}" y="${y}" width="5" height="${h}" rx="2" style="fill:var(${col});stroke:none"/>` : ""}
        <text x="${x + 12}" y="${y + 21}" font-weight="650">${t}</text>${sub.split("|").map((l, i) => `<text class="s" x="${x + 12}" y="${y + 37 + 13 * i}">${l.trim()}</text>`).join("")}
        ${sec ? `<text class="f" x="${x + w - 8}" y="${y + 15}" text-anchor="end">${sec}</text>` : ""}</g>`);
    }
    s.push(`<text x="580" y="508" font-size="11" fill="var(--muted)" text-anchor="middle">Outputs on the right: copies from the master fan-out (section 4.B)</text>`);
    $t("tg-logic").innerHTML = s.join("");
  }
  // Which nodes are on at which step of the event.
  function logicState(r, t) {
    const on = new Set(), dim = new Set(), step = {};
    if (r) {
      const L = r.L, k = Math.floor((t - PH.logic0) / PH.step);
      const at = (id, st, cond, isDim) => { if (cond && k >= st) { (isDim ? dim : on).add(id); step[id] = st; } };
      for (const a of [0, 1]) {
        at(`in_w${a}`, 0, L.in_w[a]); at(`in_p${a}`, 0, L.in_p[a]);
        at(`or_w${a}`, 1, L.or_w[a]); at(`or_w${a}`, 1, L.in_w[a] && !L.or_w[a], true);
        at(`or_p${a}`, 1, L.or_p[a]); at(`leg${a}`, 2, L.leg[a]);
      }
      at("pairw", 2, L.pairw); at("single", 3, L.single); at("presc", 4, L.single); at("pair", 3, L.pair); at("clock", 3, L.clock);
      at("master", 5, L.master);
      for (const o of ["tcm", "dig", "word", "sca"]) at(o, 6, L.master);
      at("n93", 7, L.master); at("dbusy", 7, L.master); at("busy", 8, L.master);
    }
    for (const n of ND) {
      const g = $t("tgn-" + n[0]); if (!g) continue;
      const isOn = on.has(n[0]);
      g.classList.toggle("on", isOn); g.classList.toggle("dim", dim.has(n[0]));
      const col = n[0] === "busy" || n[0] === "n93" || n[0] === "dbusy" ? "--critical" : n[0] === "pair" ? "--s8" : n[0] === "pairw" ? "--s7" : n[8] || "--accent";
      const r0 = g.querySelector("rect");
      r0.style.fill = isOn ? `color-mix(in srgb, var(${col}) 16%, var(--panel))` : "";
      r0.style.stroke = isOn ? `var(${col})` : n[8] ? `var(${n[8]})` : "";
    }
    ED.forEach((e, i) => {
      const p = $t("tge" + i); if (!p) return;
      const lit = on.has(e[0]) && on.has(e[1]);
      p.classList.toggle("on", lit); p.classList.toggle("tg-flow", lit && e[2] !== "b");
      p.setAttribute("marker-end", lit ? "url(#tgarr-on)" : "url(#tgarr)");
      p.style.stroke = lit ? (e[2] === "a" ? `var(${e[3]})` : e[2] === "b" ? "var(--critical)" : "var(--accent)") : (e[2] === "a" ? `var(${e[3]})` : e[2] === "b" ? "var(--critical)" : "");
      p.style.opacity = r && !lit && on.size ? 0.35 : 1;
    });
  }

  // ------------------------------------------------------------------ singles vs pairs, rates
  function cmpCards() {
    const card = (col, name, tag, def, items) => `<div class="card" style="--c:var(${col})"><h3>${name} <span class="small muted" style="font-weight:400">${tag}</span></h3>
      <div class="def">${def}</div><ul>${items.map(x => `<li>${x}</li>`).join("")}</ul></div>`;
    $t("tg-cmp").innerHTML =
      card("--s1", "SINGLE", "one arm, prescaled ÷ P", "leg = wall OR AND plastic OR (20 ns)<br>SINGLE = leg 1 OR leg 2", [
        "<b>What for:</b> the gain of each arm from cosmic MIPs and the 17.6 MeV γ spectrum, efficiency maps, the acceptance from event mixing, the rate per µA that measures the Li film.",
        "<b>Why the plastic:</b> a wall alone counts 1–3 kHz of 478 keV Compton electrons. The plastic behind it (or the liquid) needs a real charged particle with MeV of energy.",
        "<b>Rate:</b> ~70 Hz per arm at 1.10 MeV, 1 µA (Geant4, 2 plastics per arm). P = 1 keeps all of them: 96 % live time with 2 plastics per arm, ~92 % with 4 (estimate). P is raised only if the rate needs it."]) +
      card("--s8", "PAIR", "two legs, never prescaled", "PAIR = leg 1 AND leg 2 (50 ns)", [
        "<b>What for:</b> the physics: e⁺e⁻ pairs with both energies (the 18.15 MeV line, the IPC continuum, X17).",
        "<b>Rate:</b> ~3,300 pairs per day of all kinds at 1.10 MeV, 1 µA; random legs add ~9 per day (Geant4).",
        "On the cosmic nights (arms vertical) PAIR takes the through-going muons: 1.9 Hz."]) +
      card("--s7", "PAIR-W", "wall-only pair, never prescaled", "PAIR-W = wall OR 1 AND wall OR 2 (±20 ns)", [
        "<b>What for:</b> the pairs that miss the plastics. In the two-arm run only 0.8 % of X17 pairs make two legs; with a wall-only pair 5 (16 bars) to 7 (20 bars) times more.",
        "These pairs have the opening angle but no energy sum: for the comparison with Geant4, the 441 keV calibration and the event-mixing acceptance.",
        "<b>Threshold:</b> 0.35–0.40 MeV keeps the random wall pairs below ~0.4 Hz. Every PAIR is also a PAIR-W; the trigger word says which fired."]);
  }
  // Rates (Hz). legs: per arm, beam + cosmics, Geant4 with 2 plastics per arm (sim2arm/PREDICTIONS.md §2-3); pairs: all kinds in both arms
  // (§4); pairw: wall-only pairs, physics (≈ 5 × PAIR, toy) + randoms (FRESH_LOOK Table 6, 50 pe/MeV at 0.35 MeV).
  const COND = [
    { id: "b1", name: "1.10 MeV, 1 µA", legs: 73.4, pair: 0.038, pairw: 0.19 + 0.07 },
    { id: "b4", name: "1.10 MeV, 4 µA", legs: 66.6 * 4 + 6.8, pair: 0.15, pairw: 0.76 + 1.1 },
    { id: "l1", name: "441 keV day, 1 µA", legs: 224, pair: 0.104, pairw: 0.52 },
    { id: "cn", name: "cosmic night", legs: 18.1, pair: 1.89, pairw: 2.3 },
  ];
  const AREA = [{ id: 1, name: "2 plastics per arm (Geant4)" }, { id: 2, name: "4 plastics (× 2, area)" }, { id: 2.5, name: "liquid, 2 bars (× 2.5, area)" }];
  const TAU = [{ id: 298, name: "20 samples, 298 µs" }, { id: 477, name: "32 samples, 477 µs (93/5/2)" }];
  const PS = [1, 2, 5, 10, 20, 50];
  let rc = { c: "b1", a: 2, tau: 298, p: 1 };
  function rateSel() {
    const seg = (key, list) => `<span class="seg" role="group">${list.map(o => `<button data-rk="${key}" data-rv="${o.id}" aria-pressed="${String(rc[key]) === String(o.id)}">${o.name}</button>`).join("")}</span>`;
    $t("tg-rsel").innerHTML = `<span class="lab">Condition</span>${seg("c", COND)}<span class="lab">Behind the wall</span>${seg("a", AREA)}
      <span class="lab">DREAM samples</span>${seg("tau", TAU)}<span class="lab">Prescale P</span>${seg("p", PS.map(p => ({ id: p, name: String(p) })))}`;
  }
  function rateCalc(r) {
    const c = COND.find(x => x.id === r.c), a = r.c === "cn" ? 1 : +r.a;   // the cosmic numbers are per muon: the area factor is not applied
    const legs = c.legs * a, single = 2 * legs, s = single / r.p, f = s + c.pairw + 1, live = 1 / (1 + f * r.tau * 1e-6);
    return { c, legs, single, s, f, live, pw: c.pairw, pair: c.pair * (r.c === "cn" ? 1 : a) };
  }
  function rateDraw() {
    const R = rateCalc(rc), fmt = x => x >= 100 ? x.toFixed(0) : x >= 10 ? x.toFixed(1) : x.toFixed(2);
    const W = R.f, seg = (v, col, lab) => `<i style="width:${100 * v / W}%;background:var(${col})" data-tip="${lab}: ${fmt(v)} Hz"></i>`;
    $t("tg-rate").innerHTML = `<div class="tg-bar" style="margin:6px 0 4px">${seg(R.s, "--s1", "SINGLE ÷ P")}${seg(R.pw, "--s7", "PAIR-W (includes every PAIR)")}${seg(1, "--muted", "clock")}</div>
      <div class="tg-legend" style="margin:0 0 10px"><span><i style="background:var(--s1)"></i>SINGLE ÷ P ${fmt(R.s)} Hz</span><span><i style="background:var(--s7)"></i>PAIR-W + PAIR ${fmt(R.pw)} Hz</span><span><i style="background:var(--muted)"></i>clock 1 Hz</span></div>
      <div class="tiles" style="margin:0">
        <div class="tile"><div class="k">Triggers offered</div><div class="v">${fmt(R.f)} Hz</div><div class="s">${fmt(R.single)} Hz of singles before ÷ P</div></div>
        <div class="tile${R.live < 0.9 ? "" : " lead"}"><div class="k">DREAM live time</div><div class="v" style="color:${R.live < 0.9 ? "var(--critical-ink)" : R.live < 0.95 ? "var(--warn-ink)" : "var(--good-ink)"}">${(100 * R.live).toFixed(1)} %</div><div class="s">1 / (1 + f τ); the pairs lose the same fraction</div></div>
        <div class="tile"><div class="k">Singles kept per hour</div><div class="v">${(R.s * R.live * 3600 / 1000).toFixed(0)}k</div><div class="s">for the gain and efficiency maps of each arm</div></div>
        <div class="tile"><div class="k">Pairs recorded per day</div><div class="v">${Math.round(R.pw * R.live * 86400).toLocaleString("en-US")}</div><div class="s">PAIR-W ∪ PAIR; ${Math.round(R.pair * R.live * 86400).toLocaleString("en-US")} with both energies</div></div>
      </div>
      <p class="small muted" style="margin:8px 0 0">Legs per arm from Geant4 with 2 plastics per arm (sim2arm/PREDICTIONS.md), scaled by the area behind the wall (estimate); PAIR-W = 5 × the physics pairs (toy) + the random wall pairs (FRESH_LOOK §5.1.1, 50 pe/MeV at 0.35 MeV). 4 µA needs the CN to give more than its 1 µA sheet value. A day is 24 h here.</p>`;
  }

  // ------------------------------------------------------------------ hardware block diagram
  function hwDraw() {
    const s = [], bx = (id, x, y, w, h, t, sub, col) => s.push(`<g class="bx" id="tgh-${id}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8"${col ? ` style="stroke:var(${col})"` : ""}/>${col ? `<rect x="${x}" y="${y}" width="5" height="${h}" rx="2" style="fill:var(${col})"/>` : ""}<text x="${x + 12}" y="${y + 19}" font-weight="650">${t}</text>${(sub || "").split("|").map((l, i) => `<text class="s" x="${x + 12}" y="${y + 35 + i * 13}">${l}</text>`).join("")}</g>`);
    const zone = (x, y, w, h, t) => s.push(`<rect class="zone" x="${x}" y="${y}" width="${w}" height="${h}" rx="14"/><text class="zt" x="${x + 14}" y="${y + 22}">${t}</text>`);
    const W = { an: "--s3", pm: "--s2", lg: "--s7", mm: "--s1", bz: "--critical", net: "--muted" };
    const wire = (d, k, tipTxt, lab, lx, ly, dash) => s.push(`<g><path class="wl" d="${d}" data-tip="${escT(tipTxt)}"/><path class="w" d="${d}" style="stroke:var(${W[k]})${dash ? ";stroke-dasharray:5 4" : ""}" pointer-events="none" marker-end="url(#tghar-${k})"/>${lab ? `<text class="lt" x="${lx}" y="${ly}">${lab}</text>` : ""}</g>`);
    s.push(`<defs>${Object.entries(W).map(([k, v]) => `<marker id="tghar-${k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" style="fill:var(${v})"/></marker>`).join("")}</defs>`);
    zone(10, 10, 250, 580, "On the stand · per arm × 2");
    zone(300, 10, 560, 580, "Electronics rack, ≤ 3 m from the stand");
    zone(900, 10, 210, 580, "DAQ and network");
    bx("mm", 30, 50, 210, 62, "Micromegas", "2048 strips for 2 chambers|4 M1 cards per chamber", "--s1");
    bx("wall", 30, 200, 210, 62, "SiPM wall + boards", "20 bars, summed by 4|10 outputs, a LEMO T on each", "--s3");
    bx("pl", 30, 330, 210, 62, "Plastics + PMTs", "4 per arm (or the liquid)|a BNC T on each base", "--s2");
    bx("gm", 30, 470, 210, 50, "γ monitor", "BaF₂ or NaI, 1 PMT", "--s4");
    bx("feu", 330, 50, 230, 62, "DREAM: 4 FEUs + TCM", "on loan from CEA, in the DREAM rack|LV: Delta SM3545-D", "--s1");
    bx("fifo", 330, 200, 160, 50, "3 × 428F FIFO", "adds the 2 ends of a segment");
    bx("nim", 600, 175, 235, 120, "5 × N1081B", "17 sections: ORs, legs, SINGLE, PAIR,|PAIR-W, ÷P, master OR + veto, busy,|clock, fan-out, 12 scalers|in the DREAM rack's NIM bin");
    bx("n93", 600, 330, 235, 46, "N93B dual timer", "hold gate after each trigger");
    bx("dig", 330, 430, 230, 66, "Scintillator digitizer", "40 ch ≥ 500 MS/s: V1742 + 1 desktop|unit, or 5 × 8-ch desktop units", "--s7");
    bx("hv", 600, 470, 235, 62, "HV and bias", "Micromegas drift + strips, PMT HV,|SiPM bias", "--s6");
    bx("sw", 930, 200, 160, 50, "Network switch", "8 × 2.5 GbE + 2 × 10 GbE");
    bx("pc", 930, 330, 160, 62, "DAQ PC", "DREAM + digitizer|run control, one event list");
    bx("pdu", 930, 470, 160, 50, "Switched PDUs", "remote power cycles");
    wire("M240,81 L330,81", "mm", "32 FEU ↔ M1 cables, 2 m (CEA); 8 per chamber per FEU pair", "32 cables", 255, 74);
    wire("M240,221 L330,221", "an", "Copy 2 of each wall output: 20 × LEMO 16 ns into the 428F (top and bottom of a segment into one section)", "20 × 16 ns", 250, 214);
    wire("M240,241 C280,241 280,450 330,450", "an", "Copy 1 of each wall output: 20 × LEMO 16 ns to the digitizer, all 40 wall cables the same length", "20 × 16 ns", 286, 300);
    wire("M490,225 C545,225 545,205 600,205", "an", "10 segment sums (5 per wall) into the wall ORs, LEMO 2 ns", "10", 540, 200);
    wire("M240,351 C420,351 480,240 600,240", "pm", "PMT copy 2: 8 × LEMO 16 ns into the plastic ORs (BNC T on the base, BNC–LEMO adapter)", "8 × 16 ns", 410, 300);
    wire("M240,371 C290,371 290,470 330,470", "pm", "PMT copy 1: 8 × LEMO 16 ns to the digitizer", "8 × 16 ns", 268, 420);
    wire("M240,495 L330,485", "pm", "γ monitor: split at the rack, digitizer + a scaler input", "", 0, 0);
    wire("M600,195 C580,140 580,96 560,96", "lg", "Master trigger → DREAM TCM trigger input (1 LEMO)", "trigger", 565, 140);
    wire("M560,66 C640,66 700,120 700,175", "bz", "DREAM busy (TCM LEMO, to be fitted) → BUSY OR (veto)", "busy", 650, 92, true);
    wire("M600,280 C575,280 585,455 560,455", "lg", "Master copy → digitizer TRG-IN (V1742 TR0/TR1 for the timing reference); trigger word: 4 bits, stretched to 200 ns, into spare channels", "trigger + word", 588, 400);
    wire("M760,295 L760,330", "lg", "Master copy → N93B start; its gate returns into the BUSY OR", "", 0, 0);
    wire("M560,70 C760,10 860,140 930,215", "net", "FEU and TCM data: 10 GbE through the switch (Dylan's own card in the DAQ PC)", "10 GbE", 820, 100);
    wire("M835,225 L930,225", "net", "N1081B control over Ethernet (websocket API: configuration as code, read-back)", "API", 872, 218);
    wire("M445,496 L445,566 L895,566 L895,375 L930,375", "net", "Digitizer read-out: optical link (A4818) or USB per desktop unit", "optical / USB", 700, 560);
    wire("M1010,250 L1010,330", "net", "Ethernet", "", 0, 0);
    wire("M835,500 C880,500 880,500 930,495", "net", "HV over Ethernet; the PDUs cycle the N1081Bs, the DREAM supply and the crates", "", 0, 0);
    $t("tg-hw").innerHTML = s.join("");
    $t("tg-hwleg").innerHTML = [["--s3", "SiPM wall signals (analog)"], ["--s2", "PMT signals (analog)"], ["--s1", "Micromegas strips"], ["--s7", "trigger (NIM logic)"], ["--critical", "busy (dashed)"], ["--muted", "network / data"]]
      .map(([c, l]) => `<span><i style="background:var(${c})"></i>${l}</span>`).join("");
  }

  // ------------------------------------------------------------------ busy timeline
  function busyDraw() {
    const X = t => 150 + t * 1.25, s = [];   // µs → px, 0..760 µs
    const row = (y, lab) => s.push(`<text x="10" y="${y + 14}" font-size="12" fill="var(--ink-2)">${lab}</text><line x1="150" y1="${y + 20}" x2="1100" y2="${y + 20}" stroke="var(--grid)"/>`);
    row(10, "offered triggers"); row(60, "DREAM busy"); row(110, "hold gate (N93B)"); row(160, "accepted → both DAQs");
    for (const t of [0, 120, 250, 330, 520, 610]) {
      const acc = t === 0 || t === 330 || t === 640;
      s.push(`<line x1="${X(t)}" y1="12" x2="${X(t)}" y2="30" stroke="${acc ? "var(--accent)" : "var(--muted)"}" stroke-width="3"/>`);
      if (!acc) s.push(`<text x="${X(t)}" y="46" font-size="10.5" fill="var(--critical-ink)" text-anchor="middle">vetoed</text>`);
    }
    for (const t of [0, 330]) {
      s.push(`<rect x="${X(t)}" y="66" width="${298 * 1.25}" height="16" rx="3" fill="var(--s1)" opacity="0.75"/><text x="${X(t) + 6}" y="78" font-size="11" fill="#fff">298 µs read-out</text>`);
      s.push(`<rect x="${X(t)}" y="116" width="12" height="16" rx="2" fill="var(--critical)"/><text x="${X(t) + 16}" y="128" font-size="10.5" fill="var(--ink-2)">few µs</text>`);
      s.push(`<line x1="${X(t)}" y1="162" x2="${X(t)}" y2="182" stroke="var(--good)" stroke-width="3"/><text x="${X(t) + 6}" y="178" font-size="11" fill="var(--good-ink)">event ${t ? "k+1" : "k"} in DREAM = event ${t ? "k+1" : "k"} in the digitizer</text>`);
    }
    s.push(`<line x1="150" y1="222" x2="1100" y2="222" stroke="var(--axis)"/>`);
    for (let t = 0; t <= 750; t += 100) s.push(`<line x1="${X(t)}" y1="222" x2="${X(t)}" y2="227" stroke="var(--axis)"/><text x="${X(t)}" y="241" font-size="10.5" fill="var(--muted)" text-anchor="middle">${t} µs</text>`);
    $t("tg-busy").innerHTML = s.join("");
  }

  // ------------------------------------------------------------------ clusters of adjacent bars
  function cluDraw() {
    const s = [], x0 = 20, bw = 24, y0 = 120, th = 14;
    s.push(`<text x="${x0}" y="22" font-size="12.5" font-weight="650" fill="var(--ink)">The wall seen along the bars (bar 25 mm wide, 3 mm thick, drawn ×5)</text>`);
    for (let i = 0; i < 20; i++) s.push(`<rect x="${x0 + i * bw}" y="${y0}" width="${bw - 2}" height="${th}" rx="2" fill="color-mix(in srgb, var(--s3) ${Math.floor(i / 4) % 2 ? 30 : 55}%, var(--panel))" stroke="var(--axis)" stroke-width="0.6"/>`);
    for (let g = 0; g < 5; g++) s.push(`<text x="${x0 + g * 4 * bw + 2 * bw}" y="${y0 + th + 16}" font-size="10" fill="var(--muted)" text-anchor="middle">segment ${g + 1}</text>`);
    const hl = (i, col) => s.push(`<rect x="${x0 + i * bw}" y="${y0}" width="${bw - 2}" height="${th}" rx="2" fill="var(${col})" opacity="0.85"/>`);
    // lepton at 30 degrees through bar 3
    hl(3, "--s8"); s.push(`<line x1="${x0 + 3 * bw - 30}" y1="${y0 - 70}" x2="${x0 + 3 * bw + 46}" y2="${y0 + 60}" stroke="var(--s8)" stroke-width="2.4"/><text x="${x0 + 3 * bw - 34}" y="${y0 - 76}" font-size="11" fill="var(--s8)">lepton, 30°: 1 bar, 0.6 MeV</text>`);
    // compton electron in bar 9
    hl(9, "--s4"); s.push(`<line x1="${x0 + 9 * bw + 10}" y1="${y0 - 60}" x2="${x0 + 9 * bw + 11}" y2="${y0 + 5}" stroke="var(--s4)" stroke-width="2" stroke-dasharray="2 4"/><text x="${x0 + 9 * bw - 8}" y="${y0 - 66}" font-size="11" fill="var(--s4)">478 keV γ: 1 bar, ≤ 0.31 MeV</text>`);
    // muon along the wall: many bars
    for (let i = 13; i < 19; i++) hl(i, "--ink-2");
    s.push(`<line x1="${x0 + 12 * bw}" y1="${y0 - 6}" x2="${x0 + 19.5 * bw}" y2="${y0 + th + 6}" stroke="var(--ink)" stroke-width="2"/><text x="${x0 + 13 * bw}" y="${y0 - 40}" font-size="11" fill="var(--ink-2)">muon along the wall: 6 bars</text>`);
    s.push(`<text x="${x0}" y="${y0 + 66}" font-size="11.5" fill="var(--ink-2)">A lepton and a Compton electron both make a cluster of 1 bar.</text>`);
    s.push(`<text x="${x0}" y="${y0 + 84}" font-size="11.5" fill="var(--ink-2)">What separates them is the energy (threshold 0.35–0.40 MeV) and the plastic.</text>`);
    s.push(`<text x="${x0}" y="${y0 + 102}" font-size="11.5" fill="var(--ink-2)">The cluster size rejects only long tracks along the wall (muons, showers).</text>`);
    $t("tg-clu").innerHTML = s.join("");
    $t("tg-clutext").innerHTML = `
      <p style="margin-top:0"><b>Carlo's suggestion (11 Dec):</b> trigger on two clusters of 1–3 adjacent bars in coincidence, with a CAEN V2495 from LNGS.
        This is close to our wall-only PAIR. We therefore asked what the cluster condition adds.</p>
      <p><b>A cluster does not tell a lepton from the main background.</b> A lepton crosses the 3 mm bar at up to ~40°, so it moves sideways by less
        than 3 mm inside it and fires 1 bar (rarely 2). A 478 keV Compton electron travels less than 1 mm and also fires 1 bar. Both are
        "clusters of 1". The cluster size rejects only tracks that run along the wall, such as horizontal muons or showers, and those are rare.</p>
      <p><b>What does separate them</b> is, in order: the energy threshold above the 0.311 MeV Compton edge; the plastic (or liquid) behind the wall for a SINGLE;
        the second arm within 20 ns for a PAIR; and offline, a Micromegas track that points to the bar.</p>
      <p><b>With our walls ganged by 4</b>, the trigger sees 5 segments per wall, so a "cluster of 1–3 bars" becomes 1 or 2 adjacent segments. All 10 outputs
        per wall are recorded in the digitizer, so any cluster cut can be applied offline at no cost.</p>
      <p style="margin-bottom:0"><b>Where an FPGA unit would help:</b> a <i>geometric</i> leg, a wall segment AND the plastic right behind it, instead of any segment AND any plastic.
        This would lower the random legs a little. At ~70 Hz per arm we do not need it. The V2495 stays our fallback if the CERN pool cannot rent the N1081Bs.</p>`;
  }

  function benchDraw() {
    const rows = [["T1", "N1081B SCALER as ÷P (P = 2, 4, 10, 50), output width, reset at run start; PAIR-W in a free section; 1 Hz clock", "the prescaler costs nothing"],
      ["T2", "Solder the LEMO on the TCM busy, measure level, polarity and delays; veto on it + hold gate; 10⁶ pulser triggers: DREAM event ID = digitizer event count", "the 1:1 event list"],
      ["T4", "Trigger word in the digitizer's spare channels over a 1 h cosmic run; SINGLE count before and after ÷P", "the normalisation of the singles"],
      ["—", "Light yield of a wall segment (pe/MeV) from the width of the n_TOF cosmic peak", "the PAIR-W threshold: 94 % of pairs kept at 50 pe/MeV, 79 % at 20"],
      ["—", "Full chain on cosmics, 2 arms, arms vertical: DREAM + digitizer on one event list", "go/no-go by 14 May 2027"]];
    $t("tg-bench").innerHTML = `<thead><tr><th>Test</th><th>What</th><th>Decides</th></tr></thead><tbody>${rows.map(r => `<tr><td class="mono">${r[0]}</td><td class="small">${r[1]}</td><td class="small muted">${r[2]}</td></tr>`).join("")}</tbody>`;
  }

  function tiles() {
    const R = rateCalc({ c: "b1", a: 2, tau: 298, p: 1 });
    $t("tg-tiles").innerHTML = `
      <div class="tile"><div class="k">Trigger outputs</div><div class="v">3 + clock</div><div class="s">PAIR, PAIR-W, SINGLE ÷ P and a 1 Hz clock; the trigger word says which fired</div></div>
      <div class="tile"><div class="k">Offered at 1.10 MeV, 1 µA</div><div class="v">~${Math.round(R.f / 10) * 10} Hz</div><div class="s">all singles kept (P = 1), 4 plastics per arm (estimate)</div></div>
      <div class="tile lead"><div class="k">DREAM live time</div><div class="v">${(100 * R.live).toFixed(0)} %</div><div class="s">298 µs per event; the busy lock keeps one event list</div></div>
      <div class="tile"><div class="k">Hardware</div><div class="v">5 N1081B</div><div class="s">17 sections, rented from the CERN pool; + 3 FIFOs, 1 timer</div></div>`;
  }

  // ------------------------------------------------------------------ wiring
  let built = false;
  function build() {
    readColours(); evList(); cmpCards(); rateSel(); rateDraw(); logicDraw(); hwDraw(); busyDraw(); cluDraw(); benchDraw(); tiles();
    built = true;
  }
  const svg = () => $t("tg-svg");
  let drag = null;
  function bind() {
    $t("tg-evs").addEventListener("click", e => { const b = e.target.closest("[data-ev]"); if (!b) return; stopAuto(); play(EVENTS.find(x => x.id === b.dataset.ev)); });
    $t("tg-replay").addEventListener("click", () => play(cur));
    $t("tg-auto").addEventListener("click", () => { auto = !auto; $t("tg-auto").setAttribute("aria-pressed", auto); $t("tg-auto").textContent = auto ? "❚❚ Stop" : "▶ Play all"; if (auto) play(cur); });
    $t("tg-calo").addEventListener("click", e => { const b = e.target.closest("[data-calo]"); if (!b) return; calo = b.dataset.calo;
      $t("tg-calo").querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); play(cur); });
    $t("tg-rsel").addEventListener("click", e => { const b = e.target.closest("[data-rk]"); if (!b) return; rc[b.dataset.rk] = b.dataset.rk === "c" ? b.dataset.rv : +b.dataset.rv; rateSel(); rateDraw(); });
    $t("tg-logic").addEventListener("click", e => { const g = e.target.closest("[data-nd]"); if (!g) return; const n = NI[g.dataset.nd];
      $t("tg-ninfo").innerHTML = `<b>${n[5]}</b>${n[7] ? ` <span class="mono muted">${n[7]}</span>` : ""}: ${escT(NJOB[n[0]] || "")}`; });
    const sv = svg();
    sv.addEventListener("pointerdown", e => { drag = { x: e.clientX, y: e.clientY, az, el }; sv.setPointerCapture(e.pointerId); });
    sv.addEventListener("pointermove", e => { if (!drag) return; const k = 4 / sv.getBoundingClientRect().width;
      az = drag.az + (e.clientX - drag.x) * k; el = Math.max(-0.1, Math.min(1.2, drag.el + (e.clientY - drag.y) * k)); redraw(); });
    sv.addEventListener("pointerup", () => { drag = null; });
    sv.addEventListener("dblclick", () => { az = AZ0; el = EL0; redraw(); });
    const tb = $t("themebtn"); if (tb) tb.addEventListener("click", () => setTimeout(() => { readColours(); redraw(); }, 0));
    matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { readColours(); redraw(); });
  }
  function stopAuto() { if (auto) { auto = false; $t("tg-auto").setAttribute("aria-pressed", "false"); $t("tg-auto").textContent = "▶ Play all"; } }
  window.TG = {
    show() { if (!built) { build(); bind(); } visible = true; readColours(); play(cur); },
    hide() { visible = false; },
  };
})();
