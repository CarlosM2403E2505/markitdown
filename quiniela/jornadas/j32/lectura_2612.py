#!/usr/bin/env python3
"""J32: cuotas (OddsPortal), % LAE (quiniela15) y bajas de los 30 equipos (SportsGambler + Transfermarkt) leídas el 26/12/2026 ~09:01 UTC.
premierinjuries.com pide verificación anti-robots ese día: no se usa. Uso: python3 jornadas/j32/lectura_2612.py DIR_HTML"""
import sys, json, re, html, unicodedata, collections
sys.path.insert(0,'herramientas'); import oddsportal_1x2 as op
D=sys.argv[1]; J='jornadas/j32'; LE="2026-12-26 09:01 UTC"
src=open(f'{J}/lectura_2212.py').read(); F=eval(re.search(r'^F=(\[.*?\)\])',src,re.S|re.M).group(1))
rd=lambda f: re.sub(r'<(script|style|svg).*?</\1>','',open(f'{D}/{f}',encoding='utf-8',errors='ignore').read(),flags=re.S)
ev={}
for f in ('premier-league','premiership'):
    for n,c in op._eventos(open(f'{D}/op_{f}.html',encoding='utf-8').read()).values(): ev.setdefault(n,c)
cu={str(n):ev[o] for n,_,o in F}; assert len(cu)==15
json.dump({"fuente":"oddsportal.com listados Premier League y Premiership (cada casa por separado, clase B; curl)","leido_el":LE,"casas":cu,
 "pleno_mas_menos_25":{"mas":1.55,"menos":2.34,"fuente":"football-data.co.uk fixtures.csv, media de casas (B), bajado 26/12 09:03 UTC; OddsPortal (19 casas) da la misma probabilidad de más: 60 %"}},open(f'{J}/cuotas_2612_0901.json','w'),ensure_ascii=False,indent=1)
q=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',rd('q15.html'))))
lae=[[int(v) for v in x] for x in re.findall(r'LAE: (\d+)% \| (\d+)% \| (\d+)%',q)]; assert len(lae)==14
j=json.load(open(f'{J}/j32.json'))
for p,l in zip(j['partidos'],lae): p['publico']=l
json.dump(j,open(f'{J}/j32.json','w'),ensure_ascii=False,indent=1)
part={e:l for _,l,_ in F for e in l.split(' – ')}; assert len(part)==30
AL={"Man City":"Manchester City","Man Utd":"Manchester United","Man United":"Manchester United","Nott’m Forest":"Nottingham Forest","Nottm Forest":"Nottingham Forest","Nott'm Forest":"Nottingham Forest"}
def norm(e):
    e=re.sub(r'^AFC | FC$| AFC$','',e.strip()).replace('St. ','St ')
    e={"Dundee":"Dundee FC","Brighton & Hove Albion":"Brighton","Brighton and Hove Albion":"Brighton"}.get(e,AL.get(e,e))
    if e in part: return e
    e2=re.sub(r' (City|Town|United|Hotspur)$','',e); return e2 if e2 in part else None
sa=lambda s: unicodedata.normalize('NFKD',s.replace('ø','o').replace('ł','l').replace('ß','ss')).encode('ascii','ignore').decode().lower()
filas=[]; hay=collections.defaultdict(set); vistos=set()
def add(eq,jug,tipo,estado,fuente,pos="Sin comprobar"):
    s=re.sub(r'[^a-z0-9]+','-',sa(f"j32-{eq}-{jug}")).strip('-')
    filas.append(dict(id=s,jornada=32,partido=part[eq],equipo=eq,jugador=jug,posicion=pos,tipo=tipo,clase="B",estado=estado,fuente=fuente,fecha="2026-12-26",consultado="2026-12-26"))
