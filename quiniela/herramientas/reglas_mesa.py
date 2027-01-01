#!/usr/bin/env python3
"""Reglas codificadas de la mesa (22/11/2026). Desde la J24, el boleto sale SOLO de estas reglas.

Carlos (22/11): «tiene que ser la mesa quien decida», tope de 18 € por jornada y que todas las columnas
dejen de llevar los mismos fijos. Explicación y prueba histórica: analisis/reglas-mesa.md.

R1 PRESUPUESTO   Como máximo 18 € por jornada, todo incluido (24 apuestas de 0,75 €).
R2 OBJETIVO      De los formatos que cumplen R3, se elige el de mayor P(≥13). Desempate: P(14), después P(≥12).
R3 DIVERSIDAD    En cada partido, el signo favorito puede ir como mucho en esta parte de las columnas:
                   P(favorito) < 45 %       → 60 %
                   45 % ≤ P < 55 %          → 75 %
                   55 % ≤ P < 65 %          → 90 %
                   P ≥ 65 %                 → sin tope
                 Así ningún fijo con poco margen está en todas las columnas. Si la mesa da al favorito más de
                 8 puntos por encima de las casas, se aplica el tope del tramo de abajo (las cuotas no cambian
                 ninguna probabilidad: solo obligan a cubrir más ese partido). Lo mismo si el favorito llega en
                 mala forma: 5 puntos o menos en sus 5 últimos partidos de liga (campo `forma_favorito` del
                 partido, 0-15). Prueba: modelo/favoritos_fallan.py (es precaución de cobertura, no cambia la P).
                 R3b (23/11, estudio de sorpresas): si hay mercado, el tramo se busca también con la probabilidad
                 de las casas para el signo favorito de la mesa y se aplica el tope más estricto. Las casas están
                 bien calibradas (7.912 favoritos 45-70 % de Primera y Segunda 2005-26: daban 46,4 % de sorpresa
                 y salió 44,3 %), así que no es pesimismo. Prueba: modelo/sorpresas.py, analisis/sorpresas.md.
R4 PLENO         El marcador más probable de la mesa en todas las apuestas.
R5 PROBABILIDAD  Las de la mesa (modelo + noticias A/B). El % del público no cambia nada.
R5b CASAS (24/11) Si el partido trae `mercado` (1X2 de las casas sin margen), el boleto se calcula con esa
                 probabilidad y no con la de la mesa. Medido: en 1.372 partidos de Primera y Segunda 2024-26
                 (fuera de muestra) las casas tienen log-loss 0,966 y la mesa 1,014 (−0,047 por partido, z ≈ 7,5,
                 igual en 2024-25 y 2025-26); en las jornadas jugadas J19 y J23 (25 partidos con cuota) 0,756 frente
                 a 0,821. Cualquier mezcla mesa-casas empeora frente a las casas solas. Los topes de R3 y el aviso
                 de las casas se siguen calculando con la P de la mesa (más cobertura, nunca menos). Sin cuota
                 (Liga F, Champions F) y en el Pleno manda la mesa. `--solo-mesa` vuelve al cálculo anterior.
                 Prueba: analisis/revision-jornadas.md, modelo/revision_jornadas.py.
R6 FORMATOS      Se prueban siempre todos: directas, reducidas oficiales, directa + sencillas protegidas y
                 24 sencillas optimizadas (búsqueda de máxima P(≥13) con el tope de R3).
R7 CUÁNTO JUGAR  18 € es un tope, no un objetivo. Cada euro pierde de media 0,45 €, así que se juega por bloques
                 de 8 columnas (6, 12 o 18 €) y solo se añade un bloque si su P(≥13) por euro es al menos la
                 mitad de la del primer bloque (EFICIENCIA_MIN). Si no, se para ahí.

Uso: python3 herramientas/reglas_mesa.py jornadas/j24/j24.json [--guardar]
"""
import math
import argparse, itertools, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quiniela_calc as qc
import boletos_oficiales as bo

