import json,itertools,math,numpy as np
S='1X2'
out={}
for j in range(19,29):
    d=json.load(open(f'jornadas/j{j}/j{j}.json'))
    ps=d['partidos'][:14]
    res=[]
    for m in ps:
        r=m.get('resultado'); res.append(r if r in ('1','X','2') else None)
    mesa=[m['p'] for m in ps]; merc=[m.get('mercado') for m in ps]
    b=d.get('boleto_mesa') or {}
    cols=b.get('columnas') or d.get('columnas_jugadas') or []
    if cols and isinstance(cols[0],dict): cols=[c.get('signos') or c.get('columna') for c in cols]
    cols=[c for c in cols if isinstance(c,str) and len(c)==14]
    out[j]=dict(mesa=mesa,merc=merc,res=res,cols=cols)
    if not cols: print(j,'sin columnas',type(d.get('columnas_jugadas'))); continue
    C=np.array([[S.index(ch) for ch in c] for c in cols])
    n=len(cols)
    agree=np.mean([np.mean(C[a]==C[b]) for a,b in itertools.combinations(range(n),2)]) if n>1 else 1
    # per-match share of fav (by mesa) sign vs p
    sh=[];pf=[]
    for i in range(14):
        f=int(np.argmax(mesa[i])); sh.append(np.mean(C[:,i]==f)); pf.append(mesa[i][f])
    known=[i for i in range(14) if res[i]]
    best=max(sum(c[i]==res[i] for i in known) for c in cols)
    favok=sum(S[int(np.argmax(mesa[i]))]==res[i] for i in known)
    efav=sum(max(mesa[i]) for i in known)
    print(f"J{j}: {n} col, coincidencia media entre columnas {agree*100:.0f}%, partidos con el favorito en ≥90% de columnas {sum(s>=.9 for s in sh)}/14 (p media de esos {np.mean([p for s,p in zip(sh,pf) if s>=.9]):.2f}), mejor {best}/{len(known)}, favoritos {favok}/{len(known)} (esperados {efav:.1f})")
json.dump(out,open('/tmp/aut/jornadas.json','w'))
