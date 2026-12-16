#!/usr/bin/env python3
"""Writes geometry_proposal.json: the layer stacks agent A can put in Geant4 (all values PROVISIONAL, 16 Dec 2026).
z is the distance in mm from the lithium front (beam enters at z<0); the stack lies at z>0 (downstream)."""
import json
from pathlib import Path
OUT = Path(__file__).resolve().parent / 'geometry_proposal.json'
LI = 0.011           # Li film, mm
BACK = {'Al100': ('Al', 0.100), 'Cu35': ('Cu', 0.035), 'Ti65': ('Ti', 0.065)}
FOIL, AIR = 0.008, 0.050      # aluminised PET foil (8 um is the thinnest Claryl in the CERN-related study cited in MECHANICS.md) and the air gap each side (mm)

def stack(name, n, t, material='EJ-212 (PVT, n=1.58, 1.02 g/cm3)', back='Al100', r_act=15.0, shape='octagon: square of half-side 17 mm, four 45-degree corners cut flat (3 mm facets)',
          first_gap=None, note=''):
    bm, bt = BACK[back]
    z = LI + bt
    layers = []
    z += (first_gap if first_gap is not None else AIR)      # the Al/Cu/Ti backing is itself the mirror in front of layer 1
    for k in range(n):
        layers.append(dict(layer=k + 1, material=material, thickness_mm=t, z_near_mm=round(z, 4), z_far_mm=round(z + t, 4)))
        z += t + FOIL + 2 * AIR
    return dict(
        name=name, n_layers=n, note=note,
        lithium=dict(thickness_mm=LI, z_mm=[0.0, LI], spot_sigma_mm=2.0),
        backing=dict(material=bm, thickness_mm=bt, z_near_mm=LI, z_far_mm=round(LI + bt, 4), radius_mm=20.0,
                     note='flat disc perpendicular to the beam, clamped at r=20 mm to a Cu ring'),
        layers=layers, layer_shape=dict(kind=shape, active_radius_mm=r_act,
            square_half_side_mm=17.0, facet_width_mm=3.0, facet_azimuths_deg=[45, 135, 225, 315], facet_radius_mm=21.1,
            note='active radius 15 mm covers 99.9% of forward-pair crossings (support_layer_radius.csv); a SiPM sits on each 3 mm corner facet (r=21.1 mm) in the diagonal gap; S3_500 and S2_500 need r_active 21 and a half-side of 23'),
        wrapping=dict(material='aluminised Mylar', thickness_mm=FOIL, air_gap_each_side_mm=AIR,
                      where='one foil behind each layer (between neighbours, and behind the last layer); in front of layer 1 the backing is the mirror, 50 um air gap',
                      note='foil is stretched over the active area (r<=19 mm); outside it the sheet faces are bare'),
        frame=dict(material='carbon-fibre or Ti, in the diagonal gaps only', shape='four L-brackets 2 mm wide, 3 mm tall (z -1..2 mm) at r>=27 mm, azimuth 45+k*90 deg, carrying the SiPM boards',
                   in_plane_ring=False, note='no ring in the lepton view; each sheet is held at its four SiPM facets (glue + spring), one fixed and three sliding'),
        sipm=dict(n_per_layer=4, type='3x3 mm, 50 um pitch (Hamamatsu S14160-3050HS class, PDE 50% at 450 nm), glued to the facet, board 6 mm wide at r=21-27 mm',
                  note='position is a design value; boards are ~0.04% (toy window) to ~1-2% (MM window) of leptons of all selected pairs, none of the forward pairs'),
        end_cap=dict(material='Al', thickness_mm=0.4, shape='flat disc or CFRP 0.4 mm tube, radius >= 40 mm', z_mm=30.0,
                     note='>=2 cm behind the last layer (BRIEF); 0.4 mm Al = 0.45% X0 per normal crossing'),
        status='PROVISIONAL: thicknesses and gaps are design choices, positions follow from them; radii checked by support_map.py (see MECHANICS.md)')

concepts = [
    stack('S4_200', 4, 0.200, r_act=16.0, note='four 200 um sheets: far faces at about 0.33 / 0.59 / 0.84 / 1.10 mm'),
    stack('S3_250', 3, 0.250, note='three 250 um sheets: 0.25 mm is a catalogue thin-film thickness of Eljen (+-15 %), 0.2 mm is custom (ask)'),
    stack('S3_200', 3, 0.200, note='three 200 um sheets'),
    stack('S4_100', 4, 0.100, r_act=13.0, note='four 100 um sheets (light is marginal, see MECHANICS.md)'),
    stack('S3_500', 3, 0.500, r_act=22.0, note='three 500 um sheets: far faces about 0.67 / 1.23 / 1.80 mm'),
    stack('S2_500', 2, 0.500, r_act=16.0, note='two 500 um sheets'),
    stack('S4_200_Cu', 4, 0.200, r_act=16.0, back='Cu35', note='NOT RECOMMENDED: same as S4_200 with a 35 um Cu backing, only for scattering comparisons; the Cu K x-rays through the thin backing would make layer 1 fire at ~1e7/s per uA (MECHANICS.md 5.4)'),
]
fib = stack('F3_ribbon', 3, 0.250, material='SCSF-78MJ 250 um round double-clad fibres, one layer per plane (Kuraray), fibres along the 45-degree diagonal',
            shape='ribbon strip 30 mm wide along the 45/225 diagonal, fibres read at both ends in the diagonal gaps',
            note='fibre ribbon alternative: one layer of 250 um fibres per plane, fibres parallel to the diagonal')
fib['sipm'] = dict(n_per_layer=2, type='128-ch linear array (Mu3e/LHCb class, 250 um pitch), one at each end', note='fibres leave through the diagonal gaps')
fib['layer_shape'].pop('square_half_side_mm'); fib['layer_shape'].pop('facet_width_mm'); fib['layer_shape'].pop('facet_azimuths_deg'); fib['layer_shape'].pop('facet_radius_mm'); fib['layer_shape']['strip_width_mm'] = 30.0
concepts.append(fib)
json.dump(dict(date='2026-12-16', author='agent B (mechanics, light)', units='mm', convention='z = distance from the lithium front surface along the beam, downstream positive',
               recommended_provisional='S3_250 (3 x 250 um EJ-212, Al 100 um backing); fallback S4_100 or F3_ribbon; see MECHANICS.md', concepts=concepts), OUT.open('w'), indent=1)
print('wrote', OUT)
for c in concepts: print(c['name'], [(l['z_near_mm'], l['z_far_mm']) for l in c['layers']])
