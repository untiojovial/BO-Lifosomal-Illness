# Fase 5 · Resultados del desarrollo (protocolo v3)

**Estado:** desarrollo cerrado, test sin empezar. No hay ninguna referencia de test en disco ni en el repositorio.

El desarrollo del [protocolo v3](protocolo-v3.md) tenía dos fines:
- fijar η de EuRoC con la regla sellada;
- comprobar el código de punta a punta.

**No es una prueba de las hipótesis.** Las cuatro unidades de desarrollo no forman parte de la población de test, y con cuatro conglomerados el bootstrap no tiene valor inferencial. Las cifras de P1 a P3 se dan solo para comprobar el camino del análisis. Nada de lo que sigue cambia una hipótesis, una métrica ni un umbral del protocolo sellado.

Todas las cifras salen de `results/fase5/dev/`. Los comandos para reproducirlas están al final.

## 1. Pasos y commits

| Paso (sección 8 del protocolo) | Commit | Ficheros |
|---|---|---|
| 3. Plan de unidades y manifiesto de datos | `911f969` | `units.json`, `data-manifest.json.gz` |
| 4.1. Referencias de desarrollo y recibo | `e58dce8` | `dev/reference-receipt.json` |
| 4.2. Decisiones de TUM freiburg1_floor | `0f03c9a` | `dev/decisions/tum-freiburg1_floor.json` |
| 4.2. Decisiones provisionales de EuRoC (η = 0,010) | `58cddfd` | `dev/provisional/decisions/` |
| 4.3. Desenlaces (provisionales en EuRoC) | `58cddfd`, `b6019fa` | `dev/outcomes/tum-…`, `dev/provisional/outcomes/` |
| 4.4. Calibración de η de EuRoC | `b6019fa` | `dev/eta.json` |
| 4.5. Decisiones y desenlaces de EuRoC con η fijado | `3c0b355`, `61d01b1` | `dev/decisions/`, `dev/outcomes/` |
| 4.6. Latencia | cierre | `dev/latency/` |
| 4.7. Análisis | cierre | `dev/analysis.json` |

