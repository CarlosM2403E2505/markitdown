#!/usr/bin/env python3
"""Medir como las casas (Carlos, 3/12/2026: «tenemos que aprender a medir como miden las casas»).
Cuatro pruebas con los datos de football-data.co.uk (clase B, datos/cuotas_movimiento/*.csv, Primera y Segunda 2019/20-2025/26):
  1. Quitar el margen: proporcional (el de ahora) frente a potencia, Shin y odds-ratio, en bet365, Pinnacle y la media.
  2. Qué casa es la más fina al cierre (bet365, Pinnacle, media) y si mezclarlas ayuda.
  3. Modelo propio al estilo de las casas: ratings dinámicos de ataque/defensa (Poisson, como un Elo de goles) con goles y
     tiros a puerta, y ratings sacados del propio mercado (hándicap asiático de cierre). ¿Mejoran la cuota de cierre mezclados?
  4. Pleno al 15 (0/1/2/M): goles esperados sacados solo del 1X2 (lo de ahora) frente a 1X2 + más/menos 2,5 de cierre
     (como monta la casa su marcador correcto), con y sin corrección Dixon-Coles. Y frente a las lambdas de la mesa 2024-26.
Ajuste en 2019-23, prueba en 2023-26 (fuera de muestra). Uso: python3 modelo/medir_como_casas.py  (desde quiniela/)"""
import csv, glob, json, math, os, collections
import numpy as np
from scipy.optimize import brentq, minimize_scalar, least_squares
from scipy.stats import poisson

Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(Q, "datos", "cuotas_movimiento")
G = np.arange(11)


def f(r, k):
    try:
        v = float(r[k]); return v if v > 1 else None
    except (KeyError, ValueError, TypeError):
        return None


R = []
for fn in sorted(glob.glob(os.path.join(D, "*.csv"))):
    div, s = os.path.basename(fn)[:3], os.path.basename(fn)[4:8]
    for r in csv.DictReader(open(fn, encoding="latin-1")):
        try:
            hg, ag = int(r["FTHG"]), int(r["FTAG"])
        except (KeyError, ValueError):
            continue
        d = r["Date"].split("/"); d = f"{'20' + d[2] if len(d[2]) == 2 else d[2]}-{d[1]}-{d[0]}"
        x = dict(div=div, s=s, date=d, h=r["HomeTeam"], a=r["AwayTeam"], hg=hg, ag=ag, y=0 if hg > ag else 1 if hg == ag else 2)
        for k in ("HST", "AST", "HS", "AS"):
            try: x[k] = int(r[k])
            except (KeyError, ValueError): x[k] = None
        for nm, ks in (("b365", ("B365CH", "B365CD", "B365CA")), ("ps", ("PSCH", "PSCD", "PSCA")), ("avg", ("AvgCH", "AvgCD", "AvgCA")),
                       ("b365o", ("B365H", "B365D", "B365A"))):
            o = [f(r, k) for k in ks]; x[nm] = None if None in o else np.array(o)
        for nm, ks in (("ou", ("B365C>2.5", "B365C<2.5")), ("pou", ("PC>2.5", "PC<2.5")), ("ah", ("PCAHH", "PCAHA"))):
            o = [f(r, k) for k in ks]; x[nm] = None if None in o else np.array(o)
        try: x["ahl"] = float(r["AHCh"])
        except (KeyError, ValueError): x["ahl"] = None
        R.append(x)
R.sort(key=lambda x: x["date"])
A = lambda xs: [x for x in xs if x["s"] < "2324"]
B = lambda xs: [x for x in xs if x["s"] >= "2324"]
ll = lambda p, y: -math.log(max(p[y], 1e-9))


# ---------- 1. Quitar el margen ----------
def prop(o): q = 1 / o; return q / q.sum()
def power(o):
    q = 1 / o; k = brentq(lambda k: (q ** k).sum() - 1, 1, 5); return q ** k
def shin(o):
    q = 1 / o; S = q.sum()
    g = lambda z: (np.sqrt(z * z + 4 * (1 - z) * q * q / S) - z) / (2 * (1 - z))
    z = brentq(lambda z: g(z).sum() - 1, 0, 0.4); p = g(z); return p / p.sum()
def oddsr(o):
    q = 1 / o; h = lambda c: q / (c + q - c * q)
    c = brentq(lambda c: h(c).sum() - 1, 1, 10); return h(c)
