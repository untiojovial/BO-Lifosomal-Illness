# Verificación previa al registro: ¿queda alguna decisión metodológica abierta?

**Fecha:** 6 de diciembre de 2026.
**Objeto:** commit registrado `c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8`, junto con los anexos D6 (`7d76ac7`) y D7 (`73a2e5e`).
**Resultado:** no queda ninguna decisión metodológica abierta. Lo que el texto sellado no resolvía se cierra en la D7, antes de que exista ningún dato de test. Las comprobaciones automáticas del montaje del paquete están en `comprobaciones.txt`.

## 1. Cada elemento del estudio y dónde queda fijado

| Elemento | Valor | Dónde está fijado |
|---|---|---|
| Hipótesis confirmatoria | P2: H0 E[D] ≤ 0,10 frente a H1 E[D] > 0,10, unilateral, α = 0,05 | Protocolo §1; `THRESHOLD` en `phase3_analysis.py` |
| Métrica principal | D = (coste del panel completo − coste de `cuts`) / coste del panel completo, en segundos de pared en frío | Protocolo §1 y §6; `replay_panel` |
| Prueba | Cota inferior BCa unilateral al 95 % > 0,10; bootstrap por unidad, 10.000 remuestras, semilla 20261206 | Protocolo §1; `BOOT_SEED`, `BOOT_RESAMPLES`, `bca`, `p2` |
| Cota BCa no calculable | No se rechaza H0 | **D7.1** (coincide con el código) |
| P1 | Autoriza y daña; cota Clopper–Pearson unilateral al 95 %; descriptiva | Protocolo §1 y §8; `p1` |
| Daño | ΔATE > η, o caída de cobertura > 0,05 | Protocolo §5; `harmful`, `COVERAGE_DROP` |
| η para test | KITTI 0,20 m; TUM 0,010 m (duplicada); Open3D TUM 0,005 m | Regla de ruido sellada (§5); `results/fase3/eta.json` y `open3d/eta.json` |
| Geometría indefinida | Menos de 6 fotogramas comunes: cuenta como daño si la cobertura cae más de 5 puntos; si no, indefinida, sin salir del denominador | Código de `compare` y `harmful`; D5 (se informa además la cota con geometría definida) |
| Criterio relativo | ΔATE/ATE_local > 10 %, informado junto a P1 | Protocolo §5; D5 |
| Partición | 22 unidades de test para P2 y 16 con referencia para P1; desarrollo y fuente fijados | `results/fase3/units.json` (commit `d18185b`) |
| Ventanas, configuraciones, perturbaciones y semillas | [0,300), [300,600), [600,900); 3 × 2 configuraciones; semillas 73, 5000+10i+k, 137 | Protocolo §3 y §4; constantes de `phase3_study.py` |
| Búsqueda y par de control | AdaptiveTransfer 80013bcb, inicio (1500, 12), dos consultas EI; control (900, 28) frente a (2100, 12) | Protocolo §3; `CONTROL` |
| Panel | n = 8, K = 3, h = 2, ε = 0,03 por átomo, intervalo [0, 1000] | Protocolo §4 y §5; `N`, `K`, `H`, `EPS`, `WIDTH` |
| Reglas y precios | `cuts` primaria; precio = media de segundos obligatorios de la configuración en el panel | Protocolo §6 |
| Fallos | Hasta 2 repeticiones y después pérdida 1000; tiempo límite 900 s; segundos contados según el código | Protocolo §6; `Replays.get`; **D7.2** |
| Exclusiones y referencias no disponibles | Solo por datos inobtenibles o no elegibles, sin sustitución; sin referencia, la unidad sale solo de P1 | **D7.2** |
| Orquestación y entorno | 2 unidades ORB a la vez (Open3D, 3); un hilo BLAS/OMP; mismas versiones y tipo de máquina | **D7.3** |
| Carpetas de salida y comandos | `results/fase4` y `results/fase4/open3d` | **D7.4**; README |
| Versión del código | `c81b963` más la puerta `b1ec92c` | **D7.5**; comprobado en `comprobaciones.txt` |
| Alcance de P1 y P2 | Solo ORB-SLAM3; Open3D es exploratorio | **D7.6**; protocolo §3 y D4 |
| Sensibilidades | Grupo de lugar, ejecuciones, excluir conjunto, h ∈ {1,3}, n = 4, ε, η × 0,5 y × 1,5 | Protocolo §5 y §8; `analyse` (`H_GRID`, `N_SENS`, `EPS_GRID`, `ETA_FACTORS`) |
| Agregación por grupo de lugar | Media por grupo y el mismo bootstrap; en KITTI cada secuencia es un grupo | `analyse`; `units.json` |
| Transferencias buenas rechazadas | Sobre todas las unidades con referencia y, además, solo sobre las de geometría definida | `p1`; **D7.7** |
| Anchura conformal | Exploratoria; nunca interviene en una decisión | Protocolo §4; **D7.8** |
| Multiplicidad | Una sola prueba confirmatoria; sin corrección | **D7.9** |
| Orden | Registro → decisiones de test en un commit → referencias → análisis | Protocolo §7; puerta `b1ec92c`; comprobación de `references` |
| Tamaño y parada | Muestra fija de 22; sin análisis intermedios ni unidades nuevas | Protocolo §2 |
| Revista de destino | Regla fijada antes del test | **D6** |

