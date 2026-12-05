# Protocolo v2 · Fases 3 y 4 (borrador para prerregistro)

**Estado: borrador, sin sellar.** Se sellará con un commit y un registro externo con sello de tiempo (OSF u otro equivalente) **antes** de ejecutar cualquier escena de desarrollo o de test. Las casillas marcadas **[DECISIÓN]** son del autor y deben cerrarse antes del sellado. El protocolo del piloto ([protocolo.md](protocolo.md)) sigue congelado y no se modifica.

Este borrador incorpora lo aprendido hasta ahora:
- el margen del piloto, 0,10, era demasiado holgado;
- en KITTI la semilla fija buena parte del emparejamiento (fase 2);
- Sui y Tang (2026) ya publicaron el marco general de "certificar la decisión";
- la regla más barata depende de la tasa de autorización ([resultados locales de la fase 3](resultados-fase3-local.md)).

## 1. Pregunta y variables principales

**Pregunta.** Al transferir configuraciones de ORB-SLAM3 entre recorridos, ¿autoriza la auditoría certificada solo transferencias que no dañan la geometría, con menos ejecuciones que el panel completo y con un margen calibrado en desarrollo?

**Variables principales** (estudio confirmatorio, solo escenas de test):

| | Variable | Cálculo |
|---|---|---|
| P1 | Riesgo conjunto: autorizar y dañar la geometría | Proporción de escenas de test con autorización y $\Delta\mathrm{ATE}>\eta$, con cota superior exacta de Clopper–Pearson al 95 % |
| P2 | Coste de decidir | Ejecuciones opcionales y segundos medidos hasta la decisión con la regla primaria, frente al panel completo, en diferencias pareadas por escena |

**Variables secundarias:**
- tasa de autorización y $\Delta\mathrm{ATE}$ de las autorizadas;
- coste de las reglas `balance`, `rounds` y `cheapest`;
- razones frente a $C^*$ y $R^*$;
- decisión bajo emparejamiento físico, independiente y libre;
- $\gamma^*$ por escena;
- ICC de la semilla entre configuraciones.

## 2. Datos y unidades independientes

La **unidad independiente es la secuencia completa**: ninguna parte de una secuencia pasa a otra partición. Si dos secuencias recorren el mismo lugar, forman un solo grupo.

| Conjunto | Modalidad | Licencia | Uso propuesto |
|---|---|---|---|
| KITTI odometry, 00–10 con referencia | Estéreo | CC BY-NC-SA 3.0, solo uso académico | 00 como archivo fuente (como en el piloto). **[DECISIÓN]** Reparto del resto entre desarrollo y test, tras comprobar qué secuencias comparten lugar |
| TUM RGB-D, secuencias con referencia pública | RGB-D | CC BY 4.0 (página oficial) | Desarrollo y test, por escena |
| EuRoC MAV | Estéreo | **Sin confirmar**: revisar el registro del ETH Research Collection (DOI 10.3929/ethz-b-000690084) | Solo si la licencia lo permite. Tiene únicamente tres entornos |

**Tamaño muestral.** Con $\beta=0{,}10$ y $\alpha=0{,}05$, la calibración necesita **al menos 29 unidades de desarrollo** sin autorizaciones dañinas para certificar algún margen (`prism.calibration.scenes_needed`). En test, con cero daños, la cota de Clopper–Pearson al 95 % es $1-0{,}05^{1/m}$: 9,5 % con $m=30$ y 4,9 % con $m=60$. **[DECISIÓN]** Objetivo de unidades de test según las secuencias disponibles. Si no se alcanza, la cota se publica tal cual, sin rebajar la exigencia.

Las imágenes y las referencias se descargan con hashes fijados, como en el piloto. Las referencias de test se descargan solo después del sellado del paso 4 (sección 7).

## 3. Backend, configuraciones y búsqueda

- **Backend principal:** ORB-SLAM3 mediante pyorbslam3 0.1.3, estéreo para KITTI y EuRoC, RGB-D para TUM, en CPU y con el entorno Docker del repositorio.
- **Segundo backend [DECISIÓN]:** debe ser de naturaleza distinta. Antes de elegirlo hay que comprobar su licencia, si funciona en CPU y si tiene interfaz en Python.
- **Configuraciones:** las seis del piloto (características ORB 900/1500/2100 × FAST inicial 12/28, mínimo 7).
- **Búsqueda:** AdaptiveTransfer fijado, con archivo vacío (local) y con archivo (transferencia). El archivo solo contiene unidades de desarrollo.
- **Tramos:** contiguos y de **300 fotogramas** como mínimo, para incluir giros y, donde los haya, cierres de bucle. Búsqueda, auditoría y evaluación usan tramos disjuntos de la misma secuencia.

