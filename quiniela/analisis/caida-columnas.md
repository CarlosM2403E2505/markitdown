# Por qué caen todas las columnas a la vez (7/12/2026, J27)

Pedido de Carlos (7/12 01:26): «a falta de 3 partidos estamos fuera de acertar en tantas columnas, esto es grave».
Scripts en `modelo/caida_columnas/`, datos en `datos/caida_columnas_*.json`. Probabilidad = casas sin margen (R5b/R12a).

## 1. J23-J27: lo que pasó frente a lo esperado (`jornadas_reales.py`)
| | col. | P(≥10) antes | P(todas <10) antes | si las columnas fueran independientes | solape de signos | corr. aciertos | mejor real |
|---|---|---|---|---|---|---|---|
| J23 | 36 | 55 % | 45 % | 1 % | 74 % | 0,61 | 11 |
| J24 | 41 | 79 % | 21 % | 0,04 % | 71 % | 0,53 | 11 |
| J25 | 24 | 51 % | 49 % | 12 % | 59 % | 0,35 | 10 |
| J26 | 24 | 62 % | 38 % | 5 % | 60 % | 0,38 | 11 |
| J27 | 24 | 43 % | **57 %** | 24 % | 65 % | 0,47 | 8 (máx. 10) |

- En la J27 «todas fuera de 10» era lo MÁS probable antes de empezar (57 %). Favoritos 5 de 6,1 (percentil 36 %), X 4 de 2,9: dentro de lo normal.
- La correlación es real: las columnas comparten el 59-74 % de los signos; si fallan los fijos (Racing, Athletic, Atlético en la J27) caen juntas. Es el precio de buscar el 13/14: concentrar sube P(≥13) y P(14) y sube también P(todas <10).

## 2. 165 jornadas reales 2019-26 (8 Primera + 6 Segunda, cierre medio sin margen, football-data B) (`backtest_estructuras.py`, misma precisión que la mesa)
| Estructura (18 €) | P(≥10) | P(≥12) | P(≥13) | P(14) | P(todas <10) | real ≥10 |
|---|---|---|---|---|---|---|
| E0 mesa: Reducida 1 + 15 a por 13 | 39,5 % | 4,42 % | 0,646 % | 0,0362 % | 60,5 % | 38,8 % |
| E1 Reducida 1 + 15 a por 12 | 40,0 % | 4,53 % | 0,646 % | 0,0357 % | 60,0 % | 43,6 % |
| E2 Reducida 1 + 15 a por 11 | 40,5 % | 4,47 % | 0,621 % | 0,0342 % | 59,5 % | 44,2 % |
| E5 Reducida 3 oficial sola | 35,2 % | 4,53 % | **0,748 %** | **0,0443 %** | 64,8 % | 36,4 % |
| E6 Reducida 1 + 7 a por 13 + 8 a por 11 | 40,1 % | 4,39 % | 0,614 % | 0,0340 % | 59,9 % | 40,0 % |

- Ninguna estructura de 18 € pasa del 40,5 % de P(≥10): con 18 € lo normal (6 de cada 10 jornadas) es acabar sin ninguna columna de 10.
- E1/E2 suben P(≥10) solo 0,5-1 punto y bajan P(14) en las dos mitades → no entran (el Pleno manda).
- E5 (Reducida 3 sola) sube P(≥13) +16 % y P(14) +22 % en las dos mitades (0,621→0,746 y 0,670→0,750; 0,0353→0,0439 y 0,0371→0,0447), pero choca con la regla de Carlos de diversificar (R3) y deja todas las columnas muertas más a menudo (64,8 % frente a 60,5 %). Se consulta a Carlos.
- En J23-J27 con la P de cada jornada (`alternativas_j23_j27.py`): en la J27 ninguna estructura pasaba de 8 aciertos (máx. 10).

## 3. X en Segunda y R10 (`x_segunda_r10.py`)
- Segunda 3.234 partidos: X esperada 29,6 %, real 29,8 % (mitades 30,4/31,0 y 28,8/28,7). Primera: 26,2 / 26,7 %. No hay X de menos en el precio.
- Bloques de 14: X reales media 3,95 (esperadas 3,90); en el 29,5 % de las jornadas salen más X que el tope R10. R10 ya se midió (3/12) y mejora P(≥13); no cambia.

## Conclusión
No es un fallo de la mesa ni de la X: con 18 € y columnas que buscan el 13/14, quedarse sin columnas de 10 pasa en 6 de cada 10 jornadas. Ninguna regla nueva mejora en las dos mitades sin chocar con una regla de Carlos. Única mejora medida: permitir la Reducida 3 oficial cuando dé más P(≥13), a cambio de menos diversificación → decisión de Carlos.
