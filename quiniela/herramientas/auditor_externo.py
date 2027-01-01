#!/usr/bin/env python3
"""Auditor externo (1/1/2027): comprueba un boleto ANTES de publicarlo sin usar el código de la mesa (no importa boleto_r17 ni reglas_mesa).
Uso (desde quiniela/): python3 herramientas/auditor_externo.py jornadas/jNN/jNN.json [--cuotas jornadas/jNN/cuotas_X.json] [--tope 18] [--ahora "2027-01-02 10:00"]
Sale con código 1 si hay algún FALLO. Los AVISOS no bloquean.
Comprueba: 14 partidos, columnas válidas y distintas, coste, boletos de 8, probabilidades = cuotas de origen (Shin, rehecho aquí), P(14..10) exactas
sobre las 4.782.969 combinaciones, comparación con las 24 más probables, Pleno, bajas de los 30 equipos, página y app = boleto, antigüedad de la
cuota y jornadas anteriores sin cerrar."""
import argparse, glob, itertools, json, math, os, re, sys
from datetime import datetime
import numpy as np
S = "1X2"; F, A = [], []


def chk(ok, txt, aviso=False):
    print(("  ok     " if ok else "  AVISO  " if aviso else "  FALLO  ") + txt)
    if not ok: (A if aviso else F).append(txt)


def shin(c):
    q = np.array([1 / v for v in c]); t = q.sum()
    if t <= 1.0001: return q / t
    g = lambda z: (np.sqrt(z * z + 4 * (1 - z) * q * q / t) - z) / (2 * (1 - z))  # noqa: E731
    a, b = 0.0, 0.4
    for _ in range(60):
        k = (a + b) / 2; a, b = (k, b) if g(k).sum() > 1 else (a, k)
    return g(a) / g(a).sum()


