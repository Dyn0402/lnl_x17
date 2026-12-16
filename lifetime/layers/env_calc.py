#!/usr/bin/env python3
"""env_calc.py -- heat, gamma and x-ray rates, dose, SiPM dark counts and the tau sensitivity to the layer positions (MECHANICS.md sections 4-5).
All numbers are ESTIMATES with the inputs written below.  Run: python3 env_calc.py   -> out/env_*.csv"""
import csv
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar
import support_map as SM
OUT = SM.OUT
rows = lambda name, r: csv.DictWriter(open(OUT / name, 'w', newline=''), fieldnames=list(r[0])) if False else None

def write(name, r):
    with open(OUT / name, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(r[0])); w.writeheader(); w.writerows(r)

# ---------- 1. heat in the backing (flat disc, Gaussian spot, edge clamped at r = R to a ring at T0) ----------
def dT_centre(P, k, t_mm, R=20.0, sig=2.0):
    """T(0) - T(R) of a disc: r T' = -(P / 2 pi k t)(1 - exp(-r^2/2 s^2)); P in W, k in W/m/K"""
    f = lambda r: (1 - np.exp(-r * r / (2 * sig * sig))) / r
    I, _ = quad(f, 1e-6, R)
    return P / (2 * np.pi * k * t_mm * 1e-3) * I

heat = []
P1 = (1.10 - 0.12) * 1.0      # W per uA absorbed in the backing: 1.10 MeV minus ~0.12 MeV left in 11 um of Li (TARGET_OPTIONS section 2; estimate)
for name, k, t_um, kk in (('Al 6061 100 um', 167.0, 100, 1), ('Al 1050 100 um', 230.0, 100, 1), ('Cu 35 um', 390.0, 35, 1), ('Ti 65 um', 21.9, 65, 1)):
    for I in (0.5, 1, 2, 4):
        heat.append(dict(backing=name, k_W_mK=k, current_uA=I, dT_centre_K=dT_centre(P1 * I, k, t_um * 1e-3)))
write('env_heat.csv', heat)
# radiative coupling of layer 1: backing (eps 0.1 bare Al) facing plastic (eps 0.9), gap 25 um, vacuum
sig_sb = 5.67e-8
eps_eff = 1 / (1 / 0.1 + 1 / 0.9 - 1)
h_rad = 4 * sig_sb * 330**3 * eps_eff
print('h_rad backing->layer 1 = %.2f W/m2/K' % h_rad)

# ---------- 2. gamma rate in each layer, dose ----------
GAM = 5e6                       # 478 keV photons /s per uA (BRIEF)
mu = 0.0905 * 1.032             # 1/cm, 478 keV in PVT (NIST polystyrene 0.0905 cm2/g, estimate)
gam = []
for t in (0.1, 0.2, 0.5):
    for z in (0.25, 0.6, 1.0):
        R = 15.0
        cosal = z / np.hypot(z, R)
        frac = 0.5 * (1 - cosal)                       # solid angle fraction of the disc seen from the Li
        meanfac = np.log(1 / cosal) / (1 - cosal)      # mean 1/cos over that solid angle
        pint = mu * t / 10 * meanfac
        rate = GAM * frac * pint
        mass_kg = np.pi * (R / 10)**2 * (t / 10) * 1.032 * 1e-3
        dose_30d = rate * 0.05e-3 * 1.602e-13 * 2.6e6 / mass_kg   # 50 keV mean deposit per interaction (guess), 30 d at 1 uA
        gam.append(dict(t_mm=t, z_mm=z, interaction_rate_per_s_per_uA=rate, per_event_50ns=rate * 50e-9, dose_30d_Gy=dose_30d))
write('env_gamma.csv', gam)
for r in gam: print({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})

# ---------- 3. SiPM dark counts and fake hits per event ----------
dcr = []
DCR0, XT = 0.4e6, 0.07           # 3x3 mm, 50 um pitch, 25 C: ESTIMATE 0.4 MHz (datasheet value not read); crosstalk 7 % typical (Hamamatsu S14160 3 mm table)
for T, fac in ((25, 1.0), (0, 0.15), (-10, 0.07)):
    r1 = DCR0 * fac
    for lab, rate_chan in (('>=1 pe in 2 of 4', r1), ('>=2 pe in 2 of 4', r1 * XT)):
        tau_c, gate = 10e-9, 50e-9
        pair = 2 * tau_c * rate_chan**2
        R = 6 * pair
        dcr.append(dict(temp_C=T, rule=lab, rate_one_sipm_Hz=rate_chan, accidental_rate_per_layer_Hz=R, fake_hit_per_event_gate50ns=1 - np.exp(-R * gate)))
write('env_dark.csv', dcr)
for r in dcr: print({k: (round(v, 8) if isinstance(v, float) else v) for k, v in r.items()})

# ---------- 4. tau sensitivity to the layer positions ----------
S = SM.sample(2_000_000, 'toy'); m = S['sel'] & (S['c1'] > .1) & (S['c2'] > .1)
d = S['d'][m]; bg_c = 18.21 / 16.8; bg = np.sqrt(bg_c**2 - 1)
u = np.random.default_rng(3).exponential(size=m.sum())
L1 = bg * SM.C                                 # mm per ps
def P_beyond(z, tau):                          # fraction of forward pairs with the decay beyond z, from the same sample, tau rescaled
    return ((u * L1 * tau * d[:, 2]) > z).mean()
zs = np.array([0.37, 0.62, 0.88, 1.14])
sens = []
for tau0 in (2.0, 4.9, 10.0):
    P0 = np.array([P_beyond(z, tau0) for z in zs])
    for dz_common, dz_rms in ((0.0, 0.0), (0.02, 0.0), (0.05, 0.0), (0.10, 0.0)):
        P1_ = np.array([P_beyond(z + dz_common, tau0) for z in zs])
        f = lambda tau: np.sum((np.log([P_beyond(z, tau) for z in zs]) - np.log(P1_))**2)
        res = minimize_scalar(f, bounds=(tau0 * 0.5, tau0 * 1.5), method='bounded')
        sens.append(dict(tau_true_ps=tau0, common_offset_um=dz_common * 1000, tau_fit_ps=res.x, bias_percent=(res.x / tau0 - 1) * 100))
write('env_tau_sens.csv', sens)
for r in sens: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
