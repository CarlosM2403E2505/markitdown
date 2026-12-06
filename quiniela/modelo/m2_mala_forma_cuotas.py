#!/usr/bin/env python3
"""M2 (prompt v9.2, Carlos 5/12): ¿la «mala forma» del favorito (≤ 5 de 15 puntos en sus 5 últimos de liga) sigue
avisando de algo cuando ya hay cuota? Si las casas ya la tienen en el precio, el tope extra de R3 sobra.
Datos: football-data.co.uk (B), datos/cuotas_movimiento/*.csv, Primera y Segunda 2019/20-2025/26. Cuota de cierre bet365
(B365C*, si falta B365*), margen fuera con Shin (R12a). Favorito de las casas entre 45 y 70 % (el tramo donde actúa la regla).
Mitades: 2019-23 y 2023-26. Resultado: ganados reales − esperados por las casas, con error típico.
Uso: python3 modelo/m2_mala_forma_cuotas.py  (desde quiniela/)"""
import csv, glob, os, json, math, collections
Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(Q, "datos", "cuotas_movimiento")
def shin(c):
    q = [1 / v for v in c]; S = sum(q)
    g = lambda z: [((z * z + 4 * (1 - z) * v * v / S) ** .5 - z) / (2 * (1 - z)) for v in q]
    lo, hi = 0.0, 0.4
    for _ in range(60):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if sum(g(mid)) > 1 else (lo, mid)
    p = g((lo + hi) / 2); z = sum(p); return [v / z for v in p]
res = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0.0, 0.0, 0.0]))  # n, real, esperado, var
for fn in sorted(glob.glob(os.path.join(D, "*.csv"))):
    s = os.path.basename(fn)[4:8]; mitad = "2019-23" if s in ("1920", "2021", "2122", "2223") else "2023-26"
    hist = collections.defaultdict(list)
    for r in csv.DictReader(open(fn, encoding="latin-1")):
        try: hg, ag = int(r["FTHG"]), int(r["FTAG"])
        except (KeyError, ValueError): continue
        c = None
        for k in (("B365CH", "B365CD", "B365CA"), ("B365H", "B365D", "B365A")):
            try:
                c = [float(r[x]) for x in k]
                if min(c) > 1: break
            except (KeyError, ValueError): c = None
        h, a = r["HomeTeam"], r["AwayTeam"]
        if c:
            p = shin(c); f = 0 if p[0] >= p[2] else 2; fav = h if f == 0 else a
            if 0.45 <= p[f] < 0.70 and len(hist[fav]) >= 5:
                pts = sum(hist[fav][-5:]); g = "mala (≤5)" if pts <= 5 else "resto"
                gano = (hg > ag) if f == 0 else (ag > hg)
                for key in (mitad, "total"):
                    e = res[key][g]; e[0] += 1; e[1] += gano; e[2] += p[f]; e[3] += p[f] * (1 - p[f])
        hist[h].append(3 if hg > ag else 1 if hg == ag else 0); hist[a].append(3 if ag > hg else 1 if hg == ag else 0)
out = {}
for k in ("2019-23", "2023-26", "total"):
    for g, (n, real, esp, var) in res[k].items():
        out[f"{k} {g}"] = {"n": n, "gana_real": round(real / n, 4), "gana_casas": round(esp / n, 4),
                          "diferencia_pts": round(100 * (real - esp) / n, 2), "error_tipico_pts": round(100 * math.sqrt(var) / n, 2)}
        print(f"{k:8s} {g:10s} n={n:5d} real {100*real/n:5.1f} % casas {100*esp/n:5.1f} %  dif {100*(real-esp)/n:+5.1f} ± {100*math.sqrt(var)/n:.1f}")
json.dump(out, open(os.path.join(Q, "datos", "m2_mala_forma_cuotas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
