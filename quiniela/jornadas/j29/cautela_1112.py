import sys,json,itertools,numpy as np
sys.path.insert(0,'herramientas');import reglas_mesa as rm, boletos_oficiales as bo
d=json.load(open('jornadas/j29/j29.json'))
PM=np.array(rm.probabilidades(d['partidos'][:14]))
PS=PM.copy()
for k,v in {11:[2.9,13.5,83.6],12:[9.9,16.8,73.4],13:[28.5,24.9,46.6],14:[34.8,29.6,35.5]}.items(): PS[k-1]=np.array(v)/sum(v)
idx=np.array(list(itertools.product(range(3),repeat=14)),dtype=np.int8)
T42=[(a,b,(a+b)%3,(2*a+b)%3) for a in range(3) for b in range(3)];R3W=bo.codigo_cubridor(3,3)
def prep(P):
    lp=np.log(P)[np.arange(14),idx].sum(1);o=np.argsort(-lp)[:4000]
    top=[''.join('1X2'[v] for v in idx[i]) for i in o];best=top[0]
    xm=max(3,int(np.ceil(P[:,1].sum())))
    return best,[c for c in top if c.count('X')<=xm and sum(a!=b for a,b in zip(c,best))<=4]
def r1(P,best,r10,tr):
    red=[]
    for w in T42:
        c=list(best)
        for j,i in enumerate(tr): c[i-1]='1X2'[w[j]]
        red.append(''.join(c))
    return red+[c for c in r10 if c not in red][:15]
def r3(P,best,tri,dd):
    out=[]
    for w in R3W:
        c=list(best)
        for j,i in enumerate(dd):
            s2=sorted(sorted(range(3),key=lambda s:-P[i-1][s])[:2]); c[i-1]='1X2'[s2[w[j]]]
        for j,i in enumerate(tri): c[i-1]='1X2'[w[3+j]]
        out.append(''.join(c))
    return out
def greedy(P,red,r10,Y,obj=13,keep=0):
    enc=lambda cs:np.array([['1X2'.index(x) for x in c] for c in cs],dtype=np.int8)
    pool=[c for c in r10 if c not in red][:200];base=pool[:keep]
    cur=(Y[:,None,:]==enc(red+base)[None]).sum(2).max(1);Hp=(Y[:,None,:]==enc(pool)[None]).sum(2);ch=list(base)
    while len(ch)<15:
        g=[((np.maximum(cur,Hp[:,j])>=obj).mean() if pool[j] not in ch else -1) for j in range(len(pool))]
        j=int(np.argmax(g));ch.append(pool[j]);cur=np.maximum(cur,Hp[:,j])
    return red+ch
def build(P):
    best,r10=prep(P);Yt=rm.muestras(P.tolist(),60000,semilla=3)
    red=r1(P,best,r10,[1,8,13,14])[:9]
    return {"A vigente":d['boleto_mesa']['columnas'],
     "B R17 con P de hoy (1-8-13-14)":r1(P,best,r10,[1,8,13,14]),
     "C R17 triples 1-8-9-14":r1(P,best,r10,[1,8,9,14]),
     "D R17 triples 1-6-8-14 (protege Athletic)":r1(P,best,r10,[1,6,8,14]),
     "E Reducida 3: triples 1-8-14, dobles 6-9-13":r3(P,best,[1,8,14],[6,9,13]),
     "F Reducida 3: triples 1-8-14, dobles 2-6-12 (fijos débiles)":r3(P,best,[1,8,14],[2,6,12]),
     "G R1 + 10 top + 5 para 13":greedy(P,red,r10,Yt,13,10),
     "H R1 + 15 para 13":greedy(P,red,r10,Yt,13,0)}
def met(P,cols,Y):
    pc=lambda c:float(np.prod([P[i]['1X2'.index(s)] for i,s in enumerate(c)]))
    C=np.array([['1X2'.index(x) for x in c] for c in set(cols)],dtype=np.int8);h=np.zeros(len(Y),dtype=np.int8)
    for j in range(0,len(Y),50000): h[j:j+50000]=(Y[j:j+50000,None,:]==C[None]).sum(2).max(1)
    return [100*sum(pc(c) for c in set(cols)),100*(h>=13).mean(),100*(h>=12).mean(),100*(h>=11).mean(),100*(h>=10).mean()]
B=build(PM)
YM=rm.muestras(PM.tolist(),300000,semilla=91);YS=rm.muestras(PS.tolist(),300000,semilla=92)
out={}
for k,cols in B.items():
    a=met(PM,cols,YM);b=met(PS,cols,YS);out[k]=dict(mesa=a,speedy=b,cols=cols,n=len(cols),unicas=len(set(cols)))
    print(k,len(cols),len(set(cols)),'| mesa P14 %.3f P13 %.2f P12 %.1f P11 %.1f P10 %.1f'%tuple(a),'| speedy P14 %.3f P13 %.2f P12 %.1f P11 %.1f P10 %.1f'%tuple(b),flush=True)
json.dump(out,open('/tmp/s29/caut.json','w'))
