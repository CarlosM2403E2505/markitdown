import sys,json,itertools,numpy as np
sys.path.insert(0,'herramientas');import reglas_mesa as rm
from ev_premios import ev
d=json.load(open('jornadas/j29/j29.json'))
P=np.array(rm.probabilidades(d['partidos'][:14]))
Q=np.array([[v/100 for v in p['publico']] for p in d['partidos'][:14]])
L=np.log(P);idx=np.array(list(itertools.product(range(3),repeat=14)),dtype=np.int8)
lp=L[np.arange(14),idx].sum(1);order=np.argsort(-lp)
rank={};top=[]
for r,i in enumerate(order[:20000]):
    c=''.join('1X2'[v] for v in idx[i]);rank[c]=r+1
    if r<3000: top.append(c)
best=top[0];xmax=max(3,int(np.ceil(P[:,1].sum())))
r10=[c for c in top if c.count('X')<=xmax and sum(a!=b for a,b in zip(c,best))<=4]
def pc(c): return float(np.prod([P[i]['1X2'.index(s)] for i,s in enumerate(c)]))
def pq(c): return float(np.prod([Q[i]['1X2'.index(s)] for i,s in enumerate(c)]))
cols=d['boleto_mesa']['columnas']
print('base',best,'Xesp',P[:,1].sum().round(2),'xmax',xmax)
Ye=rm.muestras(P.tolist(),400000,semilla=2912)
def met(cs):
    C=np.array([['1X2'.index(x) for x in c] for c in set(cs)],dtype=np.int8);h=np.zeros(len(Ye),dtype=np.int8)
    for j in range(0,len(Ye),50000): h[j:j+50000]=(Ye[j:j+50000,None,:]==C[None]).sum(2).max(1)
    return dict(p14=sum(pc(c) for c in set(cs)),p13=(h>=13).mean(),p12=(h>=12).mean(),p11=(h>=11).mean(),p10=(h>=10).mean())
# per column, marginal contribution to P13
C=np.array([['1X2'.index(x) for x in c] for c in cols],dtype=np.int8)
hit=np.zeros((len(Ye),len(cols)),dtype=np.int8)
for j in range(0,len(Ye),50000): hit[j:j+50000]=(Ye[j:j+50000,None,:]==C[None]).sum(2)
mx=hit.max(1)
fichas=[]
for k,c in enumerate(cols):
    others=np.delete(hit,k,1).max(1)
    solo13=((hit[:,k]>=13)&(others<13)).mean()
    dif=[f"{i+1}:{c[i]}" for i in range(14) if c[i]!=best[i]]
    fichas.append(dict(n=k+1,col=c,tipo='R1' if k<9 else 'S',p=pc(c),rank=rank.get(c,'>20000'),x=c.count('X'),cambios=dif,r10=(c.count('X')<=xmax and len(dif)<=4),p13_propio=float((hit[:,k]>=13).mean()),p13_solo=float(solo13),valor_pub=pc(c)/pq(c)))
for f in fichas: print(f['n'],f['tipo'],f['col'],f"P {f['p']*100:.4f}% rank {f['rank']} X{f['x']} {f['cambios']} r10 {f['r10']} P13col {100*f['p13_propio']:.2f} solo {100*f['p13_solo']:.3f} mesa/pub {f['valor_pub']:.1f}")
vig=met(cols);print('VIGENTE',{k:round(100*v,3) for k,v in vig.items()},'EV',round(sum(ev(cols,P.tolist(),Q.tolist()).values()) if isinstance(ev(cols,P.tolist(),Q.tolist()),dict) else ev(cols,P.tolist(),Q.tolist()),1))
# refill: same reducida + current top-15 R10 not covered
red=cols[:9];s=set(red);fill=[c for c in r10 if c not in s][:15];alt=red+fill
print('REFILL nuevas',[c for c in fill if c not in cols],'fuera',[c for c in cols[9:] if c not in fill])
m=met(alt);print('REFILL',{k:round(100*v,3) for k,v in m.items()})
json.dump(dict(P=P.tolist(),Q=Q.tolist(),best=best,fichas=fichas,vig=vig,refill=dict(cols=alt,**m),r10=r10[:200]),open('/tmp/s29/est.json','w'),default=str)
