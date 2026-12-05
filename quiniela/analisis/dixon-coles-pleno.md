# Dixon-Coles para el Pleno (sáb 5/12/2026, Carlos: «con la actual»)

**Pregunta:** ¿la corrección Dixon-Coles (correlación entre goles: sube 0-0 y 1-1, baja 1-0 y 0-1) mejora el Pleno de las casas (R12c: λ del 1X2 Shin + más/menos 2,5, Poisson)?

**Datos:** football-data.co.uk (clase B), Primera y Segunda, cuotas de cierre bet365. rho ajustado en 2019-23 (3.368 partidos), probado en 2023-26 (2.526). Script `modelo/dixon_coles_pleno.py`, resultados `datos/dixon_coles_pleno.json`.

| Modelo | rho | Log-loss (16 casillas) | Acierta 1 marcador | Acierta con 2 marcadores |
|---|---|---|---|---|
| R12c (vigente) | 0 | 2,5436 | 15,7 % | 28,7 % |
| DC-A (mismas λ) | −0,052 | −0,0002 ± 0,0008 (peor) | 15,3 % | 28,5 % |
| DC-B (λ reajustadas al 1X2 y más/menos) | −0,051 | −0,0002 ± 0,0007 (peor) | 15,3 % | 28,6 % |

**J27 Sevilla–Málaga:** R12c M-0 16,2 %, M-1 13,4 %, 2-0 11,7 %, 1-0 10,8 %. Con DC: M-0 16,2, M-1 13,4, 2-0 11,7-11,8, 1-0 10,3. **El Pleno no cambia**: los dos marcadores jugados (M-0 y M-1) siguen siendo los dos más probables.

**Decisión:** no entra. Las casas ya ponen el empate y el más/menos en el precio; la corrección de marcadores bajos no añade nada fuera de muestra. Guardado en la app, sección «Mediciones».
