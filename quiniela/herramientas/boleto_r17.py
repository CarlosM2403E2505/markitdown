#!/usr/bin/env python3
"""Boleto de 18 € con R17 + R10 + R18 (desde la J30).
R17 (8/12/2026, autopsia J28): Reducida 1 oficial (4 triples en los 4 partidos de favorito más bajo, código T42 de la norma 21.ª B)
     + 15 sencillas top por probabilidad conjunta que no repiten columna de la reducida.
R10 (3/12): cada sencilla ≤ X esperadas (redondeo arriba, mín. 3) y ≤ 4 cambios frente a la columna base.
R18 (Carlos 13/12, tarjeta): en los partidos abiertos (máximo < 62 %) ningún signo en más del 60 % de las 15 sencillas.
     El hilo de la J29 vio que con R10 el pool de 6.000 no bastaba y el relleno se saltaba el tope: aquí el pool crece
     (hasta todas las columnas que cumplen R10) hasta que las 15 cumplen el tope; si ni así, se avisa (no se rellena saltándolo).
Probabilidades: reglas_mesa.probabilidades (R5b casas, R11, R12b, R16, R19). Pleno: R12c (pleno_casas) o el de la mesa.
Uso: python3 herramientas/boleto_r17.py jornadas/jNN/jNN.json [--guardar] [--n 15] [--triples 1,2,3,4]"""
import argparse, itertools, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reglas_mesa as rm

T42 = [(a, b, (a + b) % 3, (2 * a + b) % 3) for a in range(3) for b in range(3)]
S = "1X2"


def columnas_ordenadas(P, top=None):
    idx = np.array(list(itertools.product(range(3), repeat=14)), dtype=np.int8)
    lp = np.log(np.asarray(P))[np.arange(14), idx].sum(1)
    o = np.argsort(-lp)
    if top: o = o[:top]
    return idx[o]


def boleto(P, n=15, triples=None, frac=0.60, abierto=0.62):
    P = np.asarray(P)
    best = ''.join(S[int(v)] for v in P.argmax(1))
    tr = triples or sorted(sorted(range(1, 15), key=lambda i: P[i - 1].max())[:4])
    red = []
    for w in T42:
        c = list(best)
        for j, i in enumerate(tr): c[i - 1] = S[w[j]]
        red.append(''.join(c))
    xm = max(3, int(math.ceil(P[:, 1].sum())))
    deb = [i for i in range(14) if P[i].max() < abierto]
    lim = int(frac * n)
    ordn = columnas_ordenadas(P)
    base = np.array([S.index(s) for s in best], dtype=np.int8)
    ok10 = ((ordn == 1).sum(1) <= xm) & ((ordn != base).sum(1) <= 4)
    pool = [''.join(S[v] for v in r) for r in ordn[ok10]]
    s, cnt, usado = [], {}, set(red)
    for c in pool:  # en orden de probabilidad conjunta, saltando las que rompen el tope de R18
        if len(s) >= n: break
        if c in usado: continue
        if all(cnt.get((i, c[i]), 0) < lim for i in deb):
            s.append(c); usado.add(c)
            for i in deb: cnt[(i, c[i])] = cnt.get((i, c[i]), 0) + 1
    aviso = None if len(s) == n else f"R18: solo {len(s)} sencillas cumplen R10 + tope; faltan {n - len(s)}"
    return dict(triples=tr, reducida=red, sencillas=s, base=best, x_max=xm, abiertos=[i + 1 for i in deb], tope=lim,
                pool_r10=len(pool), aviso=aviso)


def regla_x4(P, b, sencillas, nx=4, frac=0.5):
    """R21 (orden de Carlos 13/12/2026 23:30 pen.): al menos la mitad de las columnas del boleto llevan nx X, puestas en los
    partidos de X más probable (las columnas con ≥ nx X de más probabilidad conjunta, ≤ 4 cambios frente a la base y el tope de R18).
    Sustituye por el final las sencillas que no llevan nx X; devuelve las nuevas sencillas (mismo número)."""
    P = np.asarray(P); red = b["reducida"]; tot = len(red) + len(sencillas)
    nX = lambda c: c.count("X")  # noqa: E731
    need = max(0, math.ceil(frac * tot) - sum(nX(c) >= nx for c in red) - sum(nX(c) >= nx for c in sencillas))
    if not need: return list(sencillas)
    ordn = columnas_ordenadas(P); base = np.array([S.index(x) for x in b["base"]], dtype=np.int8)
    pool = [''.join(S[v] for v in r) for r in ordn[((ordn == 1).sum(1) >= nx) & ((ordn != base).sum(1) <= 4)]]
    deb = [i - 1 for i in b["abiertos"]]; lim = b["tope"]; usado = set(red) | set(sencillas); cnt = {}; xs = []
    for c in pool:
        if len(xs) >= need: break
        if c in usado or not all(cnt.get((i, c[i]), 0) < lim for i in deb): continue
        xs.append(c); usado.add(c)
        for i in deb: cnt[(i, c[i])] = cnt.get((i, c[i]), 0) + 1
    quedan = [c for c in sencillas if nX(c) >= nx] + [c for c in sencillas if nX(c) < nx][:len(sencillas) - need]
    return xs + quedan


