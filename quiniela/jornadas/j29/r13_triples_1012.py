import sys,json,itertools,numpy as np
sys.path.insert(0,'herramientas');import reglas_mesa as rm
from ev_premios import ev
d=json.load(open('jornadas/j29/j29.json'))
P=np.array(rm.probabilidades(d['partidos'][:14]))
pub=json.load(open(sys.argv[1]))['publico_lae'];Q=[[v/100 for v in pub[str(i)]] for i in range(1,15)]
L=np.log(P);idx=np.array(list(itertools.product(range(3),repeat=14)),dtype=np.int8)
lp=L[np.arange(14),idx].sum(1);order=np.argsort(-lp)[:3000]
top=[''.join('1X2'[v] for v in idx[i]) for i in order];best=top[0]
r10=[c for c in top if c.count('X')<=max(3,int(np.ceil(P[:,1].sum()))) and sum(a!=b for a,b in zip(c,best))<=4]
T42=[(a,b,(a+b)%3,(2*a+b)%3) for a in range(3) for b in range(3)]
def pc(c): return float(np.prod([P[i]['1X2'.index(s)] for i,s in enumerate(c)]))
op=sorted(range(14),key=lambda i:P[i].max())[:6]
print('mas abiertos',[i+1 for i in op],[round(P[i].max(),3) for i in op])
Ye=rm.muestras(P.tolist(),300000,semilla=2029)
out=[]
for tr in itertools.combinations(sorted(op),4):
    red=[]
    for w in T42:
        c=list(best)
        for j,i in enumerate(tr): c[i]='1X2'[w[j]]
        red.append(''.join(c))
    s=set(red);fill=[c for c in r10 if c not in s][:15];cols=red+fill
    C=np.array([['1X2'.index(x) for x in c] for c in set(cols)],dtype=np.int8);h=np.zeros(len(Ye),dtype=np.int8)
    for j in range(0,len(Ye),50000): h[j:j+50000]=(Ye[j:j+50000,None,:]==C[None]).sum(2).max(1)
    p13=(h>=13).mean();out.append(dict(tr=[i+1 for i in tr],p14=sum(pc(c) for c in set(cols)),p13=p13,se=np.sqrt(p13*(1-p13)/len(Ye)),p12=(h>=12).mean(),cols=cols))
out.sort(key=lambda r:-r['p13'])
b=out[0]
for r in out[:8]:
    r['ev']=ev(r['cols'],P.tolist(),Q)
    print(r['tr'],f"P14 {100*r['p14']:.3f} P13 {100*r['p13']:.2f}±{100*r['se']:.2f} P12 {100*r['p12']:.1f} EV",r['ev'] if not isinstance(r['ev'],dict) else round(sum(r['ev'].values()),1))
