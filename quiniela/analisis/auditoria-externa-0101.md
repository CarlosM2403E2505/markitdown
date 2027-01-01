# Auditoría externa (1/1/2027)
Hecha fuera de la mesa, con código propio. Muestras: J19-J32, 6.275 partidos de Primera y Segunda 2019-26 (football-data, cierre) y cálculo exacto de las 4.782.969 combinaciones por jornada.

## Qué está bien
- J33: lista (2 fuentes), % de las casas rehechos desde las cuotas, 24 columnas distintas, 18 €, boletos, Pleno, 30 equipos, página y app iguales al boleto. 0 fallos.
- Escrutinios J24-J32 rehechos: la mejor columna registrada coincide en las 5 que la tienen (J24 11, J25 10, J27 10, J30 11, J32 10). Sin registrar: J26 = 11, J28 = 7, J29 = 10.
- Las casas están calibradas en lo jugado (J23-J32, 122 partidos): favoritos 73 con 69,4 esperados (±5,2), X 30 con 26,3. Log-loss 0,918 con 0,928 esperado. Los malos resultados son varianza, no un precio equivocado.

## Fallos evitables
1. **El reparto de la J33 provisional (R23) es el peor de los dos mundos.** Obligar a que el signo principal falte en 1 sola columna ni reparte ni concentra. Exacto, 9 jornadas: las 24 más probables superan a R23 en P(14), ≥13, ≥12, ≥11 y ≥10 en las 9 (P(14) media 0,620 → 0,708 %). Repartir de verdad (R18 + R21) supera a R23 en ≥10 en las 9, pero baja P(14) en las 9. J33: R23 0,116 % y 34,0 %; más probables 0,130 % y 38,7 %; R18 + R21 0,073 % y 38,5 %. Carlos (1/1, 22:21) quiere repartir: su coste es P(14) y hay que decirlo cada jornada.
2. **El modelo de la mesa es peor que las casas:** log-loss 0,972 frente a 0,918, diferencia 0,054 ± 0,015 en 122 partidos. Ya no hace el boleto, pero sale en la app y pesa un 40 % en las apuestas sueltas.
3. **Ajustes finos sin prueba suficiente** (R11, R12b, R19, R20). Mejora por partido sobre el cierre:
   | Regla | 2019-23 | 2023-26 |
   |---|---|---|
   | R11 | −0,0001 ± 0,0004 | +0,0003 ± 0,0003 |
   | R12b | +0,0006 ± 0,0003 | +0,0004 ± 0,0004 |
   | R19 | +0,0005 ± 0,0002 | 0,0000 ± 0,0003 |
   | R20 | +0,0007 ± 0,0005 | **−0,0005 ± 0,0004** |
   | Las cuatro | +0,0015 ± 0,0007 | +0,0002 ± 0,0006 |
   R20 empeora en la mitad reciente. Con 42 mediciones y el criterio «mejora en las dos mitades» sin pedir tamaño, 1 de cada 4 ideas inútiles pasa por azar. Propuesta: exigir además 2 errores típicos en el conjunto.
4. **El método cambia casi cada jornada.** J24-J33: reducida + 39, 24 optimizadas, reducida + 15, 48 más probables, reducida + 39, reducida + 15 con 4 X, 24 con R18 y R21, 24 sin ellas; 18 o 36 € (la J28 pasó por 54 y 90 en el plan). R21 y R18 costaron un 43 % de P(14) en la J32. Ningún método se puede juzgar con 1-2 jornadas.
5. **No hay registro de lo sellado ni de lo cobrado** (J25-J32), falta el marcador del Pleno de la J29, no hay archivo de la J31, y pleno_registro.json se para en la J24. Carlos cobró 185 € con 12 aciertos en la J27 y nuestras columnas llegaron a 10: no se sabe qué boleto fue.
6. **Instrucciones contradictorias.** El prompt v9 §4 mandaba hacer el boleto con reglas_mesa.py y el desempate de reducidas (corregido hoy), CLAUDE.md decía que las cuotas no entran (corregido hoy) y quiniela-prompt-v6, la rama «principal», va 11 commits por detrás.
7. **La auditoría era de la propia mesa.** Ahora hay `herramientas/auditor_externo.py`, independiente, que bloquea con un fallo. No detecta un dato de origen mal leído si la fuente lo da mal.

## Qué se puede esperar con 18 €
| | J24 | J25 | J26 | J27 | J28 | J29 | J30 | J32 | J33 |
|---|---|---|---|---|---|---|---|---|---|
| P(14), 24 más probables (%) | 1,52 | 0,24 | 0,18 | 0,11 | 0,55 | 0,47 | 3,01 | 0,17 | 0,13 |
| P(14 + Pleno) (%) | 0,26 | 0,03 | 0,03 | 0,02 | 0,06 | 0,15 | 0,52 | 0,03 | 0,04 |
- Media de Pleno 0,126 % por jornada: 1 de cada unas 800 jornadas.
- **Lo que de verdad cambia la probabilidad es la jornada, no la regla.** J25, J26, J27, J32 y J33 son 5 de 9 jornadas (90 de 162 €) y suman el 13 % de P(14) y el 12 % del Pleno. J24 y J30 (europea y Copa) suman el 71 %. Las fáciles pagan menos.
- Ninguna regla de columnas pasa de un +14 %. Más reglas nuevas no evitarán los fallos.
