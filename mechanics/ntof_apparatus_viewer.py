"""Interactive 3D page of the n_TOF apparatus CAD: what the file holds, and what it does not (Dylan, 10 Dec 2026).

    python3 mechanics/ntof_apparatus_viewer.py [mesh.npz] [out.html]

Input: the mesh of every part, from mechanics/ntof_apparatus_mesh.py (default
$WORK_DATA/lnl_x17/cad/ntof_apparatus/apparatus_mesh.npz). Output: one self-contained HTML file (three.js, the mesh and
two EAR2 photos inlined, nothing fetched), default mechanics/out/ntof_apparatus_3d.html, for the notes site.

The 5.4M triangles of the CAD are cut to ~1M: the parts made of thousands of tiny faces (the SiPM boards with their PCB
layers and components, the Samtec connectors, screws and cables) are drawn as their bounding boxes. Everything
structural keeps its real shape.

Frame of the page (mm): the beam is vertical, as at EAR2. Y = x_STEP + 175 (along the beam, 0 = middle of the box),
X = z_STEP - 513 and Z = y_STEP + 1064 (across the beam, 0 = beam axis; the box of wall planes spans +-345 mm).
"""
from __future__ import annotations

import base64
import gzip
import io
import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get("WORK_DATA", Path.home() / "work_data")) / "lnl_x17/cad/ntof_apparatus"
NPZ = Path(sys.argv[1]) if len(sys.argv) > 1 else WORK / "apparatus_mesh.npz"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "out/ntof_apparatus_3d.html"
THREE = Path.home() / "PycharmProjects/dylan-cern-site/js/vendor/three"
PHOTOS = [("planning/model3d_ref/ntof_frame_side_south_20260707.jpg", "EAR2, 7 Jul 2026, from the south side. The tall "
           "aluminium profile frame carries the arms. Arm A is the plate at the top right."),
          ("planning/model3d_ref/ntof_frame_top_view_20260710.jpg", "EAR2, 10 Jul 2026, from above, along the beam."),
          ("planning/model3d_ref/ntof_frame_top_oblique_20260722.jpg", "EAR2, 22 Jul 2026, from above at an angle."),
          ("planning/model3d_ref/ntof_ls_holder_63cm_tape_20260717.jpg", "EAR2, 17 Jul 2026: a liquid-cell holder of Bosch "
           "30 × 30 profile, built on site, with a tape measure (63 cm).")]

Q = 20.0                                  # quantisation: 1/20 mm
X0, Y0, Z0 = -175.0, -1064.0, 513.0       # middle of the box along the beam, beam axis (STEP frame)

# groups: key, label, colour, visible by default, opacity
GROUPS = [
    ("mx17", "MX17 modules", "#4e79a7", True, 1.0),
    ("plates", "SiPM wall: aluminium plates", "#b8c2cc", True, 0.35),
    ("wallframe", "SiPM wall: frame bars", "#6b7785", True, 1.0),
    ("scint", "SiPM wall: scintillator bars", "#9c6ade", True, 1.0),
    ("sipm", "SiPM wall: SiPM boards and holders", "#2ca58d", True, 1.0),
    ("brackets", "Arm brackets (Staffa5, Staffa6)", "#e8a33d", True, 1.0),
    ("loose", "Loose pieces of the outer frame", "#e15759", True, 1.0),
    ("cables", "Cables", "#444444", False, 1.0),
    ("screws", "Screws", "#999999", False, 1.0),
    ("fill", "Filled in by symmetry (not in the file)", "#f28e2b", True, 1.0),
    ("fillplate", "Filled in: a wall plate (not in the file)", "#f28e2b", True, 0.35),
]
GIDX = {g[0]: i for i, g in enumerate(GROUPS)}
SCREW = ("screw", "vite_", "Screw")
BOXED = ("GFZ-30", "Cavo")


