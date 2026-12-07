"""Parte B (Carlos 7/12/2026): ¿otra estructura de 18 € (solo reducidas LAE + sencillas) daría más P(≥10), P(≥12) o P(≥13)?
Bloques de 14 partidos reales (8 de Primera + 6 de Segunda, en orden de fecha, misma temporada), football-data.co.uk (B),
2019/20-2025/26. Probabilidad = cuota media de cierre sin margen (Shin, R12a), como la P de las casas que usa R5b.
Cada estructura se construye con esa P (antes del partido) y se cuenta la mejor columna contra el resultado real.
También la P esperada (simulación). Mitades: bloques por fecha (1.ª mitad / 2.ª mitad).
Uso (desde quiniela/): python3 modelo/caida_columnas/backtest_estructuras.py → datos/caida_columnas_backtest.json"""
import csv, glob, inspect, json, os, sys, time
import numpy as np
Q = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(Q, "herramientas")); sys.path.insert(0, os.path.join(Q, "modelo"))
import reglas_mesa as rm, boletos_oficiales as bo
rm.N_OPT, rm.N_EXTRA, rm.N_CANDIDATAS = int(os.environ.get("NOPT", 3000)), 800, 600
bo.CODIGOS = {"R1": bo.ternario42(), "R2": bo.hamming74(), "R3": bo.codigo_cubridor(3, 3)}
src = inspect.getsource(rm.optimizadas).replace("def optimizadas(", "def optimizadas_u(UMBRAL, ").replace(">= 13", ">= UMBRAL")
exec(src, rm.__dict__); opt_u = rm.optimizadas_u

def shin(c):
    q = [1 / v for v in c]; S = sum(q)
    if S <= 1.0001: return [v / S for v in q]
    g = lambda z: [((z * z + 4 * (1 - z) * v * v / S) ** .5 - z) / (2 * (1 - z)) for v in q]
    lo, hi = 0.0, 0.4
    for _ in range(60):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if sum(g(mid)) > 1 else (lo, mid)
    p = g((lo + hi) / 2); z = sum(p); return [v / z for v in p]
def fl(r, k):
    try: v = float(r[k]); return v if v > 1 else None
    except (KeyError, ValueError, TypeError): return None
filas = {}
for fn in sorted(glob.glob(os.path.join(Q, "datos", "cuotas_movimiento", "*.csv"))):
    div, s = os.path.basename(fn)[:3], os.path.basename(fn)[4:8]
    for r in csv.DictReader(open(fn, encoding="latin-1")):
        try: hg, ag = int(r["FTHG"]), int(r["FTAG"])
        except (KeyError, ValueError): continue
        o = [fl(r, k) for k in ("AvgCH", "AvgCD", "AvgCA")]
        if None in o: o = [fl(r, k) for k in ("B365CH", "B365CD", "B365CA")]
        if None in o: o = [fl(r, k) for k in ("AvgH", "AvgD", "AvgA")]
        if None in o: continue
        d = r["Date"].split("/"); d = f"{'20' + d[2] if len(d[2]) == 2 else d[2]}-{d[1]}-{d[0]}"
        filas.setdefault((s, div), []).append((d, shin(o), 0 if hg > ag else 1 if hg == ag else 2))
