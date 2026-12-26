#!/usr/bin/env python3
"""J32 (26-27/12/2026): 9 Premier League + 5 Premiership escocesa; Pleno Crystal Palace–Arsenal. Primer partido sáb 26/12 13:30 pen.
Mesa: euro_model + resultados 2026-27 de football-data (hasta 21/12), X ×1,00, T 1,05. Boleto: R5b casas (media de casas de OddsPortal, Shin).
R12b, R19 y R20 (medidas en España) NO se aplican: en Premier y Premiership no se repiten (modelo/medir_premier_escocia_2112.py, 5.694 partidos).
Uso: python3 modelo/j32_run.py [cuotas.json]   (desde quiniela/). Conserva boleto_mesa, publico, resultado y apertura del JSON anterior."""
import csv, importlib.util, json, os, sys
from datetime import date
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); Q = os.path.dirname(H); J = os.path.join(Q, "jornadas", "j32")
def imp(n, f):
    s = importlib.util.spec_from_file_location(n, os.path.join(H, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
em = imp("em", "euro_model.py"); j16 = imp("j16", "j16_run.py"); af = imp("af", "afinado.py")
REF = date(2026, 12, 26)
F = [(1, "Aston Villa – Leeds", "aston villa", "leeds united", "sáb 26/12 13:30"), (2, "Everton – Sunderland", "everton", "sunderland", "sáb 26/12 16:00"),
     (3, "Fulham – Brighton", "fulham", "brighton hove albion", "sáb 26/12 16:00"), (4, "Ipswich – Brentford", "ipswich town", "brentford", "sáb 26/12 16:00"),
     (5, "Tottenham – Bournemouth", "tottenham", "bournemouth", "sáb 26/12 16:00"), (6, "Hull – Liverpool", "hull city", "liverpool", "sáb 26/12 18:30"),
     (7, "Newcastle – Manchester City", "newcastle", "man city", "sáb 26/12 21:00"), (8, "Coventry – Chelsea", "coventry city", "chelsea", "dom 27/12 15:00"),
     (9, "Manchester United – Nottingham Forest", "man united", "nottingham forest", "dom 27/12 17:30"), (10, "Celtic – Motherwell", "celtic", "motherwell", "sáb 26/12 16:00"),
     (11, "Dundee FC – St Mirren", "dundee", "st mirren", "sáb 26/12 16:00"), (12, "Falkirk – Dundee United", "falkirk", "dundee united", "sáb 26/12 16:00"),
     (13, "St Johnstone – Aberdeen", "saint johnstone", "aberdeen", "sáb 26/12 16:00"), (14, "Kilmarnock – Rangers", "kilmarnock", "rangers", "sáb 26/12 18:45"),
     (15, "Crystal Palace – Arsenal", "crystal palace", "arsenal", "dom 27/12 20:00")]
AL = {"brighton": "brighton hove albion", "coventry": "coventry city", "hull": "hull city", "ipswich": "ipswich town", "leeds": "leeds united",
      "nott'm forest": "nottingham forest", "hearts": "heart of midlothian", "st johnstone": "saint johnstone"}
ms = [m for m in json.load(open(os.path.join(Q, "datos", "euro_j24.json")))["matches"] if m["competition"] not in ("en.1:2026-27", "sco.1:2026-27")]
for f, c in (("E0", "en.1"), ("SC0", "sco.1")):
    for r in csv.DictReader(open(os.path.join(Q, "datos", "ing_esc", f + "_2627.csv"), encoding="utf-8-sig")):
        if not r["FTR"]: continue
        d, m, a = r["Date"].split("/"); n = lambda t: AL.get(t.lower(), t.lower())
        ms.append({"home": n(r["HomeTeam"]), "away": n(r["AwayTeam"]), "date": f"{a}-{m}-{d}", "hg": int(r["FTHG"]), "ag": int(r["FTAG"]), "competition": c + ":2026-27", "fuente": "football-data"})
eq = {m["home"] for m in ms if m["competition"] in ("en.1:2026-27", "sco.1:2026-27")}
assert all(h in eq and a in eq for _, _, h, a, _ in F)
mod = em.EuroPoisson(xi=0.0015, ridge=10, scale=1.05, blend=0.2, hier=True).fit(ms, ref_date=REF)

def shin(c):
    q = [1 / v for v in c]; S = sum(q)
    if S <= 1.0001: return [v / S for v in q]
    g = lambda z: [((z * z + 4 * (1 - z) * v * v / S) ** .5 - z) / (2 * (1 - z)) for v in q]
    lo, hi = 0.0, 0.4
    for _ in range(60):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if sum(g(k)) > 1 else (lo, k)
    p = g(lo); z = sum(p); return [v / z for v in p]
cf = sys.argv[1] if len(sys.argv) > 1 else os.path.join(J, "cuotas_2112_2335.json")
CU = json.load(open(cf, encoding="utf-8")); OUT = os.path.join(J, "j32.json")
prev = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"partidos": [], "pleno": {}}
pv = {x["n"]: x for x in prev["partidos"]}; pv[15] = prev["pleno"]
rows = []
for n, lab, h, a, hora in F:
    lam, mu = mod.rates(h, a); p, cats, mk = j16.finish(lam, mu, mod.emp, 1.00); p = af.afinar_comp(p, "x")
    c = np.array([shin(v) for v in CU["casas"][str(n)].values()]); m = c.mean(0); m = [round(float(v), 4) for v in m / m.sum()]
    r = {"n": n, "partido": lab, "hora": hora, "competicion": "Premiership" if 10 <= n <= 14 else "Premier League", "notas": [], "p": [round(float(v), 4) for v in p],
         "xg": [round(float(lam), 3), round(float(mu), 3)], "fuente_p": "euro_model + football-data 2026-27 (X ×1,00, T 1,05)", "mercado": m,
         "mercado_fuente": f"OddsPortal, media de {len(c)} casas (Shin) " + CU["leido_el"], "mercado_apertura": pv.get(n, {}).get("mercado_apertura", m),
         "mk": {k: round(float(v), 4) for k, v in mk.items()}}
    for k in ("publico", "resultado", "marcador", "datos"):
        if k in pv.get(n, {}): r[k] = pv[n][k]
    if n == 15:
        l2 = lambda v: "M" if v == 3 else str(v)
        r.update(lambda_local=round(float(lam), 3), lambda_visitante=round(float(mu), 3), factor_x=1.0, cats={f"{l2(x)}-{l2(y)}": round(float(v), 4) for (x, y), v in cats.items()})
        r["marcador_mesa"] = max(r["cats"], key=r["cats"].get); o = CU["pleno_mas_menos_25"]; q = [1 / o["mas"], 1 / o["menos"]]; r["mercado_over25"] = round(q[0] / sum(q), 4)
    rows.append(r)
    print(f"{n:2d} {lab:40s} mesa {'/'.join(f'{100*v:.0f}' for v in p)}  casas {'/'.join(f'{100*v:.1f}' for v in m)}")
pl = rows.pop(); out = dict(prev); xs = [r["mercado"][1] for r in rows]
out.update({"jornada": 32, "fechas": "26-27/12/2026", "tipo": "Premier League (9) + Premiership escocesa (5); Pleno Crystal Palace–Arsenal", "cierre": "sábado 26/12 13:30 pen. (12:30 de Carlos)",
    "primer_partido": "sáb 26/12 13:30 pen.", "definitivo": "sáb 26/12 11:15 pen. (10:15 de Carlos)", "ultimo_partido": "2026-12-27", "bote": None, "estado": "Definitivo (sáb 26/12 10:10 pen.)", "presupuesto": 18,
    "lista": "quiniela15.com y pronosticosfiablesquiniela.es (B), horas cruzadas con OddsPortal; LAE bloquea la lectura directa", "datos_modelo": {"fichero": "euro_j24.json + football-data E0/SC0 hasta 21/12"},
    "partidos": rows, "pleno": pl, "empates": {"x_esperadas": round(sum(xs), 2), "p_ninguna_x": round(float(np.prod([1 - v for v in xs])), 4)}})
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(out["empates"])
