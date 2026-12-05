"""Dixon-Coles para el Pleno (5/12/2026, Carlos «con la actual»): ¿la corrección de marcadores bajos mejora R12c?
Uso: python3 modelo/dixon_coles_pleno.py [jornadas/j27/j27.json]
Datos: football-data.co.uk (clase B), Primera y Segunda 2019-26, cuotas de cierre bet365 (1X2 Shin + más/menos 2,5).
rho se ajusta en 2019-23 y se prueba en 2023-26 (fuera de muestra). Dos variantes:
 A) DC con las mismas λ de R12c (solo se corrige 0-0/1-0/0-1/1-1);
 B) DC con λ reajustadas para que el 1X2 y el más/menos sigan siendo los de las casas.
Métrica: log-loss del Pleno (16 casillas 0/1/2/M), acierto del marcador más probable y acierto con 2 marcadores (top-2).
Entra como regla solo si mejora fuera de muestra de forma clara (mejora > 2 errores estándar y sube el acierto)."""
import csv, glob, json, math, os, sys
import numpy as np
from scipy.optimize import least_squares, minimize_scalar, brentq
from scipy.stats import poisson

Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(Q, "datos", "cuotas_movimiento")
N = 11; G = np.arange(N); I, J = np.indices((N, N)); LAB = "012M"
CAT = np.minimum(I, 3) * 4 + np.minimum(J, 3)


def fnum(r, k):
    try: return float(r[k])
    except (KeyError, ValueError, TypeError): return None


def shin(o):
    q = 1 / o; S = q.sum()
    g = lambda z: (np.sqrt(z * z + 4 * (1 - z) * q * q / S) - z) / (2 * (1 - z))
    try: z = brentq(lambda z: g(z).sum() - 1, 0, 0.4)
    except ValueError: return q / S
    p = g(z); return p / p.sum()


def mat(l, m, rho=0.0):
    M = np.outer(poisson.pmf(G, l), poisson.pmf(G, m))
    if rho:
        M[0, 0] *= max(1 - l * m * rho, 1e-6); M[0, 1] *= max(1 + l * rho, 1e-6)
        M[1, 0] *= max(1 + m * rho, 1e-6); M[1, 1] *= max(1 - rho, 1e-6)
    return M / M.sum()


def lam(p, pov, rho=0.0, x0=(0.3, 0.1)):
    def res(v):
        M = mat(math.exp(v[0]), math.exp(v[1]), rho)
        return [M[I > J].sum() - p[0], M[I < J].sum() - p[2], 1.5 * (M[I + J > 2.5].sum() - pov)]
    r = least_squares(res, x0); return math.exp(r.x[0]), math.exp(r.x[1])


def pleno(M):
    return np.bincount(CAT.ravel(), weights=M.ravel(), minlength=16)


def cargar():
    R = []
    for fn in sorted(glob.glob(os.path.join(D, "*.csv"))):
        s = os.path.basename(fn)[4:8]
        for r in csv.DictReader(open(fn, encoding="utf-8-sig", errors="replace")):
            try: hg, ag = int(r["FTHG"]), int(r["FTAG"])
            except (KeyError, ValueError): continue
            o = [fnum(r, k) for k in ("B365CH", "B365CD", "B365CA")]; ou = [fnum(r, k) for k in ("B365C>2.5", "B365C<2.5")]
            if None in o or None in ou: continue
            q = 1 / np.array(ou)
            R.append(dict(s=s, c=min(hg, 3) * 4 + min(ag, 3), p=shin(np.array(o)), pov=q[0] / q.sum()))
    for x in R: x["L"] = lam(x["p"], x["pov"])
    return R


def score(sel, fP):
    L, H1, H2 = [], [], []
    for x in sel:
        P = fP(x); o = np.argsort(-P)
        L.append(-math.log(max(P[x["c"]], 1e-9))); H1.append(o[0] == x["c"]); H2.append(x["c"] in o[:2])
    return np.array(L), 100 * np.mean(H1), 100 * np.mean(H2)


def fA(rho): return lambda x: pleno(mat(*x["L"], rho))
def fB(rho): return lambda x: pleno(mat(*lam(x["p"], x["pov"], rho, tuple(map(math.log, x["L"]))), rho))


if __name__ == "__main__":
    R = cargar(); tr = [x for x in R if x["s"] < "2324"]; te = [x for x in R if x["s"] >= "2324"]
    print(f"Partidos con 1X2 + más/menos de cierre: ajuste {len(tr)} (2019-23), prueba {len(te)} (2023-26)")
    B0, a1, a2 = score(te, fA(0)); print(f"Base R12c: log-loss {B0.mean():.4f} · acierto 1 marcador {a1:.1f} % · 2 marcadores {a2:.1f} %")
    out = {"ajuste": len(tr), "prueba": len(te), "base": dict(logloss=round(B0.mean(), 4), top1=round(a1, 1), top2=round(a2, 1))}
    for nom, f in (("A", fA), ("B", fB)):
        rho = minimize_scalar(lambda r: score(tr, f(r))[0].mean(), bounds=(-0.3, 0.15), method="bounded", options=dict(xatol=0.004)).x
        B1, b1, b2 = score(te, f(rho)); d = B0 - B1
        print(f"DC-{nom}: rho={rho:+.3f} · mejora {d.mean():+.4f} ± {d.std()/len(d)**.5:.4f} · acierto 1 marcador {a1:.1f} → {b1:.1f} % · 2 marcadores {a2:.1f} → {b2:.1f} %")
        out[nom] = dict(rho=round(rho, 3), mejora=round(d.mean(), 4), ee=round(d.std() / len(d) ** .5, 4), top1=round(b1, 1), top2=round(b2, 1))
    if len(sys.argv) > 1:
        pl = json.load(open(sys.argv[1], encoding="utf-8"))["pleno"]; p = np.array(pl["mercado"]); pov = pl["over25_casas"]
        for nom, rho in (("R12c", 0.0), ("DC-A", out["A"]["rho"]), ("DC-B", out["B"]["rho"])):
            l, m = pl["lambdas_casas"] if nom != "DC-B" else lam(p, pov, rho, tuple(map(math.log, pl["lambdas_casas"])))
            P = pleno(mat(l, m, rho)); o = np.argsort(-P)[:4]
            txt = ", ".join(f"{LAB[k//4]}-{LAB[k%4]} {100*P[k]:.1f} %" for k in o)
            print(f"{pl['partido']} {nom}: {txt}"); out.setdefault("pleno", {})[nom] = {f"{LAB[k//4]}-{LAB[k%4]}": round(100 * P[k], 1) for k in o}
    json.dump(out, open(os.path.join(Q, "datos", "dixon_coles_pleno.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
