/* The "3D model" tab of lnl-run-plan.html (site/model3d.js, inlined by build_page.py as a module).
   The parts come from planning/model3d.py (MODEL, inlined). It uses the page's globals: DATA, cfg, tab, ITEM, SEC, STATE,
   SECCOL, per, eur, esc, cssv, dvItemHTML, sums, active.
   Frames: model3d.py lab (mm): x right looking downstream, y up, z along the beam. three.js (m): X = x, Y = y, Z = -z,
   so a camera on +Z looks downstream. Arm frame (r, t, z) -> (X, Y, Z) = (r, t, -z) inside the arm's group, which is
   turned about the beam axis: arm B at 0, arm A at 180 degrees; for the cosmics both arms turn by +90 degrees (B on top),
   together with the n_TOF frame (frame "roll"): the whole frame is turned on its trestles (Dylan, 8 Dec 2026). */
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { CSS2DRenderer, CSS2DObject } from "three/addons/renderers/CSS2DRenderer.js";

const M = MODEL;
const MM = 1 / 1000;
const V = (p) => new THREE.Vector3(p[0] * MM, p[1] * MM, -p[2] * MM);
const GROUP = Object.fromEntries(M.groups.map(g => [g.id, g]));
const DETAILS = M.details || [];          // model3d.py DETAILS: each detector on its own, with its connectors and cables
for (const d of DETAILS) for (const p of d.parts) GROUP[p.id] = p;
const ROUTE = Object.fromEntries(M.routes.map(r => [r.id, r]));
const SRC = { cad: ["CEA CAD of the module", "#174f8a"], geant: ["Geant4 as built", "#2a78d6"], spec: ["item list / liquid plan", "#1baf7a"], data: ["standard size / datasheet", "#7d62d6"], photo: ["scaled from a photo (n_TOF, or the LNL line)", "#0e9fa3"], guess: ["guess: no number yet", "#eb6834"] };
const STCOL = { ok: "#1baf7a", wait: "#eda100", todo: "#9a9890", open: "#e34948", none: "#c9c8c0" };
const STNAME = { ok: "secured", wait: "asked or ordered", todo: "to ask, order or make", open: "to find or decide", none: "no item" };

let inited = false, visible = false;
let renderer, lrend, scene, camera, controls, box, root, lab, rollG, arms = {}, routeG, labels = [];
let det = null, detG = null, beamMarks = [];   // the detector shown on its own (a DETAILS id), its group, the beam axis drawn in the hall
let roll = 0, rollTarget = 0, explode = 0, colorBy = "look", showLabels = true, showRoutes = true;
let costUp = (() => { try { return localStorage.getItem("m3costup") === "1"; } catch (e) { return false; } })();   // "€ and loans": add the optional upgrades
let showPerson = (() => { try { return localStorage.getItem("m3person") !== "0"; } catch (e) { return true; } })();   // the person for scale
const hiddenSec = new Set();
const only = new Set();                  // the systems shown on their own (empty: all); model3d.py SYSTEMS
let faintRest = false;                   // draw the other parts as faint ghosts instead of hiding them
const SYS = Object.fromEntries(M.systems);
const shownG = g => g.frame === "detail" || !only.size || (g.sys || []).some(x => only.has(x));
const shownR = r => !only.size || (r.sys || []).every(x => only.has(x));
const secOn = g => !hiddenSec.has(g.sec);
let sel = null, hover = null;           // {g: group id or route id, arm: "A" | "B" | null, route: bool}
const meshes = [];                       // every pickable mesh: userData {gid, arm, route, base material}
let clear = null;                        // clearance results for both stand positions

// ------------------------------------------------------------------------------------------------ materials
const LOOK = {
  window: { c: "#f1f3f6", o: 0.78, metal: 0.08, rough: 0.3, em: "#d5dae0", ei: 0.75, po: 1 },   // aluminised Mylar, 60 µm on the flange face: a light silver sheen from either side metal: { c: "#a3a9b1", metal: 0.55, rough: 0.45 }, pcb: { c: "#2f7d4f" },
  pcb2: { c: "#1f5e3a" }, gas: { c: "#7fb3ff", o: 0.07 }, foam: { c: "#e8e2c8" }, scint: { c: "#9fd8ff", o: 0.75 },
  housing: { c: "#2d3035", o: 0.16 }, acrylic: { c: "#dff3ff", o: 0.22 }, liquid: { c: "#ffd970", o: 0.55 },
  glass: { c: "#c9a95a", metal: 0.4, rough: 0.3 }, dark: { c: "#26282c", rough: 0.6 }, profile: { c: "#b9bec5", metal: 0.5, rough: 0.5 },
  plastic: { c: "#8f9296" }, copper: { c: "#c07a43", metal: 0.7, rough: 0.35 }, ghostmetal: { c: "#a3a9b1", o: 0.18 },
  floorzone: { c: "#2a78d6", o: 0.07 }, crystal: { c: "#eaf2ff", o: 0.7 }, rackside: { c: "#41464e", metal: 0.3 },
  module: { c: "#6b7078", metal: 0.3 }, panel: { c: "#3a3f46" }, shelf: { c: "#8a8f96" }, bin: { c: "#59606a", metal: 0.3 },
  binover: { c: "#e34948", o: 0.45 }, nim: { c: "#cfd2d6", metal: 0.3 }, nimhv: { c: "#e3c766", metal: 0.2 },
  bottle: { c: "#5d8a68", metal: 0.3, rough: 0.4 }, bottlear: { c: "#9a9ea3", metal: 0.3, rough: 0.4 }, argon: { c: "#1f5a3a", metal: 0.3, rough: 0.4 }, chain: { c: "#7a7a7a" }, panelboard: { c: "#ddd6c4" }, gauge: { c: "#f2f2f2" },
  sensor: { c: "#e87ba4" }, tray: { c: "#9aa0a6", o: 0.55 }, person: { c: "#8f8ca6", o: 0.28, rough: 0.8 },
  cable: { c: "#2b2d31" }, lvpanel: { c: "#c9cbcc", metal: 0.3 }, nimpsu: { c: "#c8322b", metal: 0.2 }, netpanel: { c: "#4b5563" },
  feu: { c: "#e9e2c6" }, blank: { c: "#b9bdc2", metal: 0.4 },
  tape: { c: "#1b1c1f", o: 0.42, rough: 0.9 }, bracket: { c: "#17181a", rough: 0.7 },
  brass: { c: "#c9a43e", metal: 0.7, rough: 0.35 }, steel: { c: "#c3c8ce", metal: 0.75, rough: 0.3 }, redlever: { c: "#d6332b", rough: 0.5 },
  dryer: { c: "#5a7fa8", metal: 0.4, rough: 0.4 }, glass2: { c: "#e6f4ff", o: 0.32 }, oil: { c: "#d9a72b", o: 0.7 }, float: { c: "#2d3035" },
  knob: { c: "#1d1f22", rough: 0.5 }, can: { c: "#2f6fb5", metal: 0.4, rough: 0.4 }, desk: { c: "#d8c7a6", rough: 0.75 },
  screen: { c: "#14161a", rough: 0.4 }, seat: { c: "#33373d", rough: 0.85 }, tower: { c: "#202226", metal: 0.3 }, paper: { c: "#fbfbf6" },
  ghost: { c: "#9a9a96", o: 0.07 },
  alu: { c: "#c4c9cf", metal: 0.6, rough: 0.38 }, bellows: { c: "#5d6168", metal: 0.6, rough: 0.35 }, vatlabel: { c: "#f2b705", rough: 0.5 },
  ghostred: { c: "#e34948", o: 0.28 }, hallwall: { c: "#e6dfcc", o: 0.16, rough: 0.95 }, conduit: { c: "#4b5058", o: 0.28 },
  trench: { c: "#7d8288", o: 0.55, metal: 0.4 }, cabinet: { c: "#b9bdc2", o: 0.25, metal: 0.4 }, kapton: { c: "#d08a2a", o: 0.5 }, print: { c: "#ecebe6", rough: 0.85 }, pfit: { c: "#f4f4f1", rough: 0.5 }, pfit2: { c: "#dcdcd6", o: 0.8, rough: 0.4 },
  gasin: { c: "#1f6fe0", metal: 0.3, rough: 0.4 }, gasex: { c: "#f2c200", metal: 0.3, rough: 0.4 },
  hvcable: { c: "#c8322b", rough: 0.55 }, lemo: { c: "#26282c", rough: 0.5 }, adapter: { c: "#d9b44a", metal: 0.75, rough: 0.3 },
  feucable: { c: "#3b6fd8", rough: 0.6 }, ethcable: { c: "#8a63d2", rough: 0.6 }, lvcable: { c: "#e8590c", rough: 0.6 },
};
// Gas: everything carrying fresh gas is blue, everything carrying exhaust is yellow (lines, panel tubes, pigtails).
const LINE = { feu: "#3b6fd8", cable: "#2b2d31", gas: "#1f6fe0", gasret: "#f2c200", copper: "#c07a43", net: "#8a63d2", hose: "#9ea4ab", fibre: "#f08c00" };
const matCache = new Map();
function material(key, colOverride, sel, glow) {
  const L = LOOK[key] || { c: "#999" }, gl = glow ? Math.round(glow * 10) / 10 : 0, k = key + "|" + (colOverride || "") + "|" + (sel ? 1 : 0) + "|" + gl;
  if (matCache.has(k)) return matCache.get(k);
  const op = L.o == null ? 1 : L.o;
  const m = new THREE.MeshStandardMaterial({ color: colOverride || L.c, metalness: colOverride ? 0.1 : (L.metal || 0.05), roughness: colOverride ? 0.7 : (L.rough || 0.65),
    transparent: op < 1, opacity: colOverride && op >= 0.2 ? Math.max(op, op < 1 ? 0.35 : 1) : op, depthWrite: op >= 1, side: op < 1 ? THREE.DoubleSide : THREE.FrontSide,
    emissive: sel ? new THREE.Color(cssv("--accent") || "#2a78d6") : gl ? new THREE.Color(colOverride) : new THREE.Color(L.em && !colOverride ? L.em : 0),
    emissiveIntensity: sel ? 0.55 : gl ? gl * 0.75 : (L.em && !colOverride ? L.ei || 0.3 : 0) });
  if (L.po) { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -4; }   // a foil on a face: draw it in front
  matCache.set(k, m); return m;
}
const GHOST = new THREE.MeshStandardMaterial({ color: 0x9a9a96, transparent: true, opacity: 0.07, depthWrite: false, roughness: 0.9 });