## 2. Decisiones abiertas que se encontraron y cómo se cierran

La revisión encontró ocho puntos que el texto sellado no resolvía de forma explícita. Todos se cierran en la D7 (`73a2e5e`), antes de cualquier dato de test:

1. qué pasa si la cota BCa no se puede calcular;
2. cuándo se excluye una unidad y qué pasa si falta una referencia;
3. con qué paralelismo y en qué entorno se miden los segundos;
4. en qué carpetas se escribe el test de cada backend;
5. qué versión exacta del código ejecuta el test;
6. si Open3D entra en P1 y P2 (no entra);
7. sobre qué denominador se informa la tasa de buenas rechazadas;
8. el estado de la anchura conformal y de la multiplicidad.

Donde el código de `c81b963` ya decidía, la D7 se limita a describir lo que hace. Ninguna aclaración cambia hipótesis, métricas, márgenes ni criterios de éxito.

## 3. Hallazgos del registro que se corrigen en el paquete

- **Fichero inexistente.** `docs/osf/preregistration.md` de `c81b963` remite a `docs/osf/cierre-desarrollo.txt`, que no existe en ese commit (se añadió después, en `2a2a271`). Los textos de OSF del paquete escriben el hash completo, así que no dependen de ese fichero.
- **Matiz sobre los archivos públicos.** No se ha extraído, escrito ni leído ninguna referencia de test. Sin embargo:
  - el zip de poses de KITTI contiene 00–10 y se trajo a memoria para extraer solo las de desarrollo;
  - los tgz de TUM incluyen `groundtruth.txt`, que el cargador salta.

  Los textos de OSF lo declaran, en *Additional blinding* y en *Explanation of foreknowledge*, y se anota en la D7.
- **Erratas del informe de desarrollo.** Son descriptivas y están en `07_development_report/ERRATAS.md`.

## 4. Comprobaciones hechas

| Comprobación | Resultado |
|---|---|
| SHA-256 de `docs/protocolo-v2.md` en `c81b963` y en `e467e46` frente a `sello.txt` | Iguales: `1ffd95f3…cf1058f` |
| `c81b963` publicado en GitHub y repositorio público | Sí (API de GitHub) |
| Orden de commits: sellado → sorteo → cierre → puerta → D6 → D7 | Correcto |
| `phase3.py`, `phase3_analysis.py`, `prism/` y `pilot/` sin cambios desde `c81b963` | Sin cambios |
| Cambios en `phase3_study.py` desde `c81b963` | Solo la puerta de registro (`b1ec92c`) |
| Datos de test | No existe `results/fase4/`. Los replays son solo de 00 y de unidades de desarrollo. Las referencias locales son solo de desarrollo. En los datos TUM locales no hay `groundtruth.txt` |
| Pruebas (`python -m unittest discover -s tests -v`) | 66 pruebas correctas; ninguna se salta |
| `pilot.report` reproduce los CSV del piloto | Sí, byte a byte |
| Instantánea `git archive` de `c81b963` | Sin imágenes ni trayectorias de referencia (lista en `comprobaciones.txt`) |

## 5. Pendiente, sin ser una decisión metodológica

1. **Registro en OSF**, por el autor, con este paquete.
2. **Fichero `docs/osf/registro.txt`.** Guardar en él el enlace o DOI del registro y hacer commit. Hasta entonces, el código se niega a ejecutar el test.
3. **Accesibilidad de `c81b963`.** Conviene mantenerlo accesible a largo plazo, avanzando `main` o creando una etiqueta (por ejemplo, `prereg-v2`). Hoy solo lo contiene la rama de trabajo. La instantánea subida a OSF lo protege de todos modos.
4. **Revistas (D6).** Del autor y sin efecto en el estudio: comprobar el cuartil, las tasas de publicación en abierto y la política de cada revista sobre el uso de IA.

## 6. Lo que no se ha hecho

No se ha ejecutado la fase confirmatoria:

- no se ha lanzado ninguna ejecución de ORB-SLAM3 ni de Open3D sobre unidades de test;
- no se ha escrito ninguna decisión de test;
- no se ha extraído ninguna referencia de test.
