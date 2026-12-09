#!/usr/bin/env python3
"""combine_epc.py <eos sample dir>/sel_<front|full> -o <out.npz>   (lnl_x17 R12)
The per-job pair tables of the high-statistics gamma run -> one table (arrays concatenated, cnt_* summed)."""
import argparse
import glob

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("dir")
ap.add_argument("-o", "--out", required=True)
a = ap.parse_args()
fl = sorted(glob.glob(a.dir + "/*_sel.npz"))
acc, cnt = {}, {}
for f in fl:
    z = np.load(f, allow_pickle=True)
    for k in z.files:
        if k in ("cnt_lines", "gcnt_vol", "gcnt_n"):
            if k == "cnt_lines":
                cnt[k] = z[k]
            continue
        if k.startswith("cnt_"):
            cnt[k] = cnt.get(k, 0) + np.asarray(z[k])
        else:
            acc.setdefault(k, []).append(z[k])
out = {k: np.concatenate(v) for k, v in acc.items()}
out.update(cnt)
np.savez_compressed(a.out, **out)
print(f"{len(fl)} tables, {int(out['cnt_n_generated']):,} generated, {len(out['reco_c']):,} pairs -> {a.out}")
