#!/usr/bin/env python3
"""J26 (1-3/12/2026): 12 de Copa del Rey (2.ª eliminatoria, resultado a 90') + 2 de LaLiga adelantados; Pleno Barcelona–Atlético.
Liga (1, 15): patrón J25 (Primera: empates x1,08, campo +0,07, T=1,15, X templada / X con favorito claro, EURO_F).
Copa entre equipos con datos (Segunda/Primera, y 1.ª RFEF ex-Segunda 3, 6, 12): mismo modelo con los parámetros de la liga del local
  (los de 1.ª RFEF con datos viejos: confianza baja). Copa con modesto sin datos: base medida del prompt v8 (90'):
  modesto vs Primera 7/17/77, modesto vs Segunda 17/23/60.
R5b: 'mercado' = OddsPortal sin margen donde hay cuota. Uso: python3 modelo/j26_run.py  -> herramientas/reglas_mesa.py jornadas/j26/j26.json --guardar"""
import importlib.util, json, math, os
from bisect import bisect_left
from collections import defaultdict
from datetime import date, timedelta
import numpy as np
from scipy.stats import poisson
H = os.path.dirname(os.path.abspath(__file__)); Q = os.path.dirname(H)
def imp(n, f):
    s = importlib.util.spec_from_file_location(n, os.path.join(H, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
em = imp("em", "euro_model.py"); j16 = imp("j16", "j16_run.py"); af = imp("af", "afinado.py")
REF = date(2026, 11, 30)
EURO_F = 1.12
DRAW = {"es.1": 1.08, "es.2": 1.00}
BASE = {"Primera": [0.07, 0.17, 0.76], "Segunda": [0.17, 0.23, 0.60]}  # 7/17/77 normalizado a 1
HORA = {1: "mié 2/12 19:00", 2: "mar 1/12 20:00", 3: "mar 1/12 21:00", 4: "mar 1/12 21:00", 5: "mar 1/12 21:00",
        6: "mié 2/12 20:00", 7: "mié 2/12 20:00", 8: "mié 2/12 21:00", 9: "mié 2/12 21:00", 10: "jue 3/12 19:00",
        11: "jue 3/12 21:00", 12: "jue 3/12 21:00", 13: "jue 3/12 21:00", 14: "jue 3/12 21:00", 15: "mié 2/12 21:30"}
# (n, etiqueta, local, visitante, liga de parámetros, competición) ; local None = modesto sin datos -> base
FIX = [(1, "Real Sociedad – Real Madrid", "real sociedad", "real madrid", "es.1", "Primera"),
       (2, "Albacete – Las Palmas", "albacete", "las palmas", "es.2", "Copa"),
       (3, "Cartagena – Elche", "cartagena", "elche", "es.2", "Copa"),
       (4, "Extremadura – Betis", None, "Primera", None, "Copa"),
       (5, "Numancia – Athletic", None, "Primera", None, "Copa"),
       (6, "Mirandés – Leganés", "mirandes", "leganes", "es.2", "Copa"),
       (7, "Almería – Granada", "almeria", "granada", "es.2", "Copa"),
       (8, "Rayo Majadahonda – Mallorca", None, "Segunda", None, "Copa"),
       (9, "Sestao – Villarreal", None, "Primera", None, "Copa"),
       (10, "Atlético Paso – Sevilla", None, "Primera", None, "Copa"),
       (11, "Amorebieta – Osasuna", None, "Primera", None, "Copa"),
       (12, "Zaragoza – Burgos", "real zaragoza", "burgos", "es.2", "Copa"),
       (13, "Coria – Málaga", None, "Primera", None, "Copa"),
       (14, "Jaén – Valencia", None, "Primera", None, "Copa")]
PLENO = (15, "Barcelona – Atlético", "barcelona", "atletico", "es.1", "Primera")
CONF_BAJA = {3, 6, 12}
# Copa 2.ª eliminatoria, equipo de Primera visitando a un modesto (Wikipedia 2024-25 y 2025-26, 28 partidos a 90'):
# gana 14 (50 %), X 10 (36 %), pierde 4 (14 %); 2024-25: 7/6/2 · 2025-26: 7/4/2. Casas dan ~70 %.
COPA2_HIST = [0.13, 0.33, 0.54]  # 38 partidos con cuota 24-26 (analisis/datos_copa); peso 0,75 aprobado por Carlos 1/12
COPA2_PRIMERA = {4, 5, 9, 10, 11, 13, 14}
COPA2_ON = os.environ.get("COPA2", "1") == "1"   # COPA2=0 → sin la excepción (R5b/R9 puros)
AJ = {}
fb = os.path.join(Q, "jornadas", "j26", "bajas.json")
if os.path.exists(fb):
    AJ = {int(k): (v["f"], v["txt"]) for k, v in json.load(open(fb, encoding="utf-8")).items() if isinstance(v, dict) and v.get("clase") in ("A", "B")}

ms = json.load(open(os.path.join(Q, "datos", "euro_j24.json")))["matches"]
j25 = json.load(open(os.path.join(Q, "jornadas", "j25", "j25.json"), encoding="utf-8"))
NOM = {"Betis": "betis", "Rayo": "rayo vallecano", "Málaga": "malaga", "Athletic": "athletic bilbao", "Elche": "elche", "Atlético": "atletico",
       "Real Madrid": "real madrid", "Alavés": "deportivo alaves", "Valencia": "valencia", "Osasuna": "osasuna", "Deportivo": "deportivo coruna",
       "Barcelona": "barcelona", "Celta": "celta", "Villarreal": "villarreal", "Real Sociedad": "real sociedad", "Sevilla": "sevilla",
       "Las Palmas": "las palmas", "Andorra": "andorra", "Albacete": "albacete", "Tenerife": "tenerife", "Eibar": "eibar", "Burgos": "burgos",
       "Granada": "granada", "Ceuta": "ad ceuta", "Mallorca": "mallorca", "Castellón": "castellon", "Almería": "almeria", "Sporting": "sporting gijon"}
MARC25 = {5: "1-1", 6: "1-5", 7: "1-2", 8: "2-4", 12: "3-1", 13: "0-0", 14: "1-0"}  # domingo 29/11 (quiniela15, A/B)
for x in j25["partidos"]:
    if not x.get("marcador") and x["n"] in MARC25: x["marcador"] = MARC25[x["n"]]
n_extra = 0
for x in j25["partidos"]:
    if x.get("marcador"):
        h, a = x["partido"].split(" – "); g = [int(v) for v in x["marcador"].split("-")]
        ms.append({"home": NOM[h], "away": NOM[a], "date": "2026-11-28", "hg": g[0], "ag": g[1],
                   "competition": ("es.1" if x["competicion"] == "Primera" else "es.2") + ":2026-27", "fuente": "j25.json"}); n_extra += 1
uefa = defaultdict(list)
for m in ms:
    if m["competition"].startswith("uefa."):
        uefa[m["home"]].append(m["date"]); uefa[m["away"]].append(m["date"])
for k in uefa: uefa[k].sort()
def europa(t):
    xs = uefa.get(t, []); lo = (REF - timedelta(days=120)).isoformat()
    i = bisect_left(xs, lo); return i < len(xs) and xs[i] < REF.isoformat()
def forma(t):
    xs = sorted((m for m in ms if m["competition"] in ("es.1:2026-27", "es.2:2026-27") and t in (m["home"], m["away"])), key=lambda m: m["date"])[-5:]
    pts = 0
    for m in xs:
        g, c = (m["hg"], m["ag"]) if m["home"] == t else (m["ag"], m["hg"])
        pts += 3 if g > c else 1 if g == c else 0
    return pts if len(xs) == 5 else None

mod = em.EuroPoisson(xi=0.0015, ridge=10, scale=1.05, blend=0.2, hier=True).fit(ms, ref_date=REF)
G = np.arange(11)

def precio(n, lab, h, a, liga, comp):
    if h is None:  # modesto sin datos: base medida de la Copa (90')
        p = BASE[a]; vis = lab.split(" – ")[1]
        fav = {"Betis": "betis", "Athletic": "athletic bilbao", "Mallorca": "mallorca", "Villarreal": "villarreal", "Sevilla": "sevilla",
               "Osasuna": "osasuna", "Málaga": "malaga", "Valencia": "valencia"}[vis]
        return {"n": n, "partido": lab, "competicion": "Copa", "hora": HORA[n], "p": p, "fuente_p": f"base Copa (modesto vs {a})",
                "ajuste": [1.0, 1.0], "bajas": "", "notas": ["modesto sin datos: base medida"], "forma_favorito": forma(fav), "mk": {}}, None, None, None
    notas = []
    lam, mu = mod.rates(h, a); emp = mod.emp
    if liga == "es.1":
        lam, mu = lam * math.exp(0.07), mu * math.exp(-0.07)
        eh, ea = europa(h), europa(a)
        if eh and not ea: lam *= EURO_F; notas.append(f"EURO_F local ({h})")
        if ea and not eh: mu *= EURO_F; notas.append(f"EURO_F visitante ({a})")
    if n in CONF_BAJA: notas.append("local en 1.ª RFEF: datos de Segunda antiguos, confianza baja")
    f, txt = AJ.get(n, ([1.0, 1.0], ""))
    lam, mu = lam * f[0], mu * f[1]
    p, cats, mk = j16.finish(lam, mu, emp, DRAW[liga])
    p = af.afinar_comp(p, liga)
    M = np.outer(poisson.pmf(G, lam), poisson.pmf(G, mu)); M[np.diag_indices_from(M)] *= DRAW[liga]; M /= M.sum()
    i, j = np.indices(M.shape)
    mk.update({"Menos 3.5": float(M[i + j <= 3].sum()), "Local marca": float(M[i >= 1].sum()), "Visit marca": float(M[j >= 1].sum())})
    fav = h if p[0] >= p[2] else a
    return {"n": n, "partido": lab, "competicion": comp, "hora": HORA[n], "p": [round(v, 4) for v in p], "xg": [round(lam, 3), round(mu, 3)],
            "ajuste": f, "bajas": txt, "notas": notas, "forma_favorito": forma(fav), "mk": {k: round(v, 4) for k, v in mk.items()}}, cats, lam, mu

OUTF = os.path.join(Q, "jornadas", "j26", "j26.json")
prev = json.load(open(OUTF, encoding="utf-8")) if os.path.exists(OUTF) else {}
pv = {x["n"]: x for x in prev.get("partidos", [])}
cu = json.load(open(os.path.join(Q, "jornadas", "j26", "cuotas_oddsportal_2911.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(Q, "jornadas", "j26", "chrome_0112_1322.json"), encoding="utf-8"))
def r9(p, m, tope=0.08):
    """R9 (30/11): la P publicada por la mesa no se separa más de 8 puntos de las casas en ningún signo."""
    q = list(p)
    for _ in range(50):
        q = [min(max(v, c - tope), c + tope) for v, c in zip(q, m)]; z = sum(q); q = [v / z for v in q]
        if all(abs(v - c) <= tope + 1e-6 for v, c in zip(q, m)): break
    return [round(v, 4) for v in q]
def sin_margen(c): q = [1 / v for v in c]; z = sum(q); return [round(v / z, 4) for v in q]
rows = []
for fx in FIX:
    r, _, _, _ = precio(*fx)
    o = pv.get(r["n"], {})
    for k in ("datos", "publico", "mercado_bet365", "resultado", "marcador"):
        if k in o: r[k] = o[k]
    k = str(r["n"])
    if k in cu["cuotas"]: r["mercado_oddsportal"] = sin_margen(cu["cuotas"][k])
    if k in CH["bet365"]:
        r["mercado"], r["mercado_fuente"] = sin_margen(CH["bet365"][k]), "bet365 mar 1/12 13:22 (Chrome, sin margen)"
    elif "mercado_oddsportal" in r:
        r["mercado"], r["mercado_fuente"] = r["mercado_oddsportal"], "OddsPortal 29/11 ~20:05 (sin margen)"
    if k in CH["publico_lae"]: r["publico"] = CH["publico_lae"][k]
    if COPA2_ON and r["n"] in COPA2_PRIMERA and r.get("mercado"):
        r["p_boleto"] = [round(0.25 * a + 0.75 * b, 4) for a, b in zip(r["mercado"], COPA2_HIST)]
        r["r9_excepcion"] = "Copa 2.ª eliminatoria: 50 % casas + 50 % histórico (28 partidos)"
        r["p"] = r["p_boleto"]; r["notas"].append("Copa 2.ª ronda: mitad casas, mitad histórico")
    if r.get("mercado") and not r.get("r9_excepcion"):
        r["p_modelo"] = r["p"]; r["p"] = r9(r["p"], r["mercado"])
        if max(abs(a - b) for a, b in zip(r["p"], r["p_modelo"])) > 0.005: r["notas"].append("R9: mesa ajustada a ±8 de las casas")
    rows.append(r)
    m = r.get("mercado")
    print(f"{r['n']:2d} {r['partido']:30s} mesa {100*r['p'][0]:4.1f}/{100*r['p'][1]:4.1f}/{100*r['p'][2]:4.1f}"
          + (f"  casas {100*m[0]:4.1f}/{100*m[1]:4.1f}/{100*m[2]:4.1f}" if m else "  casas —") + f"  forma {r['forma_favorito']} {' '.join(r['notas'])}")
pr, cats, lam, mu = precio(*PLENO)
l2 = lambda v: "M" if v == 3 else str(v)
pleno = {"n": 15, "partido": PLENO[1], "competicion": "Primera", "hora": HORA[15], "p": pr["p"], "lambda_local": round(lam, 3),
         "lambda_visitante": round(mu, 3), "factor_x": 1.08, "mezcla": 0.2, "bajas": pr["bajas"], "notas": pr["notas"],
         "cats": {f"{l2(x)}-{l2(y)}": round(v, 4) for (x, y), v in cats.items()}, "mk": pr["mk"],
         "mercado": sin_margen(CH["bet365"]["15"]), "mercado_fuente": "bet365 mar 1/12 13:22 (Chrome, sin margen)",
         "mercado_oddsportal": sin_margen(cu["cuotas"]["15"]), "publico_goles": dict(CH["publico_goles_pleno"], fuente="quiniela15 LAE 1/12 13:25")}
pleno["p_modelo"] = pleno["p"]; pleno["p"] = r9(pleno["p"], pleno["mercado"])
pleno["mercado_pleno"], pleno["mercado_pleno_fuente"] = 0.182, "bet365 marcador correcto 30/11 12:52 (M-1, sin margen)"
for k in ("datos", "marcador", "resultado"):
    if k in prev.get("pleno", {}): pleno[k] = prev["pleno"][k]
top = sorted(pleno["cats"].items(), key=lambda kv: -kv[1]); pleno["marcador_mesa"] = top[0][0]
print(f"15 Pleno {PLENO[1]:22s} mesa {100*pr['p'][0]:4.1f}/{100*pr['p'][1]:4.1f}/{100*pr['p'][2]:4.1f}  xG {lam:.2f}-{mu:.2f} {' '.join(pr['notas'])}")
print("   marcadores:", ", ".join(f"{k} {100*v:.1f}%" for k, v in top[:6]))
su = []
for r in rows + [pleno]:
    if not r["mk"]: continue
    eq = r["partido"].split(" – ")
    su += [(r["mk"]["Local marca"], r["partido"], f"Marca el {eq[0]}"), (r["mk"]["Visit marca"], r["partido"], f"Marca el {eq[1]}")]
vistos, sueltas = set(), []
for p_, par, ap in sorted(su, reverse=True):
    if par not in vistos and len(sueltas) < 5:
        vistos.add(par); sueltas.append({"partido": par, "apuesta": ap, "p": round(p_, 3)})
probs = [r["p"] for r in rows]
out = {k: v for k, v in prev.items() if k in ("pendientes", "jugado_real")}
out.update({"jornada": 26, "fechas": "1-3/12/2026", "tipo": "Copa del Rey 2.ª eliminatoria (12, resultado a 90') + LaLiga (2); Pleno Barcelona–Atlético",
            "cierre": "martes 1/12 20:00 (quiniela15)", "primer_partido": "mar 1/12 20:00",
            "definitivo": "mar 1/12 17:45", "bote": None, "estado": "Provisional 3 (martes 1/12 13:30)", "presupuesto": 18,
            "lista": "quinielafutbol.info 29/11 (B) y loteriascamar.es (B); horarios Copa rfef.es (A)",
            "datos_modelo": {"fichero": f"euro_j24.json + {n_extra} resultados de la J25 (j25.json)",
                             "huecos": "J25 del domingo/lunes; 8 equipos modestos sin datos (base medida); 1.ª RFEF con datos de Segunda antiguos"},
            "partidos": rows, "pleno": pleno, "sueltas": sueltas,
            "empates": {"x_esperadas": round(sum(p[1] for p in probs), 2), "p_ninguna_x": round(float(np.prod([1 - p[1] for p in probs])), 4)}})
json.dump(out, open(OUTF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Suma X", out["empates"], "Sueltas", sueltas)
