# Resultados de la fase 3 · estudio de desarrollo del protocolo v2

Este informe cierra el paso 3 del [protocolo v2](protocolo-v2.md), que es la fase de desarrollo. No contiene resultados confirmatorios: P2 solo se contrasta sobre las unidades de test (fase 4), después del registro en OSF. Lo único que esta fase fija para el test es la tolerancia geométrica η, por la regla de ruido del §5. Todo lo demás estaba sellado antes de obtener ningún dato.

Cada número sale de un fichero de `results/fase3/` y se regenera con los comandos de la última sección.

## Trazabilidad

| Paso | Commit | Qué contiene |
|---|---|---|
| Sellado del protocolo | `e467e46` | `docs/protocolo-v2.md`, SHA-256 en `docs/osf/sello.txt` |
| Comprobación de lugar y sorteo | `d18185b` | `place-check.json`, `units.json` |
| Decisiones ORB-SLAM3 (15 unidades) | `6c5d1bf` … `841d379` | `results/fase3/decisions/` |
| Decisiones Open3D (10 unidades TUM) | `ecd56eb` | `results/fase3/open3d/decisions/` |
| Referencias descargadas | después de `ecd56eb`; el recibo registra `846b8ee` como HEAD | `reference-receipt.json` (hash de cada decisión y de cada referencia) |
| Evaluación, geometría y análisis | `1ef2ff2` | `evaluation/`, `geometry/`, `eta.json`, `analysis.json` |

Las trayectorias de referencia no están en el repositorio (regla 4). Sus hashes, en cambio, sí están en los recibos.

## Unidades y decisiones

ORB-SLAM3 se ejecutó sobre 15 unidades de desarrollo: KITTI 01, 07, 08, 12 y 19, y las 10 secuencias TUM del sorteo. KITTI 12 y 19 no tienen referencia pública, así que solo cuentan para el coste. Open3D, el backend exploratorio, corrió sobre las mismas 10 unidades TUM. Cada panel tiene 50 ejecuciones: 2 nominales y 16 filas de 3 átomos. ORB hizo 720 ejecuciones de átomo, con una mediana de 13,8 s; Open3D hizo 480, con una mediana de 23,1 s. Los paneles completos suman 3,1 h por backend.

| | ORB-SLAM3 | Open3D |
|---|---|---|
| Unidades | 15 | 10 |
| Autorizadas | 7 | 1 |
| Búsqueda local y transferida coinciden (se audita el par de control 1,4) | 8 | 8 |
| Unidades donde el acoplamiento libre cabe en h = 2 | 7 | 1 |
| Unidades donde el emparejamiento físico cabe en h = 2 | 10 | 1 |

Las tablas por unidad están en `paper/generated/devOrb-units.tex` y `devDense-units.tex`. En las dos coincide lo mismo: la búsqueda transferida rara vez cambia la recomendación. En 8 de cada 15 o de cada 10 unidades, la decisión se tomó sobre el par fijo de control y no sobre una transferencia real.

## P2 en desarrollo (descriptivo)

El ahorro relativo es D = (coste completo − coste de la regla de cortes) / coste completo, en segundos medidos.

| | ORB-SLAM3 | Open3D |
|---|---|---|
| Unidades | 15 | 10 |
| Media de D | 13,1 % | 21,8 % |
| Desviación típica | 4,9 % | 9,8 % |
| IC BCa 95 % bilateral | [10,6 %, 15,5 %] | [15,7 %, 27,5 %] |
| Cota inferior BCa 95 % unilateral | 11,0 % | 16,6 % |
| Tamaño del efecto (media − 0,10) / sd | 0,62 | 1,20 |

En desarrollo, la cota inferior de ORB-SLAM3 supera el 10 % por poco. Los análisis de sensibilidad muestran que ese margen es frágil:

| Variante de ORB-SLAM3 (cota inferior unilateral) | Media | Cota | ¿> 10 %? |
|---|---|---|---|
| Protocolo (ε = 0,03, h = 2, n = 8) | 13,1 % | 11,0 % | sí |
| Ahorro en número de ejecuciones, no en segundos | 12,4 % | 10,5 % | sí |
| Media por grupo de lugar (9 grupos) | 13,4 % | 10,4 % | sí |
| Solo TUM (10) | 11,8 % | 9,4 % | no |
| Solo KITTI (5) | 15,5 % | 11,6 % | sí |
| h = 1 / h = 3 | 14,1 % / 11,4 % | 11,4 % / 8,6 % | sí / no |
| n = 4 (h = 1) | 9,7 % | 7,3 % | no |
| ε = 0,01 / 0,02 / 0,05 / 0,10 | 11,4 / 11,4 / 12,7 / 15,7 % | 8,3 / 8,5 / 9,5 / 13,0 % | no / no / no / sí |