// ------------------------------------------------------------------------------------------------ front panels
// Front panels, screens, knobs, connectors and printed names drawn on a canvas and put on one face of a box (or around a
// cylinder): detail for no extra geometry. A solid with f = {t: kind, n: text, side: "+x" | "-x"} gets one. Drawn in mm.
const FACE = (() => {
  const R = (c, x, y, w, h, f, st) => { c.fillStyle = f; c.fillRect(x, y, w, h); if (st) { c.strokeStyle = st; c.lineWidth = 0.6; c.strokeRect(x, y, w, h); } };
  const C = (c, x, y, r, f, st) => { c.beginPath(); c.arc(x, y, r, 0, 7); c.fillStyle = f; c.fill(); if (st) { c.strokeStyle = st; c.lineWidth = r / 4; c.stroke(); } };
  const T = (c, s, x, y, sz, col, al = "left", wt = "bold") => { c.font = `${wt} ${sz}px Arial, sans-serif`; c.fillStyle = col; c.textAlign = al; c.textBaseline = "middle"; c.fillText(s, x, y); };
  const lemo = (c, x, y) => { C(c, x, y, 2.6, "#c9ccd0", "#6d7278"); C(c, x, y, 0.9, "#222"); };
  const knob = (c, x, y, r) => { C(c, x, y, r, "#2a2c30", "#55585e"); c.strokeStyle = "#ddd"; c.lineWidth = r / 6; c.beginPath(); c.moveTo(x, y); c.lineTo(x + r * 0.6, y - r * 0.6); c.stroke(); };
  const led = (c, x, y, col) => C(c, x, y, 1.4, col);
  const disp = (c, x, y, w, h, txt, col = "#ff4a3d") => { R(c, x, y, w, h, "#101214", "#000"); T(c, txt, x + w - 2, y + h / 2 + 0.5, h * 0.72, col, "right", "bold"); };
  const rj45 = (c, x, y) => { R(c, x, y, 12, 10, "#1b1d20", "#888"); R(c, x + 3, y + 6, 6, 3, "#5c6066"); };
  const screws = (c, W, H) => { for (const x of [6, W - 6]) for (const y of [H / 2 - 18, H / 2 + 18]) if (y > 3 && y < H - 3) C(c, x, y, 1.6, "#9da3aa", "#666"); };
  const D = {
    lv(c, W, H, f) { R(c, 0, 0, W, H, "#cfd1d2"); screws(c, W, H); R(c, 18, 26, 14, 22, "#222"); T(c, "I/O", 25, 56, 6, "#333", "center");
      T(c, "DELTA ELEKTRONIKA", 44, 14, 7, "#1f3d7a"); T(c, f.n || "SM 35-45", 44, 26, 11, "#222");
      disp(c, 150, 24, 80, 30, "5.40"); disp(c, 255, 24, 80, 30, "31.2"); T(c, "V", 190, 62, 7, "#333", "center"); T(c, "A", 295, 62, 7, "#333", "center");
      knob(c, 370, 40, 12); knob(c, 420, 40, 12); T(c, "VOLTAGE", 370, 62, 5, "#333", "center"); T(c, "CURRENT", 420, 62, 5, "#333", "center"); led(c, 455, 30, "#3c3"); },
    nimpsu(c, W, H, f) { R(c, 0, 0, W, H, "#c8322b"); screws(c, W, H);
      for (const x0 of [40, W - 40]) for (let r = 4; r < 30; r += 5) { c.strokeStyle = "#7d1a15"; c.lineWidth = 1.2; c.beginPath(); c.arc(x0, H / 2, r, 0, 7); c.stroke(); }
      T(c, f.n || "NIM BIN POWER SUPPLY", W / 2, H / 2 - 10, 11, "#fff", "center"); T(c, "+6 V  −6 V  +12 V  −12 V  +24 V  −24 V", W / 2, H / 2 + 10, 7, "#ffe1dd", "center", "normal");
      for (let i = 0; i < 6; i++) led(c, W / 2 - 75 + i * 30, H / 2 + 24, "#5f5"); },
    net(c, W, H, f) { R(c, 0, 0, W, H, "#3f4651"); screws(c, W, H); T(c, f.n || "DREAM NETWORK", 18, H / 2, 8, "#e8edf3");
      for (let i = 0; i < 8; i++) { rj45(c, 190 + i * 16, H / 2 - 5); led(c, 196 + i * 16, H / 2 - 9, "#3c3"); }
      for (let i = 0; i < 2; i++) R(c, 340 + i * 22, H / 2 - 5, 18, 10, "#9aa0a8", "#555"); },
    feu(c, W, H, f) { R(c, 0, 0, W, H, "#e9e2c6", "#9b947c"); T(c, "FEU", W / 2, 12, 7, "#333", "center"); T(c, f.n || "", W / 2, 21, 6, "#555", "center", "normal");
      for (let i = 0; i < 4; i++) led(c, W / 2 - 6 + i * 4, 30, i ? "#3c3" : "#fc3");
      for (let i = 0; i < 16; i++) { const x = W / 2 - 11.5 + (i % 2) * 12; R(c, x, 40 + (i >> 1) * 28, 11, 22, "#1d1f22", "#000"); R(c, x + 2, 42 + (i >> 1) * 28, 7, 18, "#3a3d42"); }   // 16 connectors, 2 columns of 8
      R(c, W / 2 - 6, H - 22, 12, 8, "#9aa0a8", "#555"); R(c, 2, H - 10, W - 4, 8, "#b23a2e"); },
    ups(c, W, H, f) { R(c, 0, 0, W, H, "#202226"); screws(c, W, H); T(c, f.n || "UPS", 22, H / 2, 12, "#eee");
      R(c, 200, H / 2 - 14, 70, 28, "#3a7bd5", "#000"); T(c, "230 V  41 %", 235, H / 2, 8, "#fff", "center"); for (let i = 0; i < 3; i++) C(c, 300 + i * 18, H / 2, 5, "#3b3e44", "#888"); },
    pdu(c, W, H, f) { R(c, 0, 0, W, H, "#1f2124"); screws(c, W, H); T(c, f.n || "PDU", 20, H / 2, 10, "#eee");
      for (let i = 0; i < 8; i++) { R(c, 90 + i * 44, H / 2 - 15, 30, 30, "#0e0f11", "#666"); C(c, 99 + i * 44, H / 2, 2.4, "#555"); C(c, 111 + i * 44, H / 2, 2.4, "#555"); led(c, 105 + i * 44, H / 2 - 20, "#3c3"); } },
    vme(c, W, H, f) { R(c, 0, 0, W, H, "#2c3036"); R(c, 0, 0, W, 22, "#3b4048"); T(c, f.n || "CAEN VME8004B", 14, 11, 9, "#eee");
      for (let i = 0; i < 21; i++) R(c, 12 + i * 21.5, 26, 20.5, H - 58, "#3a3f46", "#23262a");
      R(c, 12, 26, 20.5, H - 58, "#2b5fa8", "#123"); T(c, "V1742", 22, 36, 5, "#fff", "center");
      for (let i = 0; i < 32; i++) C(c, 17 + (i % 2) * 10, 48 + Math.floor(i / 2) * 11, 2.2, "#d8b65a");
      R(c, 0, H - 30, W, 30, "#1c1f23"); for (let i = 0; i < 6; i++) C(c, 60 + i * 72, H - 15, 11, "#2b2e33", "#555"); },
    pc(c, W, H, f) { R(c, 0, 0, W, H, "#1d1f22"); screws(c, W, H); T(c, f.n || "DAQ PC", 24, 22, 12, "#eee");
      for (let i = 0; i < 4; i++) R(c, 220 + i * 60, 30, 54, 110, "#2b2e33", "#555"); C(c, 60, 120, 9, "#2b2e33", "#3c3"); R(c, 120, 110, 40, 8, "#111", "#555"); },
    switch(c, W, H, f) { R(c, 0, 0, W, H, "#26292e"); screws(c, W, H); T(c, f.n || "SWITCH", 18, H / 2, 8, "#eee");
      for (let i = 0; i < 24; i++) { const x = 110 + (i >> 1) * 16, y = i % 2 ? H / 2 + 1 : H / 2 - 13; rj45(c, x, y); } for (let i = 0; i < 4; i++) R(c, 320 + i * 22, H / 2 - 6, 18, 12, "#9aa0a8", "#555"); },
    shelf(c, W, H, f) { R(c, 0, 0, W, H, "#8a8f96"); const parts = (f.n || "").split("|"), w = W / parts.length;
      parts.forEach((p, i) => { R(c, i * w + 8, 14, w - 16, H - 22, "#e8e9eb", "#555"); T(c, p, i * w + w / 2, H / 2 - 4, 9, "#222", "center"); knob(c, i * w + w / 2 - 20, H / 2 + 22, 6); disp(c, i * w + w / 2, H / 2 + 15, 34, 14, "0.00", "#4f4"); }); },
    n1081b(c, W, H, f) { R(c, 0, 0, W, H, "#2b2f35", "#111"); T(c, "N1081B", W / 2, 9, 7, "#fff", "center"); R(c, 6, 16, W - 12, 26, "#1e4f8a", "#000"); T(c, "4 × logic", W / 2, 29, 5, "#cfe3ff", "center", "normal");
      for (let s = 0; s < 4; s++) { R(c, 4, 48 + s * 42, W - 8, 38, "#353a41", ["#d33", "#3a3", "#36c", "#ca3"][s]); for (let i = 0; i < 8; i++) lemo(c, 12 + (i % 4) * 13.5, 58 + s * 42 + Math.floor(i / 4) * 16); }
      R(c, W / 2 - 8, H - 12, 16, 7, "#9aa0a8", "#555"); },
    n93b(c, W, H, f) { R(c, 0, 0, W, H, "#cfd2d6", "#888"); T(c, "N93B", W / 2, 9, 6, "#222", "center"); for (let s = 0; s < 2; s++) { const y = 22 + s * 100; knob(c, W / 2, y + 8, 6); knob(c, W / 2, y + 26, 4); for (let i = 0; i < 4; i++) lemo(c, W / 2, y + 44 + i * 12); led(c, W / 2, y + 92, "#fc3"); } },
    "428f"(c, W, H, f) { R(c, 0, 0, W, H, "#cfd2d6", "#888"); T(c, "428F", W / 2, 9, 6, "#222", "center"); for (let s = 0; s < 4; s++) { R(c, 3, 18 + s * 50, W - 6, 46, "#c2c6cb", "#999"); for (let i = 0; i < 6; i++) lemo(c, W / 2 + (i % 2 ? 6 : -6), 26 + s * 50 + Math.floor(i / 2) * 14); } },
    n1470(c, W, H, f) { R(c, 0, 0, W, H, "#e3c766", "#8a7530"); T(c, "N1470", W / 2, 9, 7, "#222", "center"); disp(c, 6, 16, W - 12, 22, "1500 V", "#7f7"); knob(c, W / 2, 54, 7);
      for (let i = 0; i < 4; i++) { C(c, W / 2, 80 + i * 32, 7, "#d6d6d6", "#c33"); C(c, W / 2, 80 + i * 32, 2.4, "#333"); led(c, W / 2 + 14, 80 + i * 32, "#3c3"); } T(c, "SHV", W / 2, H - 10, 5, "#222", "center"); },
    gaspanel(c, W, H, f) { R(c, 0, 0, W, H, "#e4e1d8", "#998"); c.strokeStyle = "#c9c5b8"; c.lineWidth = 1; for (let x = 50; x < W; x += 50) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); }
      for (const [x, y] of [[12, 12], [W - 12, 12], [12, H - 12], [W - 12, H - 12]]) C(c, x, y, 5, "#aaa", "#666");
      T(c, f.n || "GAS PANEL", W / 2 + 150, H - 18, 19, "#333", "center");   // panel coordinates: x = u + W/2, y = v1 - v
      const band = (v0, v1, col) => { c.fillStyle = col; c.fillRect(4, (f.v1 - v1), W - 8, v1 - v0); };
      band(1450, 1845, "rgba(46,125,79,0.07)"); band(1100, 1440, "rgba(42,120,214,0.07)"); band(860, 1095, "rgba(168,122,42,0.08)");
      T(c, "SUPPLY", 10, f.v1 - 1838, 12, "#2e7d4f", "left"); T(c, "TO THE CHAMBERS", 10, f.v1 - 1435, 12, "#2a78d6", "left"); T(c, "EXHAUST", 10, f.v1 - 1090, 12, "#a87a2a", "left");
      for (const [u, v, s, al] of (f.lab || [])) T(c, s, u + W / 2, f.v1 - v, 15, "#222", al || "center"); },
    gauge(c, W, H, f) { C(c, W / 2, H / 2, W / 2, "#f6f6f2", "#444"); T(c, f.n || "bar", W / 2, H * 0.7, W * 0.16, "#333", "center", "normal");
      c.strokeStyle = "#c22"; c.lineWidth = W * 0.05; c.beginPath(); c.moveTo(W / 2, H / 2); c.lineTo(W * 0.25, H * 0.3); c.stroke(); C(c, W / 2, H / 2, W * 0.06, "#222"); },
    mfc(c, W, H, f) { R(c, 0, 0, W, H, "#e8eaed", "#888"); R(c, 0, 0, W, 22, "#d0202c"); T(c, "red-y", 8, 11, 12, "#fff"); T(c, "0–200 mL/min", W - 6, 11, 8, "#fff", "right", "normal");
      disp(c, 12, 34, W - 24, 30, "48.0", "#2f2"); T(c, "mL/min", W / 2, 76, 9, "#333", "center", "normal"); led(c, 18, 96, "#3c3"); T(c, "Ar/CO₂/iC₄H₁₀", W / 2 + 8, 96, 8, "#333", "center", "normal"); },
    psu24(c, W, H, f) { R(c, 0, 0, W, H, "#9ea3a9", "#555"); T(c, "24 V DC", W / 2, 14, 10, "#111", "center"); led(c, W / 2, 30, "#3c3"); for (let i = 0; i < 4; i++) R(c, 10 + i * 26, H - 18, 18, 12, "#2a2d31"); },
    o2(c, W, H, f) { R(c, 0, 0, W, H, "#f0e1ea", "#888"); T(c, "O₂", W / 2, 16, 14, "#222", "center"); disp(c, 10, 28, W - 20, 24, "12 ppm", "#f84"); T(c, "trace oxygen", W / 2, 66, 8, "#333", "center", "normal"); },
    screen(c, W, H, f) { R(c, 0, 0, W, H, "#16181c"); R(c, 10, 10, W - 20, H - 20, "#0f1d2c"); R(c, 10, 10, W - 20, 18, "#25364a"); T(c, f.n === "trig" ? "Trigger · N1081B scalers · digitizer" : "DREAM run control · online", 18, 19, 10, "#cfe3ff");
      if (f.n === "trig") { for (let i = 0; i < 16; i++) { const h = 30 + 90 * Math.abs(Math.sin(i * 1.7)); R(c, 30 + i * 30, H - 30 - h, 20, h, i % 4 ? "#3b82f6" : "#f59f00"); }
        c.strokeStyle = "#6ee7b7"; c.lineWidth = 2; c.beginPath(); for (let x = 0; x < 230; x++) { const y = 80 - 40 * Math.exp(-((x - 90) ** 2) / 200) + 3 * Math.sin(x); x ? c.lineTo(300 + x, y) : c.moveTo(300 + x, y); } c.stroke(); }
      else { for (let r = 0; r < 2; r++) for (let q = 0; q < 2; q++) { const x0 = 22 + q * 255, y0 = 38 + r * 140; R(c, x0, y0, 240, 130, "#0a1420", "#2d4a66");
          c.strokeStyle = ["#60a5fa", "#f472b6", "#34d399", "#fbbf24"][r * 2 + q]; c.lineWidth = 2; c.beginPath();
          for (let x = 0; x < 230; x += 3) { const y = y0 + 120 - 100 * Math.exp(-((x - 60 - 50 * q - 30 * r) ** 2) / (300 + 400 * r)); x ? c.lineTo(x0 + 5 + x, y) : c.moveTo(x0 + 5 + x, y); } c.stroke(); } } },
    kbd(c, W, H, f) { R(c, 0, 0, W, H, "#26282c"); for (let r = 0; r < 5; r++) for (let k = 0; k < 15; k++) R(c, 10 + k * 25 + (r % 2) * 6, 10 + r * 24, 21, 20, "#3a3d42", "#18191c"); },
    tower(c, W, H, f) { R(c, 0, 0, W, H, "#202226"); R(c, 20, 20, W - 40, 80, "#2b2e33", "#555"); R(c, 20, 110, W - 40, 26, "#2b2e33", "#555"); C(c, W / 2, H - 60, 12, "#2b2e33", "#3c3");
      for (let i = 0; i < 18; i++) R(c, 30, 160 + i * 12, W - 60, 5, "#15161a"); T(c, "MX17 DAQ", W / 2, H - 25, 14, "#ddd", "center"); },
    socket(c, W, H, f) { R(c, 0, 0, W, H, "#e9e9e4", "#888"); rj45(c, W / 2 - 6, H / 2 - 14); rj45(c, W / 2 - 6, H / 2 + 4); T(c, "LNL", W / 2, 10, 9, "#2a78d6", "center"); },
    bottle(c, W, H, f) { R(c, 0, 0, W, H, "#5d8a68"); R(c, 0, 0, W, 90, "#d8d8d8"); for (const x0 of [0, W / 2]) { R(c, x0 + 30, 300, W / 2 - 60, 260, "#f2f0e8", "#999");
      T(c, "Ar / CO₂ / iC₄H₁₀", x0 + W / 4, 360, 30, "#222", "center"); T(c, "93 / 5 / 2", x0 + W / 4, 420, 36, "#222", "center"); T(c, "50 L · 107.5 bar", x0 + W / 4, 490, 22, "#444", "center", "normal"); } },
  };
  const cache = new Map();
  return function tex(f, Wmm, Hmm) {
    const key = JSON.stringify(f) + "|" + Wmm + "|" + Hmm; if (cache.has(key)) return cache.get(key);
    const k = Math.min(4, (f.t === "gaspanel" ? 2048 : 1024) / Math.max(Wmm, Hmm)), cv = document.createElement("canvas");
    cv.width = Math.max(4, Math.round(Wmm * k)); cv.height = Math.max(4, Math.round(Hmm * k));
    const c = cv.getContext("2d"); c.scale(k, k);
    (D[f.t] || ((c, W, H, f) => { R(c, 0, 0, W, H, "#9aa0a6", "#555"); T(c, f.n || f.t, W / 2, H / 2, Math.min(12, H / 3), "#111", "center"); }))(c, Wmm, Hmm, f);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    cache.set(key, t); return t;
  };
})();
const faceMats = new Map();
// Box faces in three.js order: +X, -X, +Y, -Y, +Z, -Z. A face with no side goes on -x (rack fronts; the default before 8ef1b6d). Lab +z is three -Z. Each texture is drawn as seen from outside the
// face, upright (for +y: the far side, lab +z, at the top). A cylinder's dial (gauge) goes on the cap that faces +x (ax 0).
const SIDE = { "+x": [0, 2, 1], "-x": [1, 2, 1], "+y": [2, 0, 2], "-z": [4, 0, 1], "+z": [5, 0, 1] };
function faceMaterial(s, sel) {   // the material array of a solid with a face: the face drawn, the rest plain
  const key = JSON.stringify(s.f) + "|" + (s.s || [s.r, s.L]).join(",") + "|" + (sel ? 1 : 0);
  if (faceMats.has(key)) return faceMats.get(key);
  const base = material(s.m, null, sel), em = sel ? new THREE.Color(cssv("--accent") || "#2a78d6") : new THREE.Color(0);
  const dial = s.k === "cyl" && s.f.t === "gauge", sd = SIDE[s.f.side] || SIDE["-x"];   // no side: the front of a rack unit, which faces the stand (-x)
  const fm = new THREE.MeshStandardMaterial({ map: s.k === "cyl" ? (dial ? FACE(s.f, 2 * s.r, 2 * s.r) : FACE(s.f, 2 * Math.PI * s.r, s.L)) : FACE(s.f, s.s[sd[1]], s.s[sd[2]]),
    metalness: s.k === "cyl" && !dial ? 0.3 : 0.15, roughness: s.k === "cyl" ? 0.45 : 0.6, emissive: em, emissiveIntensity: sel ? 0.4 : 0 });
  let arr;
  if (dial) arr = [base, base, fm];
  else if (s.k === "cyl") arr = [fm, base, base];
  else { arr = Array(6).fill(base); arr[sd[0]] = fm; }
  faceMats.set(key, arr); return arr;
}
const matOf = (s, mkey, col, sel, glow) => s && s.f && !col ? faceMaterial(s, sel) : material(mkey, col, sel, glow);

