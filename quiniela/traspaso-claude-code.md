# Traspaso a Claude Code · QuinielaGANADORA (3/12/2026 23:05)

Documento de Carlos con lo hablado en el proyecto del sáb 28/11 8:09 al jue 3/12 23:05 (horas peninsulares). Guardado tal cual como referencia; la memoria viva es `CLAUDE.md`.

**Dónde está todo:** repo `CarlosM2403E2505/markitdown`, carpeta `quiniela/`, rama `quiniela-prompt-v6`. Leer primero `quiniela/CLAUDE.md` y `quiniela/analisis/reglas-mesa.md`. Antes de tocar una jornada: `git fetch` de todas las ramas y leer el artefacto «Pronósticos definitivos» (hay UNA sola definitiva).

## 1. Cómo trabaja la mesa (permanente)
- Español, respuestas cortas, horas peninsulares.
- La mesa decide sola (22/11): el boleto sale de `herramientas/reglas_mesa.py`. Solo se pregunta a Carlos si una idea choca con una regla suya y está medida fuera de muestra con mejora clara (26/11).
- Presupuesto 18 € por jornada (tope). J27 a 18 € («18 entonces», 3/12 15:07). Nunca proponer subir para recuperar.
- Solo reducidas oficiales LAE (1/12): 1.ª 4T=9 · 2.ª 7D=16 · 3.ª 3D+3T=24 · 4.ª 6D+2T=64 · 5.ª 8T=81 · 6.ª 11D=132. Con 18 €: Reducida 3 sola, Reducida 1 + 15 sencillas o Reducida 2 + 8 sencillas. `SOLO_REDUCIDAS_LAE = True`.
- Fuentes A-D; solo A y B mueven el precio. Excluidas: Marca, Sport, Mundo Deportivo, L'Équipe. Dato no visto = null.
- Nunca sellar, apostar ni cargar dinero.
- Ahorrar tokens; avisar si Claude in Chrome no está o falta un rol.
- Fila «Acierto esperado por la mesa (0-100 %)» al final de cada tabla.
- Ficha de favorito (3/12) · Una sola definitiva (3/12) · Columnas muertas fuera de la app sin renumerar (3/12, `archivar_definitivos.py`).
- J26 Copa: para la J27 y siguientes no usarla como dato (`no_usar_j27`).
- Bank autónomo (500 € iniciales, 513 € a 3/12): `analisis/reglas-bank.md`.

## 2. Reglas vigentes (detalle en `CLAUDE.md` §3 y `analisis/reglas-mesa.md`)
R1 18 € · R2 mayor P(≥13) entre los que cumplen R3 · R3/R3b diversidad · R5b P de las casas con `mercado` · R7 bloques de 8 · R8 autopsia de rojos · R9 mesa a ≤8 puntos de las casas · R10 X y cambios por sencilla · R11 movimiento de cuotas (devuelve el 40 %) · R12a Shin · R12b X ×0,82 con favorito 65-75 % · R12c Pleno al estilo casas · R13 % LAE solo como desempate (`desempate_lae.py` después de `reglas_mesa.py`) · prórroga cuenta, penaltis no.

## 3. Estado al 3/12 23:05
- **J25:** definitivo 24 sencillas en 3 boletos, Pleno 1-0. Mejor columna 10. Pleno real 0-0 (registrado el 3/12 23:20). No consta lo sellado.
- **J26:** oficial Reducida 1 (triples 2·6·7·12) + 15 sencillas, Pleno M-1. Cerrada el 3/12 23:20: 2 1 1 2 2 1 2 X 2 2 2 1 2 2, Pleno 2-1; mejor columna 11 (2). No consta lo sellado.
- **J27 (5-7/12) provisional v37:** Reducida 2 opción B + 8 sencillas, 18 €, Barça X en C23, Pleno Sevilla–Málaga M-0, P(≥13) 0,76 %. Repaso vie 4/12 18:00 (bet365 por Chrome → `j27_run.py` → `reglas_mesa.py --guardar` → `desempate_lae.py --guardar` → R11 → artefactos, app, Oficina). Definitivo sáb 5/12 11:45.

## 4. Artefactos
| Artefacto | Id | Notas |
|---|---|---|
| Pronósticos definitivos (fijado) | `QZY62oAhw46ZKZ5u9NcqBT` | Solo tablas; `herramientas/pronosticos_definitivos.py` |
| App Control Quiniela | `L7JpUFruxB2b3HLWoNRG6c` | Pestaña Champions y 3 fuentes de Carlos: NO BORRAR. Nunca republicar la página sin leerla. Volcado = assets + datasets |
| Encargos (fijado) | `D5YMdo176NdDKM9Cz8y2MZ` | Encargos para Chrome por jornada |
| Pronósticos por reducida | `5obu3jiLyZF1C9vvL7f9tB` | `herramientas/pronosticos_reducida.py` |
| Oficina de la mesa | `7x3PrRqS5Gzx7DJzSLwMYg` | Tocar solo `<script id="datos">` |

## 5. Pendientes
1. J25 y J26: qué selló Carlos (si fue distinto del definitivo) y escrutinio (importe del 11 de la J26).
2. J27: repaso vie 18:00 y definitivo sáb 11:45, con R11, R12 y R13; Oficina al día.
3. App: captura de Carlos sobre «Quiniela definitiva» desordenada.
4. Contar a Carlos la prueba de R11 con la Copa de la J26.
5. Etiquetar césped artificial en los 38 partidos de `analisis/datos_copa` y medir.
6. Modelos propios (R12) donde no hay cuota.
7. Medir sobrerrendimiento xG/PSxG fuera de muestra.
8. Champions en la app tras cada jornada europea.
