# Resultados de la fase 4 · estudio confirmatorio del protocolo v2

Este informe recoge el test del [protocolo v2](protocolo-v2.md), registrado en OSF ([osf.io/49v8u](https://osf.io/49v8u)) antes de ejecutar ninguna unidad de test. La única prueba confirmatoria es P2. El resto es descriptivo (P1) o exploratorio (Open3D y las comprobaciones de la sección *Exploratorio*).

Cada número sale de un fichero de `results/fase4/` y se regenera con los comandos de la última sección.

## Resultado principal

**P2: se rechaza H0.** Con ORB-SLAM3 sobre las 22 unidades de test:

| Medida | Valor |
|---|---|
| Ahorro medio de la regla de cortes, D | 12,3 % |
| Cota inferior BCa unilateral al 95 % | 10,25 % |
| Umbral | 10 % |

Como la cota supera el umbral, se rechaza H0: E[D] ≤ 0,10.

El margen es pequeño: 0,25 puntos. La conclusión depende de la configuración del análisis. Varias variantes de sensibilidad que fijaba el código registrado no superan el 10 %:

- el ahorro contado en número de ejecuciones;
- solo TUM;
- h = 3;
- n = 4;
- ε = 0,01;
- ε = 0,02.

La afirmación que sostiene el estudio es esta: con la configuración registrada, la regla de cortes ahorra de media algo más del 10 % del coste del panel completo. No sostiene un ahorro robusto ni grande.

## Trazabilidad

| Paso | Commit | Qué contiene |
|---|---|---|
| Registro en OSF (puerta del §7.4) | `19f9ab2` | `docs/osf/registro.txt` |
| Decisiones ORB-SLAM3 (22 unidades) | `fe29efd` … `f6e68cc` | `results/fase4/decisions/`, cada unidad en su commit al terminar |
| Decisiones Open3D (11 unidades TUM) | `0816a1c` … `119b2de` | `results/fase4/open3d/decisions/` |
| Ejecuciones de evaluación | `1deb542` | `replays/*/*/*-test-*`, `evaluation/`. Se hizo commit antes de descargar ninguna referencia |
| Referencias, geometría y análisis | `e2600ec` | `reference-receipt.json` (HEAD `1deb542` y hash de cada decisión y referencia), `geometry/`, `analysis.json` |

El código es el de `c81b963` más la puerta `b1ec92c`, con el protocolo en su sello. Las trayectorias de referencia no están en el repositorio (regla 4). Las dos descargas de test, KITTI y TUM, se describen en el anexo D7.

**Orquestación según la D7.**
- ORB-SLAM3 corrió de dos en dos unidades y Open3D de tres en tres, con un hilo de BLAS/OMP.
- La máquina es del mismo tipo que en desarrollo: Intel Xeon a 2,10 GHz, 4 núcleos, 15 GB.

## Unidades y decisiones

| | ORB-SLAM3 | Open3D |
|---|---|---|
| Unidades | 22 (11 KITTI, 11 TUM) | 11 (TUM) |
| Autorizadas | 10 (2 transferencias, 8 pares de control) | 3 (1 transferencia, 2 pares de control) |
| La búsqueda local y la transferida coinciden (se audita el par de control 1,4) | 15 | 9 |
| Unidades donde el acoplamiento libre cabe en h = 2 | 10 | 3 |
| Unidades donde el emparejamiento físico cabe en h = 2 | 15 | 3 |
| Ejecuciones de átomo (mediana de segundos en frío) | 1100 (22,6 s) | 550 (28,7 s) |
| Panel completo / búsqueda, en horas | 6,7 / 0,9 | 4,3 / 0,6 |

Las tablas por unidad están en `paper/generated/testOrb-units.tex` y `testDense-units.tex`.

Se repite lo visto en desarrollo: la búsqueda transferida rara vez cambia la recomendación. En 15 de las 22 unidades de ORB-SLAM3, la decisión se tomó sobre el par fijo de control (900 rasgos y umbral FAST 28, frente a 2100 y 12) y no sobre una transferencia.

## P2 · confirmatorio (ORB-SLAM3) y exploratorio (Open3D)

D = (coste completo − coste de la regla de cortes) / coste completo, en segundos medidos en frío.

| | ORB-SLAM3 (confirmatorio) | Open3D (exploratorio) | ORB-SLAM3 en desarrollo |
|---|---|---|---|
| Unidades | 22 | 11 | 15 |
| Media de D | 12,3 % | 17,5 % | 13,1 % |
| Desviación típica | 5,8 % | 10,3 % | 4,9 % |
| IC BCa 95 % bilateral | [9,9 %, 14,5 %] | [11,9 %, 23,5 %] | [10,6 %, 15,5 %] |
| Cota inferior BCa 95 % unilateral | **10,25 %** | 12,8 % | 11,0 % |
| ¿Se rechaza H0 (cota > 10 %)? | **sí** | sí | (descriptivo) |
| Tamaño del efecto (media − 0,10) / sd | 0,39 | 0,73 | 0,62 |

El IC bilateral incluye el 10 %; la cota unilateral, que es el criterio registrado, no. Las dos cosas son compatibles: el criterio usa el cuantil del 5 % y no el del 2,5 %.

6 de las 22 unidades ahorran menos del 10 %. Las que menos ahorran son TUM fr3_cabinet, con un 2,0 %, y KITTI 13 y TUM fr2_360_hemisphere, con un 4,1 % cada una.

**Análisis de sensibilidad que fijaba el código registrado.** Son secundarios y no cambian la decisión.

| Variante de ORB-SLAM3 | Media | Cota unilateral | ¿> 10 %? |
|---|---|---|---|
| Protocolo (ε = 0,03, h = 2, n = 8) | 12,3 % | 10,3 % | sí |
| Ahorro en número de ejecuciones, no en segundos | 11,7 % | 9,7 % | no |
| Media por grupo de lugar (15 grupos) | 13,2 % | 11,0 % | sí |
| Solo TUM (11) | 11,0 % | 8,2 % | no |
| Solo KITTI (11) | 13,6 % | 10,5 % | sí |
| h = 1 / h = 3 | 14,3 % / 10,9 % | 12,1 % / 8,5 % | sí / no |
| n = 4 (h = 1) | 8,8 % | 6,3 % | no |
| ε = 0,01 / 0,02 / 0,05 / 0,10 | 11,4 / 11,3 / 12,4 / 14,8 % | 9,9 / 9,3 / 10,1 / 12,0 % | no / no / sí / sí |

Ocurre lo mismo que en desarrollo:
- TUM sola no supera el umbral y KITTI sola sí.
- Un panel más pequeño (n = 4) o más tolerante (h = 3) ahorra menos.
- Los márgenes ε pequeños también reducen el ahorro.

En Open3D, en cambio, todas las variantes superan el 10 %. La más baja es n = 4, con una cota del 12,1 %.

## Reglas frente al óptimo a posteriori

Fracción media del coste del panel completo y razón media (y máxima) frente al óptimo a posteriori, en precios visibles. Las garantías del peor caso para n = 8 y h = 2 son estas:
- **al autorizar:** 2(h+1) = 6 para rondas y saldos, y n+h+1 = 11 para cortes;
- **al refutar:** 2n = 16 para cortes y saldos.

| Regla | ORB: fracción | ORB: razón (máx.) | Open3D: fracción | Open3D: razón (máx.) |
|---|---|---|---|---|
| Cortes | 87,7 % | 1,70 (3,56) | 82,5 % | 1,83 (3,54) |
| Saldos | 88,8 % | 1,79 (3,56) | 83,0 % | 1,88 (3,54) |
| Rondas | 91,4 % | 2,12 (4,44) | 89,5 % | 3,01 (4,80) |
| Más barato primero | 89,3 % | 1,84 (3,56) | 82,5 % | 1,83 (3,54) |
| Orden aleatorio fijo | 90,3 % | 1,79 (2,67) | 78,8 % | 1,18 (1,50) |

Con ORB-SLAM3, la regla de cortes es la más barata de las cinco. **Resultado negativo, replicado:** con Open3D, donde casi todo se rechaza, el orden aleatorio fijo vuelve a ser más barato que la regla de cortes, igual que en desarrollo.

## P1 · autorizar y dañar (descriptivo)

La η es la fijada en desarrollo: KITTI 0,20 m, TUM 0,010 m con ORB-SLAM3 y 0,005 m con Open3D. El daño es ΔATE > η o una caída de cobertura de más de 5 puntos.

| | ORB-SLAM3 | Open3D |
|---|---|---|
| Unidades con referencia | 16 | 11 |
| Geometría indefinida | 0 | 1 |
| Comparaciones dañinas | 1 | 5 |
| Autorizar y dañar | 1 (6,25 %) | 1 (9,1 %) |
| Cota superior Clopper–Pearson 95 % | 26,4 % | 36,4 % (39,4 % con geometría definida) |
| Autorizadas / dañinas entre las autorizadas | 7 / 1 | 3 / 1 |
| Criterio relativo ΔATE/ATE local > 10 %: autorizar y dañar | 2 de 15 (cota 36,3 %) | 1 de 10 (cota 39,4 %) |
| Rechazadas sin daño / rechazadas | 9/9 | 4/8 |
| Spearman entre la diferencia del proxy y ΔATE | ρ = 0,01 (15 unidades) | ρ = 0,28 (10 unidades) |

**ORB-SLAM3, el caso de autorizar y dañar: TUM fr2_large_with_loop.**
- Las dos búsquedas coincidieron, así que se auditó el par de control y el panel lo autorizó.
- En la ventana de evaluación, la configuración 1 (900 rasgos, FAST 28) solo dio una pose válida de 300, en sus dos repeticiones. La configuración 4 siguió los 300 fotogramas.
- La caída de cobertura (−99,7 puntos) basta para el criterio de daño.
- El ATE no se puede calcular: la referencia publicada tiene un hueco de 130 s que cubre casi toda la ventana de evaluación. Es la misma sala y el mismo problema que fr2_large_no_loop en desarrollo.
- El panel se mide en otra ventana (fotogramas 300–600), donde la configuración 1 no perdió el seguimiento.

**ORB-SLAM3, las variaciones de η.**
- Con η × 0,5 se suma TUM fr3_cabinet: +6,1 mm sobre 30,6 mm. Ahí la repetición de la configuración local ya difiere 18,6 mm.
- Con η × 1,5 el resultado no cambia.

**ORB-SLAM3, el criterio relativo.** Las dos autorizaciones que lo superan son pares de control:
- KITTI 10: +3,9 cm, +13 %.
- TUM fr3_cabinet: +6,1 mm, +20 %.

Las dos quedan por debajo de η.

**ORB-SLAM3, el conservadurismo.** Los 9 rechazos con referencia recayeron sobre comparaciones sin daño: todo lo que el certificado rechazó era inofensivo. Además, el proxy de estabilidad no predice ΔATE (ρ = 0,01). El certificado garantiza una propiedad del proxy, no de la trayectoria, como ya se vio en el piloto y en desarrollo.

**Open3D.**
- La configuración 1 supera η en 5 unidades, con ΔATE entre +0,013 m y +289 m. Dos de esos casos son divergencias de cientos de metros. El panel rechazó cuatro de las cinco.
- La quinta, fr2_360_hemisphere, se autorizó y diverge en la ventana de evaluación: ΔATE = +192 m.
- La geometría indefinida es otra vez fr2_large_with_loop, por el hueco de la referencia. Allí Open3D no perdió cobertura.

## Ejecución e incidencias

- **Desviaciones del protocolo: ninguna.**
  - Las hipótesis, métricas, umbral, semilla y código son los registrados.
  - Las 22 + 11 unidades de test se ejecutaron y entraron en el análisis.
  - No hubo exclusiones ni reemplazos.
- **Un fallo de ejecución, reintentado según el §6 y la D7 (2):**
  - La ejecución de auditoría de KITTI 18 (configuración 1, semilla 5021) abortó en su primer intento: `SO3::exp failed`, con un NaN dentro de Sophus.
  - El reintento terminó bien, y solo cuentan sus 25,2 s.
  - El intento fallido queda anotado en `failed_attempts` del fichero de la ejecución.
- **Lanzamiento repetido, sin efecto sobre los datos:**
  - El primer lanzamiento de las decisiones (12:42:20, hora de la máquina) se detuvo a los 10 s, para desacoplarlo del límite de 2 h de la sesión.
  - Solo había empezado una ejecución de búsqueda en KITTI 02 y otra en KITTI 05, sin terminar ninguna. Sus dos logs parciales se borraron.
  - Se relanzó a las 12:42:53 con el mismo código.
- **La máquina fue más lenta que en desarrollo**, aunque era del mismo tipo (`exploratory.json`):

  | Backend y conjunto | Mediana por fotograma | Inicialización (no depende de la secuencia) |
  |---|---|---|
  | ORB-SLAM3 · KITTI | 40,1 ms frente a 27,4 ms | 4,13 s frente a 3,11 s |
  | ORB-SLAM3 · TUM | 18,9 ms frente a 15,8 ms | 3,86 s frente a 3,08 s |
  | Open3D · TUM | 73,0 ms frente a 58,9 ms | — |

  La carga del vocabulario no depende de la secuencia y también se ralentizó, así que la causa es el anfitrión y no el contenido. D es un cociente dentro de cada panel, de modo que una ralentización uniforme no lo sesga. Sí aumenta la escala absoluta de los segundos.
- **Juicio de daño en los ficheros de geometría.** El campo `harmful` de `geometry/*.json` usa la η sellada antes de la regla de ruido: 0,005 m en TUM. El análisis registrado (`analysis.json`, P1) recalcula el daño con la η final, 0,010 m. La tabla por unidad del artículo usaba el primero; desde este informe usa el segundo (`experiments/phase3_report.py`, con su prueba). En test solo cambia TUM fr3_cabinet, que pasa de «sí» a «no» con ORB-SLAM3. Las tablas de desarrollo no cambian.

## Exploratorio (no registrado)

Estas comprobaciones se calcularon después del análisis confirmatorio y no cambian la decisión (`results/fase4/exploratory.json`).

**Error de Monte Carlo del bootstrap.** Con 200 semillas distintas de la registrada, la cota BCa unilateral va de 10,13 % a 10,33 %, con mediana 10,23 %. Las 200 superan el 10 %. La decisión no depende de la semilla.

**Otras pruebas sobre los mismos 22 valores:**
- la cota t unilateral al 95 % es 10,14 %;
- la prueba de Wilcoxon unilateral frente a 0,10 da p = 0,034.

## Líneas base exploratorias (no registradas)

Se calcularon el 7 de diciembre de 2026, después del análisis confirmatorio. Salen de los átomos y los segundos guardados en las decisiones selladas: no hay ejecuciones nuevas y no cambian ningún resultado registrado (`results/fase4/baselines.json`). Responden a dos preguntas que hará quien lea la prueba confirmatoria.

**1. ¿Qué parte del ahorro disponible obtiene la regla de cortes?** Se compara con dos referencias:
- **el óptimo a posteriori**, que conoce todos los átomos pendientes y compra el conjunto más barato que decide el panel: un certificado si el panel completo autoriza, una refutación si rechaza. Es el mismo óptimo de la sección de reglas. Minimiza el precio visible (los segundos medios de cada configuración), así que acota a cualquier regla exacta en precios. En segundos reales no es una cota garantizada, pero en ninguna de las 58 unidades la regla de cortes ahorró más que él;
- **el techo**, que no compra ninguna réplica opcional. Acota a cualquier regla, exacta o no.

| ORB-SLAM3, test | Unidades | Cortes | Óptimo a posteriori | Techo | Fracción capturada | Réplicas opcionales compradas (cortes / óptimo, de 16) |
|---|---|---|---|---|---|---|
| Todas | 22 | 12,3 % | 18,8 % | 31,9 % | 65 % | 10,1 / 6,7 |
| Autorizadas | 10 | 12,4 % | 14,8 % | 32,0 % | 84 % | 10,1 / 8,8 |
| Rechazadas | 12 | 12,2 % | 22,1 % | 31,9 % | 55 % | 10,2 / 4,9 |

La fracción capturada es el ahorro medio de la regla de cortes dividido por el del óptimo a posteriori. En las otras tres combinaciones fue del 70 % (desarrollo, ORB-SLAM3), 81 % (desarrollo, Open3D) y 77 % (test, Open3D).

Un rechazo se demuestra con menos réplicas que una autorización: el óptimo a posteriori compra 4,9 frente a 8,8. La regla de cortes no sabe de antemano hacia dónde irá el panel y compra casi lo mismo en los dos casos (10,2 y 10,1). Por eso pierde sobre todo al rechazar. Ninguna regla exacta podía pasar, en precios visibles, del ahorro del óptimo a posteriori, que en segundos es un 18,8 % de media. Por eso el umbral del 10 % de P2 dejaba poco margen.

**2. ¿Qué pierden los atajos?** Cada atajo decide sin algunas réplicas, así que puede discrepar del panel completo. La regla de cortes, por construcción, nunca discrepa.

| Atajo (ORB-SLAM3, test, 22 unidades) | Ahorro medio | Coincide | Autoriza de más | Rechaza de más |
|---|---|---|---|---|
| Imputar: el átomo pendiente es la media de los dos replicados | 31,9 % | 20 | 1 | 1 |
| Conservador: autoriza solo si el panel ya está certificado | 31,9 % | 12 | 0 | 10 |
| Optimista: autoriza salvo que el panel ya esté refutado | 31,9 % | 10 | 12 | 0 |
| Medio panel: n = 4 y h = 1, con todas las réplicas | 47,9 % | 18 | 4 | 0 |

Los atajos ahorran entre 2,6 y 3,9 veces más que la regla de cortes, pero cambian entre 2 y 12 de las 22 decisiones. El conservador nunca autoriza de más, pero aquí no autorizó ninguna de las 10 comparaciones que el panel completo autoriza: es seguro e inútil. Imputar acierta 20 de 22 sin ninguna garantía.

**Frente al daño geométrico (resultado negativo para el método).** Se cuenta cuántas comparaciones dañinas autorizaría cada regla, con el daño de P1 al η final. Entran las 50 comparaciones con referencia de desarrollo y de test, con los dos backends; 47 tienen la geometría definida.

| Regla | Dañinas autorizadas (de 12) | Inocuas autorizadas (de 35) |
|---|---|---|
| Autorizar todo | 12 | 35 |
| Exacta (panel completo; cortes) | 2 | 13 |
| Imputar | 2 | 13 |
| Conservador | 0 | 0 |
| Optimista | 8 | 34 |
| Medio panel | 2 | 17 |

Diez de las 12 comparaciones dañinas son de Open3D, casi todas divergencias. Allí la regla exacta rechazó 9 de las 10 dañinas, pero también 7 de las 9 inocuas. Con ORB-SLAM3 hay 2 dañinas de 28 definidas, y la regla exacta autorizó una y rechazó la otra.

En estos datos, los atajos que autorizan de más no autorizaron más comparaciones dañinas que la regla exacta, salvo el optimista. No es una virtud de los atajos: P1 ya mostró que la estabilidad del coste en frío no predice el daño geométrico. La ventaja de la regla exacta es que garantiza la misma decisión que el panel completo sobre el proxy auditado, no un menor daño geométrico. El artículo debe presentarlo así.

## Diagnósticos exploratorios (no registrados)

Se calcularon el 7 de diciembre de 2026 para responder a la revisión interna del artículo. Usan las decisiones selladas, las réplicas guardadas y las referencias ya descargadas tras el sellado, con sus huellas comprobadas contra los recibos (`results/fase4/diagnostics.json`). No hay ejecuciones nuevas ni cambian ningún resultado registrado.

**1. La pérdida se satura, y eso explica las dos autorizaciones dañinas.** La pérdida de un átomo es $0{,}7\min(1,\mathrm{RMSE}/d_0)+0{,}3(1-\text{cobertura})$ frente a la nominal de la misma configuración, con $d_0=0{,}05$ m en TUM. Cuando el RMSE llega a $d_0$, el primer término queda en su tope y la pérdida ya no distingue configuraciones por su RMSE. El script recalcula cada átomo desde las réplicas, comprueba que coincide con el sellado y cuenta los átomos en el tope.
- **ORB-SLAM3, test:** de las 10 comparaciones autorizadas, 3 tenían algún brazo con al menos la mitad de sus 24 átomos en el tope. Entre ellas está la única autorización dañina, fr2_large_with_loop: el brazo local tenía los 24 átomos en el tope.
- **Open3D, test:** de las 3 autorizadas, 2 estaban saturadas: fr2_360_hemisphere (la divergencia de +192 m) y fr2_large_with_loop. En las dos, los 48 átomos estaban en el tope, de modo que el panel comparaba dos techos.
- **Lectura.** El certificado es correcto sobre el proxy, pero un proxy en su tope no informa. Es una hipótesis para un estudio futuro, no un resultado: una salvaguarda que no autorice paneles saturados habría evitado las dos autorizaciones dañinas del test. Habría retirado también 4 autorizaciones inocuas o con geometría indefinida, contando el desarrollo: fr3_structure_notexture_near (desarrollo), fr2_360_hemisphere y fr3_cabinet con ORB-SLAM3, y fr2_large_with_loop con Open3D.

**2. Geometría en la ventana de auditoría.** Se comparan las réplicas nominales de la ventana de auditoría con la referencia, igual que el estudio hace en la ventana de evaluación.

| | Unidades | Dañinas en auditoría (de ellas, autorizadas) | Spearman proxy–ΔATE (auditoría) | Spearman ΔATE auditoría–evaluación |
|---|---|---|---|---|
| ORB-SLAM3, test | 16 | 2 (1) | −0,11 [−0,59; 0,44] | −0,13 [−0,62; 0,44] |
| ORB-SLAM3, desarrollo | 13 | 2 (0) | 0,22 [−0,43; 0,73] | −0,10 |
| Open3D, test | 11 | 8 (3) | −0,04 | 0,58 |
| Open3D, desarrollo | 10 | 5 (0) | 0,77 [0,16; 0,95] | 0,57 |

Los intervalos son aproximados, por la transformación z de Fisher. Con ORB-SLAM3, el proxy tampoco predice el ΔATE en la misma ventana, y el ΔATE de una ventana no predice el de la otra: casi todas las diferencias están dentro del ruido de repetición. En la ventana de auditoría, la comparación autorizada fr2_360_hemisphere (los dos brazos saturados) supera η: +0,168 m. La única dañina en evaluación, fr2_large_with_loop, mejora en la ventana de auditoría (−0,217 m) y pierde el seguimiento después.

- **Open3D falla en la propia ventana auditada.** En el test, 8 de las 11 comparaciones son dañinas en la ventana de auditoría, entre ellas las 3 que el certificado autorizó (dos con paneles saturados). En desarrollo, el proxy de Open3D sí siguió al ΔATE en esa ventana (ρ = 0,77, 9 unidades), donde las diferencias eran divergencias groseras; en el test no (ρ = −0,04). El fallo no es solo trasladar la decisión a otra ventana: en el test, con los dos backends, el proxy no predijo el daño ni siquiera en la ventana que audita.
- **Ventana de evaluación (ORB-SLAM3, test).** Spearman proxy–ΔATE = 0,01 [−0,53; 0,55] con las 15 unidades de geometría definida, y 14 de las 15 quedan dentro de η: casi no había daño que predecir.
- **Figura.** El mismo comando escribe `paper/generated/diagnostics-scatter.tex`, con los puntos de la Fig. 4 del artículo (diferencia del proxy frente a ΔATE/η en las dos ventanas, ORB-SLAM3, test). Los valores fuera de ±3η se dibujan en el borde con su valor; la unidad que pierde el seguimiento se marca aparte.

**3. Significación práctica del ahorro confirmado (ORB-SLAM3, test).**
- **Tiempo:** el panel completo cuesta de media 18,2 min por unidad y la regla de cortes ahorra 138 s. La búsqueda bayesiana de los dos brazos cuesta 145 s.
- **Frente a las otras reglas exactas** (diferencia pareada cortes − regla, IC BCa al 95 %):
  - saldos +1,1 puntos [0,3; 2,2];
  - más barato primero +1,6 [0,8; 2,7];
  - orden aleatorio +2,6 [−0,9; 6,0];
  - rondas +3,7 [2,1; 6,1].
- **Solo la regla de cortes supera el umbral.** Las cotas inferiores de las demás son 9,59 %, 8,76 %, 7,37 % y 6,58 %. Con Open3D, el orden aleatorio ahorra 3,7 puntos más que la regla de cortes [0,6; 8,0].
- **Por estrato:** transferencias 13,0 % (7 unidades, cota 9,68 %), pares de control 11,9 % (15 unidades, cota 9,38 %), Mann–Whitney p = 0,95.
- **Agrupación:** remuestreando los 15 grupos de lugar, la cota percentil es 10,67 %. Con otros métodos de bootstrap, 10,28 % (percentil) y 10,32 % (básico).
- **Óptimo a posteriori en segundos medidos:** 18,9 % (en precios visibles era 18,8 %).

**4. Diseños con más réplicas pendientes.** Con los átomos guardados se repite la regla de cortes sobre las mismas filas, cambiando cuántos átomos son obligatorios antes de decidir. Con dos obligatorios, que es el diseño real, se reproducen los ahorros sellados.

| ORB-SLAM3, test | Techo | Cortes | Orden aleatorio |
|---|---|---|---|
| 2 obligatorios (registrado) | 31,9 % | 12,3 % | 9,7 % |
| 1 obligatorio | 63,8 % | 16,9 % | 16,3 % |
| 0 obligatorios | 95,7 % | 27,4 % | 24,2 % |

El techo crece mucho más que el ahorro: con intervalos más anchos, la mayoría de las filas acaba comprándose.

**Comando:** `python -m experiments.phase4_diagnostics --refs REFS`. `REFS` contiene `dev/` y `test/` con las referencias descargadas por `phase3_study references`. Sin `--refs`, se omite la geometría de la ventana de auditoría.

## Reanálisis con una pérdida geométrica (D8, exploratorio)

Se especificó en [decisiones.md](decisiones.md) (D8, commit `84925fb`) antes de calcular ninguna pérdida geométrica por átomo, y se ejecutó después de ese commit (`results/fase4/geometric.json`). No hay ejecuciones nuevas. Antes de usar cada panel, el script comprueba que reproduce la decisión y el ahorro sellados.

**Qué cambia.** Solo la pérdida de cada átomo. La réplica perturbada se compara con la referencia, en vez de con la réplica nominal de la misma configuración: $0{,}7\min(1,\mathrm{ATE}/D)+0{,}3\,(1-q)$, con $D=0{,}7\,\eta/0{,}03$. El panel, las reglas, los precios y los segundos son los sellados.

**Test, ventana de auditoría** (unidades con referencia):

| | Autorizadas | Autorizadas dañinas | Autorizadas inocuas | Rechazadas inocuas | Spearman con ΔATE | Ahorro cortes | Ahorro orden aleatorio |
|---|---|---|---|---|---|---|---|
| ORB-SLAM3 (16), proxy registrado | 7 | 1 | 6 | 8 | −0,11 | 11,2 % | 10,1 % |
| ORB-SLAM3, geométrica $D/2$ | 11 | 0 | 11 | 3 | 0,52 | 9,6 % | 5,6 % |
| ORB-SLAM3, geométrica $D$ | 11 | 0 | 11 | 3 | 0,58 [0,09; 0,84] | 15,8 % | 7,2 % |
| ORB-SLAM3, geométrica $2D$ | 12 | 0 | 12 | 2 | 0,44 | 19,1 % | 6,9 % |
| Open3D (11), proxy registrado | 3 | 3 | 0 | 3 | −0,04 | 17,5 % | 21,2 % |
| Open3D, geométrica $D/2$ | 7 | 4 | 3 | 0 | 0,29 | 13,5 % | 13,7 % |
| Open3D, geométrica $D$ | 7 | 4 | 3 | 0 | 0,36 | 14,3 % | 14,7 % |
| Open3D, geométrica $2D$ | 7 | 4 | 3 | 0 | 0,36 | 12,6 % | 11,6 % |

**Con ORB-SLAM3 la pérdida geométrica corrige los dos tipos de error en la ventana auditada.**
- Ninguna de sus 11 autorizaciones es dañina (cota unilateral de Clopper–Pearson al 95 %: 23,8 %), y rechaza las 2 comparaciones dañinas. Pasa con las tres escalas.
- Rechaza 3 comparaciones inocuas, frente a 8 con el proxy.
- También rechaza fr2_large_with_loop, la que pierde el seguimiento en la ventana de evaluación.
- **Desarrollo (réplica):** autoriza 10 de 13 y rechaza las 2 dañinas. Spearman 0,35, frente a 0,22 con el proxy.
  - Una de esas 10 autorizaciones es vacía: fr2_large_no_loop no tiene referencia en la ventana de auditoría. Todos los átomos de los dos brazos valen 1000, así que el panel compara dos techos. Su daño en esa ventana no está definido. Las otras 9 no son dañinas. Se vio en el seguimiento de la revisión externa (sección siguiente).

**La regla de cortes se separa del orden aleatorio.** Diferencia pareada cortes − aleatorio (IC BCa al 95 %), con la escala $D$:
- test: 8,5 puntos [4,0; 12,1], frente a 1,1 [−3,1; 5,5] con el proxy en las mismas unidades;
- desarrollo: 7,0 [3,5; 10,7].

No se ha analizado por qué.

**Límites, que se informan con el mismo peso:**
- **No se traslada a otra ventana.** En la ventana de evaluación, Spearman = −0,21 [−0,67; 0,37]. Allí 14 de 15 diferencias quedan dentro de η, así que había poco que predecir.
- **Con Open3D falla como el proxy.** Las réplicas perturbadas superan el tope en el 40,5 % de los átomos con $D$ (y en más de un tercio incluso con $2D$). 4 de sus 7 autorizaciones son dañinas en la ventana auditada.
- **Es posterior a los resultados.** El diseño se fijó tras ver los resultados confirmatorios y el diagnóstico del proxy, aunque antes de calcular esta pérdida. La muestra es pequeña (16 unidades, 2 dañinas), y el método exige tener una referencia para la ventana auditada.

**Comando:** `python -m experiments.phase4_geometric --refs REFS`. Escribe además `paper/generated/geometric-macros.tex` y `geometric-table.tex` (Tabla VI del artículo).

**Salvaguarda contra la saturación (recomendación, no resultado).** Si no se autoriza cuando al menos la mitad de los átomos de algún brazo están en el tope, en el test se habrían retirado las dos autorizaciones que resultaron dañinas, una por backend (diagnóstico 1). A cambio se habrían retirado otras 3 autorizaciones, inocuas o sin geometría definida en la ventana de evaluación. El artículo lo presenta como recomendación de despliegue, junto con validar la pérdida en la ventana que se audita y derivar su escala de η y del margen.

## Seguimiento de la revisión externa (exploratorio, 8 de diciembre de 2026)

Una revisión externa pidió cinco comprobaciones más. Ninguna estaba prerregistrada ni fijada antes de ver los resultados. Todas salen de los paneles sellados, de las réplicas guardadas y de las referencias, sin réplicas nuevas, y no cambian ningún resultado registrado. El script comprueba antes que cada átomo recalculado y cada auditoría de cortes reproducen los sellados.

**1. Saturación por causa.** El diagnóstico 1 cuenta como «en el tope» dos cosas distintas: el término de RMSE en su tope (RMSE ≥ d0) y la falta de soporte (réplica fallida o menos de seis fotogramas en común con la nominal). Separadas:

| Fase y backend | Átomos | En el tope de RMSE | Sin soporte |
|---|---|---|---|
| Test, ORB-SLAM3 | 1056 | 134 | 1 |
| Test, Open3D | 528 | 181 | 0 |
| Desarrollo, ORB-SLAM3 | 720 | 70 | 55 |
| Desarrollo, Open3D | 480 | 145 | 0 |

En el test la saturación es del término de RMSE. En desarrollo con ORB-SLAM3 casi la mitad es falta de soporte; 46 de esos 55 átomos son de fr3_structure_notexture_near.

**2. Salvaguarda en línea.** Una auditoría que se detiene pronto no ha visto todos los átomos. Versión en línea:
- Con $s$ átomos en el tope vistos y $u$ pendientes en un brazo, la salvaguarda salta si $s \ge 12$ y no puede saltar si $s+u<12$.
- Entre medias, compra átomos pendientes de ese brazo, primero los de menor precio visible, hasta que se cumpla una de las dos.
- Sus decisiones son las de la salvaguarda sobre el panel completo; el script lo comprueba en cada panel autorizado. Lo que se mide es el coste.

| Pérdida, fase y backend | Autorizadas | Retiradas | Dañinas entre las retiradas | Átomos extra | Ahorro con salvaguarda |
|---|---|---|---|---|---|
| Proxy, test, ORB-SLAM3 | 10 | 3 | 1 en evaluación (fr2_large_with_loop); 1 en auditoría (fr2_360_hemisphere) | 0 | 12,3 % |
| Proxy, test, Open3D | 3 | 2 | 1 en evaluación (fr2_360_hemisphere); 2 en auditoría | 0 | 17,5 % |
| Proxy, desarrollo, ORB-SLAM3 | 7 | 1 (fr3_structure_notexture_near) | 0 | 0 | 13,1 % |
| Proxy, desarrollo, Open3D | 1 | 0 | — | 0 | 21,8 % |
| Geométrica $D$, test, ORB-SLAM3 | 11 | 0 | — | 0 | 15,8 % |
| Geométrica $D$, test, Open3D | 7 | 4 | 4 en auditoría; 3 en evaluación | 4 | 13,5 % (sin ella, 14,3 %) |
| Geométrica $D$, desarrollo, ORB-SLAM3 | 10 | 1 (fr2_large_no_loop, vacía) | — | 0 | 15,0 % |
| Geométrica $D$, desarrollo, Open3D | 5 | 2 (fr2_large_no_loop y fr3_teddy) | 0 | 0 | 17,2 % |

- Con el proxy, en ningún panel autorizado hizo falta comprar átomos: los vistos ya decidían. El coste es solo el de las autorizaciones retiradas.
- Con el proxy y Open3D sigue autorizada fr2_rpy, dañina en la ventana de auditoría.
- Con la pérdida geométrica y Open3D, la salvaguarda retira justo las 4 autorizaciones dañinas en la ventana auditada. Pero en la ventana de evaluación son dañinas 2 de las 3 que conserva (fr1_teddy y fr2_desk). Es un hallazgo a posteriori con 11 unidades.

**3. Causas de la pérdida máxima en D8.** Un átomo sin ATE vale 1000 por tres causas: réplica fallida, menos de seis fotogramas con pose, o suficientes fotogramas pero menos de seis con referencia. Se cuentan aparte, con los átomos cuyo ATE alcanza el tope $D$:

| Fase y backend | Átomos | Fallida | < 6 poses | < 6 con referencia | ATE ≥ D |
|---|---|---|---|---|---|
| Test, ORB-SLAM3 | 768 | 0 | 0 | 0 | 3 |
| Test, Open3D | 528 | 0 | 0 | 0 | 214 |
| Desarrollo, ORB-SLAM3 | 624 | 0 | 25 | 48 | 33 |
| Desarrollo, Open3D | 480 | 0 | 0 | 48 | 161 |

En el test ningún átomo tomó la pérdida máxima. En desarrollo, los 48 átomos sin referencia de cada backend son el panel entero de fr2_large_no_loop: la referencia pública no tiene poses en su ventana de auditoría. Con ORB-SLAM3, los 25 átomos con menos de seis poses son de kitti-01 (6), fr2_pioneer_slam (2) y fr3_structure_notexture_near (17).

**4. Orden aleatorio con 512 permutaciones.** El comparador registrado es un único orden aleatorio fijo. Aquí el ahorro aleatorio de cada unidad es la media sobre 512 permutaciones con semilla (20261208 + j). Diferencia pareada cortes − aleatorio, en puntos, con IC BCa al 95 %:

| Pérdida y unidades | Test, ORB-SLAM3 | Test, Open3D | Desarrollo, ORB-SLAM3 | Desarrollo, Open3D |
|---|---|---|---|---|
| Proxy, todas | 2,2 [−0,5; 4,9] (22) | −2,8 [−6,2; 0,3] (11) | 3,6 [1,4; 5,9] (15) | −2,2 [−6,1; 0,8] (10) |
| Proxy, unidades con referencia | 0,9 [−2,3; 4,2] (16) | −2,8 [−6,2; 0,3] (11) | 2,4 [0,3; 4,2] (13) | −2,2 [−6,1; 0,8] (10) |
| Geométrica $D$ | 7,0 [3,4; 9,5] (16) | 0,3 [−3,8; 4,1] (11) | 5,1 [2,7; 8,0] (13) | 1,8 [−1,1; 4,4] (10) |

- Con el proxy en el test, la ventaja de la regla de cortes sigue sin resolverse. Con Open3D, la ventaja del orden aleatorio, que con el orden registrado sí se resolvía (−3,7 [−8,0; −0,6]), deja de resolverse.
- Con la pérdida geométrica y ORB-SLAM3 la separación se mantiene, algo menor que con el orden registrado (8,5 [4,0; 12,1]).

**5. Latencia con $p$ trabajadores.** Simulación a partir de los segundos medidos de cada réplica, con planificación de la más larga primero y sin contención:
- el panel completo reparte sus 50 réplicas entre los $p$ trabajadores;
- la regla de cortes reparte igual las 34 obligatorias y después compra las opcionales una tras otra, porque cada elección depende de la respuesta anterior.

Con $p=1$ coincide con el ahorro registrado. Ahorro medio en tiempo transcurrido:

| Backend y fase | p = 1 | p = 2 | p = 4 | p = 8 |
|---|---|---|---|---|
| ORB-SLAM3, test | 12,3 % | −7,4 % | −45,4 % | −114,7 % |
| Open3D, test | 17,5 % | 2,9 % | −25,4 % | −76,5 % |
| ORB-SLAM3, desarrollo | 13,1 % | −6,2 % | −43,2 % | −110,7 % |
| Open3D, desarrollo | 21,8 % | 11,6 % | −8,5 % | −44,6 % |

La regla secuencial ahorra tiempo de máquina, no latencia: con ORB-SLAM3, en cuanto pueden correr dos réplicas a la vez, tarda más que el panel completo. Una variante por lotes (comprar varias réplicas del certificado optimista a la vez) no se ha analizado.

**Comando:** `python -m experiments.phase4_followup --refs REFS`. Escribe `results/fase4/followup.json` y `paper/generated/followup-macros.tex`.

## Lectura

1. **Lo que se confirma.** Con la configuración registrada, la regla de cortes ahorra de media un 12,3 % del coste en segundos del panel completo. La cota inferior unilateral al 95 % queda en el 10,25 %, por encima del umbral del 10 %, y por eso se rechaza H0. Es un ahorro modesto: sumando los 22 paneles, 0,85 de 6,68 h (12,7 %, `exploratory.json`).
2. **Lo que no se confirma.** Que el ahorro sea robusto a la métrica (ejecuciones en lugar de segundos), al conjunto de datos (TUM sola), al tamaño del panel o al margen ε. Esas variantes no superan el umbral.
3. **Lo que P1 enseña.** De las 16 comparaciones con referencia, el certificado autorizó 7, y una de ellas pierde el seguimiento en otra ventana de la misma secuencia. Como evento conjunto (autorizada y dañina) es 1 de 16, con cota superior del 26,4 %; condicionado a autorizar es 1 de 7, con cota superior del 52,1 %. Quien pregunte «si me autoriza, ¿qué riesgo queda?» necesita el segundo denominador. Además, el proxy no predice el daño geométrico, ni en la ventana de evaluación ni en la que audita (diagnóstico 2). El certificado vale para el proxy; no es un certificado de daño geométrico.
4. **Lo que añade el reanálisis D8 (exploratorio).** Con una pérdida contra la referencia y la misma regla exacta, ORB-SLAM3 no autorizó ninguna comparación dañina en la ventana auditada. La regla de cortes ahorró 8,5 puntos más que el orden aleatorio registrado y 7,0 más que la media de 512 órdenes. El fallo del estudio está sobre todo en el proxy, no en la regla. Pero ese certificado no se traslada a otra ventana, y con Open3D la pérdida geométrica también se satura. Además, la regla secuencial ahorra tiempo de máquina, no latencia (seguimiento, punto 5).
5. **Lo que el estudio mide de verdad.** En 15 de las 22 unidades se auditó el par de control, porque la búsqueda transferida no cambió la recomendación. El estudio mide sobre todo el coste de auditar un par fijo de configuraciones con emparejamiento desconocido, no el beneficio de transferir.
6. **Revista**, por la regla D6 fijada antes del test: H0 se rechazó, así que el destino es IEEE Transactions on Robotics, con Autonomous Robots como alternativa.

## Reproducción

```bash
# Paso 5, decisiones (con docs/osf/registro.txt en un commit)
python -m experiments.phase3_study unit --phase test --out results/fase4 --dataset kitti --unit 02 --data DATA --vocab ORBvoc.txt
python -m experiments.phase3_study unit --phase test --out results/fase4/open3d --dev-out results/fase3/open3d \
    --backend open3d --dataset tum --unit freiburg2_desk --data DATA --vocab ORBvoc.txt
# Pasos 6 y 7, con las decisiones en un commit
python -m experiments.phase3_study evaluate --phase test --out results/fase4 ...   # cada unidad con referencia
python -m experiments.phase3_study references --phase test --out results/fase4 --data DATA --refs REFS
python -m experiments.phase3_study geometry --phase test --out results/fase4 ...   # cada unidad con referencia
python -m experiments.phase3_analysis results/fase4 --phase test --dev results/fase3
python -m experiments.phase3_analysis results/fase4/open3d --phase test --dev results/fase3/open3d
# Tablas del artículo y comprobaciones exploratorias
python -m experiments.phase3_report results/fase4 --prefix test --tag Orb
python -m experiments.phase3_report results/fase4/open3d --prefix test --tag Dense
python -m experiments.phase4_exploratory
python -m experiments.phase4_baselines   # líneas base exploratorias
python -m experiments.phase4_diagnostics --refs REFS   # diagnósticos exploratorios
python -m experiments.phase4_geometric --refs REFS     # reanálisis con pérdida geométrica (D8)
python -m experiments.phase4_followup --refs REFS      # seguimiento de la revisión externa
```

`phase3_analysis` reconstruye cada panel a partir de los átomos guardados y se detiene si la decisión o el ahorro no coinciden con los sellados. Esta vez coincidieron todos.