// ------------------------------------------------------------------------------------------------ geometry
const SWAP = new THREE.Matrix4().set(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1); // (sx, sy, ez) -> (ez, sx, sy)
function geomOf(s) {
  let g;
  if (s.k === "box") g = new THREE.BoxGeometry(s.s[0] * MM, s.s[1] * MM, s.s[2] * MM);
  else if (s.k === "cyl") {
    g = new THREE.CylinderGeometry(s.r * MM, s.r * MM, s.L * MM, 28);
    if (s.ax === 0) g.rotateZ(Math.PI / 2); else if (s.ax === 2) g.rotateX(Math.PI / 2);
  } else if (s.k === "tube") {
    const sh = new THREE.Shape(); sh.absarc(0, 0, s.ro * MM, 0, Math.PI * 2, false);
    const hole = new THREE.Path(); hole.absarc(0, 0, s.ri * MM, 0, Math.PI * 2, true); sh.holes.push(hole);
    g = new THREE.ExtrudeGeometry(sh, { depth: s.L * MM, bevelEnabled: false, curveSegments: 48 }); g.translate(0, 0, -s.L * MM / 2);
    if (s.ax === 0) g.rotateY(Math.PI / 2); else if (s.ax === 1) g.rotateX(Math.PI / 2);
  } else if (s.k === "frame") {
    const [ot, oz] = s.o.map(v => v * MM / 2), [at, az] = s.a.map(v => v * MM / 2);
    const sh = new THREE.Shape([new THREE.Vector2(-ot, -oz), new THREE.Vector2(ot, -oz), new THREE.Vector2(ot, oz), new THREE.Vector2(-ot, oz)]);
    sh.holes.push(new THREE.Path([new THREE.Vector2(-at, -az), new THREE.Vector2(-at, az), new THREE.Vector2(at, az), new THREE.Vector2(at, -az)]));
    g = new THREE.ExtrudeGeometry(sh, { depth: s.th * MM, bevelEnabled: false }); g.translate(0, 0, -s.th * MM / 2); g.applyMatrix4(SWAP);
  } else if (s.k === "hemi") {
    g = new THREE.SphereGeometry(s.r * MM, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2); g.rotateX(-Math.PI / 2);
  } else if (s.k === "wire") {   // a cable through points (detail views), drawn as a tube
    const curve = new THREE.CatmullRomCurve3(s.pts.map(V), false, "centripetal", 0.5);
    g = new THREE.TubeGeometry(curve, Math.max(24, s.pts.length * 16), s.r * MM, 8); g.userData.abs = true;
  } else if (s.k === "wedge") {
    g = new THREE.BoxGeometry(1, 1, 1); const P = g.attributes.position;
    const c0 = s.c0, c1 = s.c1;
    for (let i = 0; i < P.count; i++) {
      const x = P.getX(i), y = P.getY(i), z = P.getZ(i), far = y > 0, c = far ? c1 : c0, w = far ? s.w1 : s.w0;
      P.setXYZ(i, (c[0] + x * s.th) * MM, c[1] * MM, -(c[2] + z * w) * MM);
    }
    g.computeVertexNormals(); g.userData.abs = true;
  }
  return g;
}
function personGroup(s) {
  const g = new THREE.Group(), m = material("person"), h = s.h * MM, k = h / 1.75;
  const add = (geo, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x * k, y * k, z * k); o.castShadow = false; o.renderOrder = 3; g.add(o); return o; };
  add(new THREE.CapsuleGeometry(0.06 * k, 0.72 * k, 4, 12), -0.1, 0.45, 0); add(new THREE.CapsuleGeometry(0.06 * k, 0.72 * k, 4, 12), 0.1, 0.45, 0);
  add(new THREE.CapsuleGeometry(0.17 * k, 0.42 * k, 4, 16), 0, 1.18, 0);
  add(new THREE.SphereGeometry(0.11 * k, 20, 14), 0, 1.64, 0);
  const a1 = add(new THREE.CapsuleGeometry(0.045 * k, 0.6 * k, 4, 10), -0.25, 1.1, 0), a2 = add(new THREE.CapsuleGeometry(0.045 * k, 0.6 * k, 4, 10), 0.25, 1.1, 0);
  a1.rotation.z = -0.12; a2.rotation.z = 0.12;
  g.position.copy(V(s.c)); return g;
}

// ------------------------------------------------------------------------------------------------ build
const inCfg = g => !g.only || g.only.includes(cfg);
const itemsOf = (g, arm) => { const it = g.items; return Array.isArray(it) ? it : arm ? (it[arm] || []) : [...new Set(Object.values(it).flat())]; };
function addSolids(g, parent, arm) {
  const holder = new THREE.Group(); holder.userData = { gid: g.id, arm, layer: g.layer || 0 };
  for (const s of g.solids) {
    if (s.k === "person") { const p = personGroup(s); p.traverse(o => { if (o.isMesh) { o.userData = { gid: g.id, arm, mkey: "person" }; meshes.push(o); } }); holder.add(p); continue; }
    const geo = geomOf(s), mesh = new THREE.Mesh(geo, matOf(s, s.m, null, false));
    if (!geo.userData.abs) mesh.position.copy(V(s.c));
    // optional rotation (degrees about the lab axes); three.js Z = -lab z, so the x and y angles change sign
    if (s.rot) mesh.rotation.set(-s.rot[0] * Math.PI / 180, -s.rot[1] * Math.PI / 180, s.rot[2] * Math.PI / 180);
    mesh.userData = { gid: g.id, arm, mkey: s.m, solid: s };
    const op = (LOOK[s.m] || {}).o; mesh.castShadow = op == null || op > 0.5; mesh.receiveShadow = s.m !== "window";
    if (op != null && op < 0.3) mesh.renderOrder = 2;
    holder.add(mesh); meshes.push(mesh);
  }
  parent.add(holder); return holder;
}
// The CEA CAD of the Micromegas module (planning/mx17_cad_mesh.py -> lnl/mx17_module.bin next to the page): drawn in place of
// the box model of the groups with cad (the chamber and its M1 cards) once it has loaded. The boxes stay, hidden, for the
// clearance check; the faint drift-gas volume stays visible. If the file does not load, the boxes are drawn.
let cadGeo = null, cadTried = false;
function loadCad() {
  if (!M.cad || cadTried) return;
  cadTried = true;
  fetch("lnl/" + M.cad.file).then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.arrayBuffer(); }).then(buf => {
    const q = M.cad.q, r0 = M.mm_r0, f = M.mm_flip ? -1 : 1;   // f: each chamber turned by 180° in its plane (model3d.py MM_FLIP)
    cadGeo = M.cad.buckets.map(b => {
      const vi = new Int16Array(buf, b.voff, b.nv * 3), pos = new Float32Array(b.nv * 3);
      for (let i = 0; i < b.nv; i++) {       // (dr, t, z) mm -> the arm group's (X, Y, Z) = (r, t, -z) in m
        pos[3 * i] = (r0 + vi[3 * i] * q) * MM; pos[3 * i + 1] = f * vi[3 * i + 1] * q * MM; pos[3 * i + 2] = -f * vi[3 * i + 2] * q * MM;
      }
      const idx = b.it === "u16" ? new Uint16Array(buf, b.ioff, b.ni) : new Uint32Array(buf, b.ioff, b.ni);
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setIndex(new THREE.BufferAttribute(idx.slice(), 1));
      geo.computeVertexNormals(); geo.computeBoundingSphere();
      return { g: b.g, m: b.m, geo };
    });
    attachCad(); recolor(); renderPanel();
  }).catch(e => console.warn("3D model: the Micromegas CAD did not load, so the box model is drawn.", e));
}
function attachCad() {
  if (!cadGeo) return;
  for (const a of ["A", "B"]) for (const h of arms[a].children) {
    const g = h.userData && GROUP[h.userData.gid]; if (!g || !g.cad || h.userData.cadOn) continue;
    for (const o of h.children) if (o.isMesh && o.userData.mkey !== "gas") o.visible = false;
    for (const c of cadGeo) if (c.g === g.id) {
      const mesh = new THREE.Mesh(c.geo, material(c.m)), op = (LOOK[c.m] || {}).o;
      mesh.userData = { gid: g.id, arm: a, mkey: c.m, cad: true };
      mesh.castShadow = op == null || op > 0.5; mesh.receiveShadow = c.m !== "window"; if (op != null && op < 0.3) mesh.renderOrder = 2;
      h.add(mesh); meshes.push(mesh);
    }
    h.userData.cadOn = true;
  }
  if (detG) for (const h of detG.children) {
    const g = h.userData && GROUP[h.userData.gid]; if (!g || !g.cadOf || h.userData.cadOn) continue;
    for (const o of h.children) if (o.isMesh && o.userData.mkey !== "gas") o.visible = false;
    for (const c of cadGeo) if (c.g === g.cadOf) {
      const mesh = new THREE.Mesh(c.geo, material(c.m)); mesh.userData = { gid: g.id, arm: null, mkey: c.m, cad: true };
      mesh.castShadow = c.m !== "window"; mesh.receiveShadow = c.m !== "window"; h.add(mesh); meshes.push(mesh);
    }
    h.userData.cadOn = true;
  }
}
function label(text, cls) { const d = document.createElement("div"); d.className = "lbl3" + (cls ? " " + cls : ""); d.textContent = text; const o = new CSS2DObject(d); labels.push(o); return o; }