## 4. Pérdida, panel e intervalos

- **Pérdida:** la del piloto, $0{,}7\min(1,\mathrm{RMSE}/0{,}5\,\mathrm{m})+0{,}3(1-\text{cobertura})$, en milésimas.
- **Panel:** $n=8$ filas por brazo, $K=3$ átomos por fila, tolerancia $h=\lfloor n\delta\rfloor$ con $\delta=0{,}25$ ($h=2$). Cada fila comparte semillas entre brazos. **[DECISIÓN]** $n$ y $\delta$.
- **Intervalo del átomo pendiente:** $[0,\hat q]$, donde $\hat q$ es el cuantil conformal $1-\alpha_{\rm int}$ de los átomos de desarrollo, con $\alpha_{\rm int}=0{,}01$ por fila. El riesgo de que algún intervalo no cubra su valor queda acotado por $n\alpha_{\rm int}$ (Proposición 12). Si un valor revelado cae fuera de su intervalo, la auditoría se marca como no válida y se informa.
- **Precio:** los segundos medidos de cada ejecución en frío. Se informa también el coste en número de ejecuciones.

## 5. Regla de auditoría

- **Primaria: `cuts`.** Es la más barata cuando la mayoría de transferencias se autorizan, y en conjunto en paneles construidos con pérdidas reales ([resultados locales](resultados-fase3-local.md)). Su garantía demostrada al autorizar es $(n+h+1)C^*$, y al refutar $2nR^*$.
- **Comparador con garantía en los dos sentidos: `balance`** (Proposición 10f): $2(h+1)C^*$ y $2nR^*$.
- **Otros comparadores:** `rounds`, `cheapest` y el panel completo.

Todas las reglas comparten la misma prueba de parada, así que la decisión es idéntica y solo cambia el coste. Las comparadoras reutilizan las ejecuciones físicas. **[DECISIÓN]** Crédito máximo por escena; se propone el panel completo.

## 6. Calibración del margen (solo desarrollo)

**Parámetros:**
- rejilla de $\varepsilon$, de estricta a laxa: 0,005; 0,01; 0,02; 0,03; 0,05; 0,075; 0,10;
- $\beta=0{,}10$ y $\alpha=0{,}05$;
- $\eta$ por conjunto **[DECISIÓN]**: se proponen 0,10 m para KITTI, 0,03 m para TUM y 0,05 m para EuRoC, en ATE común sobre el tramo de evaluación.

**Procedimiento.** Para cada escena de desarrollo se calcula la frontera de decisión en $\varepsilon$ y el daño geométrico. Después se aplica `prism.calibration.calibrate_margin`: prueba binomial exacta en secuencia fija, sin corrección de multiplicidad (teoría, §10). El resultado es $\hat\varepsilon$.

**Si no se certifica ningún margen**, el estudio de test se ejecuta con el margen más estricto de la rejilla. Las variables de coste se informan como confirmatorias y la seguridad como descriptiva.

## 7. Orden de sellado

1. Commit de este protocolo y registro externo.
2. Ejecuciones de desarrollo (búsqueda, panel y evaluación) y descarga de sus referencias.
3. Calibración de $\hat\varepsilon$ y $\hat q$, y congelación de la regla y del crédito. Commit sellado.
4. Ejecuciones de test, búsqueda y auditoría. Decisiones selladas en un commit con hash.
5. Descarga de las referencias de test, comprobada contra el hash del commit del paso 4 (como `reference-receipt.json` en el piloto).
6. Análisis de este protocolo y publicación de todos los resultados, también los negativos.

## 8. Análisis

- **P1:** proporción y cota de Clopper–Pearson unilateral al 95 %.
- **P2:** diferencia pareada por escena, con intervalo bootstrap por unidad.
- **Multiplicidad:** P1 y P2 se prueban en jerarquía, primero P1.
- **Secundarias:** descriptivas, con su intervalo.
- **Dependencia dentro de una secuencia:** se informa por unidad y nunca se tratan los tramos como independientes.

Las desviaciones se registran en un apéndice con fecha y motivo.

## 9. Qué no prueba este estudio

- Generalización a otros backends sin el segundo backend.
- Escenas dinámicas o de larga duración más allá de los tramos medidos.
- Que el proxy de estabilidad proteja la geometría fuera de las condiciones calibradas.
