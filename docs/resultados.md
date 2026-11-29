# Qué ocurrió en KITTI 01 y 08

**En el único recorrido donde AxisBO recomendó dos configuraciones distintas, la auditoría terminó tras 21 de las 26 ejecuciones del panel completo. El orden simple de menor coste terminó con las mismas 21.** En el tramo posterior, la recomendación transferida aumentó el error absoluto de trayectoria (ATE) en 0,028 m frente a la local y mantuvo el seguimiento de los 80 fotogramas. El aumento quedó dentro del margen exploratorio de 0,10 m.

El control fijo de KITTI 01 dio un resultado distinto y relevante para el diseño. La prueba sin referencia autorizó la configuración candidata y el ATE posterior aumentó **0,404 m**, con igual cobertura. Este caso delimita qué protege el certificado y por qué hace falta evaluar geometría en datos reservados. [Protocolo anterior a las consultas en destino](https://github.com/untiojovial/BO-Lifosomal-Illness/commit/69c40c18a2f8c91a812c05c45104ea755cdd709a) · [Decisiones publicadas antes de abrir las referencias](https://github.com/untiojovial/BO-Lifosomal-Illness/commit/0bb00df7d4ca9e49a3ff8f8e3eb0b2737c6b55ea)

## Decisiones y geometría

La escena fuente fue KITTI 00. Para cada destino se usaron 24 pares estéreo en búsqueda, otros 24 en auditoría y 80 pares reservados en evaluación. Se empleó el mismo experto de AxisForgeBO, con las mismas tres consultas por brazo, cambiando la disponibilidad del archivo histórico. La configuración se expresa como número máximo de características ORB y umbral FAST inicial. La recomendación terminal maximiza la media predictiva en las seis opciones, incluidas opciones aún sin consultar.

| Recorrido y comparación | Candidata / local | Decisión sin GT | ATE candidata / local | Diferencia | Cobertura de ambas | Margen geométrico |
|---|---|---|---:|---:|---:|---|
| 01 · recomendaciones BO | (900,12) / (900,12) | Coincidencia | 1,694 / 1,694 m | 0 por identidad | 80/80 | Sin contraste entre configuraciones |
| 08 · recomendaciones BO | (1500,12) / (2100,12) | Autorizada | 0,335 / 0,307 m | +0,028 m | 80/80 | Dentro |
| 01 · control fijo | (900,28) / (2100,12) | Autorizada | 1,584 / 1,180 m | +0,404 m | 80/80 | Fuera |
| 08 · control fijo | (900,28) / (2100,12) | Autorizada | 0,304 / 0,307 m | −0,003 m | 80/80 | Dentro |

Cada aumento positivo representa mayor error de la candidata. Se alineó cada trayectoria mediante una transformación rígida sin cambio de escala y se usaron marcas comunes. El RPE traslacional a cinco fotogramas en la comparación BO de 08 fue 0,196 m para la transferida y 0,194 m para la local. Fue 0,383 frente a 0,276 m en el control fijo de 01. La discrepancia en 01 aparece así en dos escalas de evaluación. Los umbrales geométricos del protocolo eran 0,10 m de degradación de ATE y cinco puntos porcentuales de pérdida de cobertura. Son márgenes de este piloto, sin prueba poblacional de equivalencia. [Geometría 01](../results/geometry-01.json) · [Geometría 08](../results/geometry-08.json)

## Coste de autorizar

| Comparación | Cortes | Menor coste | Aleatorio fijado | Exhaustivo | Segundos imputados, cortes / exhaustivo |
|---|---:|---:|---:|---:|---:|
| 08 · BO | 21 | 21 | 24 | 26 | 114,47 / 142,69 |
| 01 · control fijo | 21 | 21 | 24 | 26 | 110,62 / 139,54 |
| 08 · control fijo | 21 | 21 | 24 | 26 | 110,54 / 137,52 |

El panel parte de 18 ejecuciones obligatorias, dos nominales y 16 perturbadas. En las tres comparaciones bastó terminar tres filas de la candidata para acotar los daños a uno de cuatro. Las tres compras alcanzaron el coste retrospectivo óptimo. El orden simple desempata por índice y escoge esas mismas filas. La evaluación completa posterior dio cero daños incluso bajo el peor acoplamiento de las pérdidas observadas. El placebo emparejado local contra el mismo registro dio cero por construcción. En estos paneles el tipo de acoplamiento no cambió la decisión final. [Trazas 01](../results/panels-01.json) · [Trazas 08](../results/panels-08.json) · [Costes por regla](../results/panel-costs.csv)

En 08 el ahorro de cinco ejecuciones equivale al **19,2 % del panel**. Al incluir las ocho ejecuciones físicas de búsqueda compartidas por los proponentes se pasa de 34 a 29 ejecuciones, un 14,7 %. Si se imputa además una vez el desarrollo del archivo de 00, son 46 frente a 41, un 10,9 %. La alternativa de ejecutar sólo la búsqueda local utilizó seis ejecuciones de búsqueda en ese destino y prescindiría de la auditoría. Por tanto, el piloto mide una reducción en el coste de **exigir una decisión certificada**. La mejora computacional específica del orden de cortes frente a su rival sencillo fue cero. [Búsqueda por brazo](../results/search-costs.csv)

Como análisis posterior de desempates, contamos los 40.320 órdenes posibles de las ocho compras opcionales bajo los mismos resultados. Un orden elegido uniformemente necesita en promedio 5,4 compras opcionales en cada uno de estos tres paneles. Sólo 2.880 órdenes igualan el mínimo de tres. Esta enumeración reutiliza las mismas observaciones y no aporta escenas adicionales. [Distribución exacta](../results/order-sensitivity.csv)

## Qué se ejecutó y qué se comprobó

Hubo **101 ejecuciones físicas** de ORB-SLAM3 y 2.872 pares de fotogramas procesados contando sus repeticiones. La suma de duraciones de los procesos fue de 558,7 s, con 394,5 s en inicialización del backend y 85,0 s dentro de llamadas de seguimiento. El resto incluye E/S, perturbaciones y cierre. Dos recorridos se procesaron en paralelo. Los tiempos de las políticas simulan el coste de sus subconjuntos de ejecuciones medidas y se distinguen del tiempo total de pared. Un servicio con el vocabulario en memoria tendría otra estructura de costes. [Contabilidad física](../results/physical-costs.csv)

- Cada trayectoria reservada conservó sus poses y estados por fotograma. Un segundo proceso independiente para la configuración local cambió su ATE en +0,0015 m en 01 y −0,0052 m en 08. Una sola repetición por destino permite observar variación del backend, pero no estimar su distribución.
- Se recalcularon las ocho trayectorias de evaluación con otra implementación de ATE y RPE. Se comprobaron giros, traslaciones, máscaras y los 75 pares a cinco fotogramas por trayectoria. Las dos referencias completas del espejo coincidieron byte a byte con otra distribución de evaluación KITTI. [Comprobación numérica](../pilot/check_geometry.py) · [Huellas y sello previo](../results/reference-receipt.json) · [Segunda distribución cotejada](https://github.com/Huangying-Zhan/kitti-odom-eval/tree/4b850b0815dcd28edef893ca3422125b04a02397/dataset/kitti_odom/gt_poses)
- Se comparó la cuenta de daño con permutaciones exhaustivas y el coste del certificado con enumeración de conjuntos de auditorías en paneles de prueba. El recálculo de los registros reales reprodujo los tres veredictos prospectivos y el orden de sus compras. [Pruebas](../tests/test_pilot.py) · [Verificador de los registros](../pilot/report.py)

## Dictamen del comité

El piloto respalda la factibilidad de interrumpir una auditoría conservando el veredicto exhaustivo para una pérdida de estabilidad en un panel finito. Sólo hubo un duelo BO con recomendaciones distintas. Los dos controles fijos describen las configuraciones prerregistradas y comparten datos con los duelos BO. Los fragmentos de unos ocho segundos no ensayan cierres de bucle largos, pérdidas sostenidas de seguimiento ni generalización a ubicaciones independientes.

**La siguiente inversión debería someter a prueba la relación entre estabilidad y daño geométrico.** El control de 01 contradice la interpretación de que toda autorización basada en ese proxy protege el margen de ATE en un tramo posterior. El piloto por sí solo no separa las causas posibles, entre ellas el cambio de tramo y una configuración estable que acumula deriva. Un nuevo estudio debería congelar esa relación antes de abrir otras escenas, incluir tramos largos y difíciles, y medir tanto autorizaciones perjudiciales como abstenciones. La ventaja de la política de compras debe superar al mejor orden simple a igual coste integral. Hoy hay un resultado de factibilidad y un contraejemplo empírico. La superioridad algorítmica, la seguridad geométrica y la prioridad para una publicación Q1 permanecen abiertas. [Revisión bibliográfica del comité](antecedentes.md)
