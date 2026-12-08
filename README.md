# PRISM-BO en secuencias KITTI

Piloto de optimización bayesiana y verificación de transferencia con ORB-SLAM3 estéreo. La secuencia 00 aporta el archivo histórico. En los recorridos 01 y 08 se comparan la recomendación local y la que usa ese archivo, se auditan con perturbaciones de imagen y se evalúan en otro tramo mediante las poses de referencia de KITTI. El informe de investigación contiene las demostraciones y el protocolo fija de antemano las comparaciones y los márgenes. [Informe matemático](docs/PRISM-BO.pdf) · [Protocolo congelado](docs/protocolo.md) · [Resultados](docs/resultados.md) · [Antecedentes](docs/antecedentes.md)

## Reproducir

Linux x86-64 con glibc ≥2.28, CPython 3.12, Git y las bibliotecas GL/X11 que requiere la rueda binaria de pyorbslam3, incluso sin visor. El código de búsqueda usa la versión fijada de AxisForgeBO. El resto de la prueba matemática y el recálculo de los certificados sólo requieren NumPy y SciPy.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m pilot.report results
.venv/bin/python -m pilot.run --work work/inputs --out work/repeat
```

El último comando descarga imágenes y calibraciones verificadas por SHA-256, el vocabulario y, después de cerrar las decisiones, las referencias en una carpeta separada. Ejecuta dos recorridos en paralelo. El optimizador y el proceso ORB reciben únicamente la ruta de imágenes/calibraciones. Cada replay arranca un proceso y un mapa nuevos. Las semillas fotométricas quedan fijadas, pero la planificación de los hilos de ORB-SLAM3 puede cambiar las trayectorias entre ejecuciones. Para reproducir exactamente el cálculo de las decisiones registradas, usar `pilot.report results`. Los JSON de `results/replays/` conservan las poses estimadas, estados y tiempos por fotograma necesarios para ello.

El índice de resultados incluye las decisiones antes de abrir referencias, la verificación exhaustiva de los replays pendientes, los costes imputados a cada política y las métricas de geometría. Las rutas nativas por secuencia proceden del espejo de KITTI y se normalizan localmente. Los datos originales y el vocabulario se obtienen de sus distribuidores. [KITTI odometry](https://www.cvlibs.net/datasets/kitti/eval_odometry.php) · [Espejo fijado](https://github.com/olile11/KITTI-datasets-Visual-Odometry/tree/2098dbcd1725725e6a0d5391dd699c81b8df511c/gray-sequences) · [ORB-SLAM3](https://github.com/UZ-SLAMLab/ORB_SLAM3) · [Binding](https://pypi.org/project/pyorbslam3/0.1.3/) · [AxisForge3D](https://github.com/untiojovial/AXISFORGE3D/tree/80013bcb260dbbb6e6b620f115a441e8cc020015)

La comprobación numérica independiente de la geometría registrada puede repetirse descargando las dos referencias fijadas y recalculando las métricas a partir de las poses guardadas.

```sh
.venv/bin/python -m pilot.prepare references work/reference --out results
.venv/bin/python -m pilot.check_geometry results work/reference
```

## Fases 0 y 1 hacia el artículo

El código de `pilot/` queda congelado tal como se prerregistró. El núcleo matemático nuevo vive en `prism/`, usa solo la biblioteca estándar y no depende de ORB-SLAM3. Contiene:

- el peor daño bajo emparejamiento físico, libre y parcial (familia Π_γ);
- el certificado de coste mínimo con precios arbitrarios, en versión directa y en barrido O(n log n);
- la cota prospectiva, la composición por estratos y la política de auditoría.

Sus pruebas lo comparan con enumeración exhaustiva y comprueban que reproduce exactamente las decisiones selladas del piloto. [Prioridad bibliográfica](docs/fase0-prioridad.md) · [Teoría con demostraciones](docs/teoria.md)

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m experiments.competitive --out results/fase1/competitive.json
.venv/bin/python -m experiments.competitive --large --seed 7 --restarts 40 --steps 600 --out results/fase1/competitive-large.json
.venv/bin/python -m experiments.competitive --staircase 400000 --seed 3 --out results/fase1/competitive-staircase.json
.venv/bin/python -m experiments.competitive --refute --out results/fase1/competitive-refute.json
.venv/bin/python -m experiments.pilot_sensitivity results --out results/fase1/pilot-sensitivity.json
```

