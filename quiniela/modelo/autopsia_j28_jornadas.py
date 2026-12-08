import json,sys,itertools,math
import numpy as np
Q='/home/user/markitdown/quiniela'
exec(open(Q+'/modelo/caida_columnas/jornadas_reales.py').read().split('out = {}')[0].replace('Q = os.path','Q0 = os.path').replace('import itertools, json, os, sys','import itertools, json, os, sys\nQ="'+Q+'"'))
def carga28():
    d=json.load(open(Q+'/jornadas/j28/j28.json'));P=[];real=[]
    for p in d['partidos'][:14]: P.append(p['mercado']); real.append(p.get('resultado'))
    return np.array(P),real,d['boleto_mesa']['columnas']
rng=np.random.default_rng(3)
print('J  cols  conocidos  media_col_esp media_col_real  mejor_esp mejor_real  P(mejor>=11)esp  P(alguna col >= real-best)  X_esp X_real X_por_col')
for j in (23,24,25,26,27,28):
    if j==28: P,real,cols=carga28()
    else: P,real,cols,_,_=cargar(j)
    known=[i for i,r in enumerate(real) if r]; C=idx(cols); R=np.array([S.index(real[i]) for i in known])
    Pk=P[known]
    hits=(C[:,known]==R).sum(axis=1)
    esp_col=np.mean([sum(Pk[t][C[c,known[t]]] for t in range(len(known))) for c in range(len(C))])
    Y=sim(Pk/Pk.sum(axis=1,keepdims=True),40000) if False else None
    u=rng.random((40000,len(known))); cs=(Pk/Pk.sum(1,keepdims=True)).cumsum(1); Y=(u>=cs[:,0]).astype(np.int8)+(u>=cs[:,1]).astype(np.int8)
    H=(Y[:,None,:]==C[None,:,known]).sum(axis=2); best=H.max(1)
    thr=11 if len(known)==14 else None
    print(j,len(C),len(known),round(esp_col,2),round(hits.mean(),2),round(best.mean(),2),int(hits.max()),
          round(float((best>=11).mean()),3) if thr else '-', round(float((best<=hits.max()).mean()),3),
          round(float(Pk[:,1].sum()),2),int((R==1).sum()),round(float((C[:,known]==1).sum(1).mean()),2))
