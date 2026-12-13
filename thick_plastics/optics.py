#!/usr/bin/env python3
"""optics.py -- a photon ray tracer for the thick PVT plate and its light guides (lnl_x17 thick_plastics/PLATE_SIZE.md).

    python3 thick_plastics/optics.py run        # all configurations -> out/optics_*.csv (~10-20 min)
    python3 thick_plastics/optics.py quick      # the baseline only, small statistics

The plate and each light guide are convex polyhedra (lists of planes).  A photon is emitted isotropically at a point
in the plate and followed from face to face until it is absorbed in the bulk, lost at a wrapping, or reaches a
photocathode.  At every face:
  * a wrapped face (air gap, then the wrapping): total internal reflection when n sin(theta) > 1, with a small loss
    per bounce for the surface quality; otherwise Fresnel reflection, else the photon leaves into the air gap and the
    wrapping returns it with probability R_wrap (specular: the mirror direction; diffuse: Lambertian, refracted back);
  * a glued joint (plate -> guide, n 1.58 -> 1.49): Fresnel and refraction, total reflection beyond 70.6 deg;
  * the guide's exit face: a photon inside the photocathode disk is counted (optical grease, no loss); elsewhere the
    face is wrapped.
Not included: the emission spectrum (one wavelength, 425 nm), self-absorption beyond the bulk attenuation length, the
PMT's angular response, re-emission, and the photocathode's non-uniformity.

Numbers (sources in PLATE_SIZE.md section 4): PVT n = 1.58, 10,000 photons/MeV (EJ-200 / BC-408 class), bulk
attenuation 380 cm; UVT acrylic guide n = 1.49, 300 cm (scanned 150 and 600 cm); bialkali QE 0.25 at 425 nm; 2-inch tube active diameter 46 mm,
3-inch 70 mm, 5-inch 110 mm.
"""
from __future__ import annotations

import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
N_PVT, N_PMMA = 1.58, 1.49
YIELD = 10_000.0          # photons per MeV
QE = 0.25
C_CM_NS = 29.9792458


@dataclass
class Face:
    n: np.ndarray            # outward unit normal
    d: float                 # plane: n.x = d
    kind: str                # 'wrap' | 'link' | 'pmt'
    links: list = field(default_factory=list)     # for 'link': [(cell index, test(x) -> bool mask)]
    pmt: tuple | None = None                      # for 'pmt': (centre, radius, channel)


@dataclass
class Cell:
    faces: list
    n_ref: float
    att_cm: float


def plane(p0, p1, p2, inside):
    """the plane through three points, normal pointing away from `inside`."""
    p0, p1, p2, inside = map(lambda a: np.asarray(a, float), (p0, p1, p2, inside))
    nn = np.cross(p1 - p0, p2 - p0)
    nn /= np.linalg.norm(nn)
    if nn @ (inside - p0) > 0:
        nn = -nn
    return nn, float(nn @ p0)


