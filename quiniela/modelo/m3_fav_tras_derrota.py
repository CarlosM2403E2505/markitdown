"""M3 (prompt v9): ¿el favorito que viene de PERDER su partido europeo anterior gana menos de lo que dan las casas?
Prueba el ajuste −4,5 puntos al favorito (y la R16 debajo) con cuota de cierre, en las dos mitades.
Datos: datos/urgencia_uefa/partidos_betexplorer.json (betexplorer, B)."""
import json,math,numpy as np
H=json.load(open('datos/urgencia_uefa/partidos_betexplorer.json'))
AL=json.load(open('datos/urgencia_uefa/favorito_europa.json'))['alfa']
def sc(s): a,b=s.split(':')[:2]; return int(a),int(b.split()[0])
M=[]
for m in H:
    try: a,b=sc(m['score']); k=m['date'][-4:]+m['date'][3:5]+m['date'][:2]
    except: continue
    M.append(dict(m,a=a,b=b,k=k))
M.sort(key=lambda m:m['k'])
ult={}  # (season, equipo) -> resultado último partido europeo: 'G','E','P'
casos=[]
for m in M:
    s=m['season']; h,w=m['home'],m['away']
    o=m.get('odds') or []
    if len(o)==3 and m['k']>='20190701':
        t=sum(1/x for x in o); p=np.array([1/x/t for x in o]); f=0 if p[0]>=p[2] else 2
        fav=h if f==0 else w
        r=0 if m['a']>m['b'] else 1 if m['a']==m['b'] else 2
        casos.append(dict(p=p,f=f,r=r,k=m['k'],prev=ult.get((s,fav))))
    ra='G' if m['a']>m['b'] else 'E' if m['a']==m['b'] else 'P'
    rb={'G':'P','P':'G','E':'E'}[ra]
    ult[(s,h)]=ra; ult[(s,w)]=rb
def r16(p,f):
    w=p.copy(); w[f]*=math.exp(AL); return w/w.sum()
def menos45(p,f):
    w=p.copy(); d=min(0.045,w[f]-0.01); o=[i for i in range(3) if i!=f]; s=w[o].sum()
    w[f]-=d
    for i in o: w[i]+=d*p[i]/s
    return w
tras=[c for c in casos if c['prev']=='P']
h=len(tras)//2; mitades=[('1.ª mitad',tras[:h]),('2.ª mitad',tras[h:])]
out={'muestra_total':len(casos),'fav_tras_derrota':len(tras),'periodo':[tras[0]['k'],tras[-1]['k']],'mitades':[]}
for nm,X in mitades:
    esp=sum(c['p'][c['f']] for c in X); esp16=sum(r16(c['p'],c['f'])[c['f']] for c in X); gan=sum(c['r']==c['f'] for c in X)
    base=[-math.log(c['p'][c['r']]) for c in X]
    b16=[-math.log(r16(c['p'],c['f'])[c['r']]) for c in X]
    m3=[-math.log(menos45(c['p'],c['f'])[c['r']]) for c in X]
    m316=[-math.log(menos45(r16(c['p'],c['f']),c['f'])[c['r']]) for c in X]
    d=np.array(b16)-np.array(m316)
    row=dict(mitad=nm,n=len(X),ganados=int(gan),esperados_casas=round(esp,1),esperados_r16=round(esp16,1),
      ll_casas=round(np.mean(base),4),ll_casas_menos45=round(np.mean(m3),4),ll_r16=round(np.mean(b16),4),ll_r16_menos45=round(np.mean(m316),4),
      mejora_sobre_r16=round(d.mean(),4),ee=round(d.std()/math.sqrt(len(d)),4))
    out['mitades'].append(row); print(row)
out['entra']=all(r['mejora_sobre_r16']>0 for r in out['mitades'])
print('entra',out['entra'])
json.dump(out,open('datos/m3_fav_tras_derrota.json','w'),ensure_ascii=False,indent=1)
