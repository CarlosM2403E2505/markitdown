import json,numpy as np,datetime as dt
d=json.load(open('datos/lae_historico.json'))['jornadas']
R=[]
for j in d:
    p=j['p'][:14]
    if len(p)<14: continue
    s=[x[2] for x in p]
    if any(x not in '1X2' for x in s): continue
    try: rec=float(j['rec'])/100
    except: continue
    e={c:(int(w),float(pr.replace('.','').replace(',','.'))) for c,w,pr in j['e']}
    wd=[dt.date.fromisoformat(x[4]).weekday() for x in p if x[4]]
    eur=sum(1 for w in wd if w in (1,2,3))>=7
    R.append(dict(f=j['f'],nx=s.count('X'),n2=s.count('2'),rec=rec,w14=e.get(2,(0,0))[0],w13=e[3][0],p13=e[3][1],p12=e[4][1],w12=e[4][0],eur=eur))
print(len(R),'europeas',sum(r['eur'] for r in R))
out={}
for tipo in ('liga','europa'):
  for h in (0,1):
    S=[r for r in R if r['eur']==(tipo=='europa')]
    S=S[:len(S)//2] if h==0 else S[len(S)//2:]
    if len(S)<10: continue
    nx=np.array([r['nx'] for r in S]);n2=np.array([r['n2'] for r in S])
    # winners per million rec (lower = bigger prize)
    for cat in ('w14','w13','w12'):
        y=np.log((np.array([r[cat] for r in S])+0.5)/np.array([r['rec'] for r in S])*1e6)
        X=np.c_[np.ones(len(S)),nx,n2]
        b=np.linalg.lstsq(X,y,rcond=None)[0]
        out.setdefault(tipo,{}).setdefault(cat,[]).append(dict(mitad=h,n=len(S),mult_por_X=round(float(np.exp(-b[1])),2),mult_por_2=round(float(np.exp(-b[2])),2)))
    tab={}
    for k in range(0,10):
        sel=nx==k
        if sel.sum()>=3: tab[k]=dict(jornadas=int(sel.sum()),con_acertante_14=round(100*np.mean([S[i]['w14']>0 for i in np.where(sel)[0]]),0),media_acertantes_14_por_M=round(float(np.mean([S[i]['w14']/S[i]['rec']*1e6 for i in np.where(sel)[0]])),2))
    out[tipo].setdefault('por_X',[]).append(tab)
    out[tipo].setdefault('X_media',[]).append(round(float(nx.mean()),2))
print(json.dumps(out,ensure_ascii=False,indent=0)[:4000])
json.dump(out,open('/tmp/x/lae.json','w'),ensure_ascii=False)
