# Fase 0 · Prioridad bibliográfica y estado del repositorio

Revisión del 1 de diciembre de 2026. Contrasta cada resultado del [informe PRISM-BO](PRISM-BO.pdf) con la literatura más cercana y decide qué puede reivindicar el artículo. El veredicto es provisional: la búsqueda es selectiva y hay textos primarios que no se han podido leer (se indican abajo).

## Veredicto

**Ningún texto leído contiene el Teorema 2 tal como está enunciado, pero casi todas sus piezas son conocidas.** El artículo no puede presentar la matemática del informe como su aportación principal sin más. Se sostiene si la aportación se desplaza a cuatro elementos:

1. la formulación conjunta de identificación parcial del acoplamiento con verificación bajo incertidumbre explorable;
2. el análisis de competitividad de la política. La razón determinista óptima al autorizar es 2(h+1). La regla por rondas la alcanza, pero no está acotada al refutar. La regla de saldos (Proposición 10f) tiene a la vez 2(h+1) al autorizar y 2n al refutar. La regla secuencial alcanza la cota en los dos extremos de h y es 2n-competitiva al refutar. Ver [teoría](teoria.md#9-competitividad). La regla de saldos es una técnica de razón local o primal-dual, así que su prioridad hay que cotejarla;
3. la familia Π_γ de acoplamientos parcialmente conocidos y su coste de certificación;
4. la calibración del margen frente a la geometría.

**Decisión: continuar con la fase 1 con este reencuadre.**

## Antecedente principal: Sui y Tang (2026)

**Actualización del 5 de diciembre de 2026.** Yuhe Sui y Yingzhi Tang, *Certify the Decision, Not Every Score: Exact Top-k Selection from Few Evaluations*, [arXiv:2610.14996](https://arxiv.org/abs/2610.14996) (v1, 10 de octubre de 2026, 32 páginas). Es anterior al informe PRISM-BO (29 de noviembre de 2026) y es **el trabajo publicado más cercano**. Codex lo localizó en la rama `codex/soporte-compartido` a través de un índice. Aquí se cotejó el texto primario: resumen, introducción, secciones 2 a 4, 7.1 y 8.

| Idea | Sui y Tang | PRISM-BO | Consecuencia |
|---|---|---|---|
| Certificar la decisión, no cada valor, con invariancia sobre toda completación compatible | Definición 1: selección top-k por riesgo de cola (Expected Shortfall) | Autorizar o no una transferencia según el peor daño | **Marco ya publicado.** Citarlo en primer plano |
| Prueba de parada de un solo corte, necesaria y suficiente con intervalos cartesianos | Teorema 2: separa claves superiores de seleccionados e inferiores de excluidos; el certificado mínimo suma los presupuestos más baratos de cada fila para cada corte | Lema 1 y Teorema 2: un corte de Makarov/König y los $k$ vértices más baratos | Mismo patrón; el predicado es distinto. Presentar nuestro Teorema 2 como la versión de ese patrón para el daño bajo acoplamiento libre |
| Óptimo retrospectivo calculable | Corolario 3: tiempo polinómico con precios unitarios (ES empírico) | $C^*$ en $O(n\log n)$ con precios no negativos | Nuestro caso es más simple (un átomo por vértice). Ellos señalan que con un escenario por candidato su problema con precios se reduce a verificar un matroide uniforme (Diwan et al.) |
| La predicción decide qué evaluar y nunca autoriza | Proposición 5 y política CAS-PG | Ya en el informe (p. 6) | Marco ya publicado |
| Cota inferior en línea | Proposición 4: $n$ frente a 1 deterministas y $(n+1)/2$ aleatorizadas (OR, búsqueda en intervalos cerrados) | Teorema 9: $2(h+1)$ y $h+\tfrac32$ | Mismo argumento; lo nuestro es el valor exacto para este predicado |
| Garantía competitiva de una regla | Sin razón constante (Proposición 4, apéndice H). Pero el **apéndice C.6 (CAS-PD)** mantiene un testigo universal, sube un peso dual hasta que un elemento queda ajustado y lo compra, con $C_{alg}\le\Gamma_{run}C^*$, donde $\Gamma_{run}$ es el mayor testigo visto en la ejecución y puede llegar a $n$ | Teoremas 10c y 10f: $2(h+1)$ al autorizar, ajustado, y $2n$ al refutar con la misma regla | **La regla de saldos al autorizar es CAS-PD.** Lo propio es que aquí todo testigo minimal por inclusión tiene como mucho $2(h+1)$ vértices, lo que da una razón constante en $h$ e independiente de $n$, ajustada por el Teorema 9; y el análisis del lado de refutar |
| Refutar como problema propio | No aparece como objeto | Proposición 13: refutación mínima como emparejamiento; Proposición 14 | Propio de PRISM |
| Emparejamiento desconocido entre dos brazos | No (filas con información disjunta) | Lema 1, familia $\Pi_\gamma$ y Teorema 8 | Propio de PRISM |
| Aplicación | Selección de algoritmos (ASlib) y planificación energética | SLAM visual con protocolo sellado | Distinta |

**Cotejo con el texto primario (6 de diciembre de 2026).** Se leyó la versión 1 de arXiv:2610.14996. La Proposición 4 (sección 3.3) da $n$ evaluaciones deterministas y $(n+1)/2$ aleatorizadas con $C^\star=1$ en un problema de búsqueda de una sola coordenada. El apéndice C.6 describe CAS-PD con costes positivos y la cota $L_{PD}\le C^\star\le C_{alg}\le\Gamma_{run}L_{PD}$, que sus autores llaman intervalo relativo a la instancia y no razón competitiva. El Teorema 2 ya da certificados de un solo corte. Las atribuciones del artículo coinciden con ese texto.

**Nuevo encuadre de las aportaciones** (revisado el 6 de diciembre de 2026 con el comité interno). El artículo no puede presentar como nuevos el principio "certificar la decisión, no la puntuación", la prueba de un corte, el óptimo retrospectivo, la cota inferior del OR ni la técnica de testigos con razón local. Lo defendible, con su grado de novedad:

1. **Formulación** (nuevo): el daño bajo emparejamiento desconocido como predicado de decisión, con certificado (corte de Makarov/König) y refutación (emparejamiento de coste mínimo de tamaño $h+1$). La refutación como emparejamiento no aparece en los textos revisados.
2. **Razón competitiva constante y ajustada** (especialización): todo testigo de refutación posible minimal por inclusión, y en particular el que da el emparejamiento, tiene como mucho $2(h+1)$ vértices. Con la técnica de testigos y razón local, eso da $2(h+1)$, independiente de $n$, y el Teorema 9 lo ajusta. En CAS-PD el tamaño del testigo depende de la ejecución y puede crecer hasta $n$.
3. **Análisis de los dos desenlaces** (nuevo en este marco): la misma regla está acotada por $2n$ al refutar; `rounds` no lo está (Proposición 10e); la cota inferior al refutar es $2n-h$.
4. **Sensibilidad al emparejamiento** (menor): $\Pi_\gamma$, $\gamma^*$ y el coste exacto por programación dinámica. No se encontró en la literatura de cotas de Fréchet con información parcial (Lux y Papapantoleon y trabajos afines imponen otras restricciones), pero la fórmula del valor es inmediata.
5. **Evidencia en SLAM, también negativa**: el proxy de estabilidad dejó pasar un daño de 0,40 m, y la semilla fija buena parte del emparejamiento.

**Antecedentes añadidos por el comité** (textos abiertos en arXiv; metadatos cotejados):
- **Halldórsson y de Lima**, *Query-Competitive Sorting with Uncertainty*, TCS 867 (2021), [arXiv:2012.09475](https://arxiv.org/abs/2012.09475). Regla de razón local sobre pares testigo, 2-competitiva con costes arbitrarios.
- **Bampis et al.**, ESA 2021, [arXiv:2107.00572](https://arxiv.org/abs/2107.00572). Los conjuntos testigo se combinan con razón local para costes arbitrarios.
- **Gupta, Sabharwal y Sen**, *The Update Complexity of Selection and Related Problems*, [arXiv:1108.5525](https://arxiv.org/abs/1108.5525). Un testigo de tamaño $\le k$ da una razón $k$ (técnica de Bruce et al., 2005). Con intervalos cerrados, la selección no tiene razón acotada.
- **Megow y Schlöter**, IPCO 2023, [arXiv:2211.01097](https://arxiv.org/abs/2211.01097). Recoge la cota $2d$ de Erlebach, Hoffmann y Kammer (2016) para la selección del conjunto más barato con conjuntos de tamaño $d$. Nuestra $2(h+1)$ encaja en esa plantilla con $d=h+1$; hay que leer el original.
- **Zhang y Richardson**, [arXiv:2405.08806](https://arxiv.org/abs/2405.08806). Corrigen afirmaciones de agudeza de las cotas de Makarov con marginales discretas. Hay que citarlos junto al Lema 1.
- **Liu y Mande**, *Instance complexity of Boolean functions*, DMTCS 28:2 (2026), [arXiv:2309.15026](https://arxiv.org/abs/2309.15026).
- **Del mismo género, en 2026:**
  - Bui y Mai, [arXiv:2611.26770](https://arxiv.org/abs/2611.26770): certifican una elección con regla de parada exacta.
  - Kuboyama, [arXiv:2609.18622](https://arxiv.org/abs/2609.18622).
  - Wang et al., [arXiv:2610.24347](https://arxiv.org/abs/2610.24347).

  Ninguno tiene emparejamiento entre brazos ni refutación por emparejamiento.

## Resultado por resultado

| Resultado del informe | Antecedente más cercano | Estado | Qué reivindicar |
|---|---|---|---|
| Prop. 1: el peor daño bajo acoplamiento libre lo atestigua un solo umbral | Cota de Makarov (1982, teoremas 1 y 2), Rüschendorf (1981) y Frank, Nelsen y Schweizer (1987, teorema 3.1), reformulados por Kallus (2022, lema 4) como sup_P P(U−V<δ) = ínf_y [P(U<y+δ) − P(V≤y)] ∧ 1 | **Conocido** | Nada. Citar Makarov y presentar la prueba por König/Birkhoff como versión combinatoria para paneles finitos con desigualdad estricta |
| Forma por estadísticos de orden (nuevo [Lema 2](teoria.md#3-lema-2-estadísticos-de-orden)) | Argumento tipo Hall en grafos de cadena; probablemente folclore | Probablemente conocido | Usarlo como herramienta, sin reivindicarlo |
| Extremos del rectángulo (min R, max R) | Monotonía inmediata | Trivial | — |
| **Teorema 2**: coste mínimo exacto del certificado | El *problema de verificación* de la incertidumbre explorable (Diwan, Hellerstein, Megow y Schlöter, STACS 2026: "dadas de antemano las respuestas de todas las consultas, encontrar un conjunto de consultas de coste mínimo que certifique una solución óptima") y la *prueba más barata* del modelo de información con precio (Charikar et al., STOC 2000) | **No encontrado tal cual.** Verifica un *predicado de decisión* (peor daño ≤ h), no una solución óptima. Con un corte fijo se reduce a elegir los k más baratos, así que la prueba es corta | Forma cerrada y algoritmo O(n log n) para este problema de verificación. Aportación modesta: un revisor de teoría la verá como especialización directa |
| Corolario 3: cota prospectiva | Merino y Soto (ICALP 2019) calculan un conjunto *universal* no adaptativo, válido para toda realización. Nuestra cota toma el mínimo sobre realizaciones: es otra cantidad | Simple | Usarlo como regla de parada e imposibilidad, sin reivindicarlo aparte |
| Prop. 3: una estrategia válida puede necesitar h+1 consultas cuando bastaba 1 | Cota inferior clásica del OR en competitividad frente a la prueba más barata. Con intervalos cerrados ya se sabe que no hay razón constante (Erlebach et al., ESA 2022: "simple lower bound of \|E\|"; Diwan et al.: "crucial to omit closed intervals… otherwise no constant competitive ratio is possible") | **Conocido** como fenómeno | Para este predicado, la cota inferior **2(h+1)** queda igualada por la construcción por rondas. La regla secuencial la alcanza en los extremos de h. La prioridad bibliográfica y el caso secuencial intermedio siguen abiertos. [Teoremas 9 y 10c](teoria.md#9-competitividad) |
| Ec. (4): composición por estratos | Asignación separable por programación dinámica | Estándar | — |
| Límite geométrico (equivalencia observacional) | Argumento conceptual | Correcto | Mantener como motivación del puente calibrado |
| Estimador de auditorías aleatorias y asignación de Neyman (p. 12) | Muestreo en dos fases. *Prediction-powered inference* (Angelopoulos et al., 2023) y *Active Statistical Inference* (Zrnic y Candès, 2024) | Metodología conocida | Aplicación al riesgo de daño, en un segundo artículo |
| Calibración del margen (nueva, [§10](teoria.md#10-puente-calibrado-hacia-la-geometría)) | Learn-then-Test (Angelopoulos et al., 2021) y Conformal Risk Control (2022) | Herramienta conocida | Su uso para convertir un certificado de estabilidad en uno métrico |

## Huecos que el artículo debe cubrir antes del envío

- **Leer los textos primarios que no estaban accesibles**: Charikar et al. (2000), Cicalese y Laber (STOC 2005, ESA 2005, SODA 2006), Kahan (1991), Feder et al. (2003), Erlebach, Hoffmann y Kammer (2016, *cheapest set*), Makarov (1982) y la tesis de Meißner (2018), donde están las cotas inferiores para emparejamientos. Las referencias de esta lista proceden de bibliografías leídas, no de los textos.
- **Buscar si 2(h+1) ya aparece** para funciones umbral con intervalos cerrados. Lo leído hasta ahora en Cicalese, Gagie, Laber y Milanič ([arXiv:1006.4136](https://arxiv.org/abs/1006.4136)) es esto:
  - en funciones booleanas monótonas con precios, la razón extremal óptima es $\max\{k(f),l(f)\}$, los tamaños máximos de certificado positivo y negativo mínimos;
  - nuestro problema no es booleano, porque cada consulta revela un real que decide a la vez muchos umbrales;
  - aun así, las cifras encajan con esa estructura: 2(h+1) es el tamaño máximo de una refutación mínima y 2n el de un certificado ([teoría, §9](teoria.md#9-competitividad)).

  Falta leer Cicalese y Milanič, *Competitive evaluation of threshold functions in the priced information model* (Annals of Operations Research, 2011), que trata las funciones umbral.
- **Buscar antecedentes de la familia Π_γ** en la literatura de cotas de Fréchet con información parcial de dependencia ("improved Fréchet–Hoeffding bounds"). No se ha revisado todavía.
- **Concretar el contraste con Fontan et al. (2024)**, que proponen GTF-ATE y lo prueban con GLOMAP, COLMAP y DROID-SLAM. La pérdida del piloto se inspira en su idea pero no la reproduce.

## Qué se leyó y cómo

Se leyeron completos el resumen, la introducción, el trabajo relacionado y la bibliografía de los textos marcados con ✓. Las demostraciones no se revisaron.

| Texto | Acceso |
|---|---|
| Diwan, Hellerstein, Megow y Schlöter, *Optimal Verification of a Minimum-Weight Basis in an Uncertainty Matroid*, STACS 2026 ([arXiv:2512.17116](https://arxiv.org/abs/2512.17116)) | ✓ |
| Merino y Soto, *The Minimum Cost Query Problem on Matroids with Uncertainty Areas*, ICALP 2019 ([arXiv:1904.11668](https://arxiv.org/abs/1904.11668)) | ✓ (resumen e introducción) |
| Dürr, Merino, Soto y Verschae, *Set Selection with Uncertain Weights: Non-Adaptive Queries and Thresholds* ([arXiv:2404.17214](https://arxiv.org/abs/2404.17214)). Su NP-dificultad para emparejamiento bipartito se refiere a pesos en aristas y emparejamiento perfecto de peso mínimo, no a nuestro grafo umbral | ✓ (resumen) |
| Erlebach, de Lima, Megow y Schlöter, *Learning-Augmented Query Policies for Minimum Spanning Tree with Uncertainty*, ESA 2022 ([arXiv:2206.15201](https://arxiv.org/abs/2206.15201)) | ✓ (secciones 1–2) |
| Blanc, Lange y Tan, *Query Strategies for Priced Information, Revisited* ([arXiv:2010.11381](https://arxiv.org/abs/2010.11381)). Es la fuente secundaria del modelo de Charikar et al. | ✓ |
| Kallus, *What's the Harm?*, NeurIPS 2022 ([arXiv:2205.10327](https://arxiv.org/abs/2205.10327)). Es la fuente de la forma exacta de la cota de Makarov y de las referencias clásicas | ✓ (secciones 1, 7 y apéndice A.3) |
| Fontan, Civera, Fischer y Milford, *Look Ma, No Ground Truth!* ([arXiv:2412.01116](https://arxiv.org/abs/2412.01116)) | ✓ (resumen) |
| Cicalese, Gagie, Laber y Milanič, *Competitive Boolean Function Evaluation: Beyond Monotonicity, and the Symmetric Case* ([arXiv:1006.4136](https://arxiv.org/abs/1006.4136)). Es la fuente del resultado $\gamma(f)=\max\{k(f),l(f)\}$ para funciones monótonas | ✓ (resumen e introducción) |
| Gkenosis et al., ESA 2018 ([arXiv:1806.10660](https://arxiv.org/abs/1806.10660)) y Bampis et al., ESA 2021 ([arXiv:2107.00572](https://arxiv.org/abs/2107.00572)) | Descargados, sin leer en detalle: son de coste esperado, no de peor caso |
| Charikar et al. (STOC 2000), Kahan (STOC 1991), Feder et al. (SICOMP 2003), Makarov (1982), Frank, Nelsen y Schweizer (1987) | No leídos: ACM, Elsevier, SIAM y las páginas de los autores no son accesibles desde el entorno (6 de diciembre de 2026: siguen bloqueados). Metadatos (páginas, DOI) cotejados en Crossref. El artículo solo les atribuye lo que confirman fuentes secundarias leídas: el modelo de Charikar et al., por Blanc, Lange y Tan §1.4 ("compares, for each possible input x, the cost incurred by S on x to the cost of the cheapest proof"); que Kahan inició la incertidumbre explorable en selección y Feder et al. siguieron con la mediana, por Erlebach et al. 2022 §1.1. El argumento del OR del Teorema 9 ya no se atribuye a Charikar et al.: se presenta como propio, dentro de su marco |

## Contraste bibliográfico de la fase 2

**Veredicto provisional.** La garantía que podemos demostrar es algorítmica. En el modelo de filas de PRISM, una ronda compra un certificado optimista completo. Toda ronda debe tocar un vértice nuevo de un mismo testigo de rechazo elegido antes de la última ronda. Ese testigo tiene a lo sumo $2(h+1)$ extremos. El argumento usa certificados incompatibles y su tamaño. Puede tener un antecedente más general que el de las funciones umbral. La publicación debería reivindicar, como máximo, la especialización demostrada al panel y el cálculo de las consultas de cada ronda hasta completar la comparación primaria. [Teoremas 9, 10b y 10c](teoria.md#9-competitividad)

| Obra solicitada | Comparación que se puede hacer | Comprobación pendiente en la fuente primaria |
|---|---|---|
| Cicalese y Milanič, *Competitive evaluation of threshold functions in the priced information model* | Para un corte fijo se cuentan indicadores de umbral. En PRISM el certificado elige el corte y una consulta real resuelve a la vez todos los indicadores de su fila. | Localizar el teorema, su dominio de consultas, su adversario y si la cota unilateral $2(h+1)$ se deduce conservando precios. [DOI](https://doi.org/10.1007/s10479-009-0622-4) |
| Cicalese y Laber, STOC/ESA 2005, SODA 2006 y JACM 2011 | La caracterización booleana recogida en la fase 0 explica por qué importa la cardinalidad de los certificados. Codificar una respuesta real con varios bits cambia el coste si cada bit exige una consulta separada. Nuestra prueba por rondas funciona con la consulta real de coste único. | Verificar en cada versión el dominio de respuestas, el programa lineal y si admite adquirir todos los indicadores de un vértice al precio de una consulta. [Fuente relacionada de los autores](https://arxiv.org/abs/1006.4136) |
| Charikar et al., *Query strategies for priced information* | La cota del OR de $m$ bits se reconstruye directamente al fijar todos los bits a cero hasta la última consulta y darle valor uno. Con precios unitarios el algoritmo gasta $m$ y la prueba óptima cuesta uno. El Teorema 9 realiza esta reducción con $m=2(h+1)$. | Verificar sus definiciones exactas y dónde enuncian la cota. La revisión de Blanc, Lange y Tan ([arXiv:2010.11381](https://arxiv.org/abs/2010.11381)) describe el modelo, pero no sustituye al original. |
| Kahan (STOC 1991) y Feder et al. (SICOMP 2003) | PRISM decide si dos listas de estadísticas de orden satisfacen juntas las desigualdades del Lema 2, con un único precio por fila revelada. Para trasladar un resultado sobre selección hay que identificar la salida exigida, los empates y el certificado para esta decisión. | Comprobar si algún enunciado cubre el predicado de dos colecciones con desigualdad estricta y costes por consulta. |
| Erlebach, Hoffmann y Kammer (TCS 2016) y tesis de Meißner (TU Berlin 2018) | Aquí la incertidumbre está en vértices. Después de fijar sus valores, el peso de una arista es el coste de forzar esa comparación. El problema que resulta es un emparejamiento de cardinalidad prescrita y coste mínimo. | Contrastar dominio de incertidumbre, objeto que verifica el algoritmo y adversario de la cota inferior en ambos textos. |
| Lux y Papapantoleon, cotas de Fréchet–Hoeffding con información adicional | Al restar $(1-\gamma)I/n$ queda una matriz no negativa con marginales $\gamma/n$. Para $\gamma>0$, dividir por $\gamma$ recupera un acoplamiento libre. Nuestra condición impone un mínimo en cada celda diagonal. Una sola restricción sobre la suma de esas celdas admite otras matrices. | Verificar si las restricciones puntuales del artículo incluyen exactamente este mínimo de masa por celda y si extraen la misma fórmula. |

Las consultas a editoriales y archivos abiertos de arXiv, Dagstuhl y universidades devolvieron HTTP 403 del proxy de esta sesión. No se obtuvieron los textos íntegros requeridos para citar páginas o teoremas. Se retiraron los enlaces a perfiles de GitHub atribuidos a autores, porque no se pudo confirmar su identidad y no son fuentes. Las comparaciones de la tabla son deducciones del modelo PRISM. La prioridad continúa abierta en los seis grupos de fuentes.

## Configuración de algoritmos y selección por simulación (6 de diciembre de 2026)

Faltaba situar la auditoría frente a dos líneas que también gastan ejecuciones solo donde una comparación sigue abierta.

| Línea | Fuente cotejada | Qué hacen | Diferencia con PRISM |
|---|---|---|---|
| Racing para configurar algoritmos | López-Ibáñez et al., *irace*, Oper. Res. Perspect. 3 (2016), metadatos en Crossref | Carreras iteradas que descartan configuraciones con pruebas estadísticas | Garantía estadística bajo muestreo de instancias; el emparejamiento por instancia se conoce |
| Ranking and selection (R&S) | Kim y Nelson, TOMACS 2001; Nelson y Matejcik, Manag. Sci. 1995 (metadatos en Crossref); revisión de Hong, Fan y Luo, arXiv:2008.00249, leída en §3 | Procedimientos de zona de indiferencia secuenciales. Los números aleatorios comunes "introducen una correlación positiva" que reduce la varianza de la diferencia emparejada | Necesitan conocer el emparejamiento (números comunes) o la independencia; PRISM certifica para todo acoplamiento admisible |
| Configuración con garantías de tiempo | Weisz, György y Szepesvári, LeapsAndBounds (ICML 2018, arXiv:1807.00755); Kleinberg, Leyton-Brown, Lucier y Graham (arXiv:1902.05454); resúmenes leídos | Cotas sobre el tiempo de ejecución con capping y "procrastinación estructurada" | Garantías en esperanza o con alta probabilidad sobre una distribución de instancias; PRISM da un certificado determinista de un panel fijo y analiza su coste de forma competitiva |

**Veredicto.** Ninguna de estas líneas trata el acoplamiento desconocido entre las ejecuciones de dos brazos. El artículo las cita en un párrafo de trabajo relacionado, sin reclamar prioridad sobre la idea de gastar ejecuciones solo donde la decisión sigue abierta, que es común a todas.

## Estado del repositorio (higiene de la fase 0)

| Punto | Estado |
|---|---|
| Licencias de terceros | Comprobadas en fuentes oficiales. ORB-SLAM3: GPLv3, con versión comercial cerrada bajo contacto con la Universidad de Zaragoza. pyorbslam3 0.1.3: GPL-3.0-or-later (metadatos de PyPI). KITTI: CC BY-NC-SA 3.0 y "academic use only" (cvlibs.net). El espejo de olile11 no declara licencia |
| Licencia propia | **Decidida: GPL-3.0-or-later para todo el repositorio** ([LICENSE](../LICENSE), texto oficial de la GPL versión 3) |
| Nombre del repositorio | **PRISM-BO**, decidido por el autor y aplicado en GitHub el 7 de diciembre de 2026: <https://github.com/untiojovial/PRISM-BO>. La URL antigua, `untiojovial/BO-Lifosomal-Illness`, redirige al nombre nuevo; los documentos congelados la conservan |
| Autoría y `CITATION.cff` | **Decidida: Eduardo Pérez González** ([CITATION.cff](../CITATION.cff)). El informe está firmado por un "Comité" y declara haberse elaborado con subagentes de IA. Antes del envío, el autor debe revisar cada demostración y declarar el uso de IA según la política de la revista |
| `verificar_prism.py` (adjunto al PDF) | Extraído con `pdfdetach -save 1` y ejecutado con `python -I`. Coincide con la tabla de la página 8 en aceptables (110/120, 4/120, 0/120), en las cinco medias de los dos grupos con aceptables (12,39 / 16,30 / 24,33 / 33,06 / 59,85 y 21,50 / 30,75 / 42,75 / 56,00 / 58,00) y en el coste medio de corte entre los no aceptables de cada grupo (26,20 / 10,92 / 0,23). [Salida íntegra](../results/fase1/verificar_prism.txt) |
| Imagen Docker | Construida y probada en fase 2 con Python 3.12 y GL/EGL. [Reproducción](resultados-fase2.md#reproducción) |
| Acceso a literatura | El acceso efectivo de la sesión de fase 2 y los materiales localizados se detallan en el contraste bibliográfico anterior |
