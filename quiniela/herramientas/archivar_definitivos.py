"""Archiva los pronósticos definitivos de una jornada terminada en app/definitivos.json.

La app «Control Quiniela» los muestra en la sección «Pronósticos definitivos anteriores»,
una entrada por jornada que se despliega al hacer clic.

Uso (desde quiniela/):
    python3 herramientas/archivar_definitivos.py jornadas/j23/j23.json
    python3 herramientas/app_datos.py   # copia el archivo a app/datos/definitivos.json

Cada fila es un partido (1-14) o el Pleno (15) de una jornada, con las probabilidades de las
casas y de la mesa, los signos del boleto, las sencillas (C1..Cn) y el resultado si ya está.
Si la jornada ya estaba archivada, se reemplaza. Si el JSON trae `jugado_real` (boletos sellados
de verdad), se archivan esas columnas y ese Pleno, que son los que se contrastan con los resultados.
"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVO = os.path.join(RAIZ, "app", "definitivos.json")


def filas_jornada(d):
    import boleto_mesa_compat as bmc
    bm = bmc.desde_boleto_mesa(d)
    if bm:
        boleto, cols = bm[0], list(bm[1])
    else:
        boleto = d["boleto_provisional"]
        cols = list(d.get("columnas_individuales") or [])
        if d.get("columna_novena"):
            cols.append(d["columna_novena"])
    j = d["jornada"]
    real = d.get("jugado_real")
    # Carlos 23/11: columnas de mayor a menor acierto esperado por la mesa (lo jugado de verdad conserva su orden).
    _p = {p["n"]: p["p"] for p in d["partidos"]}
    _ac = lambda c: -sum(sum(v for x, v in zip("1X2", _p[n]) if x in c[n - 1]) for n in range(1, 15))
    # Igual que pronosticos_definitivos.py (29/11, la app no coincidía con el artefacto): si boleto_mesa
    # trae 'boletos', se respeta ese reparto y solo se ordena por acierto dentro de cada boleto de 8.
    _bl = d.get("boleto_mesa", {}).get("boletos")
    if boleto.get("reducidas"):  # Carlos 7/12: las reducidas desarrolladas, en el orden de la tabla oficial
        cols = [c for r in boleto["reducidas"] for c in r["columnas"]]
    elif _bl and sorted(sum(_bl, [])) == sorted(cols):
        cols = [c for b in _bl for c in sorted(b, key=_ac)]
    else:
        cols.sort(key=_ac)
    etiquetas = [f"C{i + 1}" for i in range(len(cols))]
    titulo_s = None
    if boleto.get("reducidas"):
        etiquetas = [f"B{k + 1}·{i + 1}" for k, r in enumerate(boleto["reducidas"]) for i in range(len(r["columnas"]))]
        titulo_s = f'Las {len(boleto["reducidas"])} reducidas desarrolladas en columnas sueltas · {len(cols)} apuestas (B1·1 = boleto 1, columna 1)'
    if real:
        # Boletos sellados de verdad (fotos de Carlos): las sencillas y el coste son los jugados.
        cols, etiquetas = list(real["sencillas"]), list(real.get("etiquetas") or [f"C{i + 1}" for i in range(len(real["sencillas"]))])
        boleto = {**boleto, **{k: v for k, v in real["boleto"].items() if k in ("tipo", "signos", "pleno", "apuestas", "coste")}}
        titulo_s = f'Sencillas jugadas (sellado real) · {len(cols)} apuestas · {len(cols) * 0.75:.2f} €'.replace(".", ",")
    # Carlos 3/12: en el escrutinio se quitan solas las columnas que ya no pueden llegar al corte de aciertos
    # (aciertos + partidos sin resultado < CORTE, sobre los 14); las demás conservan su nombre (C1, C9...).
    # Carlos 8/12: probó 13 y a las 23:35 volvió a 10 («deja abiertas las que tengan posibilidad de 10, 11, 12»).
    CORTE = 10
    res = {p["n"]: p.get("resultado") for p in d["partidos"]}
    pend = sum(1 for n in range(1, 15) if not res.get(n))
    # Carlos 11/12: al día siguiente del último partido se vuelven a poner TODAS (registro con sus aciertos).
    import datetime as _dt
    _ult = d.get("ultimo_partido")
    terminada = pend == 0 and _ult and _dt.date.today() > _dt.date.fromisoformat(_ult)
    vivas = [i for i, c in enumerate(cols)
             if terminada or sum(1 for n in range(1, 15) if res.get(n) and res[n] in c[n - 1]) + pend >= CORTE]
    quitadas = [etiquetas[i] for i in range(len(cols)) if i not in vivas]
    cols, etiquetas = [cols[i] for i in vivas], [etiquetas[i] for i in vivas]
    nota_q = (f"Quitadas por no poder llegar a {CORTE} aciertos: {' '.join(quitadas)}" if quitadas else None)
    if terminada:
        nota_q = "Jornada terminada: todas las columnas, con sus aciertos (registro)"
    # 1/1/2027 (auditoría): mientras se juega, la nota da la probabilidad de premio del boleto.
    bq = d.get("boleto_mesa") or {}
    if not terminada and all(bq.get(k) is not None for k in ("p10", "p12", "p14")):
        c = lambda v, n: f"{100 * v:.{n}f}".replace(".", ",")
        nota_q = " · ".join(x for x in (nota_q, f"Prob. de 10 o más {c(bq['p10'], 0)} %, 12 o más {c(bq['p12'], 1)} %, 14 {c(bq['p14'], 2)} %") if x)
    comun = {"jornada": j, "fechas": d.get("fechas"),
             "boleto": f'{boleto["tipo"]} · {boleto["apuestas"]} apuestas · ' + f'{boleto["coste"]:.2f}'.replace(".", ",").replace(",00", "") + ' €' + (" · sellado real" if real else ""),
             "coste_total": (real or {}).get("coste") or d.get("coste_total_previsto") or d.get("coste_jugado"), "n_sencillas": len(cols),
             "etiquetas": " ".join(etiquetas), "titulo_sencillas": titulo_s, "nota": " · ".join(x for x in ((real or {}).get("diferencias"), nota_q) if x) or None,
             "quitadas": " ".join(quitadas)}
    filas = []
    for p in d["partidos"]:
        n = p["n"]
        m = p.get("mercado")
        filas.append({**comun, "id": f"j{j}-{n:02d}", "n": n, "partido": p["partido"],
                      "casas": " · ".join(str(round(v * 100)) for v in m) if m else "sin dato",
                      "mesa": " · ".join(str(round(v * 100)) for v in p["p"]),
                      # Carlos 8/12: con solo sencillas (J28) no se muestra la unión de signos, que parece una reducida no jugada.
                      "signos_boleto": "" if d.get("boleto_mesa", {}).get("app_sin_signos") else boleto["signos"][str(n)].replace(" ", ""),
                      "sencillas": " ".join(c[n - 1] for c in cols),
                      "resultado": p.get("resultado")})
    pl = d["pleno"]
    marc = pl.get("cats") or pl.get("empirica") or {}
    pm = marc.get(boleto["pleno"])
    filas.append({**comun, "id": f"j{j}-15", "n": 15, "partido": pl["partido"] + " (Pleno)",
                  "casas": f'{round(pl["mercado_pleno"] * 100)} %' if pl.get("mercado_pleno") else "sin dato",
                  "mesa": f"{round(pm * 100)} %" if pm is not None else "—",
                  "signos_boleto": boleto["pleno"],
                  "sencillas": " ".join((d.get("boleto_mesa", {}).get("pleno_por_columna") or {}).get(c, boleto["pleno"]) for c in cols),
                  "resultado": pl.get("resultado_pleno")})
    # Fila final (Carlos, 23/11): acierto esperado por la mesa, de 0 a 100 (media de la prob. de lo marcado en los 15).
    probs = {p["n"]: p["p"] for p in d["partidos"]}
    pp = pm or 0.0

    def acierto(sig):
        return 100 * (sum(sum(v for x, v in zip("1X2", probs[n]) if x in sig[n - 1]) for n in range(1, 15)) + pp) / 15
    ac = [acierto(c) for c in cols]
    filas.append({**comun, "id": f"j{j}-16", "n": 16, "partido": "Acierto esperado por la mesa (%)",
                  "casas": "", "mesa": f"media {sum(ac) / len(ac):.1f} · mejor {max(ac):.1f}".replace(".", ",") if ac else "",
                  "signos_boleto": "" if (bm and bm[2]) else f'{acierto([boleto["signos"][str(n)].replace(" ", "") for n in range(1, 15)]):.0f}',
                  "sencillas": " ".join(f"{v:.0f}" for v in ac), "resultado": None})
    return filas


def main():
    d = json.load(open(sys.argv[1], encoding="utf-8"))
    filas = json.load(open(ARCHIVO, encoding="utf-8"))["rows"] if os.path.exists(ARCHIVO) else []
    filas = [f for f in filas if f["jornada"] != d["jornada"]] + filas_jornada(d)
    filas.sort(key=lambda f: (-f["jornada"], f["n"]))
    json.dump({"rows": filas}, open(ARCHIVO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"J{d['jornada']} archivada: {len(filas)} filas en total")


if __name__ == "__main__":
    main()