def group_of(p):
    leaf = p[-1]
    if not p[0].startswith("X17 x4"):
        return "loose"            # the unnamed body next to the assembly
    top = p[1]
    if any(s in leaf for s in SCREW):
        return "screws"
    if top.startswith("Staffa"):
        return "brackets"
    if top.startswith("detecteur"):
        return "mx17"
    if top.startswith("Modifica_Camera"):
        if leaf == "Cavo":
            return "cables"
        if leaf.startswith("piastra"):
            return "plates"
        if leaf.startswith(("Staffa", "piastrino")):
            return "wallframe"
        if leaf.startswith("Scintillatore"):
            return "scint"
        return "sipm"
    return "mx17"


def box(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    P = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], np.float32)
    I = np.array([0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 2, 3, 7, 2, 7, 6, 1, 2, 6, 1, 6, 5, 3, 0, 4, 3, 4, 7],
                 np.uint32)
    return P, I


def fill_by_symmetry(parts):
    """Dylan, 10 Dec 2026: fill in what the file lacks so that the set-up is the same on all sides.

    The parts are copied by a rotation of 180 degrees about the beam axis, (X, Y, Z) -> (-X, Y, -Z):
    - the two corner posts of the loose body (at the corners +X+Z and -X+Z) go to the two empty corners;
    - in the wall plane on +X, the plate, the frame bar and the 8 scintillator bars that are empty in the file are taken
      from the wall plane on -X. A part is copied only where the +X wall has no part of the same name.
    """
    out = []

    def rot(P):
        return (P * np.array([-1, 1, -1], np.float32)).astype(np.float32)

    for g, l, P, I in parts:
        if g == "loose":
            out.append(("fill", "Corner posts: the loose body turned by 180° about the beam (filled in)", rot(P), I))
    leaf = lambda l: l.split(" / ")[-1]
    centre = lambda P: (P.min(0) + P.max(0)) / 2
    have = [(leaf(l), centre(P)) for g, l, P, I in parts if g in ("plates", "wallframe", "scint") and centre(P)[0] > 250]
    for g, l, P, I in parts:
        if g in ("plates", "wallframe", "scint") and centre(P)[0] < -250:
            R = rot(P)
            c = centre(R)
            if not any(n == leaf(l) and np.abs(c - hc).max() < 5 for n, hc in have):
                out.append(("fillplate" if g == "plates" else "fill", l + " (copied from the -X wall plane, filled in)", R, I))
    print(f"filled in by symmetry: {len(out)} parts")
    return out


def to_page(P):
    """STEP (x, y, z) mm -> page (X, Y, Z) mm."""
    return np.stack([P[:, 2] - Z0, P[:, 0] - X0, P[:, 1] - Y0], axis=1)


