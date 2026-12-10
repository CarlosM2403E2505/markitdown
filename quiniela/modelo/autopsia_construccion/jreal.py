import sys,json,numpy as np
sys.argv=['x','24']; exec(open('/tmp/aut/bt.py').read().split("M=[]")[0])
exec(open('/tmp/aut/bt.py').read().split("B=[M[k")[1].split("def run(")[0].split("\n",1)[1])
D=json.load(open('/tmp/aut/jornadas.json')); S='1X2'
def formats(P,N=24):
    pool,sc=beam(P,1500); fav=P.argmax(1); F={'Sencillas top-24 (antiguo, J21-23, J28)':pool[:24]}
    op=np.sort(np.argsort(P.max(1))[:4]); r1=[]
    for w in T42:
        c=fav.copy(); c[op]=w; r1.append(c)
    s1=set(map(tuple,r1)); F['R17 Reducida 1 + 15 (J29)']=np.array(r1+[c for c in pool if tuple(c) not in s1][:15])
    o=np.argsort(P.max(1)); tri_=np.sort(o[:3]); dd=np.sort(o[3:6]); r3=[]
    for w in R3W:
        c=fav.copy()
        for j,i in enumerate(dd): s2=np.sort(np.argsort(-P[i])[:2]); c[i]=s2[w[j]]
        for j,i in enumerate(tri_): c[i]=w[3+j]
        r3.append(c)
    F['Reducida 3 sola (R15)']=np.array(uniq(r3))
    d7=np.sort(o[:7]); r2=[]
    for w in H74:
        c=fav.copy()
        for j,i in enumerate(d7): s2=np.sort(np.argsort(-P[i])[:2]); c[i]=s2[w[j]]
        r2.append(c)
    s2_=set(map(tuple,r2)); F['Reducida 2 + 8']=np.array(r2+[c for c in pool if tuple(c) not in s2_][:8])
    return F
tot={}
out={}
for j,d in D.items():
    if int(j)<21: continue
    P=np.array([m if m else p for m,p in zip(d['merc'],d['mesa'])],float); P/=P.sum(1,keepdims=True)
    known=[i for i in range(14) if d['res'][i]]; y=np.array([S.index(d['res'][i]) if d['res'][i] else -1 for i in range(14)])
    F=formats(P)
    if d['cols']: F['JUGADO']=np.array([[S.index(ch) for ch in c] for c in d['cols']])
    out[j]={}
    for k,C in F.items():
        h=(C[:,known]==y[known]).sum(1)
        out[j][k]=[int(h.max()),int((h>=10).sum()),int((h>=11).sum()),int((h>=12).sum()),len(C)]
        if j!='28':
            t=tot.setdefault(k,[0,0,0,0,0]); t[0]+=h.max();t[1]+=(h>=10).sum();t[2]+=(h>=11).sum();t[3]+=(h>=12).sum();t[4]+=1
    print('J'+j,' | '.join(f"{k.split(' (')[0]}: mejor {v[0]}, ≥10 {v[1]}, ≥11 {v[2]}, ≥12 {v[3]}" for k,v in out[j].items()))
print('TOTAL J21-J27 (mejor suma, cols≥10, ≥11, ≥12):')
for k,t in tot.items(): print(' ',k,int(t[0]),int(t[1]),int(t[2]),int(t[3]),'jornadas',t[4])
json.dump(out,open('/tmp/aut/jreal.json','w'),ensure_ascii=False,indent=1)
