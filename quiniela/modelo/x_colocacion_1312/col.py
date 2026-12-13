import json,math,heapq,numpy as np,pickle
exec(open('/tmp/x/det.py').read().split("n=len(X)")[0])
pubp=json.load(open('/tmp/x/ev.json'))['publico'];A_,C_=pubp['a'],pubp['c_X']
def pubmod(P):w=np.power(np.maximum(P,1e-6),A_)*np.array([1,math.exp(C_),1]);return w/w.sum(-1,keepdims=True)
N=3.5e6/0.75;POOL={14:0.12*3.5e6,13:0.08*3.5e6}
def topk(P,K):
    beam=[(0.0,'')]
    for s in P: beam=heapq.nlargest(K,[(lp+math.log(max(s[k],1e-12)),cc+'1X2'[k]) for lp,cc in beam for k in range(3)])
    return [cc for _,cc in beam]
def r20(p,ig,un):
    if ig<0.10 and un>=0.55:
        q=list(p);x=q[1]*1.08;d=x-q[1];s=q[0]+q[2];return [q[0]-d*q[0]/s,x,q[2]-d*q[2]/s]
    return list(p)
def forzar(cols,pool,targets,m,P):
    cols=list(cols)
    for i in targets:
        have=sum(c[i]=='X' for c in cols)
        cand=[c for c in pool if c[i]=='X' and c not in cols]
        while have<m and cand:
            # quitar la menos probable que no lleve X en un objetivo
            lp=lambda c:sum(math.log(P[j]['1X2'.index(c[j])]) for j in range(14))
            rem=[c for c in cols if not any(c[t]=='X' for t in targets)]
            if not rem:break
            cols.remove(min(rem,key=lp));cols.append(cand.pop(0));have+=1
    return cols
def ev_ex(cols,P,Q):
    e=0
    for col in cols:
        idx=['1X2'.index(x) for x in col];pc=math.prod(P[i][idx[i]] for i in range(14));qc=math.prod(Q[i][idx[i]] for i in range(14))
        e+=pc*POOL[14]/max(1,N*qc)
        for i in range(14):
            for k in range(3):
                if k==idx[i]:continue
                p2=pc/P[i][idx[i]]*P[i][k];q2=qc/Q[i][idx[i]]*Q[i][k];qq=[Q[j][idx[j]] if j!=i else Q[i][k] for j in range(14)]
                e+=p2*POOL[13]/max(1,N*q2*sum((1-x)/x for x in qq))
    return e/(0.75*len(cols))
def strat(name,P,Pr,b,pool,poolr):
    px=np.array([p[1] for p in P]);Q=pubmod(np.array(P))
    if name=='A vigente (24 más probables)':return pool[:24]
    if name=='R20 (X ×1,08 en igualados con pocos goles)':return poolr[:24]
    if name.startswith('F'):
        k,m={'F1':(1,8),'F2':(2,6),'F3':(3,4)}[name[:2]];t=list(np.argsort(-px)[:k]);return forzar(pool[:24],pool,t,m,P)
    if name.startswith('G'):
        t=list(np.argsort(-(px-Q[:,1]))[:2]);return forzar(pool[:24],pool,t,6,P)
NAMES=['A vigente (24 más probables)','R20 (X ×1,08 en igualados con pocos goles)','F1 X en el partido de más P(X), 8 columnas','F2 X en los 2 de más P(X), 6 columnas cada uno','F3 X en los 3 de más P(X), 4 columnas cada uno','G X en los 2 de más valor P(X)−% público, 6 columnas']
blo=[X[k:k+14] for k in range(0,len(X)-13,14)];nb=len(blo);print('bloques',nb,flush=True)
res={k:[] for k in NAMES}
for bi,b in enumerate(blo):
    P=[r['p'] for r in b];Pr=[r20(r['p'],r['igual'],r['under']) for r in b];y=[r['r'] for r in b]
    pool=topk(P,300);poolr=topk(Pr,24);Q=pubmod(np.array(P))
    qa=[Q[i][y[i]] for i in range(14)];d=np.zeros(15);d[0]=1
    for x in qa:d[1:]=d[1:]*(1-x)+d[:-1]*x;d[0]*=(1-x)
    for nm in NAMES:
        cols=strat(nm,P,Pr,b,pool,poolr)
        hits=[sum('1X2'.index(c[i])==y[i] for i in range(14)) for c in cols]
        p14=sum(math.prod(P[i]['1X2'.index(c[i])] for i in range(14)) for c in set(cols))
        real=sum(POOL[14]/max(1,N*d[14]) if h==14 else (POOL[13]/max(1,N*d[13]) if h==13 else 0) for h in hits)/(0.75*len(cols))
        res[nm].append((ev_ex(cols,P,Q),max(hits),p14,np.mean([c.count('X') for c in cols]),real))
    if bi%250==0:print(bi,flush=True)
out={}
for nm in NAMES:
    out[nm]={}
    for lab,sl in (('1.ª mitad',slice(0,nb//2)),('2.ª mitad',slice(nb//2,nb))):
        r=np.array(res[nm][sl]);out[nm][lab]=dict(bloques=len(r),P14_pct=round(100*r[:,2].mean(),4),ge13=round(100*(r[:,1]>=13).mean(),2),ge12=round(100*(r[:,1]>=12).mean(),2),ge11=round(100*(r[:,1]>=11).mean(),2),EV_por_euro=round(r[:,0].mean(),4),premio_real_por_euro=round(r[:,4].mean(),4),X_por_columna=round(r[:,3].mean(),2))
json.dump(out,open('/tmp/x/col.json','w'),ensure_ascii=False,indent=1)
for nm,v in out.items():
    print(nm);[print('   ',k,x) for k,x in v.items()]
