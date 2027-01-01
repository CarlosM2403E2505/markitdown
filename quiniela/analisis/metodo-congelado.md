# Método congelado, de la J33 a la J42 (Carlos, 1/1/2027 22:36: «Confiemos en lo que pides. VAMOS POR ELLO»)
**Manda el 14.** Se revisa al abrir la J43, no antes.

## Qué se hace cada jornada
1. 18 €, 24 sencillas, 3 boletos de 8. Nunca reducidas.
2. Las 24 columnas más probables, sin topes de reparto (R25 en `reglas-mesa.md`, `boleto_r17.py`).
3. Probabilidades de las casas (media de varias, Shin) con R11, R12b, R16 y R19. R20 está quitada.
4. Pleno: un marcador, el más probable de las casas (R12c), en los 3 boletos.
5. Bajas y cuotas de los 30 equipos en cada repaso. Solo las fuentes A y B mueven precios.
6. `auditor_externo.py` antes de publicar. Con un fallo no se publica.
7. Con cada boleto se da la probabilidad de 10, 12 y 14.
8. En los dos días siguientes se cierra la jornada: resultado, mejor columna, premio oficial del boleto recomendado y Pleno. No se piden a Carlos boletos ni cobros.
9. Sueltas: solo probabilidad de las casas.

## Qué no se toca hasta la J43
Importe, número de columnas, forma del boleto, reglas de probabilidad y método del Pleno. Una mala jornada no es motivo.
Excepciones: un dato equivocado, un error de código o una orden expresa de Carlos. Se anotan aquí con fecha.
Las ideas nuevas se miden y se guardan para la J43.

## Con qué se juzga en la J43
| Medida | Cómo |
|---|---|
| Jornadas con ≥10, ≥11, ≥12 y ≥13 | Suma de las probabilidades publicadas frente a lo real |
| Calibración | Favoritos y X esperados frente a reales; log-loss de las casas frente a lo que ellas mismas esperan. Alarma si se pasa de 2 errores típicos |
| Dinero | Coste y premio oficial de lo recomendado |
| Comparar con otro método | Solo con el histórico (295 bloques o más), nunca con estas 10 jornadas: distinguir un 35 % de un 40 % pediría unas 1.500 |
| Regla nueva | Entra si mejora en las dos mitades y el conjunto supera 2 errores típicos |

Aviso: aunque todo vaya bien, lo normal es no ver ningún 14 en 10 jornadas. En las 9 medidas, la probabilidad media de 14 con las 24 más probables fue 0,7 % por jornada.
