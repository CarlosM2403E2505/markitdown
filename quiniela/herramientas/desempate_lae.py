#!/usr/bin/env python3
"""R13 desempate por % LAE (Carlos 3/12/2026, tarjeta: «Sí, desempate con % LAE»). Se corre DESPUÉS de reglas_mesa.py --guardar.

Los signos y probabilidades siguen saliendo de la mesa/casas. El % del público solo decide ENTRE boletos que empatan en P(≥13):
1. Se prueban todas las colocaciones de la reducida LAE elegida por reglas_mesa (Reducida 2: 7 dobles; Reducida 1: 4 triples),
   se criban por P(≥13) y las mejores se completan con las sencillas optimizadas (R3/R10) y la protección de la ficha de favorito.
2. Empatan las que quedan a menos de 2 errores típicos de la mejor P(≥13) (100.000 muestras).
3. Entre ellas gana la de mayor premio esperado (herramientas/ev_premios.py: cada categoría repartida con el público).
Prueba J27: analisis/j27-rentabilidad.md (misma P(≥13) 0,76-0,77 %, premio esperado 26,0 → 29,2 €).

Uso: python3 herramientas/desempate_lae.py jornadas/j27/j27.json [--guardar] [--top 6]
"""
import argparse, glob, itertools, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reglas_mesa as rm, boletos_oficiales as bo
from ev_premios import ev

S = "1X2"


def publico(d, ruta):
    pub = (d.get("publico") or {}).get("porcentajes")
    if pub:
        return [[v / 100 for v in pub[str(i)]["lae"]] for i in range(1, 15)]
    ch = sorted(glob.glob(os.path.join(os.path.dirname(ruta), "chrome_*.json")), key=os.path.getmtime)
    for f in reversed(ch):
        x = json.load(open(f, encoding="utf-8")).get("publico_lae")
        if x:
            return [[v / 100 for v in x[str(i)]] for i in range(1, 15)]
    sys.exit("Falta el % LAE (publico.porcentajes o publico_lae en un chrome_*.json)")


