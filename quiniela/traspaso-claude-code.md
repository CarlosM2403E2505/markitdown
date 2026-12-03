# Traspaso a Claude Code · QuinielaGANADORA

Lo hablado en el proyecto desde el **sáb 28/11 8:09** (aviso de encender el ordenador, revisión del sábado de la J25) hasta el **jue 3/12 23:05** (hora peninsular). Horas siempre en hora peninsular.

**Dónde está todo:** repo `CarlosM2403E2505/markitdown`, carpeta `quiniela/`, **rama `quiniela-prompt-v6`** (último commit 830df62, R13). Leer primero `quiniela/CLAUDE.md` (memoria de trabajo: §1 instrucciones de Carlos, §3 modelo y reglas, §4 cómo se ejecuta, §5 estado) y `quiniela/analisis/reglas-mesa.md`. Antes de tocar una jornada: `git fetch` de todas las ramas y leer el artefacto «Pronósticos definitivos» (hay UNA sola definitiva).

---

## 1. Cómo trabaja la mesa (permanente)

- Carlos habla en español; respuestas cortas; horas peninsulares.
- **La mesa decide sola** (22/11): sin tarjetas ni preguntas de estrategia; el boleto sale de `herramientas/reglas_mesa.py`. Solo se pregunta a Carlos si una idea choca con una regla suya Y está medida fuera de muestra con mejora clara (26/11).
- **Presupuesto: 18 € por jornada** (tope, no objetivo). J24 fue a 36 € por orden expresa; J27 se preguntó 36 € y Carlos dijo «18 entonces» (3/12 15:07). Nunca proponer subir para recuperar.
- **Solo reducidas oficiales LAE** (1/12): 1.ª 4T=9 · 2.ª 7D=16 · 3.ª 3D+3T=24 · 4.ª 6D+2T=64 · 5.ª 8T=81 · 6.ª 11D=132. Con 18 €: Reducida 3 sola, Reducida 1 + 15 sencillas o Reducida 2 + 8 sencillas. `SOLO_REDUCIDAS_LAE = True`.
- Fuentes A-D; solo A y B mueven el precio. **Excluidas: Marca, Sport, Mundo Deportivo, L'Équipe.** No inventar: dato no visto = null.
- Nunca sellar, apostar ni cargar dinero: sella Carlos.
- Ahorrar tokens: lo más barato que haga lo mismo, informes cortos, actualizar solo ante cambios.
- Avisar a Carlos si Claude in Chrome no está accesible o si falta/falla un rol de la mesa.
- Al final de cada tabla: fila «Acierto esperado por la mesa (0-100 %)».
- **Ficha de favorito** (3/12): ningún partido a un solo signo sin comprobar rotaciones (Europa/Copa ±3 días), bajas, estilos, motivación y control de casas (R9). Si falla algo, 2.º signo o doble.
- **UNA sola definitiva** (3/12, tras el lío de la J26): la del artefacto; la app muestra exactamente esas columnas.
- **Columnas muertas** (3/12): en la app se quitan solas las sencillas que ya no pueden llegar a 10 aciertos, sin renumerar (C1, C9…). Lo hace `herramientas/archivar_definitivos.py`.
- **J26 Copa** (2/12): para la J27 y siguientes OLVIDAR la Copa de la J26 (ni forma ni reglas). Solo cuentan RS–Madrid y Barça–Atlético. Marcada `no_usar_j27` en `j26.json`.
- Bank autónomo (500 € iniciales, 513 € ahora): Claude registra y liquida solo; cuota mínima 1,80. Detalle en `analisis/reglas-bank.md`.

## 2. Peticiones y decisiones de Carlos (30/11 → 3/12)

