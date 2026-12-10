"""Backtest construcción de columnas (18 € = 24 apuestas). Bloques de 14 partidos consecutivos, cuotas de cierre Pinnacle (o media) sin margen."""
import csv,glob,sys,json,math,itertools
import numpy as np
from multiprocessing import Pool
N=int(sys.argv[1]) if len(sys.argv)>1 else 24
def fl(r,k):
    try: v=float(r[k]); return v if v>1 else None
    except: return None
M=[]
for fn in sorted(glob.glob('/tmp/fd/*.csv')):
    try: rows=list(csv.DictReader(open(fn,encoding='latin-1')))
    except Exception: continue
    for r in rows:
        try: hg,ag=int(r['FTHG']),int(r['FTAG'])
        except: continue
        c=None
        for ks in (("PSCH","PSCD","PSCA"),("AvgCH","AvgCD","AvgCA"),("B365CH","B365CD","B365CA")):
            o=[fl(r,k) for k in ks]
            if None not in o: c=o;break
        if c is None: continue
        d=(r.get('Date') or '').split('/')
        if len(d)!=3: continue
        d=f"{'20'+d[2] if len(d[2])==2 else d[2]}-{d[1]}-{d[0]}"
        q=[1/v for v in c]; s=sum(q)
        M.append((d+(r.get('Time') or ''),[v/s for v in q],0 if hg>ag else 1 if hg==ag else 2))
