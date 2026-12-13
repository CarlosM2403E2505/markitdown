import json,numpy as np
out=[]
for j in range(22,30):
    d=json.load(open(f'jornadas/j{j}/j{j}.json'));ps=d['partidos'][:14]
    res=[]
    for p in ps:
        r=p.get('resultado');s=None
        if isinstance(r,str):
            if r in '1X2' and len(r)==1: s=r
            elif '-' in r:
                a,b=r.split('-')[:2];a=int(a);b=int(b.split()[0]);s='1' if a>b else ('X' if a==b else '2')
        elif isinstance(r,dict): s=r.get('signo')
        res.append(s)
    P=[p.get('mercado') or p['p'] for p in ps]
    cols=(d.get('boleto_mesa') or {}).get('columnas') or []
    if not cols and d.get('jugado_real'):
        jr=d['jugado_real'];cols=jr.get('columnas') if isinstance(jr,dict) else None
    cols=[c for c in (cols or []) if isinstance(c,str) and len(c)==14]
    tipo=d.get('tipo','')
    g='Europa' if 'Europ' in tipo else ('Liga' if 'Liga' in tipo else 'Otra')
    row=dict(j=j,grupo=g,X_reales=res.count('X'),resultados=''.join(x or '?' for x in res),X_esperadas_casas=round(sum(p[1] for p in P),2),
        columnas=len(cols),X_por_columna=round(float(np.mean([c.count('X') for c in cols])),2) if cols else None,
        partidos_con_X_en_alguna=sum(any(c[i]=='X' for c in cols) for i in range(14)) if cols else None,
        X_reales_cubiertas=sum(1 for i in range(14) if res[i]=='X' and any(c[i]=='X' for c in cols)) if cols else None,
        mejor=max(sum(a==b for a,b in zip(c,res)) for c in cols) if cols else None)
    out.append(row);print(row)
json.dump(out,open('/tmp/x/ult.json','w'),ensure_ascii=False)