Las desviaciones y los cambios de código posteriores al sellado están en el [apéndice de decisiones.md](decisiones.md#apéndice--desviaciones-del-protocolo-v3-sellado). No hay desviaciones del protocolo.

## 2. Referencias

Las cuatro referencias se asocian a todos los fotogramas de la ventana de auditoría (cobertura 1,0). En la ventana posterior, la cobertura es 1,0 en EuRoC y 0,963 en freiburg1_floor. Las cuatro unidades son elegibles (cobertura ≥ 0,9). Las huellas SHA-256 de las referencias están en el recibo.

## 3. Tolerancia η de EuRoC

La regla empieza en 0,010 m y dobla η mientras se cumpla cualquiera de estas dos condiciones, como mucho tres veces:
- (a) el percentil 90 del ruido entre ejecuciones nominales supera η/2;
- (b) más del 20 % de los átomos con ATE alcanzan D.

El ruido se mide sobre 180 pares de ejecuciones nominales y la condición (b) sobre 432 átomos.

| η (m) | D (m) | Percentil 90 del ruido (m) | Átomos que alcanzan D |
|---|---|---|---|
| 0,010 | 0,233 | 0,0551 | 8,8 % |
| 0,020 | 0,467 | 0,0551 | 0,5 % |
| 0,040 | 0,933 | 0,0551 | 0 % |
| **0,080** | **1,867** | 0,0551 | 0 % |

**Resultado: η = 0,080 m, el máximo de la regla.**

**Resultado negativo.** La regla se detiene por el límite de duplicaciones, no porque el ruido quede por debajo de η/2:
- a 0,080 m, el percentil 90 del ruido (5,5 cm) sigue por encima de η/2 (4 cm);
- la condición (b) dejó de cumplirse desde 0,040 m, así que lo que lleva η al máximo es el ruido.

**Origen del ruido.** El ruido viene casi todo de una unidad. Percentil 90 y mediana de |ATE_r − ATE_r'| por unidad (60 pares cada una, cálculo descriptivo con el comando de la sección 9):

| Unidad | Percentil 90 (m) | Mediana (m) |
|---|---|---|
| MH_05_difficult | 0,0199 | 0,0082 |
| V1_02_medium | 0,1629 | 0,0266 |
| V2_01_easy | 0,0186 | 0,0066 |

En V1_02_medium, ejecuciones nominales de la misma configuración difieren en más de 16 cm una de cada diez veces.

**Consecuencias:**
- En EuRoC, «dañino» significa empeorar el ATE en más de 8 cm, o perder más de 5 puntos de cobertura.
- Es una tolerancia holgada frente al ATE típico de las secuencias fáciles (2 a 4 cm).
- El protocolo la fija así, y así se aplicará en test.

## 4. Resultados por unidad (ventana de auditoría)

Hay 30 pares ordenados por unidad. Pares dañinos y autorizaciones:

| Unidad | Autorizados | Dañinos | Dañinos autorizados | Inocuos autorizados |
|---|---|---|---|---|
| EuRoC MH_05_difficult | 30 | 0 | 0 | 30 de 30 |
| EuRoC V1_02_medium | 18 | 11 | **1** | 17 de 19 |
| EuRoC V2_01_easy | 30 | 0 | 0 | 30 de 30 |
| TUM freiburg1_floor | 30 | 0 | 0 | 30 de 30 |

Ahorro medio y ventana posterior:

| Unidad | Ahorro de los cortes (con salvaguarda) | Ahorro del orden aleatorio | Dañinos autorizados en la ventana posterior |
|---|---|---|---|
| EuRoC MH_05_difficult | 0,178 | 0,096 | 0 |
| EuRoC V1_02_medium | 0,192 | 0,121 | 0 |
| EuRoC V2_01_easy | 0,178 | 0,096 | 0 |
| TUM freiburg1_floor | 0,181 | 0,097 | **15** |

No hubo pares indeterminados.

**La autorización dañina de V1_02_medium** es el par 3-0, con la configuración 3 como candidata y la 0 como incumbente:
- la diferencia media del panel es 0,0167;
- en el desenlace, el ATE de la candidata es 0,233 m y el de la incumbente 0,089 m (ΔATE = 0,144 m, 1,8 veces η);
- la cobertura no cambia.

El panel y el desenlace son ejecuciones distintas de las mismas configuraciones. En la unidad más ruidosa, las réplicas del panel infravaloraron la diferencia.

**Fallos en la ventana posterior de freiburg1_floor.** En la ventana de auditoría, las seis configuraciones siguen todos los fotogramas, con ATE entre 0,010 y 0,012 m. En la ventana posterior:
- la configuración 2 pierde el seguimiento: cobertura 0,437;
- la configuración 4 también: cobertura 0,297;
- la configuración 5 baja a 0,895 de cobertura y sube a 0,031 m de ATE.

Así, 15 de los 30 pares, todos autorizados, son dañinos después. Es el límite que la sección 10 del protocolo ya declara: la decisión no se traslada a otra ventana del mismo recorrido.

## 5. Hipótesis principales (solo comprobación del análisis)

Las tres hipótesis se cumplen en desarrollo, con 120 pares y 4 conglomerados. Con 4 conglomerados las cotas no tienen valor inferencial.

| Hipótesis | Estimación | Cota (nivel 1 − 0,05/3) | Criterio |
|---|---|---|---|
| P1: P(dañino \| autorizado) | 1/108 = 0,009 | superior 0,036 | < 0,10 |
| P1: inocuos autorizados | 107/109 = 0,98 | — | ≥ 0,50 |
| P2: ahorro de los cortes − ahorro aleatorio | 0,080 | inferior 0,074 | > 0 |
| P3: ahorro con salvaguarda | 0,182 | inferior 0,178 | > 0,10 |

Por conjunto de datos:

| Conjunto | P(dañino \| autorizado) | Cota superior | P2 | P3 |
|---|---|---|---|---|
| EuRoC (90 pares) | 0,013 | 0,056 | 0,079 | 0,183 |
| TUM (30 pares) | 0 | 0 | 0,084 | 0,181 |

## 6. Secundarias

- **P1 en la ventana posterior.** Hay 15 dañinos entre 108 autorizados (0,139), con cota superior 0,417. Ahí P1 no se cumpliría. Todos los casos son de freiburg1_floor.
- **Proxy de estabilidad del protocolo v2.** Autoriza 74 pares, 11 de ellos dañinos, y coincide con la pérdida geométrica en el 52 % de los pares. Sus 11 autorizaciones dañinas son los 11 pares dañinos de V1_02_medium: el proxy los autoriza todos y la pérdida geométrica retiene 10.
- **Salvaguarda.** No se disparó nunca. Los 576 átomos auditados tienen causa `ok`: ninguno satura, falla o se queda sin poses.
- **Rondas de compra.** Los cortes secuenciales usan 7,4 rondas de media y los cortes por lotes 2,4.
- **Correlación de Spearman** entre la diferencia media del panel y ΔATE: 0,725, en 120 pares.
- **Sensibilidad a η:**
  - con η×0,5, hay 2 dañinos entre 108 autorizados (cota 0,071);
  - con η×1,5, hay 1 (cota 0,036).
- **Vista por unidad.** Una de las 4 unidades tiene al menos una autorización dañina. La cota de Clopper–Pearson al 95 % es 0,75.

## 7. Latencia

En cada unidad se audita un par, con réplicas nuevas y 4 trabajadores, y la máquina dedicada a ello. Tiempo transcurrido, en segundos, y número de réplicas en cada calendario:

| Unidad | Par | Panel completo | Cortes secuenciales | Cortes por lotes |
|---|---|---|---|---|
| EuRoC MH_05_difficult | 0-3 | 322,0 (48) | 304,5 (38) | 257,5 (38) |
| EuRoC V1_02_medium | 3-1 | 304,2 (48) | 396,8 (44) | 302,5 (46) |
| EuRoC V2_01_easy | 4-2 | 322,5 (48) | 378,5 (41) | 282,5 (42) |
| TUM freiburg1_floor | 1-5 | 181,2 (48) | 196,0 (38) | 151,7 (38) |
| **Cociente medio frente al panel** | | 1 | **1,126** | **0,877** |

**Resultado negativo.** Con 4 trabajadores, los cortes secuenciales son más lentos que el panel completo en 3 de las 4 unidades, aunque compran menos réplicas. Cada ronda compra una sola réplica y deja ociosos a los otros trabajadores. Los cortes por lotes son los más rápidos en las cuatro unidades; en V1_02_medium la ventaja es mínima (302,5 frente a 304,2 s).

**Acuerdo con la decisión original.** Las réplicas nuevas usan las mismas semillas, pero son ejecuciones nuevas.
- Con los calendarios «panel completo» y «cortes secuenciales», las cuatro decisiones coinciden con la original.
- Con los cortes por lotes coinciden 3 de 4. En V1_02_medium, el par 3-1, no autorizado en la decisión sellada, sale certificado y autorizado con las réplicas nuevas del calendario por lotes.

Esto no es un fallo de la regla por lotes, que es exacta sobre las réplicas que ve. Es la falta de determinismo de ORB-SLAM3: en una unidad ruidosa, la decisión depende de qué ejecuciones caen en el panel.

## 8. Qué se lleva al test

Al test se lleva solo lo que fija el protocolo: η_EuRoC = 0,080 m en `experiments/phase5.py`, con el código del commit de cierre. No se cambia ninguna regla.

Riesgos que el desarrollo deja a la vista, para leer el test:
- **Unidades tan ruidosas como V1_02_medium** pueden producir autorizaciones dañinas aunque la regla sea exacta. El panel solo ve 24 átomos por brazo.
- **La η de EuRoC es holgada** (8 cm) porque una unidad ruidosa domina el percentil conjunto. En unidades tranquilas, eso facilita que los pares resulten inocuos.
- **La decisión no se traslada a la ventana posterior.** freiburg1_floor lo muestra con claridad. El protocolo ya lo declara fuera de alcance y lo informa como secundaria.
- **El valor práctico de los cortes, en tiempo transcurrido, depende de usar lotes.** Los cortes secuenciales con 4 trabajadores tardan más que el panel completo.

## 9. Reproducción

Análisis (sin réplicas, unos segundos):
```sh
python -m experiments.phase5_analysis --phase dev   # -> results/fase5/dev/analysis.json
```

Ruido por unidad de la sección 3 (descriptivo, desde los desenlaces guardados):
```sh
python -c "
from itertools import combinations; import numpy as np, json
for u in ['MH_05_difficult','V1_02_medium','V2_01_easy']:
    w=json.load(open(f'results/fase5/dev/outcomes/euroc-{u}.json'))['windows']['audit']
    n=[abs(x-y) for c in w['configs'].values() for x,y in combinations([r['ate'] for r in c['runs'] if r['ate'] is not None],2)]
    print(u, len(n), np.quantile(n,0.9), np.median(n))"
```

Los detalles de la autorización dañina y de la ventana posterior salen de `results/fase5/dev/outcomes/*.json` (`windows.audit` y `windows.test`) y de `results/fase5/dev/decisions/*.json` (`pairs`). Los recuentos por unidad salen de `by_unit` en `analysis.json`.

Para repetir las réplicas hacen falta los datos y las referencias de desarrollo. Los comandos están en el README, en la sección «Fase 5 · Protocolo v3». Por la falta de determinismo de ORB-SLAM3, las réplicas nuevas no reproducen las guardadas bit a bit. El análisis sí reproduce los ficheros guardados.