En Open3D todas las variantes superan el 10 %: la más baja es n = 4, con una cota del 14,1 %. Ahí los paneles se refutan casi siempre, porque la configuración 1 diverge. Una refutación compra pocas ejecuciones opcionales.

**Lectura.** Con 22 unidades de test, la prueba confirmatoria no tiene garantizado el éxito. En desarrollo, el efecto es de unos 3 puntos sobre el umbral, con una desviación típica de 5 puntos. Ni el umbral ni la métrica se cambian: están sellados.

## Reglas frente al óptimo a posteriori

Ninguna razón se acerca a las garantías del peor caso para este panel (n = 8, h = 2): al autorizar, 2(h+1) = 6 para rondas y saldos y n+h+1 = 11 para cortes; al refutar, 2n = 16 para cortes y saldos. Las razones típicas no dicen nada sobre esas cotas. La tabla da la fracción media del coste del panel completo y la razón media (y máxima) frente al óptimo a posteriori, en precios visibles:

| Regla | ORB: fracción | ORB: razón (máx.) | Open3D: fracción | Open3D: razón (máx.) |
|---|---|---|---|---|
| Cortes | 86,9 % | 1,48 (2,30) | 78,2 % | 1,79 (3,52) |
| Saldos | 87,9 % | 1,54 (2,30) | 78,2 % | 1,79 (3,52) |
| Rondas | 92,3 % | 1,98 (3,29) | 87,2 % | 3,28 (4,95) |
| Más barato primero | 90,2 % | 1,74 (2,68) | 79,0 % | 1,85 (3,52) |
| Orden aleatorio fijo | 91,2 % | 1,77 (2,33) | 75,3 % | 1,27 (1,82) |

**Resultado negativo.** En Open3D, donde casi todo se refuta, el orden aleatorio fijo resultó más barato que la regla de cortes. Es coherente con la elección de regla de la [fase 3 local](resultados-fase3-local.md): la regla de cortes es la más barata cuando domina la autorización, no cuando domina el rechazo. La regla confirmatoria se eligió antes del sellado y no cambia.

## Ruido de repetición y η (fijado para test)

Por el §5, η se duplica si el percentil 90 de |ΔATE| entre dos ejecuciones nominales repetidas de la misma configuración supera η/2 (`eta.json`).

| Backend · conjunto | Repeticiones | P90 de \|ΔATE\| | η sellado | η para test |
|---|---|---|---|---|
| ORB · KITTI | 3 | 0,047 m | 0,20 m | **0,20 m** |
| ORB · TUM | 9 | 0,0060 m | 0,005 m | **0,010 m** (duplicado) |
| Open3D · TUM | 9 | 0 m | 0,005 m | 0,005 m |

Las repeticiones de Open3D con la configuración local dieron trayectorias idénticas. En cambio, las repeticiones de la configuración 1, que diverge, difieren mucho entre sí (hasta 92 m de ATE en fr2_pioneer_slam). Una divergencia amplifica diferencias numéricas mínimas, así que Open3D no es determinista cuando diverge.

## P1 en desarrollo (descriptivo) y calibración

| | ORB-SLAM3 | Open3D |
|---|---|---|
| Unidades con referencia | 13 | 10 |
| Geometría indefinida | 1 | 1 |
| Comparaciones dañinas (con η final) | 1 | 5 |
| Autorizar y dañar | 0 | 0 |
| Cota superior Clopper–Pearson 95 % | 20,6 % | 25,9 % |
| La misma cota, solo con geometría definida | 22,1 % (12) | 28,3 % (9) |
| Criterio relativo ΔATE/ATE local > 10 %: autorizar y dañar | 2 de 12 (cota 43,8 %) | 0 de 9 (cota 28,3 %) |
| Rechazadas sin daño / rechazadas | 6/8 (6/7 con geometría definida) | 3/9 (3/8 con geometría definida) |

