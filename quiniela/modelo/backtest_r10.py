import os, sys, json, itertools, contextlib, io, math
import numpy as np
Q='/home/user/markitdown/quiniela'; os.chdir(Q)
sys.path.insert(0,Q+'/herramientas')
src=open('modelo/x_templados.py').read().split('P = [(f, base(f))')[0]
ns={'__file__':os.path.abspath('modelo/x_templados.py')}
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()): exec(src,ns)
filas,base,con_x=ns['filas'],ns['base'],ns['con_x']
import reglas_mesa as rm
filas=sorted([f for f in filas if f[4]>="2024-07-01"],key=lambda f:f[4])
def prob(f):
    p=base(f)
    if f[0]=="es.1": p=con_x(p,0.45,0.60,1.20)
    return [float(v) for v in p]
bloques=[filas[k:k+14] for k in range(0,len(filas)-13,14)]
TOP=[(0.45,0.60),(0.55,0.75),(0.65,0.90),(1.01,1.0)]
def cap(pf,topes):
    for lim,t in topes:
        if pf<lim: return t
    return 1.0
def nuevo(P,N,Y,D=3,xmin=0.27,topes=TOP,alt3=False):
    P=np.array(P); fav=P.argmax(1); orden=np.argsort(-P,1)
    alts=[]
    for i in range(14):
        a=[]
        for r in (1,2) if alt3 else (1,):
            s=orden[i,r]
            if s==1 and P[i,1]<xmin: continue
            if P[i,fav[i]]>=0.65: continue
            a.append(s)
        # if 2nd sign is X but X< xmin, allow the other win sign if it's >=0.25
        if not a and P[i,fav[i]]<0.65:
            o=[s for s in (0,2) if s!=fav[i]][0]
            if P[i,o]>=0.25: a.append(o)
        alts.append(a)
    pool=[fav.copy()]
    for d in range(1,D+1):
        for idx in itertools.combinations([i for i in range(14) if alts[i]],d):
            for ch in itertools.product(*[alts[i] for i in idx]):
                c=fav.copy(); c[list(idx)]=ch; pool.append(c)
    C=np.array(pool,dtype=np.int8)
    cov=np.zeros((len(C),len(Y)),dtype=bool)
    for k in range(0,len(C),500):
        cov[k:k+500]=((Y[None,:,:]!=C[k:k+500,None,:]).sum(2)<=1)
    lim=[math.floor(cap(P[i,fav[i]],topes)*N+1e-9) for i in range(14)]
    isfav=(C==fav[None,:])
    pc=np.prod(P[np.arange(14)[None,:],C],axis=1)
    cnt=np.zeros(14,int); hecho=np.zeros(len(Y),bool); used=np.zeros(len(C),bool); out=[]
    for _ in range(N):
        g=(cov & ~hecho[None,:]).sum(1)+pc/pc.max()*0.5
        bad=used | (isfav & (cnt+1>np.array(lim))[None,:]).any(1)
        g[bad]=-1
        j=int(g.argmax())
        if g[j]<0: break
        used[j]=True; out.append(C[j]); hecho|=cov[j]; cnt+=isfav[j]
    return np.array(out)
def actual(P,N,Y):
    cols=rm.optimizadas(P,N,Y); return rm.a_idx(cols)
N=int(sys.argv[1]) if len(sys.argv)>1 else 24
R3=list(rm.TOPES)
def r10(P,Y,c,topes):
    rm.R10=True; rm.R10_CAMBIOS=c; rm.TOPES=topes
    return rm.a_idx(rm.optimizadas(P,N,Y))
V={'R10 c4 (J27)':lambda P,Y:r10(P,Y,4,rm.TOPES_R10),
   'R10 c6':lambda P,Y:r10(P,Y,6,rm.TOPES_R10),
   'R10 c6 R3':lambda P,Y:r10(P,Y,6,R3)}
A,B=int(sys.argv[2]),int(sys.argv[3])
rm.N_OPT,rm.N_EXTRA,rm.N_CANDIDATAS=3000,800,600
nf={}; bc={}; ab={}; res={k:[] for k in V}; p13={k:[] for k in V}; xs={k:[] for k in V}; dev={k:[] for k in V}; low={k:[] for k in V}
xreal=[]
for b,bl in list(enumerate(bloques))[A:B]:
    P=[prob(f) for f in bl]; real=np.array([f[3] for f in bl]); xreal.append((real==1).mean())
    Y=rm.muestras(P,3000,semilla=7); Ye=rm.muestras(P,6000)
    fav=np.array(P).argmax(1)
    for k,fn in V.items():
        C=fn(P,Y)
        hh=(C==real).sum(1); res[k].append(int(hh.max())); bc.setdefault(k,[]).append(int((C[hh.argmax()]!=fav).sum()))
        Ce=C; best=((Ye[:,None,:]==Ce[None]).sum(2)).max(1); p13[k].append((best>=13).mean())
        nf.setdefault(k,[]).append(len(C)); op=[i for i in range(14) if max(P[i])<0.45]; ab.setdefault(k,[]).extend([(C[:,i]==fav[i]).mean() for i in op]); xs[k].append((C==1).mean()); d=(C!=fav[None]).sum(1); dev[k].append(d.mean()); low[k].append(d.max())
    print(b,file=sys.stderr)

import pickle; pickle.dump(dict(res=res,p13=p13,xs=xs,dev=dev,low=low,xreal=xreal,nfill=nf,bc=bc,ab=ab),open(f'/tmp/claude-0/s/raw4_{A}.pkl','wb'))
