import sys,json,math,numpy as np
sys.path.insert(0,'herramientas');import reglas_mesa as rm, boleto_r17 as br
d=json.load(open('jornadas/j30/j30.json'));P=np.array(rm.probabilidades(d['partidos'][:14]))
b=br.boleto(P,15);base=b['reducida']+b['sencillas'];S="1X2"
mod=[0,2,4,5,6,7,10]  # 1,3,5,6,7,8,11 (índices) modestos en casa
med=[0,2,5,6,7]       # tramo medio (70 %)
def con_sorpresa(k,partidos):
    # sustituye las k últimas sencillas por la sencilla top con el 1 del modesto en uno de 'partidos' (una por partido, en orden de P)
    s=list(b['sencillas']); usado=set(base); nuevas=[]
    orden=sorted(partidos,key=lambda i:-P[i][0])
    for i in orden[:k]:
        for c in s:
            if sum(x!=y for x,y in zip(c,b['base']))>3: continue
            c2=c[:i]+'1'+c[i+1:]
            if c2 not in usado: nuevas.append(c2); usado.add(c2); break
    return b['reducida']+s[:15-len(nuevas)]+nuevas
R={"vigente":br.metricas(P,base)}
for k in (1,2,3,5):
    R[f"{k} sorpresa(s) del modesto (1)"]=br.metricas(P,con_sorpresa(k,med))
cols3=con_sorpresa(3,med)
print('cambios',[sum(x!=y for x,y in zip(c,b['base'])) for c in cols3[9:]])
for k,v in R.items(): print(f"{k:34s} P14 {100*v['p14']:.2f} P13 {100*v['p13']:.2f} P12 {100*v['p12']:.1f} P11 {100*v['p11']:.1f} P10 {100*v['p10']:.1f}")
json.dump({k:v for k,v in R.items()},open('jornadas/j30/sorpresa_copa_1312.json','w'),ensure_ascii=False,indent=1)

json.dump(cols3,open('/tmp/s30/cols3.json','w'))
