# Protocolo v2 · Fases 3 y 4

**Estado: cerrado** (6 de diciembre de 2026). Se sella con el commit que lo introduce, publicado en GitHub, y con su huella SHA-256, recogida en [docs/osf/sello.txt](osf/sello.txt). El texto sellado no se modifica: cualquier desviación se registra en el apéndice de desviaciones de [decisiones.md](decisiones.md), con fecha y motivo.

El protocolo del piloto ([protocolo.md](protocolo.md)) sigue congelado.

**Calendario de registro:**
1. **Sellado interno** (commit y huella) antes de obtener cualquier dato de desarrollo.
2. **Registro externo** en OSF de este mismo documento, junto con el commit de cierre del desarrollo, **antes de cualquier ejecución de test**. El registro lo hace el autor con su cuenta; los materiales están en [docs/osf/](osf/).

**Antes del sellado** solo se han ejecutado pruebas de humo del software, sin referencia:
- una ejecución nominal en KITTI 00, tramo [0,300);
- una nominal y una perturbada en TUM fr1_xyz, que no es elegible por tener 798 fotogramas.

También se han descargado imágenes, nunca referencias, de las secuencias KITTI del estudio.

Cada decisión lleva su justificación. Las cifras salen de los informes del comité interno ([decisiones.md](decisiones.md), D3) y de comandos del repositorio. La implementación está en `experiments/phase3.py`, que se ocupa de las ejecuciones, y en `experiments/phase3_study.py`, que fija unidades, búsqueda, panel y evaluación. Sus constantes forman parte de este protocolo.

## 1. Pregunta, hipótesis y variables

**Pregunta.** Al transferir configuraciones de ORB-SLAM3 entre recorridos, ¿cuánto coste ahorra la auditoría certificada frente al panel completo, y con qué frecuencia autoriza transferencias que dañan la geometría?

**P2 · confirmatoria.** Ahorro relativo de la regla `cuts` frente al panel completo. Por unidad de test se calcula:

$$D=\frac{\text{coste}_{\text{panel completo}}-\text{coste}_{\texttt{cuts}}}{\text{coste}_{\text{panel completo}}}.$$

Los costes son la suma de los segundos de pared medidos en frío de las ejecuciones que cada procedimiento usa (sección 6).

- **Hipótesis:** $H_0:\ \mathbb E[D]\le0{,}10$ frente a $H_1:\ \mathbb E[D]>0{,}10$.
- **Prueba:** se rechaza $H_0$ si la cota inferior unilateral BCa al 95 % de la media de $D$ supera 0,10. El bootstrap es por unidad, con 10.000 remuestras y la semilla 20261206.
- **Se informa también:** el intervalo BCa bilateral al 95 % y el tamaño del efecto $(\bar D-0{,}10)/s_D$.

*Por qué un umbral de 0,10.* Un ahorro menor no compensa la complejidad de auditar. El estadístico estimó $D\approx0{,}145$ con desviación típica 0,069 a partir de los datos existentes.

**P1 · descriptiva.** Tasa conjunta de "autoriza y daña la geometría" en las unidades de test con referencia, con su cota superior exacta de Clopper–Pearson al 95 %.

*Por qué es descriptiva.* Para que fuera confirmatoria haría falta calibrar el margen con al menos 19 lugares independientes de desarrollo ($\beta=0{,}15$, $\alpha=0{,}05$; `python -m prism.calibration`). Los conjuntos con referencia pública y licencia verificada no los proporcionan (sección 2).

**Secundarias, todas descriptivas:**
- tasa de autorización;
- tasa de daño condicionada a autorizar;
- tasa de transferencias buenas rechazadas;
- correlación de rangos de Spearman entre la diferencia del proxy y $\Delta$ATE;
- coste de `balance`, `rounds`, `cheapest` y del orden aleatorio, frente a $C^*$ o $R^*$;
- decisión bajo emparejamiento físico, independiente y libre, y $\gamma^*$;
- tiempo de pared.

## 2. Datos y unidades

La **unidad es la secuencia completa**. Los tramos de una secuencia nunca se reparten entre particiones. Ninguna imagen ni referencia se sube al repositorio.

