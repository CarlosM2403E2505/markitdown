import pickle,numpy as np,json
out=pickle.load(open('/tmp/s/out.pkl','rb'))
def half(m): return 0 if m['dt'].year*100+m['dt'].month<201607 else 1
R={}
for key,lab in (('up1','sorpresa (ganó con <30 %) en el partido anterior'),('up','sorpresa en alguno de los 2 anteriores')):
  for h in (0,1):
    a=[]
    for m,f in out:
      if half(m)!=h: continue
      for side,idx in (('l',0),('v',2)):
        if f[key+'_'+side]:
          p=m['p'];a.append((p[idx],p[1],m['r']==idx,m['r']==1,m['r']==2-idx))
    a=np.array(a,float);n=len(a)
    R.setdefault(lab,[]).append(dict(mitad=['2005-16','2016-27'][h],n=n,gana_cuota=round(100*a[:,0].mean(),1),gana_real=round(100*a[:,2].mean(),1),x_cuota=round(100*a[:,1].mean(),1),x_real=round(100*a[:,3].mean(),1),pierde_cuota=round(100*(1-a[:,0]-a[:,1]).mean(),1),pierde_real=round(100*a[:,4].mean(),1),ee_pts=round(100*np.sqrt(.25/n),1)))
for k,v in R.items():
  print(k);[print('  ',x) for x in v]
json.dump(R,open('/tmp/s/U.json','w'),ensure_ascii=False,indent=1)
