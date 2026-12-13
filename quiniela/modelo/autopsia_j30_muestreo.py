"""Autopsia J29-bis (Carlos 13/12: columnas por probabilidad, no un único signo; muestreo y tope por signo). Base: (Carlos 11/12 «demasiados signos iguales»): 48 apuestas (36 €). Top por probabilidad frente a sencillas elegidas para cubrir
(greedy sobre P(>=12)/P(>=13) simulada) y topes de signo, en bloques históricos de 14 partidos con cuota de cierre (football-data, B). Dos mitades."""
import sys, json, math
import numpy as np
exec(open('modelo/autopsia_j28_martes.py').read().split('# ---------- B')[0])

import heapq, itertools
def topk(P,K):
    beam=[(0.0,'')]
    for p in P: beam=heapq.nlargest(K,[(lp+math.log(max(p[s],1e-9)),c+'1X2'[s]) for lp,c in beam for s in range(3)])
    return [c for _,c in beam]
T42=[(a,b,(a+b)%3,(2*a+b)%3) for a in range(3) for b in range(3)]
def base(P): return ['1X2'[int(np.argmax(p))] for p in P]
def r1(P):
    o=sorted(sorted(range(14),key=lambda i:max(P[i]))[:4]);out=[]
    for w in T42:
        c=base(P)
        for j,i in enumerate(o): c[i]='1X2'[w[j]]
        out.append(''.join(c))
    return out
def rell(cols,pool,N):
    s=list(dict.fromkeys(cols))
    for c in pool:
        if len(s)>=N:break
        if c not in s:s.append(c)
    return s
rng=np.random.default_rng(7)
def greedy(P,cols,pool,N,obj,S=5000):
    Pa=np.array(P);u=rng.random((S,14));cdf=np.cumsum(Pa,1);Y=(u[:,:,None]>cdf[None,:,:2]).sum(2).astype(np.int8)
    enc=lambda cs:np.array([['1X2'.index(x) for x in c] for c in cs],dtype=np.int8)
    pl=[c for c in pool if c not in cols][:250];Hp=(Y[:,None,:]==enc(pl)[None]).sum(2);cur=(Y[:,None,:]==enc(cols)[None]).sum(2).max(1)
    s=list(cols);used=np.zeros(len(pl),bool)
    while len(s)<N:
        g=(np.maximum(cur[:,None],Hp)>=obj).mean(0);g[used]=-1;j=int(np.argmax(g));used[j]=True;s.append(pl[j]);cur=np.maximum(cur,Hp[:,j])
    return s

def muestreo(P,cols,N):
    Pa=np.array(P);cdf=np.cumsum(Pa,1);s=list(dict.fromkeys(cols));seen=set(s);t=0
    while len(s)<N and t<20000:
        u=rng.random(14);c=''.join('1X2'[int((u[i]>cdf[i,:2]).sum())] for i in range(14));t+=1
        if c not in seen: seen.add(c);s.append(c)
    return s
def tope_signo(P,cols,pool,N,frac=0.75):
    s=list(dict.fromkeys(cols));n0=len(s);lim=int(frac*(N-n0));cnt={}
    for c in pool:
        if len(s)>=N:break
        if c in s:continue
        deb=[i for i in range(14) if max(P[i])<0.62]
        if all(cnt.get((i,c[i]),0)<lim for i in deb):
            s.append(c)
            for i in deb: cnt[(i,c[i])]=cnt.get((i,c[i]),0)+1
    return rell(s,pool,N)
EST={"A R1 + 39 top (vigente)":lambda P,pool:rell(r1(P),pool,48),
     "S R1 + 39 por muestreo de probabilidades":lambda P,pool:muestreo(P,r1(P),48),
     "T R1 + 39 top con tope 75 % por signo (partidos <62 %)":lambda P,pool:tope_signo(P,r1(P),pool,48,0.75),
     "U R1 + 39 top con tope 60 % por signo (partidos <62 %)":lambda P,pool:tope_signo(P,r1(P),pool,48,0.60)}
blo=[M[k:k+14] for k in range(0,n-13,14)]; nb=len(blo); print('bloques',nb,file=sys.stderr)
res={k:[] for k in EST}
for bi,b in enumerate(blo):
    P=[m[2] for m in b]; y=''.join('1X2'[m[3]] for m in b); pool=topk(P,400)
    for k,f in EST.items():
        cols=f(P,pool)
        hits=[sum(a==c for a,c in zip(col,y)) for col in cols]
        p14=sum(math.prod(P[i]['1X2'.index(col[i])] for i in range(14)) for col in set(cols))
        res[k].append((max(hits),p14,sum(h>=10 for h in hits)))
    if bi%300==0: print(bi,file=sys.stderr,flush=True)
A={}
for k in EST:
    A[k]={}
    for nm,sl in (("todas",slice(0,nb)),("1.ª mitad",slice(0,nb//2)),("2.ª mitad",slice(nb//2,nb))):
        r=res[k][sl]; bst=np.array([x[0] for x in r])
        A[k][nm]={"bloques":len(r),**{f">={t}":round(100*float((bst>=t).mean()),2) for t in (10,11,12,13)},"real_14":int((bst>=14).sum()),"P14_modelo":round(100*float(np.mean([x[1] for x in r])),4),"vivas10_media":round(float(np.mean([x[2] for x in r])),2)}
json.dump(A,open('datos/autopsia_j30_muestreo.json','w'),ensure_ascii=False,indent=1)
for k,v in A.items():
    print(k)
    for m,x in v.items(): print('   %-9s ≥10 %5.1f ≥11 %5.1f ≥12 %5.2f ≥13 %5.2f 14s %d P14mod %.3f col≥10 %.1f'%(m,x['>=10'],x['>=11'],x['>=12'],x['>=13'],x['real_14'],x['P14_modelo'],x['vivas10_media']))