M.sort(key=lambda x:x[0])
B=[M[k:k+14] for k in range(0,len(M)-13,14)]
sys.path.insert(0,'/home/user/markitdown/quiniela/herramientas')
import boletos_oficiales as bo
R3W=bo.codigo_cubridor(3,3)
H74=[w for w in itertools.product(range(2),repeat=7) if (w[0]^w[1]^w[3]^w[4])==0 and (w[0]^w[2]^w[3]^w[5])==0 and (w[1]^w[2]^w[3]^w[6])==0]
T42=[(a,b,(a+b)%3,(2*a+b)%3) for a in range(3) for b in range(3)]
def beam(P,K):
    L=np.log(np.maximum(P,1e-12)); sc=np.zeros(1); cols=np.zeros((1,0),int)
    for i in range(14):
        s=(sc[:,None]+L[i][None,:]).ravel()
        k=min(K,len(s)); idx=np.argpartition(-s,k-1)[:k]; idx=idx[np.argsort(-s[idx])]
        cols=np.hstack([cols[idx//3],(idx%3)[:,None]]); sc=s[idx]
    return cols,sc
def lp(P,C): return np.log(np.maximum(P[np.arange(14)[None,:],C],1e-12)).sum(1)
def uniq(rows):
    seen=set(); out=[]
    for r in rows:
        t=tuple(r)
        if t not in seen: seen.add(t); out.append(r)
    return out
def run(bi):
    b=B[bi]; P=np.array([m[1] for m in b]); y=np.array([m[2] for m in b])
    rng=np.random.default_rng(bi)
    pool,sc=beam(P,1500)
    fav=P.argmax(1)
    F={}
    F['A top-N']=pool[:N]
    op=np.sort(np.argsort(P.max(1))[:4]); r1=[]
    for w in T42:
        c=fav.copy(); c[op]=w; r1.append(c)
    s1=set(map(tuple,r1)); rest=[c for c in pool if tuple(c) not in s1][:N-9]
    F['B R17 Red1+top']=np.array(r1+rest)
    o=np.argsort(P.max(1)); tri_=np.sort(o[:3]); dd=np.sort(o[3:6]); r3=[]
    for w in R3W:
        c=fav.copy()
        for j,i in enumerate(dd): s2=np.sort(np.argsort(-P[i])[:2]); c[i]=s2[w[j]]
        for j,i in enumerate(tri_): c[i]=w[3+j]
        r3.append(c)
    r3=uniq(r3)
    if N>len(r3): r3=r3+[c for c in pool if tuple(c) not in set(map(tuple,r3))][:N-len(r3)]
    F['F Reducida 3 (R15)']=np.array(r3[:N])
    d7=np.sort(o[:7]); r2=[]
    for w in H74:
        c=fav.copy()
        for j,i in enumerate(d7): s2=np.sort(np.argsort(-P[i])[:2]); c[i]=s2[w[j]]
        r2.append(c)
    s2_=set(map(tuple,r2)); r2=r2+[c for c in pool if tuple(c) not in s2_][:N-16]
    F['I Reducida 2 + top']=np.array(r2)
    # proportional sampling
    cu=P.cumsum(1); smp=[]
    seen=set()
    while len(smp)<N:
        u=rng.random(14); c=(u[:,None]>cu).sum(1)
        if tuple(c) not in seen: seen.add(tuple(c)); smp.append(c)
    F['C muestreo proporcional']=np.array(smp)
    Pt=P**2; Pt/=Pt.sum(1,keepdims=True); cu2=Pt.cumsum(1); smp=[];seen=set()
    while len(smp)<N:
        u=rng.random(14); c=(u[:,None]>cu2).sum(1)
        if tuple(c) not in seen: seen.add(tuple(c)); smp.append(c)
    F['D muestreo templado (p²)']=np.array(smp)
    for d in (2,3):
        acc=[]
        for c in pool:
            if all((c!=a).sum()>=d for a in acc): acc.append(c)
            if len(acc)==N: break
        F[f'E top con distancia≥{d}']=np.array(acc)
    # greedy coverage
    S=(rng.random((3000,14))[:,:,None]>cu[None]).sum(2)
    cand=pool[:1200]
    H=(cand[:,None,:]==S[None,:,:]).sum(2)  # 1200x3000
    for thr,name in ((13,'G cobertura P(≥13)'),(12,'H cobertura P(≥12)')):
        hit=H>=thr; cov=np.zeros(S.shape[0],bool); ch=[]
        avail=np.ones(len(cand),bool)
        for _ in range(N):
            g=(hit&~cov).sum(1)+1e-6*np.exp(sc[:1200]-sc[0]); g[~avail]=-1
            k=int(np.argmax(g)); ch.append(k); avail[k]=False; cov|=hit[k]
        F[name]=cand[ch]
    # evaluate: real + model (fresh sims)
    S2=(np.random.default_rng(10**6+bi).random((20000,14))[:,:,None]>cu[None]).sum(2)
    out={}
    for k,C in F.items():
        C=np.array(uniq(C)); assert len(C)==N,(k,len(C))
        h=(C==y).sum(1); best=int(h.max()); n10=int((h>=10).sum()); n11=int((h>=11).sum())
        p14=float(np.exp(lp(P,C)).sum())
        mx=(C[:,None,:]==S2[None]).sum(2).max(0)
        agree=float(np.mean([(C[a]==C[b]).mean() for a,b in itertools.combinations(range(N),2)]))
        out[k]=(best,p14,n10,n11,float((mx>=13).mean()),float((mx>=12).mean()),float((mx>=11).mean()),agree)
    return out
if __name__=='__main__':
    with Pool(4) as pl: R=pl.map(run,range(len(B)),chunksize=20)
    nb=len(B); A={"partidos":len(M),"bloques":nb,"desde":M[0][0][:10],"hasta":M[-1][0][:10],"N":N,"formatos":{}}
    for k in R[0]:
        A["formatos"][k]={}
        for nm,sl in (("todas",slice(0,nb)),("1.ª mitad",slice(0,nb//2)),("2.ª mitad",slice(nb//2,nb))):
            r=np.array([x[k] for x in R[sl]])
            A["formatos"][k][nm]={"real_%>=11":round(100*(r[:,0]>=11).mean(),2),"real_%>=12":round(100*(r[:,0]>=12).mean(),2),"real_%>=13":round(100*(r[:,0]>=13).mean(),2),"real_14":int((r[:,0]>=14).sum()),
              "modelo_P14_%":round(100*r[:,1].mean(),4),"modelo_P>=13_%":round(100*r[:,4].mean(),3),"modelo_P>=12_%":round(100*r[:,5].mean(),2),"modelo_P>=11_%":round(100*r[:,6].mean(),2),"coincidencia_%":round(100*r[:,7].mean(),1),"media_columnas>=10":round(r[:,2].mean(),2),"real_%_3+columnas>=10":round(100*(r[:,2]>=3).mean(),2),"media_columnas>=11":round(r[:,3].mean(),3),"real_%_ninguna>=10":round(100*(r[:,2]==0).mean(),2)}
    json.dump(A,open(f'/tmp/aut/bt_{N}.json','w'),ensure_ascii=False,indent=1)
    print(json.dumps(A,ensure_ascii=False,indent=0)[:200])