def main():
    d = np.load(NPZ)
    pos, idx, offs = d["pos"], d["idx"], d["offs"]
    paths = [json.loads(s) for s in d["paths"]]
    parts = []        # (group, label, P_page, I)
    board = None      # current SiPM board being merged: [label, first leaf path, lo, hi]

    def flush_board():
        nonlocal board
        if board:
            P, I = box(board[2], board[3])
            parts.append(("sipm", board[0], P, I))
        board = None

    for k, p in enumerate(paths):
        v0, i0 = offs[k]
        v1, i1 = offs[k + 1]
        P = to_page(pos[v0:v1].astype(np.float64)).astype(np.float32)
        I = idx[i0:i1]
        lo, hi = P.min(0), P.max(0)
        bi = next((j for j, s in enumerate(p) if s.startswith("sipm_citiroc")), None)
        if bi is not None:
            if board is None or p == board[1]:
                flush_board()
                board = [" / ".join(p[1:bi + 1]) + " (drawn as a box)", p, lo, hi]
            else:
                board[2], board[3] = np.minimum(board[2], lo), np.maximum(board[3], hi)
            continue
        flush_board()
        g = group_of(p)
        label = " / ".join(p[1:]) if p[0].startswith("X17 x4") else "Unnamed loose body next to the assembly: 3 solids"
        if g in ("screws", "cables") or any(p[-1].startswith(b) for b in BOXED):
            P, I = box(lo, hi)
            label += " (drawn as a box)"
        parts.append((g, label, P, I))
    flush_board()

    parts += fill_by_symmetry(parts)
    labels = sorted({l for _, l, _, _ in parts})
    lidx = {l: i for i, l in enumerate(labels)}
    blobs, header = [], {"groups": [], "labels": labels, "q": Q}
    off = 0
    for gk, glabel, col, vis, op in GROUPS:
        gp = [x for x in parts if x[0] == gk]
        if not gp:
            continue
        Ps, Is, rec, nv, nt = [], [], [], 0, 0
        bb = []
        for _, l, P, I in gp:
            Ps.append(P)
            Is.append(I + nv)
            rec += [nt, len(I) // 3, lidx[l]]
            bb.append(np.concatenate([P.min(0), P.max(0)]))
            nv += len(P)
            nt += len(I) // 3
        Pq = np.round(np.concatenate(Ps) * Q).astype(np.int16)
        I = np.concatenate(Is).astype(np.uint32)
        R = np.array(rec, np.uint32)
        B = np.round(np.array(bb)).astype(np.int16)
        ent = {"key": gk, "label": glabel, "color": col, "visible": vis, "opacity": op, "nparts": len(gp),
               "ntri": int(nt), "nvert": int(nv)}
        for name, arr in (("pos", Pq), ("idx", I), ("parts", R), ("bbox", B)):
            pad = (-off) % 4
            if pad:
                blobs.append(b"\0" * pad)
                off += pad
            ent[name] = [off, int(arr.size)]
            blobs.append(arr.tobytes())
            off += arr.nbytes
        header["groups"].append(ent)
        print(f"{glabel:40s} {len(gp):5d} parts {nt:8d} triangles")
    raw = b"".join(blobs)
    print(f"total {sum(g['ntri'] for g in header['groups'])} triangles, {len(raw) / 1e6:.1f} MB raw")

    def gzb64(b):
        return base64.b64encode(gzip.compress(b, 9)).decode()

    mesh_b64 = gzb64(raw)
    three_b64 = gzb64((THREE / "three.module.js").read_bytes())
    orbit_b64 = gzb64((THREE / "addons/controls/OrbitControls.js").read_bytes())
    photos = []
    for rel, cap in PHOTOS:
        im = Image.open(HERE.parent / rel)
        im.thumbnail((1100, 1100))
        buf = io.BytesIO()
        im.convert("RGB").save(buf, "JPEG", quality=72)
        photos.append((base64.b64encode(buf.getvalue()).decode(), cap))
    print(f"mesh {len(mesh_b64) / 1e6:.1f} MB, three {len(three_b64) / 1e6:.2f} MB, photos "
          f"{sum(len(p) for p, _ in photos) / 1e6:.2f} MB (base64)")

    html = TEMPLATE
    photo_html = "\n".join(f'<figure><img src="data:image/jpeg;base64,{b}" alt=""><figcaption>{c}</figcaption></figure>'
                           for b, c in photos)
    for k, v in {"%%HEADER%%": json.dumps(header), "%%MESH%%": mesh_b64, "%%THREE%%": three_b64,
                 "%%ORBIT%%": orbit_b64, "%%PHOTOS%%": photo_html}.items():
        html = html.replace(k, v)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html)
    print(f"wrote {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")