| Fecha | Qué pidió / decidió |
|---|---|
| 28/11 mañana | Revisión del sábado de la J25 con Chrome (bet365, % LAE, bajas). bet365 solo se lee con Claude in Chrome (el navegador integrado ve la página vacía) |
| 28/11 10:00 | Quitar del artefacto «Encargos» los encargos de jornadas anteriores: queda solo la jornada en curso y las tarjetas «Siempre» |
| 28/11 11:45 | J25 definitivo publicado (igual que el provisional de las 10:15) |
| 29/11 | App: la «Quiniela definitiva» de la J25 con el mismo orden de columnas que el artefacto (reparto por boletos) |
| 29/11 20:15 | J26 provisional (18 € por defecto) |
| 30/11 11:51 | «Empieza con la siguiente jornada y trabajen bien» → J26 |
| 30/11 | Autopsia J25 → nace **R9** (tope ±8 frente a las casas) |
| 30/11 | Excepción COPA2 para la J26 «si la mesa está de acuerdo» |
| 30/11 | Metodología xG pegada: «no cambies nada, rescata lo mejor» (sobrerrendimiento xG/PSxG apuntado para medir) |
| 30/11 | Sofascore como fuente de consulta (xG, onces, forma), sin cambiar el método |
| 1/12 14:00 | J26: histórico Copa al 75 % (COPA2_HIST 13/33/54) |
| 1/12 | **Solo reducciones autorizadas LAE** («hacerlo como lo haría la LAE, no de otra manera») |
| 1/12 | Mirar estado de campos (artificial, frío) → sin datos A/B, no se ajusta |
| 2/12 | Para la J27, olvidar la Copa de la J26 y centrarse a fondo en las ligas |
| 3/12 | Columnas muertas fuera de la app conservando el nombre |
| 3/12 | Una sola definitiva + ficha de favorito antes de fijar un signo |
| 3/12 | «Tiramos columnas con tantas X y tantas modificaciones» → **R10** |
| 3/12 15:07 | J27 a 18 € («18 entonces») |
| 3/12 | Idea del movimiento de cuotas → **R11** |
| 3/12 | «Aprender a medir como miden las casas» → **R12** |
| 3/12 20:44 | Aprobó **R12c** (Pleno al estilo casas) |
| 3/12 | Artefacto «Oficina de la mesa» («como si fuese una oficina») |
| 3/12 | Sesión «más rentabilidad o probabilidad» → aprobó **R13** (22:39, desempate por % LAE) |
| 3/12 ~22:45 | App: dijo que faltaban partidos anteriores (revisado: no faltaba nada; se añadió mejor columna J23 11, J24 11, J25 10); pidió boletos jugados y bank visibles |
| 3/12 ~22:58 | App: **tira de jornadas al revés, de izquierda a derecha J27, J26, J25… J15** (la nueva siempre a la izquierda). Hecho |
| 3/12 ~23:00 | App: «Quiniela definitiva» desordenada → ordenar J27 arriba, luego J26…J23, partidos 1-14 + Pleno. Revisado y en orden; **se le pidió captura**, sin respuesta aún |
| 3/12 23:05 | Pasar todo a Claude Code (este documento) |

## 3. Reglas vigentes (resumen; detalle en `CLAUDE.md` §3 y `analisis/reglas-mesa.md`)

| Regla | Qué dice |
|---|---|
| R1 | Máx. 18 € todo incluido |
| R2 | Gana el formato de mayor P(≥13) entre los que cumplen R3; empate → P(14), luego P(≥12) |
| R3 / R3b | Diversidad: tope de columnas con el favorito según su P (suavizado por R10); con cuota manda el más estricto mesa/casas |
| R5b | Con `mercado` (1X2 sin margen) el boleto usa la P de las casas; sin cuota, la mesa |
| R7 | Bloques de 8; un bloque entra solo si rinde ≥ la mitad que el primero |
| R8 | Autopsia de rojos: cada miembro analiza; el Periodista deportivo (miembro 12) clasifica en `datos/autopsias.json`; etiqueta con ≥5 casos → prueba fuera de muestra |
| R9 | España con cuota: % publicado de la mesa a ≤8 puntos de las casas por signo, salvo baja/rotación A/B posterior (cambia mesa %, acierto esperado, no el boleto). En UEFA no |
| R10 | Cada sencilla ≤ X esperadas de la jornada (redondeo arriba, mín. 3) y ≤4 cambios frente a la columna base. R3 se reparte desde las primeras columnas (<45 % → 75 %, 45-55 → 85 %, 55-65 → 95 %). Manda sobre R3. No volver a columnas con 5+ X |
| R11 | Movimiento de cuotas: favorito de apertura (jueves) que pierde ≥4 pts hasta la última lectura → boleto con última + 0,4·(apertura − última) (devuelve el 40 %). Seguir la tendencia no ayuda. `analisis/movimiento-cuotas.md` |
| R12a | Margen quitado con **Shin** (`sin_margen` en j27_run.py) |
| R12b | Favorito de las casas 65-75 % en Liga → X ×0,82 en el boleto |
| R12c | **Pleno = método casas** (1X2 + más/menos 2,5, o marcador correcto bet365) con `herramientas/pleno_casas.py`; sin cuota, la mesa |
| R13 | **% LAE solo como desempate**: entre boletos con igual P(≥13) (±2 errores típicos) gana el de mayor premio esperado. Correr `herramientas/desempate_lae.py jNN.json --guardar` DESPUÉS de `reglas_mesa.py --guardar`. El público nunca pone un signo |
| Otras | Seguro de favoritos (≥4 favoritos 55-75 %); fijos protegidos; favorito en mala forma; −4,5 al favorito que viene de perder; prórroga cuenta, penaltis no |

