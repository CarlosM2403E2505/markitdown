# R11 · Movimiento de cuotas (idea de Carlos, 3/12/2026)

**Pregunta de Carlos:** la cuota de 2+ días antes y la del día del partido no son iguales (1,56 el miércoles, 1,98 el domingo). ¿Sirve el movimiento para acercarnos más al resultado?

**Datos:** 5.878 partidos de Primera y Segunda 2019/20-2025/26 con cuota bet365 de apertura y de cierre (football-data.co.uk, clase B; copia en `datos/cuotas_movimiento/`). Script: `modelo/movimiento_cuotas.py`. Ajuste en 2019-23, prueba en 2023-26.

| Hallazgo | 2019-23 | 2023-26 (fuera de muestra) |
|---|---|---|
| Log-loss apertura → cierre | 1,0187 → 1,0159 | 0,9967 → 0,9957 |
| Favorito que se aleja ≥ 6 pts: apertura / cierre / real | 48,1 / 39,9 / **43,6 %** | 49,3 / 41,2 / **45,6 %** |
| Favorito que se acerca ≥ 6 pts: apertura / cierre / real | 46,0 / 54,1 / 55,4 % | 45,5 / 53,0 / 60,9 % |
| Mezcla 40 % apertura en los que se alejan ≥ 4 pts (419 / 259 casos) | w ajustado 0,40 | log-loss 1,0196 → **1,0178** |

**Lectura:** la última cuota es la mejor en general, y seguir la tendencia más allá del cierre no ayuda. Pero cuando el favorito se aleja ≥ 4 puntos, el mercado se pasa: el favorito gana unos 4 puntos más de lo que dice la cuota final, igual en las dos mitades. Cuando se acerca, el movimiento es bueno (incluso se queda corto).

**Regla R11 (entra 3/12, medida y positiva):** si el favorito de la primera lectura (jueves, 2+ días antes) pierde ≥ 4 puntos en la última lectura antes del definitivo, el boleto usa `última + 0,4 × (apertura − última)`. En el resto, la última cuota (R5b). En `reglas_mesa.probabilidades` (campo `mercado_apertura`; `R11 = False` la quita). Límite: nuestra «última» es la del sábado 11:45, no el cierre; los partidos del domingo y lunes se mueven después.

**Seguimiento (Trader):** cada jornada se guarda apertura (jueves), viernes, definitiva (sábado) y cierre (`historico_cuotas.py`), con el resultado y el error de la mesa frente a las casas. J27 empieza con la lectura del jueves 3/12 21:05. La regla se revisa con los casos reales de nuestras jornadas.