Los tres primeros experimentos buscan el peor cociente entre lo que gasta cada regla de auditoría y el certificado óptimo. El cuarto hace lo mismo en paneles que no se pueden certificar, frente a la refutación más barata. El último recalcula, a posteriori y sin tocar ninguna decisión sellada, las fronteras de decisión del piloto en el margen ε, el emparejamiento de ruptura γ\* y las compras necesarias según la anchura de los intervalos.

## Fase 2 · Repetibilidad en KITTI 00

Se ejecutaron los 150 replays de la secuencia fuente. El informe recoge la variación entre repeticiones, el efecto de la semilla por configuración y los comandos para reproducir la tabla y las pruebas en Docker. [Resultados y reproducción](docs/resultados-fase2.md) · [Resumen numérico](results/fase2/determinism.json)

## Fases 3 y 4 · Estudio prerregistrado

**Estado (6 de diciembre de 2026):**
- **Protocolo v2 sellado.** El commit `e467e46` y la huella de [docs/osf/sello.txt](docs/osf/sello.txt) lo fijan; las desviaciones se anotan en [decisiones.md](docs/decisiones.md). [Protocolo v2](docs/protocolo-v2.md)
- **Comprobación de lugar y sorteo de unidades,** sellados en `d18185b` ([unidades](results/fase3/units.json)).
- **Desarrollo cerrado.** Hay 15 unidades con ORB-SLAM3 y 10 con Open3D, el backend exploratorio, en TUM. Las decisiones se sellaron en `841d379` y `ecd56eb`, y las referencias se descargaron después. η queda fijada para el test: 0,20 m en KITTI y 0,010 m en TUM. [Informe de desarrollo](docs/resultados-fase3.md)
- **Registro en OSF:** [osf.io/49v8u](https://osf.io/49v8u), enviado por el autor el 6 de diciembre de 2026 ([registro](docs/osf/registro.txt), [materiales](docs/osf/)).
- **Test (fase 4), hecho.** P2 rechaza H0. Con ORB-SLAM3 en 22 unidades, la regla de cortes ahorra de media un 12,3 % del coste del panel completo, con una cota inferior BCa unilateral al 95 % del 10,25 %, por encima del umbral del 10 %. El margen es pequeño y varias variantes de sensibilidad no lo superan. P1 (descriptivo): de las 16 comparaciones con referencia se autorizaron 7, y una de ellas resultó dañina en la ventana de evaluación (daño condicionado a autorizar: 1 de 7, cota superior unilateral al 95 % del 52,1 %). [Informe de test](docs/resultados-fase4.md) · [Análisis](results/fase4/analysis.json)

**Antes:** la parte local de la fase 3 eligió la regla de auditoría por su coste medio en paneles con pérdidas reales ([resultados](docs/resultados-fase3-local.md)). El antecedente más cercano es Sui y Tang (2026) ([prioridad](docs/fase0-prioridad.md)). El artículo está en [paper/](paper/) y compila con `latexmk -pdf main.tex`.

**Entorno.** Además de `requirements.txt` hace falta `requirements-phase3.txt`, que añade OpenCV y Open3D. El vocabulario ORB se obtiene con `python -m pilot.prepare vocabulary <ruta>`.

**Comandos, en el orden del protocolo** (`DATA` es la carpeta de imágenes y `VOCAB` el vocabulario; las referencias van a otra carpeta, `REFS`):

```sh
# Datos: imágenes KITTI [0, 900) por secuencia y candidatas TUM (sin referencias)
python -m experiments.datasets kitti 07 --start 0 --stop 900 --out $DATA/kitti
python -m experiments.phase3_study prepare-tum --data $DATA
# Paso 2: comprobación de lugar y sorteo
python -m experiments.phase3_study place-check --data $DATA
python -m experiments.phase3_study lottery --data $DATA
# Paso 3.1: archivo, búsqueda y panel por unidad (añadir --backend open3d --out results/fase3/open3d en TUM)
python -m experiments.phase3_study archive --data $DATA --dataset kitti --unit 00 --vocab $VOCAB
python -m experiments.phase3_study unit --data $DATA --dataset kitti --unit 07 --vocab $VOCAB --phase dev
# Paso 3.2, con las decisiones ya en un commit: evaluación, referencias, geometría y análisis
python -m experiments.phase3_study evaluate --data $DATA --dataset kitti --unit 07 --vocab $VOCAB --phase dev
python -m experiments.phase3_study references --data $DATA --phase dev --refs $REFS
python -m experiments.phase3_study geometry --data $DATA --dataset kitti --unit 07 --vocab unused --phase dev --refs $REFS
python -m experiments.phase3_analysis results/fase3 --phase dev
# Cifras y tablas del artículo a partir de results/ (Open3D: results/fase3/open3d --tag Dense)
python -m experiments.phase3_report results/fase3 --prefix dev --tag Orb
# Paso 5, solo con docs/osf/registro.txt en un commit (el código se niega si falta): decisiones de test
python -m experiments.phase3_study unit --data $DATA --dataset kitti --unit 02 --vocab $VOCAB --phase test --out results/fase4
# Pasos 6 y 7, con las decisiones de test en un commit
python -m experiments.phase3_study evaluate --data $DATA --dataset kitti --unit 02 --vocab $VOCAB --phase test --out results/fase4
python -m experiments.phase3_study references --data $DATA --phase test --out results/fase4 --refs $REFS
python -m experiments.phase3_study geometry --data $DATA --dataset kitti --unit 02 --vocab unused --phase test --out results/fase4 --refs $REFS
python -m experiments.phase3_analysis results/fase4 --phase test --dev results/fase3
# Controles exploratorios de la comprobación de lugar
python -m experiments.place_controls --data $DATA
```

Las ejecuciones se guardan en `results/fase3/replays/`, con poses estimadas y tiempos y sin imágenes ni referencias. Las decisiones van en `results/fase3/decisions/` y no se sobrescriben. `evaluate` y `references` se niegan a ejecutarse si las decisiones no están en un commit.

## Fase 5 · Protocolo v3: prueba prospectiva de la pérdida geométrica

**Estado (8 de diciembre de 2026):** diseño fijado en D10 (`117a68c`) y protocolo sellado en `19f4b49` ([protocolo v3](docs/protocolo-v3.md), [sello](docs/osf/sello-v3.txt)). El desarrollo está cerrado ([resultados de desarrollo](docs/resultados-fase5-desarrollo.md)). Fijó η = 0,080 m en EuRoC, el máximo de la regla, porque una unidad ruidosa domina el ruido entre ejecuciones. También dejó a la vista tres resultados negativos: una autorización dañina en V1_02_medium, 15 autorizaciones dañinas en la ventana posterior de freiburg1_floor, y cortes secuenciales más lentos que el panel completo con 4 trabajadores. El test no empieza hasta que el autor registre el protocolo en OSF y el enlace esté en `docs/osf/registro-v3.txt`.

En unidades nuevas (8 secuencias estéreo de EuRoC MAV y 12 de TUM RGB-D), se auditan con ORB-SLAM3 los 30 pares ordenados de las seis configuraciones de cada unidad. La pérdida es la de D8 y se usa la salvaguarda en línea. El daño se mide con 5 ejecuciones nominales independientes por configuración, lanzadas después de sellar las decisiones.

```sh
python -m experiments.phase5 prepare --data $DATA                                  # imágenes, sin referencias
python -m experiments.phase5 panel --phase dev --dataset euroc --unit V1_02_medium --data $DATA --vocab $VOCAB   # réplicas del panel, sin referencia
python -m experiments.phase5 references --phase dev --data $DATA --refs $REFS/dev
python -m experiments.phase5 unit --phase dev --dataset euroc --unit V1_02_medium --data $DATA --refs $REFS/dev --vocab $VOCAB
# con la decisión en un commit (en test: las de todas las unidades)
python -m experiments.phase5 outcome --phase dev --dataset euroc --unit V1_02_medium --data $DATA --refs $REFS/dev --vocab $VOCAB
python -m experiments.phase5 calibrate                                               # η de EuRoC
python -m experiments.phase5 latency --phase dev --dataset euroc --unit V1_02_medium --data $DATA --refs $REFS/dev --vocab $VOCAB
python -m experiments.phase5_analysis --phase dev
```

Otros comandos de la fase 3 local:

```sh
.venv/bin/python -m experiments.rule_choice results --out results/fase3/rule-choice.json
.venv/bin/python -m experiments.bilateral --out results/fase1/bilateral-variants.json
```

## Licencia y cita

El código de este repositorio se distribuye bajo GPL-3.0-or-later ([LICENSE](LICENSE)), compatible con ORB-SLAM3 (GPLv3) y pyorbslam3 (GPL-3.0-or-later). Las imágenes y poses de referencia de KITTI no se redistribuyen aquí. Se descargan de su origen y están sujetas a CC BY-NC-SA 3.0, con uso académico exclusivamente. Los metadatos de cita están en [CITATION.cff](CITATION.cff).
