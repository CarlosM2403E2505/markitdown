import json,re,itertools,math,collections
import numpy as np
from scipy.optimize import minimize
P=json.load(open('datos/urgencia_uefa/partidos_betexplorer.json'))
def res(s):
    m=re.match(r'(\d+):(\d+)',s or '')
    if not m: return None
    a,b=int(m.group(1)),int(m.group(2)); return (a,b)
def shin(o):
    q=np.array([1/x for x in o]); z=0
    # proporcional simple con Shin aproximado
    s=q.sum(); return q/s
rows=[]
by=collections.defaultdict(list)
for p in P:
    if res(p['score']) is None: continue
    m=re.match(r'(?:Group ([A-L]) - )?(\d+)\. Round',p['round'] or '')
    if not m: continue
    p['grp']=m.group(1) or 'LP'; p['rd']=int(m.group(2)); p['r']=res(p['score'])
    by[(p['comp'],p['season'],p['grp'])].append(p)
def pts_table(ms):
    t=collections.Counter()
    for p in ms:
        a,b=p['r']; h,w=p['home'],p['away']
        t[h]+=0; t[w]+=0
        if a>b: t[h]+=3
        elif a<b: t[w]+=3
        else: t[h]+=1; t[w]+=1
    return t
def zones_group(comp,season):
    # UCL: 1-2 / 3 / 4 ; UEL: 2012-20: 1-2 / 3-4 ; 2021+: 1 / 2 / 3 / 4
    if comp=='champions-league': return [{1,2},{3},{4}]
    if 'conference' in comp: return [{1},{2},{3,4}]
    return [{1,2},{3,4}] if season<2021 else [{1},{2},{3},{4}]
def dead_group(key,rd):
    ms=by[key]; played=[p for p in ms if p['rd']<rd]; rest=[p for p in ms if p['rd']>=rd]
    base=pts_table(played); teams=list(set([p['home'] for p in ms]+[p['away'] for p in ms]))
    for t in teams: base[t]+=0
    reach={t:set() for t in teams}
    for outs in itertools.product((0,1,2),repeat=len(rest)):
        t=collections.Counter(base)
        for p,o in zip(rest,outs):
            if o==0: t[p['home']]+=3
            elif o==2: t[p['away']]+=3
            else: t[p['home']]+=1; t[p['away']]+=1
        for x in teams:
            better=sum(1 for y in teams if t[y]>t[x]); eq=sum(1 for y in teams if t[y]==t[x])
            for pos in range(better+1,better+eq+1): reach[x].add(pos)
    Z=zones_group(key[0],key[1])
    return {x:any(reach[x]<=z for z in Z) for x in teams}
def dead_lp(key,rd):
    ms=by[key]; played=[p for p in ms if p['rd']<rd]
    t=pts_table(played); teams=list(set([p['home'] for p in ms]+[p['away'] for p in ms]))
    N=6 if 'conference' in key[0] else 8
    k=N-rd+1; out={}
    for x in teams:
        px=t[x]; others=[t[y] for y in teams if y!=x]
        can_above=sum(1 for v in others if v+3*k>=px)  # podrían acabar ≥ x
        sure_above=sum(1 for v in others if v>px+3*k)
        g8= can_above<8; g24=can_above<24
        no8= sure_above>=8; no24= sure_above>=24
        out[x]= g8 or (no8 and g24) or no24
    return out
cache={}
for key,ms in by.items():
    lp=key[2]=='LP'; N=6 if 'conference' in key[0] else 8; rds=range(N-2,N+1) if lp else range(5,7)
    for rd in rds:
        d=(dead_lp if lp else dead_group)(key,rd)
        for p in ms:
            if p['rd']==rd and len(p['odds'])==3:
                q=shin(p['odds']); a,b=p['r']; y=0 if a>b else (1 if a==b else 2)
                rows.append(dict(q=q,y=y,dh=d[p['home']],da=d[p['away']],season=p['season'],comp=p['comp'],lp=lp,rd=rd,h=p['home'],a=p['away']))
