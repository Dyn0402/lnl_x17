"""Draw the n_TOF four-arm apparatus from Pierfrancesco's STEP (received 10 Dec 2026, mechanics/CAD_INVENTORY.md).

Prints the solids of the unnamed loose body (a fragment of the outer profile frame), then draws a 3D view and an end
view, coloured by part (SiPM wall plane, MX17 module, brackets, loose body). Screws, cables and PCB detail are skipped.

    ~/.venvs/cq/bin/python mechanics/ntof_apparatus_cad.py \
        "$WORK_DATA/lnl_x17/cad/ntof_apparatus/X17 x4 22 07 25_2025-10-21.step" mechanics/figures/cad_ntof_apparatus

Needs OCP (the CadQuery venv). Reading the 671 MB STEP takes ~4 min and ~6 GB of memory; meshing and drawing ~10 s.
"""
import sys, time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

path, out = sys.argv[1], sys.argv[2]
t0 = time.time()
doc = TDocStd_Document(TCollection_ExtendedString("doc"))
r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(path); r.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
print(f"# read in {time.time()-t0:.0f} s", flush=True)


def name(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else "?"


def bb(shape):
    b = Bnd_Box(); BRepBndLib.Add_s(shape, b, False)
    return np.array(b.Get())


SKIP = ("screw", "vite", "Screw", "Via", "Cavo", "GFZ", "Geometer", "SOLDER", "PASTE", "SILK", "Symbols", "Pins",
        "Shapes", "K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8", "K9", "JP", "JUMPER", "SC70", "GS", "VDD", "GND", "OUT")
GROUP = {"Modifica_Camera": "SiPM wall plane", "detecteur": "MX17 module", "Staffa": "brackets", "loose": "loose body"}
COL = {"SiPM wall plane": "#9aa5b1", "MX17 module": "#4e79a7", "brackets": "#e8a33d", "loose body": "#59a14f"}
parts = []  # (group, shape)


def walk(lab, loc, group):
    ref = TDF_Label()
    if st.IsReference_s(lab):
        st.GetReferredShape_s(lab, ref); loc = loc.Multiplied(st.GetLocation_s(lab)); target = ref
    else:
        target = lab
    nm = name(lab)
    if any(s in nm for s in SKIP):
        return
    if group is None:
        for k, g in GROUP.items():
            if nm.startswith(k):
                group = g
    kids = TDF_LabelSequence(); st.GetComponents_s(target, kids)
    if kids.Length() == 0:
        parts.append((group or "other", st.GetShape_s(target).Moved(loc), nm))
    for i in range(1, kids.Length() + 1):
        walk(kids.Value(i), loc, group)


free = TDF_LabelSequence(); st.GetFreeShapes(free)
root = free.Value(1)
kids = TDF_LabelSequence(); st.GetComponents_s(root, kids)
for i in range(1, kids.Length() + 1):
    lab = kids.Value(i)
    ref = TDF_Label(); st.GetReferredShape_s(lab, ref)
    nm = name(lab)
    if nm.startswith("X17 x4"):
        walk(lab, TopLoc_Location(), None)
    else:  # the unnamed loose body
        shp = st.GetShape_s(ref).Moved(st.GetLocation_s(lab))
        ex = TopExp_Explorer(shp, TopAbs_SOLID); n = 0
        while ex.More():
            s = ex.Current(); g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g)
            b = bb(s); n += 1
            print(f"loose solid {n}: vol {g.Mass()/1e3:.0f} cm3, min {b[:3].round()} size {(b[3:]-b[:3]).round()}")
            ex.Next()
        nf = 0; ex = TopExp_Explorer(shp, TopAbs_FACE)
        while ex.More():
            nf += 1; ex.Next()
        print(f"loose body: {n} solids, {nf} faces", flush=True)
        parts.append(("loose body", shp, nm))
print(f"# {len(parts)} parts to mesh", flush=True)

tris = {g: [] for g in COL}
tris["other"] = []
for g, shp, nm in parts:
    BRepMesh_IncrementalMesh(shp, 3.0, False, 0.6, True)
    ex = TopExp_Explorer(shp, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face_s(ex.Current()); loc = TopLoc_Location()
        T = BRep_Tool.Triangulation_s(f, loc)
        if T is not None:
            tr = loc.Transformation()
            P = np.array([[*T.Node(i).Transformed(tr).Coord()] for i in range(1, T.NbNodes() + 1)])
            idx = np.array([T.Triangle(i).Get() for i in range(1, T.NbTriangles() + 1)]) - 1
            tris[g].append(P[idx])
        ex.Next()
print(f"# meshed in {time.time()-t0:.0f} s", flush=True)
tris = {g: np.concatenate(v) for g, v in tris.items() if v}


def view(ax, R, title):
    allp, cols, depth = [], [], []
    light = np.array([0.3, 0.4, 0.85]); light /= np.linalg.norm(light)
    for g, T in tris.items():
        Q = T @ R.T
        n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); nn = np.linalg.norm(n, axis=1); nn[nn == 0] = 1
        shade = 0.45 + 0.55 * np.abs((n / nn[:, None]) @ light)
        base = np.array(matplotlib.colors.to_rgb(COL.get(g, "#bbbbbb")))
        allp.append(Q[:, :, :2]); depth.append(Q[:, :, 2].mean(1)); cols.append(shade[:, None] * base)
    P = np.concatenate(allp); D = np.concatenate(depth); C = np.concatenate(cols)
    o = np.argsort(D)
    ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors="none", antialiased=False))
    ax.autoscale(); ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=10)


# end view: look along -x (beam along x): screen = (y, z), depth = x
R_end = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)
# iso: start from the end view, turn about the vertical axis and tilt
a = np.radians(35); e = np.radians(25)
R_iso = np.array([[np.sin(a), np.cos(a), 0], [-np.sin(e) * np.cos(a), np.sin(e) * np.sin(a), np.cos(e)],
                  [np.cos(e) * np.cos(a), -np.cos(e) * np.sin(a), np.sin(e)]])
fig, axs = plt.subplots(1, 2, figsize=(13, 6.5))
view(axs[0], R_iso, "3D view")
view(axs[1], R_end, "End view, along x")
for g, c in COL.items():
    axs[0].plot([], [], "s", color=c, label=g)
axs[0].legend(loc="lower left", fontsize=9, frameon=False)
fig.suptitle("n_TOF X17 apparatus, 4 arms (Pierfrancesco, Shapr3D export 10 Dec 2026; design 21 Oct 2025)\n"
             "box of 4 SiPM wall planes: 650 × 690 × 690 mm (screws, cables and PCB detail not drawn)", fontsize=11)
fig.tight_layout()
fig.savefig(out + ".png", dpi=110)
print(f"# done in {time.time()-t0:.0f} s")
