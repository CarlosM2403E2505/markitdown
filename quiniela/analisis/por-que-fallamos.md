# ¿Por qué fallamos tanto? (sáb 5/12/2026)

Petición de Carlos: «hay algo que no estamos investigando… datos, minuto a minuto». No se repiten autopsia R8, sorpresas, R12 ni datos del Pleno.
Scripts en `modelo/fallos/` (descargas en /tmp/w). Resultados en `datos/por_que_fallamos.json`.
Fuentes: ESPN (API pública de marcadores, clase B: goles con minuto, penaltis, rojas), football-data.co.uk (clase B, cuota de cierre Pinnacle/media, Shin).

## 1. ¿Mala suerte o sesgo? Jornada a jornada (J19-J26, 112 partidos)

| | Esperado | Real |
|---|---|---|
| Favorito acierta (P de casas si hay, si no mesa) | 61,6 | **72** |
| Sorpresas (signo con P < 25 %) | 23,2 | 20 |
| Índice de sorpresa global (z) | 0 | **+1,7** (resultados MÁS previsibles de lo que decían las P) |

Mejor columna frente a lo que se podía esperar con las columnas jugadas (4.000 simulaciones con las P):

| Jornada | Mejor columna | Mediana esperada | Percentil | P(≥13) del boleto |
|---|---|---|---|---|
| J24 (36 €) | 11 | 10,6 | 75 % | 6,2 % |
| J25 | 10 | 9,5 | 76 % | 1,4 % |
| J26 | 11 | 9,9 | 87 % | 2,7 % |

**Conclusión:** no hay mala suerte ni sesgo escondido. Los boletos rindieron por encima de su media. No llegar a 13 es lo normal: con 18 € la probabilidad de 13+ ronda el 1-3 % por jornada (J27: 0,92 %), es decir, un 13 cada 35-100 jornadas.

## 2. Minuto a minuto (2.525 partidos de Primera y Segunda 2023-26 con cierre)

- El signo al 75' no es el final en el **25 %** de los partidos (al 85', el 16 %).
- De 1.196 fallos del favorito: 71 % ya estaban perdidos o empatados al 75'; **19 % se decidieron después del 75'**; 10 % el favorito ganaba al 75' y lo perdió; 13 % con penalti a favor del rival; 9 % con roja al favorito antes del 80' (con roja, el favorito gana el 31 % frente al 49 % esperado); 16 % 0-0.
- Nuestros 14 fallos del favorito en J23-J26 (sin Liga F ni Copa) encajan con esas tasas: 2 decididos tras el 75' (PSG–Roma, Sporting–United), 3 con penalti del rival, 1 roja temprana (Mallorca–Castellón). Es la varianza normal del fútbol, no un patrón propio.

## 3. ¿Sirve el minuto a minuto para pronosticar? (prueba fuera de muestra)

12 factores sacados del minuto a minuto de los 10 partidos previos de cada equipo (ventajas perdidas, goles tardíos a favor y en contra, rojas, remontadas, empates tardíos), sumados a la cuota de cierre. Entreno 2023-25, prueba 2025-26 (824 partidos), para «gana el favorito» y para «sale X».
- Mejor ganancia: 0,0017 de log-loss (ruido; el error típico es ~0,002). Varios empeoran. **Ninguno entra.** La cuota ya lo lleva.
- También se probó afilar las P de las casas (potencia 1,14, el favorito gana algo más de lo que dicen): mejora en 2023-26 pero empeora en 2019-22. **No es estable: no entra.** R12b ya recoge lo que es estable (favorito 65-75 %).

## 4. Qué es varianza y qué es corregible

- Varianza: casi todo. Un 25 % de partidos cambia de signo en el último cuarto de hora, y eso no se ve antes del partido.
- Corregible (ya corregido): mesa peor que las casas (R5b, R12), X infracubierta en columnas (R3/R10), fijos sin ficha (ficha de favorito).
- Lo que de verdad limita: el dinero. 18 € compran ~1 % de 13+. Sin regla nueva.
