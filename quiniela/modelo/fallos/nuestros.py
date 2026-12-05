import json,sys,difflib,unicodedata,re
sys.path.insert(0,'/tmp/w'); from espn_load import eventos
def norm(s): return re.sub('[^a-z]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
EV=[(lg,e) for lg,e in eventos() if e['date']>='2026-11-19']
IDX={'1':0,'X':1,'2':2}
out=[]
for j in ['j23','j24','j25','j26']:
    d=json.load(open(f'jornadas/{j}/{j}.json'))
    for p in d['partidos']:
        r=p.get('resultado')
        if r not in IDX: continue
        P=p.get('mercado') or p['p']; s=sum(P); P=[x/s for x in P]
        f='1X2'[P.index(max(P))]
        if f==r: continue
        if j=='j26' and p['n'] not in (13,14,15) and 'Copa' in p.get('competicion',''): continue
        loc,vis=[t.strip() for t in re.split(r'[–-]',p['partido'],1)]
        best=None;bs=0
        for lg,e in EV:
            c=e['competitions'][0]; t={x['homeAway']:x['team']['displayName'] for x in c['competitors']}
            sc=difflib.SequenceMatcher(None,norm(loc),norm(t['home'])).ratio()+difflib.SequenceMatcher(None,norm(vis),norm(t['away'])).ratio()
            if sc>bs: bs,best=sc,(lg,e)
        info=None
        if best and bs>1.0:
            lg,e=best;c=e['competitions'][0];hid=[x for x in c['competitors'] if x['homeAway']=='home'][0]['team']['id']
            ev=[]
            for x in c.get('details',[]):
                side='L' if x['team']['id']==hid else 'V'
                if x.get('scoringPlay'): ev.append(f"{x['clock']['displayValue']} gol {side}{' (pen)' if x.get('penaltyKick') else ''}{' (pp)' if x.get('ownGoal') else ''}")
                if x.get('redCard'): ev.append(f"{x['clock']['displayValue']} roja {side}")
            info=' · '.join(ev) or 'sin goles'
        out.append(dict(j=j,n=p['n'],partido=p['partido'],P=[round(100*x) for x in P],fav=f,res=r,marcador=p.get('marcador'),minuto=info))
for o in out: print(o)
json.dump(out,open('/tmp/w/nuestros.json','w'),ensure_ascii=False,indent=1)
