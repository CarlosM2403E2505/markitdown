import json,math,collections,datetime as dt
J=json.load(open('/tmp/w/unidos.json'))
J.sort(key=lambda x:x['fecha'])
n=len(J)
pct=lambda a,b: f'{100*a/b:.1f} %'
# A. base: cambios de signo
for m in (45,60,75,85):
    c=sum(1 for x in J if x[f's{m}']!=x['res']); print(f'signo al {m}\' distinto del final: {pct(c,n)}')
# favorito del mercado
fails=[];late=0;roja_fav=0;pen=0;roja_any=0
for x in J:
    P=x['P']; f=max(range(3),key=lambda i:P[i]); fs='1X2'[f]; x['fav']=fs; x['pfav']=P[f]
    favside='H' if fs=='1' else ('A' if fs=='2' else None)
    x['favside']=favside
    if fs!=x['res'] and favside:
        fails.append(x)
fav_n=sum(1 for x in J if x['favside']); print('favorito ganó', pct(sum(1 for x in J if x['favside'] and x['fav']==x['res']),fav_n),'esperado',pct(sum(x['pfav'] for x in J if x['favside']),fav_n))
def clasif(x):
    fs=x['favside']; ds='A' if fs=='H' else 'H'
    t=[]
    if x['s75']==x['fav'] : t.append('ganaba al 75 y lo perdió')
    elif x['s75']!=x['res']: t.append('se decidió tras el 75')
    if any(s==fs and m<=80 for m,s in x['rojas']): t.append('roja al favorito')
    if any(s==ds and m<=80 for m,s in x['rojas']): t.append('roja al rival')
    if any(p and s==ds for m,s,p,o in x['goles']): t.append('penalti a favor del rival')
    if not x['goles']: t.append('0-0')
    return t
C=collections.Counter(); 
for x in fails:
    tt=clasif(x); x['tags']=tt
    for t in tt: C[t]+=1
    if not any(t in ('se decidió tras el 75','ganaba al 75 y lo perdió') for t in tt): C['ya perdido/igualado al 75']+=1
print('fallos del favorito',len(fails),'de',fav_n)
for k,v in C.most_common(): print(' ',k,v,pct(v,len(fails)))
# B. rojas: frecuencia y efecto (todas antes del 80)
r=[x for x in J if any(m<=80 for m,s in x['rojas'])]; print('partidos con roja antes del 80:',pct(len(r),n))
rf=[x for x in J if x['favside'] and any(s==x['favside'] and m<=80 for m,s in x['rojas'])]
print(' roja al favorito: fav gana', pct(sum(1 for x in rf if x['fav']==x['res']),len(rf)),'esperado',pct(sum(x['pfav'] for x in rf),len(rf)),'n',len(rf))
# C. ¿los fallos tardíos dependen del tramo de favorito?
for lo,hi in ((0.4,0.5),(0.5,0.6),(0.6,0.7),(0.7,1)):
    s=[x for x in J if x['favside'] and lo<=x['pfav']<hi]
    late=[x for x in s if x['fav']!=x['res'] and x['s75']==x['fav']]
    print(f' fav {int(lo*100)}-{int(hi*100)}: n={len(s)} gana {pct(sum(1 for x in s if x["fav"]==x["res"]),len(s))} (esp {pct(sum(x["pfav"] for x in s),len(s))}); ganaba al 75 y no ganó {pct(len(late),len(s))}')
json.dump(J,open('/tmp/w/unidos2.json','w'))