fe=lambda r: f'; vuelta prevista {r[8:]}/{r[5:7]}/{r[:4]}' if len(r)>4 else '; sin fecha de vuelta'
POS={'G':'Portero','D':'Defensa','M':'Centrocampista','F':'Delantero'}
ES={"Calf":"gemelo","Knee":"rodilla","Ankle":"tobillo","Hamstring":"isquiotibiales","Muscle":"muscular","Groin":"ingle","Hip":"cadera","Lower leg":"pierna","Knock":"golpe","Thigh":"muslo","Back":"espalda","Low back":"espalda","Foot":"pie","Heel":"talón","Shoulder":"hombro","Achilles":"tendón de Aquiles","Shin":"tibia","Head":"cabeza","Wrist":"muñeca","Hand":"mano","Other":"sin especificar"}
for f,u in (('sg_pl.html','https://www.sportsgambler.com/injuries/football/england-premier-league/'),('x_c92023','https://www.sportsgambler.com/injuries/football/scotland-premiership/')):
    t=re.sub(r'[\s|]*\|[\s|]*','|',html.unescape(re.sub(r'<[^>]+>','|',rd(f))))
    tr=re.split(r'\|([^|]+)\|Type\|Name\|Position\|Matches\|Goals\|Assists\|Info\|Expected Return\|',t)
    for e,b in zip(tr[1::2],tr[2::2]):
        eq=norm(e)
        if not eq: print('fuera',e); continue
        vistos.add(eq)
        for m in re.finditer(r'([^|]+)\|([GDMF])\|([\d-]+)\|([\d-]+)\|([\d-]+)\|([^|]+)\|([\d-]+)\|Position:',b):
            n,p,_,_,_,i,r=m.groups()
            if sa(n) in hay[eq]: continue
            hay[eq].add(sa(n)); l=i.lower()
            if 'yellow' in l and 'red' not in l: ti='Sanción (tarjetas amarillas)'
            elif 'red' in l or 'card' in l or 'suspen' in l: ti='Sanción (roja)'
            elif 'ill' in l: ti='Enfermedad'
            else: ti=f'Lesión ({ES.get(i, "ligamento cruzado" if "ruciate" in i else i)})'
            add(eq,n,ti,'Baja'+fe(r),u,POS[p])
MO=[("ruciate","ligamento cruzado"),("chilles","tendón de Aquiles"),("amstring","isquiotibiales"),("thigh","muslo"),("Thigh","muslo"),("nee","rodilla"),("eniscus","menisco"),("alf","gemelo"),("nkle","tobillo"),("roin","ingle"),("ip ","cadera"),("ack","espalda"),("eel","talón"),("hin","tibia"),("nner lig","ligamento"),("uscle","muscular"),("nock","golpe"),("eg ","pierna")]
for f,u in (('tm_pl.html','https://www.transfermarkt.com/premier-league/verletztespieler/wettbewerb/GB1'),('tm.html','https://www.transfermarkt.com/scottish-premiership/verletztespieler/wettbewerb/SC1')):
    for tr in re.findall(r'<tr class="(?:odd|even)">(.*?)</tr>\s*(?=<tr class|</tbody>)',rd(f),flags=re.S):
        club=[html.unescape(s) for s in re.findall(r'(?:title|alt)="([^"]+)"',tr)][3]; eq=norm(club)
        if not eq: print('fuera',club); continue
        y=[v.strip() for v in re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','|',tr))).split('|') if v.strip()]
        n=y[0]; vistos.add(eq); ap=sa(n).split()[-1]
        if any(h.split()[-1]==ap for h in hay[eq]): continue
        hay[eq].add(sa(n)); r=y[3] if re.match(r'\d\d/\d\d/\d{4}',y[3]) else ''
        add(eq,n,f"Lesión ({next((v for k,v in MO if k in y[2]+' '),'sin especificar')})",'Baja'+(f'; vuelta prevista {r}' if r else '; sin fecha de vuelta'),u,y[1])
for e in part:
    if not any(f['equipo']==e for f in filas):
        add(e,"ninguna baja" if e in vistos else "sin dato","La fuente no lista ningún lesionado ni sancionado" if e in vistos else "Sin fuente leída","Sin bajas comunicadas" if e in vistos else "sin dato",'https://www.sportsgambler.com/injuries/football/')
filas.sort(key=lambda f:[p for _,p,_ in F].index(f['partido']))
assert {f['equipo'] for f in filas}==set(part) and len({f['id'] for f in filas})==len(filas)
json.dump({"jornada":32,"leido":LE,"equipos":30,"nota":"SportsGambler + Transfermarkt. premierinjuries.com no accesible el 26/12.","filas":filas},open(f'{J}/bajas_equipos.json','w'),ensure_ascii=False,indent=1)
print(len(filas),dict(collections.Counter(f['equipo'] for f in filas)),{f['tipo'] for f in filas})
