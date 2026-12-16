import sys,os,io,contextlib
sys.path.insert(0,os.path.dirname(__file__))
with contextlib.redirect_stdout(io.StringIO()): import veto_toy as V
import numpy as np
def fr(E,m,n=3_000_000):
    d,p1,p2,bg=V.gen(E,m,n); a1=np.linalg.norm(p1,axis=1);a2=np.linalg.norm(p2,axis=1);c1=p1[:,2]/a1;c2=p2[:,2]/a2
    fw=(abs(c1)<.64)&(abs(c2)<.64)&(a1>3)&(a2>3)&(c1>.17)&(c2>.17)
    sel=(abs(c1)<.64)&(abs(c2)<.64)&(a1>3)&(a2>3)
    u=np.random.default_rng(3).exponential(size=n)
    return fw.sum()/sel.sum(), lambda t,z:(u[fw]*bg*V.C*t*d[fw,2]>z).mean()
for lab,E in(('8Be 1.10',18.21),('12C 2.5 MeV',18.25),('4He 0.9',20.49)):
    ff,f=fr(E,16.8)
    print(lab,'forward frac (c>0.17)',round(ff,3))
    for S in(270,600):
        for b in(0,5,20):
            for z1,z2 in((.25,1.0),):
                # 15 live days split 5/10; free normalisation; Poisson bkg known
                t=np.array([5,10]);zs=(z1,z2);T=4.9
                N=np.array([S*ff*f(T,z) for z in zs])*t; B=b*t
                dl=np.array([(np.log(f(T*1.1,z))-np.log(f(T*.9,z)))/(.2*T) for z in zs])
                err=np.sqrt((N+2*B))/N
                st=np.sqrt((err**2).sum())/abs(dl[0]-dl[1])
                print(f'  S={S}/d bkg={b}/d: untagged/day {N[0]/5:.1f} @{z1}, {N[1]/10:.1f} @{z2} mm -> sigma_tau {st:.2f} ps in 15 d')
    print('  mass syst: d tau for m 16.7/16.94 at fixed ratio')
    r=lambda f,t:np.log(f(t,.25)/f(t,1.0)); 
    for m in(16.7,16.94):
        _,g=fr(E,m); ts=np.linspace(3,8,51); print('   ',m, round(ts[np.argmin([abs(r(f,t)-r(g,4.9)) for t in ts])],2))
