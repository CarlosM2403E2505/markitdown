# Reglas codificadas de la mesa (22/11/2026)

Carlos, 22/11 a las 2:23: «tiene que ser la mesa quien decida», el máximo son 18 € y no se pueden seguir poniendo todas las columnas a 1. Desde la J24, **el boleto sale solo de `herramientas/reglas_mesa.py`**. Las reglas están escritas en el propio script y se comprueban con `herramientas/test_reglas_mesa.py`.

## Reglas

| Regla | Qué dice |
|---|---|
| R1 Presupuesto | Como máximo **18 € por jornada**, todo incluido (24 apuestas de 0,75 €) |
| R2 Objetivo | De los formatos que cumplen R3, gana el de mayor P(≥13). Si empatan, decide la P(14) y después la P(≥12) |
| R3 Diversidad | Parte máxima de columnas que puede llevar el signo favorito: menos del 45 % → 60 %; entre 45 y 55 % → 75 %; entre 55 y 65 % → 90 %; desde el 65 %, sin tope. Si la mesa da al favorito más de 8 puntos por encima de las casas, se aplica el tope del tramo de abajo |
| R4 Pleno | El marcador más probable de la mesa en todas las apuestas |
| R5 Probabilidades | Solo las de la mesa (modelo y noticias de clase A o B). Ni las cuotas ni el % del público cambian ninguna probabilidad |
| R7 Cuánto jugar | 18 € es un tope, no un objetivo. Se juega por bloques de 8 columnas (6, 12 o 18 €) y solo se añade un bloque si su P(≥13) por euro es al menos la mitad de la del primer bloque |
| R8 Autopsia de rojos (26/11) | Tras cada rojo, cada miembro contesta su pregunta fija y el Periodista deportivo (miembro 12) clasifica el rojo (varianza o causa con etiqueta) en `datos/autopsias.json`. Una etiqueta con 5 casos o más pasa a prueba fuera de muestra y solo entra si mejora. Detalle y prompt de Google en `analisis/autopsia-rojos.md` |
| R9 Tope ±8 frente a las casas (30/11, autopsia J25) | En partidos de España (Liga, Segunda, Copa), si hay cuota, la probabilidad que publica la mesa no se separa más de 8 puntos de la de las casas en ningún signo, salvo baja o rotación comprobada (clase A/B) posterior a la cuota. Medido: 16 partidos J23-J25 con desvío ≥ 8 → Brier casas 0,49 y mesa 0,56 (J25: 6 de 6 a favor de las casas); en 268 casos históricos (revision-jornadas.md, punto 4) también ganan las casas. En UEFA (J24) no se aplica: allí la mesa ganó (0,60 frente a 0,64). El boleto ya usa las casas (R5b); R9 corrige la columna «mesa %», el acierto esperado y el Pleno |
| R10 Coherencia (3/12, inspección interna tras J23-J26) | Cada sencilla lleva como mucho tantas X como las esperadas de la jornada (redondeo arriba, mínimo 3) y se aparta de la columna base (los favoritos) en **4 partidos como mucho**. El reparto de R3 se hace desde las primeras columnas y con topes más suaves: favorito < 45 % → 75 % de columnas; 45-55 % → 85 %; 55-65 % → 95 %. R10 manda sobre R3. Validada en 133 bloques reales (ver abajo) |
| R6 Formatos | Se comparan siempre todos: directas, reducidas oficiales, directa o reducida con sencillas, y 24 sencillas optimizadas. Las sencillas optimizadas se buscan para la máxima P(≥13) dentro de los topes de R3 |

## ¿Sirven los formatos de 12 y 18 €? Prueba con resultados reales

`modelo/backtest_formatos.py`: **133 bloques de 14 partidos reales seguidos** de Primera y Segunda (septiembre de 2024 a noviembre de 2026). Las probabilidades son las de la mesa, siempre fuera de muestra. Cada formato se construye con esas probabilidades y se cuenta cuántos aciertos hace su mejor columna con los resultados reales.

| Formato | Media de aciertos | Bloques con ≥10 | ≥11 | ≥12 | ≥13 |
|---|---|---|---|---|---|
| 18 €, directa 3 dobles + 1 triple (el formato de Carlos) | 8,56 | 40 | 17 | 3 | 1 |
| 12 €, directa 4 dobles | 8,31 | 31 | 13 | 3 | 1 |
| 12 €, reducida 7 dobles | 8,74 | 40 | 17 | 4 | 1 |
| 18 €, las 24 sencillas más probables | 8,59 | 39 | 19 | 5 | 1 |
| 18 €, 24 sencillas optimizadas sin tope | 9,16 | 57 | 22 | **9** | 1 |
| **18 €, 24 sencillas optimizadas con R3 (lo nuevo)** | **9,27** | **57** | **22** | 8 | 1 |

