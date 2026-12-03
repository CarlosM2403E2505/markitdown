#!/usr/bin/env python3
"""R11 · Movimiento de cuotas (idea de Carlos, 3/12/2026): ¿la cuota de 2+ días antes y su movimiento hasta el cierre
dicen algo que la cuota final no diga?
Datos: football-data.co.uk, Primera y Segunda 2019/20-2025/26, bet365 apertura (B365H/D/A) y cierre (B365CH/D/A), clase B.
Copia en datos/cuotas_movimiento/*.csv. Prueba fuera de muestra: se ajusta en 2019-23 y se mide en 2023-26.
Uso: python3 modelo/movimiento_cuotas.py   (desde quiniela/)"""
import csv, glob, math, os
import numpy as np
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "datos", "cuotas_movimiento")
R = []
for f in sorted(glob.glob(os.path.join(D, "*.csv"))):
    s = os.path.basename(f).split("_")[1][:4]
    for r in csv.DictReader(open(f, encoding="latin-1")):
        try:
            o = [1 / float(r[k]) for k in ("B365H", "B365D", "B365A")]; c = [1 / float(r[k]) for k in ("B365CH", "B365CD", "B365CA")]
            y = "HDA".index(r["FTR"])
        except (KeyError, ValueError):
            continue
        R.append((s, np.array(o) / sum(o), np.array(c) / sum(c), y))
A = [x for x in R if x[0] < "2324"]; B = [x for x in R if x[0] >= "2324"]
L = lambda xs, w=0.0: float(np.mean([-math.log((c + w * (o - c))[y]) for _, o, c, y in xs]))
print(f"N {len(R)} ({len(A)} ajuste 2019-23, {len(B)} prueba 2023-26)")
print(f"Log-loss apertura / cierre · 2019-23: {L(A, 1):.4f} / {L(A):.4f} · 2023-26: {L(B, 1):.4f} / {L(B):.4f}")
for th in (0.04, 0.06, 0.08):
    sel = lambda xs: [x for x in xs if x[2][x[1].argmax()] - x[1][x[1].argmax()] <= -th]
    a, b = sel(A), sel(B)
    w = min(np.linspace(0, 1, 21), key=lambda w: L(a, w))
    print(f"Favorito que se aleja ≥{th*100:.0f} pts: N {len(a)}/{len(b)} · w {w:.2f} · prueba cierre {L(b):.4f} → mezcla {L(b, w):.4f}")
for nm, xs in (("2019-23", A), ("2023-26", B)):
    for lo, hi, t in ((-1, -0.06, "se aleja ≥6"), (0.06, 1, "se acerca ≥6")):
        m = [x for x in xs if lo < x[2][x[1].argmax()] - x[1][x[1].argmax()] <= hi]
        f = lambda k: np.mean([x[k][x[1].argmax()] for x in m])
        print(f"{nm} favorito {t}: N {len(m)} · apertura {f(1):.3f} · cierre {f(2):.3f} · real {np.mean([x[3] == x[1].argmax() for x in m]):.3f}")