def exactas(P, cols):
    """P(mejor columna ≥ k), exacta: suma de las 3^14 combinaciones."""
    Y = np.array(list(itertools.product(range(3), repeat=14)), dtype=np.int8)
    pr = np.exp(np.log(P)[np.arange(14), Y].sum(1)); top = Y[np.argsort(-pr, kind="stable")[:len(cols)]]
    def f(C):
        h = np.zeros(len(Y), np.int8)
        for c in C: np.maximum(h, (Y == c).sum(1, dtype=np.int8), out=h)
        return {k: 100 * float(pr[h >= k].sum()) for k in (14, 13, 12, 11, 10)}
    return f(np.array([[S.index(x) for x in c] for c in cols], dtype=np.int8)), f(top), top


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("jornada"); ap.add_argument("--cuotas"); ap.add_argument("--tope", type=float, default=18); ap.add_argument("--ahora")
    a = ap.parse_args(); d = json.load(open(a.jornada, encoding="utf-8")); J = os.path.dirname(a.jornada); n = d["jornada"]; b = d.get("boleto_mesa") or {}
    ps = d["partidos"][:14]; cols = b.get("columnas", []); print(f"AUDITOR EXTERNO · jornada {n}\n1. Boleto")
    chk(len(ps) == 14, "14 partidos"); chk(bool(cols) and all(re.fullmatch("[1X2]{14}", c) for c in cols), f"{len(cols)} columnas de 14 signos")
    if not cols: sys.exit(1)
    chk(len(set(cols)) == len(cols), "ninguna columna repetida"); chk(len(cols) * .75 <= a.tope + 1e-9, f"coste {len(cols) * .75:.2f} € ≤ {a.tope:.0f} €")
    bo = b.get("boletos") or []
    chk(bool(bo) and all(len(x) == 8 for x in bo) and sorted(c for x in bo for c in x) == sorted(cols), "los boletos de 8 contienen justo esas columnas")
    print("2. Probabilidades")
    fs = glob.glob(f"{J}/cuotas_*.json"); cf = a.cuotas
    if not cf:  # la última lectura por fecha interna, no por nombre de fichero
        k = lambda f: str(json.load(open(f, encoding="utf-8")).get("leido_el", ""))  # noqa: E731
        fs = [f for f in fs if isinstance(json.load(open(f, encoding="utf-8")), dict)]; cf = max(fs, key=k) if fs else None
    cu = json.load(open(cf, encoding="utf-8")) if cf else {}; casas = cu.get("casas") or {}
    chk(bool(casas), f"cuotas de origen: {cf}", True); mal = []
    for i, x in enumerate(ps + [d["pleno"]], 1):
        if str(i) not in casas or not x.get("mercado"): continue
        m = np.mean([shin(v) for v in casas[str(i)].values()], 0); m /= m.sum()
        if np.abs(m - np.array(x["mercado"])).max() > .002: mal.append(f"{x['partido']} {np.round(m, 3)} frente a {x['mercado']}")
    if casas: chk(not mal, "el % de las casas sale de las cuotas leídas (Shin)" + (": " + "; ".join(mal) if mal else ""))
    sin = [x["partido"] for x in ps if not x.get("mercado")]; chk(not sin, "los 14 tienen cuota" + (f"; sin cuota: {sin}" if sin else ""), True)
    le = re.search(r"\d{4}-\d\d-\d\d \d\d:\d\d", str(cu.get("leido_el", "")))
    if le:
        h = ((datetime.strptime(a.ahora, "%Y-%m-%d %H:%M") if a.ahora else datetime.utcnow()) - datetime.strptime(le.group(), "%Y-%m-%d %H:%M")).total_seconds() / 3600
        chk(h <= 6, f"cuotas leídas hace {h:.0f} h (para un definitivo, menos de 6)", True)
    P = np.array([x.get("p_boleto") or x.get("mercado") or x["p"] for x in ps], float); P /= P.sum(1, keepdims=True)
    e, t, top = exactas(P, cols); print("3. Probabilidad exacta con la P de las casas, sin ajustes\n     aciertos   boleto   las más probables")
    for k in e: print(f"     {'14' if k == 14 else '≥' + str(k):>8} {e[k]:8.3f} % {t[k]:8.3f} %")
    chk(not b.get("p14") or abs(100 * b["p14"] / e[14] - 1) < .25, f"P(14) publicada {100 * (b.get('p14') or 0):.3f} % cerca de la exacta {e[14]:.3f} %")
    chk(e[14] >= .9 * t[14], f"las reglas cuestan un {100 * (1 - e[14] / t[14]):.0f} % de P(14)", True)
    print("     signo principal por partido (boleto / más probables): " + " ".join(f"{i + 1}:{sum(c[i] == S[P[i].argmax()] for c in cols)}/{int((top[:, i] == P[i].argmax()).sum())}" for i in range(14)))
    print("4. Pleno"); pl = d["pleno"]; cc = pl.get("cats_casas")
    if cc: chk(b.get("pleno") == max(cc, key=cc.get), f"Pleno {b.get('pleno')} = marcador más probable de las casas ({100 * max(cc.values()):.1f} %)")
    else: chk(False, "Pleno sin método de las casas", True)
    print("5. Bajas"); f = f"{J}/bajas_equipos.json"
    if os.path.exists(f):
        q = {x["equipo"] for x in json.load(open(f, encoding="utf-8"))["filas"]}; eq = {e_ for x in ps + [pl] for e_ in x["partido"].split(" – ")}
        chk(eq <= q, f"los {len(eq)} equipos tienen fila" + (f"; faltan {sorted(eq - q)}" if eq - q else ""))
    else: chk(False, "no hay bajas_equipos.json")
    print("6. Lo publicado = el boleto")
    for f in (f"{J}/pronosticos-j{n}.html",):
        if not os.path.exists(f): chk(False, f"no existe {f}", True); continue
        r = re.findall(r'<tr><td class="n">\d+</td>(.*?)</tr>', open(f, encoding="utf-8").read(), re.S)[:14]
        chk(sorted("".join(z) for z in zip(*[re.findall(r'class="sg[^"]*">([1X2])<', y) for y in r])) == sorted(cols), "página Pronósticos")
    r = sorted((x for x in json.load(open("app/definitivos.json", encoding="utf-8"))["rows"] if x["jornada"] == n and x["n"] < 15), key=lambda x: x["n"])
    chk(sorted("".join(z) for z in zip(*[x["sencillas"].split() for x in r])) == sorted(cols), "app Control Quiniela (app/definitivos.json)")
    print("7. Jornadas anteriores cerradas")
    for k in (x for x in range(24, n) if x != 31):  # J31: sin boleto de la mesa (Carlos 21/12: «SOLO LA 32»)
        f = f"jornadas/j{k}/j{k}.json"
        if not os.path.exists(f): chk(False, f"J{k}: sin archivo", True); continue
        o = json.load(open(f, encoding="utf-8")); fal = []
        if not all(x.get("resultado") for x in o["partidos"][:14]): fal.append("resultados")
        if o.get("mejor_columna") is None: fal.append("mejor columna")
        if not (o["pleno"].get("resultado_pleno") or o["pleno"].get("marcador")): fal.append("marcador del Pleno")
        if not (o.get("premio") or o.get("cobrado")): fal.append("premio")
        if fal: chk(False, f"J{k}: falta {', '.join(fal)}", True)
    print(f"\nRESULTADO: {'NO PUBLICAR' if F else 'APTO'} · {len(F)} fallos · {len(A)} avisos"); sys.exit(1 if F else 0)


if __name__ == "__main__":
    main()
