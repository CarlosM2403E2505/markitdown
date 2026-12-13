import pickle,numpy as np,json
out=pickle.load(open('/tmp/s/out.pkl','rb'))
def half(m): return 0 if m['dt'].year*100+m['dt'].month<201607 else 1
T={}
def add(name,h,pf,pd,rf,rd):
    d=T.setdefault(name,[[0,0,0,0,0],[0,0,0,0,0]])[h]
    d[0]+=1;d[1]+=pf;d[2]+=pd;d[3]+=rf;d[4]+=rd
for m,f in out:
    p=m['p'];h=half(m)
    fi=0 if p[0]>=p[2] else 2; ui=2-fi
    lf=f['last_l'] if fi==0 else f['last_v']; lu=f['last_v'] if fi==0 else f['last_l']
    pf=p[fi];pd=p[1];rf=m['r']==fi;rd=m['r']==1
    add({1:'favorito ganó la jornada anterior',0:'favorito empató la anterior',-1:'favorito perdió la anterior'}[lf],h,pf,pd,rf,rd)
    add({1:'rival (no favorito) ganó la anterior',0:'rival empató la anterior',-1:'rival perdió la anterior'}[lu],h,pf,pd,rf,rd)
    gav=f['ga_v'] if fi==0 else f['ga_l']; gff=f['gf_l'] if fi==0 else f['gf_v']
    if gav<=-0.3: add('rival encaja ≥0,3 goles/partido menos que la media',h,pf,pd,rf,rd)
    if gff<=-0.2: add('favorito marca ≥0,2 goles/partido menos que la media',h,pf,pd,rf,rd)
    if gav<=-0.3 and gff<=-0.2: add('rival muy sólido y favorito poco goleador',h,pf,pd,rf,rd)
    if f['dr_l']>=0.12 and f['dr_v']>=0.12: add('los dos empatan ≥12 pts más que la media',h,pf,pd,rf,rd)
    if f['h2h_n']>=3 and f['h2h_res']*(1 if fi==0 else -1)<=-0.6: add('bestia negra: el favorito sacó ≥0,6 pts/partido menos de lo que daban las cuotas en los últimos duelos',h,pf,pd,rf,rd)
    if f['h2h_n']>=3 and f['h2h_x'] is not None and f['h2h_x']>=0.5: add('≥50 % de X en los últimos duelos',h,pf,pd,rf,rd)
    if lu==1 and pf>=0.5: add('rival ganó la anterior y el favorito ≥50 %',h,pf,pd,rf,rd)
res={}
for k,v in T.items():
    res[k]=[]
    for h,(n,pf,pd,rf,rd) in enumerate(v):
        if n==0: continue
        res[k].append(dict(mitad=['2005-16','2016-27'][h],n=n,gana_fav_cuota=round(100*pf/n,1),gana_fav_real=round(100*rf/n,1),x_cuota=round(100*pd/n,1),x_real=round(100*rd/n,1),ee_pts=round(100*np.sqrt(0.25/n),1)))
    print(k);[print('  ',r) for r in res[k]]
json.dump(res,open('/tmp/s/B.json','w'),ensure_ascii=False,indent=1)
print('BASE')
for cond,name in ((lambda pf:True,'todos'),(lambda pf:pf>=0.5,'fav>=50')):
  for h in (0,1):
    s=[(m['p'][0 if m['p'][0]>=m['p'][2] else 2],m['p'][1],m['r']==(0 if m['p'][0]>=m['p'][2] else 2),m['r']==1) for m,f in out if half(m)==h and cond(m['p'][0 if m['p'][0]>=m['p'][2] else 2])]
    a=np.array(s,float);print(name,h,len(a),a.mean(0).round(3))
