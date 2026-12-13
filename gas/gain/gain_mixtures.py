"""gain_mixtures.py -- the gases of the gain study (gas/gain/GAIN_STUDY.md).

Same geometry and conventions as nTof_x17/garfield_sim (mm_config.py): a 150 um parallel-plate gap, 293.15 K,
Saclay pressure (745.8 Torr), so the new curves sit next to the existing 95/5, 98/2, 90/10, 93/5/2 and 70/30 scans.
Penning: Garfield's built-in Ar/CO2 parameterisation (EnablePenningTransfer(), measured gain curves) for the binaries.
"""
import math, os

NTOF_GARFIELD = os.path.expanduser('~/PycharmProjects/nTof_x17/garfield_sim')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'gain')
TABLES = os.path.join(OUT, 'tables')
GAP_CM = 0.0150
TEMP_K = 293.15
P_SACLAY = 101325.0 * math.exp(-160 / 8500.0) * 0.00750062   # 745.8 Torr, as mm_config
P_LNL = 101325.0 * math.exp(-12 / 8500.0) * 0.00750062       # Legnaro ~12 m, 759 Torr

NEW = {
    'Ar_CO2_97_3':  [('ar', 97.0), ('co2', 3.0)],
    'Ar_CO2_95_5':  [('ar', 95.0), ('co2', 5.0)],
    'Ar_CO2_93_7':  [('ar', 93.0), ('co2', 7.0)],
    'Ar_CO2_90_10': [('ar', 90.0), ('co2', 10.0)],
    'Ar_CO2_80_20': [('ar', 80.0), ('co2', 20.0)],
}
PENNING = {k: {'mode': 'auto'} for k in NEW}
GAP = {k: GAP_CM for k in NEW}

# The NSW gas: Garfield has no Penning parameterisation for the ternary (nTof_x17 garfield_sim README), so the transfer
# probability r for the Ar levels is scanned and calibrated on the ATLAS NSW measurement (93/7 at 570 V and 93/5/2 at
# ~515 V give equal gain, 128 um gap). Also 93/7 and the ternary at 128 um, to see how the voltage gap scales with the gap.
for r in (0.05, 0.10, 0.20):
    k = f'Ar_CO2_iC4H10_93_5_2_rP{int(round(r*100)):03d}'
    NEW[k] = [('ar', 93.0), ('co2', 5.0), ('ic4h10', 2.0)]
    PENNING[k] = {'mode': 'manual', 'rP': r, 'gas': 'ar'}
    GAP[k] = GAP_CM
for k0, comps, pen in [('Ar_CO2_93_7', [('ar', 93.0), ('co2', 7.0)], {'mode': 'auto'}),
                       ('Ar_CO2_iC4H10_93_5_2_rP010', [('ar', 93.0), ('co2', 5.0), ('ic4h10', 2.0)],
                        {'mode': 'manual', 'rP': 0.10, 'gas': 'ar'}),
                       ('Ar_CO2_iC4H10_93_5_2_rP020', [('ar', 93.0), ('co2', 5.0), ('ic4h10', 2.0)],
                        {'mode': 'manual', 'rP': 0.20, 'gas': 'ar'}),
                       ('Ar_CO2_iC4H10_93_5_2_rP030', [('ar', 93.0), ('co2', 5.0), ('ic4h10', 2.0)],
                        {'mode': 'manual', 'rP': 0.30, 'gas': 'ar'}),
                       ('Ar_CO2_iC4H10_93_5_2_rP040', [('ar', 93.0), ('co2', 5.0), ('ic4h10', 2.0)],
                        {'mode': 'manual', 'rP': 0.40, 'gas': 'ar'})]:
    k = k0 + '_g128'
    NEW[k] = comps; PENNING[k] = pen; GAP[k] = 0.0128

# existing nTof_x17 scans (results/<label>_Saclay_160m.json)
EXISTING = {
    'Ar_iC4H10_95_5': 'Ar/iC4H10 95/5 (n_TOF, bench)',
    'Ar_iC4H10_90_10': 'Ar/iC4H10 90/10 (n_TOF production)',
    'Ar_iC4H10_98_2': 'Ar/iC4H10 98/2',
    'Ar_CO2_iC4H10_93_5_2_rP030': 'Ar/CO2/iC4H10 93/5/2 r=0.30',
    'Ar_CO2_iC4H10_93_5_2_rP040': 'Ar/CO2/iC4H10 93/5/2 (NSW) r=0.40',
    'Ar_CO2_iC4H10_93_5_2_rP050': 'Ar/CO2/iC4H10 93/5/2 r=0.50',
    'Ar_CO2_70_30': 'Ar/CO2 70/30 (n_TOF Feb, Jul)',
    'Ar_CF4_iC4H10_88_10_2': 'Ar/CF4/iC4H10 88/10/2 (SPS)',
}
