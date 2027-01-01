"""J31: une el JSON de Chrome (Carlos 1/1/2027, cortado en el partido 13) con football-data, comprueba y mide. Sin boleto nuestro: se compara con las casas (cierre)."""
import csv, json, sys
import numpy as np
sys.path.insert(0, 'herramientas'); import boleto_r17 as br
N = {1:("Sevilla","Santander"),2:("Valencia","Espanol"),3:("Osasuna","Villarreal"),4:("Barcelona","Sociedad"),5:("Vallecano","Malaga"),6:("Celta","Ath Madrid"),7:("Alaves","Elche"),8:("La Coruna","Real Madrid"),9:("Burgos","Girona"),10:("Castellon","Granada"),11:("Ceuta","Eibar"),12:("Sabadell","Las Palmas"),13:("Sp Gijon","Leganes"),14:("Tenerife","Oviedo"),15:("Ath Bilbao","Betis")}
J = {(r['HomeTeam'],r['AwayTeam']): r for f in ('SP1','SP2') for r in csv.DictReader(open(f'datos/esp/{f}_2627.csv', encoding='utf-8-sig'))}
d = json.load(open('jornadas/j31/chrome_0101_2347.json')); C = {p['n']: p for p in d['partidos']}; P = []; mal = []
def shin(c):
    q = 1/np.array(c); t = q.sum(); a, b = 0., .4
    g = lambda z: (np.sqrt(z*z+4*(1-z)*q*q/t)-z)/(2*(1-z))
    for _ in range(60):
        k = (a+b)/2; a, b = (k, b) if g(k).sum() > 1 else (a, k)
    return g(a)/g(a).sum()
for n in range(1, 16):
    r = J[N[n]]; m = f"{r['FTHG']}-{r['FTAG']}"; h = f"{r['HTHG']}-{r['HTAG']}"; c = C.get(n)
    if c and (c['marcador'] != m or c['descanso'] != h): mal.append((n, c['marcador'], c['descanso'], m, h))
    p = shin([float(r[k]) for k in ('AvgCH','AvgCD','AvgCA')]); P.append(p); s = {'H':'1','D':'X','A':'2'}[r['FTR']]
    if n < 15 and d['signos'][n-1] != s: mal.append((n, 'signo'))
    print(n, N[n], m, h, 'casas', [round(100*x) for x in p], 'fav', '1X2'[p.argmax()], 'sale', s, 'xG', r.get('HxG'), r.get('AxG'), 'puerta', r['HST'], r['AST'], 'rojas', r['HR'], r['AR'], '' if c else 'SOLO football-data')
P14 = np.array(P[:14]); y = np.array(['1X2'.index(s) for s in d['signos']]); T = br.top24(P14); a = (T == y).sum(1)
print('diferencias', mal or 'ninguna'); print('favorito', (P14.argmax(1) == y).sum(), 'esperado', round(P14.max(1).sum(), 2), 'log-loss', round(-np.log(P14[range(14), y]).mean(), 4))
print('24 más probables con el cierre:', sorted(a.tolist(), reverse=True))
