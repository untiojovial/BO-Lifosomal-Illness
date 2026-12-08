# Protocolo v3 · Fase 5: prueba prospectiva de la pérdida geométrica y la salvaguarda

**Estado: cerrado** (8 de diciembre de 2026). Se sella con el commit que lo introduce y con su huella SHA-256, recogida en [docs/osf/sello-v3.txt](osf/sello-v3.txt). El texto sellado no se modifica. Las desviaciones van al apéndice de desviaciones del protocolo v3 en [decisiones.md](decisiones.md), con fecha y motivo. El diseño se fijó antes en la decisión D10 (commit `117a68c`).

Los protocolos anteriores ([protocolo.md](protocolo.md) y [protocolo-v2.md](protocolo-v2.md)) siguen congelados, igual que sus resultados.

**Calendario de registro:**
1. **Sellado interno** (commit y huella) antes de abrir ninguna referencia de las unidades nuevas.
2. **Registro externo** en OSF de este documento junto con el commit de cierre del desarrollo, **antes de cualquier paso de test**. Lo hace el autor con su cuenta. El enlace se guarda en `docs/osf/registro-v3.txt`, y `experiments/phase5.py` no ejecuta ningún paso de test sin ese fichero en un commit y sin que este documento coincida con su sello.

**Antes del sellado** solo se ha hecho esto, siempre sin referencia:
- se han descargado y extraído imágenes y calibración; la preparación del paso 3 de la sección 8 está en curso;
- se ha ejecutado una réplica nominal en V1_02_medium, unidad de desarrollo, que siguió los 300 fotogramas de la ventana de auditoría;
- se ha medido la contención con 2 y 4 réplicas simultáneas: 13,4 s por réplica en serie, y 9,0 y 7,1 s de media, respectivamente.

La implementación forma parte de este protocolo, con sus constantes:
- `experiments/phase5.py`: unidades, referencias, decisiones, desenlace, latencia y regla de η;
- `experiments/phase5_analysis.py`: análisis;
- `prism/policy.py`: regla de cortes, también por lotes.

Los fotogramas y las réplicas reutilizan `experiments/phase3.py` (protocolo v2), con el cargador estéreo de EuRoC añadido.

## 1. Pregunta, hipótesis y variables

**Pregunta.** La auditoría exacta del protocolo v2 usa una pérdida contra la referencia (D8) y una salvaguarda contra la saturación aplicada en línea (D9). En unidades nuevas, ¿autoriza transferencias dañinas con una frecuencia baja, sin dejar de autorizar las inocuas? ¿Ahorra coste frente al panel completo y frente a un orden aleatorio?

**Población.** Los 30 pares ordenados (candidata, incumbente) de las seis configuraciones del grupo, en cada unidad de test. La unidad de análisis es el par. Las incertidumbres se calculan por conglomerados, uno por secuencia. EuRoC y TUM se analizan juntos.

**Hipótesis principales.** Cada una se contrasta de forma unilateral al nivel $\alpha=0{,}05/3$ (Bonferroni):

- **P1 · seguridad.** Sea $\pi=P(\text{dañino en la ventana de auditoría}\mid\text{autorizado})$. Se exigen dos condiciones:
  - la cota superior bootstrap de $\pi$, al nivel $1-\alpha$, es menor que 0,10;
  - se autoriza al menos el 50 % de los pares inocuos de esa ventana.

  La segunda condición impide cumplir la primera sin autorizar casi nada. Referencia exploratoria del protocolo v2 (D8, con ORB-SLAM3): 0 dañinas de 11 autorizaciones y 11 de 14 inocuas autorizadas.
- **P2 · orden.** Sea, por par, $\Delta=\text{ahorro}_{\texttt{cuts}}-\overline{\text{ahorro}}_{\text{aleatorio}}$, donde el segundo término es la media sobre 512 órdenes aleatorios. Se rechaza $H_0:\mathbb E[\Delta]\le0$ si la cota inferior al nivel $1-\alpha$ es mayor que 0. Referencia (D9): 7,0 puntos [3,4; 9,5].
- **P3 · ahorro.** Se rechaza $H_0:\mathbb E[\text{ahorro con salvaguarda}]\le0{,}10$ si la cota inferior al nivel $1-\alpha$ es mayor que 0,10. Referencia (D8): 15,8 %. El umbral es el del protocolo v2.

