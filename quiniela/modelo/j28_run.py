#!/usr/bin/env python3
"""J28 (8-10/12/2026, europea: Champions mar-mié, Europa League y Conference jue; Pleno Barcelona–Man City, mar 21:00).
Patrón J24 (UEFA: empates x1,0, T=1,05, afinar 'uefa', sin EURO_F) + mercado de J27 (Shin R12a, R5b). R9 no se aplica en UEFA.
Datos: datos/euro_j24.json (hasta 22/11) + resultados extra de la J27. Cuotas: último jornadas/j28/cuotas_oddsportal_*.json
o bet365 de Chrome (jornadas/j28/chrome_*.json, salvo MERCADO=oddsportal). Bajas A/B: jornadas/j28/bajas.json.
Uso: python3 modelo/j28_run.py  ->  herramientas/reglas_mesa.py jornadas/j28/j28.json --guardar"""
import importlib.util, json, os
from datetime import date
import numpy as np
from scipy.stats import poisson
H = os.path.dirname(os.path.abspath(__file__)); Q = os.path.dirname(H)
def imp(n, f):
    s = importlib.util.spec_from_file_location(n, os.path.join(H, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
em = imp("em", "euro_model.py"); j16 = imp("j16", "j16_run.py"); af = imp("af", "afinado.py"); j27 = None
REF = date(2026, 12, 8)
J = os.path.join(Q, "jornadas", "j28")
FIX = [(1, "Villarreal – Sabah", "villarreal", "sabah", "Champions", "mar 8/12 18:45"),
       (2, "Man United – Leipzig", "man united", "leipzig", "Champions", "mar 8/12 21:00"),
       (3, "Roma – Sporting CP", "roma", "sporting cp", "Champions", "mar 8/12 21:00"),
       (4, "Aston Villa – PSG", "aston villa", "psg", "Champions", "mar 8/12 21:00"),
       (5, "Nápoles – Brujas", "napoli", "brugge", "Champions", "mar 8/12 21:00"),
       (6, "Betis – Como", "betis", "como", "Champions", "mié 9/12 18:45"),
       (7, "Dortmund – Inter", "dortmund", "inter", "Champions", "mié 9/12 21:00"),
       (8, "PSV – Atlético", "psv", "atletico", "Champions", "mié 9/12 21:00"),
       (9, "Liverpool – Oporto", "liverpool", "porto", "Champions", "mié 9/12 21:00"),
       (10, "Lens – Bodø/Glimt", "lens", "bodo glimt", "Champions", "mié 9/12 21:00"),
       (11, "Arsenal – Real Madrid", "arsenal", "real madrid", "Champions", "mié 9/12 21:00"),
       (12, "Marsella – Celta", "marseille", "celta", "Europa League", "jue 10/12 18:45"),
       (13, "Real Sociedad – Torreense", "real sociedad", "torreense", "Europa League", "jue 10/12 21:00"),
       (14, "Getafe – Inter d'Escaldes", "getafe", "inter d escaldes", "Conference League", "jue 10/12 18:45")]
PLENO = (15, "Barcelona – Man City", "barcelona", "man city", "Champions", "mar 8/12 21:00")
AJ = json.load(open(os.path.join(J, "bajas.json"), encoding="utf-8")) if os.path.exists(os.path.join(J, "bajas.json")) else {}
AJ = {int(k): (v["f"], v["txt"]) for k, v in AJ.items() if isinstance(v, dict) and v.get("clase") in ("A", "B")}
ms = json.load(open(os.path.join(Q, "datos", "euro_j24.json")))["matches"]
EX = json.load(open(os.path.join(Q, "jornadas", "j27", "resultados_extra_0312.json"), encoding="utf-8"))["partidos"]
ms += [{"home": h, "away": a, "date": d, "hg": x, "ag": y, "competition": c + ":2026-27", "fuente": "flashscore"} for h, a, d, x, y, c in EX]
mod = em.EuroPoisson(xi=0.0015, ridge=10, scale=1.05, blend=0.2, hier=True).fit(ms, ref_date=REF)
G = np.arange(11)
def sin_margen(c):
    """R12a: margen quitado con Shin (copia de j27_run.py)."""
    q = [1 / v for v in c]; S = sum(q)
    if S <= 1.0001: return [round(v / S, 4) for v in q]
    g = lambda z: [((z * z + 4 * (1 - z) * v * v / S) ** .5 - z) / (2 * (1 - z)) for v in q]
    lo, hi = 0.0, 0.4
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sum(g(mid)) > 1 else (lo, mid)
    p = g((lo + hi) / 2); z = sum(p); return [round(v / z, 4) for v in p]
def forma(t):
    xs = sorted((m for m in ms if m["competition"].endswith(":2026-27") and not m["competition"].startswith("uefa") and t in (m["home"], m["away"])), key=lambda m: m["date"])[-5:]
    pts = sum(3 if g > c else 1 if g == c else 0 for g, c in (((m["hg"], m["ag"]) if m["home"] == t else (m["ag"], m["hg"])) for m in xs))
    return pts if len(xs) == 5 else None
def precio(n, lab, h, a, comp, hora):
    lam, mu = mod.rates(h, a)
    f, txt = AJ.get(n, ([1.0, 1.0], ""))
    lam, mu = lam * f[0], mu * f[1]
    p, cats, mk = j16.finish(lam, mu, mod.emp, 1.0)
    p = af.afinar_comp(p, "uefa")
    M = np.outer(poisson.pmf(G, lam), poisson.pmf(G, mu)); M /= M.sum(); i, j = np.indices(M.shape)
    mk.update({"Menos 3.5": float(M[i + j <= 3].sum()), "Local marca": float(M[i >= 1].sum()), "Visit marca": float(M[j >= 1].sum())})
    fav = h if p[0] >= p[2] else a
    return {"n": n, "partido": lab, "competicion": comp, "hora": hora, "p": [round(v, 4) for v in p], "xg": [round(lam, 3), round(mu, 3)],
            "ajuste": f, "bajas": txt, "n_partidos_datos": [int(mod.ngames[mod.idx[h]]), int(mod.ngames[mod.idx[a]])],
            "forma_favorito": forma(fav), "mk": {k: round(v, 4) for k, v in mk.items()}}, cats, lam, mu
CU = sorted(f for f in os.listdir(J) if f.startswith("cuotas_oddsportal_"))
CU = json.load(open(os.path.join(J, CU[-1]), encoding="utf-8")) if CU else {"cuotas": {}, "fuente": ""}
B365 = sorted(f for f in os.listdir(J) if f.startswith("chrome_"))
B365 = json.load(open(os.path.join(J, B365[-1]), encoding="utf-8")) if B365 else {}
PU = sorted(f for f in os.listdir(J) if f.startswith("publico_"))
PU = json.load(open(os.path.join(J, PU[-1]), encoding="utf-8")) if PU else {"publico": {}}
OUTF = os.path.join(J, "j28.json")
prev = json.load(open(OUTF, encoding="utf-8")) if os.path.exists(OUTF) else {"partidos": []}
pv = {x["n"]: x for x in prev["partidos"]}
def aplicar_mercado(r):
    """R5b: con cuota, el boleto usa la P de las casas sin margen; la P de la mesa (modelo) queda en p_modelo. Sin R9 (UEFA)."""
    k = str(r["n"])
    if k in CU["cuotas"]: r["mercado_oddsportal"] = sin_margen(CU["cuotas"][k])
    if k in B365.get("bet365", {}) and os.environ.get("MERCADO") != "oddsportal":
        r["mercado"], r["mercado_fuente"] = sin_margen(B365["bet365"][k]), B365.get("fuente", "bet365 (Chrome)")
    elif "mercado_oddsportal" in r:
        r["mercado"], r["mercado_fuente"] = r["mercado_oddsportal"], CU["fuente"][:60]
    pub = B365.get("publico_lae", {}).get(k) or PU["publico"].get(k)
    if pub: r["publico"] = pub
rows = []
for fx in FIX:
    r, _, _, _ = precio(*fx)
    for k in ("resultado", "marcador", "mercado_apertura"):
        if k in pv.get(r["n"], {}): r[k] = pv[r["n"]][k]
    aplicar_mercado(r); rows.append(r)
    m = r.get("mercado") or [0, 0, 0]
    print(f"{r['n']:2d} {r['partido']:26s} mesa {100*r['p'][0]:4.1f}/{100*r['p'][1]:4.1f}/{100*r['p'][2]:4.1f}  casas {100*m[0]:4.1f}/{100*m[1]:4.1f}/{100*m[2]:4.1f}  datos {r['n_partidos_datos']} forma {r['forma_favorito']}")
pr, cats, lam, mu = precio(*PLENO); aplicar_mercado(pr)
l2 = lambda v: "M" if v == 3 else str(v)
pleno = {"n": 15, "partido": PLENO[1], "competicion": "Champions", "hora": PLENO[5], "p": pr["p"], "lambda_local": round(lam, 3),
         "lambda_visitante": round(mu, 3), "factor_x": 1.0, "bajas": pr["bajas"], "mk": pr["mk"],
         **{k: pr[k] for k in ("mercado", "mercado_fuente", "mercado_oddsportal") if k in pr},
         "cats": {f"{l2(x)}-{l2(y)}": round(v, 4) for (x, y), v in cats.items()}}
top = sorted(pleno["cats"].items(), key=lambda kv: -kv[1]); pleno["marcador_mesa"] = top[0][0]
if B365.get("pleno_marcador_bet365"): pleno["marcador_correcto_cuotas"] = B365["pleno_marcador_bet365"]
if B365.get("pleno_over25"): pleno["mercado_over25"] = B365["pleno_over25"]
if PU.get("pleno_q15"): pleno["publico_q15"] = PU["pleno_q15"]
for k in ("resultado", "marcador"):
    if k in prev.get("pleno", {}): pleno[k] = prev["pleno"][k]
print(f"15 Pleno {PLENO[1]}: mesa {pr['p']} casas {pr.get('mercado')} · " + ", ".join(f"{k} {100*v:.1f}%" for k, v in top[:5]))
su = []
for r in rows + [pleno]:
    eq = r["partido"].split(" – ")
    su += [(r["mk"]["Local marca"], r["partido"], f"Marca el {eq[0]}"), (r["mk"]["Visit marca"], r["partido"], f"Marca el {eq[1]}")]
vistos, sueltas = set(), []
for p_, par, ap in sorted(su, reverse=True):
    if par not in vistos and len(sueltas) < 5: vistos.add(par); sueltas.append({"partido": par, "apuesta": ap, "p": round(p_, 3)})
probs = [r.get("mercado") or r["p"] for r in rows]
out = {k: v for k, v in prev.items() if k in ("pendientes", "jugado_real")}
out.update({"jornada": 28, "fechas": "8-10/12/2026", "tipo": "Europea (Champions mar-mié, Europa League y Conference jue); Pleno Barcelona–Man City",
            "cierre": "martes 8/12 18:45 (quiniela15)", "primer_partido": "mar 8/12 18:45", "definitivo": "mar 8/12 16:30",
            "estado": "Provisional (sábado 5/12)", "presupuesto": 18,
            "lista": "quiniela15.com/pronostico-quiniela, 5/12/2026 (B); falta confirmar con loteriasyapuestas.es (A)",
            "datos_modelo": {"fichero": f"euro_j24.json + {len(EX)} resultados (J27)", "hasta": "22/11 (+ Liga a 3/12)", "huecos": "UEFA J5 (24-26/11) y ligas extranjeras 23/11-5/12 sin cargar"},
            "publico": {"fuente": PU.get("fuente", ""), "porcentajes": {k: {"lae": v} for k, v in PU["publico"].items()}},
            "partidos": rows, "pleno": pleno, "sueltas": sueltas,
            "empates": {"x_esperadas": round(sum(p[1] for p in probs), 2), "p_ninguna_x": round(float(np.prod([1 - p[1] for p in probs])), 4)}})
json.dump(out, open(OUTF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("X esperadas (casas):", out["empates"])