**Veredicto de la mesa:**
- **El formato de 12 € (directa de 4 dobles) no sirve**: es el peor en todo.
- **El de 18 € (3 dobles + 1 triple) se queda corto.** Con el mismo dinero, las 24 sencillas optimizadas sacan más aciertos: 57 bloques con 10 o más frente a 40, y 8 con 12 o más frente a 3.
- **Desde la J24 se juegan 24 sencillas optimizadas con R3, por 18 €.** Caben en 3 boletos de 8.
- El tope de diversidad (R3) no cuesta nada con los resultados reales: da la mejor media de aciertos (9,27) y los mismos ≥10, ≥11 y ≥13. Según la mesa le resta algo de P(≥13): en la J24, 3,38 % frente al 3,85 % de las 24 más probables. Pero con resultados reales no se nota.
- Con 14 partidos de liga cualquiera, el 13 sale muy pocas veces (1 de cada 133 bloques). Las jornadas de quiniela llevan más favoritos claros y la P(≥13) que se espera sube al 3-4 %. **La Quiniela devuelve unos 0,55 € por cada euro jugado: ningún formato garantiza ganar dinero.** Lo que sí se puede hacer es elegir el formato que más aciertos da por euro, y ese es este.

## J24 con las reglas

24 sencillas optimizadas, 18 €, P(14) 1 entre 299, P(≥13) 3,38 %, P(≥12) 14,3 %. Pleno M-1 en todas. Ningún favorito por debajo del 65 % va en todas las columnas. Por ejemplo, Crystal Palace – Real Sociedad (53 %) lleva el 1 en 18 de las 24, y Sporting – Manchester United (44 %) en 13. Las columnas están en `jornadas/j24/j24.json`, en `boleto_mesa`.

## Informe del Auditor

- 133 bloques, todos fuera de muestra (walk-forward mensual). Cada formato se construye solo con las probabilidades de antes del partido. ✅
- `reglas_mesa.py` es determinista (semillas fijas) y los tests comprueban R1, R3, que no haya columnas repetidas y el caso del Rayo. ✅
- Datos en `datos/backtest_formatos.json`. ✅

## R7: ¿menos columnas? (22/11, pregunta de Carlos)

Cada euro jugado pierde de media 0,45 €, así que la pérdida esperada crece con lo que se juega. Lo que se compra con cada euro es probabilidad de premio, y cada bloque de 8 columnas compra menos que el anterior:

| Jornada | Columnas | € | P(≥13) | P(≥13) por € | P(14 + Pleno) | Pérdida esperada |
|---|---|---|---|---|---|---|
| J24 | 8 | 6 | 1,68 % | 0,28 | 1 entre 4.340 | 2,70 € |
| J24 | 16 | 12 | 2,64 % | 0,22 | 1 entre 2.323 | 5,40 € |
| J24 | 24 | 18 | 3,45 % | 0,19 | 1 entre 1.747 | 8,10 € |
| J23 | 8 / 16 / 24 | 6 / 12 / 18 | 1,48 / 2,27 / 2,73 % | 0,25 / 0,19 / 0,15 | — | 2,70 / 5,40 / 8,10 € |

Las columnas de la 9 a la 16 rinden el 57 % de lo que rinden las 8 primeras. Las de la 17 a la 24 rinden solo el 48 %. Con la regla R7, **la J24 se juega con 16 sencillas (12 €)**: P(≥13) 2,64 % y P(14) 1 entre 405.

## R10: inspección interna (3/12/2026, queja de Carlos: «tiramos columnas con tantas X y tantas modificaciones»)

**Diagnóstico con lo jugado (J23-J25 y provisional J27).** Con el reparto antiguo, al llegar al tope de R3 el favorito se cambiaba por el 2.º signo en todas las candidatas, y los cambios se amontonaban en las últimas columnas: J25 tenía 6 sencillas con 8-12 cambios (aciertos reales 1-5), J23 5 con 5-8 cambios (media 6,4) y el provisional 1 de la J27, 5 con 9-14 cambios (acierto esperado 25-35 %). Las sencillas con ≤ 3 cambios dieron 8,4-8,9 aciertos de media. X puestas en las sencillas: J23 12 %, J24 9 %, J25 18 %, J27 prov. 24 %; X reales J23-J26 (sin Copa) 7 de 42 (17 %); en 133 bloques de Liga, 25 %.