**Secundarias, todas descriptivas:**
- P1 en la ventana posterior $[600,900)$;
- decisiones y daño del proxy de estabilidad del protocolo v2, calculado sobre las mismas réplicas;
- latencia de tres calendarios con 4 trabajadores: panel completo, cortes secuenciales y cortes por lotes;
- acuerdo entre la decisión original y las tres decisiones con réplicas nuevas del par de latencia;
- coste de la salvaguarda: disparos, átomos comprados y autorizaciones retiradas, dañinas o inocuas;
- causas de la saturación;
- rondas de compra de los cortes secuenciales y por lotes;
- correlación de Spearman entre la diferencia media del panel y ΔATE;
- todo lo anterior, por conjunto de datos.

## 2. Datos y unidades

La **unidad es la secuencia**. Ninguna imagen ni referencia se sube al repositorio. Las huellas SHA-256 de todos los ficheros preparados van a `results/fase5/data-manifest.json.gz`.

| Conjunto | Licencia | Desarrollo | Test |
|---|---|---|---|
| EuRoC MAV, estéreo (cam0 y cam1) | «In Copyright – Non-Commercial Use Permitted», doi:10.3929/ethz-b-000690084 | Una secuencia por lugar, con `Random(f"20261209-{prefijo}")`: MH_05_difficult, V1_02_medium, V2_01_easy | MH_01_easy, MH_02_easy, MH_03_medium, MH_04_difficult, V1_01_easy, V1_03_difficult, V2_02_medium, V2_03_difficult |
| TUM RGB-D, estáticas con referencia pública no usadas en el protocolo v2 | CC BY 4.0 | freiburg1_floor (unidad de desarrollo del protocolo v2), solo para comprobar el camino TUM | fr1 360, desk2, rpy, xyz; fr2 pioneer_360; fr3 structure_notexture_far; fr2 coke, dishes, flowerbouquet, flowerbouquet_brownbackground, metallic_sphere, metallic_sphere2 |

**Por qué estas unidades:**
- Las seis primeras de TUM son las estáticas que el protocolo v2 excluyó por tener menos de 900 fotogramas. Aquí basta con 600, la ventana de auditoría completa.
- Las seis de freiburg2 son las de reconstrucción de objetos: estáticas, con referencia y nunca usadas.
- Se mantienen excluidas, por los motivos del protocolo v2:
  - las dinámicas;
  - 360_kidnap;
  - nostructure_notexture;
  - fr1_desk y fr3 nostructure_texture_far, que tienen menos de 600 fotogramas.

**Fotogramas:**
- **EuRoC.** Son fotogramas estéreo las imágenes de cam0, en el orden de `data.csv`, que tienen una imagen de cam1 con el mismo sello temporal. De los $n$ de una secuencia, la carpeta contiene $[\lfloor n/2\rfloor-450,\ \lfloor n/2\rfloor+450)$. El centro queda lejos del despegue y del aterrizaje, y se elige sin mirar la referencia.
- **TUM.** Los 900 primeros pares RGB-profundidad asociados, como en el protocolo v2.

**Ventanas.** Se cuentan desde el inicio de la carpeta:
- **auditoría:** $[300,600)$;
- **posterior:** $[600,900)$, solo donde la carpeta tiene 900 fotogramas.

**Exclusiones.**
- Una unidad de test se excluye si tiene menos de 600 fotogramas.
- También se excluye si su referencia cubre menos del 90 % de los fotogramas de la ventana de auditoría. Un fotograma está cubierto si hay una pose de referencia a menos de 5 ms en EuRoC o de 20 ms en TUM. La cobertura se mide después del registro y antes de ninguna decisión, y queda en el recibo de referencias.
- La ventana posterior solo cuenta con la misma cobertura mínima.
- Toda exclusión se informa.

**Tamaño.** Hasta 20 unidades de test, es decir, 600 pares. No se añaden unidades después de ver resultados.

## 3. Backend, configuraciones y réplicas

**Backend:** ORB-SLAM3 mediante pyorbslam3 0.1.3, en CPU, con el vocabulario del piloto (SHA-256 `f8dd027f…`). Cada réplica arranca un proceso y un mapa nuevos.
- **EuRoC:** estéreo. Las imágenes se rectifican con la calibración publicada (`sensor.yaml` de cam0 y cam1):
  - `cv2.stereoRectify` con disparidad cero y $\alpha=0$, y mapas con interpolación lineal (OpenCV 5.1.0);
  - ajustes: los de la cámara rectificada, ThDepth 60 y 20 fps.
- **TUM:** RGB-D, como en el protocolo v2.

**Configuraciones:** las seis del piloto (900/1500/2100 características × FAST inicial 12/28, mínimo 7).

**Perturbaciones:** las del piloto, sobre la imagen en gris ya rectificada; la profundidad no se perturba.

