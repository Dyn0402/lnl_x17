# stack vs plunger vs pixels: Fisher on tau with free X17 rate (toy; tau 4.9, 8Be, 15 live days)
import sys,os,io,contextlib
sys.path.insert(0,os.path.dirname(__file__))
with contextlib.redirect_stdout(io.StringIO()): import veto_toy as V
import numpy as np
from scipy.special import ndtr
n=3_000_000; T=4.9; DAYS=15
d,p1,p2,bg=V.gen(18.21,16.8,n); a1=np.linalg.norm(p1,axis=1);a2=np.linalg.norm(p2,axis=1);c1=p1[:,2]/a1;c2=p2[:,2]/a2
sel=(abs(c1)<.64)&(abs(c2)<.64)&(a1>3)&(a2>3); fw=sel&(c1>.17)&(c2>.17)
u=np.random.default_rng(3).exponential(size=n); ff=fw.sum()/sel.sum()
def beyond(t,z): return (u[fw]*bg*V.C*t*d[fw,2]>z).mean()
def fisher(S_of_t,B):  # marginalise rate
    s=S_of_t(T); dt=(S_of_t(T*1.1)-S_of_t(T*.9))/(.2*T); v=s+2*B; v=np.maximum(v,1e-9)
    A=(dt*dt/v).sum(); b=(s*dt/v).sum(); c=(s*s/v).sum(); return 1/np.sqrt(A-b*b/c)
for S in(270,600):
  print('S',S)
  for b in(0,5,20):
    pl=fisher(lambda t:S*ff*np.array([5*beyond(t,.25),10*beyond(t,1.)]),b*np.array([5.,10]))
    out=[f'plunger .25/1.0: {pl:.2f}']
    for name,e in(('2 lay 1mm thick (1.0,2.05)',[1.0,2.05]),('2 lay .25/1.0',[.25,1.]),('4 lay .25 .5 .75 1.0',[.25,.5,.75,1.]),('4 lay .25 .6 1.0 1.5',[.25,.6,1.,1.5])):
        f=lambda t,e=e:S*ff*DAYS*np.array([beyond(t,x)-beyond(t,y) for x,y in zip(e,e[1:])]+[beyond(t,e[-1])])
        # background b/day in EVERY bin (each layer adds its own conversions)
        out.append(f'{name}: {fisher(f,b*DAYS*np.ones(len(e))):.2f}')
    print(f'  bkg {b}/d per bin | '+' | '.join(out))
# pixels: z resolution s; all selected pairs; prompt bkg ratio r (gaussian core) ; |z| binned
zz=u[sel]*bg*V.C*d[sel,2]
edges=np.linspace(-6,6,61)
for S in(270,600):
  for s in(.2,.3,.5,1.,3.):
    r_=[]
    for r in(0,15,50):
        f=lambda t:S*DAYS*np.diff([ndtr((x-np.zeros(1))/s)[0] if False else ndtr((x-zz[:200000]*t)/s).mean() for x in edges])
        B=S*DAYS*r*np.diff(ndtr(edges/s)); 
        r_.append(f'{fisher(f,B/2.):.2f}')   # known prompt shape: variance S+B
    print(f'pixels S={S} sigma_z={s} mm  sigma_tau for B/S=0,15,50: ',r_)
