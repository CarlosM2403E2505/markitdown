#!/usr/bin/env python3
"""J33 (2-4/1/2027): 9 Primera + 5 Segunda; Pleno Espanyol–Barcelona. Primer partido sáb 2/1 14:00 pen. (13:00 de Carlos).
Mesa: euro_model (ajustes de j29_run: X ×1,08 y +0,07 campo en Primera, T de afinado, EURO_F 1,12, R9) con los resultados 2026-27 de
football-data SP1/SP2 (hasta 21/12). Boleto: R5b casas (media de casas de OddsPortal, Shin) + R11/R12b/R19 en reglas_mesa (R20 quitada el 1/1/2027).
Uso (desde quiniela/): python3 modelo/j33_run.py [jornadas/j33/cuotas_X.json]. Conserva boleto_mesa, resultado y apertura."""
import csv, glob, importlib.util, json, math, os, sys
from datetime import date, timedelta
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); Q = os.path.dirname(H); J = os.path.join(Q, "jornadas", "j33")
def imp(n, f):
    s = importlib.util.spec_from_file_location(n, os.path.join(H, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
em = imp("em", "euro_model.py"); j16 = imp("j16", "j16_run.py"); af = imp("af", "afinado.py")
REF = date(2027, 1, 2); EURO_F = 1.12; DRAW = {"es.1": 1.08, "es.2": 1.00}
F = [(1, "Rayo – Atlético", "rayo vallecano", "atletico", "es.1", "sáb 2/1 14:00"), (2, "Levante – Valencia", "levante", "valencia", "es.1", "sáb 2/1 16:15"),
     (3, "Real Sociedad – Osasuna", "real sociedad", "osasuna", "es.1", "sáb 2/1 18:30"), (4, "Villarreal – Sevilla", "villarreal", "sevilla", "es.1", "dom 3/1 14:00"),
     (5, "Real Madrid – Getafe", "real madrid", "getafe", "es.1", "dom 3/1 16:15"), (6, "Málaga – Elche", "malaga", "elche", "es.1", "dom 3/1 18:30"),
     (7, "Racing – Athletic", "racing santander", "athletic bilbao", "es.1", "dom 3/1 18:30"), (8, "Celta – Deportivo", "celta", "deportivo coruna", "es.1", "dom 3/1 21:00"),
     (9, "Betis – Alavés", "betis", "deportivo alaves", "es.1", "lun 4/1 21:00"), (10, "Girona – Sabadell", "girona", "sabadell", "es.2", "sáb 2/1 16:15"),
     (11, "Valladolid – Burgos", "real valladolid", "burgos", "es.2", "sáb 2/1 18:30"), (12, "Granada – Almería", "granada", "almeria", "es.2", "sáb 2/1 21:00"),
     (13, "Las Palmas – Tenerife", "las palmas", "tenerife", "es.2", "dom 3/1 18:30"), (14, "Oviedo – Castellón", "real oviedo", "castellon", "es.2", "dom 3/1 18:30"),
     (15, "Espanyol – Barcelona", "espanyol barcelona", "barcelona", "es.1", "sáb 2/1 21:00")]
AL = {"alaves": "deportivo alaves", "ath bilbao": "athletic bilbao", "ath madrid": "atletico", "espanol": "espanyol barcelona", "la coruna": "deportivo coruna",
      "santander": "racing santander", "sociedad": "real sociedad", "vallecano": "rayo vallecano", "ceuta": "ad ceuta", "celta b": "celta fortuna", "oviedo": "real oviedo",
      "sociedad b": "real sociedad b", "sp gijon": "sporting gijon", "valladolid": "real valladolid"}
base = json.load(open(os.path.join(Q, "datos", "euro_j24.json")))["matches"]
viejos = {t for m in base if m["competition"] in ("es.1:2026-27", "es.2:2026-27") for t in (m["home"], m["away"])}
ms = [m for m in base if m["competition"] not in ("es.1:2026-27", "es.2:2026-27")]
for f, c in (("SP1", "es.1"), ("SP2", "es.2")):
    for r in csv.DictReader(open(os.path.join(Q, "datos", "esp", f + "_2627.csv"), encoding="utf-8-sig")):
        if not r["FTR"]: continue
        d, m, a = r["Date"].split("/"); n = lambda t: AL.get(t.lower(), t.lower())
        ms.append({"home": n(r["HomeTeam"]), "away": n(r["AwayTeam"]), "date": f"{a}-{m}-{d}", "hg": int(r["FTHG"]), "ag": int(r["FTAG"]), "competition": c + ":2026-27", "fuente": "football-data"})
nuevos = {m["home"] for m in ms if m["competition"] in ("es.1:2026-27", "es.2:2026-27")}
assert nuevos == viejos, (nuevos - viejos, viejos - nuevos)
assert all(h in nuevos and a in nuevos for _, _, h, a, _, _ in F)
lo = (REF - timedelta(days=120)).isoformat()
europa = {t for m in ms if m["competition"].startswith("uefa.") and lo <= m["date"] < REF.isoformat() for t in (m["home"], m["away"])}
def forma(t, comp):
    xs = sorted((m for m in ms if m["competition"] == comp + ":2026-27" and t in (m["home"], m["away"])), key=lambda m: m["date"])[-5:]
    return sum(3 if (m["hg"] - m["ag"]) * (1 if m["home"] == t else -1) > 0 else 1 if m["hg"] == m["ag"] else 0 for m in xs)
mod = em.EuroPoisson(xi=0.0015, ridge=10, scale=1.05, blend=0.2, hier=True).fit(ms, ref_date=REF)
def shin(c):
    q = [1 / v for v in c]; S = sum(q)
    if S <= 1.0001: return [v / S for v in q]
    g = lambda z: [((z * z + 4 * (1 - z) * v * v / S) ** .5 - z) / (2 * (1 - z)) for v in q]
    a, b = 0.0, 0.4
    for _ in range(60):
        k = (a + b) / 2; a, b = (k, b) if sum(g(k)) > 1 else (a, k)
    p = g(a); z = sum(p); return [v / z for v in p]
def r9(p, m, t=0.08):
    q = list(p)
    for _ in range(50):
        q = [min(max(v, c - t), c + t) for v, c in zip(q, m)]; z = sum(q); q = [v / z for v in q]
        if all(abs(v - c) <= t + 1e-6 for v, c in zip(q, m)): break
    return [round(float(v), 4) for v in q]
cf = sys.argv[1] if len(sys.argv) > 1 else sorted(glob.glob(os.path.join(J, "cuotas_*.json")))[-1]
CU = json.load(open(cf, encoding="utf-8")); MM = CU.get("mas_menos_25", {}); R19 = CU.get("r19", {})
OUT = os.path.join(J, "j33.json"); prev = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"partidos": [], "pleno": {}}
pv = {x["n"]: x for x in prev["partidos"]}; pv[15] = prev["pleno"]; rows = []
for n, lab, h, a, comp, hora in F:
    lam, mu = mod.rates(h, a); notas = []
    if comp == "es.1":
        lam, mu = lam * math.exp(0.07), mu * math.exp(-0.07)
        if h in europa and a not in europa: lam *= EURO_F; notas.append("EURO_F local")
        if a in europa and h not in europa: mu *= EURO_F; notas.append("EURO_F visitante")
    p, cats, mk = j16.finish(lam, mu, mod.emp, DRAW[comp]); p = af.afinar_comp(p, comp)
    c = np.array([shin(v) for v in CU["casas"][str(n)].values()]); m = c.mean(0); m = [round(float(v), 4) for v in m / m.sum()]
    r = {"n": n, "partido": lab, "hora": hora, "competicion": "Primera" if comp == "es.1" else "Segunda", "notas": notas, "p_modelo": [round(float(v), 4) for v in p], "p": r9(p, m),
         "xg": [round(float(lam), 3), round(float(mu), 3)], "fuente_p": "euro_model + football-data 2026-27, R9 ±8", "forma_favorito": forma(h if m[0] >= m[2] else a, comp),
         "mercado": m, "mercado_fuente": f"OddsPortal, media de {len(c)} casas (Shin) " + CU["leido_el"], "mercado_apertura": pv.get(n, {}).get("mercado_apertura", m),
         "mk": {k: round(float(v), 4) for k, v in mk.items()}}
    for k in ("resultado", "marcador", "resultado_pleno"):
        if k in pv.get(n, {}): r[k] = pv[n][k]
    if n < 15: r["publico"] = CU["publico_lae"][n - 1]
    if str(n) in MM:
        q = [1 / v for v in MM[str(n)]]; r["menos25"] = round(q[1] / sum(q), 4)
    if str(n) in R19: r["r19"] = R19[str(n)]
    if n == 15:
        l2 = lambda v: "M" if v == 3 else str(v)
        r.update(lambda_local=round(float(lam), 3), lambda_visitante=round(float(mu), 3), factor_x=1.08, cats={f"{l2(x)}-{l2(y)}": round(float(v), 4) for (x, y), v in cats.items()})
        r["marcador_mesa"] = max(r["cats"], key=r["cats"].get); r["mercado_over25"] = round(1 - r["menos25"], 4)
    rows.append(r)
    print(f"{n:2d} {lab:26s} modelo {'/'.join(f'{100*v:.0f}' for v in p)}  mesa {'/'.join(f'{100*v:.0f}' for v in r['p'])}  casas {'/'.join(f'{100*v:.1f}' for v in m)} forma {r['forma_favorito']} {notas}")
pl = rows.pop(); xs = [r["mercado"][1] for r in rows]; out = dict(prev)
out.update({"jornada": 33, "fechas": "2-4/1/2027", "tipo": "Liga: 9 Primera + 5 Segunda; Pleno Espanyol–Barcelona", "cierre": "sábado 2/1 14:00 pen. (13:00 de Carlos)", "primer_partido": "sáb 2/1 14:00 pen.",
    "definitivo": "sáb 2/1 11:45 pen. (10:45 de Carlos)", "ultimo_partido": "2027-01-04", "bote": 1100000, "estado": "Provisional (" + CU["leido_el"] + ")", "presupuesto": 18,
    "lista": "quiniela15.com (B), cruzada con OddsPortal y futbolfantasy; LAE bloquea la lectura directa", "datos_modelo": {"fichero": "euro_j24.json + football-data SP1/SP2 hasta 21/12"},
    "partidos": rows, "pleno": pl, "empates": {"x_esperadas": round(sum(xs), 2), "p_ninguna_x": round(float(np.prod([1 - v for v in xs])), 4)}})
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(out["empates"])
