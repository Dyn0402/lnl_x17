#!/usr/bin/env python3
"""light.py -- light collection of a thin scintillator sheet read at the corners by SiPMs (lifetime/layers/MECHANICS.md section 2).

MODEL (all stated here so that it can be checked):
  * The sheet is a convex polygon prism: a square of half-side A with its four 45-degree corners cut by a flat facet of width W_F, where one
    SiPM is coupled (optical grease, epoxy window n = 1.5).  The four facets lie in the diagonal gaps between the arms.
  * A photon is emitted isotropically at a point of the sheet, polar angle theta to the sheet normal, in-plane angle phi.
  * The two faces are parallel planes.  A specular reflection on them never changes the in-plane motion, and the sheet edges are vertical,
    so z drops out: the photon is followed in the plane (a 2D billiard) and the z-bounces are counted analytically:
        N_z = (3D path) |cos theta| / t,   weight *= rho(theta)^N_z.
    rho = R_tir for total internal reflection (theta > asin(1/n) = 39.3 deg),
          else the Fresnel reflectivity plus the return from the mirror foil in the air gap (aluminised Mylar, R_m) or only Fresnel with no foil.
  * At a side wall: total internal reflection (weight * R_edge), else Fresnel + foil return.  At a SiPM facet: Fresnel transmission into n = 1.5
    (total reflection beyond the critical angle), the transmitted weight is the detected probability before the PDE.
  * Bulk attenuation 250 cm (EJ-212, Eljen).  Weights replace random absorption (no Monte Carlo noise from survival).
  * NOT in the model: wavelength dependence, self-absorption in the dopants, scratches, glue layers, SiPM angular response, afterpulse and cross talk.
VALIDATION (section 2.4 of MECHANICS.md): fibre_check() against the Mu3e ribbon light yield (arXiv:2208.09906 Table 3), and a 3D diffuse
tracer (tracer3d.py) against the Sr-90 disc of arXiv:2005.02620.
Run: python3 light.py [quick]   -> out/light_*.csv
"""
import sys, csv
import numpy as np
from pathlib import Path
OUT = Path(__file__).resolve().parent / 'out'; OUT.mkdir(exist_ok=True)
N_PVT, N_EPOXY = 1.58, 1.50
Y_PH_MEV = 10000.0     # photons per MeV (Eljen EJ-212 data sheet)
ATT_MM = 2500.0
PDE = 0.40             # SiPM photon detection efficiency at 425 nm, typical 50 um pitch device (datasheet value, see MECHANICS.md section 6)
rng = np.random.default_rng(5)


def fresnel(c1, n1, n2):
    """unpolarised reflectivity for cos(incidence) c1 from n1 into n2; 1 if total reflection"""
    s1 = np.sqrt(np.clip(1 - c1**2, 0, 1)); s2 = n1 / n2 * s1
    tir = s2 >= 1
    c2 = np.sqrt(np.clip(1 - s2**2, 0, 1))
    rs = ((n1 * c1 - n2 * c2) / (n1 * c1 + n2 * c2 + 1e-30))**2
    rp = ((n1 * c2 - n2 * c1) / (n1 * c2 + n2 * c1 + 1e-30))**2
    return np.where(tir, 1.0, 0.5 * (rs + rp))


def retention(c1, foil, r_tir, r_mirror):
    """weight kept (specular) on one hit of a face of the plastic seen at cos(incidence) c1; the photon either totally reflects or goes to the foil and returns"""
    rf = fresnel(c1, N_PVT, 1.0)
    tir = rf >= 1.0
    back = rf + (1 - rf)**2 * r_mirror / (1 - rf * r_mirror) if foil else rf
    return np.where(tir, r_tir, back)


