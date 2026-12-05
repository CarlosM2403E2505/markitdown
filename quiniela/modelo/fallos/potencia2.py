import csv,glob,math,random
def shin(o):
    pi=[1/x for x in o]; S=sum(pi); z=0
    for _ in range(50):
        p=[(math.sqrt(z*z+4*(1-z)*q*q/S)-z)/(2*(1-z)) for q in pi]; z+=(sum(p)-1)*0.5
    s=sum(p); return [x/s for x in p]
R={}
for f in glob.glob('/home/user/markitdown/quiniela/datos/cuotas_movimiento/SP*.csv'):
    t=f[-8:-4]
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):
        try: o=[float(r[k]) for k in ('PSCH','PSCD','PSCA')]
        except:
            try: o=[float(r[k]) for k in ('AvgCH','AvgCD','AvgCA')]
            except: continue
        R.setdefault(t,[]).append((shin(o),'HDA'.index(r['FTR'])))
def L(rows,k,xf=1):
    out=[]
    for P,y in rows:
        Q=[p**k for p in P]
        if 0.65<=max(P)<0.75: Q[1]*=xf
        out.append(-math.log(Q[y]/sum(Q)))
    return out
for t in sorted(R):
    a=L(R[t],1,0.82); b=L(R[t],1.14,0.82); d=[x-y for x,y in zip(a,b)]
    m=sum(d)/len(d); se=(sum((x-m)**2 for x in d)/len(d))**.5/len(d)**.5
    print(t,len(d),f'mejora potencia sobre R12b {m:+.4f} ± {se:.4f}')
