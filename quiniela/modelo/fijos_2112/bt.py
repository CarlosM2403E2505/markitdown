"""Reparto de los fijos en 24 sencillas sin reducida (Carlos 21/12/2026). Bloques reales de 14 partidos con cuota de cierre
(football-data, B), dos mitades. Uso: python3 modelo/fijos_2112/bt.py CARPETA_CSV"""
import sys, json, math, os
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, 'herramientas')
import boleto_r17 as br, reparto as rp
S = "1X2"; SIM = 1500
br.columnas_ordenadas = lambda P, top=None: br.top24(P, top or 10**6).astype(np.int8)  # solo ≤ 4 cambios: mismas columnas (R10), mucho más rápido

ARMS = {  # nombre: (tipo, R21, columnas sin cada fijo, tope R18)
 "R1 + 15 top (R17)": ("red",), "24 top por probabilidad, sin reglas": ("top",),
 "24 R18+R21, fijos en todas": ("s", True, 0, .6), "24 R18+R21, fijo falta en 1": ("s", True, 1, .6),
 "24 R18+R21, fijo falta en 3": ("s", True, 3, .6), "24 R18+R21, fijo falta en 5": ("s", True, 5, .6),
 "24 sin R18 ni R21, ningún signo en las 24 (R23)": ("s", False, 1, .6),
 "24 repartidas, tope 20 de 24 (R24)": ("rep", 20), "24 repartidas, tope 21 de 24 (R24)": ("rep", 21)}
if os.environ.get("ARMS"): ARMS = {k: v for j, (k, v) in enumerate(ARMS.items()) if str(j) in os.environ["ARMS"].split(",")}

def cols_de(P, arm):
    t = arm[0]
    if t == "top": return [''.join(S[v] for v in r) for r in br.top24(P)]
    if t == "rep": return rp.reparto(P, tope=arm[1], sims=6000)["columnas"]
    if t == "red":
        b = br.boleto(P, 1)["reducida"]; return b + [c for c in (''.join(S[v] for v in r) for r in br.top24(P, 40)) if c not in b][:15]
    return br.sencillas(P, 24, x4=arm[1], r18=arm[1], min_fijo=arm[2], frac=arm[3], arranques=3)["columnas"]

def uno(a):
    k, P, y = a; P = np.array(P); rng = np.random.default_rng(k); r = {}
    Y = (rng.random((SIM, 14))[:, :, None] > np.cumsum(P, 1)[None, :, :2]).sum(2).astype(np.int8)
    for n, arm in ARMS.items():
        c = cols_de(P, arm); C = np.array([[S.index(v) for v in x] for x in c], dtype=np.int8)
        h = (C == np.array(y)).sum(1); hs = np.zeros(SIM, np.int8)
        for q in C: hs = np.maximum(hs, (Y == q).sum(1))
        u = np.unique(C, axis=0); p14 = P[np.arange(14), u].prod(1).sum()
        f = P.argmax(1); fij = P.max(1) >= .62
        comunes = int(sum(fij[i] and (C[:, i] == f[i]).all() for i in range(14)))
        r[n] = [int(h.max()), p14, *[(hs >= t).mean() for t in (10, 11, 12, 13)], comunes, int((h >= 10).sum()), len(u)]
    return r

if __name__ == "__main__":
    sys.argv = [sys.argv[0], sys.argv[1]]
    exec(open('modelo/autopsia_j28_martes.py').read().split('# ---------- B')[0])
    blo = [(k, [m[2] for m in M[k:k+14]], [m[3] for m in M[k:k+14]]) for k in range(0, n-13, 14)][::int(os.environ.get("CADA", 1))]
    with Pool(4) as p: R = p.map(uno, blo, chunksize=20)
    nb = len(R); A = {"bloques": nb, "partidos": n, "desde": M[0][0][:10], "hasta": M[-1][0][:10]}
    print(A)
    for a in ARMS:
        A[a] = {}
        for nm, sl in (("todas", slice(0, nb)), ("mitad1", slice(0, nb//2)), ("mitad2", slice(nb//2, nb))):
            x = np.array([r[a] for r in R[sl]], float); g = x.mean(0)
            A[a][nm] = {**{f"real>={t}": round(float(100*(x[:, 0] >= t).mean()), 2) for t in (10, 11, 12, 13)}, "real_mejor": round(float(x[:, 0].mean()), 3), "real14": int((x[:, 0] >= 14).sum()),
              "P14": round(100*float(g[1]), 4), **{f"P>={t}": round(100*float(g[2+j]), 3) for j, t in enumerate((10, 11, 12, 13))}, "fijos_en_todas": round(float(g[6]), 2), "cols>=10": round(float(g[7]), 2), "distintas": round(float(g[8]), 2)}
        v = A[a]; print(a)
        for m in v: print("  %-7s"%m, v[m])
    json.dump(A, open(os.environ.get('SALIDA', 'datos/fijos_2112.json'), 'w'), ensure_ascii=False, indent=1)
