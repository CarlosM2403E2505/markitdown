import json,math,numpy as np
S='1X2'; rng=np.random.default_rng(7)
for j in (27,28):
    d=json.load(open(f'jornadas/j{j}/j{j}.json')); ps=d['partidos'][:14]
    P=np.array([m.get('mercado') or m['p'] for m in ps],float); P/=P.sum(1,keepdims=True)
    y=np.array([S.index(m['resultado']) for m in ps])
    C=np.array([[S.index(c) for c in col] for col in d['boleto_mesa']['columnas']])
    h=(C==y).sum(1); best=h.max(); n10=(h>=10).sum()
    sim=(rng.random((200000,14))[:,:,None]>P.cumsum(1)[None]).sum(2)
    H=np.zeros((len(C),200000),np.int8)
    for k,c in enumerate(C): H[k]=(sim==c).sum(1)
    sb=H.max(0); s10=(H>=10).sum(0)
    fav=P.argmax(1); fo=(fav==y).sum(); sf=(sim==fav).sum(1)
    ll=-np.log(P[np.arange(14),y]).sum(); sll=-np.log(P[np.arange(14)[None],sim]).sum(1)
    print(f"J{j}: {len(C)} columnas jugadas. Mejor {best} (esperada {sb.mean():.1f}; P(≤{best})={100*(sb<=best).mean():.1f} %). Columnas ≥10: {n10} (esperadas {s10.mean():.2f}; P(ninguna)={100*(s10==0).mean():.0f} %). Favoritos {fo}/14 (esperados {P.max(1).sum():.1f}; P(≤{fo})={100*(sf<=fo).mean():.1f} %). Sorpresa de la jornada: percentil {100*(sll<ll).mean():.1f}. P(≥13)={100*(sb>=13).mean():.2f} %, P(14)={100*(sb>=14).mean():.3f} %")
    print('  partidos fallados por el favorito:', [ (m['partido'], S[fav[i]], round(P[i,fav[i]],2), m['resultado']) for i,m in enumerate(ps) if fav[i]!=y[i]])