**Prueba con resultados reales** (`modelo/backtest_formatos.py` adaptado: 133 bloques de 14 partidos de Primera y Segunda, sep. 2024-nov. 2026, 24 sencillas, probabilidades fuera de muestra; mejor columna de cada bloque):

| Reparto | Media aciertos | ≥10 | ≥11 | ≥12 | ≥13 | P(≥13) mesa | X en columnas | Cambios máx. |
|---|---|---|---|---|---|---|---|---|
| Antiguo (R3, sin R10) | 9,27 | 57 | 22 | 8 | 1 | 0,59 % | 12 % | 10,8 |
| **R10 con 4 cambios (vigente)** | 9,20 | 52 | **24** | **8** | **2** | **0,66 %** | 9 % | 4 |
| R10 con 6 cambios | 9,17 | 51 | 21 | 8 | 2 | 0,63 % | 10 % | 6 |
| R10 6 cambios + topes R3 duros | 9,31 | 56 | 22 | 6 | 1 | 0,50 % | 13 % | 6 |
| Solo 3 cambios, sin reparto | 8,88 | 43 | 17 | 4 | 1 | 0,76 % | 5 % | 3 |
| Solo 4 cambios, sin reparto | 8,96 | 46 | 22 | 4 | 1 | 0,71 % | 6 % | 4 |

**Veredicto de la mesa:**
- R10 con 4 cambios se queda: iguala o mejora al reparto antiguo en lo que da premio (≥11, ≥12, ≥13) y quita las columnas basura. La mejor columna de cada bloque lleva de media 3,2 cambios: las de 7 o más casi nunca ganan.
- Concentrar demasiado (3 cambios y favoritos en casi todas) es peor con resultados reales (≥10: 43 frente a 57), aunque el modelo diga lo contrario: hay que seguir repartiendo en los abiertos. Por eso los topes suaves de R10 se mantienen (en un partido con favorito < 45 % el favorito no pasa del 75 % de las columnas).
- Honestidad: el 13 sale en 1-2 de cada 133 bloques con 24 columnas. R10 sube la probabilidad, pero ningún reparto lo garantiza.
- Datos: `datos/backtest_r10.json`.

## R18 (QUITADA por Carlos el 30/12/2026, ver R23) · Tope del 60 % por signo en los partidos abiertos (Carlos, 13/12/2026, desde la J30)
En las sencillas que acompañan a la reducida, en cada partido abierto (máximo < 62 %) ningún signo puede ir en más del 60 % de esas sencillas. Se rellenan en orden de probabilidad conjunta saltando las que superan el tope (función `tope_signo` en `modelo/autopsia_j30_muestreo.py`, frac=0,60). Medido en 2.133 bloques: P(≥13) 3,19 % frente a 3,14 % (3,10/3,28 frente a 3,10/3,19), 14 reales iguales (9), P14 −0,4 %. Neutro: entra por decisión de Carlos (diversificar en los abiertos). Muestreo aleatorio de columnas medido y descartado (P13 1,36 %). **Codificada (J30):** `herramientas/boleto_r17.py` (R17 + R10 + R18); el pool crece hasta todas las columnas que cumplen R10 y nunca se rellena saltándose el tope.

## R19 · Tras ganar una sorpresa (13/12/2026, estudio X de la J29)
Si un equipo ganó su último partido con menos de un 30 % según las casas, en el siguiente partido su victoria se multiplica por 0,96 y la diferencia pasa a la X. Medido en 15.675 partidos de Primera y Segunda 2005-2026, dos mitades: gana 2,5 y 2,3 puntos menos que su precio, X +2,1 y +1,4; log-loss +0,0007 y +0,0007 (±0,0011), k = 0,04 en las dos. Efecto pequeño: se vigila en control_reglas. Entra desde la J30: codificada en `reglas_mesa.r19` (campo `r19` = '1'/'2' en el partido). `analisis/x-sorpresas-j29.md`, `modelo/x_sorpresas_j29/`.

## R20 (QUITADA el 1/1/2027 por la auditoría externa: +0,0007 ± 0,0005 en 2019-23 y −0,0005 ± 0,0004 en 2023-26) · X en partidos igualados con pocos goles (13/12/2026, desde la J30) — codificada en reglas_mesa.r20 (campo `menos25`)
Con cuota: si |P(1) − P(2)| < 0,10 y P(menos de 2,5) ≥ 0,55, la X se multiplica por 1,08 (se resta del 1 y del 2 en proporción). 15.205 partidos de Liga: X real 32,3/35,0 % frente a 30,4/32,0 % dada; mismo corte elegido en las dos mitades, +0,0018/+0,0007; en columnas, ≥13 y ≥12 suben en las dos mitades. `analisis/x-colocacion-1312.md`.