**Réplicas por unidad y configuración, en la ventana de auditoría:**
- una nominal (semilla −1), que solo usa el proxy secundario;
- 24 perturbadas con las semillas $5000+10r+k$, $r<8$, $k<3$.

Una réplica que falla se repite como máximo 2 veces. Si sigue fallando, su pérdida es 1000.

## 4. Pérdida, panel y decisión

**Pérdida de un átomo** (D8), en milésimas:
$$\ell=1000\,\bigl[0{,}7\min(1,\mathrm{ATE}/D)+0{,}3\,(1-q)\bigr],\qquad D=0{,}7\,\eta/0{,}03.$$
- $q$ es la fracción de fotogramas con pose.
- ATE es el RMSE de posición tras alinear las poses estimadas con la referencia mediante una transformación rígida sin escala, sobre los fotogramas con pose y con referencia.
- En EuRoC, la referencia es el centro óptico de cam0, $T_{WS}\,T_{BS}^{-1}\,T_{BC_0}$.
- Si hay menos de 6 fotogramas con pose y referencia, $\ell=1000$.
- Con $D$ así, el margen de un átomo (0,03) equivale a $\eta$ de ATE por debajo del tope.

**Panel de un par ordenado:** el del protocolo v2.
- 8 filas por brazo y 3 átomos por fila.
- $h=2$ y $\varepsilon=90$ milésimas por fila.
- Las semillas se comparten entre brazos.
- Los dos primeros átomos de cada fila son obligatorios; el tercero tiene el intervalo $[0,1000]$ hasta comprarlo.

**Certificación:** $\max_\sigma\#\{r: X_r-Y_{\sigma(r)}>\varepsilon\}\le h$ sobre los emparejamientos desconocidos $\sigma$ (`prism.max_harm`).

**Regla de cortes:** la del protocolo v2. Los precios de las filas son la media del tiempo de CPU de los átomos obligatorios de su configuración en la unidad.

**Salvaguarda en línea.** Se aplica tras una certificación. Un átomo está en el tope si no tiene ATE o si ATE $\ge D$. Con $s$ átomos en el tope vistos y $u$ pendientes en un brazo:
- dispara si $s\ge12$ (la mitad de los 24 átomos del brazo);
- no puede disparar si $s+u<12$;
- en otro caso compra átomos pendientes de ese brazo, del más barato al más caro, hasta decidir.

**Autorizado** = certificado y sin disparo de la salvaguarda. La decisión coincide con la del panel completo (pruebas en `tests/test_phase5.py` y `tests/test_prism.py`).

## 5. Tolerancia η

