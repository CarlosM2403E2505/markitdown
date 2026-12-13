import csv,glob,math,collections,numpy as np
rows=[]
for f in sorted(glob.glob('/tmp/fd/*.csv')):
    for r in csv.DictReader(open(f,encoding='latin-1')):
        try:
            o=[float(r.get('PSCH') or r.get('AvgCH') or r['AvgH']),float(r.get('PSCD') or r.get('AvgCD') or r['AvgD']),float(r.get('PSCA') or r.get('AvgCA') or r['AvgA'])]
            hh,ha,fh,fa=int(r['HTHG']),int(r['HTAG']),int(r['FTHG']),int(r['FTAG'])
        except: continue
        d=r['Date'].split('/'); y=int(d[2]); y=y+2000 if y<100 else y
        rows.append((f.split('/')[-1],(y,int(d[1]),int(d[0])),r['HomeTeam'],r['AwayTeam'],o,hh,ha,fh,fa))
rows.sort(key=lambda x:(x[0],x[1]))
st=collections.defaultdict(lambda:{'n':0,'lead':0,'trail':0,'rem':0})
X=[]
for fn,dt,h,a,o,hh,ha,fh,fa in rows:
    sh,sa=st[(fn,h)],st[(fn,a)]
    if sh['n']>=8 and sa['n']>=8:
        lr=lambda s:s['lead']/s['n']; rr=lambda s:(s['rem']+1)/(s['trail']+2)
        inv=[1/x for x in o]; s=sum(inv); p=[x/s for x in inv]
        res=0 if fh>fa else (1 if fh==fa else 2)
        X.append((dt,p,lr(sh)-lr(sa),rr(sh)-rr(sa),res))
    for t,me,ot,mf,of in ((h,hh,ha,fh,fa),(a,ha,hh,fa,fh)):
        s=st[(fn,t)]; s['n']+=1; s['lead']+=me>ot
        if me<ot: s['trail']+=1; s['rem']+=mf>=of
X.sort(key=lambda x:x[0]); n=len(X); H=[X[:n//2],X[n//2:]]
def ll(D,b,k):
    t=0
    for dt,p,f1,f2,res in D:
        f=(f1,f2)[k]; q=[p[0]*math.exp(b*f),p[1],p[2]*math.exp(-b*f)]; s=sum(q); t-=math.log(q[res]/s)
    return t/len(D)
print('n',n)
for k,name in ((0,'primer gol (va ganando al descanso)'),(1,'remontada (no pierde yendo perdiendo al descanso)')):
    for a,b_ in ((0,1),(1,0)):
        grid=np.linspace(-1.5,1.5,61); bb=min(grid,key=lambda b:ll(H[a],b,k))
        print(name,'ajuste mitad',a+1,'beta',round(bb,2),'test mitad',b_+1,'casas',round(ll(H[b_],0,k),5),'con regla',round(ll(H[b_],bb,k),5),'mejora',round(ll(H[b_],0,k)-ll(H[b_],bb,k),5))