def guard(fn):
    def g(o):
        if (1 / o).sum() <= 1.0001: return prop(o)
        try: return fn(o)
        except ValueError: return prop(o)
    return g
power, shin, oddsr = guard(power), guard(shin), guard(oddsr)
MET = dict(proporcional=prop, potencia=power, shin=shin, odds_ratio=oddsr)

print("1 · QUITAR EL MARGEN (log-loss, menos es mejor) · ajuste 2019-23 / prueba 2023-26")
for src in ("b365", "ps", "avg"):
    xs = [x for x in R if x[src] is not None]
    lin = []
    for nm, fn in MET.items():
        a = np.mean([ll(fn(x[src]), x["y"]) for x in A(xs)]); b = np.mean([ll(fn(x[src]), x["y"]) for x in B(xs)])
        lin.append(f"{nm} {a:.4f}/{b:.4f}")
    mg = np.mean([(1 / x[src]).sum() - 1 for x in xs])
    print(f"  {src:5s} (N {len(xs)}, margen {mg*100:.1f} %): " + " · ".join(lin))

# ---------- 2. La casa más fina ----------
print("\n2 · LA CASA MÁS FINA AL CIERRE (Shin) y mezcla")
xs = [x for x in R if x["b365"] is not None and x["ps"] is not None and x["avg"] is not None]
for src in ("b365o", "b365", "ps", "avg"):
    ys = [x for x in xs if x[src] is not None]
    print(f"  {src:5s}: {np.mean([ll(shin(x[src]), x['y']) for x in A(ys)]):.4f} / {np.mean([ll(shin(x[src]), x['y']) for x in B(ys)]):.4f}")
mix = lambda x, w: (lambda p: p / p.sum())(np.exp((1 - w) * np.log(shin(x["b365"])) + w * np.log(shin(x["ps"]))))
w = minimize_scalar(lambda w: np.mean([ll(mix(x, w), x["y"]) for x in A(xs)]), bounds=(0, 1), method="bounded").x
print(f"  mezcla bet365+Pinnacle (peso Pinnacle {w:.2f}): prueba {np.mean([ll(mix(x, w), x['y']) for x in B(xs)]):.4f}")
# calibración por tramos del favorito (bet365 Shin, todo)
print("  calibración bet365 cierre (Shin) por tramo del favorito, todo 2019-26:")
for lo, hi in ((0, .45), (.45, .55), (.55, .65), (.65, .75), (.75, 1)):
    m = [x for x in xs if lo <= shin(x["b365"]).max() < hi]
    print(f"    {lo*100:.0f}-{hi*100:.0f} %: N {len(m)} · da {np.mean([shin(x['b365']).max() for x in m]):.3f} · gana {np.mean([shin(x['b365']).argmax() == x['y'] for x in m]):.3f}"
          f" · X da {np.mean([shin(x['b365'])[1] for x in m]):.3f} sale {np.mean([x['y'] == 1 for x in m]):.3f}")


# ---------- 3. Modelo propio al estilo de las casas ----------
def p1x2(l, m, k=1.0, rho=0.0):
    M = np.outer(poisson.pmf(G, l), poisson.pmf(G, m))
    if rho:
        M[0, 0] *= 1 - l * m * rho; M[0, 1] *= 1 + l * rho; M[1, 0] *= 1 + m * rho; M[1, 1] *= 1 - rho
    M[np.diag_indices_from(M)] *= k; M /= M.sum()
    i, j = np.indices(M.shape)
    return np.array([M[i > j].sum(), M[i == j].sum(), M[i < j].sum()]), M


