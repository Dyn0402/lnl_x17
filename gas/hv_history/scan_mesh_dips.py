#!/usr/bin/env python3
"""scan_mesh_dips.py -- mesh (resist) discharges per gas at n_TOF July 2026, from the CAEN hv_monitor.csv logs.

Runs on lxplus: `ssh lxplus python3 - < scan_mesh_dips.py > mesh_dips_subruns.csv` (reads /eos directly, interactive).
For each run and sub-run, and each MX17 chamber's resist channel (hv_channels.resist, fallback card 5 ch 1-4): the time
the channel was held within 2 % of a set value >= 300 V, and the number of dips (vmon more than 4 V below the set value
after being within 2 %), counted once per dip. A dip is the CAEN supply recharging the mesh after a discharge.
"""
import os, sys, csv, json, glob, datetime
ROOT = '/eos/experiment/ntof/data/x17/july_beam/runs'
W = csv.writer(sys.stdout)
W.writerow(['run', 'subrun', 'det', 'gas', 't_start', 'set_V', 'held_s', 'n_dips', 'imon_med_uA'])


def ts(s):
    try:
        return datetime.datetime.strptime(s, '%Y-%m-%d %H:%M:%S')
    except Exception:
        return None


for cfgf in sorted(glob.glob(f'{ROOT}/run_*/run_config.json')):
    rdir = os.path.dirname(cfgf)
    try:
        cfg = json.load(open(cfgf))
    except Exception:
        continue
    dets = []
    for d in cfg.get('detectors', []):
        ch = d.get('hv_channels', {})
        if d.get('det_type') == 'mx17' and 'resist' in ch:
            dets.append((d['name'], ch['resist']))
    if not dets:
        dets = [(f'5:{k}', [5, k]) for k in (1, 2, 3, 4)]
    gas = cfg.get('gas', '')
    for hv in sorted(glob.glob(f'{rdir}/*/hv_monitor.csv')):
        sub = os.path.basename(os.path.dirname(hv))
        try:
            rows = list(csv.DictReader(open(hv)))
        except Exception:
            continue
        if len(rows) < 3:
            continue
        for name, (c, k) in dets:
            key = f'{c}:{k}'
            if f'{key} vmon' not in rows[0]:
                continue
            try:
                vs = [float(r[f'{key} vmon']) for r in rows]
                s0 = [float(r[f'{key} v0']) for r in rows]
                im = sorted(float(r[f'{key} imon']) for r in rows)
                tt = [ts(r['timestamp']) for r in rows]
            except Exception:
                continue
            held, dips, ok, setv = 0.0, 0, False, 0
            for i in range(1, len(rows)):
                if s0[i] < 300 or s0[i] != s0[i - 1]:
                    ok = False
                    continue
                if abs(vs[i] - s0[i]) <= 0.02 * s0[i]:
                    if tt[i] and tt[i - 1]:
                        held += (tt[i] - tt[i - 1]).total_seconds()
                    if abs(vs[i] - s0[i]) <= 2:
                        ok = True
                    setv = s0[i]
                elif ok and vs[i] < s0[i] - 4:
                    dips += 1
                    ok = False
            if held > 0:
                W.writerow([os.path.basename(rdir), sub, name, gas, rows[0]['timestamp'], setv, round(held), dips,
                            round(im[len(im) // 2], 3)])
    sys.stdout.flush()
