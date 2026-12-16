import sys,os,io,contextlib
sys.path.insert(0,os.path.dirname(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    import veto_toy as V
import numpy as np
rng=np.random.default_rng(7)
def sim(zs,x0,sh,tau,n=1_500_000,spot=2.):
    """planes at zs behind the target; tracks use first two planes beyond the decay; returns reco z, true z, per selected"""
    d,p1,p2,bg=V.gen(18.21,16.8,n);a=[np.linalg.norm(p,axis=1) for p in(p1,p2)];c=[p1[:,2]/a[0],p2[:,2]/a[1]]
    sel=(abs(c[0])<.64)&(abs(c[1])<.64)&(a[0]>3)&(a[1]>3);fw=sel&(c[0]>.17)&(c[1]>.17);ns=sel.sum()
    d=d[fw];P=[p1[fw],p2[fw]];a=[x[fw] for x in a];m=len(d)
    l=rng.exponential(size=m)*bg*V.C*tau if tau else np.zeros(m)
    x=np.c_[rng.normal(0,spot,(m,2)),np.zeros(m)]+l[:,None]*d
    zs=np.array(zs); k=np.searchsorted(zs,x[:,2]); ok=(k+1<len(zs))
    d=d[ok];x=x[ok];k=k[ok];P=[p[ok] for p in P];a=[q[ok] for q in a];L=[]; rad=0
    for p,q in zip(P,a):
        u=p/q[:,None];h1=x+((zs[k]-x[:,2])/u[:,2])[:,None]*u
        path=x0/u[:,2];th=13.6/q*np.sqrt(path)*(1+.038*np.log(path));g=rng.normal(size=u.shape)*th[:,None];g-=(g*u).sum(1)[:,None]*u
        v=u+g;v/=np.linalg.norm(v,axis=1)[:,None]; v[:,2]=np.maximum(v[:,2],.02)
        h2=h1+((zs[k+1]-h1[:,2])/v[:,2])[:,None]*v
        rad=np.maximum(rad,np.hypot(h2[:,0],h2[:,1]))
        n1=rng.normal(0,sh,h1.shape);n1[:,2]=0;n2=rng.normal(0,sh,h1.shape);n2[:,2]=0
        h1=h1+n1;w=h2+n2-h1;L.append((h1,w/np.linalg.norm(w,axis=1)[:,None]))
    (A,u),(B,w)=L;w0=A-B;b=(u*w).sum(1);dd=(u*w0).sum(1);e=(w*w0).sum(1);D=1-b*b
    z=(.5*(A+((b*e-dd)/D)[:,None]*u+B+((e-b*dd)/D)[:,None]*w))[:,2]
    return z,x[:,2],ns,rad
for zs in([.5,2.],[.5,2.,4.],[1.,3.,5.]):
    for nm,x0 in(('ALPIDE bare 50um+flex .1%',.001),('stave .36%',.0036)):
        z,t,ns,rad=sim(zs,x0,.008,0); q=.5*np.subtract(*np.percentile(z,[84,16]))
        zz,tt,ns2,_=sim(zs,x0,.008,4.9); out=[]
        for cut in(.15,.3,.5): out.append(f'z>{cut}: prompt {np.mean(z>cut):.4f}, X17 kept/all-selected {np.sum(zz>cut)/ns2:.3f}')
        print(zs,nm,f'sigma_z(prompt) {q*1000:.0f} um; radius 90% {np.percentile(rad,90):.0f} mm;',' | '.join(out))
# sensitivity: 3 planes .5,2,4, unbinned-like bins z from 0.3 mm, 15 d
def h(t,seed): 
    global rng; rng=np.random.default_rng(seed); z,_,ns,_=sim([.5,2.,4.],.001,.008,t,n=4_000_000); return np.histogram(z,np.r_[.3,.5,.75,1,1.5,2,4])[0]/ns
s0,sp,sm=h(4.9,1),h(5.4,1),h(4.4,1)
for S in(270,600):
    for b in(0,5,20):
        s=S*15*s0;dt=S*15*(sp-sm)/1.0;v=s+2*b*15/6; A=(dt*dt/v).sum();B=(s*dt/v).sum();C=(s*s/v).sum()
        print(f'S={S} bkg {b}/day total: X17/day {S*s0.sum():.1f}; sigma_tau {1/np.sqrt(A-B*B/C):.2f} ps')