print('partidos',len(rows), 'con algún muerto',sum(r['dh'] or r['da'] for r in rows), 'solo local muerto',sum(r['dh'] and not r['da'] for r in rows),'solo visitante muerto',sum(r['da'] and not r['dh'] for r in rows))
def ll(params,R):
    b,c=params; L=0
    for r in R:
        q=r['q']; u=(r['da']-r['dh'])  # +1: local vivo, visitante muerto
        one=(r['dh']!=r['da'])
        z=np.log(q); z=z+np.array([b*u, c*one, -b*u]); p=np.exp(z)/np.exp(z).sum()
        L-=math.log(p[r['y']])
    return L/len(R)
A=[r for r in rows if r['season']<=2022]; B=[r for r in rows if r['season']>=2023]
for nm,tr,te in (('A→B',A,B),('B→A',B,A)):
    f=minimize(ll,[0,0],args=(tr,),method='Nelder-Mead')
    print(nm,'b,c=',np.round(f.x,3),'test casas',round(ll([0,0],te),5),'test +urgencia',round(ll(f.x,te),5),'n',len(te))
f=minimize(ll,[0,0],args=(rows,),method='Nelder-Mead'); print('todo',np.round(f.x,3), round(ll([0,0],rows),5), round(ll(f.x,rows),5))
# descriptivo: equipo vivo contra muerto
S=[r for r in rows if r['dh']!=r['da']]
e=sum((r['q'][0] if r['da'] else r['q'][2]) for r in S); o=sum(((r['y']==0) if r['da'] else (r['y']==2)) for r in S)
ex=sum(r['q'][1] for r in S); ox=sum(r['y']==1 for r in S)
print('vivo vs muerto n',len(S),'gana vivo esperado',round(e/len(S),3),'real',round(o/len(S),3),'X esp',round(ex/len(S),3),'real',round(ox/len(S),3))
for nm,R in (('2019-22',[r for r in S if r['season']<=2022]),('2023-25',[r for r in S if r['season']>=2023])):
    e=sum((r['q'][0] if r['da'] else r['q'][2]) for r in R)/len(R); o=sum(((r['y']==0) if r['da'] else (r['y']==2)) for r in R)/len(R)
    print(nm,len(R),round(e,3),round(o,3), '±',round(1.96*math.sqrt(e*(1-e)/len(R)),3))
json.dump([{k:(v.tolist() if hasattr(v,'tolist') else v) for k,v in r.items()} for r in rows],open('datos/urgencia_uefa/filas.json','w'))
def pr(params,r):
    b,c=params; u=(r['da']-r['dh']); one=(r['dh']!=r['da'])
    z=np.log(r['q'])+np.array([b*u,c*one,-b*u]); p=np.exp(z)/np.exp(z).sum(); return p
fa=minimize(ll,[0,0],args=(A,),method='Nelder-Mead').x; fb=minimize(ll,[0,0],args=(B,),method='Nelder-Mead').x
d=[]
for r in B: d.append(-math.log(pr(fa,r)[r['y']])+math.log(r['q'][r['y']]))
for r in A: d.append(-math.log(pr(fb,r)[r['y']])+math.log(r['q'][r['y']]))
d=np.array(d); print('mejora media',round(-d.mean(),5),'EE',round(d.std()/math.sqrt(len(d)),5))
dd=[x for x,r in zip(d,B+A) if r['dh']!=r['da']]; print('solo partidos con un muerto: mejora',round(-np.mean(dd),4),'EE',round(np.std(dd)/math.sqrt(len(dd)),4),len(dd))
# por competición
for comp in ('champions-league','europa-league','conference'):
    S=[r for r in rows if r['dh']!=r['da'] and comp in r['comp']]
    if S: print(comp,len(S),round(np.mean([(r['q'][0] if r['da'] else r['q'][2]) for r in S]),3),round(np.mean([((r['y']==0) if r['da'] else (r['y']==2)) for r in S]),3))
