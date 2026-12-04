# Cuánto fija la semilla en ORB-SLAM3

En KITTI 00 la semilla fotométrica fija buena parte de la pérdida de estabilidad. Una vez separada la variación que aportan las trayectorias nominales compartidas, explica entre el 50 % y el 92 % de la variación restante, según la configuración. El ICC de una vía publicado al principio (88 %, 33 % y 44 %) la infravaloraba en las configuraciones 2 y 4. En ninguna combinación de configuración y semilla coincidieron exactamente las diez trayectorias. La fase 2 aporta evidencia para conservar el emparejamiento físico como comparación y medir la sensibilidad a un emparejamiento parcial. Por sí sola no identifica el acoplamiento entre brazos. [Resultados numéricos](../results/fase2/determinism.json)

| Configuración (características ORB, FAST inicial) | Grupos con diez trayectorias idénticas | ICC(1) de una vía | Parte de la varianza: semilla / nominal compartida / residuo | ICC de la semilla sin el efecto de la nominal | ICC frente a las diez nominales | RMSE nominal mediana (m) | RMSE nominal máxima (m) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 · (900, 28) | 0 de 5 | 0,8827 | 0,88 / 0,04 / 0,08 | 0,9183 | 0,9426 | 0,003737 | 0,007384 |
| 2 · (1500, 12) | 0 de 5 | 0,3332 | 0,36 / 0,44 / 0,20 | 0,6501 | 0,6643 | 0,003613 | 0,012343 |
| 4 · (2100, 12) | 0 de 5 | 0,4408 | 0,45 / 0,10 / 0,45 | 0,4970 | 0,7633 | 0,003656 | 0,020538 |

**Qué se midió.** Cada ejecución abrió un proceso nuevo del backend. Se procesó el mismo tramo fuente, las parejas estéreo 0–23, con dos procesos en paralelo. Se completó el cruce de tres configuraciones, la nominal y cuatro semillas fotométricas (5000, 5010, 5020, 5030), con diez repeticiones por celda. Las 150 ejecuciones entregaron 24 poses cada una y los 3.600 estados de seguimiento fueron 2. La prueba de identidad compara toda la serie de matrices de pose. Cada RMSE nominal alinea rígidamente dos series de posiciones y usa los fotogramas comunes. Hay 45 pares por configuración que comparten trayectorias entre sí. Las medianas de unos 3,6–3,7 mm miden repetibilidad respecto a otra ejecución. El error absoluto frente a referencia requiere un experimento distinto. [Registros originales del backend](../results/fase2/replays-00.tar.gz) · [Cálculo](../experiments/determinism.py)

**Qué explica el ICC.** Cada una de las cuatro semillas define un grupo de diez pérdidas enteras del proxy. La perturbación de repetición $r$ se compara con la nominal $r$ de su configuración. Con $k=10$, el estimador es $(MS_{entre}-MS_{dentro})/(MS_{entre}+(k-1)MS_{dentro})$. Un valor próximo a 1 indicaría que dos ejecuciones con la misma semilla producen pérdidas muy parecidas frente a la variación entre semillas. Un valor próximo a 0 indicaría escaso poder de la etiqueta para emparejar por estabilidad. **Corrección del diseño.** Las cuatro pérdidas del mismo índice $r$ comparten la trayectoria nominal $r$. El ICC de una vía cuenta la variación de esa nominal como ruido dentro de cada semilla, y así subestima lo que fija la semilla.

Hay dos lecturas que la separan:
- **ANOVA de dos vías** (semilla × repetición, una observación por celda): reparte la varianza en semilla, nominal compartida y residuo. Su ICC excluye el efecto de la nominal.
- **Comparación con todas las nominales**: cada perturbada se compara con las diez nominales y se promedia.

En la configuración 2, la nominal compartida aporta el 44 % de la varianza. Una vez separada, la semilla explica el 65 % de lo que queda, frente al 33 % del ICC de una vía. Con las dos lecturas, la capacidad de la semilla para emparejar es alta en la configuración 1 (0,92–0,94) y moderada o alta en la 2 (0,65–0,66) y en la 4 (0,50–0,76). Los valores describen estas cuatro semillas en esta escena. [Pérdidas por semilla y repetición](../results/fase2/determinism.json) · [Cálculo](../experiments/determinism.py)

