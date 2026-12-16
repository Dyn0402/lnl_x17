#!/usr/bin/env python3
"""combine_tau3.py <dir with per-job *_sel.npz> -o <out.npz> [--expect NJ] [--reco-min 50]
(lnl_x17 lifetime/layers, run TAU3, 2026-12-16; from r12/combine_sel.py)
The per-job pair tables of one TAU3 sample -> one table: per-row arrays concatenated, cnt_* summed (cnt_lines from
the first table), gcnt_* dropped.  Rows with reco_c < --reco-min are dropped (no fit or count reads them: cell_nd.py
RECO_MIN = 50), as are the bookkeeping columns cell_nd.py drops (DROP_COLS).  The singles (sg_*) are kept whole.
cnt_n_generated stays the generated total, so the normalisation is unchanged.  --wfac (the biased gamma sample
epcb): _wfac = the occurrence-biasing weight of the leg that comes from a conversion (else leg 1).  A missing job lowers the statistics
and nothing else; the missing ones are listed."""
import argparse
import glob
import os
import re

import numpy as np

DROP = ('seg_e', 'E_all', 'V', 'legs', 'ndom1', 'ndom2', 'fdom1', 'fdom2', 'reco_first', 'truth_arms', 'nok')
ap = argparse.ArgumentParser()
ap.add_argument("dir")
ap.add_argument("-o", "--out", required=True)
ap.add_argument("--expect", type=int, default=0)
ap.add_argument("--reco-min", type=float, default=50.0)
ap.add_argument("--wfac", action="store_true", help="biased gamma sample: add _wfac = the row's biasing weight")
a = ap.parse_args()
fl = {}
for f in glob.glob(a.dir + "/*_sel.npz"):
    m = re.search(r"_job(\d+)_sel\.npz$", f)
    if m and os.path.getsize(f) > 0:
        fl[int(m.group(1))] = f
miss = sorted(set(range(a.expect)) - set(fl)) if a.expect else []
print(f"{a.dir}: {len(fl)} tables" + (f" of {a.expect}; missing {miss[:30]}" if a.expect else ""), flush=True)
acc, cnt, nrow = {}, {}, 0
for j in sorted(fl):
    z = np.load(fl[j], allow_pickle=True)
    n = len(z["reco_c"])
    keep = z["reco_c"] >= a.reco_min
    for k in z.files:
        if k.startswith("gcnt_") or k in DROP:
            continue
        v = z[k]
        if k == "cnt_lines":
            cnt.setdefault(k, v)
        elif k.startswith("cnt_"):
            cnt[k] = cnt.get(k, 0) + np.asarray(v)
        elif k.startswith("sg_"):
            acc.setdefault(k, []).append(v)
        elif v.ndim >= 1 and len(v) == n:
            acc.setdefault(k, []).append(v[keep])
    nrow += int(keep.sum())
out = {k: np.concatenate(v) for k, v in acc.items() if len(v) == len(fl)}
out.update(cnt)
out["cnt_jobs"] = np.array(len(fl))
if a.wfac:      # shapes_nd.apply_wfac multiplies the row weight by _wfac: the weight of the leg from a conversion
    w1, w2 = out["ly1_w"].astype(float), out["ly2_w"].astype(float)
    out["_wfac"] = np.where(out["ly1_proc"] == 1, w1, np.where(out["ly2_proc"] == 1, w2, w1))
np.savez(a.out, **out)
print(f"  {int(out['cnt_n_generated']):,} generated, {nrow:,} rows (reco_c >= {a.reco_min:g}) -> {a.out}")