function build() {
  if (root) { scene.remove(root); dropLabels(root); }
  meshes.length = 0; labels = [];
  root = new THREE.Group(); scene.add(root);
  lab = new THREE.Group(); rollG = new THREE.Group(); root.add(lab, rollG);
  arms = { B: new THREE.Group(), A: new THREE.Group() }; arms.A.rotation.z = Math.PI;
  rollG.add(arms.A, arms.B);
  for (const g of M.groups) {
    if (!inCfg(g)) continue;
    if (g.frame === "lab") { const h = addSolids(g, lab, null); if (g.label) { const L = label(g.label); L.userData.gid = g.id; L.position.copy(g.lpos ? V(g.lpos) : labelPos(h)); lab.add(L); } }
    else if (g.frame === "roll") { const h = addSolids(g, rollG, null); if (g.label) { const L = label(g.label); L.userData.gid = g.id; L.position.copy(g.lpos ? V(g.lpos) : labelPos(h)); rollG.add(L); } }
    else for (const a of ["A", "B"]) addSolids(g, arms[a], a);
  }
  for (const a of ["A", "B"]) { const L = label("Arm " + a, "arm"); L.position.set(0.62, 0, 0); arms[a].add(L); }
  routeG = new THREE.Group(); root.add(routeG);
  buildDetails();
  attachCad(); countShares(); applyRoll(); buildRoutes(); recolor(); computeClear(); renderPanel(); setLabelVis();
}
// The detail views: every DETAILS entry of this set-up is built once, hidden; applyDet shows the one chosen and hides the hall.
function buildDetails() {
  if (detG) { scene.remove(detG); dropLabels(detG); }
  detG = new THREE.Group(); scene.add(detG);
  for (const d of DETAILS) {
    if (!inCfg(d)) continue;
    for (const p of d.parts) { const h = addSolids(p, detG, null); h.userData.det = d.id; }
    for (const l of d.labels) { const L = label(l.t, "det"); L.userData.det = d.id; L.position.copy(V(l.p)); detG.add(L); }
  }
  if (det && !DETAILS.some(d => d.id === det && inCfg(d))) det = null;
  applyDet();
}
function applyDet() {
  if (root) root.visible = !det;
  beamMarks.forEach(o => { o.visible = !det; });
  if (detG) for (const h of detG.children) if (!h.isCSS2DObject) h.visible = h.userData.det === det;
}
const detOf = id => DETAILS.find(d => d.id === id);
const pool = () => det ? detG.children.filter(h => !h.isCSS2DObject && h.userData.det === det) : [...lab.children, ...rollG.children, ...arms.A.children, ...arms.B.children];
function labelPos(h) { const b = new THREE.Box3().setFromObject(h), c = b.getCenter(new THREE.Vector3()); c.y = b.max.y + 0.08; return c; }
function dropLabels(o) { o.traverse(x => { if (x.isCSS2DObject && x.element.parentNode) x.element.parentNode.removeChild(x.element); }); }

// anchors: the world position of a named point of a group (arm anchors follow the roll and the explode offset)
function anchorPos(spec) {
  const [fr, a, b, c] = spec;
  if (fr === "lab") {
    if (a == null) return V(b);
    const g = GROUP[a];
    if (b && g.anchors[b]) return V(g.anchors[b]);
    const h = lab.children.find(x => x.userData.gid === a); if (!h) return null;
    const bb = new THREE.Box3().setFromObject(h), p = bb.getCenter(new THREE.Vector3()); p.x = bb.min.x; return p;
  }
  // ["arm", arm, gid, anchor]
  const g = GROUP[b] || GROUP[b + "_" + cfg] || M.groups.find(x => x.id.startsWith(b + "_") && inCfg(x));
  if (!g || !g.anchors[c]) return null;
  const p = g.anchors[c], v = new THREE.Vector3((p[0] + explodeOff(g.layer)) * MM, p[1] * MM, -p[2] * MM);
  arms[a].updateWorldMatrix(true, false); return v.applyMatrix4(arms[a].matrixWorld);
}
function buildRoutes() {
  while (routeG.children.length) { const c = routeG.children.pop(); c.geometry.dispose(); }
  if (!showRoutes) return;
  for (const r of M.routes) {
    if (hiddenSec.has(r.sec) || (r.only && !r.only.includes(cfg))) continue;
    const ghost = !shownR(r); if (ghost && !faintRest) continue;
    const a = anchorPos(r.a), b = anchorPos(r.b); if (!a || !b) continue;
    const pts = [a, ...r.via.map(V), b];
    const curve = new THREE.CatmullRomCurve3(pts, false, "centripetal", 0.5);
    const isSel = sel && sel.route && sel.g === r.id;
    const m = ghost ? GHOST : colorBy === "look" ? new THREE.MeshStandardMaterial({ color: LINE[r.m] || "#333", roughness: 0.6, emissive: isSel ? new THREE.Color(cssv("--accent")) : 0, emissiveIntensity: isSel ? 0.6 : 0 })
      : material("cable", colorFor(r, null), isSel, glowFor(r, null));
    const mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 80, r.rad * MM, 8), m);
    mesh.userData = { gid: r.id, route: true, ghost }; mesh.castShadow = !ghost; routeG.add(mesh);
    for (const f of r.fan || []) {        // single cables that leave the bundle at its ends (the FEU cables: plugs at the FEUs, M1 outputs at the chamber)
      const fp = f.map(anchorPos); if (fp.some(q => !q)) continue;
      const fm = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(fp, false, "centripetal", 0.5), 24, (r.fan_rad || 2) * MM, 6), m);
      fm.userData = { gid: r.id, route: true, ghost }; routeG.add(fm);
    }
  }
}
const explodeOff = layer => explode * (layer || 0) * 260;
function applyRoll() {
  rollG.rotation.z = roll;
  for (const a of ["A", "B"]) for (const h of arms[a].children) if (h.userData && h.userData.gid) h.position.x = explodeOff(h.userData.layer) * MM;
}

// ------------------------------------------------------------------------------------------------ colours
function statusOf(ids) {
  const its = ids.map(i => ITEM[i]).filter(it => it && per(it));
  if (!its.length) return "none";
  const order = ["open", "todo", "wait", "ok"];
  return its.map(it => (STATE[it.state] || ["todo"])[0]).sort((x, y) => order.indexOf(x) - order.indexOf(y))[0];
}
function colorFor(g, arm) {
  if (g.id === "person") return null;     // the person keeps its see-through look in every colouring
  if (colorBy === "sec") return cssv(SECCOL[g.sec] || "--muted") || "#888";
  if (colorBy === "status") return STCOL[statusOf(itemsOf(g, arm))];
  if (colorBy === "src") return SRC[g.src || "guess"][1];
  if (colorBy === "cost") return heat(stakeOf(itemsOf(g, arm))).c;
  return null;
}
const glowFor = (g, arm) => colorBy === "cost" && g.id !== "person" ? heat(stakeOf(itemsOf(g, arm))).t : 0;

// "€ and loans": what each part still costs. Cash = the item's central price for this set-up, unless it is in hand or
// ordered. Loan = an item to borrow or rent that is not yet in hand or agreed; it counts with what it would cost if the
// loan failed (the item list's fallback). An item drawn in several parts (both arms, several cables) is split between them.
// Only the needed items count, as in the item list's "needed" total; the optional upgrades and spares are added only with
// the "Include optional upgrades" box (costUp), and otherwise are listed apart in the tooltip and the side panel.
const PAID = new Set(["in hand", "ordered"]), LENT = new Set(["in hand", "agreed"]);
let share = {};
function countShares() {
  share = {};
  const add = ids => ids.forEach(i => { share[i] = (share[i] || 0) + 1; });
  for (const g of M.groups) if (inCfg(g)) (g.frame === "arm" ? ["A", "B"] : [null]).forEach(a => add(itemsOf(g, a)));
  for (const r of M.routes) if (!r.only || r.only.includes(cfg)) add(r.items);
}
function stakeOf(ids) {
  let spend = 0, loan = 0, nLoan = 0, up = 0;
  for (const i of ids) {
    const it = ITEM[i], p = it && per(it); if (!p) continue;
    const k = share[i] || 1;
    if (it.prio !== "need" && !costUp) { if (!PAID.has(it.state)) up += (p.eur || 0) / k; continue; }
    if (!PAID.has(it.state)) spend += (p.eur || 0) / k;
    if ((it.how === "borrow" || it.how === "rent") && !LENT.has(it.state)) { loan += (p.fallback || 0) / k; nLoan++; }
  }
  return { spend, loan, nLoan, up };
}
const EUR0 = 100, EUR1 = 20000;  // the colour scale: log from €100 to €20k
const tOf = v => v <= EUR0 ? 0 : Math.min(1, Math.log(v / EUR0) / Math.log(EUR1 / EUR0));
const RAMP = { spend: ["#e9e3d6", "#f59f00", "#e03131"], loan: ["#e2deef", "#845ef7", "#4c2db3"] };
function ramp(stops, t) {
  const c = new THREE.Color(), i = t < 0.5 ? 0 : 1, f = t < 0.5 ? t * 2 : (t - 0.5) * 2;
  return c.set(stops[i]).lerp(new THREE.Color(stops[i + 1]), f);
}
function heat(st) {
  const tot = st.spend + st.loan;
  let t = tOf(tot); if (st.nLoan && t < 0.45) t = 0.45;        // a loan to secure shows even with no fallback price
  if (!tot && !st.nLoan) return { c: "#cfcec8", t: 0 };
  const fl = st.loan + (st.nLoan && !st.loan ? 1 : 0), f = fl / (st.spend + fl || 1);
  const c = ramp(RAMP.spend, t).lerp(ramp(RAMP.loan, t), f);
  return { c: "#" + c.getHexString(), t: Math.max(0, (t - 0.45) / 0.55) };   // only the upper half glows
}

function recolor() {
  for (const m of meshes) {
    const g = GROUP[m.userData.gid], on = sel && !sel.route && sel.g === g.id && (!sel.arm || !m.userData.arm || sel.arm === m.userData.arm);
    const ghost = !shownG(g);
    m.userData.ghost = ghost;
    if (m.userData.shadow == null) m.userData.shadow = m.castShadow;
    m.castShadow = ghost ? false : m.userData.shadow;
    m.material = ghost ? GHOST : matOf(m.userData.solid, m.userData.mkey, colorFor(g, m.userData.arm), on, glowFor(g, m.userData.arm));
  }
  for (const h of [...lab.children, ...rollG.children, ...arms.A.children, ...arms.B.children]) {
    const g = h.userData && GROUP[h.userData.gid]; if (g) h.visible = secOn(g) && (faintRest || shownG(g)) && (g.id !== "person" || showPerson);
  }
  applyDet(); buildRoutes(); setLabelVis();
}

