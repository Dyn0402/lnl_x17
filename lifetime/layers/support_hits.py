#!/usr/bin/env python3
"""support_hits.py -- fraction of leptons that touch each support concept, and the radius each layer needs
(lifetime/layers/MECHANICS.md section 3).  Uses support_map.sample().  Straight tracks from the decay vertex, no scattering.
Boxes are along the four diagonals (45, 135, ...): coordinate a along the diagonal, b across it, z along the beam.
Run: python3 support_hits.py   -> out/support_hits.csv, out/support_layer_radius.csv
"""
import csv, json
import numpy as np
from pathlib import Path
import support_map as SM
OUT = SM.OUT

def lepton_set(S, mask):
    """tracks (vertex xyz, unit direction, |p|) for all leptons with cos>0.02 of the masked pairs"""
    V, U, P = [], [], []
    for p, a, c in ((S['p1'], S['a1'], S['c1']), (S['p2'], S['a2'], S['c2'])):
        m = mask & (c > 0.02)
        V.append(S['v'][m]); U.append(p[m] / a[m, None]); P.append(a[m])
    return np.concatenate(V), np.concatenate(U), np.concatenate(P)

def hits_diag_box(V, U, a1, a2, hw, z1, z2):
    """leptons crossing the box a in [a1,a2], |b|<hw, z in [z1,z2] on the (folded) 45-degree diagonal.  Fold by |x|,|y|: symmetric under the four boxes."""
    vx, vy, vz = np.abs(V[:, 0]), np.abs(V[:, 1]), V[:, 2]
    ux, uy, uz = np.abs(U[:, 0]), np.abs(U[:, 1]), U[:, 2]
    # folding |x|: track reflects at x=0, not a straight line; treat the track as straight in the unfolded plane, then fold the point
    # -> do the test on sampled points instead: exact enough for boxes far from the axis (>= a1 > 5 mm)
    zs = np.linspace(z1, z2, 9)
    hit = np.zeros(len(V), bool)
    # sample the track at fine steps in the box's z range; the box is thin in a only when a2-a1 is small, so sample in path length too
    n = 60
    for t in np.linspace(0, 1, n):
        z = z1 + t * (z2 - z1)
        s = (z - V[:, 2]) / U[:, 2]
        ok = s > 0
        x = np.abs(V[:, 0] + s * U[:, 0]); y = np.abs(V[:, 1] + s * U[:, 1])
        a = (x + y) / np.sqrt(2); b = (x - y) / np.sqrt(2)
        hit |= ok & (a >= a1) & (a <= a2) & (np.abs(b) <= hw)
    return hit

def hits_ring(V, U, r_in, w, z1, z2):
    hit = np.zeros(len(V), bool)
    for t in np.linspace(0, 1, 40):
        z = z1 + t * (z2 - z1); s = (z - V[:, 2]) / U[:, 2]
        r = np.hypot(V[:, 0] + s * U[:, 0], V[:, 1] + s * U[:, 1])
        hit |= (s > 0) & (r >= r_in) & (r <= r_in + w)
    return hit

def hits_ring_dense(V, U, r_in, w, z1, z2):
    """exact for a thin ring: the radial coordinate along a straight track is monotone after its closest approach; sample finely in z"""
    hit = np.zeros(len(V), bool)
    for z in np.linspace(z1, z2, 200):
        s = (z - V[:, 2]) / U[:, 2]
        r = np.hypot(V[:, 0] + s * U[:, 0], V[:, 1] + s * U[:, 1])
        hit |= (s > 0) & (r >= r_in) & (r <= r_in + w)
    return hit

if __name__ == '__main__':
    rows = []
    sets = {}
    for window in ('toy', 'mm'):
        S = SM.sample(2_000_000, window)
        for name, mask in (('fwd', S['sel'] & (S['c1'] > .1) & (S['c2'] > .1)), ('any', S['sel'])):
            sets[(window, name)] = lepton_set(S, mask)
    # supports: (label, function)
    stackz = (0.11, 1.15)          # the 4 x 200 um stack, backing to far face
    supports = [
        ('ring r_in=12, 1 mm wide, height of the stack (0.1-1.2 mm)', lambda V, U: hits_ring_dense(V, U, 12, 1.0, 0.1, 1.2)),
        ('ring r_in=16, 1 mm wide, height of the stack', lambda V, U: hits_ring_dense(V, U, 16, 1.0, 0.1, 1.2)),
        ('ring r_in=20, 1 mm wide, height of the stack', lambda V, U: hits_ring_dense(V, U, 20, 1.0, 0.1, 1.2)),
        ('ring r_in=20, 1 mm wide, 3 mm tall (-1..2 mm)', lambda V, U: hits_ring_dense(V, U, 20, 1.0, -1.0, 2.0)),
        ('ring r_in=30, 1 mm wide, 3 mm tall (-1..2 mm)', lambda V, U: hits_ring_dense(V, U, 30, 1.0, -1.0, 2.0)),
        ('octagon corners beyond r=15 (a=15..21, 3-6 mm wide, stack height; plastic)', lambda V, U: hits_diag_box(V, U, 15, 21, 3.0, 0.1, 1.2)),
        ('brackets in diagonal gaps: 2 mm wide, a>=27 mm, z -1..2 mm', lambda V, U: hits_diag_box(V, U, 27, 45, 1.0, -1.0, 2.0)),
        ('SiPM boards on the facets: 6 mm wide, a=21..27 mm, z -1..2 mm', lambda V, U: hits_diag_box(V, U, 21, 27, 3.0, -1.0, 2.0)),
        ('SiPM boards moved out: 6 mm wide, a=32..38 mm, z -1..2 mm', lambda V, U: hits_diag_box(V, U, 32, 38, 3.0, -1.0, 2.0)),
        ('whole diagonal wedge sector 30 mm wide, a>=15, z -1..2 mm (a flat holder arm)', lambda V, U: hits_diag_box(V, U, 15, 60, 15.0, -1.0, 2.0)),
    ]
    for lab, f in supports:
        row = dict(support=lab)
        for key, (V, U, P) in sets.items():
            row[f'{key[1]}_{key[0]}'] = round(float(f(V, U).mean()) * 100, 4)
        rows.append(row); print(row)
    with open(OUT / 'support_hits.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    # layer radius: percentiles of the crossing radius at the far face (the widest) per concept
    G = json.load(open(SM.Path(__file__).parent / 'geometry_proposal.json'))
    rr = []
    S = SM.sample(2_000_000, 'mm'); mask = S['sel'] & (S['c1'] > .1) & (S['c2'] > .1)
    for c in G['concepts']:
        for L in c['layers']:
            x, y, p, cc = SM.crossings(S, mask, L['z_far_mm']); r = np.hypot(x, y)
            rr.append(dict(concept=c['name'], layer=L['layer'], z_far=L['z_far_mm'], r90=np.percentile(r, 90), r99=np.percentile(r, 99), r999=np.percentile(r, 99.9)))
    with open(OUT / 'support_layer_radius.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rr[0])); w.writeheader(); w.writerows(rr)
    for r in rr: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
