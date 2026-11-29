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
