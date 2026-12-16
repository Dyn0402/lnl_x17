import numpy as np
rng=np.random.default_rng(1); ME=.511; C=0.299792458 # mm/ps
def gen(E,m,n):
    g=E/m; b=np.sqrt(1-1/g**2)
    def iso(n):
        c=rng.uniform(-1,1,n); p=rng.uniform(0,2*np.pi,n); s=np.sqrt(1-c*c); return np.c_[s*np.cos(p),s*np.sin(p),c]
    d=iso(n); k=iso(n); e=m/2; q=np.sqrt(e*e-ME**2)
    out=[]
    for s in(1,-1):
        p=s*q*k; pl=(p*d).sum(1); p2=p+(((g-1)*pl+g*b*e)[:,None])*d; out.append(p2)
    return d,out[0],out[1],g*b
def run(name,E,m,n=3_000_000):
    d,p1,p2,bg=gen(E,m,n); L1=bg*C
    a1=np.linalg.norm(p1,axis=1);a2=np.linalg.norm(p2,axis=1); c1=p1[:,2]/a1;c2=p2[:,2]/a2
    phi=lambda p:np.arctan2(p[:,1],p[:,0])
    az=lambda f:np.abs((f+np.pi/4)%(np.pi/2)-np.pi/4)<np.radians(35)
    sel=(abs(c1)<.64)&(abs(c2)<.64)&(a1>3)&(a2>3)&az(phi(p1))&az(phi(p2))
    fw=sel&(c1>.1)&(c2>.1)
    th=np.degrees(np.arccos(np.clip((p1*p2).sum(1)/a1/a2,-1,1)))
    u=rng.exponential(size=n)
    print(f'\n{name}: E={E} m={m} bg={bg:.3f} L(4.9)={L1*4.9:.2f} mm  acc={sel.mean():.3f} fwd/sel={fw.sum()/sel.sum():.3f} med theta={np.median(th[sel]):.0f} <cos_X|fwd>={d[fw,2].mean():.2f}')
    print('  layer far side z(mm):  fraction of forward pairs decaying beyond')
    zs=[.1,.25,.5,1,1.5,2]
    print('  tau  '+''.join(f'{z:8.2f}' for z in zs))
    for t in(2,3.7,4.9,6.1,10,26):
        z=u*L1*t*d[:,2]; print(f'  {t:4} '+''.join(f'{(z[fw]>q).mean():8.3f}' for q in zs))
    return fw.sum()/sel.sum()
for m in(16.7,16.8,16.94): run('8Be 1.10 MeV',18.21,m)
run('8Be 17.64',17.64,16.8)
run('12C 1.39 MeV',17.23,16.8); run('12C 2.5 MeV',18.25,16.8)
run('4He 0.9 MeV',20.49,16.8); run('8Be GDR 4 MeV',20.75,16.8)