## R21 (QUITADA por Carlos el 30/12/2026, ver R23) · 4 X en la mitad de las columnas (regla de Carlos, 13/12/2026 23:30 pen., desde la J30)
Orden de Carlos: «quiero que añadan 4 X en cada jornada por lo menos en la mitad de las columnas. Con las más probables». Al menos la mitad de las columnas del boleto (reducida + sencillas) llevan 4 X, en los partidos de X más probable (en Copa, X tras prórroga): las columnas con ≥ 4 X de mayor probabilidad conjunta, ≤ 4 cambios frente a la base y tope R18. Manda sobre el límite de X de R10 en esas columnas. Código: `herramientas/boleto_r17.py` → `regla_x4`. Medido en la J30 (300k): P14 4,54→2,05 %, P13 20,6→14,0 %, P12 47,3→39,5 %; Pleno −55 %. Es regla de Carlos: se aplica aunque baje lo medido; se compara esperado frente a real tras cada jornada.

## R22 · Solo sencillas y fijos repartidos (Carlos, 21/12/2026, desde la J32)
Orden de Carlos: «no vuelve a hacer reducidas, solo sencillas × 18 euros» y queja por los fijos. **24 sencillas, 18 €, 3 boletos de 8, ninguna reducida.** Deroga R15, R17 y «solo reducidas LAE». Siguen R10, R18 y R21.
- **Fijos (≥ 62 %):** su signo falta en al menos 1 de las 24 columnas. Ningún partido va igual en todas.
- **Abiertos (< 62 %):** tope de R18 (60 %, 14 de 24). Con 8 o más abiertos no cabe en 4 cambios por columna y sube lo justo (11 abiertos → 18 de 24).
- Siempre devuelve 24 distintas. Reparto en boletos en serpentina.
- Código: `herramientas/boleto_r17.py` → `sencillas()` y `en_boletos()`; uso `python3 herramientas/boleto_r17.py jNN.json --guardar`. Test `herramientas/test_boleto_r22.py`.

**Medido** (`modelo/fijos_2112/bt.py`, `datos/fijos_2112.json`): 294 bloques de 14 partidos, 1 de cada 8 de 32.928 partidos de 12 ligas 2019-26 con cuota de cierre. P simulada con 1.500 resultados por bloque.

| 24 apuestas | P(14) | P(≥13) | P(≥12) | P(≥10) | Fijos iguales en todas |
|---|---|---|---|---|---|
| Reducida 1 + 15 (R17) | 0,107 % | 1,12 % | 5,3 % | 34,6 % | 2,3 |
| 24 más probables, sin reglas | 0,116 % | 1,13 % | 5,0 % | 31,6 % | 2,3 |
| R18 + R21, fijos en todas | 0,062 % | 0,80 % | 4,5 % | 35,5 % | 2,3 |
| **R18 + R21, cada fijo falta en 1 (R22)** | **0,066 %** | **0,80 %** | **4,5 %** | **34,9 %** | **0** |
| R18 + R21, falta en 3 | 0,060 % | 0,72 % | 4,1 % | 33,9 % | 0 |
| R18 + R21, falta en 5 | 0,052 % | 0,65 % | 3,8 % | 33,1 % | 0 |

- Quitar la reducida sube P(14) un 8 % (igual signo en las dos mitades), P(≥13) igual, P(≥10) baja 3 puntos.
- Que cada fijo falte en 1 columna no cuesta P(14) ni P(≥13) (la diferencia a favor en P(14) es ruido de la búsqueda); P(≥10) baja 0,6 puntos. Faltar en 3 o 5 baja todo en las dos mitades: no entra.
- R18 + R21 juntas dejan P(14) un 43 % por debajo de las 24 más probables. Son reglas de Carlos: se mantienen.

## R23 (reparto SUSTITUIDO por R24 el 1/1/2027) · Fuera las 4 X y el tope por signo (Carlos, 30/12/2026, desde la J33)
Orden de Carlos: «Cambia las dos reglas que dices que disminuyen la prob de 14». **Se quitan R21 (4 X en la mitad de las columnas) y R18 (tope del 60 % por signo en los abiertos).** Siguen: 24 sencillas, 18 €, sin reducidas, R10 (≤ 4 cambios frente a la base y X ≤ las esperadas) y la parte de R22 de que **ningún partido va igual en las 24**, ahora también en los abiertos (el signo principal falta en al menos 1 columna).
- Código: `herramientas/boleto_r17.py` → `sencillas()`; `x4=False, r18=False` por defecto. Test `test_boleto_r22.py`.
- **Medido** (`modelo/fijos_2112/bt.py`, `datos/r23_sin_r18_r21.json`, 295 bloques de 14 partidos, 2019-26):

