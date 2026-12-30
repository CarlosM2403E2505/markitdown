import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boleto_r17 as br


def comprueba(P, viejas=False):
    r = br.sencillas(P, x4=viejas, r18=viejas); c = r["columnas"]; P = np.array(P)
    assert len(c) == len(set(c)) == 24 and not r["avisos"], r["avisos"]
    if viejas: assert sum(x.count("X") >= 4 for x in c) >= 12                         # R21 (quitada el 30/12)
    else: assert all(x.count("X") <= r["x_max"] for x in c)                           # R10
    assert all(sum(a != b for a, b in zip(x, r["base"])) <= 4 for x in c)             # R10
    for i in range(14):
        veces = max(sum(x[i] == s for x in c) for s in "1X2")
        assert veces <= (r["tope"] if P[i].max() < 0.62 else 23)                      # R18 (quitada) y ningún signo en las 24
    b = br.en_boletos(c)
    assert [len(x) for x in b] == [8, 8, 8] and sorted(sum(b, [])) == sorted(c)


def test_aleatorias():
    rng = np.random.default_rng(1)
    for _ in range(6): comprueba(rng.dirichlet([3, 1.8, 2.2], 14).clip(0.04).tolist() and (lambda q: (q / q.sum(1, keepdims=True)).tolist())(rng.dirichlet([3, 1.8, 2.2], 14).clip(0.04)))


def test_muchos_fijos(): comprueba([[0.75, 0.15, 0.10]] * 12 + [[0.4, 0.3, 0.3]] * 2)


def test_viejas(): comprueba([[0.42, 0.28, 0.30]] * 14, True)


def test_todo_abierto(): comprueba([[0.42, 0.28, 0.30]] * 14)
