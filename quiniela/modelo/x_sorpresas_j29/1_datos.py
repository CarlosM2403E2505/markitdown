import csv,glob,math,json,sys
import numpy as np
from collections import defaultdict
from scipy.optimize import minimize
from datetime import datetime
rows=[]
for f in sorted(glob.glob('/tmp/fd/*.csv')):
    for r in csv.DictReader(open(f,encoding='utf-8-sig',errors='ignore')):
        if not r.get('FTR') or not r.get('HomeTeam'): continue
        d=r['Date']; 
        try: dt=datetime.strptime(d,'%d/%m/%Y' if len(d.split('/')[2])==4 else '%d/%m/%y')
        except: continue
        p=None
        for k in ('AvgC','Avg','B365C','B365','BbAv','PS'):
            try:
                o=[float(r[k+'H']),float(r[k+'D']),float(r[k+'A'])]; q=[1/x for x in o]; s=sum(q); p=[x/s for x in q]; break
            except: pass
        def fl(k):
            try: return float(r[k])
            except: return None
        rows.append(dict(dt=dt,div=r['Div'],l=r['HomeTeam'],v=r['AwayTeam'],gl=int(r['FTHG']),gv=int(r['FTAG']),r='HDA'.index(r['FTR']),p=p,hst=fl('HST'),ast=fl('AST'),seas=f[-8:-4]))
rows.sort(key=lambda x:x['dt'])
# season-state per team
st=defaultdict(lambda: dict(n=0,gf=0,ga=0,d=0,sf=0,sa=0,ns=0,last=None,lastdt=None,ups=[]))
lg=defaultdict(lambda: dict(n=0,g=0,d=0))
pair=defaultdict(list)
out=[]
for m in rows:
    key=(m['seas'],m['div'])
    A=st[(key,m['l'])];B=st[(key,m['v'])];L=lg[key]
    f=None
    if A['n']>=5 and B['n']>=5 and L['n']>=40:
        gavg=L['g']/L['n']/2; davg=L['d']/L['n']
        f=dict(
          last_l=A['last'],last_v=B['last'],up_l=int(any(A['ups'][-2:])),up_v=int(any(B['ups'][-2:])),up1_l=int(any(A['ups'][-1:])),up1_v=int(any(B['ups'][-1:])),
          gf_l=A['gf']/A['n']-gavg, ga_l=A['ga']/A['n']-gavg, gf_v=B['gf']/B['n']-gavg, ga_v=B['ga']/B['n']-gavg,
          dr_l=A['d']/A['n']-davg, dr_v=B['d']/B['n']-davg,
          sf_l=(A['sf']/A['ns']) if A['ns']>=5 else None, sa_l=(A['sa']/A['ns']) if A['ns']>=5 else None,
          sf_v=(B['sf']/B['ns']) if B['ns']>=5 else None, sa_v=(B['sa']/B['ns']) if B['ns']>=5 else None)
        # h2h residual vs odds, last <=6 meetings within 6 years
        hh=[h for h in pair[frozenset((m['l'],m['v']))] if (m['dt']-h['dt']).days<6*365][-6:]
        if len(hh)>=2:
            res=0
            for h in hh:
                pts=[3,1,0][h['r']] if h['l']==m['l'] else [0,1,3][h['r']]
                pp=h['p'] if h['l']==m['l'] else h['p'][::-1]
                res+=pts-(3*pp[0]+pp[1])
            f['h2h_res']=res/len(hh); f['h2h_n']=len(hh)
            f['h2h_x']=sum(h['r']==1 for h in hh)/len(hh)
        else: f['h2h_res']=0.0; f['h2h_n']=0; f['h2h_x']=None
    if m['p'] and f: out.append((m,f))
    # update
    for T,gf,ga,res,sf,sa,pw in ((A,m['gl'],m['gv'],[1,0,-1][m['r']],m['hst'],m['ast'],m['p'][0] if m['p'] else None),(B,m['gv'],m['gl'],[-1,0,1][m['r']],m['ast'],m['hst'],m['p'][2] if m['p'] else None)):
        T['ups'].append(res==1 and pw is not None and pw<0.30)
        T['n']+=1;T['gf']+=gf;T['ga']+=ga;T['d']+=(m['r']==1);T['last']=res
        if sf is not None and sa is not None: T['sf']+=sf;T['sa']+=sa;T['ns']+=1
    L['n']+=1;L['g']+=m['gl']+m['gv'];L['d']+=(m['r']==1)
    if m['p']: pair[frozenset((m['l'],m['v']))].append(m)
print(len(rows),len(out),file=sys.stderr)
import pickle;pickle.dump(out,open('/tmp/s/out.pkl','wb'))
