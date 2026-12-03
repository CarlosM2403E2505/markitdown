"""EV en € de un conjunto de columnas con el % LAE (premio de cada categoría repartido con el público; normas LAE de analisis/lae-a-fondo.md). Estudio: analisis/j27-rentabilidad.md (3/12/2026)."""
import itertools, numpy as np
S="1X2"
FON={14:0.16,13:0.075,12:0.075,11:0.075,10:0.09}; MIN={13:1,12:1,11:1,10:1.5}; FON15=0.075
def ev(cols,P,pub,R=2.0e6,bote=1.9e6,p_pleno=0.155,pub_pleno=0.11,corr14=2.5,dmax=4):
    P=np.array(P);Q=np.array(pub);N=R/0.75
    tot={k:0.0 for k in (15,14,13,12,11,10)}
    for c in cols:
        ci=np.array([S.index(s) for s in c])
        for d in range(0,dmax+1):
            for pos in itertools.combinations(range(14),d):
                for alt in itertools.product(*[[s for s in range(3) if s!=ci[i]] for i in pos]):
                    y=ci.copy(); y[list(pos)]=alt
                    pt=np.prod(P[np.arange(14),y])
                    q=Q[np.arange(14),y]
                    # Poisson-binomial: dist de aciertos del público
                    dist=np.zeros(15);dist[0]=1
                    for qi in q: dist[1:]=dist[1:]*(1-qi)+dist[:-1]*qi; dist[0]*=(1-qi)
                    k=14-d
                    n=N*dist[k]*(corr14 if k==14 else 1)
                    pr=FON[k]*R/(n+1)
                    if k<14 and pr<MIN[k]: pr=0
                    tot[k]+=pt*pr
                    if k==14:
                        n15=n*pub_pleno
                        tot[15]+=pt*p_pleno*(FON15*R+bote)/(n15+1)
    return tot
