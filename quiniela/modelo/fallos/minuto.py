import csv,glob,datetime as dt,difflib,math,json,sys,collections,unicodedata,re
sys.path.insert(0,'/tmp/w'); from espn_load import eventos
def norm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    for w in ['cf ','fc ','ud ','cd ','sd ','rcd ','rc ','ad ','real ','club ',' cf',' fc',' ud',' sad','deportivo ','de ']: s=s.replace(w,' ')
    return re.sub('[^a-z]','',s)
# --- ESPN partidos con minuto a minuto
E=[]
for lg,e in eventos():
    c=e['competitions'][0]; t={x['homeAway']:x for x in c['competitors']}
    h,a=t['home'],t['away']; hid=h['team']['id']
    goles=[];rojas=[];pens=[]
    for x in c.get('details',[]):
        m=x['clock']['value']/60 if x.get('clock') else None
        if m is None: continue
        side='H' if x['team']['id']==hid else 'A'
        if x.get('scoringPlay'):
            goles.append((m,side,x.get('penaltyKick'),x.get('ownGoal')))
        if x.get('redCard'): rojas.append((m,side))
    hg,ag=int(h['score']),int(a['score'])
    if sum(1 for g in goles if g[1]=='H')!=hg or sum(1 for g in goles if g[1]=='A')!=ag: continue  # detalle incompleto
    d=dt.datetime.fromisoformat(e['date'].replace('Z','+00:00'))+dt.timedelta(hours=1)
    E.append(dict(lg=lg,fecha=d.date(),home=h['team']['displayName'],away=a['team']['displayName'],hg=hg,ag=ag,goles=sorted(goles),rojas=rojas))
# --- football-data cierre
F=[]
for f in glob.glob('/tmp/w/fd/SP*_2[345]*.csv'):
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):
        try:
            o=[float(r[k]) for k in ('PSCH','PSCD','PSCA')]
        except: 
            try: o=[float(r[k]) for k in ('AvgCH','AvgCD','AvgCA')]
            except: continue
        d=dt.datetime.strptime(r['Date'],'%d/%m/%Y').date()
        F.append(dict(lg='esp.1' if 'SP1' in f else 'esp.2',fecha=d,home=r['HomeTeam'],away=r['AwayTeam'],hg=int(r['FTHG']),ag=int(r['FTAG']),odds=o,temp=f[-8:-4]))
idx=collections.defaultdict(list)
for x in E: idx[(x['lg'],x['fecha'],x['hg'],x['ag'])].append(x)
J=[]
for f in F:
    cands=[]
    for dd in (-1,0,1):
        cands+=idx.get((f['lg'],f['fecha']+dt.timedelta(dd),f['hg'],f['ag']),[])
    best=None;bs=0
    for c in cands:
        s=difflib.SequenceMatcher(None,norm(f['home']),norm(c['home'])).ratio()+difflib.SequenceMatcher(None,norm(f['away']),norm(c['away'])).ratio()
        if s>bs: bs,best=s,c
    if best and bs>0.9:
        x=dict(best); x['odds']=f['odds']; x['temp']=f['temp']; x['fd_home']=f['home']; x['fd_away']=f['away']; J.append(x)
print('ESPN',len(E),'FD',len(F),'unidos',len(J))
def shin(o):
    pi=[1/x for x in o]; S=sum(pi)
    z=0
    for _ in range(50):
        p=[(math.sqrt(z*z+4*(1-z)*q*q/S)-z)/(2*(1-z)) for q in pi]
        z+= (sum(p)-1)*0.5
    p=[(math.sqrt(z*z+4*(1-z)*q*q/S)-z)/(2*(1-z)) for q in pi]; s=sum(p); return [x/s for x in p]
def signo(h,a): return '1' if h>a else ('X' if h==a else '2')
def marcador_en(g,minuto):
    h=sum(1 for m,s,*_ in g if s=='H' and m<=minuto); a=sum(1 for m,s,*_ in g if s=='A' and m<=minuto); return h,a
for x in J:
    x['P']=shin(x['odds']); x['res']=signo(x['hg'],x['ag'])
    for m in (45,60,75,85):
        x[f's{m}']=signo(*marcador_en(x['goles'],m))
json.dump([{k:(str(v) if k=='fecha' else v) for k,v in x.items()} for x in J],open('/tmp/w/unidos.json','w'))
