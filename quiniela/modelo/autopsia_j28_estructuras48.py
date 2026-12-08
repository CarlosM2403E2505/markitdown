"""Autopsia J28 (2): estructuras con dobles en partidos abiertos frente a top-48, P(>=11/12/13/14) reales, dos mitades."""
import sys, json, math, heapq, itertools
import numpy as np
sys.argv_ = sys.argv
exec(open('modelo/autopsia_j28_martes.py').read().split('# ---------- B')[0])   # carga M (29.859 partidos)
def topk(P,K):
    beam=[(0.0,'')]
    for p in P:
        beam=heapq.nlargest(K,[(lp+math.log(max(p[s],1e-9)),c+'1X2'[s]) for lp,c in beam for s in range(3)])
    return [c for _,c in beam]
def ham():
    return [w for w in itertools.product(range(2),repeat=7) if (w[0]^w[1]^w[3]^w[4])==0 and (w[0]^w[2]^w[3]^w[5])==0 and (w[1]^w[2]^w[3]^w[6])==0]
H74=ham(); T42=[(a,b,(a+b)%3,(2*a+b)%3) for a in range(3) for b in range(3)]
def base(P): return ['1X2'[int(np.argmax(p))] for p in P]
def dob(P,k,palabras):
    o=sorted(range(14),key=lambda i:max(P[i]))[:k]; o.sort(); out=[]
    for w in palabras:
        c=base(P)
        for j,i in enumerate(o):
            s=sorted(range(3),key=lambda s:-P[i][s])[:2]; s.sort(); c[i]='1X2'[s[w[j]]]
        out.append(''.join(c))
    return out
def tri(P,k,palabras):
    o=sorted(range(14),key=lambda i:max(P[i]))[:k]; o.sort(); out=[]
    for w in palabras:
        c=base(P)
        for j,i in enumerate(o): c[i]='1X2'[w[j]]
        out.append(''.join(c))
    return out
def relleno(cols,pool,N=48):
    s=list(dict.fromkeys(cols))
    for c in pool:
        if len(s)>=N: break
        if c not in s: s.append(c)
    return s
EST={"R0 top-48 (actual)":lambda P,pool:pool[:48],
 "E1 directa 5 dobles en los 5 más abiertos (32) + 16 top":lambda P,pool:relleno(dob(P,5,list(itertools.product(range(2),repeat=5))),pool),
 "E2 Reducida 2 en los 7 más abiertos (16) + 32 top":lambda P,pool:relleno(dob(P,7,H74),pool),
 "E3 Reducida 1 triples en los 4 más abiertos (9) + 39 top":lambda P,pool:relleno(tri(P,4,T42),pool),
 "E4 3 Reducidas 2 (dobles 1.º-2.º signo en los 7 más abiertos) ×… = R2 + directa 4 dobles (16) + 16 top":lambda P,pool:relleno(dob(P,7,H74)+dob(P,4,list(itertools.product(range(2),repeat=4))),pool),
 "E5 directa 6 dobles en los 6 más abiertos (64 → 48 más probables)":lambda P,pool:sorted(set(dob(P,6,list(itertools.product(range(2),repeat=6)))),key=lambda c:-math.prod(P[i]['1X2'.index(c[i])] for i in range(14)))[:48],
}
blo=[M[k:k+14] for k in range(0,n-13,14)]; nb=len(blo)
res={k:[] for k in EST}
for b in blo:
    P=[m[2] for m in b]; y=''.join('1X2'[m[3]] for m in b); pool=topk(P,300)
    for k,f in EST.items():
        cols=f(P,pool); assert len(set(cols))==48,(k,len(set(cols)))
        best=max(sum(a==c for a,c in zip(col,y)) for col in cols)
        p14=sum(math.prod(P[i]['1X2'.index(col[i])] for i in range(14)) for col in cols)
        media=np.mean([sum(a==c for a,c in zip(col,y)) for col in cols])
        res[k].append((best,p14,media))
A={}
for k in EST:
    A[k]={}
    for nm,sl in (("todas",slice(0,nb)),("1.ª mitad",slice(0,nb//2)),("2.ª mitad",slice(nb//2,nb))):
        r=res[k][sl]; bst=np.array([x[0] for x in r])
        A[k][nm]={"bloques":len(r),"media_mejor":round(float(bst.mean()),3),"media_por_columna":round(float(np.mean([x[2] for x in r])),3),
          **{f"real_%>={t}":round(100*float((bst>=t).mean()),2) for t in (10,11,12,13)},"real_14":int((bst>=14).sum()),"P14_modelo_%":round(100*float(np.mean([x[1] for x in r])),4)}
json.dump(A,open('datos/autopsia_j28_estructuras48.json','w'),ensure_ascii=False,indent=1)
json.dump({k:[list(map(float,x)) for x in v] for k,v in res.items()},open("/tmp/res48.json","w"))
for k,v in A.items():
    print(k)
    for m,x in v.items(): print('  ',m,x['media_mejor'],x['media_por_columna'],x['real_%>=11'],x['real_%>=12'],x['real_%>=13'],x['real_14'],x['P14_modelo_%'])
