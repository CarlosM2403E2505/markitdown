import sys,json,numpy as np
sys.argv=['x','24']; exec(open('/tmp/aut/bt.py').read().split("if __na"+"me__")[0])
def beamx(P,K):
    L=np.log(np.maximum(P,1e-12)); C=np.zeros((1,0),int); sc=np.zeros(1); xc=np.zeros(1,int)
    for i in range(14):
        nc=np.repeat(C,3,0); nc=np.hstack([nc,np.tile(np.arange(3),len(C))[:,None]]); ns=np.repeat(sc,3)+np.tile(L[i],len(C)); nx=np.repeat(xc,3)+(np.tile(np.arange(3),len(C))==1)
        keep=[]
        for x in np.unique(nx):
            idx=np.where(nx==x)[0]; idx=idx[np.argsort(-ns[idx])[:K]]; keep.append(idx)
        keep=np.concatenate(keep); C,sc,xc=nc[keep],ns[keep],nx[keep]
    o=np.argsort(-sc); return C[o],sc[o],xc[o]
def run3(bi):
    b=B[bi]; P=np.array([m[1] for m in b]); y=np.array([m[2] for m in b]); fav=P.argmax(1)
    C,sc,xc=beamx(P,400); ex=P[:,1].sum(); F={}
    pool=C
    op=np.sort(np.argsort(P.max(1))[:4]); r1=[]
    for w in T42:
        c=fav.copy(); c[op]=w; r1.append(c)
    s1=set(map(tuple,r1)); F['R17']=np.array(r1+[c for c in pool if tuple(c) not in s1][:15])
    F['top24']=pool[:24]
    for k in (1,2):
        F[f'X>={k} en cada columna']=pool[xc>=k][:24]
    kk=max(1,int(round(ex))-1); F['X>=E[X]-1']=pool[xc>=kk][:24]
    F['12 top + 12 con X>=2']=np.array(uniq(list(pool[:12])+list(pool[xc>=2][:24])))[:24]
    r1x=[c for c in pool[xc>=1] if tuple(c) not in s1][:15]; F['R17 con X>=1 en las 15']=np.array(r1+r1x)
    S2=(np.random.default_rng(10**6+bi).random((20000,14))[:,:,None]>P.cumsum(1)[None]).sum(2)
    out={}
    for k,Cc in F.items():
        assert len(Cc)==24,(k,len(Cc))
        h=(Cc==y).sum(1); mx=(Cc[:,None,:]==S2[None]).sum(2).max(0)
        out[k]=(float(np.exp(lp(P,Cc)).sum()),float((mx>=13).mean()),float((mx>=12).mean()),int(h.max()),int((h>=10).sum()),float(Cc.__eq__(1).sum(1).mean()))
    return out
# MAIN
if __name__=='__main__':
    with Pool(4) as pl: R=pl.map(run3,range(len(B)),chunksize=20)
    nb=len(B); A={}
    for k in R[0]:
        A[k]={}
        for nm,sl in (("1.ª",slice(0,nb//2)),("2.ª",slice(nb//2,nb))):
            r=np.array([x[k] for x in R[sl]])
            A[k][nm]={"P14_%":round(100*r[:,0].mean(),4),"P>=13_%":round(100*r[:,1].mean(),3),"P>=12_%":round(100*r[:,2].mean(),2),"real>=12_%":round(100*(r[:,3]>=12).mean(),2),"real>=13_%":round(100*(r[:,3]>=13).mean(),2),"cols>=10":round(r[:,4].mean(),2),"X_por_col":round(r[:,5].mean(),2)}
    json.dump(A,open('/tmp/aut/xq.json','w'),ensure_ascii=False,indent=1)
    for k,v in A.items(): print(k,v)
