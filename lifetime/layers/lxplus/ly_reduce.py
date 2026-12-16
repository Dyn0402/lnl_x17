#!/usr/bin/env python3
"""
ly_reduce.py -- the TAU3 layer truth of one MX17_Full_Geant ROOT file (branch lnl_layers, --layers) -> one .npz
(lnl_x17 lifetime/layers, 2026-12-16).

    python3 ly_reduce.py <prefix_t0.root> -o <parts_ly/stem.npz>

Per event (every event of the EventTree, in eventID order):
  ev            eventID
  lay_e         (n, NL) energy per layer [keV], float32
  vtx_y, x17_ell, prod_y   pair vertex y, X17 decay length, production y [mm] (EventTree)
  fvol          the primary gamma's first interaction volume, code as SteppingAction::VolCode (-1: none)
  and, per arm k, the "root" lepton whose family put the most energy into arm k's scintillators
  (none: index -1 / NaN):
  a_lay (n,4,NL) that root's family energy in each layer [keV]
  a_vol, a_layer, a_proc, a_pdg (n,4) int8/int16: birth volume code, its copy number, creator process, PDG
  a_y, a_ke, a_w, a_e, a_frac (n,4): birth y [mm], birth KE [MeV], weight, the root's energy in the arm [MeV],
                and its share of the energy that all roots put there
  a_dir (n,4,3) birth direction
Counters (summed by the merge): cv_n, cv_w, cv_w2 (14,) primary-gamma conversions per volume code: count,
sum of weights, sum of weights^2 (ConvPairTree rows with gamma_trackID == 1).
"""
from __future__ import annotations

import argparse

import numpy as np

VOLS = ["other", "film", "backing", "layer", "foil", "endcap", "wall", "holder", "frame", "vac", "endair",
        "flange", "dump", "world"]
VOLCODE = {"LiTarget_Film": 1, "LiTarget_Backing": 2, "Layer_Scint": 3, "Layer_Wrap": 4, "Layer_EndCap": 5,
           "LiChamber_Wall": 6, "LiTarget_Holder": 7, "Layer_Frame": 8, "LiChamber_Vac": 9, "Layer_EndAir": 10,
           "LiChamber_Flange": 11, "BeamDump": 12, "World": 13}


def _s(a):
    return np.array([x.decode() if isinstance(x, bytes) else str(x) for x in a])


def main():
    import uproot
    import awkward as ak
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    with uproot.open(a.file) as f:
        E = f["EventTree"].arrays(["eventID", "vtx_y", "x17_ell_mm", "prod_y", "first_vol"], library="np")
        L = f["LayerTree"].arrays(library="ak")
        C = f["ConvPairTree"].arrays(["gamma_trackID", "conv_vol", "weight"], library="np") \
            if "ConvPairTree" in f else None
    ev = np.asarray(L["eventID"], np.int64)
    o = np.argsort(ev)
    ev = ev[o]
    L = L[o]
    n = len(ev)
    lay = ak.to_numpy(L["lay_e"]).astype(np.float32) if n else np.zeros((0, 0), np.float32)
    NL = lay.shape[1] if n else 0
    # roots, flattened
    cnt = ak.to_numpy(ak.num(L["r_tid"]))
    off = np.r_[0, np.cumsum(cnt)]
    flat = {k: ak.to_numpy(ak.flatten(L[k])) for k in ("r_vol", "r_layer", "r_proc", "r_pdg", "r_y", "r_ke", "r_w",
                                                         "r_dx", "r_dy", "r_dz")}
    arm = ak.to_numpy(ak.flatten(L["r_arm"])).reshape(-1, 4)
    rl = ak.to_numpy(ak.flatten(L["r_lay"])).reshape(-1, NL) if NL else np.zeros((len(arm), 0))
    evr = np.repeat(np.arange(n), cnt)
    out = dict(ev=ev, lay_e=lay)
    a_idx = np.full((n, 4), -1, np.int64)
    a_tot = np.zeros((n, 4))
    for k in range(4):
        np.add.at(a_tot[:, k], evr, arm[:, k])
        # the root with the largest arm-k energy per event: sort by (event, energy) and take the last of each event
        has = arm[:, k] > 0
        idx = np.nonzero(has)[0]
        if len(idx):
            s = idx[np.lexsort((arm[idx, k], evr[idx]))]
            last = np.r_[evr[s][1:] != evr[s][:-1], True]
            a_idx[evr[s][last], k] = s[last]
    m = a_idx >= 0
    j = np.where(m, a_idx, 0)

    def pick(v, fill, dt):
        r = np.where(m, v[j] if len(v) else fill, fill)
        return r.astype(dt)
    out["a_vol"] = pick(flat["r_vol"], -1, np.int8)
    out["a_layer"] = pick(flat["r_layer"], -1, np.int8)
    out["a_proc"] = pick(flat["r_proc"], -1, np.int8)
    out["a_pdg"] = pick(flat["r_pdg"], 0, np.int16)
    out["a_y"] = pick(flat["r_y"], np.nan, np.float32)
    out["a_ke"] = pick(flat["r_ke"], np.nan, np.float32)
    out["a_w"] = pick(flat["r_w"], np.nan, np.float32)
    ea = np.take_along_axis(arm[j.ravel()].reshape(n, 4, 4), np.arange(4)[None, :, None], 2)[:, :, 0] \
        if len(arm) else np.zeros((n, 4))
    out["a_e"] = np.where(m, ea, 0).astype(np.float32)
    out["a_frac"] = np.where(m, ea / np.maximum(a_tot, 1e-12), 0).astype(np.float32)
    out["a_dir"] = np.where(m[:, :, None], np.stack([flat["r_dx"][j], flat["r_dy"][j], flat["r_dz"][j]], -1)
                            if len(arm) else 0, np.nan).astype(np.float32)
    out["a_lay"] = np.where(m[:, :, None], rl[j] if len(arm) else 0, 0).astype(np.float32)
    # EventTree truth, aligned on eventID
    eo = np.argsort(E["eventID"])
    ee = E["eventID"][eo]
    i = np.clip(np.searchsorted(ee, ev), 0, max(len(ee) - 1, 0))
    assert len(ee) == n and (ee[i] == ev).all(), "EventTree and LayerTree disagree"
    out["vtx_y"] = E["vtx_y"][eo][i].astype(np.float32)
    out["x17_ell"] = E["x17_ell_mm"][eo][i].astype(np.float32)
    out["prod_y"] = E["prod_y"][eo][i].astype(np.float32)
    fv = _s(E["first_vol"][eo][i])
    out["fvol"] = np.array([VOLCODE.get(x, 0) if x else -1 for x in fv], np.int8)
    cv_n, cv_w, cv_w2 = np.zeros(len(VOLS)), np.zeros(len(VOLS)), np.zeros(len(VOLS))
    if C is not None and len(C["gamma_trackID"]):
        p = C["gamma_trackID"] == 1
        codes = np.array([VOLCODE.get(x, 0) for x in _s(C["conv_vol"][p])], int)
        w = C["weight"][p].astype(float)
        np.add.at(cv_n, codes, 1)
        np.add.at(cv_w, codes, w)
        np.add.at(cv_w2, codes, w * w)
    out.update(cv_n=cv_n, cv_w=cv_w, cv_w2=cv_w2, n_layers=np.array([NL]))
    np.savez_compressed(a.out, **out)
    print(f"{a.file}: {n} events, {len(arm)} roots, {NL} layers -> {a.out}")


if __name__ == "__main__":
    main()
