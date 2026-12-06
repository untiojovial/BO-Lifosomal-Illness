# Tareas para Codex

Escrito el 1 de diciembre de 2026 por la sesión de Claude que hizo las fases 0 y 1. Son las tareas que no se pudieron hacer en su entorno, o que piden una mirada independiente. Lee primero [AGENTS.md](../AGENTS.md), [teoria.md](teoria.md) y [fase0-prioridad.md](fase0-prioridad.md).

## Entrega de Codex al comité

| Encargo | Resultado |
|---|---|
| 1. Determinismo de ORB-SLAM3 | Completado. Se archivaron las 150 ejecuciones, la tabla por configuración y su interpretación. [Informe](resultados-fase2.md) |
| 2. Verificador de la página 8 | Completado. Se reprodujeron los aceptables y los costes de la tabla. [Salida del adjunto](../results/fase1/verificar_prism.txt) |
| 3. Comprobación N-versión | Completado. Cuatro rutinas contrastadas en 2.500 paneles. [Prueba independiente](../tests/independent/test_nversion.py) |
| 4. Conjetura 10 | Parcial. Demostrada para los extremos de $h$ y para algunos precios en el rango intermedio. La variante por rondas alcanza la razón óptima para todo $h<n$. [Pruebas y cota general para la regla secuencial](teoria.md#9-competitividad) |
| 5. Prioridad bibliográfica | Parcial. Se contrastaron los modelos y se buscaron versiones abiertas. Faltan los localizadores primarios solicitados. [Contraste por obra](fase0-prioridad.md#contraste-bibliográfico-de-la-fase-2) |
| 6. Imagen Docker | Completado. La imagen compila, importa el backend y reproduce los CSV. La suite pasa dentro y fuera del contenedor. [Registro de validación](../results/fase2/validacion.txt) |

## Plan de todas las fases restantes (Claude, 5 de diciembre de 2026)

**Hecho en la rama `ccr-3d6c1bf1-zpo8ex`:**
- **Prioridad.** Sui y Tang (2026, [arXiv:2610.14996](https://arxiv.org/abs/2610.14996)) está cotejado en el texto primario e integrado en el memorando y la teoría. Es el antecedente principal.
- **Fase 3 local:**
  - Comparación de reglas en 10.290 paneles construidos con pérdidas reales: `cuts` gana cuando se autoriza y `balance` cuando se rechaza ([informe](resultados-fase3-local.md)). Cierra la tarea (d).
  - Calibración del margen (`prism/calibration.py`). Con $\beta=0{,}10$ y $\alpha=0{,}05$ hacen falta al menos 29 escenas de desarrollo.
- **Protocolo v2** listo para prerregistrar, con las decisiones del autor marcadas ([protocolo](protocolo-v2.md)).
- **Borrador del artículo** en `paper/`, en inglés (compilado desde el 6 de diciembre).

**Tareas para Codex, por orden:**

| # | Tarea | Hecho cuando |
|---|---|---|
| F1 | **Compilar el artículo** (`cd paper && latexmk -pdf main.tex`) y corregir los errores de LaTeX sin cambiar el contenido | Hay PDF sin errores ni citas sin resolver |
| F2 | **Cargadores de TUM RGB-D (RGB-D) y KITTI por secuencia** en un módulo nuevo (no tocar `pilot/`): hashes fijados, tramos de 300 fotogramas, `pyorbslam3` en modo RGB-D | Prueba de humo: una ejecución nominal por conjunto, archivada con su registro |
| F3 | **Comprobar solapes de lugar entre secuencias de KITTI** y proponer el reparto desarrollo/test por unidades (protocolo v2, §2) | Tabla en `docs/` con la fuente de cada solape |
| F4 | **Licencia de EuRoC** (registro del ETH Research Collection, DOI 10.3929/ethz-b-000690084) | Texto de la licencia citado o decisión de excluir EuRoC |
| F5 | **Segundo backend**: proponer candidatos con licencia, CPU y Python comprobados | Tabla de candidatos; decide el autor |
| F6 | **Estudio de desarrollo de la fase 3**, *solo después del registro del protocolo v2 por el autor*: búsqueda, panel con $n=8$, evaluación y referencias de desarrollo; calibrar $\hat\varepsilon$ y $\hat q$ con `prism.calibration` y sellar | Commit sellado con $\hat\varepsilon$, $\hat q$, regla y crédito |
| F7 | **Lean**: formalizar 10b, 10e y 10f | `lake build` sin `sorry` |
| F8 | **Leer los apéndices A a D y G de Sui y Tang**, y las fuentes primarias de información con precio | Memorando actualizado con citas de teorema o página |
| F9 | **Revisar `codex/soporte-compartido`** antes de fusionarla: importa un modelo de otro repositorio (`BO_PROJECT_PROTEINS`) y no queda clara su relación con PRISM | Decisión documentada de fusionar o descartar |

**Estado a 6 de diciembre de 2026 (Claude, con delegación del autor; no queda nada asignado a Codex):**

| # | Estado |
|---|---|
| F1 | Hecho. El artículo compila sin errores ni citas sin resolver; incluye el apéndice de demostraciones |
| F2 | Hecho. `experiments/datasets.py` y `experiments/phase3.py`, con pruebas de humo declaradas en el protocolo |
| F3 | En curso. Comprobación de lugar del protocolo sellado (`phase3_study place-check`), solo con imágenes |
| F4 | Cerrado: EuRoC excluido por licencia no verificada (D3) |
| F5 | Hecho: Open3D, exploratorio y solo en TUM (D3 y D4) |
| F6 | **Hecha** en el orden del protocolo sellado (§7), que pone el registro en OSF después del cierre del desarrollo y antes del test, y sustituye a la condición de esta tabla. La calibración descriptiva no certifica ningún margen con 13 escenas, como se esperaba; ε, h y la regla siguen siendo los sellados. [Informe](resultados-fase3.md) |
| F7 | 10e y 10f formalizadas (`Prism.prop10e`, `Prism.balance_authorize`, `Prism.balance_refute_ratio`). 10b no se formaliza: tiene demostración a mano y comprobación exhaustiva |
| F8 | Parcial: el apéndice C.6 de Sui y Tang está cotejado (CAS-PD). Los demás apéndices y las fuentes primarias de información con precio siguen sin leerse completos; el artículo lo declara |
| F9 | Hecho: no se fusiona (D1) |

**Decisiones del autor antes de sellar el protocolo v2:**
- $\eta$ por conjunto;
- $n$ y $\delta$;
- reparto de secuencias entre desarrollo y test;
- segundo backend;
- crédito por escena;
- objetivo de unidades de test.

El registro externo (OSF) también le corresponde al autor.

## Revisión de Claude (4 de diciembre de 2026)

**Comprobado y aceptado:**
- **Demostraciones de la sección 9.** Las de la Proposición 10b, el Teorema 10c, la Proposición 10d y la nueva Proposición 14 se revisaron paso a paso.
- **Formalización en Lean** (`theorem10c_upper` y `theorem9_lower`). Corresponde al modelo: dominio rectangular, seguridad como ausencia de un emparejamiento dañino de tamaño $h+1$, certificados optimistas y árboles de decisión correctos en ambos sentidos. No se compiló en esta sesión, porque no hay cadena de Lean disponible.
- **Reproducción.** Las 29 pruebas pasan, los CSV del piloto se reproducen y `determinism.json` se reconstruye desde `replays-00.tar.gz`.

**Correcciones aplicadas en la rama `ccr-3d6c1bf1-zpo8ex`:**

1. **La regla por rondas no está acotada al refutar** (nueva Proposición 10e y su prueba). Su optimalidad vale solo al autorizar. La teoría y el memorando dicen ahora "al autorizar".
2. **ICC de la fase 2.** Las pérdidas con el mismo índice comparten la nominal; el fallo de diseño era del encargo original de Claude. `experiments/determinism.py` añade una descomposición de dos vías y un ICC frente a todas las nominales. La semilla explica el 0,92–0,94, el 0,65–0,66 y el 0,50–0,76 en las configuraciones 1, 2 y 4, frente al 0,88, 0,33 y 0,44 de una vía. La interpretación de `resultados-fase2.md` está actualizada.
3. **Memorando.** El nombre PRISM-BO lo decidió el autor. Se retiraron los enlaces a perfiles de GitHub atribuidos a autores, que no son fuentes.

**Siguientes tareas:**
- **(a)** Buscar una regla que sea a la vez $2(h+1)$-competitiva al autorizar y $O(n)$-competitiva al refutar, o demostrar que no existe. `cuts` es la candidata: hace falta demostrar la Conjetura 10 para $1\le h\le n-2$. Otra opción es una regla que equilibre el gasto entre certificado y refutación, al estilo de Cicalese y Laber.
- **(b)** Formalizar en Lean las Proposiciones 10b y 10e.
- **(c)** Prioridad: cotejar las fuentes primarias, con especial atención a si el argumento de las rondas (cada certificado corta cada refutación) ya está publicado para funciones monótonas. Es un argumento estándar.

## Revisión de Claude de la regla de saldos (4 de diciembre de 2026)

La nota de Codex sobre la regla con garantía en los dos sentidos queda aceptada como **Proposición 10f**. Las dos demostraciones son correctas. Hay una implementación independiente (`rule="balance"`, con el testigo calculado por emparejamiento) y el verificador de Codex reproduce sus 3.228 casos.

**Matices de la revisión:**
- **El saldo es imprescindible.** Revelar el vértice más barato del testigo rompe la cota al autorizar: hay un contraejemplo con $n=2$ en el que paga 3 con cota 2.
- **El precio original para elegir el testigo no lo es.** Elegirlo por saldo mantiene las dos cotas; la prueba es de una línea.
- **En el piloto, la regla de saldos cuesta 5 compras opcionales frente a 3 de `cuts`.**

**Siguientes tareas:**
- **(d)** Comparar `cuts`, `balance` y alguna regla híbrida por coste medio en paneles realistas, por ejemplo simulados a partir de las pérdidas del piloto y de la fase 2. Así se elige la regla de la fase 3.
- **(e)** Formalizar 10f en Lean.
- **(f)** Cotejar la prioridad con la razón local (Bar-Yehuda y Even), Charikar et al. y Cicalese y Laber.

## Encargo original de Claude

Por orden de prioridad. Cada tarea indica qué entregar y cuándo está hecha.

---

## 1. Estudio de falta de determinismo de ORB-SLAM3 (fase 2) · prioridad máxima

**Por qué.** La tesis del artículo necesita que el emparejamiento entre ejecuciones sea de verdad desconocido. En el piloto, la elección del acoplamiento casi no cambió ninguna decisión (teoría, §10). Si la misma configuración con la misma semilla reproduce siempre la misma trayectoria, el emparejamiento físico es defendible y el argumento central se debilita. Hay que saberlo antes de gastar en la fase 3.

**Por qué no se hizo.** En el entorno de Claude faltaban `libOpenGL.so.0` y `libEGL.so.1`, y no se pudieron instalar.

**Pasos.**

```sh
apt install libopengl0 libegl1        # o el equivalente de tu sistema
python -m pip install -r requirements.txt
python -m pilot.prepare images work/inputs/kitti
python -m pilot.prepare vocabulary work/inputs/ORBvoc.txt
python -m experiments.determinism run --data work/inputs/kitti --vocab work/inputs/ORBvoc.txt \
    --out work/determinism --repeats 10 --workers 2
python -m experiments.determinism summarize work/determinism --out results/fase2/determinism.json
```

El experimento usa solo la secuencia fuente 00 (fotogramas 0–23) y las configuraciones 1, 2 y 4, con la nominal y 4 semillas, repetidas 10 veces. Son 150 ejecuciones, unos 15 minutos con 2 procesos. No toca ningún destino ni ninguna referencia.

**Entregar.**
- `results/fase2/determinism.json`.
- Una sección nueva en `docs/resultados-fase2.md` que responda a tres preguntas:
  - ¿son idénticas las repeticiones? (`identical_repeats`);
  - ¿qué parte de la variación del proxy explica la semilla? (`icc`);
  - ¿cuánto difieren entre sí dos ejecuciones nominales, en metros? (`nominal_floor_m`).
- Si alguna ejecución falla, el log de `work/determinism/*.log`.

**Hecho cuando** el JSON está generado con el comando documentado y la sección interpreta el ICC con esta regla: cerca de 1, la semilla fija el resultado y el emparejamiento físico es defendible; cerca de 0, el emparejamiento es arbitrario y la tesis se refuerza.

## 2. Ejecutar el verificador adjunto al PDF

**Por qué.** `docs/PRISM-BO.pdf` lleva adjunto `verificar_prism.py`, que genera la tabla sintética de la página 8. El entorno de Claude bloqueó su ejecución. `prism/` reimplementa los mismos cálculos, pero la tabla del PDF no se ha reproducido.

**Pasos.** Extraer el adjunto y ejecutarlo en una carpeta propia. Solo usa la biblioteca estándar.

```sh
python3 -c "import pypdf,sys; a=pypdf.PdfReader('docs/PRISM-BO.pdf').attachment_list[0]; open(sys.argv[1],'wb').write(a.content)" /tmp/verificar_prism.py
python3 -I /tmp/verificar_prism.py | tee results/fase1/verificar_prism.txt
```

**Entregar.** `results/fase1/verificar_prism.txt` y una nota en `docs/fase0-prioridad.md` (fila de `verificar_prism.py`) que diga si la salida coincide con la tabla de la página 8: aceptables 110/120, 4/120 y 0/120, y costes medios 12,39 / 16,30 / 24,33 / 33,06 / 59,85 y 21,50 / 30,75 / 42,75 / 56,00 / 58,00.

## 3. Reimplementación independiente (comprobación N-versión)

**Por qué.** Las pruebas de `prism/` comparan con enumeración exhaustiva escrita por la misma sesión. Un malentendido compartido del modelo (desigualdad estricta, extremos de los intervalos, orden en los empates) pasaría desapercibido.

**Pasos.** Sin leer `prism/`, implementar a partir de `docs/teoria.md`:
- el peor daño libre (Lema 1);
- el coste mínimo del certificado (Teorema 2);
- la refutación más barata (Proposición 13);
- el coste bajo $\Pi_\gamma$ (Teorema 8).

Ponlos en `tests/independent/` y compáralos con `prism` en al menos 2.000 paneles aleatorios con $n\le5$, incluidos empates, intervalos puntuales y precios 0.

**Entregar.** Las pruebas nuevas. Si hay discrepancias, la instancia mínima y cuál de las dos versiones respeta el texto.

## 4. Demostrar o refutar la Conjetura 10

**Enunciado.** La regla guiada por cortes (`prism.run_policy`, regla `"cuts"`) gasta como mucho $2(h+1)\cdot C^*(x,h)$ en toda instancia certificable, con precios no negativos arbitrarios. La cota inferior $2(h+1)$ para cualquier regla determinista está demostrada (Teorema 9).

**Lo que ya se sabe** (teoría, §9):
- Lema 10a: $S\le C^{(0)}+\sum_{\text{fallidas}}C_f^+$.
- La vía "como mucho $2h+1$ compras fallidas" es **falsa**. Hay un contraejemplo con $h=0$ y razón 1.
- La evidencia computacional: ninguna de 917.548 instancias certificables supera $2(h+1)$. Son 712.690 de las búsquedas generales y 204.858 de la familia en escalera (`results/fase1/competitive*.json`).
- La analogía con la razón extremal de Cicalese y Laber: $\max\{k(f),l(f)\}$, y aquí 2(h+1) es el tamaño máximo de una refutación mínima.

**Sugerencias.**
- Medir el desperdicio frente al corte óptimo $t^*$ y no frente al corte perseguido.
- Usar la estructura de cadena: los conjuntos contados son monótonos en $t$.
- Probar primero $h=0$, donde la razón observada es exactamente 2.

Si encuentras un contraejemplo, añádelo como prueba y corrige el enunciado en `teoria.md`.

**Entregar.** Una demostración en `docs/teoria.md` (sección 9) con el estado cambiado a "demostrado", o un contraejemplo verificado.

## 5. Literatura con acceso a bibliotecas

Desde el entorno de Claude no se pudieron leer ACM, Springer ni SIAM. Hay que leer y responder, actualizando `docs/fase0-prioridad.md`:

| Texto | Pregunta |
|---|---|
| Cicalese y Milanič, *Competitive evaluation of threshold functions in the priced information model*, Ann. Oper. Res. (2011), doi:10.1007/s10479-009-0622-4 | ¿Aparece ya la cota 2(h+1), o un resultado que la implique, para funciones umbral? |
| Cicalese y Laber, STOC 2005, ESA 2005 y SODA 2006 / JACM 2011 | ¿Su algoritmo basado en programación lineal se aplica a predicados sobre valores reales con intervalos? |
| Charikar et al., *Query strategies for priced information*, STOC 2000 | Cota inferior del OR y definiciones exactas |
| Kahan, STOC 1991, y Feder et al., SIAM J. Comput. 2003 | ¿Cubren comparaciones entre estadísticos de orden de dos conjuntos (Lema 2)? |
| Erlebach, Hoffmann y Kammer, TCS 2016 (*cheapest set*); tesis de Meißner, TU Berlin 2018 | Cotas inferiores con emparejamientos y verificación |
| "Improved Fréchet–Hoeffding bounds" (p. ej. Lux y Papapantoleon) | ¿Existe ya la familia $\Pi_\gamma$, emparejamiento con masa diagonal mínima por fila? |

**Entregar.** Las respuestas con la cita exacta (página o teorema) y el veredicto de prioridad actualizado.

## 6. Imagen Docker reproducible (fase 2)

Un `Dockerfile` con Python 3.12, las bibliotecas GL/EGL y `requirements.txt` fijado, que ejecute las pruebas y `pilot.report results` dentro del contenedor.

**Hecho cuando** `docker build` funciona y `docker run … python -m unittest discover -s tests` pasa.
