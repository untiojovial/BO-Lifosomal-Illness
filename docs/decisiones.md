# Registro de decisiones de la dirección científica

Cada entrada recoge la decisión, la evidencia y quién la propuso. Las del comité interno proceden de informes de subagentes independientes, revisados por la dirección; sus guiones de trabajo no forman parte del repositorio.

## D1 · Rama `codex/soporte-compartido` (F9): no se fusiona

**6 de diciembre de 2026.**

**Evidencia.** El revisor de software del comité comprobó:
- que la rama se fusiona sin conflictos;
- que sus 48 pruebas pasan sobre la fusión;
- que `experiments.shared_atoms` se reproduce byte a byte;
- que `cut_bounds` y `mixed_cut_bound` coinciden con un emparejamiento bipartito de SciPy en 3.000 paneles.

La matemática de sus secciones 3 a 5 es correcta.

**Motivos para no fusionarla:**
1. **El modelo no es el de PRISM.** Supone que una consulta revela a la vez las pérdidas de los dos brazos, ligadas por un estado binario. En PRISM cada ejecución revela una sola pérdida y se paga aparte. Con cajas rectangulares, un único corte ya es exacto (Lema 1), así que las mezclas de cortes no aportan nada aquí.
2. **Procedencia no verificable.** La definición se toma de otro repositorio, `untiojovial/BO_PROJECT_PROTEINS`, al que esta sesión no tiene acceso. El texto arrastra términos de otro proyecto ("reserva HEK", "adjunto", "Dictamen editorial").
3. **La prioridad está mal descrita.** Dice que Sui y Tang no se pudo cotejar en el texto primario, cuando en `main` ya está cotejado.

La rama se conserva tal cual en el remoto por si el modelo de observación compartida llega a interesar en otro trabajo.

## D2 · Corrección del encuadre de originalidad

**6 de diciembre de 2026.**

**Evidencia.** El bibliógrafo y el revisor adversarial lo detectaron de forma independiente, y la dirección lo comprobó en el texto primario: el apéndice C.6 de Sui y Tang (CAS-PD) ya contiene la regla de saldos del lado de autorizar, con $C_{alg}\le\Gamma_{run}C^*$.

**Decisión.** La Proposición 10f y el Teorema 10c se presentan como **especializaciones** de técnicas conocidas: testigos con razón local, y el argumento de que todo certificado corta toda refutación. La aportación se limita a cuatro puntos:
- la cota uniforme $\Gamma\le2(h+1)$ para este predicado;
- el análisis del lado de refutar;
- la refutación como emparejamiento;
- la formulación.

Cambios en [fase0-prioridad.md](fase0-prioridad.md) y [teoria.md](teoria.md).

## D3 · Decisiones del protocolo v2

**6 de diciembre de 2026.** Las propone el comité interno (investigador de SLAM, estadístico e ingeniero de software). La dirección las revisa y las cierra en [protocolo-v2.md](protocolo-v2.md).

