exec(open('/tmp/scr/urg.py').read().split("def ll(")[0].replace("rows.append(dict(q=q,","rows.append(dict(dz=(zona(key,rd,p['home']),zona(key,rd,p['away'])),q=q,").replace("cache={}","""cache={}
def zona(key,rd,x):
    ms=[p for p in by[key] if p['rd']<rd]; t=pts_table(ms)
    teams=sorted(set([p['home'] for p in by[key]]+[p['away'] for p in by[key]]),key=lambda y:-t[y])
    pos=teams.index(x)+1
    if key[2]=='LP': return 1 if pos>24 else 0
    return 1 if pos>=3 else 0
"""))
import numpy as np,math
from scipy.optimize import minimize
R=[r for r in rows if not r['dh'] and not r['da']]
def ll(b,RR):
    L=0
    for r in RR:
        u=r['dz'][0]-r['dz'][1]; z=np.log(r['q'])+np.array([b[0]*u,0,-b[0]*u]); p=np.exp(z)/np.exp(z).sum(); L-=math.log(p[r['y']])
    return L/len(RR)
A=[r for r in R if r['season']<=2022]; B=[r for r in R if r['season']>=2023]
for nm,tr,te in (('A→B',A,B),('B→A',B,A)):
    f=minimize(ll,[0],args=(tr,),method='Nelder-Mead').x; print(nm,'b',round(f[0],3),'casas',round(ll([0],te),5),'+zona',round(ll(f,te),5),len(te))