- **TUM:** 0,010 m, el valor final del protocolo v2.
- **EuRoC:** se calibra en desarrollo, con las tres unidades de desarrollo y las ejecuciones del desenlace. Se empieza en 0,010 m y se dobla, como mucho tres veces (máximo 0,080 m), mientras se cumpla (a) o (b):
  - (a) el percentil 90 de $|\mathrm{ATE}_r-\mathrm{ATE}_{r'}|$, entre pares de ejecuciones nominales independientes de la misma configuración en la ventana de auditoría, supera $\eta/2$;
  - (b) más del 20 % de los átomos perturbados con ATE alcanzan $D$.
- El valor resultante se fija en `experiments/phase5.py` (`ETA`) y en el commit de cierre del desarrollo, antes del registro.
- Las decisiones de desarrollo de EuRoC anteriores a la calibración son provisionales (`results/fase5/dev/provisional`). Después se recalculan con el η fijado a partir de las mismas réplicas.

## 6. Desenlace

Para cada configuración se lanzan 5 ejecuciones nominales independientes (semillas −2 a −6) en cada ventana válida.
- En test, todas se lanzan después del commit de las decisiones de **todas** las unidades.
- En desarrollo, después del commit de las decisiones de la unidad.

El ATE de una configuración es la media de sus ejecuciones con ATE, si al menos 3 lo tienen; su cobertura es la media de $q$.

Un par ordenado es **dañino** en una ventana si ocurre cualquiera de estas cosas:
- la cobertura de la candidata cae más de 5 puntos respecto a la incumbente;
- el ATE de la candidata supera el de la incumbente en más de η;
- la candidata no tiene ATE y la incumbente sí.

Es **inocuo** si no es dañino y ambas tienen ATE, o si solo la incumbente carece de ATE y la cobertura no cae. Si ninguna de las dos tiene ATE y la cobertura no cae, es **indeterminado**: se excluye de P1 y se informa.

## 7. Coste, ahorro y latencia

**Coste.**
- **Precio de un átomo:** el tiempo de CPU (usuario más sistema) de su proceso de réplica. No depende de cuántas réplicas comparten la máquina, así que las unidades pueden ejecutarse en paralelo.
- **Réplicas fallidas:** cuestan los segundos de reloj de sus intentos.
- **Segundos de reloj:** se guardan también y se informan.

**Ahorro de un par.** Es la fracción del coste del panel completo (48 átomos) que corresponde a terceros átomos no comprados. La versión con salvaguarda descuenta además los átomos que esta compra. La nominal no entra, porque la pérdida no la usa.

**Comparador de P2:** la regla `order` con 512 órdenes aleatorios de las 16 filas (semillas $20261209+j$). Cada orden decide lo mismo; se promedia su ahorro.

**Latencia (secundaria).**
- En cada unidad, un par ordenado y el orden de los tres calendarios salen de `sha256("20261209-{conjunto}-{unidad}")`.
- Ese par se audita otra vez con cada calendario, sobre réplicas nuevas (mismas semillas, ejecución nueva) y 4 trabajadores concurrentes:
  - **panel completo:** los 48 átomos;
  - **cortes secuenciales:** los 32 obligatorios en paralelo y después una compra por ronda;
  - **cortes por lotes:** hasta 4 vértices del certificado optimista por ronda. La regla es exacta, porque el criterio de parada no cambia.
- La salvaguarda se incluye.
- Se mide el tiempo transcurrido de cada calendario con la máquina dedicada a ello (4 CPU, Intel Xeon a 2,30 GHz).

## 8. Orden de sellado

1. D10 (hecho, commit `117a68c`).
2. Commit de este documento y de su huella en `docs/osf/sello-v3.txt`.
3. Preparación de imágenes de todas las unidades y plan de unidades (`results/fase5/units.json`), en un commit.
4. Desarrollo:
   1. referencias de desarrollo, con su recibo;
   2. decisiones y su commit;
   3. desenlace;
   4. calibración de η de EuRoC;
   5. decisiones y desenlace recalculados con η fijado;
   6. latencia;
   7. análisis de desarrollo;
   8. commit de cierre con η fijado en el código.
5. **Registro en OSF por el autor** de este documento y del commit de cierre; commit de `docs/osf/registro-v3.txt`. Sin este paso no se ejecuta el test.
6. Test:
   1. referencias de test, con recibo de SHA-256 y cobertura;
   2. decisiones de todas las unidades y su commit;
   3. desenlace;
   4. latencia;
   5. commit.
7. Análisis de este protocolo y publicación de todos los resultados, también los negativos.

**Desviación declarada de la regla 1 de AGENTS.md.** La pérdida necesita la referencia, así que esta se abre antes de decidir (paso 6.1). Las réplicas que deciden no pueden adaptarse al desenlace, porque este sale de ejecuciones independientes posteriores al commit de todas las decisiones (paso 6.3). Antes del registro no hay ninguna referencia de test en disco:
- en EuRoC, el archivo que contiene imágenes y referencia se borra tras extraer las imágenes, y se vuelve a descargar en el paso 6.1;
- en TUM, `groundtruth.txt` nunca se extrae con las imágenes.

## 9. Análisis

**Implementación:** `python -m experiments.phase5_analysis --phase test`.
- Se niega a analizar si faltan decisiones, desenlaces o latencias de alguna unidad elegible, o si hay ficheros de más.
- Con `--partial` marca la salida como provisional.

**Intervalos:** bootstrap de percentiles por conglomerados (la secuencia), con 10 000 remuestreos y semilla 20261209.
- La proporción de P1 es un cociente de sumas sobre conglomerados. Los remuestreos sin ninguna autorización se descartan y se cuentan.
- P2 y P3 son medias sobre todos los pares.

**Sensibilidades descriptivas de P1:**
- η×0,5 y η×1,5;
- por conjunto de datos;
- en la ventana posterior;
- una vista conservadora por unidad: número de unidades con al menos una autorización dañina, con su cota de Clopper–Pearson al 95 %.

Con 20 conglomerados, el bootstrap de percentiles puede quedarse corto; por eso se informa también la vista por unidad.

**Dependencia.** Los 30 pares de una unidad comparten réplicas. Ningún par cuenta como independiente en los intervalos.

## 10. Qué no puede probar este estudio

- Una garantía para un lugar concreto. P1 es una tasa sobre esta población de secuencias y pares, no un certificado por lugar.
- Generalización a otros backends: solo se usa ORB-SLAM3.
- Que la decisión se traslade a otra ventana del mismo recorrido. Eso solo se describe (ventana posterior).
- Escenas dinámicas, cambios de iluminación entre días o recorridos sin referencia: la pérdida necesita una referencia en la ventana auditada.
