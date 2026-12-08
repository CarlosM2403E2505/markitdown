"""OddsPortal 1X2 (cada casa por separado) para jornadas de Liga (Primera, Segunda, Liga F), por curl.
Empareja por nombre EXACTO de OddsPortal ("Local - Visitante"), no por trozos (en Liga hay dos partidos
del mismo local en el listado). Escribe el resumen y añade cada casa al histórico (nunca sobrescribe).
Uso: python3 herramientas/oddsportal_liga.py jornadas/j29/j29.json jornadas/j29/oddsportal_nombres.json \
       jornadas/j29/cuotas_oddsportal_0812_2340.json "2026-12-08 23:40" apertura"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import historico_cuotas as hc  # noqa: E402
import oddsportal_1x2 as op  # noqa: E402
LIGAS = ("laliga", "laliga2", "liga-f-women")

def main():
    ruta_j, ruta_nom, salida, leido, momento = sys.argv[1:6]
    nombres = {int(k): v for k, v in json.load(open(ruta_nom, encoding="utf-8")).items()}
    evs = {}
    for l in LIGAS:
        html = subprocess.run(["curl", "-s", "-m", "60", "-A", "Mozilla/5.0", f"https://www.oddsportal.com/football/spain/{l}/"],
                              capture_output=True, text=True).stdout
        try:
            for nom, casas in op._eventos(html).values(): evs.setdefault(nom, casas)
        except Exception as e:  # listado sin cuotas
            print(l, "sin cuotas:", e)
    j = json.load(open(ruta_j, encoding="utf-8")) if os.path.exists(ruta_j) else {"partidos": []}
    part = {p["n"]: p["partido"] for p in j.get("partidos", [])}
    if j.get("pleno"): part[15] = j["pleno"]["partido"]
    res = {"fuente": f"oddsportal.com listados Liga {leido} (cada casa por separado, clase B; curl)", "leido_el": leido,
           "cuotas": {}, "casas": {}, "nombres": {}}
    por_casa = {}
    for n, nom in sorted(nombres.items()):
        if nom not in evs: continue
        c = evs[nom]; res["nombres"][n] = nom; res["casas"][n] = c
        res["cuotas"][n] = [round(sum(v[k] for v in c.values()) / len(c), 2) for k in range(3)]
        for casa, v in c.items():
            por_casa.setdefault(casa, []).append({"n": n, "partido": part.get(n, nom), "cuotas": {"1X2|1": v[0], "1X2|X": v[1], "1X2|2": v[2]}})
    json.dump(res, open(salida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    total = 0
    if os.path.exists(ruta_j):
        for casa, ps in por_casa.items():
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump({"fuente": f"oddsportal.com casa {casa}", "leido_el": f"{leido} (curl)", "partidos": ps}, f)
            total = hc.añadir(ruta_j, f.name, momento); os.unlink(f.name)
    print(f"{len(res['cuotas'])} partidos, {len(por_casa)} casas; histórico {total}; sin cuota: {sorted(set(nombres) - set(res['cuotas']))}")

if __name__ == "__main__":
    main()