S = "1X2"
PRECIO = 0.75
PRESUPUESTO_MAX = 18.0  # C1: tope 18 € (Carlos 22/11); la J24 subió a 36 € solo esa jornada
TOPES = [(0.45, 0.60), (0.55, 0.75), (0.65, 0.90), (1.01, 1.00)]  # (P favorito por debajo de, tope)
TOPES_R10 = [(0.45, 0.75), (0.55, 0.85), (0.65, 0.95), (1.01, 1.00)]  # con R10 (3/12): reparto medido, sin amontonar cambios
N_MUESTRAS = 20000
N_CANDIDATAS = 1000
N_EXTRA = 2000      # columnas sacadas de las muestras de optimización
N_OPT = 6000        # muestras para optimizar (las de evaluar son otras: N_MUESTRAS)
# R10 coherencia (Carlos 3/12/2026: «seguimos tirando columnas con tantas X y tantas modificaciones»).
# Medido en las 109 sencillas jugadas J23-J26: con 0-2 X dan 7,5 aciertos de media (máx. 11); con 5 o más X, 3,9 (máx. 6).
# Cada sencilla lleva como mucho R10_X empates (las X esperadas de la jornada, redondeadas arriba, mín. 3)
# y se aparta de la columna base (favoritos) en R10_CAMBIOS partidos como mucho. R10 manda sobre R3.
R10 = True
R10_CAMBIOS = 4
R3_PESO = 0.6


AVISO_MERCADO = 0.08
TOPES_JORNADA = None  # topes por partido de la jornada en curso (los fija topes_partidos)


MALA_FORMA = 5  # puntos de 15 o menos en los 5 últimos de liga


def tope(pfav, ventaja=0.0, forma=None):
    ts = [t for _, t in TOPES]
    for k, (lim, t) in enumerate(TOPES):
        if pfav < lim:
            duro = ventaja > AVISO_MERCADO or (forma is not None and forma <= MALA_FORMA and pfav < 0.70)
            return ts[max(k - 1, 0)] if duro else t
    return 1.0


def topes_partidos(partidos):
    """Tope de R3 por partido, con el aviso de las casas (si hay mercado) y la mala forma del favorito."""
    out = []
    for x in partidos:
        p = x["p"]; f = int(np.argmax(p)); m = x.get("mercado")
        # M2 (6/12/2026): con cuota, la mala forma ya está en el precio (football-data 2019-26, favoritos 45-70 %:
        # −0,9 ± 1,9 puntos frente a las casas, no se repite en las dos mitades) → solo cuenta sin cuota.
        fo = None if m else x.get("forma_favorito")
        t = tope(max(p), (p[f] - m[f]) if m else 0.0, fo)
        if m:  # R3b (23/11): el tramo se mira también con la P de las casas para ese signo; manda el más estricto
            t = min(t, tope(m[f], 0.0, fo))
        if x.get("tope_mesa"):  # 24/11 (orden de Carlos: asegurar fijos): tope fijado por la mesa para ese partido
            t = min(t, float(x["tope_mesa"]))
        out.append(t)
    return out


def tope_i(i, p):
    return TOPES_JORNADA[i] if TOPES_JORNADA else tope(max(p))


def pcol(probs, c):
    return math.prod(probs[i][S.index(c[i])] for i in range(14))


def diversidad(probs, cols):
    """Lista de incumplimientos de R3: (partido, parte de columnas con el favorito, tope)."""
    out = []
    for i, p in enumerate(probs):
        f = S[int(np.argmax(p))]
        share = sum(c[i] == f for c in cols) / len(cols)
        t = tope_i(i, p)
        if share > t + 1e-9:
            out.append((i + 1, round(share, 3), t))
    return out


def muestras(probs, n=N_MUESTRAS, semilla=24):
    rng = np.random.default_rng(semilla)
    P = np.array(probs)
    u = rng.random((n, 14))
    return (u >= P[:, 0]).astype(np.int8) + (u >= P[:, 0] + P[:, 1]).astype(np.int8)


def a_idx(cols):
    return np.array([[S.index(s) for s in c] for c in cols], dtype=np.int8)


def evaluar(probs, cols, Y):
    """P(14) exacta y P(≥13), P(≥12), P(≥10) por muestreo (las mismas muestras para todos los formatos)."""
    C = a_idx(cols)
    best = np.zeros(len(Y), dtype=np.int8)
    for k in range(0, len(C), 64):
        hits = (Y[:, None, :] == C[None, k:k + 64, :]).sum(axis=2)
        best = np.maximum(best, hits.max(axis=1))
    return {"p14": sum(pcol(probs, c) for c in set(cols)), "p13": float((best >= 13).mean()),
            "p12": float((best >= 12).mean()), "p10": float((best >= 10).mean())}


