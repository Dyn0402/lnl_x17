"""The Micromegas module of the 3D model, meshed from the CEA CAD (Dylan, budget notes of 7 Dec 2026: "a realistic 3D model").

    ~/.venvs/cq/bin/python planning/mx17_cad_mesh.py [step]   # needs OCP (the CadQuery venv); ~10 s

Reads the v1.3 module STEP (Timoté Dannely-Lamborion, CEA, 5 Jun 2026; mechanics/CAD_INVENTORY.md; master copy on EOS
/eos/experiment/ntof/data/x17/cad/mx17_module/, working copy $WORK_DATA/lnl_x17/cad/mx17_module/) and writes
  site/assets/mx17_module.bin      every part triangulated, in the arm frame of planning/model3d.py
  planning/out/mx17_mesh.json      its index (model3d.py puts it in model3d.json; site/model3d.js reads both)

The page draws this mesh in place of the box model of the chamber (model3d.py groups "mm" and "m1"); the boxes stay for
the clearance check and are drawn if the file cannot be loaded. Frame: the STEP has the window on +z (z = 307.96 mm) and
the active-area axis at (x, y) = (-189.6, -1079.5) (MX17_Geant design/GEOMETRY_FROM_CAD.md). As in
mechanics/stand_reuse.py, module x runs along the beam (arm z), module y across the arm (arm t), and the window faces the
beam. Stored per vertex: (dr, t, z) in mm, dr = depth behind the window face, so that r = R0 + dr in model3d.py.

The four Samtec GFZ connectors (325k triangles of pins) are drawn as their bounding boxes, and the two O-rings, which sit
inside the frame and are never seen, are left out.

The Rohacell's 36 screw holes in the STEP are shifted by -30 mm in x and y against the readout board's (and the support
plate's) 32 M4 holes, so that one row on two sides falls ~16 mm inside the active area (Dylan, budget notes of 8 Dec: "some
holes in the rohacell that I don't think should exist in the active area"). The real sheet has its holes on the screws: the
Rohacell is redrawn here as its 470 x 470 x 5 mm sheet with the 4.2 mm holes moved by +30 mm onto the board's holes.
"""
from __future__ import annotations

import json
import os
import struct
import sys
from pathlib import Path

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.Bnd import Bnd_Box
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDF import TDF_Label, TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED, TopAbs_WIRE
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_DocumentTool

ROOT = Path(__file__).resolve().parents[1]
STEP = os.path.join(os.environ.get("WORK_DATA", "/media/ucla/work"), "lnl_x17", "cad", "mx17_module", "MX17 2026 v1.3 05 06 2026.stp")
X0, Y0, ZW = -189.6, -1079.5, 307.96          # active-area axis and window face in the STEP
Q = 0.02                                       # mm per int16 step: +-655 mm

# part name (start) -> (model3d.py group, look of the page's LOOK table, what it is)
PARTS = [
    ("Mylar window", "mm", "window", "60 µm aluminised Mylar window, glued on the flange"),
    ("window flange", "mm", "alu", "window flange, Al, 5 mm"),
    ("Kapton drift", "mm", "kapton", "Kapton drift cathode"),
    ("Alu gas flange", "mm", "alu", "gas frame, Al, 30 mm: the drift gap"),
    ("drift field PCB", "mm", "pcb", "field-cage PCBs"),
    ("PCB readout", "mm", "pcb", "readout board, 470 × 470 × 1.7 mm"),
    ("rohacell", "mm", "foam", "Rohacell, 5 mm (holes moved onto the board's screw holes)"),
    ("Alu detector support", "mm", "alu", "support plate, Al, 8 mm, 402 mm window"),
    ("multi M1 PCB", "m1", "pcb2", "M1 multiplexing cards"),
    ("GFZ", "m1", "dark", "Samtec GFZ connectors (boxes)"),
    ("3D print boitier SHV", "mm", "print", "printed SHV box"),
    ("3D print HV cover", "mm", "print", "printed HV cover"),
    ("SHV connector", "mm", "steel", "SHV connectors"),
    ("entry gas", "mm", "steel", "gas inlet and outlet"),
    ("Geometer target", "mm", "steel", "survey targets"),
    ("Hexagon", "mm", "steel", "screws"),
    ("Slotted", "mm", "steel", "screws"),
    ("window pcb ground contact", "mm", "copper", "window ground contact"),
    ("joint", None, None, "O-rings (hidden, left out)"),
]


