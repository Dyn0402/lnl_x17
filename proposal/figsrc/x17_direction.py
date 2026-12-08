#!/usr/bin/env python3
"""X17 direction about the beam that the two-arm set-up accepts, vs an ATOMKI-like plane (2026-12-08, Gustavino's point).

    python3 proposal/figsrc/x17_direction.py

TOY, geometry only (acceptance.arm_of: straight leptons, TPC active volume, no scattering, no trigger). X17 of 16.7 MeV
from an 18.15 MeV state at rest, emitted isotropically, decaying isotropically in its rest frame. For the accepted pairs:
the polar angle theta_X of the X17 to the beam, <P2(cos theta_X)>, and the rate relative to isotropic emission if the X17
instead follows the two extreme dipole patterns about the beam, sin^2 and 1 + cos^2 (each normalised to a 4pi average of 1).
ATOMKI-like: both leptons within +-10 deg of the plane perpendicular to the beam.
"""
import sys, types
from pathlib import Path
sys.modules.setdefault("lnl_rates", types.ModuleType("lnl_rates"))   # acceptance.py imports it only for Fig. 2(b)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import acceptance as A
rng=np.random.default_rng(1); n=6_000_000
M,E=16.7,18.15; p=np.sqrt(E*E-M*M); b=p/E; g=E/M
dX=A.iso(n,rng)                       # X17 direction (beam = +y)
ds=A.iso(n,rng); m=0.511; pe=np.sqrt((M/2)**2-m*m)
# boost e+ and e- along dX
def boost(dstar,sign):
    pv=sign*pe*dstar; Es=M/2
    pl=(pv*dX).sum(1); pt=pv-pl[:,None]*dX
    pl2=g*(pl+b*Es)
    v=pt+pl2[:,None]*dX; return v/np.linalg.norm(v,axis=1,keepdims=True)
d1,d2=boost(ds,1),boost(ds,-1)
op=np.degrees(np.arccos(np.clip((d1*d2).sum(1),-1,1)))
cX=dX[:,1]; P2=0.5*(3*cX**2-1)
a1,a2=A.arm_of(d1),A.arm_of(d2)
mx=(a1>=0)&(a2>=0)&(a1!=a2)
# ATOMKI-like: both leptons within +-10 deg of the plane perpendicular to the beam
atk=(np.abs(d1[:,1])<np.sin(np.radians(10)))&(np.abs(d2[:,1])<np.sin(np.radians(10)))
print("opening mean %.1f"%op.mean())
for name,s in (("MX17 two arms",mx),("ATOMKI plane +-10deg",atk)):
    th=np.degrees(np.arccos(cX[s]))
    q=np.percentile(th,[5,16,50,84,95])
    w_sin=1.5*(1-cX**2); w_cos=0.75*(1+cX**2)   # normalised to isotropic average 1
    print(f"{name}: acc {s.mean():.4f}; theta_X 5/16/50/84/95% = {np.round(q,0)}; <P2> = {P2[s].mean():+.3f}; "
          f"rel. rate sin^2: {w_sin[s].mean():.2f}, 1+cos^2: {w_cos[s].mean():.2f}")
h,_=np.histogram(np.degrees(np.arccos(cX[mx])),np.arange(0,181,15)); print("MX17 theta_X hist /15deg:",(h/h.sum()*100).round(1))