bloques = []
for s in sorted({k[0] for k in filas}):
    a = sorted(filas.get((s, "SP1"), [])); b = sorted(filas.get((s, "SP2"), []))
    for k in range(min(len(a) // 8, len(b) // 6)):
        bl = a[8 * k:8 * k + 8] + b[6 * k:6 * k + 6]
        bloques.append((max(x[0] for x in bl), [x[1] for x in bl], np.array([x[2] for x in bl])))
bloques.sort(key=lambda x: x[0])
PASO = int(os.environ.get("PASO", 1)); bloques = bloques[::PASO]

def r1(p): return bo.candidatos(p, 0, 4, "R1", set())[3]
def r2(p): return bo.candidatos(p, 7, 0, "R2", set())[3]
def r3(p):  # rápido: triples en los 3 más abiertos, dobles (dos signos más probables) en los 3 siguientes
    o = sorted(range(14), key=lambda i: max(p[i])); tri = o[:3]
    d = {i: "".join(bo.S[s] for s in sorted(range(3), key=lambda s: -p[i][s])[:2]) for i in o[3:6]}
    return bo.columnas(p, d, tri, "R3")
EST = {
    "E0 Mesa actual: Reducida 1 + 15 sencillas a por 13 (R3+R10)": lambda p, Y: (lambda c: c + opt_u(13, p, 15, Y, ya=c))(r1(p)),
    "E1 Reducida 1 + 15 sencillas a por 12": lambda p, Y: (lambda c: c + opt_u(12, p, 15, Y, ya=c))(r1(p)),
    "E2 Reducida 1 + 15 sencillas a por 11": lambda p, Y: (lambda c: c + opt_u(11, p, 15, Y, ya=c))(r1(p)),
    "E3 Reducida 2 + 8 sencillas a por 13": lambda p, Y: (lambda c: c + opt_u(13, p, 8, Y, ya=c))(r2(p)),
    "E4 Reducida 2 + 8 sencillas a por 12": lambda p, Y: (lambda c: c + opt_u(12, p, 8, Y, ya=c))(r2(p)),
    "E5 Reducida 3 oficial (3 dobles + 3 triples)": lambda p, Y: r3(p),
    "E6 Reducida 1 + 7 a por 13 + 8 a por 11": lambda p, Y: (lambda c: (lambda c2: c2 + opt_u(11, p, 8, Y, ya=c2))(c + opt_u(13, p, 7, Y, ya=c)))(r1(p)),
}
def uno(b):
    fecha, probs, real = bloques[b]
    Y = rm.muestras(probs, rm.N_OPT, semilla=7); Ye = rm.muestras(probs, 6000, semilla=24); r, e = {}, {}
    for k, fn in EST.items():
        cols = fn(probs, Y); assert len(cols) <= 24, (k, len(cols))
        C = rm.a_idx(cols); r[k] = int((C == real).sum(axis=1).max())
        H = np.zeros(len(Ye), dtype=np.int8)
        for i in range(0, len(C), 8): H = np.maximum(H, (Ye[:, None, :] == C[None, i:i + 8]).sum(axis=2).max(axis=1))
        e[k] = [float((H >= t).mean()) for t in (10, 11, 12, 13)] + [sum(rm.pcol(probs, c) for c in set(cols))]
    print(b, fecha, file=sys.stderr, flush=True)
    return r, e
SEL = os.environ.get("SEL")
if SEL: EST = {k: v for k, v in EST.items() if k.split()[0] in SEL.split(",")}
from multiprocessing import Pool
with Pool(int(os.environ.get("PROC", 4))) as pool: todo = pool.map(uno, range(len(bloques)), chunksize=1)
res = {k: [t[0][k] for t in todo] for k in EST}; esp = {k: [t[1][k] for t in todo] for k in EST}
n = len(bloques); mitades = {"todas": slice(0, n), "1.ª mitad": slice(0, n // 2), "2.ª mitad": slice(n // 2, n)}
out = {"bloques": n, "desde": bloques[0][0], "hasta": bloques[-1][0], "fuente": "football-data.co.uk (B), cuota media de cierre sin margen (Shin)", "estructuras": {}}
for k in EST:
    r = np.array(res[k]); e = np.array(esp[k]); out["estructuras"][k] = {}
    for m, sl in mitades.items():
        out["estructuras"][k][m] = {"real_%>=10": round(100 * float((r[sl] >= 10).mean()), 1), "real_%>=11": round(100 * float((r[sl] >= 11).mean()), 1),
            "real_%>=12": round(100 * float((r[sl] >= 12).mean()), 2), "real_%>=13": round(100 * float((r[sl] >= 13).mean()), 2),
            "esperado_%>=10": round(100 * float(e[sl, 0].mean()), 1), "esperado_%>=11": round(100 * float(e[sl, 1].mean()), 1),
            "esperado_%>=12": round(100 * float(e[sl, 2].mean()), 2), "esperado_%>=13": round(100 * float(e[sl, 3].mean()), 3), "esperado_%14": round(100 * float(e[sl, 4].mean()), 4),
            "media_mejor": round(float(r[sl].mean()), 2)}
out["n_opt"] = rm.N_OPT
json.dump(out, open(os.path.join(Q, "datos", os.environ.get("SALIDA", "caida_columnas_backtest.json")), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