// ------------------------------------------------------------------------------------------------ clearance check
// World boxes of every solid of the parts that move with the stand, against the fixed parts with clash=true, in both
// stand positions. A ring (a tube around the beam axis) is checked by its radius, not by its box.
function colliders(holders) {
  const out = [];
  for (const h of holders) {
    const g = GROUP[h.userData.gid];
    if (!g || !secOn(g)) continue;      // a section switched off leaves the check; "show only" does not
    h.traverse(o => {
      if (!o.isMesh || o.userData.cad) return;     // the CAD mesh: its boxes stand for it
      const s = o.userData.solid;
      if (s && s.k === "tube" && s.ax === 2 && s.ri > 100) out.push({ g, arm: h.userData.arm, ring: { ri: s.ri, ro: s.ro, z0: s.c[2] - s.L / 2, z1: s.c[2] + s.L / 2 } });
      else if (s && s.k === "box" && s.rot) {   // a tilted bar (the trestles' braces): slices along its length, so that the boxes hug it
        o.updateWorldMatrix(true, false);
        const L = s.s.map(v => v * MM), ax = L.indexOf(Math.max(...L)), n = Math.max(1, Math.ceil(L[ax] / 0.04));
        for (let i = 0; i < n; i++) {
          const lo = L.map(v => -v / 2), hi = L.map(v => v / 2);
          lo[ax] = -L[ax] / 2 + i * L[ax] / n; hi[ax] = lo[ax] + L[ax] / n;
          out.push({ g, arm: h.userData.arm, box: new THREE.Box3(new THREE.Vector3(...lo), new THREE.Vector3(...hi)).applyMatrix4(o.matrixWorld) });
        }
      }
      else if (!(s && (s.m === "gas" || s.m === "ghost" || s.m === "ghostmetal" || s.m === "ghostred" || s.m === "floorzone"))) out.push({ g, arm: h.userData.arm, box: new THREE.Box3().setFromObject(o) });
    });
  }
  return out;
}
function boxDist(a, b) { // mm; negative = overlap depth
  const d = ["x", "y", "z"].map(k => Math.max(a.min[k] - b.max[k], b.min[k] - a.max[k]));
  const out = d.filter(v => v > 0);
  return out.length ? Math.hypot(...out) / MM : Math.max(...d) / MM;
}
function ringDist(r, b) { // a ring around the beam axis (lab z) against a world box
  const zmin = -b.max.z / MM, zmax = -b.min.z / MM, dz = Math.max(r.z0 - zmax, zmin - r.z1, 0);
  const cx = Math.max(b.min.x, Math.min(0, b.max.x)), cy = Math.max(b.min.y, Math.min(0, b.max.y));
  const rmin = Math.hypot(cx, cy) / MM, rmax = Math.max(...[b.min.x, b.max.x].flatMap(x => [b.min.y, b.max.y].map(y => Math.hypot(x, y)))) / MM;
  const dr = Math.max(r.ri - rmax, rmin - r.ro, 0);
  return dz > 0 || dr > 0 ? Math.hypot(dz, dr) : -1;
}
function computeClear() {
  const keep = roll, res = {};
  const fixed = lab.children.filter(h => GROUP[h.userData.gid] && GROUP[h.userData.gid].clash);
  const fixedC = () => colliders(fixed);
  for (const [pos, ang] of [["beam", 0], ["cosmic", Math.PI / 2]]) {
    roll = ang; applyRoll(); root.updateMatrixWorld(true);
    // the frame turns with the arms: arm parts are checked against the frame and the lab, the frame against the lab
    const rollC = colliders(rollG.children.filter(h => !h.isCSS2DObject && h.userData.gid && GROUP[h.userData.gid] && GROUP[h.userData.gid].clash));
    const armC = colliders([...arms.A.children.filter(h => h.userData.gid), ...arms.B.children.filter(h => h.userData.gid)]);
    const mov = [...rollC, ...armC];
    const fx = fixedC(), pairs = new Map();
    for (const [a, b] of [...mov.flatMap(a => fx.map(b => [a, b])), ...armC.flatMap(a => rollC.map(b => [a, b]))]) {
      if (a.g.id.startsWith("stand") && b.g.id.startsWith("stand")) continue;
      const d = a.ring ? ringDist(a.ring, b.box) : boxDist(a.box, b.box);
      const k = a.g.id + "|" + (a.arm || "") + "|" + b.g.id;
      if (!pairs.has(k) || d < pairs.get(k).d) pairs.set(k, { a: a.g, arm: a.arm, b: b.g, d });
    }
    let floor = { d: 1e9 };
    for (const a of mov) if (a.box) { const d = (a.box.min.y / MM) + M.beam_h; if (d < floor.d && !a.g.id.startsWith("stand")) floor = { d, a: a.g, arm: a.arm }; }
    // supports: distance of each support part from the target
    const sup = [];
    for (const h of [...rollG.children, ...arms.A.children, ...arms.B.children, ...lab.children]) {
      const g = GROUP[h.userData.gid]; if (!g || !g.support || !secOn(g)) continue;
      let d = 1e9; h.traverse(o => { if (o.isMesh) d = Math.min(d, new THREE.Box3().setFromObject(o).distanceToPoint(new THREE.Vector3()) / MM); });
      sup.push({ g, arm: h.userData.arm, d });
    }
    const near = [...pairs.values()].sort((x, y) => x.d - y.d);
    res[pos] = { near, floor, sup: sup.sort((x, y) => x.d - y.d) };
  }
  roll = keep; applyRoll(); clear = res;
}

// ------------------------------------------------------------------------------------------------ panel
const cm = mm => (mm / 10).toFixed(mm < 100 ? 1 : 0) + " cm";
const nameOf = (g, arm) => g.name + (arm ? `, arm ${arm}` : "");
function sizeOf(sel) {
  const hs = [];
  for (const h of (sel.route ? routeG.children : pool())) if (h.userData.gid === sel.g && (!sel.arm || h.userData.arm === sel.arm)) hs.push(h);
  if (!hs.length) return "";
  const b = new THREE.Box3(); hs.forEach(h => b.expandByObject(h));
  const s = b.getSize(new THREE.Vector3());
  const c = b.getCenter(new THREE.Vector3());
  return `${cm(s.x / MM)} wide × ${cm(s.y / MM)} high × ${cm(s.z / MM)} along the beam; centre ${(c.x / MM / 1000).toFixed(2)}, ${(c.y / MM / 1000).toFixed(2)}, ${(-c.z / MM / 1000).toFixed(2)} m from the target (x, y, z)`;
}
function clearRows(pos) {
  const r = clear && clear[pos]; if (!r) return "";
  const byB = new Map(); for (const x of r.near) if (!byB.has(x.b.id)) byB.set(x.b.id, x); // nearest approach to each fixed part
  const list = [...byB.values()], bad = list.filter(x => x.d < 30);
  const row = x => `<li class="${x.d < 0 ? "bad" : x.d < 30 ? "warn" : ""}">${esc(x.b.name)}: ${x.d < 0 ? "<b>overlap</b>" : `<b>${cm(x.d)}</b>`} from ${esc(nameOf(x.a, x.arm))}</li>`;
  const sup = r.sup.filter(x => x.d < 270);
  return `<ul class="m3clr">${bad.length ? "" : `<li class="ok">No part of the arms or the stand touches a fixed part.</li>`}
    ${list.slice(0, Math.max(5, bad.length)).map(row).join("")}
    <li>Floor: <b>${cm(r.floor.d)}</b> below the lowest part of an arm (${esc(nameOf(r.floor.a, r.floor.arm))})</li>
    <li class="${sup.length ? "warn" : "ok"}">${sup.length ? `Supports nearer than 27 cm to the target: ${sup.map(x => `${esc(nameOf(x.g, x.arm))} (${cm(x.d)})`).join(", ")}` : `Every support is at least 27 cm from the target (nearest: ${esc(r.sup[0] ? nameOf(r.sup[0].g, r.sup[0].arm) : "")}, ${r.sup[0] ? cm(r.sup[0].d) : ""}).`}</li></ul>`;
}
function renderPanel() {
  const P = document.getElementById("m3panel"); if (!P) return;
  if (sel) {
    const g = sel.route ? ROUTE[sel.g] : GROUP[sel.g];
    const ids = sel.route ? g.items : itemsOf(g, sel.arm);
    const its = ids.map(i => ITEM[i]).filter(it => it && per(it));
    const src = SRC[sel.route ? "guess" : g.src] || SRC.guess;
    const sup = clear && !sel.route && g.support ? ["beam", "cosmic"].map(p => clear[p].sup.find(x => x.g.id === g.id && (!sel.arm || !x.arm || x.arm === sel.arm))).filter(Boolean) : [];
    P.innerHTML = `<button class="btn tiny" data-m3back style="margin-bottom:10px">← All parts</button>
      <h2><span class="sw" style="background:var(${SECCOL[g.sec] || "--muted"})"></span>${esc(nameOf(g, sel.arm))}</h2>
      <p class="blurb">${esc(SEC[g.sec] ? SEC[g.sec].name : "")}${sel.route ? " · cable or gas route" : ""}</p>
      ${g.dims ? `<p class="small" style="margin:6px 0"><b>Size:</b> ${esc(g.dims)}</p>` : ""}
      <p class="small muted" style="margin:6px 0">As drawn: ${sizeOf(sel)}</p>
      ${sel.route ? `<p class="small muted">Routes are drawn to show where cables and lines run; their path is a guess.</p>` : `<p class="small" style="margin:6px 0"><span class="srcb" style="--c:${src[1]}">${esc(src[0])}</span></p>`}
      ${g.note ? `<p class="small" style="margin:6px 0">${esc(g.note)}</p>` : ""}
      ${colorBy === "cost" ? `<p class="small" style="margin:6px 0"><b>Still to pay or borrow:</b> ${stakeTxt(stakeOf(ids))}</p>` : ""}
      ${sup.length ? `<p class="small" style="margin:6px 0"><b>Distance from the target:</b> ${sup.map((x, i) => `${i ? "cosmic" : "beam"} position ${cm(x.d)}`).join(", ")}${sup.some(x => x.d < 270) ? ' <span class="st open">below the 27 cm asked for</span>' : ""}</p>` : ""}
      <div class="acts" style="margin:8px 0 4px"><button class="btn tiny" data-m3zoom>Zoom to it</button></div>
      ${its.length ? `<div class="dvgh"><span>Items</span><span>${eur(its.reduce((a, it) => a + (it.prio === "need" ? per(it).eur : 0), 0))} needed</span></div>${its.map(dvItemHTML).join("")}`
        : `<p class="small muted">No item of the list for this set-up.</p>`}`;
    return;
  }
  if (det) { P.innerHTML = detPanel(detOf(det)); return; }
  const s = sums(active()), cov = M.coverage[cfg];
  const secs = [...new Set(M.groups.filter(inCfg).map(g => g.sec).concat(M.routes.map(r => r.sec)))].filter(id => SEC[id]);
  const srcN = {}; M.groups.filter(inCfg).forEach(g => { srcN[g.src] = (srcN[g.src] || 0) + 1; });
  const legend = colorBy === "status" ? Object.entries(STCOL).map(([k, c]) => `<span class="lg"><i style="background:${c}"></i>${STNAME[k]}</span>`).join("")
    : colorBy === "src" ? Object.entries(SRC).map(([k, [n, c]]) => `<span class="lg"><i style="background:${c}"></i>${n} <span class="muted">${srcN[k] || 0}</span></span>`).join("")
    : colorBy === "cost" ? costLegend()
    : "";
  P.innerHTML = `<h2>The set-up in 3D</h2>
    <p class="blurb">Every part of the test drawn at its size, in the hall. Click a part for its items. Drag to turn, scroll to zoom towards the pointer, right-drag to slide; W A S D move you, Q E rotate, C V tilt and Z X zoom, as in Total War, and the full-screen button (or M) fills the window. The ? button in the viewer lists every control.
      Nothing here is a mechanical design: the stand, the rack and the gas table are place-holders to see the space they need.</p>
    <div class="dvstats"><div><div class="k">Needed</div><div class="v">${eur(s.need)}</div></div>
      <div><div class="k">Items drawn</div><div class="v">${cov.drawn.length}<span class="small muted" style="font-weight:400">/${cov.drawn.length + cov.missing.length}</span></div></div>
      <div><div class="k">Parts</div><div class="v">${M.groups.filter(inCfg).length}</div></div></div>
    ${legend ? `<div class="m3legend">${legend}</div>` : ""}${colorBy === "cost" ? costTop() : ""}
    <div class="dvgh"><span>Show</span><span></span></div>
    <div class="m3secs">${secs.map(id => `<label><input type="checkbox" data-m3sec="${id}" ${hiddenSec.has(id) ? "" : "checked"}><i style="background:var(${SECCOL[id] || "--muted"})"></i>${esc(SEC[id].name)}</label>`).join("")}</div>
    <div class="dvgh"><span>Clearance, beam position (arms left and right)</span><span></span></div>${clearRows("beam")}
    <div class="dvgh"><span>Clearance, cosmic position (arms above and below)</span><span></span></div>${clearRows("cosmic")}
    <p class="small muted" style="margin:4px 0 0">Checked between the arms (with their holders) and the n_TOF frame, which turns with them, and between both and the fixed
      parts (the trestles, beam line, target, γ monitor and mounts, pipe support, rack, gas, trays), on the boxes of the drawn solids. It is only as good as the guessed sizes and places.</p>
    <div class="dvgh"><span>Not drawn</span><span>${cov.missing.length} items</span></div>
    <p class="small" style="margin:4px 0 0">${cov.missing.map(i => `<a href="#it-${i}" data-jump="${i}">${esc(ITEM[i].name)}</a>`).join(" · ") || "Nothing."}</p>`;
}