def optimizadas(probs, n, Y, ya=()):
    """n sencillas que maximizan P(≥13) (cobertura a distancia ≤ 1 de las muestras), respetando R3."""
    orden = [qc._orden(p) for p in probs]
    cand = ["".join(S[orden[i][r]] for i, r in enumerate(rg)) for _, rg in qc._k_mejores(probs, orden, N_CANDIDATAS)]
    # también columnas sacadas de las muestras: dan variedad cuando los topes obligan a salir del favorito
    vistos = set(cand)
    extra = sorted({"".join(S[v] for v in row) for row in Y} - vistos, key=lambda c: -pcol(probs, c))[:N_EXTRA]
    cand += extra
    cand = [c for c in cand if c not in set(ya)]
    C0 = a_idx(cand)
    hecho = np.zeros(len(Y), dtype=bool)
    if ya:
        A = a_idx(list(ya))
        hecho = ((Y[:, None, :] == A[None, :, :]).sum(axis=2) >= 13).any(axis=1)
    total = len(ya) + n
    fav = [int(np.argmax(p)) for p in probs]
    seg = [qc._orden(p)[1] for p in probs]
    lim = [math.floor(tope_i(i, p) * total + 1e-9) for i, p in enumerate(probs)]
    cuenta = [sum(S.index(c[i]) == fav[i] for c in ya) for i in range(14)]
    P = np.array(probs)
    max_x = max(3, math.ceil(sum(p[1] for p in probs) - 1e-9))
    base = np.array(fav)
    def r10_ok(M):
        return ((M == 1).sum(axis=1) <= max_x) & ((M != base[None, :]).sum(axis=1) <= R10_CAMBIOS)
    elegidas, puestas = [], set(ya)
    for k_ in range(n):
        restantes = n - k_
        # R3 repartido (3/12): urgencia = parte de las columnas que quedan que TIENE que salir del favorito en cada partido.
        # Se cambia a la fuerza solo cuando ya no hay margen (urgencia ≥ 1); antes se premia salir donde hay urgencia,
        # para que los cambios se repartan entre columnas y no se amontonen al final (columnas con 7-10 X).
        urg = np.array([max(0.0, (cuenta[i] + restantes - lim[i]) / restantes) for i in range(14)])
        C = C0.copy()
        for i in range(14):
            if urg[i] >= 1 - 1e-9:
                C[C[:, i] == fav[i], i] = seg[i]
        if R10:  # coherencia: si el cambio forzado rompe R10, se queda la candidata original; si tampoco cabe, fuera
            ok_s, ok_0 = r10_ok(C), r10_ok(C0)
            C = np.where(ok_s[:, None], C, C0)
            fuera = ~(ok_s | ok_0)
        gan = np.zeros(len(C))
        for k in range(0, len(C), 200):
            gan[k:k + 200] = (((Y[:, None, :] == C[None, k:k + 200, :]).sum(axis=2) >= 13) & ~hecho[:, None]).sum(axis=0)
        pc = np.prod(P[np.arange(14), C], axis=1)
        dev = (C != base[None, :]).astype(float)
        gan = gan / max(gan.max(), 1) + pc / pc.max() * 0.5 + R3_PESO * (dev @ urg)
        if R10:
            gan[fuera] = -1
        txt = ["".join(S[v] for v in row) for row in C]
        for j, t in enumerate(txt):
            if t in puestas: gan[j] = -1
        j = int(np.argmax(gan))
        if gan[j] < 0:
            break
        elegidas.append(txt[j]); puestas.add(txt[j])
        hecho |= (Y == C[j]).sum(axis=1) >= 13
        for i in range(14):
            cuenta[i] += int(C[j, i] == fav[i])
    return elegidas


SOLO_REDUCIDAS_LAE = False  # derogada por R22 (abajo). Era: Carlos 1/12/2026: solo reducciones autorizadas LAE (1.ª-6.ª), solas o + sencillas; nada de directas ni solo sencillas

SIN_REDUCIDAS = True  # R22, Carlos 21/12/2026: nada de reducidas ni directas, solo sencillas. El boleto vigente sale de boleto_r17.sencillas


