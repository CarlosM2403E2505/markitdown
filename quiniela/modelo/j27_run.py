#!/usr/bin/env python3
"""J27 (5-7/12/2026, Liga: 8 Primera + 6 Segunda; Pleno Sevilla–Málaga). Copia de j25_run.py con resultados hasta el 2/12 (flashscore).
Primera: empates x1,08, campo +0,07, T=1,15, X templada y X con favorito claro (afinado.py), EURO_F 1,12.
Segunda: empates x1,00, T=1,05. Pleno: 80 % Poisson + 20 % empírica.
Datos: datos/euro_j24.json (Primera hasta 22/11; Segunda hasta 15/11) + resultados de Segunda de la J23 (j23.json).
Conserva de jornadas/j27/j27.json los campos 'datos' y la P del estudio de estilos (como p_estudio, peso 0).
Uso: python3 modelo/j27_run.py   (desde quiniela/)  -> después: herramientas/reglas_mesa.py jornadas/j27/j27.json --guardar"""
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
REF = date(2026, 12, 4)
EURO_F = 1.12
DRAW = {"es.1": 1.08, "es.2": 1.00}
HORA = {1: "sáb 5/12 14:00", 2: "sáb 5/12 16:15", 3: "sáb 5/12 18:30", 4: "sáb 5/12 21:00", 5: "dom 6/12 14:00",
        6: "dom 6/12 16:15", 7: "dom 6/12 18:30", 8: "dom 6/12 21:00", 9: "lun 7/12 16:15", 10: "dom 6/12 16:15",
        11: "dom 6/12 18:30", 12: "lun 7/12 18:30", 13: "sáb 5/12 16:15", 14: "dom 6/12 18:30", 15: "lun 7/12 21:00"}
FIX = [(1, "Racing – Deportivo", "racing santander", "deportivo coruna", "es.1"),
       (2, "Rayo – Levante", "rayo vallecano", "levante", "es.1"),
       (3, "Villarreal – Real Sociedad", "villarreal", "real sociedad", "es.1"),
       (4, "Barcelona – Celta", "barcelona", "celta", "es.1"),
       (5, "Osasuna – Elche", "osasuna", "elche", "es.1"),
       (6, "Athletic – Real Madrid", "athletic bilbao", "real madrid", "es.1"),
       (7, "Getafe – Valencia", "getafe", "valencia", "es.1"),
       (8, "Atlético – Betis", "atletico", "betis", "es.1"),
       (9, "Burgos – Cádiz", "burgos", "cadiz", "es.2"),
       (10, "Castellón – Almería", "castellon", "almeria", "es.2"),
       (11, "Ceuta – Albacete", "ad ceuta", "albacete", "es.2"),
       (12, "Córdoba – Las Palmas", "cordoba", "las palmas", "es.2"),
       (13, "Sabadell – Eibar", "sabadell", "eibar", "es.2"),
       (14, "Sporting – Granada", "sporting gijon", "granada", "es.2")]
PLENO = (15, "Sevilla – Málaga", "sevilla", "malaga", "es.1")
# Bajas A/B: [factor goles local, factor goles visitante]. Primer repaso (26/11): se rellena con lo comprobado.
AJ = json.load(open(os.path.join(Q, "jornadas", "j27", "bajas.json"), encoding="utf-8")) if os.path.exists(
    os.path.join(Q, "jornadas", "j27", "bajas.json")) else {}
AJ = {int(k): (v["f"], v["txt"]) for k, v in AJ.items() if isinstance(v, dict) and v.get("clase") in ("A", "B")}

ms = json.load(open(os.path.join(Q, "datos", "euro_j24.json")))["matches"]
EX = json.load(open(os.path.join(Q, "jornadas", "j27", "resultados_extra_0312.json"), encoding="utf-8"))["partidos"]
ms += [{"home": h, "away": a, "date": d, "hg": x, "ag": y, "competition": c + ":2026-27", "fuente": "flashscore"} for h, a, d, x, y, c in EX]
uefa = defaultdict(list)
for m in ms:
    if m["competition"].startswith("uefa."):
        uefa[m["home"]].append(m["date"]); uefa[m["away"]].append(m["date"])
for k in uefa: uefa[k].sort()
def europa(t):
    xs = uefa.get(t, []); lo = (REF - timedelta(days=120)).isoformat()
    i = bisect_left(xs, lo); return i < len(xs) and xs[i] < REF.isoformat()
def forma(t, comp):
    xs = sorted((m for m in ms if m["competition"] == comp + ":2026-27" and t in (m["home"], m["away"])), key=lambda m: m["date"])[-5:]
    pts = 0
    for m in xs:
        g, c = (m["hg"], m["ag"]) if m["home"] == t else (m["ag"], m["hg"])
        pts += 3 if g > c else 1 if g == c else 0
    return pts if len(xs) == 5 else None

