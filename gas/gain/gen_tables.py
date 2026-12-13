#!/usr/bin/env python3
"""gen_tables.py [ncoll] -- high-field Magboltz tables (5-60 kV/cm, 20 points) for the NEW gases of gain_mixtures.py.
Run inside nTof_x17/garfield_sim/setup_garfield.sh. Writes gas/out/gain/tables/<label>_Saclay_160m.gas."""
import os, sys, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gain_mixtures as gm


def one(args):
    label, ncoll = args
    out = os.path.join(gm.TABLES, f'{label}_Saclay_160m.gas')
    if os.path.exists(out):
        return label, 0.0, 'exists'
    import ROOT, ctypes
    ROOT.gROOT.SetBatch(True)
    ROOT.gErrorIgnoreLevel = ROOT.kWarning
    import Garfield  # noqa
    gas = ROOT.Garfield.MediumMagboltz()
    gas.SetComposition(*[x for p in gm.NEW[label] for x in p])
    gas.SetTemperature(gm.TEMP_K)
    gas.SetPressure(gm.P_SACLAY)
    gas.SetFieldGrid(5000., 60000., 20, True)
    t0 = time.time()
    gas.GenerateGasTable(ncoll)
    gas.WriteGasFile(out)
    a = ctypes.c_double(0.)
    s = []
    for v in (400., 500., 600.):
        gas.ElectronTownsend(0., 0., v / gm.GAP_CM, 0., 0., 0., a)
        s.append(f'alpha({v:.0f} V)={a.value:.0f}/cm')
    return label, (time.time() - t0) / 60, ' '.join(s)


if __name__ == '__main__':
    os.makedirs(gm.TABLES, exist_ok=True)
    ncoll = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    with mp.get_context('spawn').Pool(len(gm.NEW)) as pool:
        for label, mins, msg in pool.imap_unordered(one, [(k, ncoll) for k in gm.NEW]):
            print(f'{label}: {mins:.1f} min  {msg}', flush=True)
