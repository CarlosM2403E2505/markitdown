# Medir como las casas (3/12/2026)

Petición de Carlos: «Tenemos que aprender a medir como miden las casas, quizás así nos acerquemos más al 15».
Script: `modelo/medir_como_casas.py` (datos football-data.co.uk, clase B: 5.894 partidos de Primera y Segunda 2019-26 con bet365, Pinnacle y la media al cierre, más/menos 2,5, hándicap asiático y tiros a puerta). Ajuste en 2019-23, prueba en 2023-26. Log-loss: menos es mejor.

## Resultados

| Prueba | Qué se midió | Resultado | Decisión |
|---|---|---|---|
| 1. Quitar el margen | Proporcional (lo de ahora) frente a Shin, potencia y odds-ratio | bet365: proporcional 1,0170 / 0,9957 → Shin 1,0169 / 0,9946. Shin gana en las dos mitades y en las tres fuentes (bet365, Pinnacle, media) | **R12a: Shin** en `sin_margen` (j27_run.py). Pasa ~1 punto de los modestos al favorito |
| 2. La casa más fina | bet365, Pinnacle y media al cierre (mismos partidos) | 2019-23: Pinnacle 1,0158 < media 1,0166 < bet365 1,0170. 2023-26: media 0,9971 < Pinnacle 0,9976 < bet365 0,9985. La apertura de bet365 (jueves) va detrás (0,9991) | Sin cambio: la diferencia es de 0,001. Si se tienen las dos, la media de OddsPortal es algo mejor que bet365 |
| 3. Modelo propio al estilo de las casas | (a) Ratings dinámicos de ataque y defensa (un «Elo de goles» con goles y tiros a puerta). (b) Rating sacado del mercado (hándicap asiático de los partidos anteriores) | Prueba: (a) 1,0138, (b) 1,0092, cierre 0,9946. Mezclados con la cuota de cierre: +0,0000 y +0,0002 ± 0,0009 | Ningún modelo propio mejora la cuota de cierre: la casa ya lo incluye todo. En 580 partidos 2024-26 el modelo de la mesa (1,0861) queda detrás de los ratings de goles+tiros (1,0624). Pendiente: usar estos ratings donde no haya cuota |
| 4. Sesgo que queda en el cierre | Favorito de las casas al 65-75 % | Da 69,5 % y gana 74,7 % (2019-23, 217); da 69,9 % y gana 76,1 % (2023-26, 176). La X: da 19 % y sale 15 % (Primera y Segunda). X ×0,82 mejora en las dos direcciones (+0,003 y +0,007 en el tramo, sin llegar a ser significativo), y coincide con los 16.862 partidos de `cuotas-historicas.md` | **R12b: X ×0,82** en el boleto (R5b) cuando las casas dan al favorito entre el 65 y el 75 % en Liga. Más del 75 % no (sale al revés) |
| 5. Pleno al 15 (0/1/2/M) | Goles esperados sacados solo del 1X2 frente a 1X2 + más/menos 2,5 de cierre (como monta la casa su marcador correcto) | 2.526 partidos: solo 1X2 2,5735 (15,1 % acierta el más probable) → 1X2 + más/menos 2,5 2,5436 (15,7 %). Dixon-Coles y la mezcla con la empírica no ayudan. En los 580 partidos con lambdas de la mesa: mesa 2,5838 frente a casas 2,5619 (ventaja casas +0,022 ± 0,011) | **Pendiente de Carlos** (choca con §1.12: «Pleno = el marcador más probable de la mesa») |

## Cómo mide la casa (lo aprendido)
1. Parte de un rating por equipo que se mueve partido a partido, y lo corrige con lo que dice el mercado de los partidos anteriores (b gana a a).
2. El 1X2 da quién gana; el más/menos 2,5 da cuántos goles. Con los dos saca los goles esperados de cada equipo y de ahí el marcador correcto. La mesa solo usaba el 1X2 o su propio modelo para el Pleno.
3. El margen no se reparte a partes iguales: la casa carga más a los modestos (sesgo favorito-longshot). Shin lo corrige.
4. Aun así, al cierre la X del favorito claro (65-75 %) sigue cara.

## J27
- R12a y R12b quedan en el código (`modelo/j27_run.py`, `herramientas/reglas_mesa.py`) y entran solas en el repaso del viernes 18:00 y en el definitivo del sábado 11:45. En la J27 ningún favorito de las casas cae entre el 65 y el 75 % (R12b no actúa); Shin sube ~1 punto a cada favorito. El provisional 3 no se ha tocado.
- Pleno Sevilla–Málaga con el método de la casa (bet365 1X2 1,42/4,5/7,5 y más de 2,5 al 58 % sacado de su marcador correcto): **M-0 16,5 %, M-1 13,5 %**, 2-0 11,8 %, 1-0 10,9 %. La mesa: M-1 11,8 % y M-0 11,8 % (empate).