def formatos(probs, Y, presupuesto=PRESUPUESTO_MAX):
    """Todos los formatos de R6 que caben en el presupuesto. Se optimiza con muestras distintas de las de evaluar."""
    Y = muestras(probs, N_OPT, semilla=7)
    max_ap = int(presupuesto / PRECIO + 1e-9)
    bo.CODIGOS = getattr(bo, "CODIGOS", None) or {"R1": bo.ternario42(), "R2": bo.hamming74(), "R3": bo.codigo_cubridor(3, 3)}
    out = {}
    if SIN_REDUCIDAS:
        out[f"{max_ap} sencillas optimizadas"] = optimizadas(probs, max_ap, Y)
        out[f"{max_ap} sencillas más probables"] = qc.columnas_mas_probables(probs, max_ap)
        return out
    for nombre, d, t, cod in [("Directa 3 dobles + 1 triple", 3, 1, None), ("Directa 4 dobles", 4, 0, None),
                              ("Directa 1 doble + 2 triples", 1, 2, None), ("Reducida 3 (3 dobles + 3 triples)", 3, 3, "R3"),
                              ("Reducida 2 (7 dobles)", 7, 0, "R2"), ("Reducida 1 (4 triples)", 0, 4, "R1")]:
        if SOLO_REDUCIDAS_LAE and cod is None:
            continue
        _, dob, tri, cols = bo.candidatos(probs, d, t, cod, set())
        if len(cols) > max_ap:
            continue
        out[f"{nombre} · {len(cols)} ap."] = cols
        resto = max_ap - len(cols)
        if resto >= 4:
            extra = optimizadas(probs, resto, Y, ya=cols)
            out[f"{nombre} + {len(extra)} sencillas optimizadas"] = cols + extra
    if SOLO_REDUCIDAS_LAE:
        return out
    out[f"{max_ap} sencillas optimizadas"] = optimizadas(probs, max_ap, Y)
    out[f"{max_ap} sencillas más probables"] = qc.columnas_mas_probables(probs, max_ap)
    return out


EFICIENCIA_MIN = 0.5


def presupuesto_r7(probs):
    """R7: 6, 12 o 18 € según lo que rinde cada bloque de 8 sencillas optimizadas."""
    Y = muestras(probs, N_OPT, semilla=7); Ye = muestras(probs)
    p13 = {n: evaluar(probs, optimizadas(probs, n, Y), Ye)["p13"] for n in (8, 16, 24)}
    base = p13[8] / 8
    n = 8
    for m in (16, 24):
        if (p13[m] - p13[m - 8]) / 8 >= EFICIENCIA_MIN * base:
            n = m
        else:
            break
    return PRECIO * n, p13


R15 = False  # derogada por R22 (sin reducidas). Era: Carlos 7/12/2026 (tarjeta): la Reducida 3 oficial sola compite aunque no cumpla R3 (diversificar); gana si da más P(≥13).
# modelo/caida_columnas/backtest_estructuras.py, 165 jornadas reales 2019-26: P(≥13) 0,646→0,748 %, P(14) +22 % en las dos mitades;
# a cambio, P(todas <10) 60,5→64,8 %.


def decidir(probs, presupuesto=PRESUPUESTO_MAX):
    Y = muestras(probs)
    tabla = []
    for nombre, cols in formatos(probs, Y, presupuesto).items():
        r = evaluar(probs, cols, Y)
        inc = diversidad(probs, cols)
        tabla.append({"formato": nombre, "apuestas": len(cols), "coste": PRECIO * len(cols), **r,
                      "cumple_R3": not inc, "incumple": inc, "columnas": cols})
    validos = [t for t in tabla if (t["cumple_R3"] or (R15 and t["formato"].startswith("Reducida 3") and "sencillas" not in t["formato"]))
               and t["coste"] <= presupuesto + 1e-9]
    if not validos and R10:  # R10 manda: el formato con menos partidos fuera de R3
        caben = [t for t in tabla if t["coste"] <= presupuesto + 1e-9]
        m = min(len(t["incumple"]) for t in caben)
        validos = [t for t in caben if len(t["incumple"]) == m]
    if not validos:  # no debería pasar: las sencillas optimizadas se construyen dentro de los topes
        raise SystemExit("Ningún formato cumple R3: revisar " + ", ".join(f"{t['formato']} {t['incumple']}" for t in tabla))
    el = max(validos, key=lambda t: (round(t["p13"], 3), t["p14"], t["p12"]))
    return el, tabla


