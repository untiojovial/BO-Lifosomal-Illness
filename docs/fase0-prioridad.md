# Fase 0 · Prioridad bibliográfica y estado del repositorio

Revisión del 1 de diciembre de 2026. Contrasta cada resultado del [informe PRISM-BO](PRISM-BO.pdf) con la literatura más cercana y decide qué puede reivindicar el artículo. El veredicto es provisional: la búsqueda es selectiva y hay textos primarios que no se han podido leer (se indican abajo).

## Veredicto

**Ningún texto leído contiene el Teorema 2 tal como está enunciado, pero casi todas sus piezas son conocidas.** El artículo no puede presentar la matemática del informe como su aportación principal sin más. Se sostiene si la aportación se desplaza a cuatro elementos:

1. la formulación conjunta de identificación parcial del acoplamiento con verificación bajo incertidumbre explorable;
2. el análisis de competitividad de la política (cota inferior 2(h+1) demostrada y cota superior conjeturada con evidencia, ver [teoría](teoria.md#9-competitividad));
3. la familia Π_γ de acoplamientos parcialmente conocidos y su coste de certificación;
4. la calibración del margen frente a la geometría.

**Decisión: continuar con la fase 1 con este reencuadre.**

## Resultado por resultado

| Resultado del informe | Antecedente más cercano | Estado | Qué reivindicar |
|---|---|---|---|
| Prop. 1: el peor daño bajo acoplamiento libre lo atestigua un solo umbral | Cota de Makarov (1982, teoremas 1 y 2), Rüschendorf (1981) y Frank, Nelsen y Schweizer (1987, teorema 3.1), reformulados por Kallus (2022, lema 4) como sup_P P(U−V<δ) = ínf_y [P(U<y+δ) − P(V≤y)] ∧ 1 | **Conocido** | Nada. Citar Makarov y presentar la prueba por König/Birkhoff como versión combinatoria para paneles finitos con desigualdad estricta |
| Forma por estadísticos de orden (nuevo [Lema 2](teoria.md#3-lema-2-estadísticos-de-orden)) | Argumento tipo Hall en grafos de cadena; probablemente folclore | Probablemente conocido | Usarlo como herramienta, sin reivindicarlo |
| Extremos del rectángulo (min R, max R) | Monotonía inmediata | Trivial | — |
| **Teorema 2**: coste mínimo exacto del certificado | El *problema de verificación* de la incertidumbre explorable (Diwan, Hellerstein, Megow y Schlöter, STACS 2026: "dadas de antemano las respuestas de todas las consultas, encontrar un conjunto de consultas de coste mínimo que certifique una solución óptima") y la *prueba más barata* del modelo de información con precio (Charikar et al., STOC 2000) | **No encontrado tal cual.** Verifica un *predicado de decisión* (peor daño ≤ h), no una solución óptima. Con un corte fijo se reduce a elegir los k más baratos, así que la prueba es corta | Forma cerrada y algoritmo O(n log n) para este problema de verificación. Aportación modesta: un revisor de teoría la verá como especialización directa |
| Corolario 3: cota prospectiva | Merino y Soto (ICALP 2019) calculan un conjunto *universal* no adaptativo, válido para toda realización. Nuestra cota toma el mínimo sobre realizaciones: es otra cantidad | Simple | Usarlo como regla de parada e imposibilidad, sin reivindicarlo aparte |
| Prop. 3: una estrategia válida puede necesitar h+1 consultas cuando bastaba 1 | Cota inferior clásica del OR en competitividad frente a la prueba más barata. Con intervalos cerrados ya se sabe que no hay razón constante (Erlebach et al., ESA 2022: "simple lower bound of \|E\|"; Diwan et al.: "crucial to omit closed intervals… otherwise no constant competitive ratio is possible") | **Conocido** como fenómeno | Lo nuevo es la cota inferior **2(h+1)** para toda regla determinista en este predicado ([Teorema 9](teoria.md#9-competitividad)). Que la política la alcance exactamente es todavía una conjetura con evidencia computacional |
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
| Charikar et al. (STOC 2000), Kahan (STOC 1991), Feder et al. (SICOMP 2003), Makarov (1982), Frank, Nelsen y Schweizer (1987) | No leídos: ACM y las editoriales no eran accesibles desde el entorno |

## Estado del repositorio (higiene de la fase 0)

| Punto | Estado |
|---|---|
| Licencias de terceros | Comprobadas en fuentes oficiales. ORB-SLAM3: GPLv3, con versión comercial cerrada bajo contacto con la Universidad de Zaragoza. pyorbslam3 0.1.3: GPL-3.0-or-later (metadatos de PyPI). KITTI: CC BY-NC-SA 3.0 y "academic use only" (cvlibs.net). El espejo de olile11 no declara licencia |
| Licencia propia | **Decidida: GPL-3.0-or-later para todo el repositorio** ([LICENSE](../LICENSE), texto oficial de la GPL versión 3) |
| Nombre del repositorio | **Decidido: PRISM-BO.** GitHub redirige los enlaces al nombre anterior |
| Autoría y `CITATION.cff` | **Decidida: Eduardo Pérez González** ([CITATION.cff](../CITATION.cff)). El informe está firmado por un "Comité" y declara haberse elaborado con subagentes de IA. Antes del envío, el autor debe revisar cada demostración y declarar el uso de IA según la política de la revista |
| `verificar_prism.py` (adjunto al PDF) | Leído, no ejecutado: el entorno bloqueó su ejecución. `prism/` reimplementa y prueba de forma independiente los mismos cálculos (Teorema 2, barrido y composición) |
| Imagen Docker | Aplazada a la fase 2, cuando se monte la infraestructura de ejecuciones |
| Acceso a literatura | La sesión usa ahora un entorno propio del repositorio con arXiv, Dagstuhl, doi.org y cvlibs.net permitidos |
