# Razón competitiva de la auditoría por rondas en Lean 4

Para un panel con dos brazos de tamaño $n$, un entero $0\le h<n$ y precios no negativos, la auditoría por rondas gasta a lo sumo $2(h+1)C^*$ al autorizar. Aquí $C^*$ es el precio del certificado más barato si se conocieran de antemano los valores verdaderos. Para cada $n,h$ del rango y cada política determinista correcta, existe un panel con $C^*=1$ en el que esa política necesita al menos $2(h+1)$ consultas de precio unitario. Ambas cotas juntas dan la razón determinista óptima de peor caso. [Demostración matemática de la sección 9](../docs/teoria.md#9-competitividad)

## Compilar

Desde la raíz del repositorio, con Lean 4 y Lake instalados mediante Elan, ejecutar

```sh
cd formal
lake build
```

El archivo `lean-toolchain` fija Lean 4.19.0. Si Elan aún necesita esa versión, la descarga en la primera ejecución. El proyecto usa únicamente la biblioteca estándar de Lean. Lake trata los avisos como errores y comprueba que las declaraciones principales dependen exclusivamente de `propext`, `Classical.choice` y `Quot.sound`. Una prueba incompleta mediante `sorry` hace fallar esa comprobación. [Control de axiomas](Prism.lean)

## Qué comprueba Lean

| Declaración | Enunciado que comprueba el núcleo |
|---|---|
| `Prism.theorem10c_upper` | Para cada realización segura existe un certificado de coste mínimo y la auditoría puede terminar. Toda ejecución que siga rondas legales hace como máximo $2(h+1)$ rondas y satisface la cota de gasto, incluidos los empates y $C^*=0$. |
| `Prism.nextBatch_uses_only_history` y `Prism.nextBatch_legal` | Existe un selector determinista de la siguiente ronda. Si dos realizaciones coinciden en todo lo observado, devuelve la misma elección. Si hay una realización verdadera certificable y aún hace falta comprar, selecciona una ronda legal. |
| `Prism.theorem9_lower` | En la familia binaria con $h+1$ filas activas por brazo, para cada árbol de consultas determinista correcto existe una entrada aceptada con un certificado óptimo de coste uno y al menos $2(h+1)$ consultas. |
| `Prism.balance_authorize` | Proposición 10f, lado de autorizar. Con precios naturales, en todo prefijo de la regla de saldos el gasto es a lo sumo $2(h+1)$ veces el precio de la parte pendiente de cualquier certificado verdadero $O$. Con $O$ óptimo, eso es $2(h+1)C^*$. |
| `Prism.balance_refute` y `Prism.balance_refute_ratio` | Proposición 10f, lado de refutar. Si cada testigo es el más barato por precio original, cada compra cuesta a lo sumo el precio pendiente de cualquier refutación verdadera $B$. Hay a lo sumo $\lvert U_0\rvert\le2n$ compras, así que el gasto es a lo sumo $2nR^*$. |
| `Prism.prop10e` | Proposición 10e. Con $n=1$, $h=0$, la fila transferida en $[1,2]$ a precio $M$ y la local en $[0,1]$ a precio 1, la fila local sola es una refutación de precio 1 y ninguna es más barata. Toda primera ronda legal de la regla por rondas cuesta $M+1$. |

En la **cota superior**, un panel es el producto de los dominios de sus coordenadas. Cada arista dañina depende de sus dos extremos. Una realización es segura si carece de un emparejamiento dañino con $h+1$ aristas disjuntas. Lean construye un testigo negativo compatible justo antes de la última compra de un prefijo. Demuestra que todas las rondas de ese prefijo consultan al menos un extremo todavía pendiente del mismo testigo y que cada ronda cuesta a lo sumo lo que costaría un certificado verdadero óptimo. La facturación usa suma y orden de precios no negativos, sin redondeo ni división. El código incluye la especialización a costes naturales y un panel de intervalos enteros cerrados con daño estricto $a_i-\varepsilon>b_j$. [Cota superior](Rounds.lean)

En la **cota inferior**, Lean demuestra la equivalencia del predicado con el OR de los $2(h+1)$ extremos activos. Las filas de relleno permiten cualquier $n\ge h+1$. Sobre el recorrido de respuestas adversas de un árbol, se elige un bit útil que aún no ha sido consultado en las primeras $2(h+1)-1$ consultas. Cambiar sólo ese bit obliga a autorizar y conserva el historial hasta dicha posición. Revelar ese bit habría bastado. El lema `binary_edge_strict` verifica la representación del daño mediante la comparación estricta entre pérdidas cero y uno. [Cota inferior](Sharpness.lean)

En la **regla de saldos** (`Balance.lean`), una ejecución es cualquier sucesión de pasos que elige un testigo de refutación posible. Ese testigo son los extremos pendientes de un emparejamiento dañino en una realización compatible que es favorable en los demás pendientes. En cada paso se resta la misma cantidad a los saldos del testigo sin dejar ninguno negativo, y se revela un vértice cuyo saldo llega a cero.
- El lado de autorizar vale para cualquier elección de testigo.
- El lado de refutar exige que el testigo sea el más barato por precio original, como en `run_policy(rule="balance")`.

El paso clave, `BWitness.hits`, demuestra que todo testigo corta la parte pendiente de todo certificado verdadero, por rectangularidad. Los precios son naturales: los racionales se reducen a este caso multiplicando por un denominador común.

La formalización describe `rounds` por su especificación matemática de comprar un certificado optimista completo de coste mínimo en cada ronda. La correspondencia del código Python con esa especificación cuenta con las pruebas del repositorio. La Conjetura 10 para `cuts`, que vuelve a elegir después de cada vértice, conserva su estado abierto para los valores intermedios de $h$. [Implementación Python](../prism/policy.py) · [Pruebas de competitividad](../tests/test_competitividad.py)