def metricas(P, cols, n=300000, semilla=30):
    Y = np.array(rm.muestras(np.asarray(P).tolist(), n, semilla=semilla), dtype=np.int8)
    C = np.array([[S.index(x) for x in c] for c in dict.fromkeys(cols)], dtype=np.int8)
    h = np.zeros(len(Y), dtype=np.int8)
    for j in range(0, len(Y), 50000): h[j:j + 50000] = (Y[j:j + 50000, None, :] == C[None]).sum(2).max(1)
    p14 = sum(math.prod(P[i][S.index(c[i])] for i in range(14)) for c in set(cols))
    return {"p14": round(p14, 6), **{f"p{t}": round(float((h >= t).mean()), 4) for t in (13, 12, 11, 10)}}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("jornada"); ap.add_argument("--guardar", action="store_true")
    ap.add_argument("--n", type=int, default=15); ap.add_argument("--triples")
    a = ap.parse_args()
    d = json.load(open(a.jornada, encoding="utf-8"))
    P = rm.probabilidades(d["partidos"][:14])
    tr = [int(v) for v in a.triples.split(",")] if a.triples else None
    b = boleto(P, a.n, tr)
    cols = b["reducida"] + b["sencillas"]
    m = metricas(P, cols)
    top24 = [''.join(S[v] for v in r) for r in columnas_ordenadas(P, 24)]
    m24 = metricas(P, top24)
    print(f"Base {b['base']} · triples {b['triples']} · abiertos {b['abiertos']} (tope {b['tope']} de {a.n}) · X máx {b['x_max']} · pool R10 {b['pool_r10']}")
    print("R17+R18:", m, "| 24 top sin reglas:", m24)
    if b["aviso"]: print("AVISO", b["aviso"])
    for i, x in enumerate(d["partidos"][:14]):
        cnt = {s: sum(c[i] == s for c in b["sencillas"]) for s in S}
        print(f"  {i + 1:>2} {x['partido']:30s} P {'/'.join(f'{100 * v:.0f}' for v in P[i])}  sencillas 1:{cnt['1']:>2} X:{cnt['X']:>2} 2:{cnt['2']:>2}"
              + ("  TRIPLE" if i + 1 in b["triples"] else ""))
    pl = d.get("pleno", {})
    pleno = pl.get("marcador_mesa")
    try:
        from pleno_casas import aplicar
        pc = aplicar(pl)
        if pc: pleno = pc
    except Exception as e:  # sin cuota: mesa
        print("Pleno casas no aplicado:", e)
    print("Pleno:", pleno)
    if a.guardar:
        d["boleto_mesa"] = {"reglas": "herramientas/boleto_r17.py (R17 + R10 + R18; R5b/R11/R12/R16/R19 en reglas_mesa.probabilidades)",
                            "probabilidad": f"casas en {sum(1 for x in d['partidos'] if x.get('mercado'))} partidos, mesa en el resto",
                            "formato": f"Reducida 1 (4 triples: {', '.join(map(str, b['triples']))}) + {len(b['sencillas'])} sencillas top",
                            "apuestas": len(cols), "coste": len(cols) * rm.PRECIO, "columnas": cols, "pleno": pleno,
                            "triples": b["triples"], "boletos": [b["reducida"], b["sencillas"][:8], b["sencillas"][8:]],
                            **m, "r18": {k: b[k] for k in ("abiertos", "tope", "pool_r10", "aviso")}, "comparativa_24_top": m24}
        json.dump(d, open(a.jornada, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Guardado → boleto_mesa")


if __name__ == "__main__":
    main()
