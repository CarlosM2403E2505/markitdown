import csv,glob,json,math,heapq,numpy as np
from scipy.optimize import minimize
# 1) modelo del público (Liga) con los partidos que tienen mercado y % LAE
pub=json.load(open('/tmp/x/pubrows.json'))
Pm=np.array([r[0] for r in pub]);U=np.array([r[1] for r in pub])
def pubmod(P,a,c):
    w=np.power(np.maximum(P,1e-6),a)*np.array([1,math.exp(c),1]);return w/w.sum(-1,keepdims=True)
f=lambda t:-np.sum(U*np.log(pubmod(Pm,t[0],t[1])))
a,c=minimize(f,[1,0]).x;print('público: a=%.3f c_X=%.3f'%(a,c))
# 2) bloques de Liga (SP1+SP2), cuota de cierre
M=[]
for fn in glob.glob('/tmp/fd/*.csv'):
    for r in csv.DictReader(open(fn,encoding='utf-8-sig',errors='ignore')):
        if not r.get('FTR'):continue
        o=None
        for k in ('AvgC','PSC','B365C','Avg','B365','BbAv'):
            try:o=[float(r[k+x]) for x in 'HDA'];break
            except:pass
        if not o:continue
        q=[1/x for x in o];s=sum(q);d=r['Date'].split('/');y=d[2] if len(d[2])==4 else '20'+d[2]
        M.append((y+d[1]+d[0],r['Div'],[x/s for x in q],'HDA'.index(r['FTR'])))
M.sort();blo=[M[k:k+14] for k in range(0,len(M)-13,14)];nb=len(blo);print('bloques',nb)
N=3.5e6/0.75;POOL={14:0.12*3.5e6,13:0.08*3.5e6}
def topk(score,K):
    beam=[(0.0,'')]
    for s in score: beam=heapq.nlargest(K,[(lp+math.log(max(s[k],1e-12)),cc+'1X2'[k]) for lp,cc in beam for k in range(3)])
    return [cc for _,cc in beam]
def pbin(q):
    d=np.zeros(15);d[0]=1
    for x in q: d[1:]=d[1:]*(1-x)+d[:-1]*x;d[0]*=(1-x)
    return d
def ev_ex(cols,P,Q):
    e=0;p13=0
    for col in cols:
        idx=['1X2'.index(x) for x in col]
        pc=math.prod(P[i][idx[i]] for i in range(14));qc=math.prod(Q[i][idx[i]] for i in range(14))
        e+=pc*POOL[14]/max(1,N*qc)
        for i in range(14):
            for k in range(3):
                if k==idx[i]:continue
                p2=pc/P[i][idx[i]]*P[i][k];q2=qc/Q[i][idx[i]]*Q[i][k]
                qq=[Q[j][idx[j]] if j!=i else Q[i][k] for j in range(14)]
                w13=N*q2*sum((1-x)/x for x in qq)
                e+=p2*POOL[13]/max(1,w13)
    return e/(0.75*len(cols))
EST={'A top-24 por probabilidad (vigente)':0,'B prob × valor^0,5':0.5,'C prob × valor (máximo premio)':1.0}
res={k:[] for k in EST}
for bi,b in enumerate(blo):
    P=np.array([m[2] for m in b]);Q=pubmod(P,a,c);y=[m[3] for m in b]
    qa=[Q[i][y[i]] for i in range(14)];dist=pbin(qa)
    for k,lam in EST.items():
        sc=P*np.power(1/Q,lam);cols=topk(sc,24)
        hits=[sum('1X2'.index(cc[i])==y[i] for i in range(14)) for cc in cols]
        nx=np.mean([cc.count('X') for cc in cols])
        real=0
        for h in hits:
            if h==14: real+=POOL[14]/max(1,N*dist[14])
            if h==13: real+=POOL[13]/max(1,N*dist[13])
        p13=sum(math.prod(P[i]['1X2'.index(cc[i])] for i in range(14)) for cc in cols)
        res[k].append((ev_ex(cols,P,Q),max(hits),real/(0.75*24),nx,p13))
    if bi%200==0:print(bi,flush=True)
out={'publico':dict(a=round(a,3),c_X=round(c,3),partidos=len(pub))}
for k in EST:
    out[k]={}
    for nm,sl in (('2005-16',slice(0,nb//2)),('2016-27',slice(nb//2,nb))):
        r=np.array(res[k][sl])
        out[k][nm]=dict(bloques=len(r),EV_14y13_por_euro=round(float(r[:,0].mean()),4),premio_real_14y13_por_euro=round(float(r[:,2].mean()),4),
          P14_modelo_pct=round(100*float(r[:,4].mean()),4),ge13=round(100*float((r[:,1]>=13).mean()),2),ge12=round(100*float((r[:,1]>=12).mean()),2),ge11=round(100*float((r[:,1]>=11).mean()),2),catorces=int((r[:,1]>=14).sum()),X_por_columna=round(float(r[:,3].mean()),2))
print(json.dumps(out,ensure_ascii=False,indent=1));json.dump(out,open('/tmp/x/ev.json','w'),ensure_ascii=False,indent=1)