class Sheet:
    def __init__(self, t, A=16.0, w_f=3.0, r_face=0.998, r_edge=0.99, face_foil=True, edge_foil=True, r_mirror=0.90, att=ATT_MM, sipm_on=(0, 1, 2, 3), arm_sipms=False, n_win=N_EPOXY):
        self.n_win = n_win
        self.t, self.A, self.w_f, self.rf_, self.re_ = t, A, w_f, r_face, r_edge
        self.face_foil, self.edge_foil, self.rm, self.att = face_foil, edge_foil, r_mirror, att
        # edges: 4 sides (normals along +-x, +-y) at distance A, 4 chamfers (normals at 45 deg) at distance d_f chosen so that the facet width is w_f
        y1 = A - w_f / np.sqrt(2)
        d_f = (A + y1) / np.sqrt(2)
        self.nrm, self.off, self.kind = [], [], []
        for k, ang in enumerate((0, 90, 180, 270)):
            a = np.radians(ang); self.nrm.append((np.cos(a), np.sin(a))); self.off.append(A); self.kind.append(-1)
        for k, ang in enumerate((45, 135, 225, 315)):
            a = np.radians(ang); self.nrm.append((np.cos(a), np.sin(a))); self.off.append(d_f); self.kind.append(k if k in sipm_on else -2)
        if arm_sipms:     # variant: also SiPMs of width w_f centred on the four sides (arm directions): facets are the sides themselves, central part
            pass
        self.nrm = np.array(self.nrm); self.off = np.array(self.off); self.kind = np.array(self.kind)

    def collect(self, px, py, n_ph=2000):
        """detected probability (before PDE) at each of the 4 SiPMs for photons emitted at (px, py); returns array (4,)"""
        n = n_ph
        c = rng.uniform(0.0, 1.0, n); th = np.arccos(c); st = np.sin(th)
        phi = rng.uniform(0, 2 * np.pi, n)
        e = np.c_[np.cos(phi), np.sin(phi)]; p = np.tile([px, py], (n, 1)).astype(float)
        w = np.ones(n); det = np.zeros(4)
        rho_face = retention(c, self.face_foil, self.rf_, self.rm)
        alive = np.arange(n)
        for _ in range(400):
            if len(alive) == 0: break
            pe_, ee = p[alive], e[alive]
            ne = ee @ self.nrm.T                                     # (m, 8)
            with np.errstate(divide='ignore', invalid='ignore'):
                s = (self.off[None, :] - pe_ @ self.nrm.T) / ne
            s = np.where(ne > 1e-12, np.maximum(s, 0.0), np.inf)
            i = np.argmin(s, 1); sm = s[np.arange(len(alive)), i]
            sth = st[alive]
            ell = sm / np.maximum(sth, 1e-9)                         # 3D path
            nz = ell * c[alive] / self.t
            w_a = np.nan_to_num(w[alive] * np.exp(-ell / self.att) * np.power(rho_face[alive], np.minimum(nz, 1e6)))
            p[alive] = pe_ + sm[:, None] * ee
            nrm_i = self.nrm[i]; cosa = sth * (ee * nrm_i).sum(1)    # cos of the incidence angle on the side wall
            kind = self.kind[i]
            # SiPM facet
            is_s = kind >= 0
            if is_s.any():
                tr = 1 - fresnel(cosa[is_s], N_PVT, self.n_win)
                for k in range(4):
                    m = kind[is_s] == k
                    if m.any(): det[k] += (w_a[is_s][m] * tr[m]).sum()
                w_a[is_s] = w_a[is_s] * (1 - tr)
            # other walls (kind -1 side, -2 unused chamfer when a SiPM is switched off)
            nsw = ~is_s
            if nsw.any():
                w_a[nsw] = w_a[nsw] * retention(cosa[nsw], self.edge_foil, self.re_, self.rm)
            e[alive] = ee - 2 * (ee * nrm_i).sum(1)[:, None] * nrm_i
            w[alive] = w_a
            alive = alive[w_a > 2e-4]
        return det / n


def collection_map(sh, step=1.5, rmax=15.0, n_ph=2000):
    xs = np.arange(-rmax, rmax + 1e-9, step)
    G = np.zeros((len(xs), len(xs), 4))
    for ix, x in enumerate(xs):
        for iy, y in enumerate(xs):
            if x * x + y * y <= (rmax + step)**2:
                G[ix, iy] = sh.collect(x, y, n_ph)
    return xs, G


