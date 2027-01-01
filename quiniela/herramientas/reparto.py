#!/usr/bin/env python3
"""R24 (Carlos 1/1/2027): 24 sencillas con los signos repartidos, sin obligar a 4 X. Busca las 24 columnas que más suben P(≥10)
(y, con peso, P(14)) con un tope de veces por signo en cada partido. Siguen: 18 €, sin reducidas, R10 (≤ 4 cambios, X ≤ esperadas).
Tope: en cada partido el signo principal va como mucho `tope` veces de 24; con ≥ 80 % de probabilidad, 23."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boleto_r17 as br
S = "1X2"


def topes(P, tope, n=24, claro=0.80):
    P = np.asarray(P); T = np.full((14, 3), tope)
    for i in range(14):
        if P[i].max() >= claro: T[i][P[i].argmax()] = n - 1
    return T


def reparto(P, n=24, tope=21, peso14=300.0, sims=30000, semilla=7, vueltas=6, banco=2500):
    P = np.asarray(P, float); P = P / P.sum(1, keepdims=True); base = P.argmax(1); T = topes(P, tope, n)
    C = (base + br._cambios4()) % 3; pr = P[np.arange(14), C].prod(1)
    ok = (C == 1).sum(1) <= max(3, math.ceil(P[:, 1].sum())); C, pr = C[ok], pr[ok]; o = np.argsort(-pr, kind="stable"); C, pr = C[o], pr[o]
    camb = (C != base).sum(1); keep = np.zeros(len(C), bool); keep[:banco // 3] = True
    for k in range(5): keep[np.flatnonzero(camb == k)[:banco // 3]] = True  # también columnas con más cambios: sin ellas no cabe el tope
    for i in range(14):
        for v in range(3): keep[np.flatnonzero(C[:, i] == v)[:40]] = True
    C, pr = C[keep], pr[keep]; K = len(C)
    rng = np.random.default_rng(semilla); Y = (rng.random((sims, 14))[:, :, None] > np.cumsum(P, 1)[None, :, :2]).sum(2)
    uno = np.zeros((K, 42), np.float32); uno[np.arange(K)[:, None], np.arange(14) * 3 + C] = 1
    yo = np.zeros((sims, 42), np.float32); yo[np.arange(sims)[:, None], np.arange(14) * 3 + Y] = 1
    G = ((yo @ uno.T) >= 9.5).astype(np.float32); t = T.ravel()
    valor = lambda sel: float((G[:, sel].max(1)).mean()) + peso14 * float(pr[sel].sum())  # noqa: E731
    # arranque: voraz con castigo por ir por encima del ritmo del tope
    cnt = np.zeros(42); cub = np.zeros(sims, np.float32); sel = []; libre = np.ones(K, bool)
    for k in range(1, n + 1):
        g = ((1 - cub) @ G) / sims + peso14 * pr; exc = np.maximum(cnt + uno - t * k / n, 0).sum(1)
        z = g - 0.02 * exc; z[~libre | ((cnt + uno) > t).any(1)] = -9; j = int(z.argmax())
        if z[j] <= -9: j = int(np.where(libre, -exc, -99).argmax())
        sel.append(j); libre[j] = False; cnt += uno[j]; cub = np.maximum(cub, G[:, j])
    fuera = lambda c: np.maximum(c - t, 0).sum(-1)  # noqa: E731
    for _ in range(vueltas):  # intercambios de una columna: primero cumplir el tope, luego subir el valor
        mejora = False
        for q in range(n):
            a = sel[q]; rest = [x for x in sel if x != a]; c0 = cnt - uno[a]; rem = 1 - G[:, rest].max(1)
            z = (rem @ G) / sims + peso14 * pr - 10 * fuera(c0 + uno); z[rest] = -1e9; j = int(z.argmax())
            if z[j] > z[a] + 1e-9: sel[q] = j; cnt = c0 + uno[j]; mejora = True
        if not mejora: break
    sel = sorted(sel, key=lambda j: -pr[j]); cnt = uno[sel].sum(0)
    return dict(columnas=[''.join(S[v] for v in C[j]) for j in sel], base=''.join(S[v] for v in base), tope=tope,
                veces=[[int(cnt[3 * i + v]) for v in range(3)] for i in range(14)], exceso=int(fuera(cnt)), valor=valor(sel), x_max=max(3, math.ceil(P[:, 1].sum())))
