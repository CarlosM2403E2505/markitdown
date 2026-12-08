import json,sys,math,heapq,itertools
import numpy as np
sys.path.insert(0,'/home/user/markitdown/quiniela/herramientas'); import boletos_oficiales as bo
j=json.load(open('/home/user/markitdown/quiniela/jornadas/j28/j28.json')); P=[p['mercado'] for p in j['partidos'][:14]]
real='1XXX1'; b=j['boleto_mesa']
def topk(K):
    beam=[(0.0,'')]
    for p in P: beam=heapq.nlargest(K,[(lp+math.log(p[s]),c+'1X2'[s]) for lp,c in beam for s in range(3)])
    return [c for _,c in beam]
pool=topk(400)
def base(): return ['1X2'[int(np.argmax(p))] for p in P]
def tri(k,W):
    o=sorted(sorted(range(14),key=lambda i:max(P[i]))[:k]); out=[]
    for w in W:
        c=base()
        for jj,i in enumerate(o): c[i]='1X2'[w[jj]]
        out.append(''.join(c))
    return out
def dob(k,W):
    o=sorted(sorted(range(14),key=lambda i:max(P[i]))[:k]); out=[]
    for w in W:
        c=base()
        for jj,i in enumerate(o):
            s2=sorted(sorted(range(3),key=lambda s:-P[i][s])[:2]); c[i]='1X2'[s2[w[jj]]]
        out.append(''.join(c))
    return out
def rel(c,N):
    s=list(dict.fromkeys(c))
    for x in pool:
        if len(s)>=N: break
        if x not in s: s.append(x)
    return s
H74=[w for w in itertools.product(range(2),repeat=7) if (w[0]^w[1]^w[3]^w[4])==0 and (w[0]^w[2]^w[3]^w[5])==0 and (w[1]^w[2]^w[3]^w[6])==0]
T42=[(a,c,(a+c)%3,(2*a+c)%3) for a in range(3) for c in range(3)]
F={"18 € top-24 (jugado hasta las 16:40)":b['anterior_24_18']['columnas'] if 'columnas' in b['anterior_24_18'] else pool[:24],
   "18 € Reducida 1 + 15 top":rel(tri(4,T42),24),"18 € Reducida 2 + 8 top":rel(dob(7,H74),24),
   "18 € Reducida 3 sola (la del 7/12)":b['reducida_anterior_18']['columnas'],
   "36 € top-48 (jugado)":b['columnas'],"36 € Reducida 1 + 39 top":rel(tri(4,T42),48),"36 € Reducida 2 + 32 top":rel(dob(7,H74),48),
   "90 € 120 sencillas":b['anterior_120_90'].get('columnas',[])}
for k,c in F.items():
    if not c: print(k,'sin columnas');continue
    h=[sum(x[i]==real[i] for i in range(5)) for x in c]; mx=max(h)
    xs=[sum(x[i]=='X' for i in (1,2,3)) for x in c]
    print(f"{k}: {len(c)} col, máx tras el martes {mx}/5 → techo {mx+9}; columnas con ≥4/5: {sum(v>=4 for v in h)}; con X en United/Roma/Villa: {sum(v>0 for v in xs)}")