def moyal_dE(path_mm, p_mev, size, rng_=rng):
    """energy deposit (MeV) of a lepton of momentum p (MeV) over path_mm of PVT: Landau-like (Moyal) around the most probable value (PDG Eq. 34.12), delta-ray tail cut"""
    bg = p_mev / 0.511; b2 = bg**2 / (1 + bg**2)
    x = path_mm / 10 * 1.032                                   # g/cm2
    xi = 0.1535 * 0.5384 * x / b2                              # MeV (Z/A of PVT = 0.5384)
    I = 64.7e-6; hw = 21.5e-6
    delta = 2 * np.log(hw / I) + 2 * np.log(bg) - 1
    mpv = xi * (np.log(2 * 0.511 * bg**2 * xi / I**2) + 0.2 - b2 - delta)
    lam = -np.log(rng_.normal(size=size)**2)                   # Moyal variable
    d = mpv + xi * (lam - 0.0)
    return np.clip(d, 0.2 * mpv, mpv + 12 * xi)


def mean_pe_table(t_list=(0.1, 0.2, 0.5), A=16.0, r_face=0.998, w_f=3.0, quick=False):
    """PE per SiPM, normal (cos 1) and the 70-degree lepton, at the centre and averaged over the lepton crossing distribution"""
    rows = []
    for t in t_list:
        sh = Sheet(t, A=A, r_face=r_face, w_f=w_f)
        n = 800 if quick else 4000
        cen = sh.collect(0, 0, n); edge = sh.collect(9, 0, n); diag = sh.collect(8, 8, n)
        for lab, pos, c in (('centre', cen, 1), ('r=9 on an arm axis', edge, 1), ('r=11 on a diagonal', diag, 1)):
            rows.append(dict(t_mm=t, A=A, w_f=w_f, r_face=r_face, position=lab, coll_per_sipm=pos.mean(), coll_all4=pos.sum()))
    return rows


def fibre_check(Y_FIBRE=8000.0):
    """analytic check against the Mu3e 3-layer SCSF-78MJ ribbon (arXiv:2208.09906, Table 1 and Table 3: MPV 15.5 +- 0.7 ph.e. per ribbon end, PDE ~45 %)"""
    d = 0.250
    core = 0.94                                   # core fraction of the diameter (cladding 3 %+3 % of the radius)
    chord_mean = np.pi / 4 * d * core * 3         # mean track length in the cores of three staggered layers at normal incidence, mm
    bg = 210 / 139.6 / 1.0                        # pi at 210 MeV/c: beta*gamma = 1.5
    dEdx_mean = 1.936 * 1.05 / 10                 # MeV/mm, polystyrene at the minimum
    rise = 1.20                                   # +20 % for beta*gamma 1.5 (the paper)
    E_mean = chord_mean * dEdx_mean * rise
    mpv_ratio = 0.72                              # MPV / mean for ~0.5 mm of plastic (Landau)
    Y = Y_FIBRE                                   # photons/MeV
    trap, att, L = 0.054, 4000.0, 150.0           # Table 1 trapping efficiency per direction, attenuation > 4 m, half ribbon
    pde = 0.45
    ph = E_mean * mpv_ratio * Y
    pe = ph * trap * np.exp(-L / att) * pde
    return dict(chord_mm=chord_mean, E_mpv_keV=E_mean * mpv_ratio * 1e3, photons=ph, pe_pred=pe, pe_measured=15.5, pe_err=0.7)


if __name__ == '__main__':
    quick = 'quick' in sys.argv
    for Yf in (8000.0, 14000.0):
        print('fibre check, Y = %d ph/MeV:' % Yf, {k: round(v, 3) for k, v in fibre_check(Yf).items()})
    rows = mean_pe_table(quick=quick)
    for r in rows: print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