@dataclass
class Setup:
    U: float = 64.0          # plate, across (cm)
    V: float = 58.0          # plate, along the beam (cm)
    T: float = 5.0           # depth (cm)
    ends: str = 'v'          # 'v': guides on the two beam ends (edges of length U); 'u': on the two side ends
    pmts_per_end: int = 1
    pmt_d: float = 4.6       # photocathode active diameter (cm)
    guide_L: float = 30.0    # fish-tail length (cm)
    wrap: str = 'spec'       # 'spec' (aluminised mylar / ESR), 'diff' (Tyvek / white paint), 'black'
    R_wrap: float = 0.95
    R_tir: float = 0.998     # survival per total internal reflection (surface quality; scanned 0.995-0.9995)
    att_plate: float = 380.0
    att_guide: float = 300.0     # UVT acrylic at 425 nm (scanned 150-600)
    guide_wrap: str = 'spec'

    def build(self):
        U, V, T = self.U, self.V, self.T
        # plate frame: x = u, y = v, z = depth (0 = front face, toward the target)
        cells = []
        pf = [Face(np.array([0, 0, -1.0]), 0.0, 'wrap'), Face(np.array([0, 0, 1.0]), T, 'wrap'),
              Face(np.array([1.0, 0, 0]), U / 2, 'wrap'), Face(np.array([-1.0, 0, 0]), U / 2, 'wrap'),
              Face(np.array([0, 1.0, 0]), V / 2, 'wrap'), Face(np.array([0, -1.0, 0]), V / 2, 'wrap')]
        cells.append(Cell(pf, N_PVT, self.att_plate))
        # guides: on the faces +-y (ends 'v': the edge runs along x, length U) or +-x (ends 'u': edge length V)
        ax, ed = (1, U) if self.ends == 'v' else (0, V)        # axis normal to the end face, edge length
        other = 1 - ax
        k = self.pmts_per_end
        w_in = ed / k
        side = self.pmt_d                 # exit square side = photocathode diameter (the disk is inscribed)
        ch = 0
        for sgn, fi in ((+1, 2 + 2 * (ax == 1)), (-1, 3 + 2 * (ax == 1))):
            face = pf[fi]
            if self.guide_L <= 0:                 # no guide: the tubes sit on the plate's end face (optical grease)
                face.kind = 'pmt'
                face.pmt = []
                for j in range(k):
                    c_mid = -ed / 2 + (j + 0.5) * ed / k
                    cen = np.zeros(3)
                    cen[ax], cen[other], cen[2] = sgn * (V / 2 if ax == 1 else U / 2), c_mid, T / 2
                    face.pmt.append((cen, min(self.pmt_d, T) / 2, ch))
                    ch += 1
                continue
            face.kind = 'link'
            half = (ed / 2) if ax == 1 else (V / 2)
            for j in range(k):
                c_lo = -ed / 2 + j * w_in
                c_hi = c_lo + w_in
                c_mid = 0.5 * (c_lo + c_hi)
                e0 = sgn * (V / 2 if ax == 1 else U / 2)             # end face position along ax
                e1 = e0 + sgn * self.guide_L

                def P(a_pos, o_pos, z):
                    p = np.zeros(3)
                    p[ax], p[other], p[2] = a_pos, o_pos, z
                    return p
                zc = T / 2
                ins = P(0.5 * (e0 + e1), c_mid, zc)
                # entrance rectangle: o in [c_lo, c_hi], z in [0, T]; exit square: o = c_mid +- side/2, z = zc +- side/2
                A = [P(e0, c_lo, 0), P(e0, c_hi, 0), P(e0, c_hi, T), P(e0, c_lo, T)]
                B = [P(e1, c_mid - side / 2, zc - side / 2), P(e1, c_mid + side / 2, zc - side / 2),
                     P(e1, c_mid + side / 2, zc + side / 2), P(e1, c_mid - side / 2, zc + side / 2)]
                gf = []
                nn, dd = plane(A[0], A[1], A[2], ins)
                gf.append(Face(nn, dd, 'link'))                      # back to the plate
                nn, dd = plane(B[0], B[1], B[2], ins)
                centre = P(e1, c_mid, zc)
                gf.append(Face(nn, dd, 'pmt', pmt=[(centre, self.pmt_d / 2, ch)]))
                for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):        # the four tapered sides
                    nn, dd = plane(A[a], A[b], B[b], ins)
                    gf.append(Face(nn, dd, 'wrap'))
                gi = len(cells)
                cells.append(Cell(gf, N_PMMA, self.att_guide))
                gf[0].links = [(0, None)]
                lo, hi = c_lo, c_hi
                face.links.append((gi, (other, lo, hi)))
                ch += 1
        self.n_ch = ch
        return cells


