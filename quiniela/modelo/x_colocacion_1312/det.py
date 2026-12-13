import csv,glob,json,numpy as np
from datetime import datetime
from collections import defaultdict
from scipy.optimize import minimize
M=[]
for f in sorted(glob.glob('/tmp/fd/*.csv')):
    s=f[-8:-4]
    for r in csv.DictReader(open(f,encoding='utf-8-sig',errors='ignore')):
        if not r.get('FTR'):continue
        d=r['Date']
        try: dt=datetime.strptime(d,'%d/%m/%Y' if len(d.split('/')[2])==4 else '%d/%m/%y')
        except: continue
        p=None
        for k in ('AvgC','Avg','B365C','B365','BbAv'):
            try:o=[float(r[k+x]) for x in 'HDA'];q=[1/x for x in o];t=sum(q);p=[x/t for x in q];break
            except:pass
        if not p:continue
        u=None
        for k in (('AvgC>2.5','AvgC<2.5'),('Avg>2.5','Avg<2.5'),('BbAv>2.5','BbAv<2.5'),('B365>2.5','B365<2.5')):
            try:a,b=float(r[k[0]]),float(r[k[1]]);u=(1/b)/((1/a)+(1/b));break
            except:pass
        M.append(dict(dt=dt,s=s,div=r['Div'],l=r['HomeTeam'],v=r['AwayTeam'],p=p,under=u,r='HDA'.index(r['FTR'])))
M.sort(key=lambda m:m['dt'])
dr=defaultdict(lambda:[0,0])
X=[]
for m in M:
    a=dr[(m['s'],m['l'])];b=dr[(m['s'],m['v'])]
    if a[1]>=6 and b[1]>=6 and m['under'] is not None:
        X.append(dict(dt=m['dt'],div=m['div'],p=m['p'],r=m['r'],under=m['under'],igual=abs(m['p'][0]-m['p'][2]),dr=(a[0]/a[1]+b[0]/b[1])/2))
    for t in (a,b): t[0]+=m['r']==1;t[1]+=1
n=len(X);print('partidos',n,X[0]['dt'].date())
H=[X[:n//2],X[n//2:]]
def lg(x):return np.log(x/(1-x))
def feats(S,fs):return np.array([[f(r) for f in fs] for r in S])
def fit_test(fs):
    out=[]
    for a,b in ((0,1),(1,0)):
        A,B=H[a],H[b]
        def prep(S):
            px=np.array([r['p'][1] for r in S]);y=np.array([r['r']==1 for r in S],float);F=feats(S,fs) if fs else np.zeros((len(S),0));return px,y,F
        pa,ya,FA=prep(A);pb,yb,FB=prep(B);mu=FA.mean(0) if fs else 0;sd=(FA.std(0)+1e-9) if fs else 1;FA=(FA-mu)/sd;FB=(FB-mu)/sd
        def pr(t,px,F):z=t[0]+t[1]*lg(px)+(F@t[2:] if len(t)>2 else 0);return 1/(1+np.exp(-z))
        L=lambda t,px,y,F:-np.mean(y*np.log(pr(t,px,F))+(1-y)*np.log(1-pr(t,px,F)))
        t0=minimize(L,[0,1],args=(pa,ya,FA[:,:0])).x;t1=minimize(L,np.r_[0,1,np.zeros(len(fs))],args=(pa,ya,FA)).x
        l0=yb*np.log(pr(t0,pb,FB[:,:0]))+(1-yb)*np.log(1-pr(t0,pb,FB[:,:0]));l1=yb*np.log(pr(t1,pb,FB))+(1-yb)*np.log(1-pr(t1,pb,FB))
        d=l1-l0;out.append(dict(prueba=['1.ª mitad','2.ª mitad'][b],n=len(yb),mejora=round(float(d.mean()),5),ee=round(float(d.std()/np.sqrt(len(d))),5)))
    return out
T={'línea de goles (P menos de 2,5)':[lambda r:lg(r['under'])],'partido igualado (|1−2|)':[lambda r:r['igual']],'los dos empatan mucho esta temporada':[lambda r:r['dr']],'los tres juntos':[lambda r:lg(r['under']),lambda r:r['igual'],lambda r:r['dr']]}
res={k:fit_test(v) for k,v in T.items()}
for k,v in res.items():print(k,v)
# tramos: X real vs dada
tr={}
for h,S in enumerate(H):
    for r in S:
        keys=[]
        if r['under']>=0.55:keys.append('menos de 2,5 ≥55 %')
        if r['igual']<0.10:keys.append('igualado (|1−2| < 10 pts)')
        if r['under']>=0.55 and r['igual']<0.10:keys.append('igualado y menos de 2,5 ≥55 %')
        if r['dr']>=0.35:keys.append('los dos ≥35 % de X esta temporada')
        if r['p'][1]>=0.30:keys.append('casas dan X ≥30 %')
        for k in keys:tr.setdefault(k,[[],[]])[h].append((r['p'][1],r['r']==1))
TR={k:[dict(n=len(v[h]),X_dada=round(100*np.mean([a for a,_ in v[h]]),1),X_real=round(100*np.mean([b for _,b in v[h]]),1),ee=round(100*np.sqrt(.2/len(v[h])),1)) for h in (0,1)] for k,v in tr.items()}
for k,v in TR.items():print(k,v)
json.dump(dict(logit=res,tramos=TR,partidos=n),open('/tmp/x/det.json','w'),ensure_ascii=False,indent=1)
print('--- ajuste X×k en igualados con pocos goles')
def adj(p,k):
    q=list(p);x=min(q[1]*k,0.6);d=x-q[1];s=q[0]+q[2];q[0]-=d*q[0]/s;q[2]-=d*q[2]/s;q[1]=x;return q
def sel(r,th_i,th_u):return r['igual']<th_i and r['under']>=th_u
KR=[]
for a,b in ((0,1),(1,0)):
    best=None
    for ti in (0.10,0.15,0.20):
        for tu in (0.50,0.55,0.60):
            SA=[r for r in H[a] if sel(r,ti,tu)]
            for k in np.arange(1.0,1.26,0.02):
                l=-np.mean([np.log(adj(r['p'],k)[r['r']]) for r in SA])*len(SA)/len(H[a])
                l0=-np.mean([np.log(r['p'][r['r']]) for r in SA])*len(SA)/len(H[a])
                if best is None or l0-l>best[0]:best=(l0-l,ti,tu,k)
    _,ti,tu,k=best;SB=[r for r in H[b] if sel(r,ti,tu)]
    d=np.array([np.log(adj(r['p'],k)[r['r']])-np.log(r['p'][r['r']]) for r in SB])
    KR.append(dict(ajuste=['1.ª','2.ª'][a],prueba=['1.ª','2.ª'][b],igualado_menor=ti,menos25_min=tu,k=round(float(k),2),n=len(SB),mejora_por_partido_afectado=round(float(d.mean()),5),ee=round(float(d.std()/np.sqrt(len(d))),5)))
print(KR);json.dump(KR,open('/tmp/x/detK.json','w'))
