exec(open('gem.py').read().split('# per match features')[0])
for team in ('Santander','Betis'):
    key=[k for k in seq if k[0]=='2627' and k[2]==team][0];n=len(seq[key])
    nn=max(x for (k,x) in prof if k==key)
    v=prof[(key,nn)];cand=[(k,w) for s,k,w in byn[(key[1],nn)] if order[s]<order[key[0]]]
    W=np.array([w for _,w in cand]);use=~np.isnan(v)&~np.isnan(W).any(0);mu=W[:,use].mean(0);sd=W[:,use].std(0)
    d=(((W[:,use]-v[use])/sd)**2).sum(1);idx=np.argsort(d)[:3]
    print(team,nn,'perfil',np.round(v,2),[(cand[j][0][0],cand[j][0][2],round(float(fut.get((cand[j][0],nn),np.nan)),2)) for j in idx])
