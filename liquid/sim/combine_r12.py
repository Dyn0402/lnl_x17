#!/usr/bin/env python3
"""
combine_r12.py -- the R12 chunk tables (lxplus merge_r12.sh) -> one merged table per sample and variant, named as the
fit's 'big plastics' tables (cell_nd.py reads them through shapes_nd.files with RUNS[<target>] = ['R12']).

    rsync -a lxplus:/eos/experiment/ntof/data/x17/lnl/target/sel_r12/ $WORK_DATA/x17_facility_search/sel_r12_chunks/
    python liquid/sim/combine_r12.py [variant ...]
        -> $WORK_DATA/x17_facility_search/sel_r12/<variant>/R12_<sample>_<target>_bigP_sel.npz
           + R12_cosmicdisk_any_c*_sel.npz (copied) + R12epc_gam_8Be_<target>_bigP_sel.npz (copied)

variant = lab5, lab8 (the LAB cell, front 5 cm and all 8 cm of one run), thin5, thin8 (2 mm window, 14 ribs),
pvt5, pvt8 (the bare PVT plate).
(lnl_x17 liquid/CELL_DESIGN.md section 11, 2026-12-09)
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import numpy as np

W = Path(os.environ.get('WORK_DATA', '/media/ucla/work')) / 'x17_facility_search'
SRC, DST = W / 'sel_r12_chunks', W / 'sel_r12'
FS = Path(os.environ.get('X17FS', Path.home() / 'PycharmProjects' / 'x17_facility_search'))
sys.path.insert(0, str(FS / 'lnl' / 'sim'))
import lnl_geant as G         # noqa: E402

RUN = os.environ.get('R12_RUN', 'R12')
SAMPLES = ['X17_m16.8', 'M1_18.15', 'E1_18.15', 'M1_15.1', 'E1_15.1', 'gam_8Be']
TARGETS = ['dome300', 'ogAl300cu12r8m4']


def main():
    variants = sys.argv[1:] or sorted(p.name for p in SRC.iterdir() if p.is_dir())
    for v in variants:
        (DST / v).mkdir(parents=True, exist_ok=True)
        for t in TARGETS:
            for s in SAMPLES:
                fl = sorted((SRC / v).glob(f'{RUN}_{s}_{t}_c*_sel.npz'))
                if not fl:
                    continue
                z = G._combine([dict(np.load(f, allow_pickle=True)) for f in fl])
                out = DST / v / f'R12_{s}_{t}_bigP_sel.npz'
                np.savez_compressed(out, **z)
                print(f'{v} {t} {s}: {len(fl)} chunks, {int(z["cnt_n_generated"]):,} generated, {len(z["reco_c"]):,} rows')
            f = SRC / v / f'{RUN}epc_gam_8Be_{t}_sel.npz'
            if f.exists():
                shutil.copy2(f, DST / v / f'R12epc_gam_8Be_{t}_bigP_sel.npz')
                print(f'{v} {t}: high-statistics gamma table copied')
        cos = sorted((SRC / v).glob(f'{RUN}_cosmicdisk_any_c*_sel.npz'))
        for f in cos:
            shutil.copy2(f, DST / v / f.name.replace(f'{RUN}_', 'R12_', 1))
        print(f'{v}: {len(cos)} cosmic chunks copied')


if __name__ == '__main__':
    main()
