import sys,json,numpy as np
sys.path.insert(0,'herramientas');import reglas_mesa as rm
e=json.load(open('/tmp/s29/est.json'));P=np.array(e['P']);r10=e['r10'];cols=json.load(open('jornadas/j29/j29.json'))['boleto_mesa']['columnas']
red=cols[:9]
def pc(c): return float(np.prod([P[i]['1X2'.index(s)] for i,s in enumerate(c)]))
def enc(cs): return np.array([['1X2'.index(x) for x in c] for c in cs],dtype=np.int8)
Yt=rm.muestras(P.tolist(),120000,semilla=11);Ye=rm.muestras(P.tolist(),400000,semilla=2912)
pool=[c for c in r10 if c not in red][:200]
Hp=(Yt[:,None,:]==enc(pool)[None]).sum(2);Hr=(Yt[:,None,:]==enc(red)[None]).sum(2).max(1)
def met(cs,Y=Ye):
    C=enc(list(dict.fromkeys(cs)));h=np.zeros(len(Y),dtype=np.int8)
    for j in range(0,len(Y),50000): h[j:j+50000]=(Y[j:j+50000,None,:]==C[None]).sum(2).max(1)
    return dict(p14=round(100*sum(pc(c) for c in set(cs)),3),p13=round(100*(h>=13).mean(),2),p12=round(100*(h>=12).mean(),2),p11=round(100*(h>=11).mean(),1))
res={}
for obj in (13,12):
    cur=Hr.copy();ch=[]
    for _ in range(15):
        g=[((np.maximum(cur,Hp[:,j])>=obj).mean() if pool[j] not in ch else -1) for j in range(len(pool))]
        j=int(np.argmax(g));ch.append(pool[j]);cur=np.maximum(cur,Hp[:,j])
    res[obj]=red+ch
    print('greedy P>=%d'%obj,met(red+ch),'fijos tocados',sorted({i+1 for c in ch for i in range(14) if c[i]!=e['best'][i]}))
    print('  ',ch)
print('vigente',met(cols))
print('refill',met(e['refill']['cols']))
# cobertura del 6
for k in (2,3,4,5,6,7,10,11,12):
    print('fijo',k,'cubierto en',sum(c[k-1]!=e['best'][k-1] for c in cols),'col. P(falla)',round(1-P[k-1].max(),3))
json.dump(res,open('/tmp/s29/greedy.json','w'))
