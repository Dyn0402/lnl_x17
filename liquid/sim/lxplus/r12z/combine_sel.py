#!/usr/bin/env python3
"""combine_sel.py <dir with per-job *_sel.npz> -o <out prefix> [--chunk N] [--expect NJ]   (lnl_x17 R12, 2026-12-09)
The per-job pair tables of one R12 sample (run_job_r12.sh: sel_front / sel_full) -> merged tables: arrays concatenated,
cnt_* summed, cnt_lines from the first table (the rule of lnl_geant._combine); the gcnt_* truth counters are dropped.
--chunk N writes <prefix>_c###_sel.npz with N jobs each (by job index, so a rerun gives the same chunks); without it
one <prefix>_sel.npz.  Reports how many of --expect jobs were found; the fit normalises by cnt_n_generated, so a
missing job lowers the statistics and nothing else."""
import argparse
import glob
import os
import re

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("dir")
ap.add_argument("-o", "--out", required=True)
ap.add_argument("--chunk", type=int, default=0)
ap.add_argument("--expect", type=int, default=0)
a = ap.parse_args()
fl = {}
for f in glob.glob(a.dir + "/*_sel.npz"):
    m = re.search(r"_job(\d+)_sel\.npz$", f)
    if m and os.path.getsize(f) > 0:
        fl[int(m.group(1))] = f
print(f"{a.dir}: {len(fl)} tables" + (f" of {a.expect}" if a.expect else ""), flush=True)
if a.expect:
    miss = sorted(set(range(a.expect)) - set(fl))
    if miss:
        print(f"  missing jobs: {miss[:40]}{' ...' if len(miss) > 40 else ''}")


def combine(files):
    acc, cnt = {}, {}
    for f in files:
        z = np.load(f, allow_pickle=True)
        for k in z.files:
            if k.startswith("gcnt_"):
                continue
            if k == "cnt_lines":
                cnt.setdefault(k, z[k])
            elif k.startswith("cnt_"):
                cnt[k] = cnt.get(k, 0) + np.asarray(z[k])
            else:
                acc.setdefault(k, []).append(z[k])
    keys = [k for k, v in acc.items() if len(v) == len(files)]          # keys every table has
    out = {k: np.concatenate(acc[k]) for k in keys}
    out.update(cnt)
    return out


if a.chunk:
    top = max(a.expect, max(fl) + 1 if fl else 0)
    for c in range((top + a.chunk - 1) // a.chunk):
        ff = [fl[j] for j in range(c * a.chunk, (c + 1) * a.chunk) if j in fl]
        if not ff:
            continue
        z = combine(ff)
        o = f"{a.out}_c{c:03d}_sel.npz"
        np.savez_compressed(o, **z)
        print(f"  chunk {c}: {len(ff)} jobs, {int(z['cnt_n_generated']):,} generated, {len(z['reco_c']):,} pairs -> {o}", flush=True)
else:
    z = combine([fl[j] for j in sorted(fl)])
    np.savez_compressed(a.out + "_sel.npz", **z)
    print(f"  {int(z['cnt_n_generated']):,} generated, {len(z['reco_c']):,} pairs -> {a.out}_sel.npz")