R12 = True  # modelo/medir_como_casas.py (3/12/2026): X ×0,82 con favorito de las casas al 65-75 % en Liga
R16 = True  # 8/12/2026 (modelo/favorito_europa.py): en Champions, Europa y Conference el favorito de las casas gana más de lo que da la cuota (1.967 partidos 2019-26 + 252 de 2026/27). Peso del favorito ×e^0,189; mejora el log-loss en las dos mitades y en 2026/27.
R16_ALFA = 0.189
R11 = True  # modelo/movimiento_cuotas.py: 5.878 partidos de Primera y Segunda, mejora fuera de muestra con w = 0,4


def probabilidades(partidos, casas=True):
    """R5b: la P de las casas (sin margen) si el partido la trae; si no, la de la mesa."""
    out = []
    for x in partidos:
        if x.get("p_boleto"):  # excepción medida y aprobada para ese partido (p. ej. Copa 2.ª eliminatoria, J26)
            out.append(x["p_boleto"]); continue
        m = x.get("mercado") if casas else None
        if m and len(m) == 3:
            m = [v / sum(m) for v in m]
            a = x.get("mercado_apertura")  # R11 (3/12/2026): favorito de la apertura (2+ días antes) que se aleja ≥ 4 puntos
            if a and len(a) == 3 and R11:
                a = [v / sum(a) for v in a]; f = max(range(3), key=lambda i: a[i])
                if m[f] - a[f] <= -0.04:
                    m = [mi + 0.4 * (ai - mi) for mi, ai in zip(m, a)]
            # R12b (3/12/2026, modelo/medir_como_casas.py): favorito de las casas entre 65 y 75 % en Liga → X ×0,82.
            # Las casas dan X 19 % y sale 15 % (393 partidos 2019-26, igual en las dos mitades; 16.862 partidos 2005-26 en cuotas-historicas.md).
            if R12 and 0.65 <= max(m) < 0.75 and x.get("competicion") in ("Primera", "Segunda"):
                m = [m[0], m[1] * 0.82, m[2]]; m = [v / sum(m) for v in m]
            if R16 and x.get("competicion") in ("Champions", "Europa League", "Conference League"):
                f = 0 if m[0] >= m[2] else 2; m = list(m); m[f] *= math.exp(R16_ALFA); m = [v / sum(m) for v in m]
            out.append(r19(x, r20(x, m)))
        else:
            out.append(r19(x, x["p"]))
    return out


R19 = True  # 13/12/2026 (analisis/x-sorpresas-j29.md): 15.675 partidos, dos mitades, k = 0,04 en las dos
R20 = False  # QUITADA 1/1/2027 (auditoría externa): en 2023-26 resta 0,0005 ± 0,0004 por partido. Entró el 13/12/2026 (analisis/x-colocacion-1312.md)
def r20(x, m):
    """R20: con cuota, |P1 − P2| < 0,10 y P(menos de 2,5) ≥ 0,55 (campo 'menos25', casas sin margen) → X ×1,08, restada del 1 y del 2 en proporción. Sin el dato no se aplica."""
    u = x.get("menos25")
    if not R20 or u is None or abs(m[0] - m[2]) >= 0.10 or u < 0.55: return m
    x2 = min(m[1] * 1.08, 0.99); r = (1 - x2) / (m[0] + m[2]); return [m[0] * r, x2, m[2] * r]

