import csv,glob,json,numpy as np
from collections import defaultdict
from datetime import datetime
from scipy.optimize import minimize
M=[]
for f in sorted(glob.glob('/tmp/fd/*.csv')):
    seas=f[-8:-4]
    for r in csv.DictReader(open(f,encoding='utf-8-sig',errors='ignore')):
        if not r.get('FTR') or not r.get('HomeTeam'):continue
        d=r['Date'];
        try: dt=datetime.strptime(d,'%d/%m/%Y' if len(d.split('/')[2])==4 else '%d/%m/%y')
        except: continue
        p=None
        for k in ('AvgC','Avg','B365C','B365','BbAv'):
            try:o=[float(r[k+x]) for x in 'HDA'];q=[1/x for x in o];s=sum(q);p=[x/s for x in q];break
            except:pass
        if not p:continue
        fl=lambda k:(float(r[k]) if r.get(k) not in (None,'') else None)
        M.append(dict(dt=dt,s=seas,div=r['Div'],l=r['HomeTeam'],v=r['AwayTeam'],gl=int(r['FTHG']),gv=int(r['FTAG']),r='HDA'.index(r['FTR']),p=p,hst=fl('HST'),ast=fl('AST')))
M.sort(key=lambda m:m['dt'])
# per team-season sequence
seq=defaultdict(list)
for i,m in enumerate(M):
    for side in ('l','v'):
        t=m[side];h=side=='l'
        gf,ga=(m['gl'],m['gv']) if h else (m['gv'],m['gl'])
        sf,sa=(m['hst'],m['ast']) if h else (m['ast'],m['hst'])
        pts=[3,1,0][m['r']] if h else [0,1,3][m['r']]
        exp=3*m['p'][0]+m['p'][1] if h else 3*m['p'][2]+m['p'][1]
        seq[(m['s'],m['div'],t)].append(dict(i=i,gf=gf,ga=ga,sf=sf,sa=sa,pts=pts,exp=exp,mon=m['dt'].month))
# profile after n matches and future residual over next 10
prof={};fut={}
for key,L in seq.items():
    c=np.cumsum([[x['gf'],x['ga'],x['pts'],x['pts']-x['exp'],x['sf'] or 0,x['sa'] or 0,1 if x['sf'] is not None else 0] for x in L],0)
    for n in range(8,len(L)):
        a=c[n-1];ns=max(a[6],1)
        prof[(key,n)]=np.array([a[0]/n,a[1]/n,a[2]/n,a[3]/n,a[4]/ns if a[6]>=n/2 else np.nan,a[5]/ns if a[6]>=n/2 else np.nan])
        fr=[x['pts']-x['exp'] for x in L[n:n+10]]
        fut[(key,n)]=np.mean(fr) if len(fr)>=5 else np.nan
# index by (div,n,season)
byn=defaultdict(list)
for (key,n),v in prof.items(): byn[(key[1],n)].append((key[0],key,v))
seasons=sorted({m['s'] for m in M},key=lambda s:int(s[:2]) if int(s[:2])>50 else int(s[:2])+100)
order={s:i for i,s in enumerate(seasons)}
def twin(key,n,K=10):
    v=prof[(key,n)];cand=[(k,w) for s,k,w in byn[(key[1],n)] if order[s]<order[key[0]] and not np.isnan(fut[(k,n)])]
    if len(cand)<30:return np.nan
    W=np.array([w for _,w in cand]);use=~np.isnan(v)&~np.isnan(W).any(0)
    mu=W[:,use].mean(0);sd=W[:,use].std(0)+1e-9
    d=(((W[:,use]-mu)/sd-(v[use]-mu)/sd)**2).sum(1)
    idx=np.argsort(d)[:K];return float(np.mean([fut[(cand[j][0],n)] for j in idx]))
# per match features
pos=defaultdict(int)
rows=[]
cnt=defaultdict(int)
for i,m in enumerate(M):
    kl=(m['s'],m['div'],m['l']);kv=(m['s'],m['div'],m['v'])
    nl=cnt[kl];nv=cnt[kv];cnt[kl]+=1;cnt[kv]+=1
    if nl>=8 and nv>=8 and (kl,nl) in prof and (kv,nv) in prof:
        tl=twin(kl,nl);tv=twin(kv,nv)
        if not np.isnan(tl) and not np.isnan(tv):
            rows.append(dict(dt=m['dt'],div=m['div'],p=m['p'],r=m['r'],tl=tl,tv=tv,own_l=prof[(kl,nl)][3],own_v=prof[(kv,nv)][3],ppg_l=prof[(kl,nl)][2],ppg_v=prof[(kv,nv)][2]))
print('partidos con gemelo',len(rows),rows[0]['dt'].date(),rows[-1]['dt'].date())
import pickle;pickle.dump(rows,open('/tmp/x/gem.pkl','wb'))
