import sys,json,itertools,numpy as np
sys.path.insert(0,'herramientas');import reglas_mesa as rm
cs={"1-0":15,"2-0":8.5,"2-1":15,"3-0":7.5,"3-1":12,"3-2":34,"4-0":9.5,"4-1":13,"4-2":34,"4-3":101,"5-0":13,"5-1":21,"5-2":41,"5-3":126,"6-0":23,"6-1":34,"6-2":67,"6-3":201,"7-0":41,"7-1":51,"7-2":101,"8-0":67,"8-1":81,"8-2":201,"9-0":151,"9-1":201,"0-0":19,"1-1":11,"2-2":19,"3-3":51,"4-4":201,"0-1":34,"0-2":67,"1-2":34,"0-3":201,"1-3":81,"2-3":51,"1-4":351,"2-4":251,"3-4":201}
t=sum(1/v for v in cs.values());p={k:1/v/t for k,v in cs.items()}
M0=sum(v for k,v in p.items() if int(k[0])>=3 and k[2]=='0');M1=sum(v for k,v in p.items() if int(k[0])>=3 and k[2]=='1')
print('bet365 resultado correcto: margen %.0f%%  M-0 %.1f  M-1 %.1f  2-0 %.1f 2-1 %.1f'%(100*(t-1),100*M0,100*M1,100*p['2-0'],100*p['2-1']))
d=json.load(open('jornadas/j29/j29.json'));P=np.array(rm.probabilidades(d['partidos'][:14]))
def pc(c): return float(np.prod([P[i]['1X2'.index(s)] for i,s in enumerate(c)]))
# sistema externo 2T+2D
ext=[[ '1X2'] , ['1'],['2'],['1'],['1'],['X2'],['1'],['1X2'],['1X'],['1'],['2'],['2'],['2'],['1']]
cols=[''.join(x) for x in itertools.product(*[e[0] for e in ext])]
Y=rm.muestras(P.tolist(),300000,semilla=77)
def met(cs_):
    C=np.array([['1X2'.index(x) for x in c] for c in set(cs_)],dtype=np.int8);h=np.zeros(len(Y),dtype=np.int8)
    for j in range(0,len(Y),50000): h[j:j+50000]=(Y[j:j+50000,None,:]==C[None]).sum(2).max(1)
    return 'ap %d  P14 %.3f P13 %.2f P12 %.1f P11 %.1f'%(len(cs_),100*sum(pc(c) for c in set(cs_)),100*(h>=13).mean(),100*(h>=12).mean(),100*(h>=11).mean())
print('externo 2T+2D 27 €',met(cols))
vig=d['boleto_mesa']['columnas'];print('vigente 18 €',met(vig))
# cubrir el 7 con X en las 5 sencillas menos probables
best=max(vig,key=pc)
lp=np.log(P)[np.arange(14),np.array(list(itertools.product(range(3),repeat=14)),dtype=np.int8)].sum(1)
idx=np.array(list(itertools.product(range(3),repeat=14)),dtype=np.int8);o=np.argsort(-lp)[:20000]
top=[''.join('1X2'[v] for v in idx[i]) for i in o]
x7=[c for c in top if c[6]=='X' and c.count('X')<=4 and sum(a!=b for a,b in zip(c,best))<=4 and c not in vig]
for k in (3,5,8):
    s=sorted(vig[9:],key=pc)[k:];alt=vig[:9]+s+x7[:k]
    print('7X en %d sencillas'%k,met(alt))
print('P(7 sale X) mesa %.3f'%P[6][1])
