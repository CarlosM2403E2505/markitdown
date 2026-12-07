# Urgencia por clasificar en Europa (Carlos, 7/12/2026)

**Pregunta:** ¿la urgencia de un equipo por ganar (cierre de la fase de liga o de grupos) añade algo a la probabilidad de las casas?

**Datos:** betexplorer.com (B), media de casas 1X2 de cierre y resultado de Champions, Europa League y Conference, fases de grupos 2019-20 a 2023-24 (jornadas 5-6) y fases de liga 2024-25 y 2025-26 (últimas 3 jornadas): **770 partidos** con cuota (antes de 2019 betexplorer no guarda cuotas en el listado). Clasificación antes de cada partido calculada con todos los resultados. Scripts: `modelo/urgencia_uefa_descarga.py`, `modelo/urgencia_uefa.py`, `modelo/urgencia_uefa_zona.py`.

**Definición:** equipo «decidido» = su zona final (grupos: enumerando todos los resultados que faltan; fase de liga: top 8 / 9-24 / 25-36 con los puntos que aún puede sumar cada rival) ya no puede cambiar. Equipo «vivo» = aún se juega algo.

| Medición | Muestra | Resultado | ¿Entra? |
|---|---|---|---|
| Vivo contra decidido (219 partidos con algún decidido; 163 con uno solo) | 770 | El vivo gana **38,7 %** cuando las casas le dan **46,0 %**; X 23,3 % frente a 20,1 %. 2019-22: 35,3 vs 43,8 % (102); 2023-25: 44,3 vs 49,7 % (61). Champions 28,2 vs 36,4 %, EL 47,4 vs 52,9 %, UECL 45,7 vs 54,4 %. Ajuste ajustado en una mitad y probado en la otra: log-loss 0,8771→0,8765 y 0,9209→0,9161 (mejora en las dos). Mejora media fuera de muestra 0,0025 ± 0,0025 | **Sí (R14), débil**: solo cuando un equipo ya está decidido. Las casas sobrevaloran al que «necesita» ganar |
| Urgencia entre dos vivos (equipo en zona de eliminación) | 551 | Empeora en las dos mitades (0,8838→0,8858; 0,9590→0,9648) | No |

**R14:** si en un partido europeo uno de los dos equipos ya no se juega nada, la P de las casas se corrige con b = −0,21 (hacia el decidido) en el 1 y el 2 y c = +0,18 en la X (logit, ajuste con toda la muestra). La urgencia de los equipos vivos no se toca: ya está en la cuota.

**J28 (tras la J5 de la fase de liga):** los 30 equipos de los 15 partidos siguen con todo en juego (ningún equipo tiene su zona decidida) → R14 no cambia nada. Volver a mirarlo en la J7-J8 (enero).
