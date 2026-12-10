# Autopsia de la construcción de columnas (J21-J28) · 10/12/2026

Encargo de Carlos (10/12): «demasiadas columnas a un mismo signo, no se hacen con las probabilidades reales; ¿algo del sistema antiguo estaba mejor?; ¿rendía más la reducida?».
Scripts: `modelo/autopsia_construccion/`. Datos: `datos/autopsia_construccion_1012.json`.
Muestra: 32.722 partidos de 12 ligas (football-data, B), 26/7/2019-9/12/2026, cuota de cierre Pinnacle (o media) sin margen; 2.337 jornadas simuladas de 14 partidos seguidos; dos mitades por fecha. Más las jornadas reales J21-J28 (`jornadas/jNN/jNN.json`).

## 1. J28: ninguna construcción la salvaba
- Favoritos acertados 3 de 11 (esperados 5,5). Con las P de la mesa, 3 o menos pasa un 10,5 % de las jornadas.
- Con las cuotas de la J28 y los 11 resultados, los cinco formatos medidos (24 top, R17, Reducida 3, Reducida 2 + 8, y lo jugado) se quedan en 5/11 como máximo.

## 2. Concentración de signos (coincidencia media entre columnas)
J21 83 % · J22 84 % · J23 84 % · J24 65 % · J25 59 % · J26 60 % · J27 65 % · J28 81 %. En la J28, 8 de 14 partidos llevaban el favorito en ≥ 90 % de las columnas (P media de esos favoritos 0,57).

## 3. Calibración
- Casas frente a resultado real (por tramos de favorito, las dos mitades): diferencias de 0-4 puntos; si acaso, los favoritos del 60-100 % ganan algo más de lo que dicen las casas. La X sale como dicen las casas (±1 pt). Las casas son «las probabilidades reales».
- R12b (X ×0,82 con favorito 65-75 %, España): log-loss 1,0164→1,0159 y 0,9927→0,9923. Se mantiene.
- % propios de la mesa frente a casas (J23-J28, 80 partidos): log-loss mesa 0,933 / 1,020 frente a casas 0,888 / 0,946, peor en las dos mitades. Los boletos ya usan las casas (R5b); afecta solo a la tabla «mesa %» y a los partidos sin cuota.

## 4. Formas de construir 24 columnas (18 €), 2.337 jornadas
| Formato | Coinc. | P(14)=Pleno* | P(≥13) | P(≥12) | Real ≥12 | Columnas ≥10 (media) | Ninguna ≥10 |
|---|---|---|---|---|---|---|---|
| A top-24 (sistema antiguo) | 84 % | 0,110 / 0,127 % | 1,05 / 1,17 % | 4,8 / 5,3 % | 5,6 / 6,1 % | 2,0 / 2,4 | 70 / 64 % |
| B R17 Reducida 1 + 15 (J29) | 82 % | 0,102 / 0,117 % | 1,05 / 1,17 % | 5,1 / 5,6 % | 5,4 / 6,4 % | 1,9 / 2,3 | 66 / 61 % |
| F Reducida 3 sola (R15) | 74 % | 0,058 / 0,064 % | 0,95 / 1,04 % | 5,4 / 5,8 % | 5,6 / 6,8 % | 1,5 / 1,8 | 62 / 58 % |
| I Reducida 2 + 8 | 75 % | 0,079 / 0,090 % | 0,98 / 1,09 % | 5,2 / 5,6 % | 5,6 / 7,0 % | 1,7 / 2,0 | 64 / 59 % |
| C muestreo proporcional a la P | 40 % | 0,006 / 0,007 % | 0,14 / 0,16 % | 1,4 / 1,5 % | 1,0 / 1,6 % | 0,4 / 0,5 | 69 / 67 % |
| D muestreo templado (P²) | 52 % | 0,028 / 0,032 % | 0,47 / 0,54 % | 3,5 / 3,9 % | 3,2 / 5,1 % | 0,9 / 1,1 | 60 / 57 % |
| E top con distancia ≥3 | 70 % | 0,058 / 0,065 % | 1,03 / 1,13 % | 6,0 / 6,5 % | 6,5 / 7,1 % | 1,6 / 1,8 | 57 / 53 % |
| G cobertura P(≥13) | 71 % | 0,064 / 0,072 % | 0,94 / 1,04 % | 5,5 / 5,9 % | 7,3 / 7,0 % | 1,7 / 1,9 | 60 / 56 % |
| H cobertura P(≥12) | 69 % | 0,057 / 0,065 % | 0,93 / 1,03 % | 5,6 / 6,1 % | 6,6 / 7,5 % | 1,6 / 1,8 | 57 / 55 % |
\* modelo, 1.ª / 2.ª mitad. El Pleno al 15 = P(14) × P(marcador), así que va en proporción a P(14).
Mezclas top-k + cobertura (16/18/20/22 + resto) frente a R17: ninguna mejora P(14), P(≥13) y P(≥12) a la vez en las dos mitades.

Lectura:
- Repartir los signos «según la probabilidad real» (C) hunde todo: Pleno ÷17, P(≥13) ÷7. Una columna con 14 signos al 55-60 % es mucho más probable que 14 signos repartidos.
- Concentrar en el favorito es lo óptimo para el 14 y el Pleno (es exacto: las columnas no pueden acertar 14 a la vez, el top por probabilidad conjunta es el máximo). Diversificar (E, G, H) sube P(≥12) un punto y baja menos veces a «ninguna de 10», pero cuesta un 45 % de Pleno.
- El sistema antiguo (top sencillas) da MÁS columnas de 10 de media (2,0-2,4) que las reducidas solas (1,5-1,8), pero también más jornadas sin ninguna. Todo o nada: J22 20 columnas de 10, J21 ninguna.

## 5. Jornadas reales J21-J27 con cada formato (cuotas de cada jornada)
Suma de mejores · columnas ≥10 · ≥11 · ≥12: top-24 73·48·15·3 · **R17 75·51·15·4** · Reducida 3 sola 77·42·12·4 · Reducida 2+8 73·43·13·1 · jugado 74·42·15·2. R17 es el que más columnas de 10, 11 y 12 habría dado (7 jornadas: indicio, no prueba).

## 6. Decisión de la mesa
- Ninguna regla nueva de construcción entra: ninguna mejora P(≥13), P(≥12) y Pleno en las dos mitades frente a R17.
- Se mantiene R17 (Reducida 1 oficial + 15 sencillas top), que ya es la de la J29: recupera la reducida (lo que pedía Carlos) sin perder el Pleno de las sencillas (−7 % de P(14) frente a todo sencillas, +0,3-0,5 pts de P(≥12)).
- La autopsia del 8/12 («diversificar no mejora») se mantiene con 2.337 jornadas y 12 ligas.
- Aviso medido: los % propios de la mesa rinden peor que las casas (80 partidos, las dos mitades). Con cuota, la tabla «mesa %» debe salir de las casas (Shin + R12b).
