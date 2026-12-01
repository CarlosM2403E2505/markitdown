#!/usr/bin/env python3
"""J26 (1-3/12/2026): Copa del Rey a partido único (prórroga sí, penaltis no; modelo/prorroga.py).
Equipos de Primera y Segunda: modelo multi-liga (euro_j24 + Segunda J23-J25 de j25.json).
Equipos de 1.ª RFEF o inferior: sin datos propios → el más débil de Segunda del modelo con un castigo
por categoría (goles propios ×0,80 y del rival ×1,15 por cada categoría por debajo de Segunda).
Clase C: lista de quiniela15 (1/12), categorías de los modestos sin verificar."""
import importlib.util, json, math, os, sys
import numpy as np
from scipy.stats import poisson
H = os.path.dirname(os.path.abspath(__file__)); Q = os.path.join(H, "..")
def imp(n, f):
    s = importlib.util.spec_from_file_location(n, os.path.join(H, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
em = imp("em", "euro_model.py"); pr = imp("pr", "prorroga.py")
from datetime import date
REF = date(2026, 12, 1)
ms = json.load(open(os.path.join(Q, "datos", "euro_j24.json")))["matches"]
j25 = json.load(open(os.path.join(Q, "jornadas", "j25", "j25.json")))
KEY = {"Las Palmas": "las palmas", "Andorra": "andorra", "Albacete": "albacete", "Tenerife": "tenerife", "Eibar": "eibar",
       "Burgos": "burgos", "Granada": "granada", "Ceuta": "ad ceuta", "Mallorca": "mallorca", "Castellón": "castellon",
       "Almería": "almeria", "Sporting": "sporting gijon"}
for p in j25["partidos"]:
    if p["competicion"] == "Segunda" and p.get("marcador"):
        h, a = [KEY[x.strip()] for x in p["partido"].split("–")]; x, y = map(int, p["marcador"].split("-"))
        ms.append({"home": h, "away": a, "date": "2026-11-29", "hg": x, "ag": y, "competition": "es.2:2026-27"})
mod = em.EuroPoisson(xi=0.0015, ridge=10, scale=1.05, blend=0.2, hier=True).fit(ms, ref_date=REF)
# (n, partido, local, visitante, categorías por debajo de Segunda del local, del visitante)
FIX = [(1, "Real Sociedad – Real Madrid", "real sociedad", "real madrid", 0, 0),
       (2, "Albacete – Las Palmas", "albacete", "las palmas", 0, 0),
       (3, "Cartagena – Elche", None, "elche", 1, 0),
       (4, "Extremadura – Betis", None, "betis", 2, 0),
       (5, "Numancia – Athletic", None, "athletic bilbao", 2, 0),
       (6, "Mirandés – Leganés", None, "leganes", 1, 0),
       (7, "Almería – Granada", "almeria", "granada", 0, 0),
       (8, "Rayo Majadahonda – Mallorca", None, "mallorca", 1, 0),
       (9, "Sestao – Villarreal", None, "villarreal", 1, 0),
       (10, "Atlético Paso – Sevilla", None, "sevilla", 3, 0),
       (11, "Amorebieta – Osasuna", None, "osasuna", 2, 0),
       (12, "Real Zaragoza – Burgos", None, "burgos", 1, 0),
       (13, "CD Coria – Málaga", None, "malaga", 3, 0),
       (14, "Jaén – Valencia", None, "valencia", 3, 0)]
PLENO = (15, "Barcelona – Atlético", "barcelona", "atletico", 0, 0)
SEG = sorted({m["home"] for m in ms if m["competition"] == "es.2:2026-27"})
debil = min(SEG, key=lambda t: mod.rates(t, "albacete")[0] - mod.rates("albacete", t)[0])
G = np.arange(11)

def lam_mu(h, a, ch, ca):
    if h is None:
        lam, mu = mod.rates(debil, a); lam *= 0.80 ** ch; mu *= 1.15 ** ch
    else:
        lam, mu = mod.rates(h, a)
    return lam, mu

def pleno_cats(lam, mu):
    M = pr._matriz(lam, mu, 1.0); E = pr._matriz(lam * 0.3, mu * 0.3)
    F = M.copy()
    for k in range(len(G)):
        F[k, k] = 0
    for k in range(len(G)):
        for x in range(len(G)):
            for y in range(len(G)):
                if k + x < len(G) and k + y < len(G):
                    F[k + x, k + y] += M[k, k] * E[x, y]
    c = {}
    for x in range(len(G)):
        for y in range(len(G)):
            key = f"{'M' if x >= 3 else x}-{'M' if y >= 3 else y}"; c[key] = c.get(key, 0) + F[x, y]
    return c

rows = []
for n, lab, h, a, ch, ca in FIX:
    lam, mu = lam_mu(h, a, ch, ca)
    p = pr.uno_x_dos_120(lam, mu, 1.0)
    rows.append({"n": n, "partido": lab, "competicion": "Copa del Rey (partido único, prórroga)", "p": [round(v, 4) for v in p],
                 "xg90": [round(lam, 3), round(mu, 3)], "categorias_debajo": [ch, ca], "nota": "modesto sin datos: modelo de categoría (C)" if h is None else ""})
    print(f"{n:2d} {lab:30s} 1 {100*p[0]:4.1f} X {100*p[1]:4.1f} 2 {100*p[2]:4.1f}  λ {lam:.2f}-{mu:.2f}")
lam, mu = lam_mu(*PLENO[2:])
pp = pr.uno_x_dos_120(lam, mu, 1.0); cats = pleno_cats(lam, mu)
top = sorted(cats.items(), key=lambda kv: -kv[1])[:6]
print("15 Pleno", PLENO[1], [round(100 * v, 1) for v in pp], top)
out = {"jornada": 26, "fechas": "1-3/12/2026", "tipo": "Copa del Rey (partido único); Pleno Barcelona–Atlético",
       "cierre": "martes 1/12 20:00 (quiniela15)", "lista": "quiniela15.com 1/12/2026 (C)", "presupuesto": 18,
       "debil_referencia": debil, "partidos": rows,
       "pleno": {"n": 15, "partido": PLENO[1], "p": [round(v, 4) for v in pp], "cats": {k: round(v, 4) for k, v in cats.items()},
                 "lambda": [round(lam, 3), round(mu, 3)]}}
os.makedirs(os.path.join(Q, "jornadas", "j26"), exist_ok=True)
json.dump(out, open(os.path.join(Q, "jornadas", "j26", "j26.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