// The chain of one detector (test_items.py CHAINS): each step with its count per detector, times the detectors of the set-up,
// and what the item list collects for the whole set-up against what all the detectors need together (chain_check).
const frac = v => v === 0.25 ? "¼" : v === 0.5 ? "½" : String(v);
function detPanel(d) {
  const ch = (DATA.chains || []).find(c => c.id === d.id), n = ch ? ch.n[cfg] : 0;
  const chk = Object.fromEntries(((DATA.chain_check || {})[cfg] || []).map(r => [r.items.join("+"), r]));
  const rows = ch ? ch.steps.map(st => {
    const key = st.items.join("+"), r = chk[key];
    const its = st.items.map(i => ITEM[i]).filter(Boolean);
    const link = its.map(it => `<a href="#it-${it.id}" data-jump="${it.id}">${esc(it.name)}</a>`).join(" + ");
    if (!st.items.length) return `<tr class="m3nost"><td class="small muted">${esc(st.stage)}</td><td colspan="4"><i>${esc(st.what)}</i>${st.note ? `<br><span class="small muted">${esc(st.note)}</span>` : ""}</td></tr>`;
    return `<tr><td class="small muted">${esc(st.stage)}</td><td>${esc(st.what)}${st.note ? `<br><span class="small muted">${esc(st.note)}</span>` : ""}<br><span class="small">${link}</span></td>
      <td class="num">${frac(st.per)}</td><td class="num">${r ? r.need : "–"}</td><td class="num">${r ? `<b style="color:${r.ok ? "var(--good, #1baf7a)" : "var(--bad, #e34948)"}">${r.qty} ${r.ok ? "✓" : "✗"}</b>` : "–"}</td></tr>`;
  }).join("") : "";
  return `<button class="btn tiny" data-m3det="" style="margin-bottom:10px">← Whole set-up</button>
    <h2>${esc(d.name)}</h2>
    <p class="blurb">${esc(d.note)}</p>
    <div class="dvstats"><div><div class="k">In this set-up</div><div class="v">${n} ×</div></div>
      <div><div class="k">Parts drawn</div><div class="v">${d.parts.length}</div></div></div>
    <p class="small muted" style="margin:6px 0">Click a part for its items. Cables to the rack are drawn short: the LEMO runs are 3.2 m (16 ns), the SHV runs ~10 m.
      The PMT bases have an SHV input and a BNC output; where they sit on the base is a guess.</p>
    <div class="dvgh"><span>What one detector needs, to the rack</span><span></span></div>
    <div class="tscroll"><table class="m3chain"><thead><tr><th></th><th>Part</th><th class="num" title="Per detector">Each</th>
      <th class="num" title="Needed by all the detectors of the set-up that use this item">All need</th><th class="num" title="What the item list collects, spares included">List</th></tr></thead>
      <tbody>${rows}</tbody></table></div>
    <p class="small muted" style="margin:6px 0 0">"All need" adds this item over every detector of the set-up (walls, chambers, PMTs, γ monitor);
      "List" is the count in the item list, spares included. ✓: the list collects enough. Counts in test_items.py CHAINS.</p>`;
}

function costLegend() {
  const grad = k => `linear-gradient(90deg, ${[0, 0.25, 0.5, 0.75, 1].map(t => "#" + ramp(RAMP[k], t).getHexString()).join(", ")})`;
  const ticks = `<span class="m3tk">${[0, 1 / 3, 2 / 3, 1].map(t => `<span>${eur(EUR0 * (EUR1 / EUR0) ** t)}${t === 1 ? "+" : ""}</span>`).join("")}</span>`;
  return `<div class="m3grad"><span class="m3gl">To spend</span><span class="m3gb" style="background:${grad("spend")}"></span>${ticks}</div>
    <div class="m3grad"><span class="m3gl">Loans to secure</span><span class="m3gb" style="background:${grad("loan")}"></span>${ticks}</div>
    <p class="small muted" style="margin:2px 0 0;flex-basis:100%">Deeper colour = more euros at stake; above ~€1.5k the part glows. Orange: cash still to spend
      (not in hand or ordered; ${costUp ? "optional upgrades and spares included" : "needed items only, as in the needed total"}).
      Violet: a loan or rental not yet agreed, at what it would cost if it fell through (a middle shade when the list gives no price).
      Mixed parts blend the two. Grey: nothing left to pay or borrow. Items shared by several parts are split between them.</p>
    <label class="small muted" style="flex-basis:100%" title="Add the optional upgrades and spares, which are not in the needed total"><input type="checkbox" data-m3costup ${costUp ? "checked" : ""}> Include optional upgrades</label>`;
}
function costTop() {
  const rows = [];
  for (const g of M.groups) if (inCfg(g) && secOn(g) && shownG(g)) for (const a of (g.frame === "arm" ? ["A", "B"] : [null])) rows.push({ g, arm: a, route: false, st: stakeOf(itemsOf(g, a)) });
  for (const r of M.routes) if ((!r.only || r.only.includes(cfg)) && secOn(r) && shownR(r)) rows.push({ g: r, arm: null, route: true, st: stakeOf(r.items) });
  rows.forEach(x => { x.v = x.st.spend + x.st.loan; });
  const top = rows.filter(x => x.v >= 1 || x.st.nLoan).sort((a, b) => b.v - a.v).slice(0, 12);
  const sp = rows.reduce((a, x) => a + x.st.spend, 0), ln = rows.reduce((a, x) => a + x.st.loan, 0);
  return `<div class="dvgh"><span>What lights up${only.size ? " (parts shown)" : ""}</span><span>${eur(sp)} to spend · ${eur(ln)} of loans</span></div>
    <ul class="m3toplist">${top.map(x => `<li><a href="#" data-m3pick="${x.g.id}|${x.arm || ""}|${x.route ? 1 : ""}"><i style="background:${heat(x.st).c}"></i>${esc(nameOf(x.g, x.arm))}</a>
      <span class="muted">${x.st.spend >= 1 ? eur(x.st.spend) : ""}${x.st.spend >= 1 && x.st.nLoan ? " + " : ""}${x.st.nLoan ? `<span style="color:#6a4bd0">${x.st.loan >= 1 ? eur(x.st.loan) : "loan"}</span>` : ""}</span></li>`).join("")}</ul>`;
}

// ------------------------------------------------------------------------------------------------ toolbar
function renderTop() {
  const T = document.getElementById("m3top"); if (!T) return;
  const seg = (name, cur, opts) => `<span class="seg" role="group" aria-label="${name}">${opts.map(([v, l, t]) => `<button data-m3${name}="${v}" aria-pressed="${String(v) === String(cur)}"${t ? ` title="${esc(t)}"` : ""}>${l}</button>`).join("")}</span>`;
  const dets = DETAILS.filter(inCfg);
  T.innerHTML = `<span class="lab small muted">Set-up</span>${cfgSeg()}
    <span class="lab small muted">Detector on its own</span><span class="seg" role="group" aria-label="Detector on its own">
      <button data-m3det="" aria-pressed="${!det}" title="The whole set-up in the hall">Whole set-up</button>${dets.map(d => `<button data-m3det="${d.id}" aria-pressed="${det === d.id}" title="${esc(d.name)} alone, with every connector and cable to the rack, and what it needs from the item list">${esc(d.name.replace(/ with its.*| \(.*\)/, ""))}</button>`).join("")}</span>
    <span class="m3br"></span>
    <span class="lab small muted">Stand</span>${seg("roll", rollTarget ? 1 : 0, [[0, "Beam position", "Arms left and right of the target (the beam days)"], [1, "Cosmic position", "The whole frame turned by 90° with the arms: arms above and below (the cosmic nights)"]])}
    <span class="lab small muted">Colour</span>${seg("col", colorBy, [["look", "Materials"], ["sec", "Section"], ["status", "Status"], ["src", "Size from"], ["cost", "€ and loans", "Bright parts still cost money (orange) or wait for a loan (violet)"]])}
    <span class="m3br"></span>
    <span class="lab small muted">Show only</span><span class="seg" role="group" aria-label="Show only">
      <button data-m3only="" aria-pressed="${!only.size}">All</button>${M.systems.map(([k, n]) => `<button data-m3only="${k}" aria-pressed="${only.has(k)}" title="Show ${esc(n.toLowerCase())} on their own. Shift-click to add or remove one.">${esc(n)}</button>`).join("")}</span>
    <label class="small muted" title="Draw the other parts as faint outlines instead of hiding them"><input type="checkbox" data-m3faint ${faintRest ? "checked" : ""}> Others faint</label>
    <span class="m3br"></span>
    <label class="small muted m3rng">Explode <input type="range" min="0" max="1" step="0.01" value="${explode}" data-m3explode></label>
    <span class="seg" role="group" aria-label="View">${[["iso", "3D"], ["beam", "Along the beam"], ["side", "Side"], ["top", "Top"], ["racks", "Racks"], ["gas", "Gas table"], ["desk", "DAQ desk"], ["fit", "Fit"]].map(([v, l]) => `<button data-m3view="${v}">${l}</button>`).join("")}</span>
    <label class="small muted"><input type="checkbox" data-m3labels ${showLabels ? "checked" : ""}> Labels</label>
    <label class="small muted"><input type="checkbox" data-m3routes ${showRoutes ? "checked" : ""}> Cables and gas lines</label>
    <label class="small muted" title="A 1.75 m person for scale, drawn see-through"><input type="checkbox" data-m3person ${showPerson ? "checked" : ""}> Person</label>`;
}

// ------------------------------------------------------------------------------------------------ camera
const CT = new THREE.Vector3(0, -0.35, 0);
function view(v) {
  if (v === "racks") { // the rack fronts face the stand: look at them from downstream, past the stand
    go(V([1250, -660, 660]), V([-450, -380, 660])); return;
  }
  if (v === "gas") { // the gas table, from the stand's side
    const [x, y, z] = M.panel; go(V([x - 150, y - 50, z - 500]), V([x + 1000, y + 1400, z + 3400])); return;
  }
  if (v === "desk") { // from behind the shifter's chair
    const [x, y, z] = M.desk; go(V([x, y + 120, z]), V([x - 900, y + 1150, z - 2500])); return;
  }
  if (v === "fit") { frameShown(); return; }
  const d = { iso: [3.9, 2.3, 4.4], beam: [0, 0.15, 5.6], side: [-6.2, 0.3, 0], top: [0, 7.0, 0.01] }[v] || [3.9, 2.3, 4.4];
  go(CT, new THREE.Vector3(CT.x + d[0], CT.y + d[1], CT.z + d[2]));
}
// The direction to look from when a system is shown on its own (lab mm, from the parts towards the camera): rack fronts and
// the gas table face the stand, the shifter sits on the -z side of the desk.
const LOOKDIR = { racks: [-1, 0.35, 0.25], gas: [1, 0.3, 0.35], daq: [-0.45, 0.6, -1], hall: [1, 0.55, -0.6] };
function frameShown() {   // fit the camera to the parts shown; one system on its own is seen from its working side
  const b = new THREE.Box3();
  if (det) {   // a detector on its own: from its outside (+x, arm B), a little above and from the rack side
    pool().forEach(h => b.expandByObject(h)); if (b.isEmpty()) return;
    const c = b.getCenter(new THREE.Vector3()), r = Math.max(0.3, b.getSize(new THREE.Vector3()).length());
    const fit = r / 2 / Math.tan(camera.fov * Math.PI / 360);   // the whole diagonal in the height, and in the width
    go(c, c.clone().add(V(detOf(det).look).normalize().multiplyScalar(0.95 * Math.max(fit, fit / camera.aspect)))); return;
  }
  for (const h of [...lab.children, ...rollG.children, ...arms.A.children, ...arms.B.children]) {
    const g = h.userData && GROUP[h.userData.gid]; if (!g || !secOn(g) || !shownG(g) || g.sys.includes("scale") || (g.sys.includes("hall") && !only.has("hall")) || g.id === "line_up") continue;
    b.expandByObject(h);
  }
  if (b.isEmpty()) return;
  const c = b.getCenter(new THREE.Vector3()), r = Math.max(0.3, b.getSize(new THREE.Vector3()).length());
  const ld = only.size === 1 && LOOKDIR[[...only][0]];
  const dir = ld ? V(ld).normalize() : camDir();
  go(c, c.clone().add(dir.multiplyScalar(r * 1.55)));
}
function zoomTo(s) {
  const hs = (s.route ? routeG.children : pool()).filter(h => h.userData.gid === s.g && (!s.arm || !h.userData.arm || h.userData.arm === s.arm));
  if (!hs.length) return;
  const b = new THREE.Box3(); hs.forEach(h => b.expandByObject(h));
  const c = b.getCenter(new THREE.Vector3()), r = Math.max(0.25, b.getSize(new THREE.Vector3()).length());
  const dir = camDir();
  go(c, c.clone().add(dir.multiplyScalar(r * 2.3)));
}

// ------------------------------------------------------------------------------------------------ navigation
// Camera moves are animated (go / flyTo); the keyboard and the on-screen pad turn, zoom and walk; the gizmo in the corner
// shows the lab axes and snaps the view along one; full screen lays the toolbar and the panel over the viewer.
let animCam = false, fly = null;
function go(t, p) {
  if (!animCam) { fly = null; controls.target.copy(t); camera.position.copy(p); controls.update(); return; }
  fly = { p0: camera.position.clone(), t0: controls.target.clone(), p1: p.clone(), t1: t.clone(), s: performance.now(), dur: 650 };
}
const camDir = () => (fly ? fly.p1.clone().sub(fly.t1) : camera.position.clone().sub(controls.target)).normalize();
function stepFly(now) {
  if (!fly) return;
  const k = Math.min(1, (now - fly.s) / fly.dur), e = 1 - (1 - k) ** 3;
  camera.position.lerpVectors(fly.p0, fly.p1, e); controls.target.lerpVectors(fly.t0, fly.t1, e);
  if (k >= 1) fly = null;
}
const held = new Set();                  // keys held down (keyboard and the pad's buttons)
// Total War (Warhammer III) style: W A S D or the arrows move over the ground, Q E rotate, C V tilt, Z X zoom; R F raise and lower.
const KEYS = { ArrowLeft: 1, ArrowRight: 1, ArrowUp: 1, ArrowDown: 1, w: 1, a: 1, s: 1, d: 1, q: 1, e: 1, c: 1, v: 1, z: 1, x: 1, r: 1, f: 1, "+": 1, "=": 1, "-": 1, _: 1, PageUp: 1, PageDown: 1 };
const sph = new THREE.Spherical(), UP = new THREE.Vector3(0, 1, 0);
function stepKeys(dt) {
  if (!held.size) return;
  fly = null;
  const fast = held.has("Shift") ? 3 : 1, off = camera.position.clone().sub(controls.target), dist = off.length();
  // turn around the pivot
  const da = (held.has("q") ? 1 : 0) - (held.has("e") ? 1 : 0), dp = (held.has("v") ? 1 : 0) - (held.has("c") ? 1 : 0);
  if (da || dp) {
    sph.setFromVector3(off); sph.theta += da * dt * 1.3 * fast;
    sph.phi = Math.max(0.02, Math.min(controls.maxPolarAngle, sph.phi + dp * dt * 0.9 * fast));
    off.setFromSpherical(sph);
  }
  // zoom
  const dz = (held.has("z") || held.has("+") || held.has("=") || held.has("PageUp") ? 1 : 0) - (held.has("x") || held.has("-") || held.has("_") || held.has("PageDown") ? 1 : 0);
  if (dz) off.setLength(Math.max(controls.minDistance, Math.min(controls.maxDistance, dist * Math.exp(-dz * dt * 1.6 * fast))));
  camera.position.copy(controls.target).add(off);
  // walk: forward and sideways in the floor plane, up and down; speed grows with the distance to the pivot
  const H = k => held.has(k) ? 1 : 0;
  const fw = H("w") + H("ArrowUp") - H("s") - H("ArrowDown"), rt = H("d") + H("ArrowRight") - H("a") - H("ArrowLeft"), upm = H("r") - H("f");
  if (fw || rt || upm) {
    const f = controls.target.clone().sub(camera.position); f.y = 0;
    if (f.lengthSq() < 1e-8) camera.getWorldDirection(f).setY(0);
    f.normalize(); const r = new THREE.Vector3().crossVectors(f, UP);
    const v = Math.max(0.5, dist * 0.8) * dt * fast;
    const mv = f.multiplyScalar(fw * v).add(r.multiplyScalar(rt * v)).add(new THREE.Vector3(0, upm * v * 0.7, 0));
    camera.position.add(mv); controls.target.add(mv);
  }
}
function typing(e) { const t = e.target; return t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)) && t.type !== "checkbox" && t.type !== "range"; }
document.addEventListener("keydown", e => {
  if (!visible || typing(e) || e.ctrlKey || e.metaKey || e.altKey || document.querySelector("dialog[open]")) return;
  const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  if (k === "Shift") { held.add("Shift"); return; }
  if (KEYS[k]) { held.add(k); e.preventDefault(); return; }
  const VIEWS = ["iso", "beam", "side", "top", "racks", "gas", "desk"];
  if (/^[1-7]$/.test(k)) { view(VIEWS[+k - 1]); return; }
  if (k === "h" || k === "Home") { view("iso"); e.preventDefault(); return; }
  if (k === "g" || k === "Enter") { sel ? zoomTo(sel) : frameShown(); return; }
  if (k === "F11" || k === "m") { e.preventDefault(); setFull(!full); return; }
  if (k === "l") { showLabels = !showLabels; setLabelVis(); renderTop(); return; }
  if (k === "k") { showRoutes = !showRoutes; buildRoutes(); renderTop(); return; }
  if (k === "p") { rollTarget = rollTarget ? 0 : Math.PI / 2; renderTop(); return; }
  if (k === "?") { toggleHelp(); return; }
  if (k === "Escape") {
    const H = document.getElementById("m3help");
    if (H && H.classList.contains("on")) toggleHelp(false);
    else if (sel) { sel = null; recolor(); renderPanel(); }
    else if (full) setFull(false);
  }
});
document.addEventListener("keyup", e => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; held.delete(k); if (k === "Shift") held.delete("Shift"); });
addEventListener("blur", () => held.clear());
// the pad: hold a button to keep turning or zooming
document.addEventListener("pointerdown", e => {
  const b = e.target.closest && e.target.closest("[data-m3hold]"); if (!b) return;
  e.preventDefault(); held.add(b.dataset.m3hold); b.setPointerCapture && b.setPointerCapture(e.pointerId);
  const up = () => { held.delete(b.dataset.m3hold); b.removeEventListener("pointerup", up); b.removeEventListener("pointercancel", up); };
  b.addEventListener("pointerup", up); b.addEventListener("pointercancel", up);
});

