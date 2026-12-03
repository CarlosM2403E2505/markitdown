#!/usr/bin/env python3
"""R12c Pleno al estilo de las casas (Carlos, 3/12/2026, tarjeta: «Sí, Pleno al estilo casas»).
Con cuota, los goles esperados de cada equipo salen del 1X2 de las casas (sin margen) y de la probabilidad de más de 2,5 goles
(cuota de más/menos 2,5, o sacada del marcador correcto de bet365). Poisson → casillas 0/1/2/M → Pleno = la más probable.
Medido en modelo/medir_como_casas.py: 2.526 partidos 2023-26, log-loss 2,5735 (solo 1X2) → 2,5436; frente a la mesa en 580
partidos 2024-26, +0,022 ± 0,011. Sin cuota, el Pleno sigue siendo el de la mesa.
Uso: python3 herramientas/pleno_casas.py jornadas/jNN/jNN.json [--guardar]"""
import json, math, sys
import numpy as np
from scipy.optimize import least_squares
from scipy.stats import poisson

G = np.arange(11); LAB = "012M"


def _m(l, m):
    M = np.outer(poisson.pmf(G, l), poisson.pmf(G, m)); return M / M.sum()


def over_desde_marcadores(cs):
    """P(más de 2,5) del marcador correcto de bet365 ({'local': {'2-1': 8.5}, 'empate': ..., 'visitante': ...})."""
    pr = {}
    for k, v in cs.items():
        for s, c in v.items():
            a, b = map(int, s.split("-"))
            pr[(b, a) if k == "visitante" else (a, b)] = 1 / c
    t = sum(pr.values()); return sum(v for (a, b), v in pr.items() if a + b > 2) / t


def cats_casas(p1x2, pover):
    p = np.array(p1x2) / sum(p1x2)
    def res(v):
        M = _m(math.exp(v[0]), math.exp(v[1])); i, j = np.indices(M.shape)
        return [M[i > j].sum() - p[0], M[i < j].sum() - p[2], 1.5 * (M[i + j > 2.5].sum() - pover)]
    v = least_squares(res, [0.4, 0.1]).x; l, m = math.exp(v[0]), math.exp(v[1]); M = _m(l, m)
    C = {}
    for i in range(11):
        for j in range(11):
            k = f"{LAB[min(i, 3)]}-{LAB[min(j, 3)]}"; C[k] = C.get(k, 0) + M[i, j]
    return {k: round(float(v), 4) for k, v in C.items()}, round(l, 3), round(m, 3)


def aplicar(pl):
    """Rellena pl['cats_casas'] y pl['marcador_casas'] si hay 1X2 y más/menos (o marcador correcto). Devuelve el marcador o None."""
    p = pl.get("mercado")
    pov = pl.get("mercado_over25")
    if pov is None and pl.get("marcador_correcto_cuotas"): pov = over_desde_marcadores(pl["marcador_correcto_cuotas"])
    if not p or pov is None: return None
    C, l, m = cats_casas(p, pov)
    pl.update(cats_casas=C, lambdas_casas=[l, m], over25_casas=round(pov, 4), marcador_casas=max(C, key=C.get))
    return pl["marcador_casas"]


if __name__ == "__main__":
    f = sys.argv[1]; d = json.load(open(f, encoding="utf-8")); pl = d["pleno"]
    r = aplicar(pl)
    if r is None: sys.exit("Sin 1X2 + más/menos de las casas: el Pleno sigue siendo el de la mesa.")
    top = sorted(pl["cats_casas"].items(), key=lambda kv: -kv[1])[:4]
    print(f"Pleno {pl['partido']}: λ {pl['lambdas_casas']} · más de 2,5 {pl['over25_casas']:.3f} · " + ", ".join(f"{k} {100*v:.1f} %" for k, v in top))
    if "--guardar" in sys.argv: json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
