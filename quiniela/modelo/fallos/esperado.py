import json, math, random, sys
S='12X'.index if False else None
IDX={'1':0,'X':1,'2':2}
out=[]
random.seed(7)
tot_z=[];allrows=[]
for j in ['j19','j20','j21','j22','j23','j24','j25','j26']:
    d=json.load(open(f'jornadas/{j}/{j}.json'))
    rows=[]
    for p in d['partidos']:
        r=p.get('resultado')
        if r not in IDX: continue
        P=p.get('mercado') or p['p']; src='casas' if p.get('mercado') else 'mesa'
        s=sum(P); P=[x/s for x in P]
        rows.append((P,IDX[r],src,p.get('competicion',''),p['partido']))
    fav_exp=sum(max(P) for P,_,_,_,_ in rows)
    fav_hit=sum(1 for P,r,*_ in rows if P.index(max(P))==r)
    ll=sum(math.log(P[r]) for P,r,*_ in rows)
    E=sum(sum(x*math.log(x) for x in P) for P,*_ in rows)
    V=sum(sum(x*math.log(x)**2 for x in P)-sum(x*math.log(x) for x in P)**2 for P,*_ in rows)
    z=(ll-E)/math.sqrt(V)
    # sorpresas: resultado con P<25%
    sor=sum(1 for P,r,*_ in rows if P[r]<0.25); sor_e=sum(sum(x for x in P if x<0.25) for P,*_ in rows)
    # mejor columna esperada con columnas jugadas
    cols=(d.get('boleto_mesa') or {}).get('columnas')
    best_act=d.get('mejor_columna'); pct=None; best_exp=None
    if cols and len(rows)==14:
        act=''.join('1X2'[r] for _,r,*_ in rows)
        best_act=max(sum(a==b for a,b in zip(c,act)) for c in cols)
        sims=[]
        for _ in range(4000):
            res=''.join(random.choices('1X2',weights=P)[0] for P,*_ in rows)
            sims.append(max(sum(a==b for a,b in zip(c,res)) for c in cols))
        best_exp=sum(sims)/len(sims); pct=sum(1 for s in sims if s<=best_act)/len(sims)
        dist={k:round(sims.count(k)/len(sims),3) for k in sorted(set(sims))}
    else: dist=None
    allrows+=rows; tot_z.append((ll-E,V))
    out.append(dict(j=j,n=len(rows),fav_esp=round(fav_exp,1),fav_acierto=fav_hit,sorpresas=sor,sorpresas_esp=round(sor_e,1),z_sorpresa=round(z,2),mejor_columna=best_act,mejor_esperada=None if best_exp is None else round(best_exp,1),percentil=pct,dist_mejor=dist))
for o in out: print(o)
num=sum(a for a,_ in tot_z); den=math.sqrt(sum(v for _,v in tot_z)); print('Z global',round(num/den,2))
# calibracion por tramos de P del signo
b={}
for P,r,src,*_ in allrows:
    for k in range(3):
        t=min(int(P[k]*10),8); b.setdefault(t,[0,0,0]); b[t][0]+=P[k]; b[t][1]+=(k==r); b[t][2]+=1
for t in sorted(b): e,a,n=b[t]; print(f'{t*10}-{t*10+10}%: n={n} esp={e:.1f} real={a}')
# fallos del favorito por signo real
mis=[('1X2'[r]) for P,r,*_ in allrows if P.index(max(P))!=r]; print('fallos fav por signo', {s:mis.count(s) for s in '1X2'}, 'X esperadas en fallos', round(sum(P[1] for P,r,*_ in allrows if True),1), 'X reales', sum(1 for P,r,*_ in allrows if r==1))
json.dump(out,open('/tmp/w/esperado.json','w'),ensure_ascii=False,indent=1)