- **ORB-SLAM3.** La única comparación dañina fue el par de control en KITTI 01: la configuración 1 empeora el ATE en 1,82 m. El panel la rechazó (ν = 7). Con η × 0,5 y η × 1,5 el resultado es el mismo.
- **Open3D.** La configuración 1 (umbral de profundidad de 0,03 m y término solo fotométrico) diverge en 5 unidades, con incrementos de ATE de 0,03 m a 1881 m. El panel rechazó las cinco.
- **Criterio relativo (§5).** Con ORB-SLAM3 se autorizaron dos comparaciones que lo superan: la transferencia de TUM fr1_plant (+2,1 mm sobre 15,4 mm, +14 %) y el par de control de fr3_structure_notexture_near (+1,65 mm sobre 13,2 mm, +12,5 %), porque allí las dos búsquedas coincidieron. Las dos están por debajo del ruido de repetición de TUM, cuyo P90 es 6,0 mm, y de η. Con ATE de un centímetro, el criterio relativo mide sobre todo ese ruido.
- **Conservadurismo.** El certificado rechaza a menudo transferencias que no dañan la geometría: 6 de 8 rechazos en ORB-SLAM3 y 3 de 9 en Open3D; sin contar la unidad con geometría indefinida, 6 de 7 y 3 de 8. El proxy de estabilidad apenas se relaciona con la diferencia de ATE. La correlación de Spearman entre la diferencia media del proxy y ΔATE es ρ = −0,16 en ORB (12 unidades) y +0,20 en Open3D (9 unidades). El certificado garantiza una propiedad del proxy, no de la trayectoria, como ya se vio en el piloto.
- **Calibración descriptiva.** La prueba binomial de secuencia fija no certifica ningún margen: con 13 escenas, el primer margen (0,01) da p = 0,121 en ORB, y con 10 escenas da p = 0,197 en Open3D. Era lo esperado, porque β = 0,15 necesita al menos 19 escenas independientes. Por eso P1 es descriptivo.

## Incidencias

- **Desviación 1** (antes del sorteo): recuento de inliers con una máscara sin inicializar ([decisiones](decisiones.md#apéndice--desviaciones-del-protocolo-v2-sellado)).
- **Desviación 2**: `breaking_gamma` fraccionario no se podía serializar. Dos decisiones se recalcularon desde los replays guardados, sin ejecuciones nuevas.
- **Sin efecto sobre los datos.** Hubo dos fallos de orquestación. Primero, el script de lanzamiento metió la ruta `--dev-out` en el nombre del log, y todas las unidades de Open3D fallaron antes de empezar. Se relanzaron sin cambios en el código del estudio. Segundo, `references()` tapaba el módulo `datasets` con un parámetro del mismo nombre. Se corrigió con pruebas antes de descargar ninguna referencia (`2d8f6d1`).
- **Geometría indefinida en TUM fr2_large_no_loop.** La referencia publicada tiene un hueco de 90 s (de t = 8 s a t = 98 s), y la ventana de evaluación (21–31 s) cae dentro. El protocolo cuenta esa unidad como geometría indefinida. Lo mismo puede pasar en test con secuencias TUM de la misma sala.

## Limitaciones que deja esta fase

1. La comprobación de lugar tiene poca sensibilidad ([controles](../results/fase3/place-controls.json)): un resultado negativo apenas prueba que las unidades de test visiten lugares nuevos.
2. Más de la mitad de las decisiones se toman sobre el par de control, porque la búsqueda transferida coincide con la local.
3. El proxy de estabilidad no predice el daño geométrico a esta escala. P1 mide sobre todo cuándo el panel detecta configuraciones que divergen.
4. El ahorro de ORB-SLAM3 queda cerca del umbral, y su conclusión depende de ε, h, n y del conjunto de datos.

## Reproducción

```bash
# Paso 3.1, decisiones (ver README, sección Fases 3 y 4)
python -m experiments.phase3_study unit --phase dev --dataset kitti --unit 07 --data DATA --vocab ORBvoc.txt
python -m experiments.phase3_study unit --phase dev --dataset tum --unit freiburg3_teddy --data DATA --vocab ORBvoc.txt \
    --backend open3d --out results/fase3/open3d --dev-out results/fase3/open3d
# Paso 3.2, después del commit de las decisiones
python -m experiments.phase3_study evaluate --phase dev ...   # cada unidad con referencia
python -m experiments.phase3_study references --phase dev --data DATA --refs REFS [--backend open3d --out results/fase3/open3d]
python -m experiments.phase3_study geometry --phase dev ...   # cada unidad con referencia
python -m experiments.phase3_analysis results/fase3 --phase dev
python -m experiments.phase3_analysis results/fase3/open3d --phase dev
python -m experiments.phase3_report results/fase3 --prefix dev --tag Orb
python -m experiments.phase3_report results/fase3/open3d --prefix dev --tag Dense
```

`phase3_analysis` reproduce cada panel desde los átomos guardados y aborta si la decisión o el ahorro no coinciden con los sellados.
