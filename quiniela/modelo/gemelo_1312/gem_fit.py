import pickle,numpy as np,json
from scipy.optimize import minimize
R=pickle.load(open('/tmp/x/gem.pkl','rb'));n=len(R);R.sort(key=lambda r:r['dt'])
H=[R[:n//2],R[n//2:]];lab=['%s→%s'%(H[0][0]['dt'].year,H[0][-1]['dt'].year),'%s→%s'%(H[1][0]['dt'].year,H[1][-1]['dt'].year)]
def arr(S,fs):
    X=np.array([[f(r) for f in fs] for r in S]);LP=np.log(np.array([r['p'] for r in S]));Y=np.array([r['r'] for r in S]);return X,LP,Y
def model(t,X,LP,k):
    u=t[0]*LP+np.array([t[1],t[2],0])
    if k: u=u+np.stack([X@t[3:3+k],X@t[3+k:3+2*k],np.zeros(len(X))],1)
    u-=u.max(1,keepdims=True);e=np.exp(u);return e/e.sum(1,keepdims=True)
def ll(P,Y):return -np.log(P[np.arange(len(Y)),Y])
def test(fs):
    out=[]
    for a,b in ((0,1),(1,0)):
        XA,LA,YA=arr(H[a],fs);XB,LB,YB=arr(H[b],fs);mu=XA.mean(0);sd=XA.std(0)+1e-9;XA=(XA-mu)/sd;XB=(XB-mu)/sd;k=len(fs)
        t0=minimize(lambda t:ll(model(t,XA,LA,0),YA).mean(),[1,0,0]).x
        t1=minimize(lambda t:ll(model(t,XA,LA,k),YA).mean()+1e-4*np.sum(t[3:]**2),np.r_[1,0,0,np.zeros(2*k)]).x
        d=ll(model(t0,XB,LB,0),YB)-ll(model(t1,XB,LB,k),YB)
        out.append(dict(prueba=lab[b],n=len(YB),mejora=round(float(d.mean()),5),ee=round(float(d.std()/np.sqrt(len(d))),5)))
    return out
T={'gemelo (rendimiento futuro de los 10 más parecidos frente a la cuota)':[lambda r:r['tl'],lambda r:r['tv']],
   'gemelo, diferencia local−visitante':[lambda r:r['tl']-r['tv']],
   'rendimiento propio frente a la cuota hasta hoy (control)':[lambda r:r['own_l'],lambda r:r['own_v']]}
res={k:test(v) for k,v in T.items()}
for k,v in res.items():print(k,v)
# bucket: twin says strong over/under
B={}
for h,S in enumerate(H):
    for r in S:
        for side,idx,tw in (('l',0,r['tl']),('v',2,r['tv'])):
            pts=[3,1,0][r['r']] if idx==0 else [0,1,3][r['r']];exp=3*r['p'][idx]+r['p'][1]
            g='gemelo rinde ≥+0,25 pts/partido' if tw>=0.25 else ('gemelo rinde ≤−0,25 pts/partido' if tw<=-0.25 else None)
            if g:B.setdefault(g,[[],[]])[h].append(pts-exp)
bk={g:[dict(mitad=lab[h],n=len(v[h]),pts_sobre_cuota=round(float(np.mean(v[h])),3),ee=round(float(np.std(v[h])/np.sqrt(len(v[h]))),3)) for h in (0,1)] for g,v in B.items()}
print(json.dumps(bk,ensure_ascii=False))
# winter effect by team type
W={}
for h,S in enumerate(H):
    for r in S:
        mon=r['dt'].month;per='invierno (dic-feb)' if mon in (12,1,2) else 'resto'
        for idx,ppg in ((0,r['ppg_l']),(2,r['ppg_v'])):
            typ='arriba (≥1,7 pts/partido)' if ppg>=1.7 else ('abajo (<1,1)' if ppg<1.1 else 'medio')
            pts=[3,1,0][r['r']] if idx==0 else [0,1,3][r['r']];exp=3*r['p'][idx]+r['p'][1]
            W.setdefault(typ+' · '+per,[[],[]])[h].append(pts-exp)
wk={g:[dict(mitad=lab[h],n=len(v[h]),pts_sobre_cuota=round(float(np.mean(v[h])),3),ee=round(float(np.std(v[h])/np.sqrt(len(v[h]))),3)) for h in (0,1)] for g,v in sorted(W.items())}
for g,v in wk.items():print(g,v)
json.dump(dict(logit=res,tramos_gemelo=bk,invierno=wk,partidos=n),open('/tmp/x/gem_res.json','w'),ensure_ascii=False,indent=1)
