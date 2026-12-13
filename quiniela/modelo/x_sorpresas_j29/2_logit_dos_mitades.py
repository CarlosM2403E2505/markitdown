import pickle,numpy as np,json
from scipy.optimize import minimize
out=pickle.load(open('/tmp/s/out.pkl','rb'))
def half(m): return 0 if m['dt'].year*100+m['dt'].month<201607 else 1
def ll(P,y): return -np.mean(np.log(P[np.arange(len(y)),y]))
def build(feats,sub):
    X=[];LP=[];Y=[]
    for m,f in sub:
        v=[]
        ok=True
        for k in feats:
            x=f.get(k)
            if x is None: ok=False;break
            v.append(x)
        if not ok: continue
        X.append(v);LP.append(np.log(m['p']));Y.append(m['r'])
    return np.array(X,float),np.array(LP),np.array(Y)
def model(th,X,LP,nf):
    # recal: a*logp + c_k (k=H,D) ; factors b_k (H,D)
    a=th[0];c=np.array([th[1],th[2],0]);
    u=a*LP+c
    if nf:
        bH=th[3:3+nf];bD=th[3+nf:3+2*nf]
        u=u+np.stack([X@bH,X@bD,np.zeros(len(X))],1)
    u-=u.max(1,keepdims=True);e=np.exp(u);return e/e.sum(1,keepdims=True)
def fit(X,LP,Y,nf):
    th0=np.zeros(3+2*nf);th0[0]=1
    r=minimize(lambda t:ll(model(t,X,LP,nf),Y)+1e-4*np.sum(t[3:]**2),th0,method='BFGS')
    return r.x
def test(feats):
    res=[]
    for tr,te in ((0,1),(1,0)):
        A=build(feats,[o for o in out if half(o[0])==tr]);B=build(feats,[o for o in out if half(o[0])==te])
        mu=A[0].mean(0);sd=A[0].std(0)+1e-9
        XA=(A[0]-mu)/sd;XB=(B[0]-mu)/sd
        t0=fit(XA,A[1],A[2],0);t1=fit(XA,A[1],A[2],len(feats))
        l0=ll(model(t0,XB,B[1],0),B[2]);l1=ll(model(t1,XB,B[1],len(feats)),B[2])
        lraw=ll(np.exp(B[1]),B[2])
        res.append(dict(n_ajuste=len(A[2]),n_prueba=len(B[2]),ll_casas=round(lraw,5),ll_recal=round(l0,5),ll_factor=round(l1,5),mejora=round(l0-l1,5),ee=round(float(np.std(np.log(model(t0,XB,B[1],0)[np.arange(len(B[2])),B[2]])-np.log(model(t1,XB,B[1],len(feats))[np.arange(len(B[2])),B[2]]))/np.sqrt(len(B[2]))),5)))
    return res
H={'H_ultimo_resultado':['last_l','last_v'],
   'H_estilo_goles':['gf_l','ga_l','gf_v','ga_v'],
   'H_estilo_tiros_puerta':['sf_l','sa_l','sf_v','sa_v'],
   'H_tendencia_empate':['dr_l','dr_v'],
   'H_bestia_negra_h2h_vs_cuota':['h2h_res'],
   'H_sorpresa_previa':['up_l','up_v'],'H_todo':['last_l','last_v','gf_l','ga_l','gf_v','ga_v','dr_l','dr_v','h2h_res']}
R={k:test(v) for k,v in H.items()}
for k,v in R.items(): print(k,[(x['mejora'],x['ee'],x['n_prueba']) for x in v])
json.dump(R,open('/tmp/s/R.json','w'),indent=1)