| Conjunto | Licencia | Unidades | Asignación |
|---|---|---|---|
| KITTI odometry estéreo con referencia (00–10) | CC BY-NC-SA 3.0 | 00 es la fuente del archivo. Desarrollo: 01 y 08 (su referencia ya se abrió en el piloto) y 07 (comparte lugar con 00). Candidatas a test: 02, 05, 06, 09 y 10. Se excluyen 03 (801 fotogramas) y 04 (271) | Fija, salvo la comprobación de lugar |
| KITTI odometry sin referencia pública (11–21) | CC BY-NC-SA 3.0 | Las que tienen al menos 900 fotogramas: 11, 12, 13, 15, 16, 18, 19 y 21. Solo cuentan para P2 | 2 a desarrollo y el resto a test |
| TUM RGB-D, secuencias estáticas con referencia pública | CC BY 4.0 | Candidatas: fr1 360, desk, desk2, floor, plant, room, rpy, teddy, xyz; fr2 360_hemisphere, desk, large_no_loop, large_with_loop, pioneer_360, pioneer_slam, pioneer_slam2, pioneer_slam3, rpy, xyz; fr3 cabinet, large_cabinet, long_office_household, nostructure_texture_far, nostructure_texture_near_withloop, structure_notexture_far, structure_notexture_near, structure_texture_far, structure_texture_near, teddy | Elegibles las que tienen al menos 900 pares RGB-profundidad asociados. De las $m$ elegibles, $\lfloor m/2\rfloor$ van a desarrollo y el resto a test |
| EuRoC MAV | No verificada | — | **Excluido**: no se usan datos de licencia desconocida |

**Por qué estas exclusiones:**
- KITTI 03 y 04 no tienen 900 fotogramas, que es lo necesario para tres tramos disjuntos de 300.
- En TUM se excluyen:
  - las secuencias de validación, porque su referencia no es pública;
  - las dinámicas (sitting, walking, desk_with_person), porque rompen la hipótesis de escena estática;
  - las de reconstrucción de objetos y 360_kidnap;
  - nostructure_notexture, porque no tiene rasgos que seguir.
