# Fase 3, parte local: qué regla prerregistrar y cuántas escenas hacen falta

Se hizo sin ejecutar ORB-SLAM3: solo con las pérdidas por átomo ya archivadas. Responde a dos preguntas del [protocolo v2](protocolo-v2.md).

## 1. La regla más barata depende de la tasa de autorización

Todas las reglas llegan a la misma decisión; solo cambia cuántas ejecuciones compran. Se construyeron 10.290 paneles con pérdidas reales:
- los replays de auditoría sellados del piloto (01 y 08);
- las 150 repeticiones de la fase 2 (00).

Cada panel tiene 4 filas por brazo, como en el piloto. Se variaron cuatro cosas:
- el estrés de la candidata: sus pérdidas multiplicadas por 1, 2, 3 o 5;
- el margen: 0,02, 0,05 o 0,10;
- la anchura del intervalo pendiente: 1000 o 300 milésimas;
- el precio: unitario o los segundos medidos de cada configuración.

Compras opcionales medias, con precios unitarios:

| Escenario | Autorizadas | `cuts` | `balance` | `rounds` | `cheapest` |
|---|---:|---:|---:|---:|---:|
| Candidata sin estresar | 89 % | **3,16** | 4,59 | 3,27 | 3,25 |
| Estrés ×2 | 62 % | **4,25** | 4,86 | 4,83 | 4,49 |
| Estrés ×3 | 38 % | 4,78 | **4,62** | 5,51 | 5,07 |
| Estrés ×5 | 9 % | 4,79 | **3,86** | 6,46 | 5,19 |
| Margen 0,10 | 76 % | **3,37** | 4,49 | 3,79 | 3,63 |
| Margen 0,05 | 50 % | **4,33** | 4,72 | 5,12 | 4,66 |
| Margen 0,02 | 28 % | 4,96 | **4,31** | 5,98 | 5,11 |
| **Total** | — | **4,22** | 4,51 | 4,96 | 4,47 |

Con precios en segundos medidos, la media es 22,9 s con `cuts`, 25,0 s con `balance`, 30,0 s con `rounds` y 26,4 s con `cheapest`. El óptimo retrospectivo medio es 15,7 s.

**Lectura:**
- `cuts` es la más barata cuando la mayoría de transferencias se autorizan, y también en conjunto.
- `balance` gana cuando la mayoría se rechazan, porque persigue testigos de refutación.
- `rounds` es la más cara: compra certificados enteros que, al refutar, no hacían falta (Proposición 10e).

Como la auditoría existe para autorizar transferencias buenas, el protocolo v2 propone `cuts` como regla primaria y `balance` como comparador con garantía en los dos sentidos.

**Peor cociente observado** (gasto entre $C^*$ o $R^*$): 4,0 con `cuts`, 3,0 con `balance`, 7,0 con `rounds` y 5,0 con `cheapest`. Con segundos: 4,76; 3,82; 7,25; 4,76.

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
