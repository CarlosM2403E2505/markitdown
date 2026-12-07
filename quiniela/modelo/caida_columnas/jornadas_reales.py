"""Por qué caen todas las columnas a la vez (Carlos 7/12/2026). Parte A: J23-J27 con lo jugado/definitivo.
Para cada jornada: aciertos reales de cada columna, solape entre columnas, P(≥10/12/13) esperadas con la P de las casas
(sin margen, R5b), percentil del resultado y efecto de la correlación (P(todas <10) real frente a columnas independientes).
Uso (desde quiniela/): python3 modelo/caida_columnas/jornadas_reales.py → datos/caida_columnas_jornadas.json"""
import itertools, json, os, sys
import numpy as np
Q = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = "1X2"
def expandir(signos):
    return ["".join(t) for t in itertools.product(*[signos[str(i)].replace(" ", "") for i in range(1, 15)])]
def oficial_r1(signos):  # Reducida 1 oficial: triples en orden de partido, código ternario
    tri = [i for i in range(1, 15) if len(signos[str(i)].replace(" ", "")) == 3]
    cods = [(a, b, (a + b) % 3, (2 * a + b) % 3) for a in range(3) for b in range(3)]
    base = [signos[str(i)].replace(" ", "") for i in range(1, 15)]
    out = []
    for w in cods:
        c = list(base)
        for k, i in enumerate(tri): c[i - 1] = S[w[k]]
        out.append("".join(c))
    return out
def cargar(j):
    d = json.load(open(os.path.join(Q, "jornadas", f"j{j}", f"j{j}.json"), encoding="utf-8"))
    P = []; real = []
    for p in d["partidos"][:14]:
        pr = p.get("mercado") or p.get("p"); P.append([float(v) for v in pr]); real.append(p.get("resultado"))
    if j == 23:
        jr = d["jugado_real"]; cols = expandir(jr["boleto"]["signos"]) + jr["sencillas"]; fuente = "jugado (fotos de Carlos)"
    elif j == 24:
        jr = d["jugado_real"]; cols = oficial_r1(jr["boleto"]["signos"]) + jr["sencillas"]; fuente = "jugado (Carlos 24/11)"
    else:
        cols = d["boleto_mesa"]["columnas"]; fuente = "definitivo de la mesa (no consta lo sellado)" if j < 27 else "definitivo de la mesa"
    return np.array(P), real, cols, fuente, d.get("boleto_mesa", {}).get("formato", d.get("boleto_jugado", ""))
def sim(P, n, seed=1):
    u = np.random.default_rng(seed).random((n, 14)); c = P.cumsum(axis=1)
    return (u >= c[:, 0]).astype(np.int8) + (u >= c[:, 1]).astype(np.int8)
def idx(cols): return np.array([[S.index(s) for s in c] for c in cols], dtype=np.int8)
out = {}
for j in (23, 24, 25, 26, 27):
    P, real, cols, fuente, formato = cargar(j)
    C = idx(cols); Y = sim(P, 40000)
    H = (Y[:, None, :] == C[None, :, :]).sum(axis=2)          # aciertos de cada columna en cada simulación
    best = H.max(axis=1)
    known = [i for i, r in enumerate(real) if r]
    R = np.array([S.index(real[i]) for i in known])
    hits_real = (C[:, known] == R).sum(axis=1)
    falta = 14 - len(known)
    best_real_max = int(hits_real.max() + falta)  # máximo posible si lo pendiente sale a favor
    # solape: parte de partidos en que dos columnas llevan el mismo signo
    k = len(C); same = [(C[a] == C[b]).mean() for a in range(k) for b in range(a + 1, k)]
    # columnas independientes: P(todas <10) si cada columna fallase por su cuenta
    p10_col = (H >= 10).mean(axis=0)
    indep_todas_mal = float(np.prod(1 - p10_col)); real_todas_mal = float((best < 10).mean())
    corr = np.corrcoef(H.T); corr_media = float(corr[np.triu_indices(k, 1)].mean())
    fav = P.argmax(axis=1); fav_esp = float(P.max(axis=1)[known].sum()); fav_real = int((fav[known] == R).sum())
    x_esp = float(P[known, 1].sum()); x_real = int((R == 1).sum())
    x_cols = float((C == 1).sum(axis=1).mean())
    # percentil del resultado: P(simulación con tantos o menos favoritos acertados en esos partidos)
    favsim = (Y[:, known] == fav[known]).sum(axis=1); pct_fav = float((favsim <= fav_real).mean())
    # P(≥10) condicionada a lo que ya ha pasado (J27: falta lo del lunes) se ve en best_real_max
    out[f"J{j}"] = {"fuente_columnas": fuente, "formato": formato, "columnas": k,
        "resultado": "".join(r or "?" for r in real),
        "esperado": {"P>=10": round(float((best >= 10).mean()), 3), "P>=11": round(float((best >= 11).mean()), 3),
                     "P>=12": round(float((best >= 12).mean()), 4), "P>=13": round(float((best >= 13).mean()), 4),
                     "mejor_columna_media": round(float(best.mean()), 2)},
        "real": {"mejor_columna": int(hits_real.max()), "max_posible": best_real_max, "pendientes": falta,
                 "percentil_mejor": round(float((best <= hits_real.max() + falta).mean()), 3),
                 "columnas_con_10_o_mas_posibles": int((hits_real + falta >= 10).sum())},
        "favoritos": {"esperados": round(fav_esp, 2), "acertados": fav_real, "P(tan_pocos_o_menos)": round(pct_fav, 3)},
        "x": {"esperadas": round(x_esp, 2), "reales": x_real, "x_por_columna_media": round(x_cols, 2)},
        "correlacion": {"solape_medio_signos": round(float(np.mean(same)), 3), "corr_media_aciertos": round(corr_media, 3),
                        "P(todas<10)_real": round(real_todas_mal, 3), "P(todas<10)_si_independientes": round(indep_todas_mal, 4)}}
    print(f"J{j}", json.dumps(out[f'J{j}'], ensure_ascii=False))
json.dump(out, open(os.path.join(Q, "datos", "caida_columnas_jornadas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