def fresnel(n1, n2, ci):
    """unpolarised reflectance, ci = cos(incidence) > 0."""
    s2 = (n1 / n2) ** 2 * (1 - ci ** 2)
    ct = np.sqrt(np.clip(1 - s2, 0, 1))
    rs = ((n1 * ci - n2 * ct) / (n1 * ci + n2 * ct)) ** 2
    rp = ((n1 * ct - n2 * ci) / (n1 * ct + n2 * ci)) ** 2
    return np.where(s2 >= 1, 1.0, 0.5 * (rs + rp))


def iso(rng, n):
    c = rng.uniform(-1, 1, n)
    p = rng.uniform(0, 2 * np.pi, n)
    s = np.sqrt(1 - c * c)
    return np.stack([s * np.cos(p), s * np.sin(p), c], 1)


def lambert_in(rng, nrm, n_in):
    """directions re-entering a medium of index n_in through a face of outward normal nrm (per row) after a
    Lambertian reflection in the air gap."""
    m = len(nrm)
    ca = np.sqrt(rng.uniform(0, 1, m))           # cos in air, Lambertian
    sa = np.sqrt(1 - ca ** 2)
    ss = sa / n_in
    cs = np.sqrt(1 - ss ** 2)
    ph = rng.uniform(0, 2 * np.pi, m)
    ref = np.where(np.abs(nrm[:, 0:1]) < 0.9, [[1.0, 0, 0]], [[0, 1.0, 0]])
    e1 = np.cross(nrm, ref)
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    e2 = np.cross(nrm, e1)
    return -cs[:, None] * nrm + ss[:, None] * (np.cos(ph)[:, None] * e1 + np.sin(ph)[:, None] * e2)


