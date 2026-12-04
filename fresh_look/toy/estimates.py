#!/usr/bin/env python3
"""estimates.py -- the hand estimates behind fresh_look/FRESH_LOOK.md (2026-12-04).

    python3 fresh_look/toy/estimates.py        # prints the tables, writes fresh_look/out/est_*.csv

Every number here is a SCALING ESTIMATE from textbook formulas (Highland multiple scattering,
Gluckstern momentum resolution, two-body kinematics).  None is a simulation.
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'out'
ME = 0.51099895
U = 931.494
W, MX = 18.15, 16.8
P_LEP = 8.6                      # MeV/c, a lepton of a symmetric X17 pair


def highland_deg(xx0, p=P_LEP):
    """Plane-projected rms scattering angle [deg] of an electron of momentum p [MeV/c]."""
    return math.degrees(13.6 / p * math.sqrt(xx0) * (1 + 0.038 * math.log(xx0)))


def write(name, header, rows):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f'\n== {name}')
    print(' | '.join(header))
    for r in rows:
        print(' | '.join(f'{v:.3g}' if isinstance(v, float) else str(v) for v in r))


# --------------------------------------------------------------------------- #
# 1. multiple scattering of an 8.6 MeV/c lepton in the first material it meets
# --------------------------------------------------------------------------- #
def scattering():
    layers = [
        ('ITS3-class bent MAPS, 50 um Si', 0.0005),
        ('Mu3e layer, 50 um Si + flex', 0.00115),
        ('Mylar 50 um', 50e-4 / 28.7),
        ('carbon foil 20 um (backing)', 20e-4 / 19.3),
        ('Al 10 um (backing)', 10e-4 / 8.9),
        ('Cu 25 um (MEG II backing)', 25e-4 / 1.436),
        ('CFRP 0.4 mm (MX17 chamber tube)', 0.04 / 25.0),
        ('CFRP 1 mm', 0.1 / 25.0),
        ('Al 1 mm', 0.1 / 8.9),
        ('air 18 cm', 18 / 30390.0),
        ('helium 18 cm', 18 / 567000.0),
        ('argon 20 cm', 20 / 11760.0),
        ('He/iC4H10 90/10 20 cm', 20 / 130000.0),
        ('Micromegas module (fitted 3 % X0)', 0.03),
        ('Cu 1 mm (holder wall)', 0.1 / 1.436),
    ]
    rows = [(n, 100 * x, highland_deg(x), math.sqrt(2) * highland_deg(x)) for n, x in layers]
    write('est_scattering.csv', ['layer', 'x/X0 [%]', 'theta0 per lepton [deg]',
                                 'opening-angle term, both leptons [deg]'], rows)


# --------------------------------------------------------------------------- #
# 2. what sets the pair-mass resolution
# --------------------------------------------------------------------------- #
def mass_terms():
    """m^2 = W^2 (1 - y^2)(1 - cos theta)/2 for a pair of known energy sum W."""
    rows = []
    for y in (0.0, 0.2, 0.378):
        # the opening angle that gives m = MX at this asymmetry
        c = 1 - 2 * MX * MX / (W * W * (1 - y * y))
        if c < -1:
            continue
        th = math.acos(c)
        dm_dth = 0.5 * MX / math.tan(th / 2)             # MeV per rad
        dm_dy = MX * y / (1 - y * y)                     # MeV per unit y
        rows.append((y, math.degrees(th), dm_dth * math.radians(1.0), dm_dy * 0.01,
                     0.5 * MX * 0.01 * math.sqrt(2)))
    write('est_mass_terms.csv', ['asymmetry y', 'opening angle [deg]', 'dm per 1 deg of angle [MeV]',
                                 'dm per 0.01 of y (E_sum known) [MeV]',
                                 'dm per 1 % on each momentum (E_sum not used) [MeV]'], rows)


# --------------------------------------------------------------------------- #
# 3. a magnetic field around the arms: what momentum resolution
# --------------------------------------------------------------------------- #
def field():
    rows = []
    L = 0.224                                            # m, target to the Micromegas mid-drift
    for B in (0.05, 0.1, 0.2):
        r = P_LEP * 1e-3 / (0.3 * B)                     # m
        if L / (2 * r) >= 1:
            rows.append((B, 100 * r, float('nan'), float('nan'), float('nan'), 'track curls up before the arm'))
            continue
        half_bend = math.degrees(math.asin(L / (2 * r)))   # chord direction minus local direction
        for seg in (15.0, 3.0):                          # Micromegas segment direction resolution
            ms = highland_deg(0.0016)                    # chamber wall between vertex and segment
            res = math.hypot(seg, ms) / half_bend
            rows.append((B, 100 * r, half_bend, seg, 100 * res,
                         'existing 3 cm drift gap: vertex + hit + segment direction'))
    # a deep-drift TPC (track length l in the gas), Gluckstern: measurement and scattering terms
    for B, l, x0, gas in ((0.1, 0.20, 117.6, 'Ar-based'), (0.3, 0.20, 117.6, 'Ar-based'),
                          (0.1, 0.20, 1300.0, 'He/iC4H10 90/10'), (0.3, 0.20, 1300.0, 'He/iC4H10 90/10'),
                          (0.5, 0.15, 1300.0, 'He/iC4H10 90/10')):
        r = P_LEP * 1e-3 / (0.3 * B)
        n, sig = 40, 300e-6
        meas = sig * P_LEP * 1e-3 / (0.3 * B * l * l) * math.sqrt(720 / (n + 4))
        ms = 0.045 / B / math.sqrt(l * x0)
        rows.append((B, 100 * r, float('nan'), float('nan'), 100 * math.hypot(meas, ms),
                     f'new deep-drift TPC, {100 * l:.0f} cm of track in {gas}'))
    write('est_field.csv', ['B [T]', 'radius of an 8.6 MeV/c lepton [cm]', 'half bend angle [deg]',
                            'segment resolution [deg]', 'sigma_p/p [%]', 'case'], rows)

    # resistive Helmholtz pair, radius R, for 0.1 T at the centre
    rows = []
    for B, R in ((0.05, 0.6), (0.1, 0.6), (0.1, 0.4), (0.2, 0.4)):
        ni = B * R / (0.7155 * 4e-7 * math.pi)           # ampere-turns per coil
        j = 3e6                                          # A/m2, water-cooled copper
        vol = 2 * math.pi * R * ni / j                   # m3 of copper per coil
        rows.append((B, R, ni / 1e3, 8960 * vol * 2, 1.7e-8 * j * j * vol * 2 / 1e3))
    write('est_helmholtz.csv', ['B [T]', 'coil radius [m]', 'kA-turns per coil', 'copper, both coils [kg]',
                                'power, both coils [kW]'], rows)


# --------------------------------------------------------------------------- #
# 4. inverse kinematics: a 7Li beam on hydrogen, the 8Be recoil as the observable
# --------------------------------------------------------------------------- #
def inverse():
    rows = []
    cases = [
        ('7Li + p -> 8Be* (18.15)', 7.016, 8.005, 1.10, 18.15, 16.8, 'two alphas, 92 keV apart'),
        ('7Li + p -> 8Be* (17.64)', 7.016, 8.005, 0.441, 17.64, 16.8, 'two alphas, 92 keV apart'),
        ('11B + p -> 12C* (17.23)', 11.009, 12.0, 1.388, 17.23, 16.8, '12C ion'),
        ('3H + p -> 4He* (20.5)', 3.016, 4.0026, 0.90, 20.5, 16.8, '4He ion (tritium beam: not practical)'),
    ]
    for name, a_beam, a_rec, ep, w, mx, tag in cases:
        e_beam = ep * a_beam / 1.00728                    # MeV, same centre-of-mass energy
        beta_beam = math.sqrt(2 * ep / U / 1.00728)      # the beam has the velocity of the proton case
        beta_cm = beta_beam * a_beam / (a_beam + 1.00728)
        p_rec = a_rec * U * beta_cm                       # MeV/c of the compound nucleus
        p_gam = w
        p_x = math.sqrt(max(w * w - mx * mx, 0))
        rows.append((name, e_beam, 100 * beta_cm, p_rec, 1e3 * p_gam / p_rec, 1e3 * p_x / p_rec,
                     100 * p_gam / p_rec, 100 * p_x / p_rec, tag))
    write('est_inverse.csv', ['reaction', 'beam energy [MeV]', 'beta of the compound nucleus [%]',
                              'recoil momentum [MeV/c]', 'cone half-angle, gamma [mrad]',
                              'cone half-angle, X17 [mrad]', 'momentum spread, gamma [+-%]',
                              'momentum spread, X17 [+-%]', 'what is detected'], rows)
    # scattering of the alphas in the hydrogen target: 1 MeV/u alpha, p = 158 MeV/c, beta = 0.0425
    rows = []
    bp = 158.0 * 0.0425
    for name, gcm2, x0 in (('CH2 foil, 6e19 H/cm2 (full resonance width)', 7.0e-4, 44.8),
                           ('H2 gas, 6e19 H/cm2', 1.0e-4, 63.0),
                           ('H2 gas jet, 6e18 H/cm2', 1.0e-5, 63.0),
                           ('H2 gas jet, 1e18 H/cm2', 1.7e-6, 63.0)):
        xx0 = gcm2 / x0
        th = 13.6 / bp * 2 * math.sqrt(xx0) * (1 + 0.038 * math.log(xx0))
        rows.append((name, 1e3 * th, 158.0 * th))
    write('est_inverse_target.csv', ['hydrogen target', 'alpha scattering angle [mrad]',
                                     'transverse momentum kick per alpha [MeV/c]'], rows)


if __name__ == '__main__':
    scattering()
    mass_terms()
    field()
    inverse()