def proteger(P, cols, n_red, ficha, Y):
    """Ficha de favorito: su 2.º signo en una sencilla (R10: ≤ X esperadas y ≤ 4 cambios); la que más P(≥13) deja."""
    if not ficha:
        return cols, None
    i0 = ficha["partido"] - 1
    seg = S[rm.qc._orden(P[i0])[1]]
    if any(c[i0] == seg for c in cols[n_red:]):
        return cols, None
    base = "".join(S[int(np.argmax(p))] for p in P)
    max_x = max(3, math.ceil(sum(p[1] for p in P) - 1e-9))
    best = None
    for j in range(n_red, len(cols)):
        c = cols[j]
        for k in [None] + [i for i in range(14) if c[i] != base[i] and i != i0]:
            n = list(c); n[i0] = seg
            if k is not None:
                n[k] = base[k]
            n = "".join(n)
            if n in cols or n.count("X") > max_x or sum(n[i] != base[i] for i in range(14)) > rm.R10_CAMBIOS:
                continue
            new = cols[:j] + [n] + cols[j + 1:]
            p = rm.evaluar(P, new, Y)["p13"]
            if not best or p > best[0]:
                best = (p, new, j)
    return (best[1], best[2]) if best else (cols, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jornada"); ap.add_argument("--guardar", action="store_true"); ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--recaudacion", type=float, default=2.0e6)
    a = ap.parse_args()
    rm.TOPES = rm.TOPES_R10
    d = json.load(open(a.jornada, encoding="utf-8"))
    b = d["boleto_mesa"]
    P = rm.probabilidades(d["partidos"]); rm.TOPES_JORNADA = rm.topes_partidos(d["partidos"])
    pub = publico(d, a.jornada)
    bote = float(d.get("bote") or 0) if isinstance(d.get("bote"), (int, float)) else 0.0
    if "Reducida 2" in b["formato"]:
        cod, n_red, nd = "R2", 16, 7
    elif "Reducida 1" in b["formato"]:
        cod, n_red, nd = "R1", 9, 0
    else:
        sys.exit("R13 solo para Reducida 1 o 2 + sencillas; " + b["formato"] + " se queda igual")
    bo.CODIGOS = {"R1": bo.ternario42(), "R2": bo.hamming74(), "R3": bo.codigo_cubridor(3, 3)}
    o = [rm.qc._orden(p) for p in P]
    Ys, Yo, Ye = rm.muestras(P, 6000), rm.muestras(P, rm.N_OPT, semilla=7), rm.muestras(P, 100000, semilla=5)
    criba = []
    if cod == "R2":
        for dob in itertools.combinations(range(14), nd):
            for par in itertools.product(*[[(o[i][0], o[i][1]), (o[i][0], o[i][2])] if P[i][o[i][2]] > 0.25 else [(o[i][0], o[i][1])] for i in dob]):
                dd = {i: S[x] + S[y] for i, (x, y) in zip(dob, par)}
                criba.append((dd, (), bo.columnas(P, dd, (), "R2")))
    else:
        for tri in itertools.combinations(range(14), 4):
            criba.append(({}, tri, bo.columnas(P, {}, tri, "R1")))
    pc = [((Ys[:, None, :] == rm.a_idx(c)[None]).sum(2).max(1) >= 13).mean() for _, _, c in criba]
    orden = sorted(range(len(criba)), key=lambda k: -pc[k])[:a.top]
    ficha = b.get("ficha_favorito")
    act, jact = proteger(P, list(b["columnas"]), n_red, ficha, Ye)  # la ficha de favorito vale también para la colocación actual
    cands = [{"nombre": "actual", "cols": act, "dobles": None, "triples": None, "ficha_col": jact}]
    for k in orden:
        dd, tri, c = criba[k]
        full = c + rm.optimizadas(P, 24 - n_red, Yo, ya=c)
        full, j = proteger(P, full, n_red, ficha, Ye)
        cands.append({"nombre": f"{cod} " + (" ".join(f"{i + 1}:{v}" for i, v in dd.items()) or " ".join(str(i + 1) for i in tri)),
                      "cols": full, "dobles": {str(i + 1): v for i, v in dd.items()}, "triples": [i + 1 for i in tri], "ficha_col": j})
    for c in cands:
        r = rm.evaluar(P, c["cols"], Ye)
        c.update(p13=r["p13"], p14=r["p14"], p12=r["p12"],
                 ev=float(sum(ev(c["cols"], P, pub, R=a.recaudacion, bote=bote or 1.9e6).values())))
        print(f"{c['nombre']:52s} P(≥13) {100 * c['p13']:.3f} %  P(14) 1/{1 / c['p14']:,.0f}  premio esperado {c['ev']:.1f} €")
    mejor = max(c["p13"] for c in cands)
    se = math.sqrt(mejor * (1 - mejor) / len(Ye))
    empate = [c for c in cands if c["p13"] >= mejor - 2 * se]
    el = max(empate, key=lambda c: c["ev"])
    print(f"\nEmpatan ({len(empate)}) a ±2 errores típicos ({100 * 2 * se:.3f} puntos). Gana por premio esperado: {el['nombre']}")
    if a.guardar and el["nombre"] == "actual" and el["cols"] != b["columnas"]:
        b["columnas"] = el["cols"]
        b.update(p13=round(el["p13"], 4), p14=round(el["p14"], 6), p12=round(el["p12"], 4))
        if ficha and el["ficha_col"] is not None:
            ficha["columna"] = f"C{el['ficha_col'] + 1}"
        json.dump(d, open(a.jornada, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Guardado en", a.jornada, "(colocación actual con la ficha de favorito)")
    if a.guardar and el["nombre"] != "actual":
        b["columnas"] = el["cols"]
        b.update(p13=round(el["p13"], 4), p14=round(el["p14"], 6), p12=round(el["p12"], 4),
                 dobles=el["dobles"], triples=el["triples"])
        if ficha and el["ficha_col"] is not None:
            ficha["columna"] = f"C{el['ficha_col'] + 1}"
        b["desempate_lae"] = {"regla": "R13 (Carlos 3/12/2026)", "premio_esperado": round(el["ev"], 1),
                              "premio_esperado_anterior": round(cands[0]["ev"], 1), "empatados": len(empate)}
        json.dump(d, open(a.jornada, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Guardado en", a.jornada)


if __name__ == "__main__":
    main()
