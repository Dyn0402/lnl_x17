#!/usr/bin/env python3
"""aval_scan.py -- microscopic avalanche gain scans (Garfield++ AvalancheMicroscopic, nTof_x17 mm_sim_core).

  prescan:  python3 aval_scan.py prescan [workers]       20 events per 20 V step, upward until G > 6e4
  scan:     python3 aval_scan.py scan PLAN.json [workers] events per (gas, V) from a plan file {label: {V: nev}}

Fragments go to gas/out/gain/frag/<label>/<V>_<chunk>.json (resumable); merge.py builds the curves.
Run inside nTof_x17/garfield_sim/setup_garfield.sh.
"""
import os, sys, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gain_mixtures as gm

FRAG = os.path.join(gm.OUT, 'frag')


def gasfile(label):
    if label in gm.NEW:
        return os.path.join(gm.TABLES, f'{label}_Saclay_160m.gas')
    raise KeyError(label)


def run(label, v, nev):
    """n single-electron avalanches in a uniform field over the gap (as nTof_x17 mm_sim_core.run_avalanche_batch),
    with the gas built from its composition: AvalancheMicroscopic tracks on the cross sections, not the table."""
    import ROOT, ctypes
    ROOT.gROOT.SetBatch(True)
    ROOT.gErrorIgnoreLevel = ROOT.kWarning
    import Garfield  # noqa
    gas = ROOT.Garfield.MediumMagboltz()
    gas.SetComposition(*[x for p in gm.NEW[label] for x in p])
    gas.SetTemperature(gm.TEMP_K)
    gas.SetPressure(gm.P_SACLAY)
    pen = gm.PENNING[label]
    ok = gas.EnablePenningTransfer() if pen['mode'] == 'auto' else gas.EnablePenningTransfer(pen['rP'], 0., pen['gas'])
    if not ok:
        raise RuntimeError(f'Penning not enabled for {label}')
    gas.Initialise()
    d = gm.GAP[label]
    cmp = ROOT.Garfield.ComponentConstant()
    cmp.SetArea(-1., -1., 0., 1., 1., d)
    cmp.SetElectricField(0., 0., float(v) / d)
    cmp.SetMedium(gas)
    sensor = ROOT.Garfield.Sensor()
    sensor.AddComponent(cmp)
    sensor.SetArea(-1., -1., 0., 1., 1., d)
    aval = ROOT.Garfield.AvalancheMicroscopic()
    aval.SetSensor(sensor)
    ne, ni = ctypes.c_int(0), ctypes.c_int(0)
    gains, natt = [], 0
    t0 = time.time()
    for _ in range(int(nev)):
        aval.AvalancheElectron(0., 0., d, 0., 0.)
        aval.GetAvalancheSize(ne, ni)
        if ne.value == 0:
            natt += 1
        else:
            gains.append(int(ne.value))
    return gains, natt, time.time() - t0


def prescan_one(label):
    out = []
    v = {'Ar_CO2_97_3': 340, 'Ar_CO2_95_5': 380, 'Ar_CO2_93_7': 400, 'Ar_CO2_90_10': 420,
         'Ar_CO2_80_20': 500}.get(label, 420)
    while v <= 800:
        g, natt, wall = run(label, v, 20)
        m = sum(g) / max(len(g), 1)
        out.append(dict(V=v, gains=g, n_att=natt, wall=wall))
        print(f'{label} {v} V: G~{m:.0f} ({wall:.0f} s)', flush=True)
        json.dump(out, open(os.path.join(gm.OUT, f'prescan_{label}.json'), 'w'))
        if m > 3e4:
            break
        v += 20
    return label


def chunk_task(t):
    label, v, nev, i = t
    f = os.path.join(FRAG, label, f'{v}_{i:03d}.json')
    if os.path.exists(f):
        return f, 0
    g, natt, wall = run(label, v, nev)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    json.dump(dict(label=label, V=v, gains=g, n_att=natt, wall=wall, n=nev), open(f + '.tmp', 'w'))
    os.replace(f + '.tmp', f)
    return f, wall


if __name__ == '__main__':
    mode = sys.argv[1]
    ctx = mp.get_context('spawn')
    if mode == 'prescan':
        nw = int(sys.argv[2]) if len(sys.argv) > 2 else len(gm.NEW)
        labs = sys.argv[3].split(',') if len(sys.argv) > 3 else list(gm.NEW)
        with ctx.Pool(nw) as pool:
            for lab in pool.imap_unordered(prescan_one, labs):
                print('done', lab, flush=True)
    elif mode == 'scan':
        plan = json.load(open(sys.argv[2]))
        nw = int(sys.argv[3]) if len(sys.argv) > 3 else 12
        CH = 50   # events per chunk
        tasks = []
        for lab, vs in plan.items():
            for v, nev in vs.items():
                for i in range((int(nev) + CH - 1) // CH):
                    tasks.append((lab, int(v), CH, i))
        # most expensive (highest V) first for load balance
        tasks.sort(key=lambda t: -t[1])
        t0 = time.time()
        with ctx.Pool(nw) as pool:
            for k, (f, wall) in enumerate(pool.imap_unordered(chunk_task, tasks)):
                if k % 20 == 0:
                    print(f'{k+1}/{len(tasks)} {os.path.basename(os.path.dirname(f))}/{os.path.basename(f)} '
                          f'{wall:.0f} s, elapsed {(time.time()-t0)/60:.1f} min', flush=True)
        print('all done', flush=True)