def r19(x, p):
    """R19: equipo que ganó su último partido con < 30 % de las casas → su victoria ×0,96 y la diferencia pasa a la X (campo 'r19': '1' o '2')."""
    s = x.get("r19")
    if not R19 or s not in ("1", "2"): return p
    i = 0 if s == "1" else 2; q = list(p); d = q[i] * 0.04; q[i] -= d; q[1] += d; return q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jornada"); ap.add_argument("--guardar", action="store_true")
    ap.add_argument("--presupuesto", type=float, help="por defecto lo fija R7")
    ap.add_argument("--solo-mesa", action="store_true", help="no aplicar R5b (probabilidades de las casas)")
    ap.add_argument("--sin-r10", action="store_true", help="sin la coherencia de R10 (X y cambios por columna)")
    a = ap.parse_args()
    global R10, TOPES
    if a.sin_r10: R10 = False
    elif os.environ.get("TOPES_R10", "1") == "1": TOPES = TOPES_R10
    d = json.load(open(a.jornada, encoding="utf-8"))
    probs = probabilidades(d["partidos"], not a.solo_mesa)
    n_casas = sum(1 for x in d["partidos"] if x.get("mercado")) if not a.solo_mesa else 0
    if n_casas:
        print(f"R5b: {n_casas} de 14 partidos con la probabilidad de las casas")
    global TOPES_JORNADA
    TOPES_JORNADA = topes_partidos(d["partidos"])
    if a.presupuesto is None:
        a.presupuesto, p13 = presupuesto_r7(probs)
        print("R7: P(≥13) con 8/16/24 sencillas = " + " / ".join(f"{100 * v:.2f} %" for v in p13.values()) + f" → se juegan {a.presupuesto:.0f} €")
    assert a.presupuesto <= PRESUPUESTO_MAX, f"R1: el tope es {PRESUPUESTO_MAX:.0f} €"
    el, tabla = decidir(probs, a.presupuesto)
    print(f"Jornada {d['jornada']} · reglas de la mesa (R1-R7) · tope {a.presupuesto:.0f} €\n")
    print(f"{'Formato':52s} {'€':>6s} {'P(14)':>13s} {'P(≥13)':>7s} {'P(≥12)':>7s}  R3")
    for t in sorted(tabla, key=lambda t: -t["p13"]):
        print(f"{t['formato']:52s} {t['coste']:6.2f} {'1/' + format(round(1 / t['p14']), ',').replace(',', '.'):>13s} "
              f"{100 * t['p13']:6.2f}% {100 * t['p12']:6.1f}%  {'✓' if t['cumple_R3'] else '✗ ' + str(len(t['incumple'])) + ' partidos'}"
              + ("  ← ELEGIDO" if t is el else ""))
    print(f"\nElegido: {el['formato']} · {el['apuestas']} apuestas · {el['coste']:.2f} €")
    cols = el["columnas"]
    print("\nCobertura por partido (columnas con cada signo):")
    for i, x in enumerate(d["partidos"]):
        cnt = {s: sum(c[i] == s for c in cols) for s in S}
        print(f"  {i + 1:>2} {x['partido']:32s} 1:{cnt['1']:>3} X:{cnt['X']:>3} 2:{cnt['2']:>3}   mesa {'/'.join(f'{100 * v:.0f}' for v in x['p'])}  tope fav {100 * TOPES_JORNADA[i]:.0f} %")
    pl = d.get("pleno", {})
    marc = pl.get("cats") or pl.get("empirica") or {}
    pleno = max(marc, key=marc.get) if marc else pl.get("marcador")
    if not a.solo_mesa and R12:  # R12c (Carlos 3/12/2026): con 1X2 + más/menos de las casas, el Pleno sale del método de las casas
        try:
            from pleno_casas import aplicar
            pc = aplicar(pl)
            if pc: print(f"\nR12c Pleno casas: {pc} (mesa {pleno})"); pleno = pc
        except ImportError:
            pass
    print(f"\nPleno (R4): {pleno} en todas las apuestas")
    if a.guardar:
        d["boleto_mesa"] = {"reglas": "herramientas/reglas_mesa.py (R1-R7, 22/11/2026; R5b casas 24/11)" if n_casas else "herramientas/reglas_mesa.py (R1-R7, 22/11/2026)",
                            "probabilidad": f"casas en {n_casas} partidos, mesa en el resto" if n_casas else "mesa", "formato": el["formato"],
                            "apuestas": el["apuestas"], "coste": el["coste"], "columnas": cols, "pleno": pleno,
                            "p14": round(el["p14"], 6), "p13": round(el["p13"], 4), "p12": round(el["p12"], 4),
                            "comparativa": [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in t.items() if k != "columnas"} for t in tabla]}
        json.dump(d, open(a.jornada, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("Guardado en", a.jornada, "→ boleto_mesa")


if __name__ == "__main__":
    main()
