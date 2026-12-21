# mide en Premier y Premiership (cierre, Shin) lo que las reglas de la mesa solo habían medido en España
import csv,glob,math,numpy as np,datetime as dt
def shin(c):
    q=[1/v for v in c];S=sum(q)
    if S<=1.0001:return [v/S for v in q]
    g=lambda z:[((z*z+4*(1-z)*v*v/S)**.5-z)/(2*(1-z)) for v in q]
    lo,hi=0,.4
    for _ in range(40):
        m=(lo+hi)/2
        if sum(g(m))>1: lo=m
        else: hi=m
    p=g(lo);z=sum(p);return [v/z for v in p]
R=[]
for f in glob.glob('/tmp/s32/fd/*.csv'):
    l=f.split('/')[-1][:-8]; y=int(f[-8:-6])
    for r in csv.DictReader(open(f,encoding='utf-8-sig',errors='ignore')):
        if not r.get('FTR'):continue
        c=None
        for k in (('AvgCH','AvgCD','AvgCA'),('B365CH','B365CD','B365CA'),('PSCH','PSCD','PSCA'),('AvgH','AvgD','AvgA'),('BbAvH','BbAvD','BbAvA')):
            try:c=[float(r[x]) for x in k];break
            except:pass
        u=None
        for k in (('AvgC>2.5','AvgC<2.5'),('Avg>2.5','Avg<2.5'),('BbAv>2.5','BbAv<2.5')):
            try:u=[float(r[x]) for x in k];break
            except:pass
        if not c or min(c)<=1:continue
        d=r['Date'].split('/');d=dt.date(int(d[2])+(2000 if len(d[2])==2 else 0),int(d[1]),int(d[0]))
        R.append((l,y,d,shin(c),'HDA'.index(r['FTR']),(1/u[1])/(1/u[0]+1/u[1]) if u else None))
print(len(R),{l:sum(x[0]==l for x in R) for l in('E0','SC0')})
half=lambda x:0 if x[1]<22 else 1
def rep(n,S,extra=None):
    for h in(0,1,2):
        s=[x for x in S if h==2 or half(x)==h]
        if not s:continue
        P=np.array([x[3] for x in s]);Y=np.array([x[4] for x in s]);O=np.eye(3)[Y]
        se=np.sqrt((P*(1-P)).mean(0)/len(s))
        print(f"{n:28s} {['17-21','22-26','todo'][h]} n={len(s):4d} dado {np.round(100*P.mean(0),1)} real {np.round(100*O.mean(0),1)} ±{100*se[1]:.1f}")
for l in('E0','SC0'):
    A=[x for x in R if x[0]==l]
    rep(l,A)
    fav=lambda x:max(x[3])
    for a,b in((0,.45),(.45,.55),(.55,.65),(.65,.75),(.75,1)):
        S=[(x[0],x[1],x[2],([max(x[3][0],x[3][2]),x[3][1],min(x[3][0],x[3][2])]),(x[4] if x[4]==1 else (0 if (x[4]==0)==(x[3][0]>=x[3][2]) else 2)),x[5]) for x in A if a<=fav(x)<b]
        rep(f"{l} fav {a}-{b} (F/X/D)",S)
    rep(l+' R20 igualado,<2,5>=55',[x for x in A if abs(x[3][0]-x[3][2])<.1 and x[5] and x[5]>=.55])
    rep(l+' 26-31 dic',[x for x in A if x[2].month==12 and x[2].day>=26])
S=[x for x in R if x[0]=='E0' and .60<=x[3][2]<=.70 and x[5]]
print('over medio visitante 60-70',np.mean([1-x[5] for x in S]),len(S))
print('--- R19')
S=[]
import collections
raw=[]
for f in glob.glob('/tmp/s32/fd/*.csv'):
    l=f.split('/')[-1][:-8]; y=int(f[-8:-6])
    for r in csv.DictReader(open(f,encoding='utf-8-sig',errors='ignore')):
        if not r.get('FTR'):continue
        for k in (('AvgCH','AvgCD','AvgCA'),('B365CH','B365CD','B365CA'),('AvgH','AvgD','AvgA'),('BbAvH','BbAvD','BbAvA')):
            try:c=[float(r[x]) for x in k];break
            except:c=None
        if not c:continue
        d=r['Date'].split('/');d=dt.date(int(d[2])+(2000 if len(d[2])==2 else 0),int(d[1]),int(d[0]))
        raw.append((l,y,d,r['HomeTeam'],r['AwayTeam'],shin(c),'HDA'.index(r['FTR'])))
raw.sort(key=lambda x:x[2]);last={};obs=[]
for l,y,d,h,a,p,o in raw:
    for t,i in((h,0),(a,2)):
        if last.get((l,y,t)): obs.append((l,y,p[i],p[1],o==i,o==1))
    for t,i in((h,0),(a,2)): last[(l,y,t)]= p[i]<.30 and o==i
for l in('E0','SC0'):
    for h in(0,1):
        s=[x for x in obs if x[0]==l and half(x)==h]; A=np.array([[*x[2:]] for x in s],float)
        print(l,h,len(s),'gana dado/real',A[:,0].mean().round(3),A[:,2].mean().round(3),'X',A[:,1].mean().round(3),A[:,3].mean().round(3),'±',round(.48/len(s)**.5,3))
print('actuales con R19:',[k[2] for k,v in last.items() if v and k[1]==26])