## 4. Estado por jornada

### J25 (28-30/11, Pleno Espanyol–Getafe)
- Sáb 28/11 (mañana): revisión con convocatorias y cuotas 28/11 (primero salía Reducida 1 + 15 sencillas). Encargo del artefacto «Encargos» relleno: cuotas OddsPortal, % LAE de quiniela15, bajas de los 30 equipos (Segunda: elopi23.com). Después bet365 por Chrome (09:57-10:03) en `mercado` (R5b) e histórico como «definitiva»; Pleno de bet365 en `mercado_pleno` (1-0 al 12,3 %).
- 10:15 provisional = **11:45 DEFINITIVO**: **24 sencillas optimizadas en 3 boletos de 8 (B1 C1-C8, B2 C9-C16, B3 C17-C24), 18 €, Pleno 1-0** (mesa 13,4 % frente a 1-1 13,3 %). P(≥13) 1,6 %, P(14) ≈ 1/930. Lectura Chrome de las 10:17 (LAE y bajas) sin cambios.
- El estudio de estilos de entrenadores de Carlos (23/11) solo como ajuste (clase C); su boleto de 54 € no se jugó.
- Resultados (sáb-dom): 2 2 2 2 X 2 2 2 1 1 1 1 X 1. Mejor columna **10/14** (C1 y C3, boleto 1); B2 y B3: 9. Rojos: Betis–Rayo 2 y Madrid–Alavés 2 (0/24; varianza, Bellingham expulsado), RS–Sevilla 2 (error de la mesa 63 % frente a 45 % de las casas), Mallorca–Castellón X. Brier: casas 0,564, público 0,559, mesa 0,644; donde la mesa se separó ≥8 de las casas, acertaron las casas 6 de 6 → **R9**. Con 18 € la mediana de la mejor columna es 10 (P(≥13) ~1,5 %): un 10 es normal. Detalle `analisis/autopsia-j25.md`.
- Pleno Espanyol–Getafe (lun 30/11): resultado no registrado en el repo → confirmarlo.
- No consta qué selló Carlos en la J25.

### J26 (1-3/12, Copa del Rey + RS–Madrid, Pleno Barça–Atlético)
Definitivo 1/12 17:45: **Reducida 1 (triples 2·6·7·12) + 15 sencillas**, 18 €, Pleno M-1. La oficial es la del artefacto (la «rápida» de otra sesión está apartada en `jornadas/j26/j26_rapido_descartado.json`). Pleno real 2-1 (fallado). Columnas vivas a 3/12: C1 C2 C3 C5 C6 C8 C10 C12 C15. Bank 513 € sin cambios. **Pendiente:** resultados 10-14 (jue 3/12), escrutinio final y re-archivar. **No usar la Copa como dato.**

### J27 (sáb 5 – lun 7/12) · PROVISIONAL v37 (3/12 22:50)
Lista: 1 Racing–Deportivo · 2 Rayo–Levante · 3 Villarreal–R.Sociedad · 4 Barça–Celta · 5 Osasuna–Elche · 6 Athletic–R.Madrid · 7 Getafe–Valencia · 8 Atlético–Betis · 9 Burgos–Cádiz · 10 Castellón–Almería · 11 Ceuta–Albacete · 12 Córdoba–Las Palmas · 13 Sabadell–Eibar · 14 Sporting–Granada · **Pleno Sevilla–Málaga** (lun 7/12 21:00). 1.er partido sáb 14:00. Bote 1,9 M€.