TEMPLATE = r"""<!--note
tags: x17, lnl, mechanics
-->
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>n_TOF X17 apparatus in 3D: what the CAD holds</title>
<meta name="description" content="Pierfrancesco's CAD of the four n_TOF arms (received 10 Dec 2026) in 3D, with what is not in it: the outer profile frame.">
<style>
:root { color-scheme: light; --ink: #1d232a; --mute: #5b6670; --line: #d9dee3; --bg: #f6f7f8; }
* { box-sizing: border-box; }
body { margin: 0; font: 15px/1.5 system-ui, -apple-system, "Segoe UI", sans-serif; color: var(--ink); background: #fff; }
header { padding: 14px 20px 6px; }
h1 { font-size: 20px; margin: 0 0 4px; }
header p { margin: 0; color: var(--mute); max-width: 75em; }
.wrap { display: grid; grid-template-columns: minmax(0, 1fr) 340px; gap: 0; border-top: 1px solid var(--line);
        border-bottom: 1px solid var(--line); }
#view { position: relative; height: min(78vh, 820px); background: linear-gradient(#fdfdfd, #e9edf1); }
#view canvas { display: block; }
#loading { position: absolute; inset: 0; display: grid; place-items: center; color: var(--mute); }
#views { position: absolute; left: 10px; top: 10px; display: flex; gap: 6px; flex-wrap: wrap; }
#views button { font: inherit; font-size: 13px; padding: 3px 9px; border: 1px solid var(--line); border-radius: 4px;
                background: #fff; cursor: pointer; }
#hint { position: absolute; left: 10px; bottom: 8px; font-size: 12px; color: var(--mute); }
aside { padding: 12px 16px; background: var(--bg); border-left: 1px solid var(--line); overflow: auto;
        height: min(78vh, 820px); font-size: 14px; }
aside h2 { font-size: 13px; text-transform: uppercase; letter-spacing: .04em; color: var(--mute); margin: 14px 0 6px; }
aside h2:first-child { margin-top: 0; }
label.g { display: flex; align-items: center; gap: 7px; margin: 3px 0; cursor: pointer; }
.sw { width: 13px; height: 13px; border-radius: 2px; flex: none; }
.ghost { border: 2px dashed; background: transparent !important; }
.n { color: var(--mute); font-size: 12px; margin-left: auto; }
#pick { background: #fff; border: 1px solid var(--line); border-radius: 4px; padding: 8px; min-height: 3em;
        word-break: break-word; }
input[type=range] { width: 100%; }
section.txt { max-width: 62em; padding: 6px 20px 10px; }
section.txt h2 { font-size: 17px; margin: 18px 0 6px; }
.photos { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 14px; padding: 0 20px 30px; }
.photos img { width: 100%; border-radius: 4px; }
figure { margin: 0; } figcaption { font-size: 13px; color: var(--mute); }
@media (max-width: 860px) { .wrap { grid-template-columns: 1fr; } aside { height: auto; border-left: 0; } }
</style>
</head>
<body>
<header>
<h1>The n_TOF X17 apparatus in 3D: what the CAD holds, and what it does not</h1>
<p>10 December 2026. Pierfrancesco's CAD of the four arms (<code>X17 x4 22 07 25_2025-10-21.step</code>, Shapr3D, parts
dated October 2025), drawn as it is in the file. The beam is vertical, as at EAR2. The <b>orange</b> parts are not in the
file: we filled them in by symmetry, so that the set-up is the same on all sides (section 2).</p>
</header>
<div class="wrap">
  <div id="view"><div id="loading">Loading the model (~1M triangles)…</div>
    <div id="views"><button data-v="iso">3D</button><button data-v="beam">Along the beam</button>
      <button data-v="side">From the side</button><button data-v="fit">Reset</button></div>
    <div id="hint">Drag to turn, right-drag to move, scroll to zoom. Click a part to see its name.</div></div>
  <aside>
    <h2>In the file</h2><div id="groups"></div>
    <label style="display:block;margin-top:6px">Opacity of the wall plates
      <input id="plateop" type="range" min="0" max="1" step="0.05" value="0.35"></label>
    <h2>Other guesses (dashed)</h2>
    <label class="g"><input type="checkbox" id="g_posts"><span class="sw ghost" style="border-color:#e15759"></span>
      <span>Corner posts at the two empty corners (the old dashed guess; now filled in, orange)</span></label>
    <label class="g"><input type="checkbox" id="g_est"><span class="sw ghost" style="border-color:#7a3db8"></span>
      <span>Our photo estimate of the frame (ntof_frame.py: 800 mm cube, 40 mm profile)</span></label>
    <label class="g"><input type="checkbox" id="g_beam" checked><span class="sw" style="background:#1f77b4"></span>
      Beam axis</label>
    <h2>Selected part</h2><div id="pick">Click a part.</div>
  </aside>
</div>
<section class="txt">
<h2>1. What the file holds</h2>
<p>The file holds the four arms of the n_TOF set-up. Each arm is a SiPM wall plane with one MX17 module inside it. A
SiPM wall plane is two aluminium plates, a frame of bars, and ten modules of three scintillator bars with their SiPM
boards. The four wall planes bolt together into a square box with the corner brackets (Staffa5 and Staffa6). The box is
650 mm long along the beam and 690 × 690 mm across. The windows of the four modules are at 205 mm from the beam axis.</p>
<p>Each wall plane has 20 scintillator bars of 25 × 3 × 500 mm, along the beam. One wall plane is incomplete in the
file: in the wall plane on +X, one of the two plates, one frame bar and 8 of the 20 bars are empty shapes. This is
probably a problem of the export, not of the set-up.</p>
<p>The SiPM boards, the connectors, the screws and the cables are drawn as boxes, so that the page stays light. Their
size and position are those of the file.</p>
<h2>2. What is missing</h2>
<p>The outer aluminium profile frame of the photos below is not in the file. The only pieces of it are an unnamed
loose body of three solids (red). They form two corner posts. The first post has a 55 × 55 mm section and comes in two
pieces, 618 mm and 170 mm long. It sits in the gap between two wall planes, 284 to 339 mm from the beam on both axes,
and it runs 783 mm along the beam, from 490 mm below the middle of the box to 293 mm above it. The second post, at the
next corner, is 800 mm long and has a foot at its lower end. The other two corners have no post.</p>
<p><b>Filled in (orange).</b> The file is not the same on all sides, and the real set-up was. We therefore fill in the
missing parts by turning real parts of the file by 180° about the beam axis. The two corner posts go to the two empty
corners. In the +X wall plane, the empty plate, frame bar and 8 bars are copied from the -X wall plane. The orange parts
are therefore our guess, not Pierfrancesco's drawing. Untick them to see the file alone.</p>
<p>This suggests that the frame around the arms has posts in the corners of the wall planes, about 0.8 m long along the
beam. If so, the posts sit inside 345 mm from the beam, and not at 400 mm as our photo estimate assumes. The orange posts
at the two empty corners show this guess. However, the photos show a taller frame that reaches the floor. Its legs, its
cross members and the liquid-cell holders of June 2026 are not in the file either. We therefore still need the frame's
drawing from Pierfrancesco, or a tape measure at EAR2.</p>
<h2>3. The holders of the liquid cells and plastics: no model</h2>
<p>For the run of July 2026, holders for the liquid cells and the plastic paddles were added on the outside of the
frame. No model of these holders exists. Stephan and Timoté built them at CERN on 29–30 June 2026 from Bosch 30 × 30
profile, cut and drilled in the workshop, as a "lego" assembly. The only record is the order of 22 June 2026 (New
Ingenia offer OC26-0450): 8 × 800 mm, 16 × 600 mm, 16 × 200 mm and 2 × 2 m of profile, with brackets and nuts. Timoté's
3D clamps of 25 June were printed but not used, because the cans had to be mounted one vertical and one horizontal (the
expansion volume). The photos below, and the tape-measured holder photo of 17 July, are therefore all we have.</p>
<h2>4. The photos</h2>
</section>
<div class="photos">
%%PHOTOS%%
</div>
<script type="application/json" id="hdr">%%HEADER%%</script>
<script type="text/plain" id="mesh">%%MESH%%</script>
<script type="text/plain" id="three">%%THREE%%</script>
<script type="text/plain" id="orbit">%%ORBIT%%</script>
<script>
(async () => {
  const bytes = async id => (await fetch("data:application/octet-stream;base64," +
      document.getElementById(id).textContent.trim())).body.pipeThrough(new DecompressionStream("gzip"));
  const buf = async id => await new Response(await bytes(id)).arrayBuffer();
  const text = async id => await new Response(await bytes(id)).text();
  const threeURL = URL.createObjectURL(new Blob([await text("three")], { type: "text/javascript" }));
  const orbitSrc = (await text("orbit")).replace(/from\s+['"]three['"]/g, `from '${threeURL}'`);
  const orbitURL = URL.createObjectURL(new Blob([orbitSrc], { type: "text/javascript" }));
  const THREE = await import(threeURL);
  const { OrbitControls } = await import(orbitURL);
  const H = JSON.parse(document.getElementById("hdr").textContent);
  const B = await buf("mesh");

  const view = document.getElementById("view");
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  view.prepend(renderer.domElement);
  document.getElementById("loading").remove();
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, 1, 10, 30000);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8f96, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 1.6);
  camera.add(sun); sun.position.set(0.4, 0.8, 0.3); scene.add(camera);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;

  const meshes = {};
  for (const g of H.groups) {
    const pos = new Int16Array(B, g.pos[0], g.pos[1]);
    const geo = new THREE.BufferGeometry();
    const pa = new Float32Array(pos.length);
    for (let i = 0; i < pos.length; i++) pa[i] = pos[i] / H.q;
    geo.setAttribute("position", new THREE.BufferAttribute(pa, 3));
    geo.setIndex(new THREE.BufferAttribute(new Uint32Array(B, g.idx[0], g.idx[1]), 1));
    const mat = new THREE.MeshStandardMaterial({ color: g.color, flatShading: true, side: THREE.DoubleSide,
      metalness: 0.1, roughness: 0.75, transparent: g.opacity < 1, opacity: g.opacity, depthWrite: g.opacity >= 1 });
    const m = new THREE.Mesh(geo, mat);
    m.visible = g.visible; m.userData = { g, parts: new Uint32Array(B, g.parts[0], g.parts[1]),
      bbox: new Int16Array(B, g.bbox[0], g.bbox[1]) };
    if (g.opacity < 1) m.renderOrder = 2;
    scene.add(m); meshes[g.key] = m;
    const row = document.createElement("label"); row.className = "g";
    row.innerHTML = `<input type="checkbox" ${g.visible ? "checked" : ""}><span class="sw" style="background:${g.color}"></span>` +
      `${g.label}<span class="n">${g.nparts}</span>`;
    row.querySelector("input").onchange = e => { m.visible = e.target.checked; };
    document.getElementById("groups").append(row);
  }
  document.getElementById("plateop").oninput = e => {
    const o = +e.target.value;
    for (const m of [meshes.plates, meshes.fillplate]) { if (!m) continue;
      m.material.opacity = o; m.material.transparent = o < 1; m.material.depthWrite = o >= 1; m.material.needsUpdate = true; }
  };

  // what is not in the file: dashed outlines of boxes
  function ghostBox(lo, hi, color, parent) {
    const geo = new THREE.BoxGeometry(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
    const c = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2];
    const fill = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.12, depthWrite: false }));
    const edges = new THREE.LineSegments(new THREE.EdgesGeometry(geo), new THREE.LineDashedMaterial({ color, dashSize: 12, gapSize: 8 }));
    edges.computeLineDistances();
    fill.position.set(...c); edges.position.set(...c); parent.add(fill, edges);
  }
  const posts = new THREE.Group(), est = new THREE.Group();
  for (const [sx, sz] of [[1, -1], [-1, -1]]) {
    const a = [284 * sx, 339 * sx].sort((u, v) => u - v), b = [284 * sz, 339 * sz].sort((u, v) => u - v);
    ghostBox([a[0], -490, b[0]], [a[1], 293, b[1]], 0xe15759, posts);
  }
  { // ntof_frame.py: CUBE_S = 800 outer, CUBE_P = 40, CUBE_L = 800 (ESTIMATE)
    const S = 400, P = 40, L = 400;
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
      const x = sx > 0 ? [S - P, S] : [-S, -S + P], z = sz > 0 ? [S - P, S] : [-S, -S + P];
      ghostBox([x[0], -L, z[0]], [x[1], L, z[1]], 0x7a3db8, est);
      for (const sy of [-1, 1]) {
        const y = sy > 0 ? [L - P, L] : [-L, -L + P];
        ghostBox([-S + P, y[0], z[0]], [S - P, y[1], z[1]], 0x7a3db8, est);
        ghostBox([x[0], y[0], -S + P], [x[1], y[1], S - P], 0x7a3db8, est);
      }
    }
  }
  est.visible = false; posts.visible = false;
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(4, 4, 1600, 16), new THREE.MeshBasicMaterial({ color: 0x1f77b4 }));
  scene.add(posts, est, beam);
  document.getElementById("g_posts").onchange = e => posts.visible = e.target.checked;
  document.getElementById("g_est").onchange = e => est.visible = e.target.checked;
  document.getElementById("g_beam").onchange = e => beam.visible = e.target.checked;

  // camera presets
  const target = new THREE.Vector3(0, -40, 0);
  function setView(v) {
    const d = 2300;
    const dir = { iso: [1, 0.55, 1.25], beam: [0, 1, 0.0005], side: [0, 0.12, 1], fit: [1, 0.55, 1.25] }[v];
    camera.position.copy(new THREE.Vector3(...dir).normalize().multiplyScalar(d).add(target));
    controls.target.copy(target); controls.update();
  }
  document.querySelectorAll("#views button").forEach(b => b.onclick = () => setView(b.dataset.v));
  setView("iso");

  // picking
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), pickEl = document.getElementById("pick");
  const hl = new THREE.Box3Helper(new THREE.Box3(), 0xffcc00); hl.visible = false; scene.add(hl);
  let down = null;
  renderer.domElement.addEventListener("pointerdown", e => down = [e.clientX, e.clientY]);
  renderer.domElement.addEventListener("pointerup", e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 4) return;
    const r = renderer.domElement.getBoundingClientRect();
    ndc.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(Object.values(meshes).filter(m => m.visible), false)[0];
    if (!hit) { pickEl.textContent = "Click a part."; hl.visible = false; return; }
    const { g, parts, bbox } = hit.object.userData;
    let lo = 0, hi = parts.length / 3 - 1;
    while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (parts[mid * 3] <= hit.faceIndex) lo = mid; else hi = mid - 1; }
    const b = bbox.subarray(lo * 6, lo * 6 + 6);
    hl.box.min.set(b[0], b[1], b[2]); hl.box.max.set(b[3], b[4], b[5]); hl.visible = true;
    const size = [b[3] - b[0], b[4] - b[1], b[5] - b[2]];
    pickEl.innerHTML = `<b>${H.labels[parts[lo * 3 + 2]]}</b><br><span style="color:#5b6670">${g.label}</span><br>` +
      `Size: ${size[0]} × ${size[1]} × ${size[2]} mm (across, along the beam, across).<br>` +
      `Along the beam: ${b[1]} to ${b[4]} mm from the middle of the box.`;
  });

  function resize() {
    const w = view.clientWidth, h = view.clientHeight;
    renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  addEventListener("resize", resize); resize();
  renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });
})().catch(e => { document.getElementById("loading").textContent = "Could not load the model: " + e; console.error(e); });
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
