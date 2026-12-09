#!/usr/bin/env python3
"""tau_summary.py -- the reach fits of the X17 lifetime samples in one table (lnl_x17 lifetime, runs TAU1 + TAU2,
2026-12-09).  Reads the fit outputs of run_tau_fits.sh:
    sim2arm/out/two_arm_reach_tau<t>_dome300.csv, ..._tau<t>_ogAl.csv   (as-built four arms, two_arm_nd.py)
    liquid/out/two_arm_reach_tau<t>.csv                                  (the R12 cells, cell_nd.py)
and writes lifetime/out/tau_reach.csv: days to 3 sigma (days_floor1, days_raw), the selected X17 per beam day in the
signal window (S_win) and the number of selected X17 MC events (n_sig), each also relative to tau = 0 of the same set-up.
Every tau of one set-up uses the same Geant4 seeds, so the ratios to tau = 0 carry little MC noise from the X17 sample."""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
rows = []
for f in sorted((ROOT / 'sim2arm' / 'out').glob('two_arm_reach_tau*_*.csv')) + \
        sorted((ROOT / 'liquid' / 'out').glob('two_arm_reach_tau*.csv')):
    m = re.match(r'two_arm_reach_tau([0-9.]+)(?:_(dome300|ogAl))?\.csv$', f.name)
    if not m:
        continue
    d = pd.read_csv(f)
    d['tau_ps'] = float(m.group(1))
    d['setup'] = f'asb_{m.group(2)}' if m.group(2) else 'cell_' + d.get('variant', pd.Series(['?'] * len(d))).astype(str)
    rows.append(d)
if not rows:
    raise SystemExit('no fit outputs yet: run lifetime/run_tau_fits.sh')
d = pd.concat(rows, ignore_index=True)
keys = [k for k in ('setup', 'pair', 'resp', 'level', 'mc', 'ecut') if k in d]
cols = keys + ['tau_ps', 'days_floor1', 'days_raw', 'S_win', 'n_sig']
d = d[[c for c in cols if c in d]].sort_values(keys + ['tau_ps'])
ref = d[d.tau_ps == 0].set_index(keys)
for c in ('days_floor1', 'days_raw', 'S_win', 'n_sig'):
    if c in d:
        d[f'{c}_rel'] = [r[c] / ref.loc[tuple(r[k] for k in keys), c] if tuple(r[k] for k in keys) in ref.index else float('nan')
                         for _, r in d.iterrows()]
out = ROOT / 'lifetime' / 'out'
out.mkdir(exist_ok=True)
d.to_csv(out / 'tau_reach.csv', index=False)
with pd.option_context('display.width', 200, 'display.max_rows', 200, 'display.float_format', '{:.3g}'.format):
    print(d.to_string(index=False))
print(f'-> {out / "tau_reach.csv"}')
