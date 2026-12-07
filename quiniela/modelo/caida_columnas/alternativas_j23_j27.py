"""Parte C: en J23-J27, ¿qué habría dado cada estructura de 18 € con la P de las casas de esa jornada? Esperado y real.
J27: lo pendiente del lunes se cuenta como «máximo posible». Uso (desde quiniela/): python3 modelo/caida_columnas/alternativas_j23_j27.py"""
import json, os, sys
import numpy as np
Q = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("NOPT", "6000")
src = open(os.path.join(Q, "modelo", "caida_columnas", "backtest_estructuras.py"), encoding="utf-8").read()
src = src[:src.index("filas = {}")] + src[src.index("def r1(p)"):src.index("def uno(b)")]
ns = {"__file__": os.path.join(Q, "modelo", "caida_columnas", "backtest_estructuras.py")}; exec(src, ns)
rm, EST = ns["rm"], ns["EST"]
SEL = ("E0", "E1", "E2", "E5", "E6"); EST = {k: v for k, v in EST.items() if k.split()[0] in SEL}
out = {}
for j in (23, 24, 25, 26, 27):
    d = json.load(open(os.path.join(Q, "jornadas", f"j{j}", f"j{j}.json"), encoding="utf-8"))
    probs = [[float(v) for v in (p.get("mercado") or p.get("p"))] for p in d["partidos"][:14]]
    real = [p.get("resultado") for p in d["partidos"][:14]]; kn = [i for i, r in enumerate(real) if r]
    R = np.array(["1X2".index(real[i]) for i in kn])
    Y = rm.muestras(probs, rm.N_OPT, semilla=7); Ye = rm.muestras(probs, 40000, semilla=24); out[f"J{j}"] = {}
    for k, fn in EST.items():
        cols = fn(probs, Y); C = rm.a_idx(cols)
        H = (Ye[:, None, :] == C[None]).sum(axis=2).max(axis=1)
        h = (C[:, kn] == R).sum(axis=1)
        out[f"J{j}"][k.split()[0]] = {"P>=10": round(float((H >= 10).mean()), 3), "P>=12": round(float((H >= 12).mean()), 4),
            "P>=13": round(float((H >= 13).mean()), 4), "P14": round(sum(rm.pcol(probs, c) for c in set(cols)), 5),
            "mejor_real": int(h.max()), "max_posible": int(h.max() + 14 - len(kn)), "columnas_vivas_10": int((h + 14 - len(kn) >= 10).sum())}
    print(f"J{j}", json.dumps(out[f"J{j}"], ensure_ascii=False), flush=True)
json.dump(out, open(os.path.join(Q, "datos", "caida_columnas_j23_j27.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
