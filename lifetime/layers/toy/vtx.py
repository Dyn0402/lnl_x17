# vertex z resolution: 2 cylindrical layers r1,r2, scattering x/X0 per layer (normal), hit res; DOCA of 2 tracks
import sys,os,io,contextlib
sys.path.insert(0,os.path.dirname(__file__))
with contextlib.redirect_stdout(io.StringIO()): import veto_toy as V
import numpy as np
rng=np.random.default_rng(5); n=60000
def hit(x,u,r):
    A=u[:,0]**2+u[:,1]**2;B=x[:,0]*u[:,0]+x[:,1]*u[:,1];C=x[:,0]**2+x[:,1]**2-r*r
    t=(-B+np.sqrt(B*B-A*C))/A; return x+t[:,None]*u
def scat(u,p,x0,r,x):
    nrm=np.c_[x[:,0],x[:,1],0*x[:,0]]/r; path=x0/np.abs((u*nrm).sum(1))
    th=13.6/p*np.sqrt(path)*(1+.038*np.log(path)); g=rng.normal(size=(len(u),3))*th[:,None]; g-= (g*u).sum(1)[:,None]*u
    v=u+g; return v/np.linalg.norm(v,axis=1)[:,None]
def res(r1,r2,x0,sh,spot=2.):
    d,p1,p2,bg=V.gen(18.21,16.8,n*4); a=[np.linalg.norm(p,axis=1) for p in(p1,p2)]
    s=(abs(p1[:,2]/a[0])<.64)&(abs(p2[:,2]/a[1])<.64)&(a[0]>3)&(a[1]>3)
    d=d[s];x=np.c_[rng.normal(0,spot,(s.sum(),2)),np.zeros(s.sum())]
    ok=np.hypot(x[:,0],x[:,1])<.6*r1; d=d[ok];x=x[ok]; L=[]
    for p,q in((p1,a[0]),(p2,a[1])):
        p=p[s][ok];q=q[s][ok];u=p/q[:,None]
        h1=hit(x,u,r1);u1=scat(u,q,x0,r1,h1);h2=hit(h1,u1,r2)
        h1=h1+rng.normal(0,sh,h1.shape);h2=h2+rng.normal(0,sh,h2.shape);v=h2-h1;L.append((h1,v/np.linalg.norm(v,axis=1)[:,None]))
    (A,u),(B,w)=L; w0=A-B; b=(u*w).sum(1); dd=(u*w0).sum(1); e=(w*w0).sum(1); D=1-b*b
    s1=(b*e-dd)/D; s2=(e-b*dd)/D; m=.5*(A+s1[:,None]*u+B+s2[:,None]*w); dz=m[:,2]-x[:,2]
    cz=d[:,2]>.7; q=lambda v:.5*np.subtract(*np.percentile(v,[84,16])); return q(dz),q(dz[cz]),(abs(dz[cz])>4*q(dz[cz])).mean()
for nm,r1,r2,x0,sh in(('ITS3-class r 19/25',19,25.2,.0009,.006),('Mu3e r 23.3/29.8',23.3,29.8,.00115,.025),('ALPIDE IB stave r 23/31',23,31,.0036,.006),('50um Si box r 12/24',12,24,.0007,.006),('ALPIDE bare+flex r 12/24',12,24,.0015,.006)):
    print(nm,'x/X0=%.2f%%'%(100*x0),'sigma_z all, X17 along z, tail>4s: %.2f %.2f mm %.3f'%res(r1,r2,x0,sh))