def ratings(lr, ws, prom=0.15):
    """Ratings dinámicos de ataque y defensa por división (Poisson online, como un Elo de goles).
    Objetivo de cada partido: (1-ws)·goles + ws·tiros a puerta×conversión. Devuelve λ, μ previos a cada partido."""
    conv = sum(x["hg"] + x["ag"] for x in A(R)) / max(1, sum((x["HST"] or 0) + (x["AST"] or 0) for x in A(R)))
    at, de, hfa, base = collections.defaultdict(float), collections.defaultdict(float), {}, {}
    out = {}
    seen = collections.defaultdict(set)
    for x in R:
        dv = x["div"]; hfa.setdefault(dv, 0.25); base.setdefault(dv, 0.10)
        for t in (x["h"], x["a"]):
            if (dv, t) not in seen[x["s"]] and t not in {u for _, u in seen[x["s"]]}:
                seen[x["s"]].add((dv, t))
                if (dv, t) not in at:  # equipo nuevo en la división: ascendido (peor) o descendido (mejor)
                    up = dv == "SP1"
                    at[(dv, t)] = -prom if up else prom; de[(dv, t)] = prom if up else -prom
        H, Aw = (dv, x["h"]), (dv, x["a"])
        l = math.exp(base[dv] + hfa[dv] + at[H] - de[Aw]); m = math.exp(base[dv] + at[Aw] - de[H])
        out[id(x)] = (l, m)
        th, ta = x["hg"], x["ag"]
        if ws and x["HST"] is not None:
            th = (1 - ws) * th + ws * x["HST"] * conv; ta = (1 - ws) * ta + ws * x["AST"] * conv
        eh, ea = th - l, ta - m
        at[H] += lr * eh; de[Aw] -= lr * eh; at[Aw] += lr * ea; de[H] -= lr * ea
        hfa[dv] += lr * 0.02 * (eh - ea) / 2; base[dv] += lr * 0.02 * (eh + ea) / 2
    return out


def rating_mercado(lr=0.12):
    """Rating de cada equipo sacado del mercado: tras cada partido, la diferencia de goles esperada que da el hándicap
    asiático de cierre (línea + ajuste de precio) corrige el rating (lo que hace el trader para abrir la siguiente línea)."""
    rt, hfa, out = collections.defaultdict(float), collections.defaultdict(lambda: 0.35), {}
    for x in R:
        dv = x["div"]; H, Aw = (dv, x["h"]), (dv, x["a"])
        out[id(x)] = rt[H] - rt[Aw] + hfa[dv]
        if x["ahl"] is None or x["ah"] is None: continue
        q = 1 / x["ah"]; ph = q[0] / q.sum()
        sup = -x["ahl"] + (ph - 0.5) * 2.2  # supremacía esperada por el mercado (goles)
        e = sup - out[id(x)]
        rt[H] += lr * e / 2; rt[Aw] -= lr * e / 2; hfa[dv] += 0.01 * e
    return out


print("\n3 · MODELO PROPIO AL ESTILO DE LAS CASAS (sin cuotas del partido)")
xs = [x for x in R if x["b365"] is not None]
best = None
for lr in (0.03, 0.05, 0.08):
    for ws in (0.0, 0.5):
        o = ratings(lr, ws)
        for k in (1.15, 1.25):
            a = np.mean([ll(p1x2(*o[id(x)], k)[0], x["y"]) for x in A(xs) if x["s"] > "1920"])
            if best is None or a < best[0]: best = (a, lr, ws, k, o)
a, lr, ws, k, O = best
mod = {id(x): p1x2(*O[id(x)], k)[0] for x in xs}
print(f"  ratings goles+tiros (lr {lr}, peso tiros {ws}, X ×{k}): ajuste {a:.4f} · prueba {np.mean([ll(mod[id(x)], x['y']) for x in B(xs)]):.4f}")
MK = rating_mercado()
# supremacía del mercado → 1X2 con un logit ordenado ajustado en 2019-23
def ord_p(s, c1, c2): F = lambda t: 1 / (1 + math.exp(-t)); p2 = F(c1 - s); p1 = 1 - F(c2 - s); return np.array([p1, 1 - p1 - p2, p2])
z = [x for x in xs if x["s"] > "1920"]
fit = least_squares(lambda c: [ll(ord_p(1.6 * MK[id(x)], c[0], c[1]), x["y"]) ** .5 for x in A(z)], [-0.6, 0.6]).x
mkp = {id(x): ord_p(1.6 * MK[id(x)], *fit) for x in xs}
print(f"  rating de mercado (hándicap asiático de partidos anteriores): prueba {np.mean([ll(mkp[id(x)], x['y']) for x in B(xs)]):.4f}")
print(f"  cuota de cierre bet365 (Shin): prueba {np.mean([ll(shin(x['b365']), x['y']) for x in B(xs)]):.4f}"
      f" · apertura bet365: {np.mean([ll(shin(x['b365o']), x['y']) for x in B(xs) if x['b365o'] is not None]):.4f}")
