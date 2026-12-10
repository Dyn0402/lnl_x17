"""Mesh every leaf part of the n_TOF apparatus STEP (mechanics/CAD_INVENTORY.md section 2.1) for the 3D viewer.

    ~/.venvs/cq/bin/python mechanics/ntof_apparatus_mesh.py \
        "$WORK_DATA/lnl_x17/cad/ntof_apparatus/X17 x4 22 07 25_2025-10-21.step" "$WORK_DATA/lnl_x17/cad/ntof_apparatus/apparatus_mesh.npz"

Writes positions (float32, mm, the STEP frame), triangle indices (uint32), the offsets of each part and its path of
names. ~5 min, ~6 GB of memory; 8571 parts, 5.4M triangles. mechanics/ntof_apparatus_viewer.py turns it into the page."""
import sys, time, json
import numpy as np
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TopLoc import TopLoc_Location
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool

path, out = sys.argv[1], sys.argv[2]
t0 = time.time()
doc = TDocStd_Document(TCollection_ExtendedString("doc"))
r = STEPCAFControl_Reader(); r.SetNameMode(True); r.ReadFile(path); r.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
print(f"# read in {time.time()-t0:.0f} s", flush=True)


def name(lab):
    a = TDataStd_Name()
    return a.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), a) else "?"


paths, pos, idx, offs = [], [], [], [[0, 0]]
nv = ni = 0


def mesh(shape, p):
    global nv, ni
    BRepMesh_IncrementalMesh(shape, 1.5, False, 0.5, True)
    P_all, I_all, base = [], [], 0
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face_s(ex.Current()); loc = TopLoc_Location()
        T = BRep_Tool.Triangulation_s(f, loc)
        if T is not None and T.NbTriangles():
            tr = loc.Transformation()
            P = np.array([[*T.Node(i).Transformed(tr).Coord()] for i in range(1, T.NbNodes() + 1)])
            I = np.array([T.Triangle(i).Get() for i in range(1, T.NbTriangles() + 1)]) - 1
            if f.Orientation() == TopAbs_REVERSED:
                I = I[:, ::-1]
            P_all.append(P); I_all.append(I + base); base += len(P)
        ex.Next()
    if not P_all:
        return
    P = np.concatenate(P_all).astype(np.float32); I = np.concatenate(I_all).astype(np.uint32)
    pos.append(P); idx.append(I.ravel()); paths.append(p)
    nv += len(P); ni += I.size; offs.append([nv, ni])


def walk(lab, loc, p):
    ref = TDF_Label()
    if st.IsReference_s(lab):
        st.GetReferredShape_s(lab, ref); loc = loc.Multiplied(st.GetLocation_s(lab)); target = ref
    else:
        target = lab
    p = p + [name(lab)]
    kids = TDF_LabelSequence(); st.GetComponents_s(target, kids)
    if kids.Length() == 0:
        mesh(st.GetShape_s(target).Moved(loc), p)
    for i in range(1, kids.Length() + 1):
        walk(kids.Value(i), loc, p)


free = TDF_LabelSequence(); st.GetFreeShapes(free)
kids = TDF_LabelSequence(); st.GetComponents_s(free.Value(1), kids)
for i in range(1, kids.Length() + 1):
    walk(kids.Value(i), TopLoc_Location(), [])
print(f"# meshed {len(paths)} parts, {nv} vertices, {ni // 3} triangles in {time.time()-t0:.0f} s", flush=True)
np.savez(out, pos=np.concatenate(pos), idx=np.concatenate(idx), offs=np.array(offs, np.int64),
         paths=np.array([json.dumps(p) for p in paths]))