def trace(setup: Setup, X0, rng, max_steps=4000):
    """X0: (n,3) emission points in the plate.  Returns channel hit (-1 = lost), path time (ns), number of steps."""
    cells = setup.build()
    n = len(X0)
    X = np.array(X0, float)
    D = iso(rng, n)
    cell = np.zeros(n, int)
    tau = rng.exponential(1.0, n)               # optical depth left before bulk absorption
    alive = np.ones(n, bool)
    hit = np.full(n, -1, int)
    tns = np.zeros(n)
    nst = np.zeros(n, int)
    for step in range(max_steps):
        idx = np.nonzero(alive)[0]
        if not len(idx):
            break
        for ci, C in enumerate(cells):
            sel = idx[cell[idx] == ci]
            if not len(sel):
                continue
            x, d = X[sel], D[sel]
            Nn = np.array([f.n for f in C.faces])                 # (F,3)
            Dd = np.array([f.d for f in C.faces])
            dn = d @ Nn.T                                         # (m,F)
            xn = x @ Nn.T
            with np.errstate(divide='ignore', invalid='ignore'):
                t = np.where(dn > 1e-12, (Dd[None, :] - xn) / dn, np.inf)
            t = np.where(t < -1e-9, np.inf, np.maximum(t, 0))
            fi = np.argmin(t, 1)
            tt = t[np.arange(len(sel)), fi]
            # bulk absorption
            need = tt / C.att_cm
            absb = tau[sel] < need
            tau[sel] -= np.where(absb, 0, need)
            alive[sel[absb]] = False
            keep = ~absb
            sel, tt, fi, d = sel[keep], tt[keep], fi[keep], d[keep]
            X[sel] = X[sel] + tt[:, None] * d
            tns[sel] += tt * C.n_ref / C_CM_NS
            nst[sel] += 1
            for f_i, F in enumerate(C.faces):
                m = fi == f_i
                if not m.any():
                    continue
                s = sel[m]
                dd = D[s]
                c = dd @ F.n                                      # cos incidence (>0)
                if F.kind == 'pmt':
                    inside = np.zeros(len(s), bool)
                    for cen, r, chn in F.pmt:
                        mi = np.linalg.norm(X[s] - cen, axis=1) <= r
                        hit[s[mi]] = chn
                        inside |= mi
                    alive[s[inside]] = False
                    s, dd, c = s[~inside], dd[~inside], c[~inside]
                    kind = setup.guide_wrap if C is not cells[0] else setup.wrap
                elif F.kind == 'link':
                    # which neighbour
                    tgt = np.full(len(s), -1)
                    for gi, test in F.links:
                        if test is None:
                            tgt[:] = gi
                        else:
                            o, lo, hi = test
                            q = X[s, o]
                            tgt[(q >= lo - 1e-9) & (q <= hi + 1e-9)] = gi
                    n1 = C.n_ref
                    for gi in np.unique(tgt):
                        mm = tgt == gi
                        ss_, d2, c2 = s[mm], dd[mm], c[mm]
                        n2 = cells[gi].n_ref
                        R = fresnel(n1, n2, c2)
                        refl = rng.uniform(0, 1, len(ss_)) < R
                        D[ss_[refl]] = d2[refl] - 2 * c2[refl, None] * F.n
                        tr = ~refl
                        eta = n1 / n2
                        ct = np.sqrt(np.clip(1 - eta ** 2 * (1 - c2[tr] ** 2), 0, 1))
                        D[ss_[tr]] = eta * d2[tr] + (ct - eta * c2[tr])[:, None] * F.n
                        cell[ss_[tr]] = gi
                        # nudge across the joint
                        X[ss_[tr]] += 1e-7 * F.n
                    continue
                else:
                    kind = setup.wrap if C is cells[0] else setup.guide_wrap
                if not len(s):
                    continue
                # wrapped face: TIR, Fresnel, then the wrapping
                nin = C.n_ref
                tir = nin ** 2 * (1 - c ** 2) >= 1
                R = fresnel(nin, 1.0, c)
                u = rng.uniform(0, 1, len(s))
                spec = tir | (u < R)
                lost_tir = tir & (rng.uniform(0, 1, len(s)) > setup.R_tir)
                out = ~spec
                D[s[spec]] = dd[spec] - 2 * c[spec, None] * F.n
                alive[s[lost_tir]] = False
                so = s[out]
                if kind == 'black' or not len(so):
                    alive[so] = False
                    continue
                back = rng.uniform(0, 1, len(so)) < setup.R_wrap
                alive[so[~back]] = False
                sb = so[back]
                if kind == 'spec':
                    D[sb] = dd[out][back] - 2 * c[out][back, None] * F.n
                else:
                    D[sb] = lambert_in(rng, np.repeat(F.n[None, :], len(sb), 0), nin)
                X[s] -= 1e-7 * F.n                                # stay inside
    alive_left = alive.sum()
    return hit, tns, nst, alive_left


def grid_points(setup, nu=9, nv=9, depths=(0.5,), n_per=4000, rng=None, quadrant=True):
    """emission points on a grid of the face; depths as a fraction of T."""
    us = np.linspace(-setup.U / 2 + 1, setup.U / 2 - 1, nu)
    vs = np.linspace(-setup.V / 2 + 1, setup.V / 2 - 1, nv)
    pts = [(u, v, f * setup.T) for u in us for v in vs for f in depths]
    return pts


def run_map(setup, pts, n_per, rng):
    X0 = np.repeat(np.array(pts), n_per, 0)
    hit, tns, nst, left = trace(setup, X0, rng)
    nch = setup.n_ch
    rows = []
    for i, p in enumerate(pts):
        h = hit[i * n_per:(i + 1) * n_per]
        t = tns[i * n_per:(i + 1) * n_per]
        r = dict(u=p[0], v=p[1], z=p[2])
        for ch in range(nch):
            m = h == ch
            r[f'eff{ch}'] = m.mean()
            r[f't{ch}'] = np.median(t[m]) if m.sum() > 5 else np.nan
            r[f'tq{ch}'] = (np.percentile(t[m], 84) - np.percentile(t[m], 16)) / 2 if m.sum() > 5 else np.nan
        rows.append(r)
    return rows, left


