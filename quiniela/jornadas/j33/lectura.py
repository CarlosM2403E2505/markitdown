#!/usr/bin/env python3
"""J33: cuotas 1X2 (OddsPortal, cada casa, B), % LAE (quiniela15, B) y bajas/sanciones de los 30 equipos (futbolfantasy, B).
DIR_HTML: op_laliga.html, op_laliga2.html, q15.html, ff_{laliga,laliga2}_{lesionados,sancionados}.html (curl).
Uso (desde quiniela/): python3 jornadas/j33/lectura.py DIR_HTML "2026-12-30 14:58 UTC" cuotas_3012_1458.json"""
import sys, json, re, html, unicodedata, collections
sys.path.insert(0, 'herramientas'); import oddsportal_1x2 as op
D, LE, OUT = sys.argv[1:4]; J = 'jornadas/j33'; DIA = LE[:10]
F = [(1,"Rayo – Atlético","Rayo Vallecano - Atl. Madrid"),(2,"Levante – Valencia","Levante - Valencia"),(3,"Real Sociedad – Osasuna","Real Sociedad - Osasuna"),
(4,"Villarreal – Sevilla","Villarreal - Sevilla"),(5,"Real Madrid – Getafe","Real Madrid - Getafe"),(6,"Málaga – Elche","Malaga - Elche"),(7,"Racing – Athletic","Racing Santander - Ath Bilbao"),
(8,"Celta – Deportivo","Celta Vigo - Dep. A Coruna"),(9,"Betis – Alavés","Betis - Alaves"),(10,"Girona – Sabadell","Girona - Sabadell"),(11,"Valladolid – Burgos","Valladolid - Burgos CF"),
(12,"Granada – Almería","Granada CF - Almeria"),(13,"Las Palmas – Tenerife","Las Palmas - Tenerife"),(14,"Oviedo – Castellón","Oviedo - Castellon"),(15,"Espanyol – Barcelona","Espanyol - Barcelona")]
rd = lambda f: re.sub(r'(?s)<(script|style|svg).*?</\1>', '', open(f'{D}/{f}', encoding='utf-8', errors='ignore').read())
ev = {}
for f in ('laliga', 'laliga2'):
    for n, c in op._eventos(open(f'{D}/op_{f}.html', encoding='utf-8').read()).values(): ev.setdefault(n, c)
cu = {str(n): ev[o] for n, _, o in F}; assert len(cu) == 15
q = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', rd('q15.html'))))
lae = [[int(v) for v in x] for x in re.findall(r'LAE: (\d+)% \| (\d+)% \| (\d+)%', q)]; assert len(lae) == 14
json.dump({"fuente": "oddsportal.com listados LaLiga y LaLiga2 (cada casa por separado, clase B; curl)", "leido_el": LE, "casas": cu, "publico_lae": lae},
          open(f'{J}/{OUT}', 'w'), ensure_ascii=False, indent=1)
part = {e: l for _, l, _ in F for e in l.split(' – ')}; assert len(part) == 30
AL = {"Real Valladolid": "Valladolid", "Real Oviedo": "Oviedo", "UD Las Palmas": "Las Palmas", "Rayo Vallecano": "Rayo", "R. Sociedad": "Real Sociedad"}
sa = lambda s: unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
filas, vistos, ids = [], set(), set()
def add(eq, jug, tipo, estado, fuente):
    s = re.sub(r'[^a-z0-9]+', '-', sa(f"j33-{eq}-{jug}")).strip('-')
    if s in ids: s += '-s'
    ids.add(s); filas.append(dict(id=s, jornada=33, partido=part[eq], equipo=eq, jugador=jug, posicion="Sin comprobar", tipo=tipo, clase="B", estado=estado, fuente=fuente, fecha=DIA, consultado=DIA))
def toks(f): return [t.strip() for t in re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '|', rd(f)))).split('|') if t.strip()]
NOM = set(part) | set(AL)
OTROS = {"Albacete", "Andorra", "Cádiz", "Celta Fortuna", "Ceuta", "Córdoba", "Eibar", "Eldense", "Leganés", "Mallorca", "R. Sociedad B", "Real Sociedad B", "Sporting"}
for l in ('laliga', 'laliga2'):
    u = f'https://www.futbolfantasy.com/{l}/lesionados'; t = toks(f'ff_{l}_lesionados.html'); eq = None
    for i, x in enumerate(t):
        if not re.fullmatch(r'\d+%', x) or i + 4 >= len(t): continue
        a = t[i - 1]
        if a in NOM or a in OTROS: eq = AL.get(a, a)
        elif a not in ("Grupo sin el alta", "Eventos") and not re.match(r'(Baja|Duda|Disponible|Parte|Noticia)', a): print('¿equipo?', repr(a), t[i:i+5]); 
        if eq not in part: continue
        vistos.add(eq); nom, les, desde, est = t[i + 1:i + 5]
        d = re.match(r'Desde (\S+)', desde)
        add(eq, nom, f"{les} (desde {d.group(1) if d else 'sin fecha'}; titularidad {x})", est, u)
    u = f'https://www.futbolfantasy.com/{l}/sancionados'; t = toks(f'ff_{l}_sancionados.html')
    k = next(i for i, x in enumerate(t) if 'Bajas por expulsión' in x); eq = None
    for i in range(k + 1, len(t)):
        x = t[i]
        if x in NOM or x in OTROS: eq = AL.get(x, x); continue
        if re.match(r'(Sab|Dom|Vie|Lun) ', x): break
        if re.match(r'(Acumulación|Roja|Doble|Sanción)', x) and eq in part:
            vistos.add(eq); add(eq, t[i - 1], 'Sanción (' + x.replace('Acumulación de tarjetas', '5 amarillas') + ')', 'Baja', u)
for e in part:
    if e not in vistos: add(e, "ninguna baja", "La fuente (leída, 30 equipos) no lista lesionados ni sancionados", "Sin bajas comunicadas", 'https://www.futbolfantasy.com/')
o = [l for _, l, _ in F]; filas.sort(key=lambda f: (o.index(f['partido']), part and o[o.index(f['partido'])].split(' – ').index(f['equipo'])))
assert {f['equipo'] for f in filas} == set(part)
json.dump({"jornada": 33, "leido": LE, "equipos": 30, "filas": filas}, open(f'{J}/bajas_equipos.json', 'w'), ensure_ascii=False, indent=1)
c = collections.Counter(f['equipo'] for f in filas); print(len(filas), len(c), dict(c))
for f in filas: print(f"{f['equipo']:14s} {f['jugador']:24s} {f['tipo'][:75]:75s} {f['estado']}")