for nm, src in (("ratings goles+tiros", mod), ("rating de mercado", mkp)):
    pool = lambda x, w: (lambda p: p / p.sum())(np.exp((1 - w) * np.log(shin(x["b365"])) + w * np.log(src[id(x)])))
    w = minimize_scalar(lambda w: np.mean([ll(pool(x, w), x["y"]) for x in A(z)]), bounds=(0, .6), method="bounded").x
    a0 = np.mean([ll(shin(x["b365"]), x["y"]) for x in B(xs)]); a1 = np.mean([ll(pool(x, w), x["y"]) for x in B(xs)])
    h = [ll(shin(x["b365"]), x["y"]) - ll(pool(x, w), x["y"]) for x in B(xs)]
    print(f"  cierre + {nm} (peso {w:.2f}): prueba {a0:.4f} → {a1:.4f} (mejora {np.mean(h):+.4f} ± {np.std(h)/len(h)**.5:.4f})")

# mesa (auditoría fuera de muestra 2024-26) frente a cierre y mezcla
M = json.load(open(os.path.join(Q, "datos", "auditoria_ventaja.json")))
Lm = json.load(open(os.path.join(Q, "datos", "auditoria_empates_lambdas.json")))
idx = collections.defaultdict(list)
for x in R: idx[(x["date"], "es.1" if x["div"] == "SP1" else "es.2", x["y"])].append(x)
par = [(m, idx[(m["date"], m["comp"], m["r"])][0]) for m in M if len(idx[(m["date"], m["comp"], m["r"])]) == 1 and idx[(m["date"], m["comp"], m["r"])][0]["b365"] is not None]
if par:
    print(f"  mesa 2024-26 (N {len(par)}): mesa {np.mean([ll(m['p'], x['y']) for m, x in par]):.4f} · cierre {np.mean([ll(shin(x['b365']), x['y']) for m, x in par]):.4f}"
          f" · ratings goles+tiros {np.mean([ll(mod[id(x)], x['y']) for m, x in par]):.4f}")


# ---------- 4. Pleno al 15 ----------
print("\n4 · PLENO AL 15 (casillas 0/1/2/M de cada equipo, 16 posibles) · prueba 2023-26")
cat = lambda g: min(g, 3)
def pleno(M):
    P = np.zeros((4, 4))
    for i in range(11):
        for j in range(11): P[cat(i), cat(j)] += M[i, j]
    return P
def lam_1x2(p, k=1.0):
    r = least_squares(lambda v: p1x2(math.exp(v[0]), math.exp(v[1]), k)[0][[0, 2]] - p[[0, 2]], [0.3, 0.1])
    return math.exp(r.x[0]), math.exp(r.x[1])
def lam_ou(p, pov, rho=0.0):
    def res(v):
        l, m = math.exp(v[0]), math.exp(v[1]); q, Mx = p1x2(l, m, 1.0, rho)
        i, j = np.indices(Mx.shape); return np.r_[q[[0, 2]] - p[[0, 2]], 1.5 * (Mx[i + j > 2.5].sum() - pov)]
    r = least_squares(res, [0.3, 0.1]); return math.exp(r.x[0]), math.exp(r.x[1])
ys = [x for x in R if x["b365"] is not None and x["ou"] is not None]
kX = 1.0
def evalp(sel, fn):
    L, hit = [], []
    for x in sel:
        P = fn(x); c = (cat(x["hg"]), cat(x["ag"]))
        L.append(-math.log(max(P[c], 1e-9))); hit.append(np.unravel_index(P.argmax(), P.shape) == c)
    return np.mean(L), np.mean(hit)
tr = [x for x in A(ys)][::4]  # muestra para ajustar rho (rápido)
def dc_ll(rho):
    s = 0
    for x in tr:
        l, m = lam_ou(shin(x["b365"]), prop(x["ou"])[0], rho); s -= math.log(max(pleno(p1x2(l, m, 1, rho)[1])[cat(x["hg"]), cat(x["ag"])], 1e-9))
    return s / len(tr)