**Dictamen para la fase 3.** Mantener el emparejamiento por semilla como línea base, medir cómo cambia la decisión al variar $\gamma$ y conservar el acoplamiento libre como extremo de sensibilidad. La corrección refuerza este dictamen y pesa sobre la tesis del artículo: en ORB-SLAM3 sobre KITTI la semilla fija buena parte de la estabilidad. El valor de certificar con acoplamiento libre tendrá que justificarse como prueba de estrés o en backends y escenas donde la semilla fije menos, no como el caso típico. El ICC mide repetibilidad dentro de una configuración. Para estimar cuánta asociación conserva la semilla entre configuraciones harían falta observaciones conjuntas en escenas independientes. El ICC tampoco fija un $\gamma$, y una mediana de unos milímetros entre nominales no garantiza el margen de ATE en destinos nuevos. [Familia de acoplamientos](teoria.md) · [Resultados geométricos del piloto](resultados.md)

## Reproducción

Para recalcular exactamente la tabla a partir de las salidas archivadas, se puede ejecutar esta secuencia desde la raíz con las dependencias de `requirements.txt` instaladas.

```sh
mkdir -p work/recovered-00
tar -xzf results/fase2/replays-00.tar.gz -C work/recovered-00
python -m experiments.determinism summarize work/recovered-00 --out work/recovered.json
cmp work/recovered.json results/fase2/determinism.json
```

Para repetir la medición física, usar una carpeta de salida nueva por estudio. El ejecutor reanuda trabajos ya presentes. La comprobación de imágenes del piloto valida el manifiesto común y el experimento sólo procesa 00. Se respetan los hashes de entrada del piloto.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENCV_FOR_THREADS_NUM=1
python -m pilot.prepare images work/inputs/kitti
python -m pilot.prepare vocabulary work/inputs/ORBvoc.txt
python -m experiments.determinism run --data work/inputs/kitti --vocab work/inputs/ORBvoc.txt \
    --out work/determinism-new --repeats 10 --workers 2
python -m experiments.determinism summarize work/determinism-new --out work/new-summary.json
```

La imagen instala Python 3.12, GL/EGL y las dependencias fijadas del proyecto. Durante la compilación comprueba los cuatro CSV del piloto con SHA-256 antes y después de regenerarlos. El comando de ejecución por defecto lanza la batería de pruebas. Para entornos con un proxy TLS institucional, BuildKit admite `--secret id=ca,src=/ruta/al/paquete-de-CA.pem` con las autoridades públicas e institucionales de confianza. [Dockerfile](../Dockerfile)

```sh
docker build -t prism-fase2:test .
docker run --rm prism-fase2:test python -m unittest discover -s tests -v
```

## Verificación independiente de la fase 1

La implementación independiente deriva cuatro cantidades de las definiciones. Para el daño libre recorre las filas ordenadas y empareja cada una con la menor columna pendiente si la supera estrictamente. Si no la supera, esa fila tampoco vence a una columna mayor. Si la supera, un emparejamiento máximo puede usar esa pareja intercambiando las dos asignaciones sin perder cardinalidad. Para los costes enumera todos los subconjuntos de consultas y evalúa los dos extremos del rectángulo. Bajo $\Pi_\gamma$ compara el presupuesto con el daño diagonal más el daño libre residual mediante aritmética racional exacta. La implementación se escribió antes de consultar la interfaz de comparación. [Oráculo independiente](../tests/independent/finite_panel.py)

Se contrastaron las cuatro cantidades en 2.500 paneles de tamaños 1 a 5, incluidos empates en el umbral estricto, intervalos puntuales y precios cero. También se comprobó el daño libre por todas las permutaciones de cada panel. No hubo discrepancias. La prueba informa de la instancia y su semilla de generación permite repetirla. [Prueba comparativa](../tests/independent/test_nversion.py) · [Salida](../results/fase1/n-version.txt)

```sh
python -m unittest discover -s tests -p test_nversion.py -v
```
