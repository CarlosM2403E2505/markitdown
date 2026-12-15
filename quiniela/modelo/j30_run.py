#!/usr/bin/env python3
"""J30 (15-17/12/2026): 11 de Copa del Rey (dieciseisavos, partido único: cuenta la prórroga, no los penaltis) + 3 de Conference
League; Pleno Ajax–Getafe (Conference, 90'). Primer partido mar 15/12 21:00 pen. → definitivo 18:45 pen. (17:45 de Carlos).
Copa:
  - Con datos en los dos equipos (4 Castellón–Albacete, 9 Cádiz–Sporting, 10 Granada–Athletic): euro_model (Segunda: X ×1,00, T 1,05).
  - Modesto en casa ante Primera (1, 3, 5, 6, 7, 8, 11): histórico de cuotas de Copa 24-26 (analisis/datos_copa, 38 partidos a 90'):
      favorito ≥ 80 % → casas y real coinciden (5/9/87 frente a 0/12/88): se usa el tramo tal cual;
      favorito 65-80 % → X infravalorada (casas 11/18/72, real 14/33/52): 25 % casas + 75 % histórico (regla COPA2 de la J26, Carlos 1/12).
    Sin cuota todavía: favorito grande (Atlético, Real Madrid) al tramo ≥ 80 %; el resto al tramo 65-80 %. Con cuota: tramo de su cuota.
  - Todo lo de Copa a 90' se pasa a 120' con modelo/prorroga.py (norma SELAE: prórroga sí, penaltis no).
Conference (12-15): R5b casas (bet365 vía SofaScore, Shin) + R16 en reglas_mesa; mesa = euro_model (X ×1,00), R9 no (no es España).
R19 (13/12): equipo que ganó su último partido con < 30 % de las casas → su victoria ×0,96, la diferencia a la X (campo 'r19').
Uso: python3 modelo/j30_run.py   (desde quiniela/)"""
import importlib.util, json, math, os
from bisect import bisect_left
from collections import defaultdict
from datetime import date, timedelta
import numpy as np
from scipy.optimize import least_squares
from scipy.stats import poisson
H = os.path.dirname(os.path.abspath(__file__)); Q = os.path.dirname(H)
def imp(n, f):
    s = importlib.util.spec_from_file_location(n, os.path.join(H, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
em = imp("em", "euro_model.py"); j16 = imp("j16", "j16_run.py"); af = imp("af", "afinado.py"); pz = imp("pz", "prorroga.py")
REF = date(2026, 12, 14)
J = os.path.join(Q, "jornadas", "j30")
HORA = {1: "mar 15/12 21:00", 2: "mar 15/12 21:00", 3: "mar 15/12 21:00", 4: "mié 16/12 19:00", 5: "mié 16/12 21:00",
        6: "mié 16/12 21:00", 7: "mié 16/12 21:00", 8: "mié 16/12 21:00", 9: "jue 17/12 19:00", 10: "jue 17/12 21:00",
        11: "jue 17/12 21:00", 12: "jue 17/12 21:00", 13: "jue 17/12 21:00", 14: "jue 17/12 21:00", 15: "jue 17/12 21:00"}
# (n, etiqueta, local, visitante, tipo): tipo 'copa_mod' = modesto sin datos ante Primera (tramo 'grande' o 'medio'),
# 'copa' = Copa con datos (liga de parámetros del local), 'uecl' = Conference League
FIX = [(1, "Antequera – Villarreal", None, "villarreal", "copa_mod:medio"),
       (2, "Zaragoza – Barcelona", None, "barcelona", "copa_mod:grande"),
       (3, "Cartagena – Sevilla", None, "sevilla", "copa_mod:medio"),
       (4, "Castellón – Albacete", "castellon", "albacete", "copa:es.2"),
       (5, "Arosa – Atlético", None, "atletico", "copa_mod:grande"),
       (6, "Rayo Majadahonda – Osasuna", None, "osasuna", "copa_mod:medio"),
       (7, "Sant Andreu – Valencia", None, "valencia", "copa_mod:medio"),
       (8, "Mirandés – Deportivo", None, "deportivo coruna", "copa_mod:medio"),
       (9, "Cádiz – Sporting", "cadiz", "sporting gijon", "copa:es.2"),
       (10, "Granada – Athletic", "granada", "athletic bilbao", "copa:es.2"),
       (11, "Real Ávila – Real Madrid", None, "real madrid", "copa_mod:grande"),
       (12, "Panathinaikos – Brighton", "panathinaikos", "brighton hove albion", "uecl"),
       (13, "Atalanta – Mjällby", "atalanta", "mjallby aif", "uecl"),
       (14, "Gent – Brann", "gent", "brann", "uecl")]
PLENO = (15, "Ajax – Getafe", "ajax", "getafe", "uecl")
TRAMO = {"grande": {"casas": [0.05, 0.09, 0.86], "real": [0.00, 0.12, 0.88], "peso_hist": 0.0},
         "medio": {"casas": [0.11, 0.18, 0.71], "real": [0.14, 0.33, 0.53], "peso_hist": 0.75},
         "flojo": {"casas": [0.16, 0.24, 0.60], "real": [0.11, 0.56, 0.33], "peso_hist": 0.75}}
R19 = {}  # n -> ('1' | '2', motivo). J29 (12-13/12): ningún equipo español de la J30 ganó con < 30 % (Castellón 39 %); Conference por comprobar.

ms = json.load(open(os.path.join(Q, "datos", "euro_j24.json")))["matches"]
EX = json.load(open(os.path.join(Q, "jornadas", "j27", "resultados_extra_0312.json"), encoding="utf-8"))["partidos"]
ms += [{"home": h, "away": a, "date": d, "hg": x, "ag": y, "competition": c + ":2026-27", "fuente": "flashscore"} for h, a, d, x, y, c in EX]
mod = em.EuroPoisson(xi=0.0015, ridge=10, scale=1.05, blend=0.2, hier=True).fit(ms, ref_date=REF)
G = np.arange(11)

def sin_margen(c):
    """R12a: Shin."""
    q = [1 / v for v in c]; S = sum(q)
    if S <= 1.0001: return [round(v / S, 4) for v in q]
    g = lambda z: [((z * z + 4 * (1 - z) * v * v / S) ** .5 - z) / (2 * (1 - z)) for v in q]
    lo, hi = 0.0, 0.4
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sum(g(mid)) > 1 else (lo, mid)
    p = g((lo + hi) / 2); z = sum(p); return [round(v / z, 4) for v in p]

def a_120(p90):
    """Ajusta λ, μ y el factor de empates a la P a 90' y añade la prórroga (modelo/prorroga.py)."""
    def res(v):
        l, m, f = math.exp(v[0]), math.exp(v[1]), math.exp(v[2]); M = pz._matriz(l, m, f); i, j = np.indices(M.shape)
        return [M[i > j].sum() - p90[0], M[i == j].sum() - p90[1], M[i < j].sum() - p90[2]]
    v = least_squares(res, [0.0, 0.7, 0.1]).x
    return [round(float(x), 4) for x in pz.uno_x_dos_120(math.exp(v[0]), math.exp(v[1]), math.exp(v[2]))]

def a_120_ref(p90, ref):
    """Prórroga con el ritmo de goles de la referencia (las casas a 90', o el tramo típico): se ajustan λ, μ a ref y la X a 90' de p90 se
    reparte con el reparto de la prórroga de ref. Evita que una X a 90' alta (histórico de Copa) se lea como partido sin goles."""
    def res(v):
        l, m = math.exp(v[0]), math.exp(v[1]); M = pz._matriz(l, m, 1.0); i, j = np.indices(M.shape)
        return [M[i > j].sum() - ref[0], M[i < j].sum() - ref[2]]
    v = least_squares(res, [0.0, 0.7]).x; l, m = math.exp(v[0]), math.exp(v[1])
    E = pz._matriz(l * 0.9 / 3, m * 0.9 / 3); i, j = np.indices(E.shape)
    e1, ex, e2 = E[i > j].sum(), E[i == j].sum(), E[i < j].sum()
    return [round(float(x), 4) for x in (p90[0] + p90[1] * e1, p90[1] * ex, p90[2] + p90[1] * e2)]

CU = json.load(open(os.path.join(J, "cuotas_1512_1330.json"), encoding="utf-8"))
def mercado(n):
    k = str(n)
    if k in CU["bet365"]: return sin_margen(CU["bet365"][k]), "bet365 (Chrome de Carlos) " + CU["leido_el"]
    if k in CU["oddsportal"]: return sin_margen(CU["oddsportal"][k]), "OddsPortal " + CU["leido_el"]
    return None, None

def precio(n, lab, h, a, tipo):
    notas = []; r = {"n": n, "partido": lab, "hora": HORA[n], "notas": notas}
    m, mf = mercado(n)
    if tipo.startswith("copa_mod"):
        tr = tipo.split(":")[1]
        if m:  # con cuota: tramo de la cuota
            tr = "grande" if m[2] >= 0.80 else "medio" if m[2] >= 0.65 else "flojo"
            base = m
        else:
            base = TRAMO[tr]["casas"]; notas.append("sin cuota todavía: tramo típico de las casas")
        w = TRAMO[tr]["peso_hist"]
        p90 = [round((1 - w) * b + w * h_, 4) for b, h_ in zip(base, TRAMO[tr]["real"])]
        r.update(competicion="Copa", p90=p90, tramo_copa=tr, fuente_p=f"Copa histórico 24-26, tramo {tr} (peso histórico {w})")
        p = a_120_ref(p90, base); notas.append("120' (prórroga cuenta)")
        if m: r["mercado_90"] = m; r["mercado_fuente"] = mf
        r["p"] = p
        if m: r["mercado"] = a_120_ref(m, m)  # casas pasadas a 120' para R5b
        if m and w > 0:  # J26 (Carlos 1/12): histórico de Copa en el boleto; R9: a ≤ 8 puntos de las casas por signo (15/12, tramo flojo n=9)
            c = r["mercado"]; q = [min(max(a, b - 0.08), b + 0.08) for a, b in zip(p, c)]; r["p_boleto"] = [round(v / sum(q), 4) for v in q]
        if False: r["p_boleto"] = p  # J26 (Carlos 1/12): con histórico de Copa al 75 %, el boleto va con la mezcla, no con las casas solas
        return r, None, None, None
    lam, mu = mod.rates(h, a)
    if tipo.startswith("copa"):
        p, cats, mk = j16.finish(lam, mu, mod.emp, 1.00); p = af.afinar_comp(p, "es.2")
        r.update(competicion="Copa", p90=[round(v, 4) for v in p], xg=[round(lam, 3), round(mu, 3)], fuente_p="euro_model (Segunda) + prórroga")
        r["p"] = [round(v, 4) for v in pz.uno_x_dos_120(lam, mu, 1.00)]; notas.append("120' (prórroga cuenta)")
        if m: r["mercado_90"] = m; r["mercado"] = a_120_ref(m, m); r["mercado_fuente"] = mf
    else:
        p, cats, mk = j16.finish(lam, mu, mod.emp, 1.00); p = af.afinar_comp(p, "uefa")
        r.update(competicion="Conference League", p=[round(v, 4) for v in p], xg=[round(lam, 3), round(mu, 3)], fuente_p="euro_model (UEFA, X ×1,00)")
        if m: r["mercado"] = m; r["mercado_fuente"] = mf
        M = np.outer(poisson.pmf(G, lam), poisson.pmf(G, mu)); M /= M.sum(); i, j = np.indices(M.shape)
        mk.update({"Local marca": float(M[i >= 1].sum()), "Visit marca": float(M[j >= 1].sum())})
        r["mk"] = {k: round(v, 4) for k, v in mk.items()}
    if n in R19: r["r19"] = R19[n][0]; notas.append("R19: " + R19[n][1])
    return r, cats, lam, mu

OUTF = os.path.join(J, "j30.json")
prev = json.load(open(OUTF, encoding="utf-8")) if os.path.exists(OUTF) else {"partidos": []}
pv = {x["n"]: x for x in prev["partidos"]}
rows = []
for fx in FIX:
    r = precio(*fx)[0]
    for k in ("publico", "resultado", "marcador", "mercado_apertura", "datos"):
        if k in pv.get(r["n"], {}): r[k] = pv[r["n"]][k]
    rows.append(r)
    mm = r.get("mercado")
    print(f"{r['n']:2d} {r['partido']:28s} mesa {100*r['p'][0]:4.1f}/{100*r['p'][1]:4.1f}/{100*r['p'][2]:4.1f}"
          + (f"  casas {100*mm[0]:4.1f}/{100*mm[1]:4.1f}/{100*mm[2]:4.1f}" if mm else "  casas —") + "  " + " · ".join(r["notas"]))
pr, cats, lam, mu = precio(*PLENO)
l2 = lambda v: "M" if v == 3 else str(v)
pleno = {"n": 15, "partido": PLENO[1], "competicion": "Conference League", "hora": HORA[15], "p": pr["p"], "lambda_local": round(lam, 3),
         "lambda_visitante": round(mu, 3), "factor_x": 1.0, "notas": pr["notas"], "mercado": pr.get("mercado"), "mercado_fuente": pr.get("mercado_fuente"),
         "cats": {f"{l2(x)}-{l2(y)}": round(v, 4) for (x, y), v in cats.items()}, "mk": pr["mk"]}
ov = CU["pleno_mas_menos_25"]; q = [1 / ov["mas"], 1 / ov["menos"]]; pleno["mercado_over25"] = round(q[0] / sum(q), 4)
pleno["marcador_mesa"] = max(pleno["cats"], key=pleno["cats"].get)
for k in ("publico", "marcador", "resultado", "datos"):
    if k in prev.get("pleno", {}): pleno[k] = prev["pleno"][k]
top = sorted(pleno["cats"].items(), key=lambda kv: -kv[1])
print(f"15 Pleno {PLENO[1]:20s} mesa {100*pr['p'][0]:4.1f}/{100*pr['p'][1]:4.1f}/{100*pr['p'][2]:4.1f} xG {lam:.2f}-{mu:.2f}; marcadores mesa: "
      + ", ".join(f"{k} {100*v:.1f}" for k, v in top[:4]))
probs = [r["p"] for r in rows]
out = {k: v for k, v in prev.items() if k in ("pendientes", "boleto_mesa", "publico")}
out.update({"jornada": 30, "fechas": "15-17/12/2026", "tipo": "Copa del Rey dieciseisavos (11, cuenta la prórroga) + Conference League (3); Pleno Ajax–Getafe",
            "cierre": "martes 15/12 21:00 pen. (quiniela15)", "primer_partido": "mar 15/12 21:00 pen. (20:00 de Carlos)",
            "definitivo": "mar 15/12 18:45 pen. (17:45 de Carlos)", "ultimo_partido": "2026-12-17", "bote": None,
            "estado": "Provisional (domingo 13/12)", "presupuesto": 18,
            "lista": "quiniela15.com 13/12/2026 21:00 UTC (B), horarios SofaScore (B); falta la A de LAE",
            "datos_modelo": {"fichero": f"euro_j24.json + {len(EX)} resultados", "huecos": "8 modestos de Copa sin datos (histórico de Copa por tramos)"},
            "partidos": rows, "pleno": pleno,
            "empates": {"x_esperadas": round(sum(p[1] for p in probs), 2), "p_ninguna_x": round(float(np.prod([1 - p[1] for p in probs])), 4)}})
json.dump(out, open(OUTF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("X esperadas", out["empates"])
