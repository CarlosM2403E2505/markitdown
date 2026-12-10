import json,math,numpy as np
D=json.load(open('/tmp/aut/jornadas.json')); S='1X2'
llm=llk=0;n=0;rows=[]
for j,d in D.items():
    res=d['res'];mesa=d['mesa'];merc=d['merc'];cols=d['cols']
    for i in range(14):
        if res[i] and merc[i]:
            k=S.index(res[i]); llm+=-math.log(max(mesa[i][k],1e-9)); llk+=-math.log(max(merc[i][k],1e-9)); n+=1
    known=[i for i in range(14) if res[i]]
    if cols:
        h=[sum(c[i]==res[i] for i in known) for c in cols]
        rows.append((j,len(cols),len(known),max(h),sum(x>=10 for x in h),sum(x>=11 for x in h),sum(x>=12 for x in h)))
    # P(favoritos <= observado)
    pf=[max(mesa[i]) for i in known]; obs=sum(S[int(np.argmax(mesa[i]))]==res[i] for i in known)
    dist=np.array([1.0])
    for p in pf: dist=np.convolve(dist,[1-p,p])
    print(f"J{j}: favoritos {obs}/{len(known)}, esperados {sum(pf):.1f}, P(≤{obs})={dist[:obs+1].sum()*100:.1f} %")
print('partidos con mercado',n,'logloss mesa',round(llm/n,4),'mercado',round(llk/n,4))
for r in rows: print('J%s cols %d conocidos %d mejor %d  ≥10:%d ≥11:%d ≥12:%d'%r)