| Decisión | Elección | Evidencia |
|---|---|---|
| Unidad | La secuencia completa. Los tramos nunca son unidades | Bajo la nula, un lugar entero puede ser dañino con probabilidad $\beta$, así que cualquier prueba sin supuestos de distribución necesita $(1-\beta)^G\le\alpha$ sobre $G$ lugares, sean cuantos sean los tramos |
| Hipótesis confirmatoria | P2, el ahorro de `cuts`, frente a $H_0: \mathbb E[D]\le0{,}10$. P1 es descriptiva | Calibrar con $\beta=0{,}15$ y $\alpha=0{,}05$ exige 19 lugares de desarrollo (`python -m prism.calibration`). Hay unos 13 lugares independientes con referencia pública y licencia verificada |
| Tamaño de panel | $n=8$, $K=3$, $h=2$ ($\delta=0{,}25$) | Simulación del estadístico, unos 2.500 paneles por diseño. Probabilidad de autorizar con daño poblacional de 0,75: 34 % con $n=4$, 10 % con $n=8$ y 3 % con $n=12$. El ahorro apenas cambia con $n$ (del 12,6 % al 15,7 %) |
| Tolerancia de daño | $\varepsilon=0{,}03$ por átomo | Separación de daño y no daño en el piloto con $\varepsilon\in[0{,}011;0{,}054]$ ([resultados-fase3-local.md](resultados-fase3-local.md)) |
| $\eta$ | KITTI 0,20 m; TUM 0,005 m. Se duplica si el ruido de repetición de desarrollo lo exige | Alrededor del 20 % de la mediana del ATE publicado de ORB-SLAM2/3 en cada modalidad. En KITTI es el doble de la precisión de la referencia y unas 40 veces el ruido de repetición del piloto |
| Partición | 01, 07 y 08 a desarrollo; 02, 05, 06, 09 y 10 a test. KITTI 11–21 y TUM por sorteo con semilla derivada del sello. Comprobación de lugar solo con imágenes | La referencia de 01 y 08 ya se abrió en el piloto. 07 comparte lugar con 00 ([arXiv:2206.03062](https://arxiv.org/abs/2206.03062)). Así la partición no depende de ningún resultado |
| Conjuntos | KITTI odometry (CC BY-NC-SA 3.0) y TUM RGB-D (CC BY 4.0). EuRoC queda excluido | No se pudo verificar la licencia de EuRoC: la colección de ETH no respondió desde este entorno. Sin licencia verificada no se usan los datos |
| Calibración TUM | Intrinsecos de la cámara de color por grupo y factor de profundidad 5000, según la [página oficial](https://cvg.cit.tum.de/data/datasets/rgbd-dataset/file_formats) | La página indica que la profundidad ya está corregida del sesgo de escala, así que no se aplica el 5208 de los ejemplos de ORB-SLAM2 para fr2. Además, el factor es el mismo en los dos brazos |
| Segundo backend | Odometría RGB-D de Open3D 0.20 (MIT), exploratoria y solo en TUM | Es de naturaleza distinta (densa y directa) y determinista. Los paquetes de PyPI llamados basalt, dso y svo no corresponden a esos sistemas |
| Presupuesto | Unas 66 ejecuciones por unidad. Panel completo siempre ejecutado; cada regla paga lo que habría comprado | 13 s por ejecución de 300 fotogramas, medidos en este entorno: KITTI 00 con 300 de 300 poses válidas y TUM fr1_xyz con 300 de 300 |
| Precio en las reglas | Media de los segundos obligatorios de la configuración en el propio panel | Es lo que se puede observar antes de comprar. Lo que se paga es el tiempo medido |

**Procedencia del vocabulario ORB.** Se obtiene con `python -m pilot.prepare vocabulary`: la versión fijada del piloto, comprobada con SHA-256 `f8dd027f…`. La descarga directa de pyorbslam3 apunta a `github.com`, y esa URL está bloqueada en este entorno.

## D4 · Concreción del segundo backend (6 de diciembre de 2026)

El protocolo sellado fija el backend exploratorio (odometría RGB-D densa de Open3D, solo en TUM) pero no sus configuraciones. Se fijan aquí antes de cualquier ejecución de Open3D sobre una unidad del estudio. Las únicas ejecuciones previas fueron dos pruebas de humo en TUM fr1_xyz, que no es elegible (792 pares asociados): 300 de 300 poses válidas en unos 22 s, y pérdida 89 con la semilla 5000.

| Elemento | Decisión | Motivo |
|---|---|---|
| Método | `compute_rgbd_odometry` de fotograma a fotograma, encadenado; sin cierre de bucle | Es la odometría de Open3D en su forma más simple. Un fallo corta la trayectoria igual que una pérdida de seguimiento en ORB-SLAM3 |
| Resolución | Mitad (320 × 240): gris por área y profundidad por decimación; intrínsecos divididos por 2 y sin distorsión | A resolución completa tarda 0,30 s por fotograma; a la mitad, 0,08 s. Open3D no modela la distorsión |
| Configuraciones | Rejilla 3 × 2 en el mismo orden que ORB-SLAM3: umbral de diferencia de profundidad 0,03, 0,07 o 0,15 m × jacobiano híbrido o solo fotométrico | Así la búsqueda, el punto de partida (1500, 12) → (0,07, híbrido) y el par de control (900, 28) / (2100, 12) → (0,03, fotométrico) / (0,15, híbrido) se aplican sin cambios |
| Perturbación y pérdida | Las del protocolo, sobre la imagen gris antes de reducirla; $d_0=0{,}05$ m | Mismo diseño que el backend principal |
| Unidades y orden | Las mismas unidades TUM de desarrollo y de test, en `results/fase3/open3d/`. Las decisiones de Open3D se sellan en commit antes de descargar referencias de TUM | La regla 1 de AGENTS.md se aplica también al backend exploratorio |
| Paralelismo | Un hilo por proceso | Open3D es determinista y su tiempo no cambia con un hilo. Con varios procesos en paralelo, los segundos medidos incluyen la contención, igual en los dos brazos |

No es una desviación del protocolo: concreta un elemento exploratorio que el protocolo dejaba abierto, y no toca hipótesis, métricas ni criterios de éxito.

## Apéndice · Desviaciones del protocolo v2 sellado

Cada desviación se anota aquí con su fecha, el motivo y el efecto esperado.

**Desviación 1 · 6 de diciembre de 2026 · Fallo en el recuento de inliers de la comprobación de lugar.**
- **Qué pasó.** La primera ejecución de `place-check` dio 1662 inliers entre KITTI 06 y 10, más que los 1000 rasgos ORB por imagen. Eso es imposible. El único par de fotogramas por encima de 150 era 06/000700 con 10/000200. Para ese par, OpenCV 5.1 no estima la matriz fundamental (`F=None`) con 85 correspondencias, pero devuelve igualmente una máscara de bytes sin inicializar (valores hasta 236), y `_inliers` la sumaba.
- **Corrección.** Sin matriz fundamental hay 0 inliers; con ella se cuentan las entradas no nulas de la máscara. Es lo que dice el texto sellado (§2: "matriz fundamental por RANSAC … al menos 150 inliers"), así que se corrige la implementación, no el criterio. Hay dos pruebas nuevas (`PlaceInliers`).
- **Cuándo.** Antes del sorteo y antes de cualquier ejecución de SLAM sobre una unidad del estudio. No se ha usado ninguna referencia.
- **Efecto.** La salida defectuosa se conserva en `results/fase3/place-check-defective.json`. Con ella, 06 y 10 habrían formado un solo grupo de lugar. La comprobación se repite completa con el código corregido.

**Desviación 2 · 6 de diciembre de 2026 · `breaking_gamma` fraccionario no se podía guardar.**
- **Qué pasó.** En la etapa de decisiones de desarrollo con ORB-SLAM3, las unidades TUM `freiburg2_large_no_loop` y `freiburg2_pioneer_slam2` terminaron todas sus ejecuciones (búsqueda y panel), pero no llegaron a escribir su fichero de decisión. La segunda había arrancado con el código anterior a la corrección. `prism.breaking_gamma` devuelve un `Fraction` exacto cuando el emparejamiento físico cabe en el presupuesto y el libre no (d ≤ h < ν), y `json` no sabe serializarlo. Las unidades anteriores tenían γ = 1 o `None` y no lo provocaron.
- **Corrección.** `audit` guarda `breaking_gamma` como float y añade `breaking_gamma_exact` con la razón exacta (p. ej. `"1/2"`). Es un descriptivo del panel. No interviene en la decisión, en P1 ni en P2, así que no cambia ningún elemento del protocolo. Hay una prueba nueva, `test_fractional_breaking_gamma_is_serialisable`.
- **Cuándo.** Antes del commit de decisiones de desarrollo y antes de descargar cualquier referencia.
- **Efecto.** La decisión de cada una se recalculó con `unit` a partir de las ejecuciones ya guardadas, sin ninguna ejecución nueva. En ambas había 62 replays antes y después, y cada recálculo tardó alrededor de un segundo. En las dos, γ resultó fraccionario o nulo (2/3 y 0). Las unidades ya escritas no se tocan. Les falta el campo `breaking_gamma_exact`, que el análisis no usa.

**Desviación 3 · 8 de diciembre de 2026 · Comprobación de completitud añadida a `phase3_analysis` después del test.**
- **Qué pasó.** Una revisión externa mostró que el análisis aceptaba una carpeta con unidades de menos: sin la decisión de kitti-02 seguía rechazando H0.
- **Corrección.** El análisis exige ahora exactamente las unidades del sorteo y la geometría de las que tienen referencia; `--partial` marca la salida como provisional y `phase3_report` la rechaza. Detalle en D9.
- **Cuándo.** Después del análisis confirmatorio.
- **Efecto.** Ninguno sobre los resultados: las cuatro carpetas completas reproducen byte a byte `analysis.json` y `eta.json`. No cambia ninguna hipótesis, métrica ni criterio.

## D5 · Informe del criterio relativo y de la cota con geometría definida (6 de diciembre de 2026)

Al cerrar el desarrollo se vio que `phase3_analysis` no agregaba dos cosas.

1. **El criterio relativo.** El §5 del protocolo sellado dice: "Se informa también el criterio relativo ΔATE/ATE_local > 10 %". `compare` guardaba ese cociente, pero el análisis no lo agregaba.
2. **La cota sin unidades indefinidas.** Las respuestas de OSF, todavía sin registrar, dicen que las unidades con geometría indefinida se informan aparte. El código las incluía en el denominador de Clopper–Pearson, como pide el §1 ("unidades … con referencia").

**Decisión.** La métrica de P1 no cambia. Se añaden tres campos que se informan junto a ella:

- `upper95_defined`: la misma cota, contando solo unidades con geometría definida;
- `authorize_and_relative_harm`, con su cota: el criterio relativo del §5;
- `relative_harmful`, para cada unidad.

El cambio se hizo después de ver la geometría de desarrollo, pero antes del commit de cierre (que, por el §7, incluye el código de análisis) y antes de cualquier dato de test. No toca P2. El criterio absoluto con η sigue siendo el que define P1.

**Lo que se observó.** Con ORB-SLAM3, el criterio relativo marca dos autorizaciones en TUM: +2,1 mm y +1,65 mm sobre ATE de 15,4 mm y 13,2 mm. Las dos quedan por debajo del ruido de repetición (P90 de 6,0 mm). Se informan como resultado negativo en [resultados-fase3](resultados-fase3.md).

## D6 · Revista de destino (provisional, 6 de diciembre de 2026)

**Qué aporta el artículo:**

1. Un procedimiento exacto para certificar o refutar una transferencia bajo acoplamiento desconocido: el corte mínimo y el emparejamiento de coste mínimo.
2. Su análisis competitivo, con cotas ajustadas, que especializa técnicas conocidas de conjuntos testigo.
3. Un estudio prerregistrado sobre SLAM visual, con resultados negativos.

La aportación práctica en desarrollo es moderada: un ahorro del 13 % con un margen estrecho, y un certificado que protege el proxy, no la trayectoria.

**Decisión.** Se elige después del test, con un criterio fijado ahora, antes de ver ningún dato de test:

| Resultado de P2 en test | Destino principal | Alternativa | Motivo |
|---|---|---|---|
| Se rechaza H0 | IEEE Transactions on Robotics (artículo regular) | Autonomous Robots | La herramienta cumple lo prometido sobre un sistema real; la teoría cabe en el apéndice |
| No se rechaza H0 | Journal of Artificial Intelligence Research | Machine Learning (Springer) | El peso pasa a la teoría y a un resultado negativo prerregistrado sobre configuración de algoritmos, una línea que JAIR ya publica (ParamILS) |

**Descartadas:**

- **RA-L.** Sus 6 + 2 páginas obligarían a sacar las demostraciones del texto.
- **Revistas de algoritmia pura.** La parte teórica especializa técnicas conocidas y no basta por sí sola.

**Pendiente del autor.** Comprobar el cuartil vigente en JCR o SJR (no se puede consultar desde este entorno), las tasas de publicación en abierto y la política sobre el uso de IA de cada revista. El manuscrito usa la clase `article` y se pasará a la plantilla de la revista al final.

## D7 · Aclaraciones previas al registro en OSF (6 de diciembre de 2026)

Antes de preparar el registro se revisó el commit de cierre del desarrollo (`c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8`) buscando decisiones que el protocolo sellado no resuelve. Cuando se escriben estas aclaraciones no existe ningún dato de test: no hay `results/fase4/`, ni ejecuciones de ventanas de test, ni referencias de test descargadas. Ninguna cambia hipótesis, métricas, márgenes ni criterios de éxito. Fijan cómo se ejecuta y cómo se lee el código de `c81b963` en casos que el texto sellado no trata. Donde el código ya decide, se dice cuál es su comportamiento.

1. **Cota BCa indefinida.** Si la cota inferior no se puede calcular, H0 no se rechaza. Eso pasa con menos de 3 unidades, con todos los D iguales o si scipy devuelve NaN. Es lo que hace `p2`: `reject_h0` queda en `None` o en `False`, y se informa como "no rechazada".
2. **Unidades que no se pueden procesar.** Entran en P2 las 22 unidades de test de `units.json`, incluidas las que auditan el par de control.
   - **Exclusión de una unidad de P2.** Solo si sus datos de entrada no se pueden obtener o ya no cumplen la elegibilidad comprobada en el sorteo (900 fotogramas o pares). Toda exclusión se informa con su causa, y no se sustituye por otra unidad.
   - **Ejecuciones que fallan.** No excluyen la unidad: siguen el §6 (pérdida 1000 tras dos repeticiones).
   - **Segundos que se cuentan.** Lo fija el código: si una repetición termina bien, cuentan solo los segundos de esa ejecución; si las tres fallan, la suma de las tres.
   - **Sin referencia.** Si la referencia de test de una unidad no se puede descargar, la unidad sale de P1 y se informa.
3. **Orquestación.** Es la misma que en desarrollo:
   - ORB-SLAM3 procesa dos unidades a la vez y Open3D tres;
   - BLAS y OpenMP usan un hilo;
   - las ejecuciones de una unidad van en serie;
   - mismo tipo de máquina: 4 vCPU Intel Xeon a 2,10 GHz, Python 3.13 y las versiones fijadas en `requirements.txt` y `requirements-phase3.txt`.
   
   Todas las reglas se evalúan sobre el mismo panel completo, así que la contención afecta por igual a numerador y denominador de D.
4. **Salidas y comandos.**
   - **ORB-SLAM3:** `--out results/fase4`, con los archivos de desarrollo de `results/fase3`. El análisis es `python -m experiments.phase3_analysis results/fase4 --phase test --dev results/fase3`.
   - **Open3D:** `--out results/fase4/open3d --dev-out results/fase3/open3d`. El análisis lleva `--dev results/fase3/open3d`.
   - **η en test:**
     - ORB-SLAM3: 0,20 m en KITTI y 0,010 m en TUM (`results/fase3/eta.json`);
     - Open3D: 0,005 m en TUM (`results/fase3/open3d/eta.json`, P90 de repetición 0).
5. **Versión del código.** El test se ejecuta con el código de `c81b963` más la puerta de registro `b1ec92c3d78f7217ca5a9fce66d4c94ffa36a20d`, que solo impide ejecutar el test sin registro. `experiments/phase3.py`, `experiments/phase3_analysis.py`, `prism/` y `pilot/` son idénticos a `c81b963`. Los cambios posteriores en `experiments/phase3_report.py` solo dan formato a tablas y macros.
6. **Alcance de P1 y P2.** Se calculan solo con ORB-SLAM3: 22 unidades para P2 y 16 con referencia para P1. Open3D es exploratorio. Se analiza igual, pero se informa aparte.
7. **Transferencias buenas rechazadas.** Se informan sobre todas las unidades con referencia y también solo sobre las de geometría definida, como en el informe de desarrollo.
8. **Anchura conformal (§4).** Es exploratoria y su diseño no se prerregistra. No interviene en ninguna decisión, ni en P1 ni en P2.
9. **Multiplicidad.** Hay una sola prueba confirmatoria (P2). El resto es descriptivo o de sensibilidad y no se corrige por comparaciones múltiples.
10. **Puerta de registro.** Después de registrar, el enlace o DOI de OSF se guarda en `docs/osf/registro.txt` y se hace commit. Sin ese commit, `unit --phase test` se niega a ejecutarse.

**Qué se ha descargado de los conjuntos de test.** No se ha extraído, escrito ni leído ninguna referencia de una unidad de test. Sí hay que precisar cómo se obtienen los ficheros públicos:

- **KITTI.** Publica las poses de 00–10 en un único zip. Para las referencias de desarrollo (01, 07 y 08), `kitti_poses` trajo ese zip a memoria y extrajo solo los ficheros de desarrollo.
- **TUM.** Cada secuencia es un tgz que incluye `groundtruth.txt`. `tum_sequence` lo recorre en flujo y salta ese fichero sin escribirlo ni interpretarlo.

El registro de OSF lo declara así.

**Erratas del informe de desarrollo.** Se corrigen en `docs/resultados-fase3.md` después de `c81b963`. Son descriptivas y no tocan ningún registro sellado:

- **Cota de `cuts` al autorizar.** Es n + h + 1 = 11, no 6.
- **Rechazos sin daño.** Con geometría definida, 6 de 7 en ORB-SLAM3 y 3 de 8 en Open3D.
- **Criterio relativo.** De las dos autorizaciones que lo superan, la de fr3_structure_notexture_near es un par de control.

El redondeo 15,8/8,6 → 15,7/8,5 ya se había corregido en `3ce88c4`.

## D8 · Reanálisis exploratorio con una pérdida geométrica (7 de diciembre de 2026)

**Estado: exploratorio y no registrado.** Se decide después del análisis confirmatorio y del diagnóstico del proxy, pero **antes de calcular ninguna pérdida geométrica por átomo**. Este apartado se sube en un commit propio antes de ejecutar el análisis; el código se escribe después. No cambia ninguna hipótesis, métrica ni resultado registrado.

**Pregunta.** El proxy de estabilidad no predijo el daño geométrico, ni siquiera en la ventana auditada. ¿Falla el método o falla el proxy? Las 1.968 réplicas guardadas conservan la trayectoria completa de cada átomo, y las referencias se descargaron tras el sellado. Se puede repetir la auditoría con una pérdida calculada contra la referencia, sin ejecuciones nuevas.

**Qué se sabe ya y qué no.** Ya se conocen el ΔATE nominal de cada comparación en las ventanas de auditoría y de evaluación (`results/fase4/diagnostics.json`, `geometry/`) y las decisiones del proxy. No se ha calculado el ATE de ninguna réplica perturbada contra la referencia.

**Pérdida geométrica de un átomo** (fijada aquí, sin ajuste posterior):

$$\ell_{\text{geo}}=0{,}7\,\min\!\Big(1,\frac{\mathrm{ATE}}{D}\Big)+0{,}3\,(1-q),\qquad D=\frac{0{,}7\,\eta}{0{,}03}.$$

- **Igual que la registrada:** la forma, los pesos 0,7 y 0,3 y el redondeo a milésimas.
- **Cambia solo la referencia:** el ATE es el error de la réplica perturbada frente a la trayectoria de referencia, no frente a la réplica nominal de la misma configuración.
  - Se calcula como en `compare`: alineación rígida sin escala, sobre los fotogramas con pose y referencia; en TUM, asociación de 20 ms.
  - $q$ es la fracción de fotogramas de la ventana con pose, la misma cobertura que usa el criterio de daño.
  - La pérdida es 1 si la réplica falla o tiene menos de seis fotogramas con referencia.
- **Escala.** $D$ hace que el margen registrado, $\varepsilon=0{,}03$ por átomo, equivalga a $\eta$ de ATE cuando el término no está en su tope. Con el η final:
  - KITTI: $D=4{,}667$ m;
  - TUM con ORB-SLAM3: $D=0{,}2333$ m;
  - TUM con Open3D: $D=0{,}1167$ m.
- **Sensibilidad,** fijada también ahora: $D/2$ y $2D$. Se informan siempre las tres escalas; la principal es $D$.

**Panel y reglas.** Las mismas del protocolo: n = 8 filas por brazo, K = 3 átomos, h = 2 y ε = 0,09 sobre la suma de la fila. Se usan las mismas réplicas obligatorias y pendientes, los mismos precios visibles y los segundos medidos. Se ejecutan la regla de cortes y el orden aleatorio registrado.

**Unidades.** Todas las comparaciones de desarrollo y de test con referencia publicada y huella comprobada contra el recibo. Son las mismas del diagnóstico de la ventana de auditoría: 16 y 13 con ORB-SLAM3 (test y desarrollo), y 11 y 10 con Open3D. Se informa por backend y por fase. El test con ORB-SLAM3 es el estrato principal; el desarrollo hace de réplica.

**Resultados que se informarán, salga lo que salga:**
1. **Decisión frente a daño en la ventana auditada.** El daño se define como en el diagnóstico: ΔATE nominal > η o caída de cobertura de más de 5 puntos. Se cuentan las comparaciones autorizadas y dañinas, y las rechazadas e inocuas, con la pérdida geométrica y con el proxy sobre las mismas unidades.
2. **Lo mismo en la ventana de evaluación,** con los eventos de P1.
3. **Correlación de Spearman** entre la diferencia media del panel geométrico (candidata menos incumbente) y el ΔATE nominal, en cada ventana.
4. **Ahorro** de la regla de cortes y del orden aleatorio sobre el panel completo, en segundos medidos.
5. **Saturación:** átomos con el término de ATE en su tope.

**Cómo se lee.** Si la pérdida geométrica no mejora al proxy, se informa como resultado negativo. No se probará otra pérdida ni otra escala para presentarla como principal. Cualquier otra variante se declarará como posterior a este análisis.

**Ejecución.** El código (`experiments/phase4_geometric.py`) se escribió y se ejecutó después del commit `84925fb`, que contiene este apartado. Los resultados están en `results/fase4/geometric.json` y en [resultados-fase4.md](resultados-fase4.md#reanálisis-con-una-pérdida-geométrica-d8-exploratorio). Se informan las tres escalas y todas las salidas fijadas arriba.

## D9 · Revisión externa: comprobación de completitud y análisis de seguimiento (8 de diciembre de 2026)

**Contexto.** Una revisión externa del repositorio (veredicto: revisión mayor) señaló dos fallos y pidió varias comprobaciones exploratorias. Esta entrada registra qué se cambió y cuándo, porque todo ocurre después del análisis confirmatorio.

**1. Denominador de P1 en el README.** Decía «1 de 16 comparaciones autorizadas». Ahora da los dos denominadores: 1 de 16 como evento conjunto (cota superior del 26,4 %) y 1 de 7 condicionado a autorizar (cota superior del 52,1 %). Son los valores de `results/fase4/analysis.json`; no cambia ningún número.

**2. El análisis aceptaba un test incompleto.** Se reprodujo el fallo: quitando la decisión de kitti-02, `phase3_analysis` analizaba 21 unidades, rechazaba H0 y daba una cota inferior del 10,201 %. Cambios en el código, posteriores al test:
- `phase3_analysis` se niega a analizar una carpeta cuyas decisiones no sean exactamente las unidades del sorteo para la fase y el backend, o cuyas unidades con referencia no tengan geometría.
- Con `--partial` analiza igualmente, pero marca la salida como provisional (`"provisional"` en `analysis.json`).
- `phase3_report` se niega a escribir tablas o macros a partir de un análisis provisional.
- Las cuatro carpetas completas (desarrollo y test, ORB-SLAM3 y Open3D) reproducen byte a byte sus `analysis.json` y `eta.json`. **Ningún resultado registrado cambia.**

**3. Análisis de seguimiento (exploratorios, no prerregistrados).** Se especificaron después de ver todos los resultados, incluidos los de D8, por lo que no tienen ningún valor confirmatorio:
- saturación separada por causa (tope de RMSE frente a falta de soporte);
- coste de la salvaguarda contra la saturación aplicada en línea, solo con los átomos vistos;
- causas de la pérdida máxima en D8;
- comparación con el orden aleatorio promediada sobre 512 permutaciones (semilla 20261208 + j);
- latencia simulada con 1, 2, 4 y 8 trabajadores.

Código: `experiments/phase4_followup.py`. Resultados: `results/fase4/followup.json` y [resultados-fase4.md](resultados-fase4.md#seguimiento-de-la-revisión-externa-exploratorio-8-de-diciembre-de-2026). Se informan todos, también los desfavorables: la regla secuencial tarda más que el panel completo en cuanto hay dos trabajadores con ORB-SLAM3; con 512 permutaciones deja de resolverse la ventaja del orden aleatorio con Open3D; y una de las 10 autorizaciones de D8 en desarrollo (fr2_large_no_loop) es vacía, porque la referencia no cubre su ventana de auditoría.

**Lo que no se hace.** No se cambia ninguna hipótesis, métrica ni criterio registrado, y la salvaguarda no se presenta como resultado. Validarla exige un experimento prospectivo nuevo, con la pérdida y la salvaguarda congeladas antes de las réplicas; queda propuesto, no iniciado.

## D10 · Protocolo v3: experimento prospectivo de la pérdida geométrica y la salvaguarda (8 de diciembre de 2026)

**Contexto.** D8 y D9 son exploratorios: la pérdida geométrica y la salvaguarda se diseñaron después de ver los resultados confirmatorios. Validarlas exige un experimento nuevo, con todo congelado antes de las réplicas. Esta entrada fija su diseño antes de examinar ningún resultado de SLAM con referencia en las unidades nuevas. El protocolo completo irá en `docs/protocolo-v3.md`, que se sellará y registrará en OSF antes de ejecutar ninguna unidad de test. Código: `experiments/phase5.py`.

**Qué se ha hecho antes de esta entrada.** Solo comprobaciones sin referencia en la unidad de desarrollo V1_02_medium:
- una réplica nominal de la configuración 0 en la ventana de auditoría, que sigue los 300 fotogramas;
- 2 y 4 réplicas simultáneas para medir la contención: 13,4 s por réplica en serie, 9,0 s de media con 2 y 7,1 s con 4, porque cada réplica tarda unos 26 s cuando hay 4 a la vez.

No se ha abierto ninguna referencia de EuRoC ni de las secuencias TUM nuevas.

**1. Unidades.**
- **EuRoC MAV** (estéreo, 11 secuencias, licencia «In Copyright – Non-Commercial Use Permitted», doi:10.3929/ethz-b-000690084). Desarrollo: una secuencia por lugar, sorteada con `Random(f"20261209-{prefijo}")`: MH_05_difficult, V1_02_medium y V2_01_easy. Test: las 8 restantes.
- **TUM RGB-D**: las 12 secuencias estáticas con referencia pública que el protocolo v2 no usó:
  - las 6 que excluyó por tener menos de 900 fotogramas (aquí se exigen al menos 600);
  - las 6 de reconstrucción de objetos de freiburg2.

  Se mantienen excluidas las dinámicas, 360_kidnap y nostructure_notexture, por los motivos del protocolo v2. Desarrollo: freiburg1_floor, unidad de desarrollo del protocolo v2, solo para comprobar el camino TUM del código.
- **Ventanas.** Auditoría [300, 600) y ventana posterior [600, 900), esta solo donde la secuencia la tenga.
  - En EuRoC la carpeta de cada secuencia contiene los 900 fotogramas estéreo centrales, $[n/2-450, n/2+450)$, lejos del despegue y del aterrizaje.
  - En TUM contiene los 900 primeros fotogramas asociados, como en el protocolo v2.

  Una unidad sale del análisis si su referencia cubre menos del 90 % de los fotogramas de la ventana de auditoría. Esa cobertura se mide solo con las marcas de tiempo, después del registro, y la exclusión se informa.

**2. Backend y réplicas.** Solo ORB-SLAM3: estéreo en EuRoC, con las imágenes rectificadas mediante la calibración publicada, y RGB-D en TUM. Las seis configuraciones del grupo son las de siempre (`pilot.common.CONFIGS`). En cada unidad, cada configuración se ejecuta en la ventana de auditoría así:
- una vez nominal (semilla −1), que solo sirve para el proxy secundario;
- con las 24 semillas de perturbación del protocolo v2, `atom_seed(r, k) = 5000 + 10r + k`.

**3. Pérdida, panel y decisión.**
- Pérdida de D8: $0{,}7\min(1,\mathrm{ATE}/D)+0{,}3\,(1-q)$ en milésimas, con $D=0{,}7\,\eta/0{,}03$; vale 1000 si no hay ATE.
- Panel registrado del protocolo v2: $n=8$, $K=3$, $h=2$ y $\varepsilon=90$ milésimas por fila.
- Se auditan los 30 pares ordenados (candidata, incumbente) de cada unidad, con la regla exacta de cortes.
- Salvaguarda en línea: con $s$ átomos en el tope vistos y $u$ pendientes en un brazo, dispara si $s\ge 12$ y no puede disparar si $s+u<12$. En otro caso compra átomos pendientes de ese brazo, del más barato al más caro.
- Un par queda **autorizado** si el panel certifica y la salvaguarda no dispara. «En el tope» significa sin ATE o con ATE $\ge D$.

**4. η.**
- **TUM:** 0,010 m, el valor final del protocolo v2.
- **EuRoC:** se calibra en desarrollo con esta regla, fijada antes de abrir ninguna referencia de EuRoC. Se empieza en 0,010 m y se dobla mientras se cumpla (a) o (b), como mucho tres veces:
  - (a) el percentil 90 de $|\mathrm{ATE}_r-\mathrm{ATE}_{r'}|$, entre pares de ejecuciones nominales independientes de la misma configuración en la ventana de auditoría, supera $\eta/2$;
  - (b) más del 20 % de los átomos de desarrollo con ATE alcanzan $D$. Los átomos sin ATE están en el tope sea cual sea η y no cuentan para (b).

  Mientras η no esté fijado, las decisiones y los desenlaces de desarrollo de EuRoC se guardan en `results/fase5/dev/provisional`, porque la calibración solo usa sus ATE, que no dependen de η. Después se recalculan con el η fijado a partir de las mismas réplicas.

**5. Desenlace.** Para cada configuración, 5 ejecuciones nominales independientes (semillas −2 a −6) en cada ventana, lanzadas solo después del commit de las decisiones. En test se lanzan después del commit de las decisiones de todas las unidades.
- El ATE de una configuración es la media de sus ejecuciones con ATE, si al menos 3 lo tienen.
- Un par es **dañino** en una ventana si ocurre cualquiera de estas cosas:
  - la cobertura media de la candidata cae más de 5 puntos respecto a la incumbente;
  - su ATE supera el de la incumbente en más de η;
  - la candidata no tiene ATE y la incumbente sí.
- Si ninguna de las dos tiene ATE y la cobertura no cae, el desenlace es indeterminado: el par se excluye de P1 y se informa.

**6. Coste y latencia.**
- **Precio de un átomo:** el tiempo de CPU de su proceso de réplica, que no depende de cuántas réplicas comparten la máquina. También se guardan los segundos de reloj.
- **Ahorro de un par:** el coste de los últimos átomos no comprados dividido entre el coste del panel completo (48 átomos; la nominal no entra). La versión con salvaguarda descuenta además los átomos que esta compra.
- **Latencia:** en cada unidad se elige un par ordenado y un orden de los tres calendarios con un hash SHA-256 del nombre de la unidad. Ese par se audita de nuevo tres veces, cada una con réplicas nuevas y 4 trabajadores, y se mide el tiempo transcurrido de cada calendario:
  - panel completo;
  - cortes secuenciales;
  - cortes por lotes de 4 vértices del certificado optimista. Esta regla es exacta porque el criterio de parada no cambia; se prueba en `tests/test_prism.py`.

**7. Hipótesis principales.** Unidad de análisis: el par ordenado de las unidades de test, EuRoC y TUM juntas. Intervalos por bootstrap de conglomerados por secuencia, con 10 000 remuestreos y semilla 20261209. Bonferroni: cada prueba es unilateral al nivel $0{,}05/3$.
- **P1 (seguridad).** La cota superior de $P(\text{dañino}\mid\text{autorizado})$ en la ventana de auditoría es menor que el 10 %, y se autoriza al menos el 50 % de los pares inocuos. Referencia en el protocolo v2 (D8, exploratorio): 0 dañinas de 11 autorizaciones y 11 de 14 inocuas autorizadas con ORB-SLAM3.
- **P2 (orden).** La cota inferior de la diferencia media entre el ahorro de los cortes y la media de 512 órdenes aleatorios (semillas 20261209 + j) es mayor que 0. Referencia (D9, exploratorio): 7,0 puntos [3,4; 9,5].
- **P3 (ahorro).** La cota inferior del ahorro medio de los cortes, incluida la salvaguarda, es mayor que el 10 %. Referencia (D8, exploratorio): 15,8 %.

**8. Secundarias**, sin contraste formal:
- daño de las autorizaciones en la ventana posterior;
- decisiones y daño del proxy del protocolo v2 sobre las mismas réplicas;
- latencia de los tres calendarios;
- acuerdo entre la decisión original y las tres decisiones con réplicas nuevas del par de latencia;
- coste de la salvaguarda y causas de la saturación;
- correlación de Spearman entre la diferencia del panel y ΔATE;
- todo lo anterior, separado por conjunto de datos.

**9. Desviación declarada de la regla 1 de AGENTS.md.** La pérdida usa la referencia, así que hay que abrirla antes de decidir. El orden en test es:
1. registro en OSF y commit de `docs/osf/registro-v3.txt`;
2. descarga de las referencias, con su SHA-256 y la cobertura de cada ventana en un recibo;
3. decisiones de todas las unidades y su commit;
4. ejecuciones del desenlace y de latencia.

Las réplicas que deciden ya no se pueden adaptar al desenlace, porque este se mide con ejecuciones independientes posteriores al commit. Antes del registro no hay ninguna referencia de test en disco:
- EuRoC entrega imágenes y referencia en un mismo archivo; se borra tras extraer las imágenes y se vuelve a descargar para la referencia;
- de TUM no se extrae `groundtruth.txt`.

`experiments.phase5` se niega a ejecutar cualquier paso de test si el registro no está en un commit o si el protocolo no coincide con su sello.

**10. Qué puede cambiar el desarrollo.** Solo η de EuRoC, mediante la regla del punto 4, y los fallos de código que aparezcan, que se corrigen con pruebas. Cualquier otro cambio motivado por el desarrollo se anota aquí con fecha antes del sellado y se informa en el artículo.

## Apéndice · Desviaciones del protocolo v3 sellado

Protocolo v3 sellado el 8 de diciembre de 2026 (huella en [osf/sello-v3.txt](osf/sello-v3.txt)). No hay desviaciones del protocolo. Se anotan, para que conste, los cambios de código posteriores al sellado y un detalle de orquestación del desarrollo. Ninguno cambia una hipótesis, una regla, una métrica ni un umbral.

**Cambios de código posteriores al sellado (8 de diciembre de 2026):**
- `calibrate` guarda su resultado en `results/fase5/dev/eta.json`, además de imprimirlo.
- `latency` se niega a medir si una ejecución interrumpida dejó réplicas en la carpeta de latencia de la unidad. Con réplicas en caché, el tiempo medido no tendría sentido.
- `ETA["euroc"]` pasa de `None` a 0,080, el valor que da la regla de la sección 5 (commit `b6019fa`).
- Nuevo subcomando `panel`, que lanza las réplicas del panel de una unidad sin usar la referencia (lo mismo que hizo el script auxiliar del desarrollo; ver abajo).
- El análisis añade `by_unit`: recuentos descriptivos por unidad (autorizaciones, daño en las dos ventanas, proxy y ahorros). Sin inferencia y sin tocar P1 a P3 ni las secundarias.

**Orquestación del desarrollo.** Mientras se descargaban las referencias de desarrollo, las réplicas del panel (nominal y 24 perturbadas por configuración) se lanzaron con un script auxiliar que llama a la misma caché de `experiments.phase3.Replays`. Esas réplicas no usan la referencia. Las decisiones se calcularon con `unit` después del recibo de referencias, y las ejecuciones del desenlace solo después del commit de las decisiones. En test se usará el subcomando `panel` en el mismo orden: réplicas del panel, recibo de referencias, decisiones de todas las unidades y su commit, y después el desenlace.