mod = em.EuroPoisson(xi=0.0015, ridge=10, scale=1.05, blend=0.2, hier=True).fit(ms, ref_date=REF)
G = np.arange(11)

def precio(n, lab, h, a, comp):
    notas = []
    lam, mu = mod.rates(h, a); emp = mod.emp
    if comp == "es.1":
        lam, mu = lam * math.exp(0.07), mu * math.exp(-0.07)
        eh, ea = europa(h), europa(a)
        if eh and not ea: lam *= EURO_F; notas.append(f"EURO_F local ({h})")
        if ea and not eh: mu *= EURO_F; notas.append(f"EURO_F visitante ({a})")
    f, txt = AJ.get(n, ([1.0, 1.0], ""))
    lam, mu = lam * f[0], mu * f[1]
    p, cats, mk = j16.finish(lam, mu, emp, DRAW[comp])
    p = af.afinar_comp(p, comp)
    M = np.outer(poisson.pmf(G, lam), poisson.pmf(G, mu)); M[np.diag_indices_from(M)] *= DRAW[comp]; M /= M.sum()
    i, j = np.indices(M.shape)
    mk.update({"Menos 3.5": float(M[i + j <= 3].sum()), "Local marca": float(M[i >= 1].sum()), "Visit marca": float(M[j >= 1].sum())})
    fav = h if p[0] >= p[2] else a
    return {"n": n, "partido": lab, "competicion": {"es.1": "Primera", "es.2": "Segunda"}[comp], "hora": HORA[n],
            "p": [round(v, 4) for v in p], "xg": [round(lam, 3), round(mu, 3)], "ajuste": f, "bajas": txt, "notas": notas,
            "forma_favorito": forma(fav, comp), "mk": {k: round(v, 4) for k, v in mk.items()}}, cats, lam, mu

OUTF = os.path.join(Q, "jornadas", "j27", "j27.json")
prev = json.load(open(OUTF, encoding="utf-8")) if os.path.exists(OUTF) else {"partidos": []}
pv = {x["n"]: x for x in prev["partidos"]}
def r9(p, m, tope=0.08):
    """R9 (30/11): la P publicada por la mesa no se separa más de 8 puntos de las casas en ningún signo."""
    q = list(p)
    for _ in range(50):
        q = [min(max(v, c - tope), c + tope) for v, c in zip(q, m)]; z = sum(q); q = [v / z for v in q]
        if all(abs(v - c) <= tope + 1e-6 for v, c in zip(q, m)): break
    return [round(v, 4) for v in q]
def sin_margen(c):
    """R12a (3/12/2026, modelo/medir_como_casas.py): margen quitado con Shin, no proporcional (mejor en las dos mitades)."""
    q = [1 / v for v in c]; S = sum(q)
    if S <= 1.0001: return [round(v / S, 4) for v in q]
    g = lambda z: [((z * z + 4 * (1 - z) * v * v / S) ** .5 - z) / (2 * (1 - z)) for v in q]
    lo, hi = 0.0, 0.4
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sum(g(mid)) > 1 else (lo, mid)
    p = g((lo + hi) / 2); z = sum(p); return [round(v / z, 4) for v in p]
J27 = os.path.join(Q, "jornadas", "j27")
CU = sorted(f for f in os.listdir(J27) if f.startswith("cuotas_oddsportal_"))
CU = json.load(open(os.path.join(J27, CU[-1]), encoding="utf-8")) if CU else {"cuotas": {}, "fuente": ""}
B365 = sorted(f for f in os.listdir(J27) if f.startswith("chrome_"))
B365 = json.load(open(os.path.join(J27, B365[-1]), encoding="utf-8")) if B365 else {}
NO_R9 = {}  # n -> motivo (baja/rotación A/B posterior a la cuota)
def aplicar_mercado(r):
    k = str(r["n"])
    if k in CU["cuotas"]: r["mercado_oddsportal"] = sin_margen(CU["cuotas"][k])
    if k in B365.get("bet365", {}) and os.environ.get("MERCADO") != "oddsportal":  # MERCADO=oddsportal: la lectura de OddsPortal es la más reciente
        r["mercado"], r["mercado_fuente"] = sin_margen(B365["bet365"][k]), B365.get("fuente", "bet365 (Chrome)")
    elif "mercado_oddsportal" in r:
        r["mercado"], r["mercado_fuente"] = r["mercado_oddsportal"], CU["fuente"][:60]
    if k in B365.get("publico_lae", {}): r["publico"] = B365["publico_lae"][k]
    if r.get("mercado") and r["n"] not in NO_R9:
        r["p_modelo"] = r["p"]; r["p"] = r9(r["p"], r["mercado"])
