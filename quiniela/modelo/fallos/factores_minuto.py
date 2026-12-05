import json,math,collections
J=json.load(open('/tmp/w/unidos2.json')); J.sort(key=lambda x:x['fecha'])
H=collections.defaultdict(list)  # historial por equipo
def feats(team):
    h=H[team][-10:]
    if len(h)<5: return None
    n=len(h)
    return dict(
      ventaja_perdida=sum(r['lead_lost'] for r in h)/n,
      goles_tardios_contra=sum(r['late_ga'] for r in h)/n,
      goles_tardios_favor=sum(r['late_gf'] for r in h)/n,
      rojas=sum(r['rojas'] for r in h)/n,
      remontadas=sum(r['comeback'] for r in h)/n,
      empates_tardios=sum(r['late_draw'] for r in h)/n)
rows=[]
for x in J:
    fH,fA=feats(x['fd_home']),feats(x['fd_away'])
    if fH and fA and x['favside']:
        fav,dog=(fH,fA) if x['favside']=='H' else (fA,fH)
        rows.append(dict(t=x['temp'],pfav=x['pfav'],px=x['P'][1],favwin=int(x['fav']==x['res']),draw=int(x['res']=='X'),
            **{'fav_'+k:v for k,v in fav.items()},**{'riv_'+k:v for k,v in dog.items()}))
    # actualizar historial
    for side,team in (('H',x['fd_home']),('A',x['fd_away'])):
        opp='A' if side=='H' else 'H'
        g=x['goles']; mine=lambda m:sum(1 for mm,s,*_ in g if s==side and mm<=m); his=lambda m:sum(1 for mm,s,*_ in g if s==opp and mm<=m)
        fin=(x['hg'],x['ag']) if side=='H' else (x['ag'],x['hg'])
        led=any(mine(m)>his(m) for m,_s,*_ in g)
        trailed=any(mine(m)<his(m) for m,_s,*_ in g)
        H[team].append(dict(lead_lost=int(led and fin[0]<=fin[1]),comeback=int(trailed and fin[0]>=fin[1]),
          late_ga=sum(1 for mm,s,*_ in g if s==opp and mm>75),late_gf=sum(1 for mm,s,*_ in g if s==side and mm>75),
          rojas=sum(1 for m,s in x['rojas'] if s==side),late_draw=int(fin[0]==fin[1] and x['s75']!='X')))
print('filas',len(rows), collections.Counter(r['t'] for r in rows))
def logit(p): return math.log(p/(1-p))
def fit(X,y,it=50,l2=1e-3):
    k=len(X[0]); w=[0.0]*k
    for _ in range(it):
        g=[0]*k; Hm=[[0]*k for _ in range(k)]
        for xi,yi in zip(X,y):
            z=sum(a*b for a,b in zip(w,xi)); p=1/(1+math.exp(-z))
            for i in range(k):
                g[i]+=(p-yi)*xi[i]
                for j in range(k): Hm[i][j]+=p*(1-p)*xi[i]*xi[j]
        for i in range(k): g[i]+=l2*w[i]; Hm[i][i]+=l2
        # resolver Hm d = g
        import copy; A=copy.deepcopy(Hm); b=g[:]
        for i in range(k):
            piv=A[i][i]
            for j in range(i+1,k):
                f=A[j][i]/piv
                for c in range(i,k): A[j][c]-=f*A[i][c]
                b[j]-=f*b[i]
        d=[0]*k
        for i in reversed(range(k)): d[i]=(b[i]-sum(A[i][c]*d[c] for c in range(i+1,k)))/A[i][i]
        w=[a-bb for a,bb in zip(w,d)]
    return w
def ll(w,X,y):
    s=0
    for xi,yi in zip(X,y):
        p=1/(1+math.exp(-sum(a*b for a,b in zip(w,xi)))); s-= math.log(p if yi else 1-p)
    return s/len(y)
tr=[r for r in rows if r['t'] in ('2324','2425')]; te=[r for r in rows if r['t']=='2526']
feats_list=[k for k in rows[0] if k.startswith(('fav_','riv_'))]
res={}
for target,pk in (('favwin','pfav'),('draw','px')):
    mu={f:sum(r[f] for r in tr)/len(tr) for f in feats_list}; sd={f:(sum((r[f]-mu[f])**2 for r in tr)/len(tr))**.5 or 1 for f in feats_list}
    Xb=lambda R:[[1,logit(r[pk])] for r in R]
    y=lambda R:[r[target] for r in R]
    wb=fit(Xb(tr),y(tr)); base_te=ll(wb,Xb(te),y(te)); mk_te=sum(-math.log(r[pk] if r[target] else 1-r[pk]) for r in te)/len(te)
    print(f'\n{target}: test n={len(te)} mercado {mk_te:.4f} · mercado recalibrado {base_te:.4f}')
    for f in feats_list:
        Xf=lambda R:[[1,logit(r[pk]),(r[f]-mu[f])/sd[f]] for r in R]
        w=fit(Xf(tr),y(tr)); d=ll(w,Xf(te),y(te))-base_te
        res[(target,f)]=(w[2],d)
        print(f'  {f:28s} coef {w[2]:+.3f}  Δtest {d:+.4f}')
json.dump({f'{a}|{b}':v for (a,b),v in res.items()},open('/tmp/w/factores_minuto.json','w'))
