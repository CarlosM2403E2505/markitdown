"""Datos nuevos para el Pleno (5/12/2026): ¿algo mejora el marcador de las casas (1X2 + más/menos 2,5, R12c)?
Uso: python3 modelo/datos_nuevos_pleno.py [--todo]   (sin --todo solo la prueba 5; con --todo, 0-5, unos 15 min)
Datos: football-data.co.uk (clase B), Primera y Segunda 2019-26. Ajuste 2019-23, prueba 2023-26 (fuera de muestra).
Pruebas: (0) sesgo global de goles, (1) hándicap asiático de cierre, (2) descanso entre partidos de liga,
(3) suerte de cara a puerta (goles frente a tiros a puerta recientes), (4) diferencia apertura-cierre del más/menos.
Métrica: log-loss del Pleno (16 casillas 0/1/2/M) y % de aciertos del marcador más probable. Menos log-loss = mejor.
"""
import csv, glob, math, os, collections, sys
import numpy as np
from scipy.optimize import least_squares, minimize_scalar
from scipy.stats import poisson

Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(Q, "datos", "cuotas_movimiento")
G = np.arange(11); I, J = np.indices((11, 11)); cat = lambda g: min(g, 3)


def f(r, k):
    try:
        v = float(r[k]); return v
    except (KeyError, ValueError, TypeError):
        return None


R = []
for fn in sorted(glob.glob(os.path.join(D, "*.csv"))):
    div, s = os.path.basename(fn)[:3], os.path.basename(fn)[4:8]
    for r in csv.DictReader(open(fn, encoding="utf-8-sig", errors="replace")):
        try: hg, ag = int(r["FTHG"]), int(r["FTAG"])
        except (KeyError, ValueError): continue
        d = r["Date"].split("/"); d = f"{'20' + d[2] if len(d[2]) == 2 else d[2]}-{d[1]}-{d[0]}"
        o = [f(r, k) for k in ("B365CH", "B365CD", "B365CA")]
        ou = [f(r, k) for k in ("B365C>2.5", "B365C<2.5")]; ou0 = [f(r, k) for k in ("B365>2.5", "B365<2.5")]
        ah = [f(r, k) for k in ("PCAHH", "PCAHA")]; ahl = f(r, "AHCh")
        if None in o or None in ou: continue
        R.append(dict(div=div, s=s, date=d, h=r["HomeTeam"], a=r["AwayTeam"], hg=hg, ag=ag, o=np.array(o), ou=np.array(ou),
                      ou0=None if None in ou0 else np.array(ou0), ah=None if None in ah or ahl is None else np.array(ah), ahl=ahl,
                      HST=f(r, "HST"), AST=f(r, "AST")))
R.sort(key=lambda x: x["date"])


def shin(o):
    from scipy.optimize import brentq
    q = 1 / o; S = q.sum()
    g = lambda z: (np.sqrt(z * z + 4 * (1 - z) * q * q / S) - z) / (2 * (1 - z))
    try: z = brentq(lambda z: g(z).sum() - 1, 0, 0.4)
    except ValueError: return q / S
    p = g(z); return p / p.sum()
prop = lambda o: (1 / o) / (1 / o).sum()


def mat(l, m):
    M = np.outer(poisson.pmf(G, l), poisson.pmf(G, m)); return M / M.sum()
def p3(M): return np.array([M[I > J].sum(), M[I == J].sum(), M[I < J].sum()])
def ah_cover(M, h):
    """probabilidad 'sin push' de que cubra el local con hándicap h (líneas de cuarto repartidas)."""
    parts = [h] if abs(h * 2 - round(h * 2)) < 1e-9 else [h - 0.25, h + 0.25]
    w = l = 0.0
    for hh in parts:
        d = I - J + hh; w += M[d > 0].sum(); l += M[d < 0].sum()
    return w / (w + l)


def lam(p, pov, x=None):
    def res(v):
        M = mat(math.exp(v[0]), math.exp(v[1])); q = p3(M)
        r = [q[0] - p[0], q[2] - p[2], 1.5 * (M[I + J > 2.5].sum() - pov)]
        if x is not None: r.append(ah_cover(M, x["ahl"]) - prop(x["ah"])[0])
        return r
    r = least_squares(res, [0.3, 0.1]); return math.exp(r.x[0]), math.exp(r.x[1])


def pleno(M):
    P = np.zeros((4, 4))
    for i in range(11):
        for j in range(11): P[cat(i), cat(j)] += M[i, j]
    return P


# --- rasgos (solo con información anterior al partido) ---
last = {}; ew = collections.defaultdict(lambda: dict(gf=1.3, ga=1.3, sf=4.3, sa=4.3)); a_ = 0.15
for x in R:
    rest = [(x["date"] > last.get(t, "0")) and (np.datetime64(x["date"]) - np.datetime64(last[t])).astype(int) if t in last else 7 for t in (x["h"], x["a"])]
    x["rest"] = [min(int(v), 14) for v in rest]
    H, A_ = ew[x["h"]], ew[x["a"]]
    x["luck"] = (H["gf"] - 0.31 * H["sf"], A_["gf"] - 0.31 * A_["sf"], H["ga"] - 0.31 * H["sa"], A_["ga"] - 0.31 * A_["sa"])
    for t in (x["h"], x["a"]): last[t] = x["date"]
    if x["HST"] is not None and x["AST"] is not None:
        for E, gf, ga, sf, sa in ((H, x["hg"], x["ag"], x["HST"], x["AST"]), (A_, x["ag"], x["hg"], x["AST"], x["HST"])):
            E["gf"] += a_ * (gf - E["gf"]); E["ga"] += a_ * (ga - E["ga"]); E["sf"] += a_ * (sf - E["sf"]); E["sa"] += a_ * (sa - E["sa"])