def summarise(df, setup):
    import pandas as pd   # noqa: F401
    nch = setup.n_ch
    k = setup.pmts_per_end
    eA = df[[f'eff{c}' for c in range(k)]].sum(1)               # end A (+)
    eB = df[[f'eff{c}' for c in range(k, 2 * k)]].sum(1)        # end B (-)
    tot = eA + eB
    gm = np.sqrt(eA * eB)
    pe = tot * YIELD * QE
    return dict(eff_mean=tot.mean(), pe_per_MeV=pe.mean(), pe_min=pe.min(), pe_max=pe.max(),
                nonunif_rms=tot.std() / tot.mean(), max_over_min=tot.max() / tot.min(),
                gm_rms=gm.std() / gm.mean(), endA_rms=eA.std() / eA.mean(),
                endA_far_over_near=(eA[df.v == df.v.min()].mean() / eA[df.v == df.v.max()].mean()) if setup.ends == 'v'
                else (eA[df.u == df.u.min()].mean() / eA[df.u == df.u.max()].mean()),
                stoch_term=np.sqrt(1.2 / pe.mean()))


CONFIGS = {
    # name: Setup kwargs
    'base_v_2in': dict(),                                                 # beam ends, one 2" per end, specular wrap
    'base_u_2in': dict(ends='u'),                                         # side ends
    'v_3in': dict(pmt_d=7.0),
    'v_5in': dict(pmt_d=11.0),
    'v_2x2in': dict(pmts_per_end=2),
    'v_3x2in': dict(pmts_per_end=3),
    'v_2x3in': dict(pmts_per_end=2, pmt_d=7.0),
    'v_2in_diff': dict(wrap='diff', R_wrap=0.92),
    'v_2in_black': dict(wrap='black'),
    'v_2in_L15': dict(guide_L=15.0),
    'v_2in_L45': dict(guide_L=45.0),
    'v_2in_att200': dict(att_plate=200.0),
    'v_2in_gatt150': dict(att_guide=150.0),
    'v_2in_gatt600': dict(att_guide=600.0),
    'v_2in_tir9995': dict(R_tir=0.9995),
    'v_2in_tir995': dict(R_tir=0.995),
    'v_2in_tir99': dict(R_tir=0.99),
    'u_2x2in': dict(ends='u', pmts_per_end=2),
    'v_direct_1x2in': dict(guide_L=0.0),
    'v_direct_3x2in': dict(guide_L=0.0, pmts_per_end=3),
    'v_direct_6x2in': dict(guide_L=0.0, pmts_per_end=6),
    'v_2in_70x70': dict(U=70.0, V=70.0),
    'v_2in_76x69': dict(U=76.0, V=69.0),
}


def main():
    import pandas as pd
    OUT.mkdir(exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    rng = np.random.default_rng(11)
    names = ['base_v_2in'] if what == 'quick' else list(CONFIGS)
    if len(sys.argv) > 2:
        names = sys.argv[2:]
    import os
    n_per = int(os.environ.get('N_PER', 1500 if what == 'quick' else 16000))
    summ = []
    for name in names:
        t0 = time.time()
        st = Setup(**CONFIGS[name])
        pts = grid_points(st, 9, 9, depths=(0.5,))
        rows, left = run_map(st, pts, n_per, rng)
        df = pd.DataFrame(rows)
        df.to_csv(OUT / f'optics_map_{name}.csv', index=False)
        s = summarise(df, st)
        s.update(name=name, left_alive=int(left), seconds=round(time.time() - t0), **CONFIGS[name])
        summ.append(s)
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in s.items()}, flush=True)
    if what != 'quick' and len(sys.argv) <= 2:
        pd.DataFrame(summ).to_csv(OUT / 'optics_summary.csv', index=False)


if __name__ == '__main__':
    main()