// The gizmo: the lab axes as seen from the camera (x right looking downstream, y up, z along the beam). Click an end to look
// along that axis towards the pivot.
const GZ = [[[1, 0, 0], "x", "#e5484d"], [[0, 1, 0], "y", "#30a46c"], [[0, 0, 1], "z", "#3e7bfa"]];
let gzDots = [], gzQ = new THREE.Quaternion(0, 0, 0, 0), gzHover = -1;
function drawGizmo(force) {
  const cv = document.getElementById("m3gizmo"); if (!cv) return;
  if (!force && gzQ.equals(camera.quaternion)) return;
  gzQ.copy(camera.quaternion);
  const dpr = Math.min(devicePixelRatio, 2), S = 96; if (cv.width !== S * dpr) { cv.width = cv.height = S * dpr; }
  const c = cv.getContext("2d"); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, S, S);
  const inv = camera.quaternion.clone().invert(), C = S / 2, R = 31;
  c.beginPath(); c.arc(C, C, 46, 0, 7); c.fillStyle = gzHover >= 0 ? "rgba(128,128,128,0.16)" : "rgba(128,128,128,0.09)"; c.fill();
  gzDots = [];
  for (const [lab, name, col] of GZ) for (const sgn of [1, -1]) {
    const v = V(lab.map(x => x * sgn)).normalize().applyQuaternion(inv);
    gzDots.push({ x: C + v.x * R, y: C - v.y * R, z: v.z, lab: lab.map(x => x * sgn), name: (sgn < 0 ? "−" : "") + name, col, pos: sgn > 0 });
  }
  gzDots.sort((a, b) => a.z - b.z);
  const ink = cssv("--ink") || "#222";
  gzDots.forEach((d, i) => {
    if (d.pos) { c.strokeStyle = d.col; c.lineWidth = 2.2; c.beginPath(); c.moveTo(C, C); c.lineTo(d.x, d.y); c.stroke(); }
    const hov = gzHover >= 0 && gzDots[gzHover] === d, r = d.pos ? 9 : 7;
    c.beginPath(); c.arc(d.x, d.y, hov ? r + 2 : r, 0, 7);
    c.fillStyle = d.pos ? d.col : "rgba(0,0,0,0)"; c.fill(); c.strokeStyle = d.col; c.lineWidth = 1.6; c.stroke();
    if (!d.pos) { c.fillStyle = d.col; c.globalAlpha = 0.25; c.fill(); c.globalAlpha = 1; }
    c.font = `bold ${d.pos ? 11 : 9}px Arial, sans-serif`; c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = d.pos ? "#fff" : ink;
    c.fillText(d.name, d.x, d.y + 0.5);
  });
}
function gizmoHit(e) {
  const r = e.target.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
  let best = -1, bd = 13;
  gzDots.forEach((d, i) => { const dd = Math.hypot(d.x - x, d.y - y) - d.z * 2; if (dd < bd) { bd = dd; best = i; } });
  return best;
}
function lookAlong(lab) {   // look from the lab direction `lab` towards the pivot
  const t = fly ? fly.t1.clone() : controls.target.clone(), dist = (fly ? fly.p1.distanceTo(fly.t1) : camera.position.distanceTo(controls.target));
  const d = V(lab).normalize();
  if (d.y > 0.99) d.set(0, 1, 0.002).normalize();          // straight down: OrbitControls needs a hair off the pole
  if (d.y < -0.5) d.set(0, -0.02, 1).normalize();           // never from below the floor
  go(t, t.clone().add(d.multiplyScalar(dist)));
}

// The heads-up display: full screen, help, show/hide the floating toolbar and panel, the pad and the gizmo.
function addHud() {
  const tr = document.createElement("div"); tr.className = "m3hud tr";
  tr.innerHTML = `<button class="m3ib m3only-full" data-m3fold="top" title="Show or hide the toolbar" aria-label="Toolbar">☰</button>
    <button class="m3ib m3only-full" data-m3fold="panel" title="Show or hide the side panel" aria-label="Side panel">▤</button>
    <button class="m3ib" data-m3full title="Full screen (M or F11)" aria-label="Full screen"><svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4"/></svg></button>
    <button class="m3ib" data-m3help title="How to move around (?)" aria-label="Help">?</button>`;
  const br = document.createElement("div"); br.className = "m3hud br";
  const pb = (k, t, h) => `<button class="m3ib" data-m3hold="${k}" title="${h}" aria-label="${h}">${t}</button>`;
  br.innerHTML = `<div class="m3pad m3glass"><span></span>${pb("c", "▲", "Tilt down onto the scene (C)")}<span></span>
      ${pb("q", "↺", "Rotate left (Q)")}<button class="m3ib" data-m3view="iso" title="Home view (H)" aria-label="Home view">⌂</button>${pb("e", "↻", "Rotate right (E)")}
      <span></span>${pb("v", "▼", "Tilt up towards the horizon (V)")}<span></span></div>
    <div class="m3zoom m3glass">${pb("z", "+", "Zoom in (Z)")}${pb("x", "−", "Zoom out (X)")}<button class="m3ib" data-m3view="fit" title="Fit what is shown (G)" aria-label="Fit">⤢</button></div>`;
  const bl = document.createElement("div"); bl.className = "m3hud bl";
  bl.innerHTML = `<canvas id="m3gizmo" title="Lab axes: x right looking downstream, y up, z along the beam. Click an axis to look along it."></canvas>`;
  const help = document.createElement("div"); help.className = "m3help m3glass"; help.id = "m3help";
  help.innerHTML = `<h4>Moving around (Total War style)</h4><table>
    <tr><td><kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd>, arrows</td><td>move forward, left, back, right</td></tr>
    <tr><td><kbd>Q</kbd> <kbd>E</kbd></td><td>rotate left, right</td></tr>
    <tr><td><kbd>C</kbd> <kbd>V</kbd></td><td>tilt down onto the scene, up towards the horizon</td></tr>
    <tr><td><kbd>Z</kbd> <kbd>X</kbd></td><td>zoom in, out (also <kbd>+</kbd> <kbd>−</kbd>)</td></tr>
    <tr><td><kbd>R</kbd> <kbd>F</kbd></td><td>raise, lower</td></tr>
    <tr><td><kbd>Shift</kbd></td><td>hold to go three times faster</td></tr>
    <tr><td>Drag, middle-drag</td><td>rotate and tilt around the pivot</td></tr>
    <tr><td>Right-drag</td><td>slide sideways</td></tr>
    <tr><td>Scroll, pinch</td><td>zoom towards the pointer</td></tr>
    <tr><td>Click</td><td>a part: its items in the panel</td></tr>
    <tr><td>Double-click</td><td>a part: fly to it; the floor: move the pivot there</td></tr>
    <tr><td><kbd>G</kbd></td><td>go to the part chosen, or fit all</td></tr>
    <tr><td><kbd>H</kbd>, <kbd>1</kbd>–<kbd>7</kbd></td><td>home; the views 3D, beam, side, top, racks, gas, desk</td></tr>
    <tr><td><kbd>M</kbd> or <kbd>F11</kbd></td><td>full screen</td></tr>
    <tr><td><kbd>P</kbd> <kbd>L</kbd> <kbd>K</kbd></td><td>stand position; labels; cables</td></tr>
    <tr><td><kbd>Esc</kbd></td><td>close this, drop the choice, leave full screen</td></tr>
    <tr><td>Gizmo</td><td>bottom left: click x, y or z to look along it</td></tr></table>`;
  box.append(tr, br, bl, help);
  const gz = document.getElementById("m3gizmo");
  gz.addEventListener("pointermove", e => { const h = gizmoHit(e); if (h !== gzHover) { gzHover = h; drawGizmo(true); } });
  gz.addEventListener("pointerleave", () => { gzHover = -1; drawGizmo(true); });
  gz.addEventListener("click", e => { const h = gizmoHit(e); if (h >= 0) lookAlong(gzDots[h].lab); });
}
function toggleHelp(on) { const H = document.getElementById("m3help"); if (H) H.classList.toggle("on", on); syncHud(); }

let full = false;
function setFull(on) {
  const P = document.getElementById("p-model"); if (!P || on === full) return;
  full = on; P.classList.toggle("m3full", on); document.body.style.overflow = on ? "hidden" : "";
  const de = document.documentElement;
  if (on && de.requestFullscreen && !document.fullscreenElement) de.requestFullscreen().catch(() => {});
  if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => {});
  syncHud(); requestAnimationFrame(resize);
}
document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement && full) setFull(false); });
function syncHud() {
  const P = document.getElementById("p-model"), H = document.getElementById("m3help"); if (!P) return;
  const pr = (sel, on) => { const b = P.querySelector(sel); if (b) b.setAttribute("aria-pressed", String(on)); };
  pr("[data-m3full]", full); pr("[data-m3help]", !!(H && H.classList.contains("on")));
  pr('[data-m3fold="top"]', !P.classList.contains("notop")); pr('[data-m3fold="panel"]', !P.classList.contains("nopanel"));
}