rows = []
for fx in FIX:
    r, _, _, _ = precio(*fx)
    o = pv.get(r["n"], {})
    if o.get("datos"): r["datos"] = o["datos"]
    if o.get("p_estudio") or o.get("fuente_p", "").startswith("estudio"): r["p_estudio"] = o.get("p_estudio", o.get("p"))
    for k in ("publico", "resultado", "marcador", "mercado_bet365", "mercado_apertura"):
        if k in o: r[k] = o[k]
    aplicar_mercado(r)
    rows.append(r)
    print(f"{r['n']:2d} {r['partido']:26s} 1 {100*r['p'][0]:4.1f} X {100*r['p'][1]:4.1f} 2 {100*r['p'][2]:4.1f}  xG {r['xg'][0]:.2f}-{r['xg'][1]:.2f} forma {r['forma_favorito']} {' '.join(r['notas'])}")
pr, cats, lam, mu = precio(*PLENO)
aplicar_mercado(pr)
l2 = lambda v: "M" if v == 3 else str(v)
pleno = {"n": 15, "partido": PLENO[1], "competicion": "Primera", "hora": HORA[15], "p": pr["p"], "lambda_local": round(lam, 3),
         "lambda_visitante": round(mu, 3), "factor_x": 1.08, "mezcla": 0.2, "bajas": pr["bajas"], "notas": pr["notas"], **{k: pr[k] for k in ("mercado", "mercado_fuente", "p_modelo", "mercado_oddsportal") if k in pr},
         "cats": {f"{l2(x)}-{l2(y)}": round(v, 4) for (x, y), v in cats.items()}, "mk": pr["mk"]}
top = sorted(pleno["cats"].items(), key=lambda kv: -kv[1])
pleno["marcador_mesa"] = top[0][0]
if B365.get("pleno_marcador_bet365"): pleno["marcador_correcto_cuotas"] = B365["pleno_marcador_bet365"]  # R12c (herramientas/pleno_casas.py)
if prev.get("pleno", {}).get("datos"): pleno["datos"] = prev["pleno"]["datos"]
pleno["estudio"] = {"marcador": prev.get("pleno", {}).get("marcador_mesa"), "p": prev.get("pleno", {}).get("p")}
print(f"15 Pleno {PLENO[1]:20s} 1 {100*pr['p'][0]:4.1f} X {100*pr['p'][1]:4.1f} 2 {100*pr['p'][2]:4.1f}  xG {lam:.2f}-{mu:.2f} {' '.join(pr['notas'])}")
print("   marcadores:", ", ".join(f"{k} {100*v:.1f}%" for k, v in top[:6]))
su = []
for r in rows + [pleno]:
    eq = r["partido"].split(" – ")
    su += [(r["mk"]["Local marca"], r["partido"], f"Marca el {eq[0]}"), (r["mk"]["Visit marca"], r["partido"], f"Marca el {eq[1]}")]
vistos, sueltas = set(), []
for p_, par, ap in sorted(su, reverse=True):
    if par not in vistos and len(sueltas) < 5:
        vistos.add(par); sueltas.append({"partido": par, "apuesta": ap, "p": round(p_, 3)})
probs = [r["p"] for r in rows]
out = {k: v for k, v in prev.items() if k in ("pendientes", "medicion_factores", "publico")}
out.update({"jornada": 27, "fechas": "5-7/12/2026", "tipo": "Liga (8 Primera + 6 Segunda); Pleno Sevilla–Málaga",
            "cierre": "sábado 5/12 ~13:45 online (1.er partido 14:00)", "primer_partido": "sáb 5/12 14:00",
            "definitivo": "sáb 5/12 11:45", "bote": "1.900.000 € (quinielafutbol.info, 3/12)",
            "estado": "Provisional (jueves 3/12)", "presupuesto": 18,
            "lista": "quinielafutbol.info y combinacionganadora, 3/12/2026 (B)",
            "nota_j26": "Copa de la J26 fuera (Carlos 2/12): solo RS 0-4 RM y Barça 2-1 Atlético entran",
            "datos_modelo": {"fichero": f"euro_j24.json + {len(EX)} resultados (flashscore 3/12)", "huecos": "UEFA J24 (24-26/11) sin cargar"},
            "partidos": rows, "pleno": pleno, "sueltas": sueltas,
            "empates": {"x_esperadas": round(sum(p[1] for p in probs), 2), "p_ninguna_x": round(float(np.prod([1 - p[1] for p in probs])), 4)}})
json.dump(out, open(OUTF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Suma X", out["empates"], "Sueltas", sueltas)
