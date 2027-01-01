#!/usr/bin/env python3
"""R22 (Carlos 21/12/2026): boleto de 24 sencillas, 18 €, SIN reducidas, con los fijos repartidos → `sencillas()`. Es el vigente.
Carlos 30/12/2026 (R23): R18 y R21 quitadas desde la J33 → `sencillas()` por defecto usa x4=False y r18=False; se conservan como opción para medir.
`boleto()` y `regla_x4()` (R17: Reducida 1 + 15) quedan solo para rehacer jornadas anteriores a la J32.
Boleto de 18 € con R17 + R10 + R18 (desde la J30).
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


_IDX = None


def _cambios4():
    """Todas las columnas a ≤ 4 cambios de la base, como desplazamientos (19.321)."""
    global _IDX
    if _IDX is None:
        f = [np.zeros(14, dtype=np.int8)]
        for k in range(1, 5):
            for q in itertools.combinations(range(14), k):
                for v in itertools.product((1, 2), repeat=k):
                    r = np.zeros(14, dtype=np.int8); r[list(q)] = v; f.append(r)
        _IDX = np.array(f)
    return _IDX


def top24(P, n=24):
    P = np.asarray(P); base = P.argmax(1); C = (base + _cambios4()) % 3
    return C[np.argsort(-np.log(P)[np.arange(14), C].sum(1), kind="stable")[:n]]


def sencillas(P, n=24, x4=False, min_fijo=1, r18=False, frac=0.60, abierto=0.62, nx=4, media=3.0, arranques=6):
    """R22 (Carlos 21/12/2026): solo sencillas, sin reducida, y fijos repartidos. Devuelve siempre n columnas distintas.
    - R10: ≤ 4 cambios frente a la base; sin R21, X ≤ las esperadas.
    - R23 (30/12/2026, vigente): sin R21 ni R18. En los 14 partidos el signo principal falta en ≥ min_fijo columnas: ninguno va igual en las 24.
    - R21 (x4, quitada): la mitad de las columnas con ≥ nx X.
    - R18 (r18, quitada): en los abiertos (< `abierto`) ningún signo en más de `frac` de las columnas. Con muchos abiertos eso no cabe en 4 cambios:
      el tope sube lo justo para que basten `media` cambios por columna (11 abiertos → 17 de 24).
    - Fijos (≥ `abierto`): su signo falta en ≥ min_fijo columnas, para que ningún fallo tumbe todas a la vez.
    Método: parte de las más probables y cambia, una a una, la columna que arregla un tope perdiendo menos probabilidad; al final, mejora lo
    que quede. Las reglas que no se pueden cumplir salen en `avisos`."""
    P = np.asarray(P, float); base = P.argmax(1); mx = P.max(1); C = (base + _cambios4()) % 3
    pr = P[np.arange(14), C].prod(1); o = np.argsort(-pr, kind="stable"); C = C[o]; pr = pr[o]
    X = (C == 1).sum(1); xm = max(3, math.ceil(P[:, 1].sum())); g4 = X >= nx
    ab = [i for i in range(14) if mx[i] < abierto]; fij = [i for i in range(14) if mx[i] >= abierto]
    lim = int(frac * n)
    if ab: lim = max(lim, math.ceil(n - (media * n - min_fijo * len(fij)) / len(ab)))
    tope = np.full((14, 3), n)
    for i in ab:
        if r18: tope[i] = lim
        else: tope[i][base[i]] = n - min_fijo
    for i in fij: tope[i][base[i]] = n - min_fijo
    val = np.ones(len(C), bool) if x4 else X <= xm
    keep = np.zeros(len(C), bool)
    for m in ((val & g4, val & ~g4) if x4 else (val,)):  # banco: las 1.200 mejores de cada clase + las 25 mejores con cada signo
        keep[np.flatnonzero(m)[:1200]] = True
        for i in range(14):
            for v in range(3): keep[np.flatnonzero(m & (C[:, i] == v))[:25]] = True
    C, pr, g4 = C[keep], pr[keep], g4[keep]
    H = np.zeros((len(C), 42), int); H[np.arange(len(C))[:, None], np.arange(14) * 3 + C] = 1; T = tope.ravel()
    if x4:
        k = math.ceil(n / 2); sel = list(np.flatnonzero(g4)[:k]); sel += [j for j in range(len(C)) if j not in sel][:n - k]
    else: sel = list(range(n))
    fuera = lambda c: np.maximum(c - T, 0).sum(-1)  # noqa: E731
    corte = math.ceil(n / 2); rng = np.random.default_rng(22); ini = sel; mejor_sel = None

    def busca(sel, pq):
        cnt = H[sel].sum(0); V = int(fuera(cnt))
        for _ in range(400):
            mejor = None; dentro = np.zeros(len(C), bool); dentro[sel] = True; n4 = int(g4[sel].sum())
            for q, a in enumerate(sel):
                ok = ~dentro
                if x4 and g4[a] and n4 <= corte: ok &= g4
                baja = V - fuera(cnt - H[a] + H); pierde = pq[a] - pq
                ok &= (baja > 0) if V else (baja == 0) & (pierde < -1e-15)
                w = np.flatnonzero(ok)
                if not len(w): continue
                coste = pierde[w] / np.maximum(baja[w], 1); t = int(np.argmin(coste))
                if mejor is None or coste[t] < mejor[0]: mejor = (coste[t], q, w[t])
            if mejor is None: break
            _, q, c = mejor; cnt = cnt - H[sel[q]] + H[c]; sel[q] = c; V = int(fuera(cnt))
        return V, sel

    for r in range(arranques):  # varios arranques con la probabilidad algo movida (semilla fija) y remate con la real; gana la mayor P(14)
        s1 = list(ini)
        if r: s1 = busca(s1, pr * np.exp(rng.normal(0, 0.15, len(pr))))[1]
        V, s1 = busca(s1, pr); clave = (V, -pr[s1].sum())
        if mejor_sel is None or clave < mejor_sel[0]: mejor_sel = (clave, s1)
    sel = sorted(mejor_sel[1], key=lambda j: -pr[j]); cnt = H[sel].sum(0)
    cols = [''.join(S[v] for v in C[j]) for j in sel]
    mal = [f"partido {i + 1} signo {S[v]}: {cnt[3 * i + v]} de {n} (tope {tope[i][v]})" for i in range(14) for v in range(3) if cnt[3 * i + v] > tope[i][v]]
    return dict(columnas=cols, base=''.join(S[int(v)] for v in base), x_max=xm, tope=lim if r18 else n - min_fijo, fijos=[i + 1 for i in fij],
                abiertos=[i + 1 for i in ab], avisos=mal)


def en_boletos(cols, por=8):
    """Reparte las columnas (ordenadas por probabilidad) en boletos de 8 en serpentina: las de los fijos fallados no quedan todas en el último."""
    k = math.ceil(len(cols) / por); b = [[] for _ in range(k)]
    for j, c in enumerate(cols):
        r = j % (2 * k); b[r if r < k else 2 * k - 1 - r].append(c)
    return b


def metricas(P, cols, n=300000, semilla=30):
    Y = np.array(rm.muestras(np.asarray(P).tolist(), n, semilla=semilla), dtype=np.int8)
    C = np.array([[S.index(x) for x in c] for c in dict.fromkeys(cols)], dtype=np.int8)
    h = np.zeros(len(Y), dtype=np.int8)
    for j in range(0, len(Y), 50000): h[j:j + 50000] = (Y[j:j + 50000, None, :] == C[None]).sum(2).max(1)
    p14 = sum(math.prod(P[i][S.index(c[i])] for i in range(14)) for c in set(cols))
    return {"p14": round(p14, 6), **{f"p{t}": round(float((h >= t).mean()), 4) for t in (13, 12, 11, 10)}}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("jornada"); ap.add_argument("--guardar", action="store_true"); ap.add_argument("--n", type=int, default=24)
    a = ap.parse_args(); d = json.load(open(a.jornada, encoding="utf-8")); P = rm.probabilidades(d["partidos"][:14])
    import reparto as rp  # R24 (Carlos 1/1/2027)
    b = rp.reparto(P, a.n); cols = b["columnas"]; m = metricas(P, cols)
    m24 = metricas(P, [''.join(S[v] for v in r) for r in top24(P, a.n)])
    print(f"Base {b['base']} · {len(set(cols))} sencillas, {len(cols) * rm.PRECIO:.2f} € · tope {b['tope']} de {a.n} por signo")
    print("R24:", m, "| más probables sin reglas:", m24); print("Por encima del tope:", b["exceso"] or "ninguno")
    for i, x in enumerate(d["partidos"][:14]):
        print(f"  {i + 1:>2} {x['partido']:34s} P {'/'.join(f'{100 * v:.0f}' for v in P[i])}  " + " ".join(f"{s}:{sum(c[i] == s for c in cols):>2}" for s in S))
    pl = d.get("pleno", {}); pleno = pl.get("marcador_mesa")
    try:
        from pleno_casas import aplicar
        pleno = aplicar(pl) or pleno
    except Exception as e:  # sin cuota: mesa
        print("Pleno casas no aplicado:", e)
    print("Pleno:", pleno)
    if a.guardar:
        bo = en_boletos(cols)
        d["boleto_mesa"] = {"reglas": "herramientas/reparto.py (R24: signos repartidos, tope 21 de 24; R22 + R10; probabilidades de reglas_mesa)",
                            "probabilidad": f"casas en {sum(1 for x in d['partidos'] if x.get('mercado'))} partidos, mesa en el resto",
                            "formato": f"{len(cols)} sencillas", "apuestas": len(cols), "coste": len(cols) * rm.PRECIO,
                            "columnas": [c for q in bo for c in q], "pleno": pleno, "boletos": bo, **m,
                            "r24": {k: b[k] for k in ("tope", "veces", "exceso", "x_max")}, "comparativa_24_top": m24}
        json.dump(d, open(a.jornada, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("Guardado → boleto_mesa")


if __name__ == "__main__":
    main()
