"""X en Segunda y R10 frente a lo real (7/12/2026). football-data.co.uk (B) 2019/20-2025/26, cuota media de cierre sin margen (Shin).
1) Calibración de la X por división y por tramo de P(X): ¿salen más X de las que dan las casas? Mitades por fecha.
2) R10 limita cada sencilla a ≤ X esperadas de la jornada (redondeo hacia arriba, mínimo 3). ¿Cuántas X salen de verdad
   en un bloque de 14 (8 Primera + 6 Segunda) frente a ese tope? Y J23-J27: X por columna frente a X reales.
Uso (desde quiniela/): python3 modelo/caida_columnas/x_segunda_r10.py → datos/caida_columnas_x.json"""
import json, math, os, sys
import numpy as np
Q = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = open(os.path.join(Q, "modelo", "caida_columnas", "backtest_estructuras.py"), encoding="utf-8").read()
src = src.split("PASO = int")[0].replace("import reglas_mesa as rm, boletos_oficiales as bo", "").split("rm.N_OPT")[0] + src[src.index("def shin"):src.index("PASO = int")]
ns = {"__file__": os.path.join(Q, "modelo", "caida_columnas", "backtest_estructuras.py")}; exec(src, ns)
filas, bloques = ns["filas"], ns["bloques"]
out = {"fuente": "football-data.co.uk (B), cierre medio sin margen (Shin), 2019/20-2025/26", "calibracion_x": {}}
for div in ("SP1", "SP2"):
    xs = sorted(x for (s, d), v in filas.items() if d == div for x in v); n = len(xs); out["calibracion_x"][div] = {}
    for nom, sub in (("todas", xs), ("1.ª mitad", xs[:n // 2]), ("2.ª mitad", xs[n // 2:])):
        px = np.array([x[1][1] for x in sub]); y = np.array([x[2] for x in sub])
        out["calibracion_x"][div][nom] = {"partidos": len(sub), "X_esperada_%": round(100 * px.mean(), 1), "X_real_%": round(100 * (y == 1).mean(), 1),
            "fav_esperado_%": round(100 * np.mean([max(x[1]) for x in sub]), 1), "fav_real_%": round(100 * np.mean([int(np.argmax(x[1])) == x[2] for x in sub]), 1)}
    px = np.array([x[1][1] for x in xs]); y = np.array([x[2] for x in xs]); tr = {}
    for lo, hi in ((0, .24), (.24, .27), (.27, .30), (.30, .40)):
        m = (px >= lo) & (px < hi)
        if m.sum(): tr[f"P(X) {int(lo*100)}-{int(hi*100)} %"] = {"n": int(m.sum()), "esperada": round(100 * px[m].mean(), 1), "real": round(100 * (y[m] == 1).mean(), 1)}
    out["calibracion_x"][div]["por_tramo"] = tr
# R10 frente a lo real en bloques de 14
tope = []; reales = []; esper = []
for _, probs, real in bloques:
    e = sum(p[1] for p in probs); esper.append(e); tope.append(max(3, math.ceil(e - 1e-9))); reales.append(int((real == 1).sum()))
tope, reales, esper = map(np.array, (tope, reales, esper))
out["r10_bloques"] = {"bloques": len(bloques), "X_esperadas_media": round(float(esper.mean()), 2), "X_reales_media": round(float(reales.mean()), 2),
    "tope_R10_medio": round(float(tope.mean()), 2), "%_bloques_con_mas_X_que_el_tope": round(100 * float((reales > tope).mean()), 1),
    "distribucion_X_reales": {int(k): int((reales == k).sum()) for k in range(0, int(reales.max()) + 1)}}
# J23-J27: X por columna jugada frente a X reales
jr = json.load(open(os.path.join(Q, "datos", "caida_columnas_jornadas.json"), encoding="utf-8"))
out["jornadas"] = {j: {"X_esperadas": v["x"]["esperadas"], "X_reales": v["x"]["reales"], "X_por_columna": v["x"]["x_por_columna_media"]} for j, v in jr.items()}
json.dump(out, open(os.path.join(Q, "datos", "caida_columnas_x.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
