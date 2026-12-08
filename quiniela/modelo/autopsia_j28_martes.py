"""Autopsia martes J28 (8/12/2026). Mide fuera de muestra: (A) regla de diversificación de signos en 48 sencillas,
(B) movimiento apertura->cierre (proxy de bajas que el mercado no absorbe). Datos football-data.co.uk (B), 11 ligas 2019/20-2026/27."""
import csv, glob, sys, json, heapq, math
import numpy as np
D = sys.argv[1]
def fl(r,k):
    try: v=float(r[k]); return v if v>1 else None
    except: return None
def prop(o): q=[1/v for v in o]; s=sum(q); return [v/s for v in q]
M=[]
for fn in sorted(glob.glob(D+'/*.csv')):
    try: rows=list(csv.DictReader(open(fn,encoding='latin-1')))
    except Exception: continue
    for r in rows:
        try: hg,ag=int(r['FTHG']),int(r['FTAG'])
        except: continue
        c=None
        for ks in (("PSCH","PSCD","PSCA"),("AvgCH","AvgCD","AvgCA"),("B365CH","B365CD","B365CA")):
            o=[fl(r,k) for k in ks]
            if None not in o: c=o;break
        a=None
        for ks in (("PSH","PSD","PSA"),("AvgH","AvgD","AvgA"),("B365H","B365D","B365A")):
            o=[fl(r,k) for k in ks]
            if None not in o: a=o;break
        if c is None or a is None: continue
        d=r['Date'].split('/'); 
        if len(d)!=3: continue
        d=f"{'20'+d[2] if len(d[2])==2 else d[2]}-{d[1]}-{d[0]}"
        M.append((d+r.get('Time',''),prop(a),prop(c),0 if hg>ag else 1 if hg==ag else 2))
M.sort(key=lambda x:x[0]); n=len(M); print('partidos',n,M[0][0][:10],M[-1][0][:10],file=sys.stderr)
out={"partidos":n,"desde":M[0][0][:10],"hasta":M[-1][0][:10]}
half=lambda i:0 if i<n//2 else 1
# ---------- B: movimiento apertura->cierre ----------
B={}
for h in (0,1):
    sel=[m for i,m in enumerate(M) if half(i)==h]
    # favorito de apertura que pierde >=3 pts hasta el cierre
    g=[m for m in sel if max(m[1])>=0.4 and (m[1][int(np.argmax(m[1]))]-m[2][int(np.argmax(m[1]))])>=0.03]
    f=[int(np.argmax(m[1])) for m in g]
    pc=sum(m[2][k] for m,k in zip(g,f)); real=sum(m[3]==k for m,k in zip(g,f))
    xp=sum(m[2][1] for m in g); xr=sum(m[3]==1 for m in g)
    B[h]={"n":len(g),"fav_P_cierre_%":round(100*pc/len(g),2),"fav_real_%":round(100*real/len(g),2),"X_P_cierre_%":round(100*xp/len(g),2),"X_real_%":round(100*xr/len(g),2),
          "error_tipico_pts":round(100*math.sqrt(pc/len(g)*(1-pc/len(g))/len(g)),2)}
# extrapolar el movimiento: p = norm(pc + b*(pc-pa)); ajustar b en una mitad, probar en la otra
def ll(sel,b):
    s=0
    for _,pa,pc,y in sel:
        p=[max(1e-4,c+b*(c-a)) for a,c in zip(pa,pc)]; t=sum(p); s-=math.log(p[y]/t)
    return s/len(sel)
H=[[m for i,m in enumerate(M) if half(i)==h] for h in (0,1)]
bs=[x/10 for x in range(-5,11)]
for h in (0,1):
    bb=min(bs,key=lambda b:ll(H[h],b)); o=H[1-h]
    B[f"b_ajustado_mitad{h+1}"]=bb; B[f"logloss_mitad{2-h}_cierre"]=round(ll(o,0),5); B[f"logloss_mitad{2-h}_con_b"]=round(ll(o,bb),5)
out["B_movimiento"]=B; print(json.dumps(B,ensure_ascii=False),file=sys.stderr)
# ---------- A: diversificación en bloques de 14 ----------
def topk(P,K):
    beam=[(0.0,'')]
    for p in P:
        nb=[(lp+math.log(max(p[s],1e-9)),c+'1X2'[s]) for lp,c in beam for s in range(3)]
        beam=heapq.nlargest(K,nb)
    return beam
def elegir(P,pool,regla,N=48):
    if regla is None: return [c for _,c in pool[:N]]
    fav=[int(np.argmax(p)) for p in P]
    need={}
    for i,p in enumerate(P):
        if regla[0]=='min' and max(p)<regla[2]: need[i]=math.ceil(regla[1]*N)   # columnas con signo distinto del favorito
    got={i:0 for i in need}; ch=[]
    for lp,c in pool:
        if len(ch)==N: break
        alt=[i for i in need if '1X2'.index(c[i])!=fav[i]]
        deficit=sum(max(0,need[i]-got[i]) for i in need)
        ayuda=any(got[i]<need[i] for i in alt)
        if ayuda or (N-len(ch))>deficit:
            ch.append(c)
            for i in alt: got[i]+=1
    for lp,c in pool:
        if len(ch)==N: break
        if c not in ch: ch.append(c)
    return ch
REG={"R0 top-48 (actual)":None,"D15: abiertos (<55%) ≥15% alternativo":('min',0.15,0.55),"D25: abiertos (<55%) ≥25% alternativo":('min',0.25,0.55),
     "D33: abiertos (<55%) ≥33% alternativo":('min',0.33,0.55),"D25b: <65% ≥25% alternativo":('min',0.25,0.65)}
blo=[M[k:k+14] for k in range(0,n-13,14)]; nb=len(blo); print('bloques',nb,file=sys.stderr)
res={k:[] for k in REG}
for bi,b in enumerate(blo):
    P=[m[2] for m in b]; y=''.join('1X2'[m[3]] for m in b)
    pool=topk(P,6000)
    for k,r in REG.items():
        cols=elegir(P,pool,r)
        best=max(sum(a==c for a,c in zip(col,y)) for col in cols)
        p14=sum(math.prod(P[i]['1X2'.index(col[i])] for i in range(14)) for col in set(cols))
        res[k].append((best,p14))
A={}
for k in REG:
    A[k]={}
    for nm,sl in (("todas",slice(0,nb)),("1.ª mitad",slice(0,nb//2)),("2.ª mitad",slice(nb//2,nb))):
        r=res[k][sl]; bst=np.array([x[0] for x in r]); e=np.array([x[1] for x in r])
        A[k][nm]={"bloques":len(r),"media_mejor":round(float(bst.mean()),3),"real_%>=11":round(100*float((bst>=11).mean()),2),"real_%>=12":round(100*float((bst>=12).mean()),2),
                  "real_%>=13":round(100*float((bst>=13).mean()),2),"real_14":int((bst>=14).sum()),"P14_modelo_%":round(100*float(e.mean()),4)}
out["A_diversificacion"]=A
# calibración del signo alternativo en partidos abiertos (fav<55%)
C={}
for h in (0,1):
    sel=[m for i,m in enumerate(M) if half(i)==h and max(m[2])<0.55]
    pe=sum(1-max(m[2]) for m in sel); re=sum(m[3]!=int(np.argmax(m[2])) for m in sel)
    C[h]={"n":len(sel),"no_favorito_P_cierre_%":round(100*pe/len(sel),2),"no_favorito_real_%":round(100*re/len(sel),2)}
out["C_calibracion_abiertos"]=C
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=1); print(json.dumps(out,ensure_ascii=False,indent=1))
