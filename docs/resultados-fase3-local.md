# Fase 3, parte local: qué regla prerregistrar y cuántas escenas hacen falta

Se hizo sin ejecutar ORB-SLAM3: solo con las pérdidas por átomo ya archivadas. Responde a dos preguntas del [protocolo v2](protocolo-v2.md).

## 1. La regla más barata depende de la tasa de autorización

Todas las reglas llegan a la misma decisión; solo cambia cuántas ejecuciones compran. Se construyeron paneles con pérdidas reales:
- los replays de auditoría sellados del piloto (01 y 08);
- las 150 repeticiones de la fase 2 (00).

Cada panel tiene 4 filas por brazo, como en el piloto. Se variaron cuatro cosas:
- el estrés de la candidata: sus pérdidas multiplicadas por 1, 2, 3 o 5;
- el margen: 0,02, 0,05 o 0,10;
- la anchura del intervalo pendiente: 1000 o 300 milésimas;
- el precio: unitario o los segundos medidos de cada configuración y secuencia.

Los dos modelos de precio se evalúan **sobre los mismos paneles**. Se usaron **10.276** paneles. Otros 524 se descartaron porque, con anchura 300, el átomo pendiente no cabía en su intervalo; 369 de ellos tienen estrés ×5 y 155 estrés ×3. Ese descarte eleva ligeramente la tasa de autorización en esas filas.

| Escenario | Autorizadas | `cuts` | `balance` | `rounds` | `cheapest` | Óptimo |
|---|---:|---:|---:|---:|---:|---:|
| **Precios unitarios** (compras opcionales) | | | | | | |
| Estrés ×1 | 89 % | **3,15** | 4,59 | 3,26 | 3,24 | 2,85 |
| Estrés ×2 | 61 % | **4,19** | 4,80 | 4,80 | 4,45 | 3,26 |
| Estrés ×3 | 38 % | 4,75 | **4,60** | 5,48 | 5,07 | 3,05 |
| Estrés ×5 | 10 % | 4,68 | **3,81** | 6,44 | 5,07 | 2,52 |
| Margen 0,02 | 28 % | 4,89 | **4,27** | 5,94 | 5,06 | 2,77 |
| Margen 0,05 | 49 % | **4,28** | 4,67 | 5,12 | 4,62 | 3,11 |
| Margen 0,10 | 76 % | **3,33** | 4,46 | 3,75 | 3,60 | 2,91 |
| Total | 51 % | **4,17** | 4,47 | 4,94 | 4,43 | 2,93 |
| **Precios en segundos medidos** | | | | | | |
| Estrés ×1 | 89 % | **21,1** | 25,5 | 23,7 | 25,5 | 15,3 |
| Estrés ×5 | 10 % | **19,7** | 19,9 | 35,2 | 22,0 | 13,5 |
| Margen 0,02 | 28 % | **23,8** | 24,6 | 33,9 | 25,8 | 14,9 |
| Total | 51 % | **22,8** | 25,0 | 30,1 | 26,3 | 15,8 |

**Lectura:**
- Con precios unitarios, `cuts` es la más barata cuando la mayoría de transferencias se autorizan, y `balance` cuando la mayoría se rechazan.
- Con precios en segundos, `cuts` es la más barata en todos los escenarios. `balance` reparte el gasto entre los dos brazos aunque las ejecuciones de uno de ellos sean más caras.
- `rounds` es siempre la más cara al rechazar: compra certificados enteros que no hacían falta (Proposición 10e).

Por eso el protocolo v2 fija `cuts` como regla primaria y `balance` como comparador con garantía en los dos sentidos.

Esto deja abierta una variante: elegir la regla según la decisión que una predicción considere más probable. Es el reparto de papeles de Sui y Tang: la predicción guía la adquisición y la parada sigue siendo exacta. Esa variante no heredaría las garantías de peor caso y habría que evaluarla como exploratoria.

**Límites.** Los paneles reutilizan pocas configuraciones y tres secuencias, y el estrés es multiplicativo. Sirven para ordenar las reglas, no para predecir el coste en escenas nuevas.

[Experimento](../experiments/rule_choice.py) · [Resultados por celda](../results/fase3/rule-choice.json)

```sh
python -m experiments.rule_choice results --out results/fase3/rule-choice.json
```

## 2. Cuántas escenas hacen falta para calibrar el margen

La calibración por secuencia fija (teoría, §10; `prism/calibration.py`) solo puede certificar un margen si el p-valor binomial exacto baja de $\alpha$. Con cero autorizaciones dañinas, eso exige $(1-\beta)^m\le\alpha$:

| $\beta$ | $\alpha$ | Escenas de desarrollo mínimas |
|---:|---:|---:|
| 0,10 | 0,05 | 29 |
| 0,05 | 0,05 | 59 |

Con las tres comparaciones del piloto no se certifica ningún margen (`test_pilot_cannot_calibrate_and_order_matters`). La calibración necesita un estudio de desarrollo propio, que es la parte de la fase 3 que requiere ejecutar ORB-SLAM3 y queda para Codex ([tareas](tareas-codex.md)).