| 24 sencillas | P(14) | P(≥13) | P(≥12) | P(≥10) | Bloques reales con ≥ 10 |
|---|---|---|---|---|---|
| Con R18 + R21 | 0,066 % | 0,80 % | 4,5 % | 34,9 % | 35,6 % |
| **R23** | **0,102 %** | **0,96 %** | **4,2 %** | **28,0 %** | **31,5 %** |
| 24 más probables, sin ninguna regla | 0,116 % | 1,13 % | 5,0 % | 31,6 % | 33,6 % |

- P(14) y P(≥13) suben en las dos mitades; P(≥12) y P(≥10) bajan en las dos. Coste conocido: más signos casi repetidos (J33: 11 partidos con el mismo signo en 23 de 24).

## R24 (SUSTITUIDA por R25 el mismo día) · Signos repartidos (Carlos, 1/1/2027, desde la J33)
Petición de Carlos: «quiero que el acierto esperado aumente… no me gustan tantas columnas al mismo dígito». R18 y R21 siguen quitadas. Siguen: 24 sencillas, 18 €, sin reducidas, R10 y ningún partido igual en las 24.
- **Ningún signo en más de 21 de las 24 columnas** (23 si ese signo tiene ≥ 80 %). Sin 4 X obligatorias. Las 24 se eligen juntas para subir P(≥10) + 300 × P(14).
- Código: `herramientas/reparto.py` → `reparto()`; lo llama `boleto_r17.py --guardar`. Test `test_boleto_r22.py`.
- **Medido** (`modelo/fijos_2112/bt.py`, `datos/r24_repartidas.json`, mismos 295 bloques):

| 24 sencillas | P(14) | P(≥13) | P(≥12) | P(≥10) | Bloques reales con ≥ 10 |
|---|---|---|---|---|---|
| Con R18 + R21 | 0,061 % | 0,80 % | 4,5 % | 35,5 % | 36,6 % |
| R23 | 0,102 % | 0,96 % | 4,2 % | 28,0 % | 31,5 % |
| 24 más probables, sin ninguna regla | 0,116 % | 1,13 % | 5,0 % | 31,6 % | 33,6 % |
| **R24, tope 21** | **0,061 %** | **0,81 %** | **4,9 %** | **40,3 %** | **44,7 %** |
| R24, tope 20 | 0,044 % | 0,68 % | 4,6 % | 40,1 % | 44,7 % |

- P(≥10) y los bloques reales con ≥ 10 suben en las dos mitades. Coste: P(14) baja un 40 % y P(≥13) un 15 % frente a R23.
- El acierto medio de una columna no puede pasar de la media del signo más probable (J33: 52 %). No se inflan porcentajes.

## R25 · Manda el 14 (Carlos, 1/1/2027, VIGENTE y fija de la J33 a la J43)
Carlos aceptó ir a por el 14 («Confiemos en lo que pides. VAMOS POR ELLO») y no cambiar de método hasta la J43. **Las 24 sencillas son las 24 columnas de mayor probabilidad conjunta**, sin tope por signo, sin 4 X obligatorias y sin la norma de «ningún partido igual en las 24». Siguen: 18 €, solo sencillas, 3 boletos de 8 y un único marcador del Pleno. Quedan sin efecto R18, R21, R24 y el reparto de R22 y R23; los límites de R10 se cumplen solos.
- Código: `herramientas/boleto_r17.py jNN.json --guardar` (usa `top24`). Después, `herramientas/auditor_externo.py jNN.json`: con un FALLO no se publica.
- **Medido** (`datos/r24_repartidas.json`, 295 bloques) frente a R24: P(14) 0,061 → 0,116 %, P(≥13) 0,81 → 1,13 %, P(≥12) 4,9 → 5,0 %, P(≥10) 40,3 → 31,6 %. Bloques reales con ≥ 10: 44,7 → 33,6 %.
- Coste conocido: muchos partidos iguales en las 24 (J33: diez). Si uno de ellos falla, ninguna columna llega a 14, y habrá más jornadas sin ninguna columna de 10.
- Hasta la J43 no se cambia el método por el resultado de una jornada. Cada jornada se apunta lo esperado y lo real.
