# J30 definitivo (15/12): R17 (reducida en los 4 más abiertos) + R21 (12 de 15 sencillas con 4 X) + 1 sorpresa de Copa + top,
# con el tope de R18 contado sobre las 15 sencillas juntas (con 7 partidos abiertos, R10+R18 solas no llegan a 15).
import sys,json,math,numpy as np
sys.path.insert(0,'herramientas');import reglas_mesa as rm, boleto_r17 as br
S="1X2";d=json.load(open('jornadas/j30/j30.json'));P=np.array(rm.probabilidades(d['partidos'][:14]))
b=br.boleto(P,15);red=b['reducida'];base=b['base'];deb=[i-1 for i in b['abiertos']];lim=b['tope']
ordn=br.columnas_ordenadas(P);bv=np.array([S.index(x) for x in base])
nx=(ordn==1).sum(1);ch=(ordn!=bv).sum(1)
pool_x4=[''.join(S[v] for v in r) for r in ordn[(nx>=4)&(ch<=4)]]
xm=b['x_max'];pool_top=[''.join(S[v] for v in r) for r in ordn[(nx<=xm)&(ch<=4)][:200000]]
usado=set(red);cnt={};sen=[]
def cabe(c): return c not in usado and all(cnt.get((i,c[i]),0)<lim for i in deb)
def mete(c):
    sen.append(c);usado.add(c)
    for i in deb: cnt[(i,c[i])]=cnt.get((i,c[i]),0)+1
mod=[0,2,5,6,7];k=max(mod,key=lambda j:P[j][0])
top=[c for c in pool_top if cabe(c)][:1]; [mete(c) for c in top]
x4=[]
for c in pool_x4:
    if len(x4)>=12:break
    if cabe(c): mete(c);x4.append(c)
sor=next(c for c in pool_top if c[k]=='1' and cabe(c)); mete(sor)
top2=next(c for c in pool_top if cabe(c)); mete(top2)
C=red+[top[0],top2]+x4+[sor]
m=br.metricas(P,C)
print('triples',b['triples'],'abiertos',b['abiertos'],'tope',lim,'sorpresa partido',k+1,len(set(C)))
print('X por columna',[c.count('X') for c in C]); print({a:round(100*float(x),2) for a,x in m.items()})
for i in deb: print(i+1,{s:sum(c[i]==s for c in C[9:]) for s in S})
json.dump({'C':C,'metricas':{a:float(x) for a,x in m.items()},'triples':b['triples'],'abiertos':b['abiertos'],'sorpresa':k+1},open('jornadas/j30/definitivo_1512.json','w'))
