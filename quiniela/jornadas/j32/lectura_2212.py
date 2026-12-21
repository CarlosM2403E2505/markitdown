#!/usr/bin/env python3
"""J32: escribe cuotas (OddsPortal, 4 casas) y bajas equipo por equipo leídas el 21/12/2026 ~23:30 UTC. Uso: python3 jornadas/j32/lectura_2212.py DIR_HTML"""
import sys, json, re, html, os
sys.path.insert(0,'herramientas'); import oddsportal_1x2 as op
D=sys.argv[1]; J='jornadas/j32'; LE="2026-12-21 23:35 UTC"
F=[(1,"Aston Villa – Leeds","Aston Villa - Leeds"),(2,"Everton – Sunderland","Everton - Sunderland"),(3,"Fulham – Brighton","Fulham - Brighton"),
(4,"Ipswich – Brentford","Ipswich - Brentford"),(5,"Tottenham – Bournemouth","Tottenham - Bournemouth"),(6,"Hull – Liverpool","Hull - Liverpool"),
(7,"Newcastle – Manchester City","Newcastle - Manchester City"),(8,"Coventry – Chelsea","Coventry - Chelsea"),(9,"Manchester United – Nottingham Forest","Manchester Utd - Nottingham"),
(10,"Celtic – Motherwell","Celtic - Motherwell"),(11,"Dundee FC – St Mirren","Dundee FC - St. Mirren"),(12,"Falkirk – Dundee United","Falkirk - Dundee Utd"),
(13,"St Johnstone – Aberdeen","St Johnstone - Aberdeen"),(14,"Kilmarnock – Rangers","Kilmarnock - Rangers"),(15,"Crystal Palace – Arsenal","Crystal Palace - Arsenal")]
ev={}
for f in ('premier-league','premiership'):
    for n,c in op._eventos(open(f'{D}/op_{f}.html',encoding='utf-8').read()).values(): ev.setdefault(n,c)
cu={str(n):ev[o] for n,_,o in F}; assert len(cu)==15
json.dump({"fuente":"oddsportal.com listados Premier League y Premiership (cada casa por separado, clase B; curl)","leido_el":LE,"casas":cu,
 "pleno_mas_menos_25":{"mas":1.58,"menos":2.38,"fuente":"OddsPortal, media de 4 casas, 21/12 23:35 UTC (B)"}},open(f'{J}/cuotas_2112_2335.json','w'),ensure_ascii=False,indent=1)
# bajas
MOT={"Knee":"rodilla","Thigh":"muslo/isquiotibiales","Ankle/Foot":"tobillo/pie","Calf/Shin/Heel":"gemelo/tibia/talón","Groin/Hip/Pelvic":"ingle/cadera","Lower Back":"espalda","Head/Face":"cabeza/cara"}
SIN={"AFC Bournemouth":"Bournemouth","Brighton & Hove Albion":"Brighton","Coventry City":"Coventry","Hull City":"Hull","Ipswich Town":"Ipswich","Leeds United":"Leeds","Newcastle United":"Newcastle","Tottenham Hotspur":"Tottenham"}
part={e:l for _,l,_ in F for e in l.split(' – ')}; assert len(part)==30
filas=[]
def add(eq,jug,tipo,estado,fuente,pos="Sin comprobar",cl="B"):
    s=re.sub(r'[^a-z0-9]+','-',f"j32-{eq}-{jug}".lower()).strip('-')
    filas.append(dict(id=s,jornada=32,partido=part[eq],equipo=eq,jugador=jug,posicion=pos,tipo=tipo,clase=cl,estado=estado,fuente=fuente,fecha="2026-12-21",consultado="2026-12-21"))
t=re.sub(r'<(script|style|svg).*?</\1>','',open(f'{D}/x_b6949b',errors='ignore').read(),flags=re.S); eq=None; vistos=set()
for tr in re.findall(r'<tr[^>]*>(.*?)</tr>',t,flags=re.S):
    x=[html.unescape(re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',c))).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',tr,flags=re.S)]
    if len(x)==1 or (x and not x[0].startswith('Player')): eq=re.sub(r'\s+\d+$','',x[0]); eq=SIN.get(eq,eq); vistos.add(eq); continue
    if len(x)<6 or x[0]=='Player': continue
    g=lambda i,p: x[i][len(p):].strip()
    r=g(1,'Reason'); ret=g(3,'Potential Return'); st=g(5,'Status'); det=g(2,'Further Detail').replace('See Player Page','').strip()
    m='Sanción ('+('roja' if 'Red' in det else '5 amarillas')+')' if r=='Suspended' else 'Enfermedad' if r=='Illness' else 'Lesión ('+MOT.get(r.replace(' Injury',''),'sin especificar')+')'
    fecha=re.match(r'([A-Z][a-z]+ \d+):',det)
    es=('Baja' if st=='Ruled Out' else 'Duda ('+st+')')+(f'; vuelta prevista {ret}' if ret[:1].isdigit() else '; sin fecha de vuelta')
    add(eq,g(0,'Player'),m+(f' (parte del club {fecha.group(1)})' if fecha else ''),es,'https://www.premierinjuries.com/injury-table.php')