**Boleto (18 €, 24 apuestas): Reducida 2 opción B + 8 sencillas.**
- Fijos: Rayo 1 · Villarreal 1 · Barça 1 · Athletic–Madrid 2 · Atlético 1 · Castellón 1 · Córdoba 1.
- Dobles: Racing 12 · **Osasuna 12** · Getafe 1X · Burgos 1X · Ceuta 12 · **Sabadell 1X** · **Sporting 12**.
- Pleno **M-0** (R12c: bet365 M-0 15,5 %, M-1 13,2 %; mesa M-1 11,8).
- P(≥13) **0,76 %** (techo con 18 €), P(14) ≈ 1/2.400, premio esperado 26,0 → 28,9 € con R13.
- Barça protegido con **X en C23** (sin Yamal, baja A; Champions mar 8/12 ante el City).

| # | Partido | C17 | C18 | C19 | C20 | C21 | C22 | C23 | C24 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Racing – Deportivo | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 2 | Rayo – Levante | X | 1 | 1 | 2 | 1 | 2 | X | 1 |
| 3 | Villarreal – Real Sociedad | 1 | 1 | X | 1 | 1 | 1 | 1 | 1 |
| 4 | Barcelona – Celta | 1 | 1 | 1 | 1 | 1 | 1 | X | 1 |
| 5 | Osasuna – Elche | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 6 | Athletic – Real Madrid | X | 2 | 2 | X | 2 | 2 | X | X |
| 7 | Getafe – Valencia | X | 1 | 2 | 1 | X | 1 | 1 | 1 |
| 8 | Atlético – Betis | 1 | 1 | 1 | 1 | 1 | 1 | 2 | X |
| 9 | Burgos – Cádiz | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 10 | Castellón – Almería | 1 | X | X | 1 | 1 | X | 1 | X |
| 11 | Ceuta – Albacete | 1 | 2 | 1 | 2 | 2 | 2 | 1 | 1 |
| 12 | Córdoba – Las Palmas | 1 | 1 | X | X | 1 | 2 | 1 | 2 |
| 13 | Sabadell – Eibar | 1 | 2 | 1 | 1 | 2 | 1 | 1 | 1 |
| 14 | Sporting – Granada | X | 1 | 1 | 1 | X | 1 | 1 | 1 |
| 15 | Pleno Sevilla – Málaga | M-0 | M-0 | M-0 | M-0 | M-0 | M-0 | M-0 | M-0 |

Fuente de verdad: `jornadas/j27/j27.json` (`boleto_mesa`) y el artefacto v37. Otras piezas: modelo `modelo/j27_run.py` (resultados hasta 2/12, Copa fuera, `bajas.json` con Yamal ×0,95), Chrome `jornadas/j27/chrome_0312_2105.json` (bet365 15 + marcador correcto + % LAE; es la **apertura** para R11), `analisis/j27-rentabilidad.md`, `jornadas/j27/rentabilidad_0312.json`, `jornadas/j27/mesa-0312.md`, `jornadas/j27/j27-pronostico.md`.

**Calendario J27:**
- **Vie 4/12 18:00 · repaso** (programado): cuotas de nuevo (bet365 por Chrome) → `j27_run.py` → `reglas_mesa.py --guardar` → `desempate_lae.py --guardar` (repone la X del Barça vía `ficha_favorito`; si no, reponerla a mano) → R11 con la apertura del jueves → artefactos, app, Oficina.
- **Sáb 5/12 11:45 · DEFINITIVO** (2 h 15 min antes del 1.er partido).
- Viernes: contar a Carlos cómo fue la prueba de R11 con los 5 de Copa de la J26 (lecturas 30/11 y 1/12 frente al resultado).

## 5. Artefactos (ids)