rho = minimize_scalar(dc_ll, bounds=(-0.2, 0.2), method="bounded").x
te = B(ys)
r1 = evalp(te, lambda x: pleno(p1x2(*lam_1x2(shin(x["b365"]), 1.0))[1]))
r2 = evalp(te, lambda x: pleno(p1x2(*lam_ou(shin(x["b365"]), prop(x["ou"])[0]))[1]))
r3 = evalp(te, lambda x: pleno(p1x2(*lam_ou(shin(x["b365"]), prop(x["ou"])[0], rho), 1, rho)[1]))
emp = collections.Counter((cat(x["hg"]), cat(x["ag"])) for x in A(R)); E = np.zeros((4, 4))
for (i, j), n in emp.items(): E[i, j] = n
E /= E.sum()
r4 = evalp(te, lambda x: 0.8 * pleno(p1x2(*lam_ou(shin(x["b365"]), prop(x["ou"])[0], rho), 1, rho)[1]) + 0.2 * E)
print(f"  N {len(te)} · solo 1X2: log-loss {r1[0]:.4f}, acierta el más probable {r1[1]*100:.1f} %")
print(f"  1X2 + más/menos 2,5: {r2[0]:.4f}, {r2[1]*100:.1f} %")
print(f"  1X2 + más/menos 2,5 + Dixon-Coles (rho {rho:.3f}): {r3[0]:.4f}, {r3[1]*100:.1f} %")
print(f"  ídem 80 % + 20 % empírica: {r4[0]:.4f}, {r4[1]*100:.1f} %")
# mesa: sus lambdas 2024-26 (80 % Poisson + 20 % empírica como hace la mesa) frente a 1X2 + O/U en los mismos partidos
idl = collections.defaultdict(list)
for x in ys: idl[(x["date"], "es.1" if x["div"] == "SP1" else "es.2", x["y"])].append(x)
pl = [(l, idl[(l[4], l[3], l[2])][0]) for l in Lm if len(idl[(l[4], l[3], l[2])]) == 1]
if pl:
    a = evalp([x for _, x in pl], lambda x: 0)  if False else None
    Lme, Hme, Lmk, Hmk = [], [], [], []
    for l, x in pl:
        c = (cat(x["hg"]), cat(x["ag"]))
        P = 0.8 * pleno(p1x2(l[0], l[1])[1]) + 0.2 * E
        Lme.append(-math.log(P[c])); Hme.append(np.unravel_index(P.argmax(), P.shape) == c)
        P = 0.8 * pleno(p1x2(*lam_ou(shin(x["b365"]), prop(x["ou"])[0], rho), 1, rho)[1]) + 0.2 * E
        Lmk.append(-math.log(P[c])); Hmk.append(np.unravel_index(P.argmax(), P.shape) == c)
    d = np.array(Lme) - np.array(Lmk)
    print(f"  mismos partidos que la mesa 2024-26 (N {len(pl)}): mesa {np.mean(Lme):.4f} / {np.mean(Hme)*100:.1f} % · casas 1X2+O/U+DC {np.mean(Lmk):.4f} / {np.mean(Hmk)*100:.1f} %"
          f" (ventaja casas {d.mean():+.4f} ± {d.std()/len(d)**.5:.4f})")


# ---------- 5. Sesgo favorito-longshot que queda en la cuota de cierre ----------
print("\n5 · ¿QUEDA SESGO EN LA CUOTA DE CIERRE? (bet365 Shin)")
xs = [x for x in R if x["b365"] is not None]
for nm, sel in (("2019-23", A(xs)), ("2023-26", B(xs))):
    for lo, hi in ((.65, .75), (.75, 1)):
        m = [x for x in sel if lo <= shin(x["b365"]).max() < hi]
        print(f"  {nm} favorito {lo*100:.0f}-{hi*100:.0f} %: N {len(m)} · da {np.mean([shin(x['b365']).max() for x in m]):.3f} · gana {np.mean([shin(x['b365']).argmax() == x['y'] for x in m]):.3f}")
tp = lambda x, T: (lambda p: p / p.sum())(shin(x["b365"]) ** T)
T = minimize_scalar(lambda T: np.mean([ll(tp(x, T), x["y"]) for x in A(xs)]), bounds=(0.8, 1.3), method="bounded").x
h = [ll(shin(x["b365"]), x["y"]) - ll(tp(x, T), x["y"]) for x in B(xs)]
print(f"  afilar la cuota (p^T, T {T:.3f} ajustada en 2019-23): prueba mejora {np.mean(h):+.4f} ± {np.std(h)/len(h)**.5:.4f}")
