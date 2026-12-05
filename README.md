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

## Fases 3 a 5 · En marcha

Se han preparado tres cosas:
- **La parte de la fase 3 que no necesita ejecutar ORB-SLAM3:** qué regla de auditoría prerregistrar según su coste medio en paneles construidos con pérdidas reales, y cuántas escenas de desarrollo exige calibrar el margen. [Resultados](docs/resultados-fase3-local.md)
- **El protocolo v2 de las fases 3 y 4,** listo para prerregistrar cuando el autor cierre las decisiones marcadas. [Protocolo v2](docs/protocolo-v2.md)
- **El primer borrador del artículo,** sin compilar todavía. [Borrador](paper/)

El antecedente más cercano es Sui y Tang (2026). [Prioridad](docs/fase0-prioridad.md)

```sh
.venv/bin/python -m experiments.rule_choice results --out results/fase3/rule-choice.json
.venv/bin/python -m experiments.bilateral --out results/fase1/bilateral-variants.json
```

## Licencia y cita

El código de este repositorio se distribuye bajo GPL-3.0-or-later ([LICENSE](LICENSE)), compatible con ORB-SLAM3 (GPLv3) y pyorbslam3 (GPL-3.0-or-later). Las imágenes y poses de referencia de KITTI no se redistribuyen aquí. Se descargan de su origen y están sujetas a CC BY-NC-SA 3.0, con uso académico exclusivamente. Los metadatos de cita están en [CITATION.cff](CITATION.cff).
