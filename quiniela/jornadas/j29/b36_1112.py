import sys,json,itertools,numpy as np
sys.path.insert(0,'herramientas');import reglas_mesa as rm, boletos_oficiales as bo
d=json.load(open('jornadas/j29/j29.json'));P=np.array(rm.probabilidades(d['partidos'][:14]))
idx=np.array(list(itertools.product(range(3),repeat=14)),dtype=np.int8)
lp=np.log(P)[np.arange(14),idx].sum(1);o=np.argsort(-lp)[:6000]
top=[''.join('1X2'[v] for v in idx[i]) for i in o];best=top[0];xm=max(3,int(np.ceil(P[:,1].sum())))
r10=[c for c in top if c.count('X')<=xm and sum(a!=b for a,b in zip(c,best))<=4]
print('base',best,'abiertos',sorted(range(1,15),key=lambda i:P[i-1].max())[:7])
T42=[(a,b,(a+b)%3,(2*a+b)%3) for a in range(3) for b in range(3)];R3W=bo.codigo_cubridor(3,3)
def r1(tr):
    out=[]
    for w in T42:
        c=list(best)
        for j,i in enumerate(tr): c[i-1]='1X2'[w[j]]
        out.append(''.join(c))
    return out
def r3(tri,dd):
    out=[]
    for w in R3W:
        c=list(best)
        for j,i in enumerate(dd):
            s2=sorted(sorted(range(3),key=lambda s:-P[i-1][s])[:2]); c[i-1]='1X2'[s2[w[j]]]
        for j,i in enumerate(tri): c[i-1]='1X2'[w[3+j]]
        out.append(''.join(c))
    return out
def fill(cols,n):
    s=set(cols);out=[]
    for c in r10:
        if c not in s: out.append(c);s.add(c)
        if len(out)==n:break
    return cols+out
pc=lambda c:float(np.prod([P[i]['1X2'.index(s)] for i,s in enumerate(c)]))
enc=lambda cs:np.array([['1X2'.index(x) for x in c] for c in cs],dtype=np.int8)
Yt=rm.muestras(P.tolist(),60000,semilla=3)
def greedy(cols,n,obj=13):
    pool=[c for c in r10 if c not in cols][:250];cur=(Yt[:,None,:]==enc(cols)[None]).sum(2).max(1);Hp=(Yt[:,None,:]==enc(pool)[None]).sum(2);ch=[]
    while len(ch)<n:
        g=[((np.maximum(cur,Hp[:,j])>=obj).mean() if pool[j] not in ch else -1) for j in range(len(pool))]
        j=int(np.argmax(g));ch.append(pool[j]);cur=np.maximum(cur,Hp[:,j])
    return cols+ch
b18=fill(r1([1,6,8,14]),15)
O={"18 € vigente (R1 1-6-8-14 + 15)":b18,
 "A R1 + 39 top (R17 a 36 €)":fill(r1([1,6,8,14]),39),
 "B 18 € + R1 (1-8-9-13) + 15 top":fill(b18+[c for c in r1([1,8,9,13]) if c not in b18],48-len(b18)-9) if False else None,
 "C 18 € + Reducida 3 (tri 1-8-14, dob 6-9-13)":b18+r3([1,8,14],[6,9,13]),
 "D 48 sencillas top":r10[:48],
 "E 18 € + 24 elegidas para P13":greedy(b18,24,13),
 "F 18 € + 24 elegidas para P12":greedy(b18,24,12),
 "G 18 € + 12 top + 12 para P13":greedy(fill(b18,12),12,13)}
x=b18+r1([1,8,9,13]);O["B 18 € + R1 (1-8-9-13) + 15 top"]=fill(x,48-len(x))
Y=rm.muestras(P.tolist(),300000,semilla=36)
def met(cs):
    C=enc(list(dict.fromkeys(cs)));h=np.zeros(len(Y),dtype=np.int8)
    for j in range(0,len(Y),50000): h[j:j+50000]=(Y[j:j+50000,None,:]==C[None]).sum(2).max(1)
    return [100*sum(pc(c) for c in set(cs)),100*(h>=13).mean(),100*(h>=12).mean(),100*(h>=11).mean(),100*(h>=10).mean()]
res={}
for k,v in O.items():
    m=met(v);res[k]=dict(m=m,cols=v,n=len(v),u=len(set(v)))
    print(f"{k:46s} {len(v)}/{len(set(v))} P14 {m[0]:.3f} P13 {m[1]:.2f} P12 {m[2]:.1f} P11 {m[3]:.1f} P10 {m[4]:.1f}",flush=True)
json.dump(res,open('/tmp/s29/b36.json','w'))