| Artefacto | Id / URL | Notas |
|---|---|---|
| Pronósticos definitivos (fijado) | `QZY62oAhw46ZKZ5u9NcqBT` | Solo tablas (casas % · mesa % · boletos). Siempre la jornada en curso. Va por la v37. Generador `herramientas/pronosticos_definitivos.py` |
| App Control Quiniela | `L7JpUFruxB2b3HLWoNRG6c` | **Pestaña Champions + 3 fuentes hechas por Carlos en Chrome: NO BORRAR.** Nunca republicar la página sin leerla antes. Volcado normal = assets + datasets (§4 de CLAUDE.md). Tira de jornadas J27→J15 de izquierda a derecha (3/12) |
| Encargos (fijado) | `D5YMdo176NdDKM9Cz8y2MZ` | Fuente `/mnt/project-files/encargos/encargos.html`. Todo encargo nuevo para Chrome va ahí, por jornada, con botón copiar |
| Pronósticos por reducida | `5obu3jiLyZF1C9vvL7f9tB` | Fuente `/mnt/project-files/reducida/pronosticos-reducida.html`; generador `herramientas/pronosticos_reducida.py` |
| Oficina de la mesa | `7x3PrRqS5Gzx7DJzSLwMYg` | Fuente `/mnt/project-files/oficina/oficina-mesa.html` (copia en `app/oficina/`). Tocar solo `<script id="datos">` en cada repaso |

URL: `https://claude.ai/artifact/<id>`. Desde Claude Code: publicar con `url` del artefacto (leerlo antes con `action: read`).

## 6. App: cambios de hoy (3/12)
- Columnas muertas quitadas solas (J26: fuera C4 C7 C9 C11 C13 C14).
- Mejor columna J23 11, J24 11, J25 10 añadida.
- Tira de jornadas invertida: **J27, J26, J25… J15** de izquierda a derecha; la nueva siempre primera por la izquierda.
- «Quiniela definitiva»: J27 arriba, debajo J26→J23 plegadas, partidos 1-14 + Pleno. Carlos la vio desordenada; se le pidió captura (pendiente).
- Boletos jugados visibles: J23 sellada (27 €, C1-C5, C9 y E1-E6), J24 (Reducida 1 + boletos 1-4, 30,75 €). **No consta qué selló en J25 ni J26**: preguntarle si fue distinto del definitivo.

## 7. Pendientes
1. J25: apuntar el resultado del Pleno Espanyol–Getafe y lo sellado.
1. J26: resultados de los partidos 10-14 → escrutinio, `archivar_definitivos.py` (columnas muertas), app.
2. J27: repaso vie 18:00 y definitivo sáb 11:45 (ver §4), con R11, R12 y R13; Oficina de la mesa al día.
3. App: captura de Carlos sobre «Quiniela definitiva» desordenada; qué selló en J25/J26.
4. Contar a Carlos la prueba de R11 con la Copa de la J26.
5. Tras la J26: etiquetar césped artificial en los 38 partidos de `analisis/datos_copa` y medir.
6. Modelos propios (R12) útiles donde no hay cuota: pendiente de aplicar.
7. Medir sobrerrendimiento xG/PSxG fuera de muestra (idea del 30/11).
8. Champions en la app: actualizar tras cada jornada europea.

---

## 8. Prompt para pegar en Claude Code

```
Proyecto Quiniela de Carlos. Repo CarlosM2403E2505/markitdown, rama quiniela-prompt-v6, carpeta quiniela/.
1) git fetch de todas las ramas y checkout de quiniela-prompt-v6.
2) Lee quiniela/traspaso-claude-code.md, luego quiniela/CLAUDE.md y quiniela/analisis/reglas-mesa.md.
3) Reglas: la mesa decide sola; 18 € por jornada; solo reducidas LAE; R5b, R8-R13 tal como están en el traspaso; sin Marca, Sport, Mundo Deportivo ni L'Équipe; nunca sellar ni apostar.
4) Estado: J27 provisional v37 (Reducida 2 opción B + 8 sencillas, Barça X en C23, Pleno Sevilla–Málaga M-0, P(≥13) 0,76 %). Repaso vie 4/12 18:00 y definitivo sáb 5/12 11:45: j27_run.py → reglas_mesa.py --guardar → desempate_lae.py --guardar → artefactos (Pronósticos QZY62oAhw46ZKZ5u9NcqBT, app L7JpUFruxB2b3HLWoNRG6c sin tocar su pestaña Champions, Oficina 7x3PrRqS5Gzx7DJzSLwMYg).
5) Respuestas cortas en español, horas peninsulares. Dime qué entiendes que toca ahora y empieza por el pendiente 1.
```
