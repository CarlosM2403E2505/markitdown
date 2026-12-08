import json,math,numpy as np
from scipy.optimize import minimize
def sc(s): a,b=s.split(':')[:2]; return int(a),int(b.split()[0])
H=json.load(open('datos/urgencia_uefa/partidos_betexplorer.json'))
rows=[]
for m in H:
    if len(m.get('odds') or [])!=3: continue
    try: rows.append((m['season'],m['date'][-4:]+m['date'][3:5]+m['date'][:2],m['odds'],sc(m['score'])))
    except: pass
rows.sort(key=lambda x:x[1])
cur=json.load(open('datos/urgencia_uefa/actual_2026.json'))
cr=[(2026,'',r['odds'],sc(r['score'])) for r in cur]
def prep(R):
    X=[]
    for _,_,o,(a,b) in R:
        t=sum(1/x for x in o);p=np.array([1/x/t for x in o]);r=0 if a>b else 1 if a==b else 2
        f=0 if p[0]>=p[2] else 2
        X.append((p,r,f))
    return X
def adj(p,f,al,be):
    w=p.copy();w[f]*=math.exp(al);w[1]*=math.exp(be);return w/w.sum()
def ll(X,al,be): return -np.mean([math.log(adj(p,f,al,be)[r]) for p,r,f in X])
h=len(rows)//2;A=prep(rows[:h]);B=prep(rows[h:]);C=prep(cr)
for tr,te,nm in ((A,B,'fit 1.ª → 2.ª'),(B,A,'fit 2.ª → 1.ª'),(A+B,C,'fit todo → 2026/27')):
    r=minimize(lambda v:ll(tr,*v),[0,0]);al,be=r.x
    print(nm,'alfa %.3f beta %.3f'%(al,be),'log-loss base %.4f ajustado %.4f mejora %+.4f'%(ll(te,0,0),ll(te,al,be),ll(te,0,0)-ll(te,al,be)))
r=minimize(lambda v:ll(A+B+C,*v),[0,0]);print('todo',r.x)
json.dump(list(r.x),open('datos/urgencia_uefa/favorito_europa.json','w'))
print('--- solo favorito')
for tr,te,nm in ((A,B,'1.ª→2.ª'),(B,A,'2.ª→1.ª'),(A+B,C,'todo→2026/27')):
    r=minimize(lambda v:ll(tr,v[0],0),[0]);al=r.x[0]
    d=np.array([math.log(adj(p,f,al,0)[r_])-math.log(p[r_]) for p,r_,f in te])
    print(nm,'alfa %.3f mejora %+.4f ± %.4f (1 EE)'%(al,d.mean(),d.std()/math.sqrt(len(d))))
# bootstrap by fav band
r=minimize(lambda v:ll(A+B,v[0],0),[0]);al=r.x[0];print('alfa final (2019-26)',al)
json.dump({'alfa':al},open('datos/urgencia_uefa/favorito_europa.json','w'))
