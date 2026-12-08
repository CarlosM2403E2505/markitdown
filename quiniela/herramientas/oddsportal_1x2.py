"""Lectura 1X2 de OddsPortal por curl, CADA casa por separado (tarea horaria, 8/12/2026).

Lee los listados de Champions, Europa League y Conference (o los que se pasen), saca del JSON incrustado
(initialOddsMap → positionsWithProviders) la cuota 1X2 de cada casa y la asocia a los partidos de la jornada
por alias. Escribe un archivo resumen (media de casas + cada casa) y AÑADE cada casa al histórico
(historico_cuotas.añadir, nunca sobrescribe: la clave incluye fuente y hora de lectura).

Uso (desde quiniela/):
  python3 herramientas/oddsportal_1x2.py jornadas/j28/j28.json jornadas/j28/oddsportal_alias.json \
      jornadas/j28/cuotas_oddsportal_0812_1010.json "2026-12-08 10:10" definitiva [--html dir]
alias.json: {"1": ["villarreal"], ...} — trozos en minúscula del nombre del local en OddsPortal.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import historico_cuotas as hc  # noqa: E402

LIGAS = ("champions-league", "europa-league", "conference-league")


def _bajar(liga, dir_html=None):
    if dir_html and os.path.exists(os.path.join(dir_html, liga + ".html")):
        return open(os.path.join(dir_html, liga + ".html"), encoding="utf-8").read()
    url = f"https://www.oddsportal.com/football/europe/{liga}/"
    return subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", url], capture_output=True, text=True).stdout


def _eventos(html):
    """{hash: (nombre, {casa: [1, X, 2]})}"""
    nombres = {}
    for m in re.finditer(r'"name":"([^"]+)","startDate":"[^"]+","url":"[^"#]+#([A-Za-z0-9]+)/', html):
        nombres[m.group(2)] = m.group(1)
    i = html.find("initialOddsMap")
    txt = html[i:].replace('\\"', '"')
    j = txt.find("{")
    mapa, _ = json.JSONDecoder().raw_decode(txt[j:])
    out = {}
    for h, ev in mapa.items():
        if not isinstance(ev, dict) or not ev.get("odds"):
            continue
        pos = ev["odds"][0].get("positionsWithProviders", {})
        casas = {}
        for k, lado in enumerate(("0", "1", "2")):
            for casa, v in pos.get(lado, {}).items():
                o = v.get("odds")
                o = o[0] if isinstance(o, list) else list(o.values())[0]
                casas.setdefault(casa, [None] * 3)[k] = float(o)
        casas = {c: v for c, v in casas.items() if None not in v}
        if casas:
            out[h] = (nombres.get(h, h), casas)
    return out


def leer(ruta_j, ruta_alias, dir_html=None):
    j = json.load(open(ruta_j, encoding="utf-8"))
    alias = json.load(open(ruta_alias, encoding="utf-8"))
    evs = {}
    for liga in LIGAS:
        evs.update(_eventos(_bajar(liga, dir_html)))
    partidos = {p["n"]: p["partido"] for p in j["partidos"]}
    if j.get("pleno"):
        partidos[15] = j["pleno"]["partido"]
    res = {}
    for n, trozos in alias.items():
        for nombre, casas in evs.values():
            local = nombre.split(" - ")[0].lower()
            if any(t in local for t in trozos):
                res[int(n)] = (nombre, casas)
                break
    return partidos, res


def main():
    ruta_j, ruta_alias, salida, leido, momento = sys.argv[1:6]
    dir_html = sys.argv[sys.argv.index("--html") + 1] if "--html" in sys.argv else None
    partidos, res = leer(ruta_j, ruta_alias, dir_html)
    resumen = {"fuente": f"oddsportal.com listados UEFA {leido} (cada casa por separado, clase B; curl)",
               "leido_el": leido, "cuotas": {}, "casas": {}, "nombres": {}}
    por_casa = {}
    for n, (nombre, casas) in sorted(res.items()):
        resumen["nombres"][n] = nombre
        resumen["casas"][n] = casas
        resumen["cuotas"][n] = [round(sum(v[k] for v in casas.values()) / len(casas), 2) for k in range(3)]
        for casa, v in casas.items():
            por_casa.setdefault(casa, []).append(
                {"n": n, "partido": partidos.get(n), "cuotas": {"1X2|1": v[0], "1X2|X": v[1], "1X2|2": v[2]}})
    json.dump(resumen, open(salida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    total = 0
    for casa, ps in por_casa.items():
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"fuente": f"oddsportal.com casa {casa}", "leido_el": f"{leido} (curl)", "partidos": ps}, f)
        total = hc.añadir(ruta_j, f.name, momento)
        os.unlink(f.name)
    faltan = sorted(set(partidos) - set(res))
    print(f"{len(res)} partidos, {len(por_casa)} casas; histórico {total} filas; sin cuota: {faltan}")


if __name__ == "__main__":
    main()
