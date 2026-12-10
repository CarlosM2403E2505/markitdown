import sys,json,numpy as np
sys.argv=['x','24']; exec(open('/tmp/aut/bt.py').read().split("if __name__")[0])
def run2(bi):
    b=B[bi]; P=np.array([m[1] for m in b]); y=np.array([m[2] for m in b])
    rng=np.random.default_rng(bi); pool,sc=beam(P,1500); cu=P.cumsum(1); fav=P.argmax(1)
    S=(rng.random((4000,14))[:,:,None]>cu[None]).sum(2); cand=pool[:1200]
    H=(cand[:,None,:]==S[None,:,:]).sum(2)
    F={}
    op=np.sort(np.argsort(P.max(1))[:4]); r1=[]
    for w in T42:
        c=fav.copy(); c[op]=w; r1.append(c)
    s1=set(map(tuple,r1)); F['R17']=np.array(r1+[c for c in pool if tuple(c) not in s1][:15])
    for k in (16,18,20,22):
        for thr in (12,):
            hit=H>=thr; cov=hit[:k].any(0); ch=list(range(k)); avail=np.ones(len(cand),bool); avail[:k]=False
            while len(ch)<24:
                g=(hit&~cov).sum(1)+1e-6*np.exp(sc[:1200]-sc[0]); g[~avail]=-1
                j=int(np.argmax(g)); ch.append(j); avail[j]=False; cov|=hit[j]
            F[f'top{k}+{24-k} cobertura≥{thr}']=cand[ch]
    S2=(np.random.default_rng(10**6+bi).random((20000,14))[:,:,None]>cu[None]).sum(2)
    out={}
    for k,C in F.items():
        h=(C==y).sum(1); mx=(C[:,None,:]==S2[None]).sum(2).max(0)
        out[k]=(float(np.exp(lp(P,C)).sum()),float((mx>=13).mean()),float((mx>=12).mean()),int(h.max()))
    return out
if __name__=='__main__':
    with Pool(4) as pl: R=pl.map(run2,range(len(B)),chunksize=20)
    nb=len(B); A={}
    for k in R[0]:
        A[k]={}
        for nm,sl in (("1.ª",slice(0,nb//2)),("2.ª",slice(nb//2,nb))):
            r=np.array([x[k] for x in R[sl]])
            A[k][nm]={"P14_%":round(100*r[:,0].mean(),4),"P>=13_%":round(100*r[:,1].mean(),3),"P>=12_%":round(100*r[:,2].mean(),2),"real>=12_%":round(100*(r[:,3]>=12).mean(),2),"real>=13_%":round(100*(r[:,3]>=13).mean(),2)}
    json.dump(A,open('/tmp/aut/hyb.json','w'),ensure_ascii=False,indent=1)
    for k,v in A.items(): print(k,v)