# Escocia: SportsGambler
SG={"Dundee United":"Dundee United","St Johnstone":"St Johnstone","St Mirren":"St Mirren"}
t=re.sub(r'<(script|style).*?</\1>','',open(f'{D}/x_c92023',errors='ignore').read(),flags=re.S)
t=re.sub(r'[\s|]*\|[\s|]*','|',html.unescape(re.sub(r'<[^>]+>','|',t)))
POS={'G':'Portero','D':'Defensa','M':'Centrocampista','F':'Delantero'}
ES={"Calf":"gemelo","Knee":"rodilla","Ankle":"tobillo","Hamstring":"isquiotibiales","Muscle":"muscular","Groin":"ingle","Hip":"cadera","Lower leg":"pierna","Knock":"golpe","Cruciate ligame":"ligamento cruzado","Other":"sin especificar"}
esc=["Aberdeen","Celtic","Dundee FC","Dundee United","Falkirk","Kilmarnock","Motherwell","Rangers","St Johnstone","St Mirren"]; hay={e:set() for e in esc}
for e in esc:
    b=re.search(r'\|'+re.escape(e)+r'(?: FC)?\|Type\|Name\|Position\|Matches\|Goals\|Assists\|Info\|Expected Return\|(.*?)\|[^|]* vs [^|]*\|1:',t,flags=re.S)
    assert b,e; vistos.add(e)
    for m in re.finditer(r'([^|]+)\|([GDMF])\|([\d-]+)\|([\d-]+)\|([\d-]+)\|([^|]+)\|([\d-]+)\|Position:',b.group(1)):
        n,p,_,_,_,i,r=m.groups(); hay[e].add(n.split()[-1])
        add(e,n,'Sanción (roja)' if 'card' in i else f'Lesión ({ES.get(i,i)})','Baja'+(f'; vuelta prevista {r[8:]}/{r[5:7]}/{r[:4]}' if len(r)>4 else '; sin fecha de vuelta'),'https://www.sportsgambler.com/injuries/football/scotland-premiership/',POS[p])
# Transfermarkt añade los que falten
TM=[("St Mirren","Nikolas Agrafiotis","Delantero","gemelo",""),("St Mirren","Malik Dijksteel","Extremo","isquiotibiales",""),("Rangers","Lawrence Shankland","Delantero","rotura en el muslo","05/01/2027"),("Rangers","Daisuke Yokota","Extremo","operación de ingle",""),("Motherwell","Paul McGinn","Lateral","operación de rodilla","")]
for e,n,p,i,r in TM:
    if n.split()[-1] not in hay[e]: add(e,n,f'Lesión ({i})','Baja'+(f'; vuelta prevista {r}' if r else '; sin fecha de vuelta'),'https://www.transfermarkt.com/scottish-premiership/verletztespieler/wettbewerb/SC1',p)
for e in part:
    if not any(f['equipo']==e for f in filas):
        add(e,"ninguna baja" if e in vistos else "sin dato","La fuente no lista ningún lesionado ni sancionado" if e in vistos else "Sin fuente leída","Sin bajas comunicadas" if e in vistos else "sin dato",'https://www.sportsgambler.com/injuries/football/scotland-premiership/')
filas.sort(key=lambda f:[p for _,p,_ in F].index(f['partido']))
eqs={f['equipo'] for f in filas}; assert eqs==set(part),set(part)^eqs
json.dump({"jornada":32,"leido":LE,"equipos":len(eqs),"nota":"Premier: premierinjuries.com (partes de los entrenadores). Escocia: SportsGambler + Transfermarkt. Las convocatorias salen el 26/12.","filas":filas},open(f'{J}/bajas_equipos.json','w'),ensure_ascii=False,indent=1)
import collections; print(len(filas),len({f['id'] for f in filas}),dict(collections.Counter(f['equipo'] for f in filas)))