- La coincidencia de lugar entre 00 y 07 está documentada (Object Scan Context, [arXiv:2206.03062](https://arxiv.org/abs/2206.03062)).

**Asociación TUM.** Cada imagen RGB se empareja con la profundidad de sello temporal más cercano, a menos de 20 ms y usando cada profundidad una sola vez, como en `associate.py` del benchmark. Los fotogramas se numeran por su posición en esa asociación. Se conservan solo los 900 primeros pares.

**Comprobación de lugar** (antes del sorteo y solo con imágenes, sin referencia):
1. **Qué se compara:** cada secuencia KITTI elegible para test (02, 05, 06, 09, 10 y 11–21 elegibles) contra todas las demás secuencias KITTI del estudio.
2. **Fotogramas:** uno de cada 20 en $[0,900)$ de la imagen izquierda. En 00, uno de cada 20 en $[0,300)$.
3. **Emparejamiento:** 1000 rasgos ORB de OpenCV, test de razón 0,8 y matriz fundamental por RANSAC con 1 px y confianza 0,999.
4. **Criterio:** dos secuencias son el mismo lugar si algún par de fotogramas alcanza al menos 150 inliers.
   - Si una elegible coincide con 00, 01, 07 u 08, pasa a desarrollo.
   - Si dos elegibles coinciden entre sí, forman un solo grupo de análisis.

**Sorteo.**
- **Semilla:** los 16 primeros dígitos hexadecimales de la huella SHA-256 de este documento sellado, con `random.Random(int(semilla,16))`.
- **KITTI 11–21:** se eligen por muestreo las que faltan hasta tener 2 en desarrollo, descontadas las que la comprobación de lugar ya haya movido. Se muestrea sobre la lista ordenada.
- **TUM:** con el mismo generador se baraja la lista ordenada de elegibles.
- **Implementación:** `lottery` en `experiments/phase3_study.py`.

**Grupos de lugar para el análisis de sensibilidad:**
- en KITTI, la secuencia, o el grupo que resulte de la comprobación;
- en TUM: fr1, fr2 pioneer, fr2 resto y fr3.

**Tamaño.**
- **P2:** unas 5 + 6 = 11 unidades de KITTI más las de test de TUM. El objetivo es ≥ 20, que da una potencia de 0,87 según el estadístico. Si hay menos de 20, se informa la potencia alcanzada y no se añaden unidades después de ver resultados.
- **P1:** las unidades de test con referencia (KITTI 00–10 y TUM).

## 3. Backend, configuraciones y búsqueda

- **Backend principal:** ORB-SLAM3 mediante pyorbslam3 0.1.3, en CPU. El vocabulario es el del piloto (SHA-256 `f8dd027f…`). Cada ejecución arranca un proceso y un mapa nuevos. Las imágenes se convierten a gris con PIL (luma ITU-R 601) antes de entrar en ORB-SLAM3.
  - **KITTI:** estéreo, con la calibración del piloto.
  - **TUM:** RGB-D, con la calibración publicada para la cámara de color de cada grupo freiburg ([página oficial](https://cvg.cit.tum.de/data/datasets/rgbd-dataset/file_formats), consultada el 6 de diciembre de 2026). La profundidad se usa con factor 5000; los datos ya vienen corregidos de sesgo. La línea base virtual es de 0,0773 m y ThDepth vale 40.
- **Segundo backend (exploratorio):** odometría RGB-D densa de Open3D (licencia MIT), solo en TUM. Si no puede ejecutarse dentro del presupuesto, se informa y no se sustituye por otro.
- **Configuraciones:** las seis del piloto (900/1500/2100 características × FAST inicial 12/28, mínimo 7).
- **Tramos:** de 300 fotogramas, contiguos y disjuntos. Búsqueda en $[0,300)$, auditoría en $[300,600)$, evaluación en $[600,900)$, contados desde el inicio de la secuencia.
- **Perturbaciones:** las del piloto (gamma, ganancia y ruido gaussiano sobre la imagen en gris, fijados por la semilla). La profundidad no se perturba.
- **Archivo:** para 00 y para cada unidad de desarrollo se ejecutan las seis configuraciones en el tramo de búsqueda (semilla 73) y se guarda la pérdida de cada una.
- **Búsqueda:** AdaptiveTransfer fijado (AxisForge3D en 80013bcb), empezando en (1500, 12) y con dos consultas EI sin repetición, como en el piloto.
  - El brazo local usa el archivo vacío.
  - El brazo transferido usa los archivos de desarrollo del mismo conjunto, más 00 en KITTI, sin incluir nunca la propia unidad.
- **Comparación primaria:** las dos recomendaciones. Si coinciden, la unidad se registra como coincidencia, pero se audita igualmente el control fijo (900, 28) frente a (2100, 12) para que todas aporten a P2. En el control, (900, 28) hace el papel de transferida.

## 4. Pérdida, panel e intervalos

- **Pérdida:** la del piloto, $0{,}7\min(1,\mathrm{RMSE}/d_0)+0{,}3(1-\text{cobertura})$ en milésimas, frente a la ejecución nominal de la misma configuración. $d_0=0{,}5$ m en KITTI y $d_0=0{,}05$ m en TUM: la escala se ajusta a la magnitud típica de cada conjunto. Las poses se guardan redondeadas a $10^{-6}$ m antes de cualquier cálculo.
- **Panel:** $n=8$ filas por brazo, $K=3$ átomos y $h=\lfloor n\delta\rfloor=2$ con $\delta=0{,}25$. Según el estadístico, $n=8$ reduce del 34 % al 10 % la probabilidad de autorizar cuando el daño poblacional es de 0,75, y $n=12$ apenas mejora.
- **Semillas:** $5000+10i+k$, compartidas entre brazos, como en el piloto.
- **Ejecuciones obligatorias:** las dos nominales y los dos primeros átomos de cada fila, 34 en total.
- **Intervalo del átomo pendiente:** $[0,1000]$, válido por construcción porque la pérdida está acotada. Una anchura conformal más estrecha se estudia solo como análisis exploratorio, porque con átomos agrupados por unidad no hay intercambiabilidad suficiente.

## 5. Margen y tolerancias

**Margen de daño:** $\varepsilon=0{,}03$ por átomo (90 en unidades de suma).
- Se fija con el desarrollo previo: las comparaciones del piloto, sobre las unidades de desarrollo 01 y 08, solo separaban daño y no daño con $\varepsilon\in[0{,}011;\,0{,}054]$.
- La calibración por secuencia fija (teoría, §10) se ejecuta sobre el desarrollo de forma **descriptiva**, porque no hay unidades suficientes para certificar.
- Sensibilidad preregistrada: $\varepsilon\in\{0{,}01;\,0{,}02;\,0{,}05;\,0{,}10\}$.

**Tolerancia geométrica $\eta$.** Se mide como $\Delta$ATE entre la configuración transferida y la local, ambas nominales, en el tramo de evaluación. Cada brazo se alinea con la referencia por separado mediante una transformación rígida sin escala, usando solo los fotogramas válidos en los dos brazos y con referencia. En TUM, la referencia se asocia por sello temporal a menos de 20 ms.
- **KITTI: 0,20 m.** Es el doble de la precisión de la referencia de KITTI y unas 40 veces el ruido de repetición del piloto. La regla del piloto era de 0,10 m sobre 80 fotogramas.
- **TUM: 0,005 m**, alrededor del 20 % del ATE típico de ORB-SLAM2 en TUM.
- **Criterio de daño:** $\Delta\text{ATE}>\eta$ o una caída de cobertura superior a 5 puntos.

Si en desarrollo el percentil 90 de $|\Delta\text{ATE}|$ entre la nominal local y su repetición supera $\eta/2$, la $\eta$ de ese conjunto se duplica antes del test. Se informa también el criterio relativo $\Delta\text{ATE}/\text{ATE}_{\rm local}>10\,\%$.

## 6. Reglas de auditoría y presupuesto

- **Regla primaria:** `cuts`.
- **Comparadores:** `balance`, `rounds`, `cheapest`, un orden aleatorio fijado por la semilla 137 y el panel completo.
- **Presupuesto físico por unidad:** se ejecuta siempre el panel completo (50 ejecuciones). Cada regla se evalúa sobre esas observaciones: decide igual que las demás y paga los segundos de las ejecuciones que habría comprado.
- **Precios para las reglas:** el precio de revelar una fila es la media de los segundos de las ejecuciones obligatorias de su configuración en ese mismo panel, que es observable antes de comprar. Lo que se paga, y entra en P2, son los segundos medidos de las ejecuciones compradas.
- **Coste de una regla:** las 34 obligatorias más las compradas. El panel completo cuesta las 50.
- **Presupuesto total por unidad:** unas 66 ejecuciones, unos 15 minutos por núcleo.
  - búsqueda: ≤ 12;
  - panel: 50;
  - evaluación: 4, que son la nominal y una repetición de cada configuración auditada, solo en unidades con referencia;
  - desarrollo: 12 más para el archivo.
- **Fallos:** una ejecución que falla se repite como máximo 2 veces. Si sigue fallando, su pérdida es 1000.

## 7. Orden de sellado

1. Commit de este documento y su huella en `docs/osf/sello.txt`.
2. Comprobación de lugar en KITTI, recuento de pares en TUM y sorteo de unidades, en un commit.
3. Desarrollo:
   1. archivo, búsqueda y panel, con las decisiones en un commit;
   2. evaluación y descarga de las referencias de desarrollo;
   3. calibración descriptiva y comprobación de ruido de $\eta$;
   4. informe y commit de cierre del desarrollo, que incluye el código de análisis.
4. **Registro en OSF por el autor** de este documento y del commit de cierre. Sin este paso no se ejecuta el test.
5. Test: búsqueda y panel, decisiones de todas las reglas selladas en un commit, y después evaluación nominal.
6. Descarga de las referencias de test, comprobada contra el commit del paso 5.
7. Análisis de este protocolo y publicación de todos los resultados, también los negativos.

## 8. Análisis

- **P2:** media de $D$, intervalo BCa y prueba unilateral de la sección 1. **Sensibilidades:**
  - agregación por grupo de lugar;
  - P2 medido en número de ejecuciones;
  - excluir un conjunto cada vez;
  - $h\in\{1,3\}$ y $n=4$ (las cuatro primeras filas de cada brazo).
- **P1:** recuento, proporción y cota de Clopper–Pearson. Sensibilidad con $\eta\times0{,}5$ y $\eta\times1{,}5$.
- **Dependencia:** se informa siempre por unidad. Ningún tramo cuenta como unidad independiente.

## 9. Qué no puede probar este estudio

- Una tasa de daño en lugares nuevos con la precisión necesaria para una afirmación de seguridad: P1 es descriptiva.
- Generalización a otros backends: el segundo backend es exploratorio y solo cubre TUM.
- Escenas dinámicas, cambios de iluminación entre días o cierres de bucle fuera de los tramos medidos.