def part_of(name):
    for p in PARTS:
        if name.startswith(p[0]):
            return p
    raise KeyError(name)


def to_arm(P):
    """STEP (x, y, z) -> (dr, t, z_arm)."""
    return np.c_[ZW - P[:, 2], P[:, 1] - Y0, P[:, 0] - X0]


def box_tris(lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]
    V, I = [], []
    for q in quads:          # separate vertices per face, so that the page's normals stay flat
        b = len(V)
        V += [v[k] for k in q]
        I += [b, b + 1, b + 2, b, b + 2, b + 3]
    return np.array(V, float), np.array(I, np.int64)


ROH_SHIFT = 30.0     # mm: the STEP's Rohacell holes sit at (board hole - 30, board hole - 30)


def fix_rohacell(shp):
    """The Rohacell sheet with its holes moved by +ROH_SHIFT in x and y, onto the readout board's screw holes."""
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
    from OCP.BRepTools import BRepTools
    from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
    bb = Bnd_Box()
    BRepBndLib.Add_s(shp, bb)
    x0, y0, z0, x1, y1, z1 = bb.Get()
    tol = bb.GetGap()
    x0, y0, z0, x1, y1, z1 = x0 + tol, y0 + tol, z0 + tol, x1 - tol, y1 - tol, z1 - tol
    holes = []
    ex = TopExp_Explorer(shp, TopAbs_FACE)
    best = None
    while ex.More():                     # the big flat face: its inner wires are the holes
        f = TopoDS.Face_s(ex.Current())
        b = Bnd_Box()
        BRepBndLib.Add_s(f, b)
        a = b.Get()
        if a[3] - a[0] > 400 and a[4] - a[1] > 400 and a[5] - a[2] < 1:
            best = f
            break
        ex.Next()
    outer = BRepTools.OuterWire_s(best)
    w = TopExp_Explorer(best, TopAbs_WIRE)
    while w.More():
        if not w.Current().IsSame(outer):
            b = Bnd_Box()
            BRepBndLib.Add_s(w.Current(), b)
            a = b.Get()
            holes.append(((a[0] + a[3]) / 2 + ROH_SHIFT, (a[1] + a[4]) / 2 + ROH_SHIFT, (a[3] - a[0]) / 2))
        w.Next()
    assert len(holes) == 36, len(holes)
    out = BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape()
    for x, y, r in holes:
        cyl = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, z0 - 1), gp_Dir(0, 0, 1)), r, z1 - z0 + 2).Shape()
        out = BRepAlgoAPI_Cut(out, cyl).Shape()
    return out


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else STEP
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    rd = STEPCAFControl_Reader()
    rd.SetNameMode(True)
    assert rd.ReadFile(path) == 1, path
    rd.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

    def name(l):
        a = TDataStd_Name()
        return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), a) else "?"

    inst = []

    def walk(l, loc):
        if st.IsReference_s(l):
            ref = TDF_Label()
            st.GetReferredShape_s(l, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(l)))
            return
        if st.IsAssembly_s(l):
            ch = TDF_LabelSequence()
            st.GetComponents_s(l, ch)
            for i in range(1, ch.Length() + 1):
                walk(ch.Value(i), loc)
            return
        inst.append((name(l), st.GetShape_s(l).Moved(loc)))

    fr = TDF_LabelSequence()
    st.GetFreeShapes(fr)
    for i in range(1, fr.Length() + 1):
        walk(fr.Value(i), TopLoc_Location())

    buckets = {}   # (group, look) -> [V list, I list, nverts, parts]
    for nm, shp in inst:
        _, g, look, what = part_of(nm)
        if g is None:
            continue
        key = (g, look)
        B = buckets.setdefault(key, [[], [], 0, set()])
        B[3].add(what)
        if nm.startswith("GFZ"):
            bb = Bnd_Box()
            BRepBndLib.AddOptimal_s(shp, bb, False, False)
            x0, y0, z0, x1, y1, z1 = bb.Get()
            V, I = box_tris(*[to_arm(np.array([[x0, y0, z0], [x1, y1, z1]]))[k] for k in (0, 1)])
            lo, hi = np.minimum(V.min(0), V.max(0)), np.maximum(V.min(0), V.max(0))
            V, I = box_tris(lo, hi)
            B[0].append(V)
            B[1].append(I + B[2])
            B[2] += len(V)
            continue
        if nm.startswith("rohacell"):
            shp = fix_rohacell(shp)
        small = look in ("steel", "copper", "print")      # screws, connectors, targets: coarse is enough at the page's scale
        BRepMesh_IncrementalMesh(shp, 0.6 if small else 0.4, False, 1.2 if small else 0.7, True)
        ex = TopExp_Explorer(shp, TopAbs_FACE)
        while ex.More():
            f = TopoDS.Face_s(ex.Current())
            L = TopLoc_Location()
            tri = BRep_Tool.Triangulation_s(f, L)
            if tri is not None:
                tr = L.Transformation()
                P = np.empty((tri.NbNodes(), 3))
                for k in range(1, tri.NbNodes() + 1):
                    p = tri.Node(k).Transformed(tr)
                    P[k - 1] = (p.X(), p.Y(), p.Z())
                T = np.empty((tri.NbTriangles(), 3), np.int64)
                for k in range(1, tri.NbTriangles() + 1):
                    T[k - 1] = tri.Triangle(k).Get()
                T -= 1
                if f.Orientation() == TopAbs_REVERSED:
                    T = T[:, ::-1]
                V = to_arm(P)
                # the arm frame (dr, t, z) is left-handed against the STEP (x, y, z): flip the winding back
                T = T[:, ::-1]
                B[0].append(V)
                B[1].append(T.ravel() + B[2])
                B[2] += len(V)
            ex.Next()

    out_bin = ROOT / "site" / "assets" / "mx17_module.bin"
    out_bin.parent.mkdir(parents=True, exist_ok=True)
    index, blob = [], bytearray()
    for (g, look), (Vs, Is, nv, what) in sorted(buckets.items()):
        V = np.concatenate(Vs)
        I = np.concatenate(Is)
        q = np.round(V / Q)
        assert np.abs(q).max() < 32767, (g, look)
        it = "u16" if nv < 65536 else "u32"
        vb = q.astype("<i2").tobytes()
        ib = I.astype("<u2" if it == "u16" else "<u4").tobytes()
        voff = len(blob)
        blob += vb
        blob += b"\0" * (-len(blob) % 4)
        ioff = len(blob)
        blob += ib
        blob += b"\0" * (-len(blob) % 4)
        index.append(dict(g=g, m=look, nv=int(nv), ni=int(len(I)), voff=voff, ioff=ioff, it=it, parts=sorted(what)))
        print(f"{g:3s} {look:7s} {nv:7d} vertices {len(I) // 3:7d} triangles  {', '.join(sorted(what))}")
    out_bin.write_bytes(bytes(blob))
    meta = dict(file="mx17_module.bin", q=Q, frame="(dr, t, z) mm, dr behind the window face; int16 x q", buckets=index,
                source="CEA v1.3 STEP 'MX17 2026 v1.3 05 06 2026.stp' (Timoté Dannely-Lamborion, 5 Jun 2026)",
                bytes=len(blob), triangles=int(sum(b["ni"] for b in index) // 3))
    (ROOT / "planning" / "out" / "mx17_mesh.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{meta['triangles']} triangles, {len(blob) / 1e3:.0f} kB -> {out_bin}")


if __name__ == "__main__":
    main()
