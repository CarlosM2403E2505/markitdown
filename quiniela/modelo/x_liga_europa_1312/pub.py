import json,glob,numpy as np
rows=[]
for f in sorted(glob.glob('jornadas/j*/j*.json')):
    try: d=json.load(open(f))
    except: continue
    if not isinstance(d,dict) or 'partidos' not in d: continue
    J=d.get('jornada')
    for p in d['partidos']:
        m=p.get('mercado') or None; pub=p.get('publico')
        if not m or not pub or len(pub)!=3 or sum(pub)<90: continue
        pub=[x/sum(pub) for x in pub]
        comp=p.get('competicion','')
        g='Europa' if any(k in comp for k in ('Champions','Europa','Conference','UEFA')) else ('Liga F' if 'Liga F' in comp else 'Liga')
        rows.append((J,g,m,pub,p.get('partido')))
print(len(rows))
res={}
for g in ('Liga','Europa','Liga F'):
    R=[r for r in rows if r[1]==g]
    if not R: continue
    m=np.array([r[2] for r in R]);u=np.array([r[3] for r in R])
    fav=m.argmax(1)
    res[g]=dict(partidos=len(R),jornadas=sorted(set(r[0] for r in R)),X_casas=round(100*m[:,1].mean(),1),X_publico=round(100*u[:,1].mean(),1),
        fav_casas=round(100*m[np.arange(len(m)),fav].mean(),1),fav_publico=round(100*u[np.arange(len(m)),fav].mean(),1))
    # by fav band
    for lo,hi in ((0,.5),(.5,.65),(.65,1.01)):
        s=(m.max(1)>=lo)&(m.max(1)<hi)
        if s.sum(): res[g][f'fav {int(lo*100)}-{int(min(hi,1)*100)}']=dict(n=int(s.sum()),X_casas=round(100*m[s,1].mean(),1),X_publico=round(100*u[s,1].mean(),1),valor_X=round(float(np.mean(m[s,1]/u[s,1])),2),valor_fav=round(float(np.mean(m[s][np.arange(s.sum()),fav[s]]/u[s][np.arange(s.sum()),fav[s]])),2))
print(json.dumps(res,ensure_ascii=False,indent=1))
json.dump(res,open('/tmp/x/pub.json','w'),ensure_ascii=False)