// ------------------------------------------------------------------------------------------------ picking
const ray = new THREE.Raycaster(), ptr = new THREE.Vector2();
function pick(ev) {
  const r = renderer.domElement.getBoundingClientRect();
  ptr.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(ptr, camera);
  const objs = [...meshes.filter(m => { if (m.userData.ghost) return false; let o = m; while (o) { if (!o.visible) return false; o = o.parent; } return true; }), ...(det ? [] : routeG.children.filter(m => !m.userData.ghost))];
  const hit = ray.intersectObjects(objs, false).find(h => {
    const ud = h.object.userData, k = ud.mkey; // let the eye pass through the faint volumes
    return ud.route || !["gas", "ghost", "floorzone", "ghostmetal", "person", "hallwall"].includes(k);   // the person: clicks pass through
  });
  if (!hit) return null;
  const ud = hit.object.userData;
  return { g: ud.gid, arm: ud.arm || null, route: !!ud.route };
}
const stakeTxt = st => ([st.spend >= 1 ? `${eur(st.spend)} to spend` : "", st.nLoan ? `${st.loan >= 1 ? eur(st.loan) + " of " : ""}loans to secure` : ""].filter(Boolean).join(", ") || "nothing left to pay or borrow")
  + (st.up >= 1 ? ` (+ ${eur(st.up)} of optional upgrades, not counted)` : "");
function tipText(p) {
  const g = p.route ? ROUTE[p.g] : GROUP[p.g];
  if (colorBy === "cost") return nameOf(g, p.arm) + " — " + stakeTxt(stakeOf(p.route ? g.items : itemsOf(g, p.arm)));
  return nameOf(g, p.arm) + (g.dims ? " — " + g.dims : "");
}

// ------------------------------------------------------------------------------------------------ init and loop
function init() {
  box = document.getElementById("m3canvas"); if (!box) return;
  inited = true;
  renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  box.appendChild(renderer.domElement);
  lrend = new CSS2DRenderer(); lrend.domElement.className = "m3labels"; box.appendChild(lrend.domElement);
  scene = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(40, 1, 0.02, 60);
  controls = new OrbitControls(camera, renderer.domElement); controls.enableDamping = true; controls.dampingFactor = 0.12;
  controls.maxPolarAngle = Math.PI * 0.495; controls.zoomToCursor = true; controls.minDistance = 0.08; controls.maxDistance = 22;
  controls.zoomSpeed = 1.2; controls.mouseButtons.MIDDLE = THREE.MOUSE.ROTATE; controls.addEventListener("start", () => { fly = null; });
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8a80, 1.4));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6); sun.position.set(2.5, 4, 3); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -5.5, right: 5.5, top: 5.5, bottom: -5.5, near: 0.5, far: 16 }); sun.shadow.bias = -0.0004;
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffffff, 0.7); fill.position.set(-3, 1.5, -1); scene.add(fill); // lights the rack fronts (facing -x)
  const floorY = -M.beam_h * MM;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.95 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = floorY - 0.001; floor.receiveShadow = true; floor.userData.floor = true; scene.add(floor);
  const grid = new THREE.GridHelper(10, 20, 0x000000, 0x000000); grid.position.y = floorY; grid.material.transparent = true; grid.material.opacity = 0.12; scene.add(grid);
  const axisM = new THREE.LineDashedMaterial({ color: 0xc2412d, dashSize: 0.05, gapSize: 0.04 });
  const ax = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V([0, 0, -2600]), V([0, 0, 0])]), axisM); ax.computeLineDistances(); scene.add(ax); beamMarks.push(ax);
  const head = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.06, 16), new THREE.MeshBasicMaterial({ color: 0xc2412d }));
  head.rotation.x = -Math.PI / 2; head.position.copy(V([0, 0, -700])); scene.add(head); beamMarks.push(head); // beam direction (downstream)
  themeColors(floor, grid);
  const q = new URLSearchParams(location.search);
  if (q.get("m3roll") === "1") roll = rollTarget = Math.PI / 2;
  if (["look", "sec", "status", "src", "cost"].includes(q.get("m3col"))) colorBy = q.get("m3col");
  (q.get("m3only") || "").split(",").filter(k => SYS[k]).forEach(k => only.add(k));
  if (q.get("m3faint") === "1") faintRest = true;
  if (q.get("m3costup")) costUp = q.get("m3costup") === "1";
  if (q.get("m3person")) showPerson = q.get("m3person") !== "0";
  if (q.get("m3explode")) explode = Math.max(0, Math.min(1, +q.get("m3explode") || 0));
  if (q.get("m3det") && detOf(q.get("m3det"))) det = q.get("m3det");
  build(); loadCad(); view(q.get("m3view") || "iso"); if ((only.size || det) && !q.get("m3view")) frameShown(); renderTop();
  addHud(); animCam = true; if (q.get("m3full") === "1") setFull(true);
  const qs0 = q.get("m3sel"); if (qs0 && (GROUP[qs0] || ROUTE[qs0])) { sel = { g: qs0, arm: GROUP[qs0] && GROUP[qs0].frame === "arm" ? "B" : null, route: !!ROUTE[qs0] }; recolor(); renderPanel(); zoomTo(sel); }

  let down = null;
  renderer.domElement.addEventListener("pointerdown", e => { down = [e.clientX, e.clientY]; });
  renderer.domElement.addEventListener("pointerup", e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    const p = pick(e);
    sel = p && !(sel && sel.g === p.g && sel.arm === p.arm) ? p : null;
    if (sel && full) document.getElementById("p-model").classList.remove("nopanel");
    dvItem = null; recolor(); renderPanel(); syncHud();
  });
  renderer.domElement.addEventListener("dblclick", e => {
    const p = pick(e); if (p) { zoomTo(p); return; }
    // the floor: move the pivot there, keeping the angle and distance
    const hit = new THREE.Vector3(); if (!ray.ray.intersectPlane(new THREE.Plane(UP, M.beam_h * MM), hit)) return;
    const off = (fly ? fly.p1.clone().sub(fly.t1) : camera.position.clone().sub(controls.target));
    hit.y = Math.max(hit.y, -M.beam_h * MM + 0.3); go(hit, hit.clone().add(off));
  });
  const tip = document.getElementById("tip");
  renderer.domElement.addEventListener("pointermove", e => {
    if (e.buttons) { tip.style.display = "none"; return; }
    const p = pick(e); hover = p;
    renderer.domElement.style.cursor = p ? "pointer" : "grab";
    if (!p) { tip.style.display = "none"; return; }
    tip.textContent = tipText(p); tip.style.display = "block";
    tip.style.left = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8) + "px"; tip.style.top = (e.clientY + 16) + "px";
  });
  renderer.domElement.addEventListener("pointerleave", () => { tip.style.display = "none"; });
  new ResizeObserver(resize).observe(box); resize();
  loop();
}
function themeColors(floor, grid) {
  const bg = new THREE.Color(cssv("--surface") || "#fcfcfb");
  scene.background = bg;
  const dark = bg.getHSL({}).l < 0.4;
  if (floor) floor.material.color.set(dark ? 0x26262a : 0xf1f0ea);
  if (grid) { grid.material.color.set(dark ? 0xffffff : 0x000000); grid.material.opacity = dark ? 0.10 : 0.12; }
  scene.userData.floor = floor; scene.userData.grid = grid;
}
function resize() {
  const w = box.clientWidth, h = box.clientHeight; if (!w || !h) return;
  renderer.setSize(w, h); lrend.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
}
function setLabelVis() {
  labels.forEach(l => {
    const g = l.userData.gid && GROUP[l.userData.gid];
    const on = showLabels && (l.userData.det ? l.userData.det === det : !det && (g ? secOn(g) && shownG(g) : !only.size || only.has("det") || only.has("stand")));
    l.visible = on; l.element.style.display = on ? "" : "none";
  });
}
let last = performance.now();
function loop() {
  requestAnimationFrame(loop);
  if (!visible) return;
  const now = performance.now(), dt = Math.min(0.05, (now - last) / 1000); last = now;
  if (Math.abs(roll - rollTarget) > 1e-4) {
    roll += Math.sign(rollTarget - roll) * Math.min(Math.abs(rollTarget - roll), dt * 1.6);
    applyRoll(); buildRoutes();
  }
  stepFly(now); stepKeys(dt);
  controls.update(); renderer.render(scene, camera); lrend.render(scene, camera); drawGizmo();
}

// ------------------------------------------------------------------------------------------------ events and API
document.addEventListener("click", e => {
  const t = e.target; let b;
  if (!t.closest || !t.closest("#p-model")) return;
  if (t.closest("[data-m3full]")) { setFull(!full); return; }
  if (t.closest("[data-m3help]")) { toggleHelp(); return; }
  if ((b = t.closest("[data-m3fold]"))) { document.getElementById("p-model").classList.toggle(b.dataset.m3fold === "top" ? "notop" : "nopanel"); syncHud(); requestAnimationFrame(resize); return; }
  if ((b = t.closest("[data-m3roll]"))) { rollTarget = b.dataset.m3roll === "1" ? Math.PI / 2 : 0; renderTop(); return; }
  if ((b = t.closest("[data-m3col]"))) { colorBy = b.dataset.m3col; recolor(); renderTop(); renderPanel(); return; }
  if ((b = t.closest("[data-m3view]"))) { view(b.dataset.m3view); return; }
  if ((b = t.closest("[data-m3det]"))) { det = b.dataset.m3det || null; sel = null; recolor(); renderTop(); renderPanel(); if (det) frameShown(); else view("iso"); return; }
  if ((b = t.closest("[data-m3only]"))) {
    const k = b.dataset.m3only;
    if (!k) only.clear(); else if (e.shiftKey || e.ctrlKey || e.metaKey) { only.has(k) ? only.delete(k) : only.add(k); } else { only.clear(); only.add(k); }
    if (sel && !(sel.route ? shownR(ROUTE[sel.g]) : shownG(GROUP[sel.g]))) sel = null;
    recolor(); renderTop(); renderPanel(); frameShown(); return;
  }
  if ((b = t.closest("[data-m3pick]"))) {
    e.preventDefault(); const [g, a, r] = b.dataset.m3pick.split("|");
    sel = { g, arm: a || null, route: !!r }; recolor(); renderPanel(); zoomTo(sel); return;
  }
  if (t.closest("[data-m3back]")) { sel = null; recolor(); renderPanel(); return; }
  if (t.closest("[data-m3zoom]")) { if (sel) zoomTo(sel); return; }
});
document.addEventListener("input", e => {
  const t = e.target;
  if (t.matches && t.matches("[data-m3explode]")) { explode = +t.value; applyRoll(); buildRoutes(); }
});
document.addEventListener("change", e => {
  const t = e.target; if (!t.closest || !t.closest("#p-model")) return;
  if (t.matches("[data-m3sec]")) { t.checked ? hiddenSec.delete(t.dataset.m3sec) : hiddenSec.add(t.dataset.m3sec); recolor(); computeClear(); renderPanel(); }
  if (t.matches("[data-m3labels]")) { showLabels = t.checked; setLabelVis(); }
  if (t.matches("[data-m3routes]")) { showRoutes = t.checked; buildRoutes(); }
  if (t.matches("[data-m3costup]")) { costUp = t.checked; try { localStorage.setItem("m3costup", costUp ? "1" : "0"); } catch (e) {} recolor(); renderTop(); renderPanel(); }
  if (t.matches("[data-m3person]")) { showPerson = t.checked; try { localStorage.setItem("m3person", showPerson ? "1" : "0"); } catch (e) {} recolor(); }
  if (t.matches("[data-m3faint]")) { faintRest = t.checked; recolor(); }
});
let builtCfg = null;
window.M3 = {
  show() {
    visible = true;
    if (!inited) { init(); builtCfg = cfg; }
    else if (builtCfg !== cfg) { builtCfg = cfg; sel = null; build(); }
    renderTop(); renderPanel(); resize();
    const L = document.getElementById("m3load"); if (L) L.remove();
  },
  hide() { visible = false; held.clear(); setFull(false); const tip = document.getElementById("tip"); if (tip) tip.style.display = "none"; },
  refresh() { if (!inited) return; if (builtCfg !== cfg) { builtCfg = cfg; sel = null; build(); } renderTop(); renderPanel(); },
  panel() { renderPanel(); },
  theme() { if (inited) { themeColors(scene.userData.floor, scene.userData.grid); matCache.clear(); faceMats.clear(); recolor(); } },
  has(id) { return M.groups.some(g => itemsOf(g).includes(id)) || M.routes.some(r => r.items.includes(id)); },
  focusItem(id) {
    const g = M.groups.find(g => inCfg(g) && itemsOf(g).includes(id) && g.frame === "lab") || M.groups.find(g => inCfg(g) && itemsOf(g).includes(id));
    const r = !g && M.routes.find(r => r.items.includes(id));
    if (!g && !r) return;
    const arm = g && !Array.isArray(g.items) ? (g.items.A.includes(id) ? "A" : "B") : g && g.frame === "arm" ? "B" : null;
    sel = g ? { g: g.id, arm, route: false } : { g: r.id, arm: null, route: true };
    dvItem = id; recolor(); renderPanel(); zoomTo(sel);
  },
};
if (tab === "model") M3.show();
