import csv,glob,json,math,sys
import numpy as np
def fl(r,k):
    try: v=float(r[k]); return v if v>1 else None
    except: return None
def prop(o): q=[1/v for v in o]; s=sum(q); return [v/s for v in q]
M=[]
for fn in sorted(glob.glob(''+sys.argv[1]+'/*.csv')):
    lg=fn.split('/')[-1][:3].rstrip('_')
    for r in csv.DictReader(open(fn,encoding='latin-1')):
        try: hg,ag=int(r['FTHG']),int(r['FTAG'])
        except: continue
        c=a=None
        for ks in (("PSCH","PSCD","PSCA"),("AvgCH","AvgCD","AvgCA")):
            o=[fl(r,k) for k in ks]
            if None not in o: c=prop(o);break
        for ks in (("PSH","PSD","PSA"),("AvgH","AvgD","AvgA")):
            o=[fl(r,k) for k in ks]
            if None not in o: a=prop(o);break
        ou=[fl(r,'AvgC>2.5'),fl(r,'AvgC<2.5')]
        if c is None or a is None: continue
        d=r['Date'].split('/'); d=f"{'20'+d[2] if len(d[2])==2 else d[2]}-{d[1]}-{d[0]}"
        po=prop(ou)[0] if None not in ou else None
        M.append((d,lg,a,c,po,hg==ag))
M.sort(); n=len(M); H=[M[:n//2],M[n//2:]]
out={}
def cal(sel):
    return {"n":len(sel),"X_P_%":round(100*np.mean([m[3][1] for m in sel]),2),"X_real_%":round(100*np.mean([m[5] for m in sel]),2),
            "et_pts":round(100*math.sqrt(np.mean([m[3][1] for m in sel])*(1-np.mean([m[3][1] for m in sel]))/len(sel)),2)}
for nm,f in (("todas",lambda m:True),("España SP1+SP2",lambda m:m[1] in('SP1','SP2')),("X ≥28 %",lambda m:m[3][1]>=0.28),("favorito 45-65 %",lambda m:0.45<=max(m[3][0],m[3][2])<0.65),
             ("X sube ≥2 pts apertura→cierre",lambda m:m[3][1]-m[2][1]>=0.02),("más de 2,5 <45 % (partido cerrado)",lambda m:m[4] is not None and m[4]<0.45)):
    out[nm]=[cal([m for m in h if f(m)]) for h in H]
# ¿más/menos 2,5 anticipa la X por encima del 1X2? logística sobre el residuo: ajustar en una mitad, probar en la otra
def ll(sel,b):
    s=0
    for m in sel:
        px=m[3][1]; lo=math.log(px/(1-px))+b*(0.5-m[4]); q=1/(1+math.exp(-lo)); s-=math.log(q if m[5] else 1-q)
    return s/len(sel)
Hs=[[m for m in h if m[4] is not None] for h in H]; bs=[x/10 for x in range(-10,21)]
for h in (0,1):
    bb=min(bs,key=lambda b:ll(Hs[h],b)); o=Hs[1-h]
    out[f"OU: b de mitad {h+1}"]=bb; out[f"OU: logloss X mitad {2-h} solo 1X2"]=round(ll(o,0),5); out[f"OU: logloss X mitad {2-h} con OU"]=round(ll(o,bb),5)
# Europa (urgencia_uefa/filas.json: q cierre, y, dh/da = local/visitante ya decidido)
F=json.load(open('/home/user/markitdown/quiniela/datos/urgencia_uefa/filas.json')); F.sort(key=lambda r:(r['season'],r['rd'])); k=len(F)
for nm,f in (("Europa todas",lambda r:True),("Europa algún equipo ya decidido",lambda r:r['dh'] or r['da'])):
    out[nm]=[]
    for sel in (F[:k//2],F[k//2:]):
        s=[r for r in sel if f(r)]; p=np.mean([r['q'][1] for r in s]); out[nm].append({"n":len(s),"X_P_%":round(100*p,2),"X_real_%":round(100*np.mean([r['y']==1 for r in s]),2),"et_pts":round(100*math.sqrt(p*(1-p)/len(s)),2)})
json.dump(out,open('datos/autopsia_j28_x.json','w'),ensure_ascii=False,indent=1)
for k2,v in out.items(): print(k2,v)
