# Datos nuevos para el Pleno (5/12/2026)

Pregunta de Carlos: «¿Habéis investigado qué más datos de los partidos nos faltan? ¿Qué puedo decir para llevar esto al Pleno?»
Script: `modelo/datos_nuevos_pleno.py` (football-data.co.uk, clase B; Primera y Segunda; ajuste 2019-23 con 3.368 partidos, prueba fuera de muestra 2023-26 con 2.526). Base = R12c (1X2 + más/menos 2,5 de cierre, Shin). Métrica: log-loss del Pleno (16 casillas 0/1/2/M) y % de veces que el marcador más probable acierta.

## Resultado
Base casas: log-loss 2,5436, acierta el marcador más probable el **15,7 %**.

| Dato nuevo | Mejora (+ = mejor) | Acierto | ¿Entra? |
|---|---|---|---|
| Corregir el total de goles del mercado | −0,0009 ± 0,0003 | 15,7 → 15,8 | No (empeora) |
| Más empate cuando la X está cara | −0,0004 ± 0,0003 | 15,7 → 15,5 | No |
| Hándicap asiático de cierre (Pinnacle) además del 1X2 y más/menos | +0,0003 ± 0,0003 | 15,7 → 16,0 | No (ruido, 1 error típico) |
| Días de descanso (liga) | −0,0005 ± 0,0002 | 15,7 → 15,6 | No |
| Suerte de cara a puerta (goles frente a tiros a puerta recientes, «xG pobre») | −0,0004 ± 0,0012 | 15,7 → 15,6 | No |
| Movimiento del más/menos apertura→cierre | −0,0001 ± 0,0001 | 15,7 → 15,8 | No |
| **Todo lo que llega después de sellar** (onces, bajas, clima…: apertura frente a cierre) | +0,0039 ± 0,0022 | 16,4 → 15,7 | Techo: casi nada |

Conclusión: ningún dato nuevo mejora el marcador de las casas fuera de muestra. Incluso TODA la información que llega entre el jueves y el pitido (alineaciones, bajas de última hora, tiempo) solo mueve el log-loss 0,004 y no sube el acierto. El techo del Pleno con el mejor método conocido es ~16 % por jornada; con 1 Pleno por jornada, lo esperable es acertarlo 1 de cada 6-7 jornadas (si se aciertan además los 14).

## Fuentes revisadas (accesibles gratis)
| Fuente | Datos | Acceso desde el entorno | Valor medido |
|---|---|---|---|
| football-data.co.uk | Cuotas apertura/cierre, más/menos, hándicap, tiros, tiros a puerta | ✅ (ya en `datos/cuotas_movimiento`) | Ya usado (R11, R12) |
| OddsPortal | 1X2, más/menos, hándicap, marcador correcto | ✅ curl (marcador correcto tras aviso de edad) | Base de R12c |
| statz.ai | xG de Primera | ✅ | Sin histórico partido a partido para medir; el mercado ya lo incluye |
| Understat | xG por partido (Primera, desde 2014) | ❌ desde el contenedor (su API pide cabeceras de navegador; no se fuerza) · ✅ con el navegador | Pendiente; esperado ≈ el «xG pobre» (0) |
| Sofascore / Flashscore | xG, onces probables y confirmados | Solo navegador | Llegan después de sellar (Pleno el lunes) |
| FBref | xG avanzado | ❌ 403 | — |
| Open-Meteo (clima) | Lluvia, viento | ❌ bloqueado por la red del entorno | Dentro del +0,004 de «todo lo que llega después» |
| Árbitros | Tarjetas, penaltis | football-data no lo trae para España | Solo aviso (anexo G) |

## Qué puede decir Carlos que sí ayuda
1. «Leed el marcador correcto de bet365 justo antes de sellar» (lo más cercano al cierre); ya es lo que hace R12c.
2. Decir a qué hora sella: la lectura buena es la última antes de esa hora.
3. Si quiere más Pleno, la palanca no son datos sino **cobertura**: 2 marcadores en el Pleno (en sencillas distintas) suben del ~16 % a ~29 % en ese partido, a cambio de repartir columnas (decisión suya, §1.12/R12c).
