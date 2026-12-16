#!/usr/bin/env python3
"""
lnl_merge_layers.py (lnl_x17 TAU3, 2026-12-16) = r12/lnl_merge_cell.py + the layer truth of ly_reduce.py
(parts_ly/ next to parts_lnl/, joined on eventID): every ly_reduce per-event array is kept for the selected rows
as ly_<key> (per-arm arrays a_* for the pair arms as ly1_<key>, ly2_<key>), and the conversion counters
cv_n/cv_w/cv_w2 are summed into cnt_cv_*.

lnl_merge.py -- lnl_reduce parts of one sample -> compact two-arm table.

    python3 lnl_merge.py <parts/*.npz> -o <sample>_sel.npz

Data-like selection, the same for pairs, γ lines and cosmics:
  an arm is "ok" if it has a trigger leg (SiPM AND plastic, ill_pairs) and a
  Micromegas segment (dominant track, >= 3 steps) whose charge centroid lies in
  the active area (|along beam| < 180 mm, |transverse - pinwheel shift| < 199.7 mm).
  Events with >= 2 ok arms are kept; the two arms with the most scintillator
  energy are the pair.

Kept per event: truth (type, W or E_γ, θ, lepton KE), the reconstructed opening
angle from the assumed vertex (0,0,0) to the two MM charge centroids (reco_c),
the same with the truth first hits (reco_first, pairs only), the two arms'
segments (c_dom, d_dom, fdom, n_dom) for the pointing / collinearity cuts,
and the calorimetry (E_sipm, E_plast, E_ls of the two arms, summed and per arm
(E_*_a, sel_v3), E of all arms).
counts: n_generated; per-arm leg singles; MM-geometry acceptance (pairs).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

HALF_ALONG, HALF_TRANS = 180.0, 199.7
#: transverse pinwheel offset of each arm's MM centre, mm (geometry log:
#: arm front faces at (20.4,0,1.55) (-20.4,0,-1.575) (-1.635,0,20.45) (1.73,0,-20.45) cm)
SHIFT = np.array([15.5, -15.75, -16.35, 17.3])
TRANS_AX = np.array([2, 2, 0, 0])          # arms 0/1 sit at ±x (transverse = z), 2/3 at ±z
# lnl_x17 two-arm study (2026-11-19): arms rotated about the beam (+y) by ARM_PHI="p0,p1,p2,p3" deg (MX17_Full_Geant
# lnl_twoarm --arm-phi; G4 rotateY: +z turns toward +x).  The active area is then measured along each arm's own
# rotated u axis from its rotated (pinwheel-shifted) MM centre.  ARM_PHI unset or all 0: identical to lnl_merge.py.
import os as _os
ARM_PHI = np.array([float(x) for x in _os.environ.get("ARM_PHI", "0,0,0,0").split(",")])
_F0 = np.array([[204.0, 0, 15.5], [-204.0, 0, -15.75], [-16.35, 0, 204.5], [17.3, 0, -204.5]])   # armFront, mm
_U0 = np.array([[0, 0, -1.0], [0, 0, 1.0], [1.0, 0, 0], [-1.0, 0, 0]])


def _roty(v, deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c])


ARM_F = np.array([_roty(_F0[k], ARM_PHI[k]) for k in range(4)])
ARM_U = np.array([_roty(_U0[k], ARM_PHI[k]) for k in range(4)])


def _ang(a, b):
    c = (a * b).sum(-1) / (np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1))
    return np.degrees(np.arccos(np.clip(c, -1, 1)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("parts", nargs="+")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    R, ngen, GC, CV = {}, 0, {}, {}
    have_t = all((Path(p).parent.parent / "parts_time" / Path(p).name).exists() for p in a.parts)
    for p in a.parts:
        z = np.load(p)
        ngen += int(z["n_generated"].sum())
        for k in z.files:
            if k == "gcnt_vol":                   # lnl_first.py: generated events per first-interaction volume
                for v, n in zip(z["gcnt_vol"], z["gcnt_n"]):
                    GC[str(v)] = GC.get(str(v), 0) + int(n)
            elif k not in ("n_generated", "gcnt_n"):
                R.setdefault(k, []).append(z[k])
        if have_t:                        # lnl_time.py: earliest scintillator time per arm
            T = np.load(Path(p).parent.parent / "parts_time" / Path(p).name)
            ev = z["eventID"]
            i = np.clip(np.searchsorted(T["ev"], ev), 0, max(len(T["ev"]) - 1, 0))
            hit = (T["ev"][i] == ev) if len(T["ev"]) else np.zeros(len(ev), bool)
            for k in ("t_sipm", "t_plast"):
                arr = np.full((len(ev), 4), np.nan, np.float32)
                arr[hit] = T[k][i[hit]]
                R.setdefault(k, []).append(arr)
        LYP = Path(p).parent.parent / "parts_ly" / Path(p).name
        if LYP.exists():                  # TAU3: ly_reduce.py layer truth, every event of the file
            Y = np.load(LYP)
            ev = z["eventID"]
            i = np.clip(np.searchsorted(Y["ev"], ev), 0, max(len(Y["ev"]) - 1, 0))
            if not (len(Y["ev"]) and (Y["ev"][i] == ev).all()):
                raise SystemExit(f"{LYP}: events missing in the layer table")
            for k in Y.files:
                if k.startswith("cv_"):
                    CV[k] = CV.get(k, 0) + Y[k]
                elif k not in ("ev", "n_layers"):
                    R.setdefault("ly_" + k, []).append(Y[k][i])
        elif _os.environ.get("NEED_LY"):
            raise SystemExit(f"{LYP} missing")
    R = {k: np.concatenate(v) for k, v in R.items()}
    N = len(R["eventID"])
    C = R["seg_c_all"].astype(float)                       # (N,4,3)
    arms = np.arange(4)
    if np.any(ARM_PHI != 0):
        trans = ((C - ARM_F[None, :, :]) * ARM_U[None, :, :]).sum(-1)
    else:
        trans = C[:, arms, TRANS_AX] - SHIFT[None, :]
    active = (np.abs(C[:, :, 1]) < HALF_ALONG) & (np.abs(trans) < HALF_TRANS)
    mm_ok = (R["seg_n_dom"] >= 3) & (R["seg_e"] > 0) & active
    legs = R["legs"].astype(np.int64)
    # lnl_x17 R12 (2026-12-09): the calorimeter cell behind the SiPM wall.  LEG=wall: a leg is a SiPM bar above
    # threshold alone (the PAIR trigger of 4 Dec).  CAL=front: the calorimeter energy is the front part of the
    # --cal-split slab (E_plastL, 5 cm); CAL=full (default): the whole slab.  Needs the r12 reduce.
    if _os.environ.get("LEG") == "wall":
        legs = R["sipm_legs"].astype(np.int64)
        R["legs"] = legs.astype(np.int8)
    if _os.environ.get("CAL") == "front":
        R["E_plast"] = R["E_plastL"]
    leg = ((legs[:, None] >> arms[None, :]) & 1).astype(bool)
    ok = leg & mm_ok
    Earm = (R["E_sipm"] + R["E_plast"] + R["E_ls"]).astype(float)
    nok = ok.sum(1)
    sel = nok >= 2
    E_ = np.where(ok, Earm, -1.0)
    o = np.argsort(-E_, axis=1)
    a1, a2 = o[:, 0], o[:, 1]
    r = np.arange(N)

    counts = dict(n_generated=ngen, n_rows=N,
                  leg_any=int((legs != 0).sum()), leg_arm=leg.sum(0).tolist(),
                  mm_ok_arm=mm_ok.sum(0).tolist(), ok_arm=ok.sum(0).tolist(),
                  n_ok2=int(sel.sum()), trig2=int((leg.sum(1) >= 2).sum()))
    if (R["event_type"] == 3).any():           # γ lines: singles per line (lines drawn ∝ w)
        lines = np.unique(np.round(R["inv_mass"], 4))
        lm = [np.isclose(R["inv_mass"], L, atol=1e-3) for L in lines]
        counts.update(lines=lines.tolist(),
                      line_leg_any=[int((legs[m] != 0).sum()) for m in lm],
                      line_leg_arm=[leg[m].sum(0).tolist() for m in lm],
                      line_trig2=[int((leg[m].sum(1) >= 2).sum()) for m in lm],
                      line_ok2=[int(sel[m].sum()) for m in lm],
                      line_mm_any=[int(mm_ok[m].any(1).sum()) for m in lm])
    if "em_arm" in R and np.isin(R["event_type"], (0, 1)).all():
        ea, pa = R["em_arm"].astype(int), R["ep_arm"].astype(int)
        two = (ea >= 0) & (pa >= 0) & (ea != pa)
        two_act = two & active[r, np.clip(ea, 0, 3)] & active[r, np.clip(pa, 0, 3)]
        counts.update(mm_2arm=int(two.sum()), mm_2arm_active=int(two_act.sum()))

    s = sel
    rs, b1, b2 = r[s], a1[s], a2[s]
    out = dict(event_type=R["event_type"][s], inv_mass=R["inv_mass"][s], theta=R["theta"][s],
               em_ke=R["em_ke"][s], ep_ke=R["ep_ke"][s], V=R["V"][s], legs=R["legs"][s],
               nok=nok[s].astype(np.int8), a1=b1.astype(np.int8), a2=b2.astype(np.int8),
               reco_c=_ang(C[rs, b1], C[rs, b2]).astype(np.float32),
               E1=Earm[rs, b1].astype(np.float32), E2=Earm[rs, b2].astype(np.float32),
               E_all=Earm[s].astype(np.float32),
               E_sipm2=(R["E_sipm"][rs, b1] + R["E_sipm"][rs, b2]).astype(np.float32),
               E_plast2=(R["E_plast"][rs, b1] + R["E_plast"][rs, b2]).astype(np.float32),
               E_ls2=(R["E_ls"][rs, b1] + R["E_ls"][rs, b2]).astype(np.float32),
               # per-arm layers, columns (pair arm 1, pair arm 2): for a detector response
               E_sipm_a=np.stack([R["E_sipm"][rs, b1], R["E_sipm"][rs, b2]], 1).astype(np.float32),
               E_plast_a=np.stack([R["E_plast"][rs, b1], R["E_plast"][rs, b2]], 1).astype(np.float32),
               E_ls_a=np.stack([R["E_ls"][rs, b1], R["E_ls"][rs, b2]], 1).astype(np.float32),
               seg_e=R["seg_e"][s])
    for tag, b in (("1", b1), ("2", b2)):
        for k in ("c_dom", "d_dom", "c_all"):
            out[f"{k}{tag}"] = R[f"seg_{k}"][rs, b].astype(np.float32)
        out[f"fdom{tag}"] = R["seg_fdom"][rs, b].astype(np.float32)
        out[f"ndom{tag}"] = R["seg_n_dom"][rs, b].astype(np.float32)
    if "t_sipm" in R:
        for k in ("t_sipm", "t_plast"):
            out[f"{k}1"] = R[k][rs, b1]
            out[f"{k}2"] = R[k][rs, b2]
    if "em_P" in R:
        Pm, Pp = R["em_P"][s].astype(float), R["ep_P"][s].astype(float)
        out["reco_first"] = _ang(Pm, Pp).astype(np.float32)
        ea, pa = R["em_arm"][s].astype(int), R["ep_arm"][s].astype(int)
        out["truth_arms"] = (((ea == b1) & (pa == b2)) | ((ea == b2) & (pa == b1))).astype(np.int8)
    if "em_d" in R:                       # truth lepton momenta (MeV): the γ* direction for
        out["em_p"] = R["em_d"][s].astype(np.float32)          # anisotropy reweighting
        out["ep_p"] = R["ep_d"][s].astype(np.float32)
    if not np.isin(R["event_type"], (0, 1)).all() and not _os.environ.get("DROP_SG"):
        # γ lines / cosmics: every ok arm as a single (for accidental pairing).  DROP_SG=1 (L19, per-job pair
        # tables of the high-statistics EPC run): no singles; the cnt_line_* singles counters are kept.
        ie, ia = np.nonzero(ok)
        out.update(sg_arm=ia.astype(np.int8), sg_E=Earm[ie, ia].astype(np.float32),
                   sg_E_sipm=R["E_sipm"][ie, ia].astype(np.float32),
                   sg_E_plast=R["E_plast"][ie, ia].astype(np.float32),
                   sg_E_ls=R["E_ls"][ie, ia].astype(np.float32),
                   sg_line=R["inv_mass"][ie].astype(np.float32),
                   sg_c_all=R["seg_c_all"][ie, ia].astype(np.float32),
                   sg_c_dom=R["seg_c_dom"][ie, ia].astype(np.float32),
                   sg_d_dom=R["seg_d_dom"][ie, ia].astype(np.float32),
                   sg_nok=nok[ie].astype(np.int8))
        if "t_sipm" in R:
            out["sg_t_sipm"] = R["t_sipm"][ie, ia]
    for k in R:                                  # lnl_first.py (L19): the primary γ's first interaction
        if k.startswith("g_"):
            out[k] = R[k][s]
    out["eventID"] = R["eventID"][s]
    for k in [k for k in R if k.startswith("ly_")]:      # TAU3 layer truth
        v = R[k]
        if k.startswith("ly_a_"):
            out["ly1_" + k[5:]] = v[rs, b1]
            out["ly2_" + k[5:]] = v[rs, b2]
        else:
            out[k] = v[s]
    for k, v in CV.items():
        counts[k] = np.asarray(v).tolist()
    if GC:
        out["gcnt_vol"] = np.array(sorted(GC), dtype="U24")
        out["gcnt_n"] = np.array([GC[v] for v in sorted(GC)], np.int64)
    for k, v in counts.items():
        out[f"cnt_{k}"] = np.array(v)
    np.savez_compressed(a.out, **out)
    print(f"{a.out}: {ngen:,} generated, {N:,} rows, {int(sel.sum()):,} with >= 2 ok arms")
    print("  ", counts)


if __name__ == "__main__":
    main()
