import csv,glob,json,math,numpy as np
def fl(r,k):
    try: v=float(r[k]); return v if v>1 else None
    except: return None
M=[]
for fn in sorted(glob.glob('/tmp/fd/*.csv')):
    lg=fn.split('/')[-1].split('_')[0]
    for r in csv.DictReader(open(fn,encoding='latin-1')):
        try: hg,ag=int(r['FTHG']),int(r['FTAG'])
        except: continue
        c=None
        for ks in (("PSCH","PSCD","PSCA"),("AvgCH","AvgCD","AvgCA")):
            o=[fl(r,k) for k in ks]
            if None not in o: c=o;break
        if c is None: continue
        d=r['Date'].split('/'); d=f"{'20'+d[2] if len(d[2])==2 else d[2]}-{d[1]}-{d[0]}"
        q=[1/v for v in c]; s=sum(q)
        M.append((d,lg,[v/s for v in q],0 if hg>ag else 1 if hg==ag else 2))
M.sort(key=lambda x:x[0]); n=len(M)
out={"partidos":n}
bins=[(0,.4),(.4,.5),(.5,.6),(.6,.7),(.7,.8),(.8,1)]
for nm,sl in (("1.ª mitad",slice(0,n//2)),("2.ª mitad",slice(n//2,n))):
    rows=[]
    for lo,hi in bins:
        sel=[m for m in M[sl] if lo<=max(m[2])<hi]
        f=[int(np.argmax(m[2])) for m in sel]
        pf=np.mean([max(m[2]) for m in sel]); rf=np.mean([m[3]==k for m,k in zip(sel,f)])
        px=np.mean([m[2][1] for m in sel]); rx=np.mean([m[3]==1 for m in sel])
        rows.append({"favorito":f"{int(lo*100)}-{int(hi*100)} %","n":len(sel),"fav_casas_%":round(100*pf,1),"fav_real_%":round(100*rf,1),"X_casas_%":round(100*px,1),"X_real_%":round(100*rx,1)})
    out[nm]=rows
# R12b: X*0.82 when fav 65-75 (Spanish leagues) log-loss vs plain
for nm,sl in (("1.ª mitad",slice(0,n//2)),("2.ª mitad",slice(n//2,n))):
    a=b=0;k=0
    for m in M[sl]:
        if m[1] not in('SP1','SP2'): continue
        p=list(m[2]); a+=-math.log(p[m[3]])
        if .65<=max(p)<=.75:
            p[1]*=.82; s=sum(p); p=[v/s for v in p]
        b+=-math.log(p[m[3]]); k+=1
    out[nm+" R12b España"]={"n":k,"logloss_casas":round(a/k,5),"logloss_con_R12b":round(b/k,5)}
json.dump(out,open('/tmp/aut/calib.json','w'),ensure_ascii=False,indent=1)
for k,v in out.items(): print(k,v if not isinstance(v,list) else '\n'.join(map(str,v)))
