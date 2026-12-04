#!/usr/bin/env python3
"""calo_scan.py -- how good must the energy measurement behind the four arms be?  (2026-12-04)

    ~/PycharmProjects/nTof_x17/.venv/bin/python fresh_look/toy/calo_scan.py   -> fresh_look/out/calo_scan.csv

The same toy as concepts_toy.py, for four arms with full-size walls (the acceptance of the big-plastics row).
Only the energy response changes: sigma_E = sqrt(a^2 E + (b E)^2), plus a fraction `tail` of leptons that
lose 0-50 % of their energy.  a = 1/sqrt(photoelectrons per MeV) when photostatistics dominate:
    a = 0.32  ->  10 pe/MeV (the 2 cm bars as measured, FEASIBILITY_SIM.md section 14)
    a = 0.22  ->  21 pe/MeV (one 78 x 80 x 5 cm plate with 2 PMTs, TRIGGER_OPTIONS.md section 8)
    a = 0.16  ->  41 pe/MeV (the plate split in two bars)
    a = 0.12  ->  70 pe/MeV, a = 0.08 -> 150 pe/MeV (crystal class)
SCALING ESTIMATE.  Internal pairs only.
"""
import numpy as np
import pandas as pd

import concepts_toy as ct


def main():
    rng = np.random.default_rng(20261204)
    n = 3_000_000
    samples = {'X17': (*ct.gen_x17(rng, 400_000), ct.X17_PER_DAY)}
    for line, W in ((0, ct.W0), (1, ct.W1)):
        for kind in ('M1', 'E1'):
            samples[f'{kind}_g{line}'] = (*ct.gen_ipc_weighted(rng, n, kind, W), ct.ipc_per_day(kind, line))
    eff = 0.232 / 0.388 * 0.83 * 0.67
    rows = []
    for a, b, tail in ((0.32, 0.04, 0.3), (0.22, 0.04, 0.3), (0.16, 0.04, 0.3), (0.16, 0.02, 0.3),
                       (0.12, 0.02, 0.3), (0.08, 0.02, 0.3),
                       (0.32, 0.04, 0.2), (0.22, 0.04, 0.2), (0.16, 0.02, 0.2), (0.12, 0.02, 0.2), (0.08, 0.02, 0.2),
                       (0.16, 0.02, 0.1), (0.12, 0.02, 0.1)):
        c = ct.Concept(f'a{a}_b{b}_t{tail}', '', 'ours+', 'arms4', eff=eff, energy='calo', res=(a, b, tail))
        ct.evaluate(c, samples)
        rows.append(dict(a=a, pe_per_MeV=round(1 / a ** 2), b=b, tail=tail,
                         sigma_E_at_8p5=round(float(np.hypot(a * np.sqrt(8.5), b * 8.5)), 2), **c.out))
        print(rows[-1], flush=True)
    tab = pd.DataFrame(rows)
    ref = float(tab.days_3sigma.iloc[0])
    tab['days_rel_first'] = tab.days_3sigma / ref
    tab.to_csv(ct.OUT / 'calo_scan.csv', index=False, float_format='%.4g')


if __name__ == '__main__':
    main()