for x in R:
    x["L"] = lam(shin(x["o"]), prop(x["ou"])[0])
tr = [x for x in R if x["s"] < "2324"]; te = [x for x in R if x["s"] >= "2324"]
print(f"Partidos con 1X2 + más/menos de cierre: ajuste {len(tr)}, prueba {len(te)}")


def score(sel, fl):
    L, H = [], []
    for x in sel:
        P = pleno(mat(*fl(x))); c = (cat(x["hg"]), cat(x["ag"]))
        L.append(-math.log(max(P[c], 1e-9))); H.append(np.unravel_index(P.argmax(), P.shape) == c)
    return np.array(L), np.mean(H)
base_te, hb = score(te, lambda x: x["L"])
print(f"Base casas (R12c): log-loss {base_te.mean():.4f} · acierta el marcador más probable {hb*100:.1f} %\n")


def prueba(nombre, mk, sel_te=None, bounds=(-1, 1)):
    """mk(b) devuelve fl(x) -> lambdas; b se ajusta en 2019-23 y se prueba en 2023-26."""
    b = minimize_scalar(lambda b: score(tr if sel_te is None else [x for x in tr if sel_te(x)], mk(b))[0].mean(), bounds=bounds, method="bounded").x
    T = te if sel_te is None else [x for x in te if sel_te(x)]
    B0, h0 = score(T, lambda x: x["L"]); B1, h1 = score(T, mk(b)); d = B0 - B1
    print(f"{nombre}: b={b:+.3f} · N {len(T)} · mejora {d.mean():+.4f} ± {d.std()/len(d)**.5:.4f} · acierto {h0*100:.1f} → {h1*100:.1f} %")


if "--todo" in sys.argv: prueba("0 Sesgo global de goles (λ×e^b)", lambda b: lambda x: (x["L"][0] * math.exp(b), x["L"][1] * math.exp(b)), bounds=(-0.2, 0.2))
if "--todo" in sys.argv: prueba("0b Empate inflado por la cuota de la X (λ total ×e^(b·(pX-0,27)))", lambda b: lambda x: tuple(v * math.exp(b * (shin(x["o"])[1] - 0.27)) for v in x["L"]), bounds=(-3, 3))
import sys
for x in (R if "--todo" in sys.argv else []):
    x["LA"] = lam(shin(x["o"]), prop(x["ou"])[0], x) if x["ah"] is not None else x["L"]
if "--todo" in sys.argv:
  B1, h1 = score(te, lambda x: x["LA"]); d = base_te - B1
  print(f"1 Hándicap asiático de cierre en el ajuste: mejora {d.mean():+.4f} ± {d.std()/len(d)**.5:.4f} · acierto {hb*100:.1f} → {h1*100:.1f} %")
if "--todo" in sys.argv: prueba("2 Descanso (λ local ×e^(b·(descanso_l-descanso_v)/7))", lambda b: lambda x: (x["L"][0] * math.exp(b * (x["rest"][0] - x["rest"][1]) / 7), x["L"][1] * math.exp(-b * (x["rest"][0] - x["rest"][1]) / 7)))
if "--todo" in sys.argv: prueba("3 Suerte de cara a puerta (λ ×e^(-b·suerte))", lambda b: lambda x: (x["L"][0] * math.exp(-b * (x["luck"][0] + x["luck"][3])), x["L"][1] * math.exp(-b * (x["luck"][1] + x["luck"][2]))))
if "--todo" in sys.argv: prueba("4 Movimiento del más/menos apertura→cierre (λ ×e^(b·Δ))", lambda b: lambda x: tuple(v * math.exp(b * (prop(x["ou"])[0] - prop(x["ou0"])[0])) for v in x["L"]),
       sel_te=lambda x: x["ou0"] is not None, bounds=(-3, 3))

# 5 ¿Cuánto vale la información que llega después de sellar? Apertura (jueves-viernes) frente a cierre.
import csv as _c
op = {}
for fn in sorted(glob.glob(os.path.join(D, "*.csv"))):
    for r in _c.DictReader(open(fn, encoding="utf-8-sig", errors="replace")):
        o = [f(r, k) for k in ("B365H", "B365D", "B365A")]
        if None not in o: op[(r["HomeTeam"], r["AwayTeam"], r["Date"])] = np.array(o)
T = []
for x in te:
    d = x["date"].split("-"); k1 = (x["h"], x["a"], f"{d[2]}/{d[1]}/{d[0]}"); k2 = (x["h"], x["a"], f"{d[2]}/{d[1]}/{d[0][2:]}")
    o = op.get(k1, op.get(k2))
    if o is not None and x["ou0"] is not None: x["LO"] = lam(shin(o), prop(x["ou0"])[0]); T.append(x)
B0, h0 = score(T, lambda x: x["L"]); B1, h1 = score(T, lambda x: x["LO"]); d = B1 - B0
print(f"5 Apertura frente a cierre (N {len(T)}): apertura {B1.mean():.4f} / {h1*100:.1f} % · cierre {B0.mean():.4f} / {h0*100:.1f} % · lo que aporta todo lo que llega después {d.mean():+.4f} ± {d.std()/len(d)**.5:.4f}")
