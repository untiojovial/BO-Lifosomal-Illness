# Teoría de PRISM: certificar daño acotado cuando el emparejamiento es desconocido

Borrador de la fase 1, 1 de diciembre de 2026. Cada enunciado lleva su estado:

- **conocido**, con la cita;
- **demostrado aquí**;
- **conjetura**.

Todos tienen una comprobación computacional independiente en [`tests/test_prism.py`](../tests/test_prism.py), que compara contra enumeración exhaustiva. El código está en [`prism/`](../prism). La prioridad bibliográfica se discute en [fase0-prioridad.md](fase0-prioridad.md).

## 0. Modelo y notación

- Un panel tiene $n$ filas por brazo, con pérdidas $a_1,\dots,a_n$ (configuración transferida) y $b_1,\dots,b_n$ (configuración local). La fila $i$ de ambos brazos comparte la perturbación física, y esa es la diagonal.
- El margen es $\varepsilon\ge 0$. Escribimos $r_i := a_i-\varepsilon$. El par $(i,j)$ es **dañino** si $r_i > b_j$ (desigualdad estricta).
- $\Pi_n$ es el conjunto de matrices no negativas $n\times n$ con sumas de fila y de columna $1/n$, es decir, los acoplamientos de las dos marginales empíricas. El daño de un acoplamiento es $R(P)=\sum_{ij}P_{ij}\,\mathbf 1[r_i>b_j]$.
- La tolerancia es $h=\lfloor n\delta\rfloor$. Bajo acoplamiento libre se autoriza si $\max_{P\in\Pi_n}R(P)\le\delta$. Escribimos $\nu := n\max_P R(P)$.
- El **grafo de daño** $G$ es bipartito, de filas a columnas, con una arista cuando $r_i>b_j$. Los vecindarios $N(i)=\{j: b_j<r_i\}$ están anidados según $r_i$, así que $G$ es un grafo de cadena.
- Para un corte $t\in\mathbb R\cup\{-\infty\}$ definimos $c_t := \#\{i: r_i>t\}+\#\{j: b_j<t\}$.

## 1. Lema 1 (Makarov discreto)

**Estado: conocido.** Es la Proposición 1 del informe. Zhang y Richardson ([arXiv:2405.08806](https://arxiv.org/abs/2405.08806)) corrigen afirmaciones de agudeza de estas cotas con marginales discretas. La prueba combinatoria de abajo, con desigualdad estricta y marginales empíricas uniformes, es exacta en este caso.

$$\nu \;=\; \min_{t\in\{-\infty\}\cup\{r_i\}} c_t.$$

Es la versión para marginales finitas de la cota de Makarov (1982), Rüschendorf (1981) y Frank, Nelsen y Schweizer (1987). Kallus (2022, lema 4) la usa para acotar la fracción dañada; con nuestra notación, la cota es $\sup_P P(U-V<\delta)=\min\{1,\;1+\inf_y\,[P(U<y+\delta)-P(V\le y)]\}$ (el ínfimo nunca es positivo, porque la diferencia tiende a $0$ cuando $y\to-\infty$). Damos la prueba combinatoria porque fija la desigualdad estricta y la reutilizan las secciones siguientes.

*Demostración.*
1. Por Birkhoff–von Neumann, los puntos extremos de $\Pi_n$ son matrices de permutación divididas por $n$, y $R$ es lineal. El máximo se alcanza en una permutación, cuyos pares dañinos forman un emparejamiento de $G$. A la inversa, todo emparejamiento se completa a una permutación con al menos tantos pares dañinos. Por tanto $\nu$ es el emparejamiento máximo de $G$.
2. Por el teorema de König, $\nu$ es igual a la cubierta mínima por vértices.
3. Cada $C_t=\{i:r_i>t\}\cup\{j:b_j<t\}$ es una cubierta. Si la fila $i$ de una arista $(i,j)$ no está en $C_t$, entonces $b_j<r_i\le t$, así que la columna $j$ sí está.
4. Sea $C$ una cubierta mínima. Si contiene todas las filas, $|C|\ge n=|C_{-\infty}|$. Si no, sea $t=\max\{r_i: i\notin C\}$, alcanzado en la fila $i_0$. Las filas con $r_i>t$ están en $C$. Las columnas con $b_j<t=r_{i_0}$ son vecinas de $i_0\notin C$, así que también están en $C$. Entonces $C_t\subseteq C$. ∎

## 2. Monotonía y extremos del rectángulo

**Estado: inmediato.** $\nu$ crece con cada $a_i$ y decrece con cada $b_j$, porque solo aparecen aristas. Si cada pérdida está en un intervalo cerrado, el peor daño posible es $\nu(a^+,b^-)$ y el mejor es $\nu(a^-,b^+)$, y ambos se alcanzan.

## 3. Lema 2: estadísticos de orden

**Estado: demostrado aquí. Probablemente folclore.**

Ordenamos $r_{(0)}\ge\dots\ge r_{(n-1)}$ y $s_{[0]}\le\dots\le s_{[n-1]}$, donde $s=b$. Entonces, para $0\le k\le n$,

$$\nu\ge k \iff r_{(i)}>s_{[k-1-i]}\ \text{ para todo } i<k.$$

Por tanto, **se autoriza ($\nu\le h$) si y solo si existe $i\in\{0,\dots,h\}$ con $r_{(i)}\le s_{[h-i]}$.**

*Demostración.*
- (⇐) Los pares $(r_{(i)},s_{[k-1-i]})$ para $i<k$ forman un emparejamiento dañino de tamaño $k$.
- (⇒) Sea $M$ un emparejamiento dañino de tamaño $k$ y fijemos $i<k$. Entre las $k$ filas de $M$, las $k-i$ con menor $r$ tienen $r\le r_{(i)}$. Sus parejas son $k-i$ columnas distintas con $b<r\le r_{(i)}$. Así que la $(k-i)$-ésima columna más pequeña cumple $s_{[k-1-i]}<r_{(i)}$. ∎

Autorizar bajo acoplamiento libre es, por tanto, una disyunción de $h+1$ comparaciones entre estadísticos de orden. Con $h=0$ se reduce a $\max_i a_i-\varepsilon\le\min_j b_j$. Esto conecta el problema con la selección bajo incertidumbre (Kahan, 1991; Feder et al., 2003). Implementación: `prism.max_harm_order`.

## 4. Teorema 2: coste mínimo del certificado

**Estado: demostrado aquí, con precios no negativos arbitrarios.** El informe lo da como ec. (2).

**Datos.** Los vértices $v$ son las $2n$ filas de ambos brazos. Cada uno tiene un intervalo cerrado $[\ell_v,u_v]$, un precio $c_v\ge0$ y un valor verdadero $x_v$. Revelar el conjunto $A$ descubre $x_A$. $A$ es un **certificado** si $\nu(y)\le h$ para toda realización $y$ del rectángulo con $y_A=x_A$. Por la sección 2, eso equivale a $\nu(w^A)\le h$, donde $w^A$ toma $x_v$ en $A$, $u_v$ en las filas transferidas sin revelar y $\ell_v$ en las locales sin revelar.

**Conjuntos por corte.** Para cada corte $t$ definimos:
- $U_t$: los vértices contados en su extremo desfavorable, es decir, filas transferidas con $u_v-\varepsilon>t$ y locales con $\ell_v<t$. Escribimos $m_t=|U_t|$;
- $E_t(x)\subseteq U_t$: los que dejarían de contarse al revelarlos, es decir, transferidas con $x_v-\varepsilon\le t<u_v-\varepsilon$ y locales con $\ell_v<t\le x_v$;
- $S_k(E)$: la suma de los $k$ precios menores de $E$, con $S_k=0$ si $k\le0$ y $S_k=\infty$ si $k>|E|$.

$$C^*(x,h)\;=\;\min_t\; S_{(m_t-h)^+}\big(E_t(x)\big).$$

*Demostración.* Para todo $A$ se cumple la identidad $c_t(w^A)=m_t-|A\cap E_t(x)|$. La razón es esta:
- un vértice fuera de $U_t$ no cuenta en su peor extremo, así que tampoco cuenta en ningún punto de su intervalo;
- uno de $U_t\setminus E_t$ cuenta tanto en el peor extremo como en $x$;
- uno de $E_t$ cuenta si y solo si sigue sin revelar.

Por el Lema 1, $A$ certifica si y solo si existe $t$ con $m_t-|A\cap E_t|\le h$.
- (≥) Si $A$ certifica en $t$, entonces $|A\cap E_t|\ge(m_t-h)^+$, así que $c(A)\ge S_{(m_t-h)^+}(E_t)$.
- (≤) En el corte que minimiza, los $(m_t-h)^+$ vértices más baratos de $E_t$ son un certificado. ∎

Con el corte fijo, el problema es elegir los $k$ más baratos de un conjunto (un matroide uniforme). Por eso la prueba es corta. Lo que no es inmediato es que basta minimizar sobre un solo corte, y eso se debe al Lema 1.

**Antecedente.** El mismo patrón aparece en Sui y Tang (2026, [arXiv:2610.14996](https://arxiv.org/abs/2610.14996), Teorema 2) para la selección top-k con intervalos cartesianos. Allí una prueba de un corte es necesaria y suficiente, y el certificado mínimo suma, en cada corte, los presupuestos más baratos de cada fila. Lo específico de este teorema es el predicado: el daño en el peor emparejamiento, cuyo corte procede del Lema 1.

## 5. Cortes candidatos y barrido en O(n log n)

**Lema.** El mínimo se alcanza en $T=\{-\infty\}\cup\{u_v-\varepsilon,\,x_v-\varepsilon\}_{\text{transf.}}\cup\{\ell_v,\,x_v\}_{\text{local}}$.

*Demostración.* Para las filas transferidas, la pertenencia a $U_t$ y a $E_t$ es la indicatriz de intervalos cerrados por la izquierda: $(-\infty,u-\varepsilon)$ y $[x-\varepsilon,u-\varepsilon)$. Para las locales, de intervalos abiertos por la izquierda: $(\ell,\infty)$ y $(\ell,x]$.

Entre dos puntos consecutivos de $T$ todo es constante. En un punto $\tau$, las filas transferidas toman el valor del tramo de la derecha y las locales el del tramo de la izquierda. Pasar de $\tau$ al tramo siguiente solo puede:
- añadir locales a $U$, quizá también a $E$;
- sacar locales de $E$ sin sacarlas de $U$.

Ninguno de los dos cambios reduce $S_{(m-h)^+}(E)$. Si se añade $v$ a $U$ y a $E$, sube $k$ en uno y se añade $v$, y $S_{k+1}(E\cup\{v\})\ge S_k(E)$ porque los precios son ≥ 0. ∎

**Proposición 4 (barrido).** $C^*$ se calcula en $O(n\log n)$. Se recorre $T$ en orden y se mantienen $m$ y $E$ con dos árboles de Fenwick indexados por el rango del precio: uno cuenta y otro suma. $S_k$ se obtiene por *binary lifting* en $O(\log n)$. Los eventos de filas transferidas en $\tau$ se aplican antes de evaluar $\tau$, y los de locales después. Implementación: `prism.sweep_cost`. Las pruebas detectan la mutación que invierte ese orden en 122 de 600 paneles aleatorios.

## 6. Corolario 3: cota prospectiva y regla de parada

**Estado: demostrado aquí.** Sea $x^{fav}$ la realización más favorable: $\ell_v$ en las transferidas y $u_v$ en las locales. Entonces

$$C_{pos}:=C^*(x^{fav},h)=\min_{x\ \text{compatible}}C^*(x,h).$$

*Demostración.* $m_t$ no depende de $x$, y $E_t(x)\subseteq E_t(x^{fav})$ para todo $x$ compatible. Para una fila transferida, $x-\varepsilon\le t$ implica $\ell-\varepsilon\le t$. Para una local, $x\ge t$ implica $u\ge t$. $S_k$ es antítona respecto a la inclusión, y $x^{fav}$ es compatible. ∎

**Regla de parada** (`prism.run_policy`):
- si el certificado optimista no pide revelar nada, la información actual ya certifica: **autorizar**;
- si $C_{pos}=\infty$, ninguna realización compatible certifica: **rechazar por imposibilidad**;
- si $C_{pos}$ supera el crédito restante, ningún orden de auditorías puede certificar con ese crédito: **rechazar por presupuesto**.

El criterio correcto para autorizar es que el certificado esté vacío, no que cueste 0. Con vértices de precio 0 son cosas distintas. Hay una prueba que lo cubre.

## 7. Proposición 5: composición por estratos

**Estado: estándar.** Es la ec. (4) del informe. Los estratos $g$ son disjuntos, con acoplamiento libre dentro de cada uno, y el daño total permitido es $H$. Entonces

$$C(H)=\min_{\sum_g h_g\le H}\sum_g C_g(h_g).$$

*Demostración.* Los peores daños de los estratos se suman, porque se elige un acoplamiento extremo en cada uno. $A$ certifica si y solo si $\sum_g\tau_g(A_g)\le H$. Tomando $h_g=\tau_g(A_g)$ se ve que $c(A)\ge\sum_g C_g(h_g)$, y la unión de certificados por estrato da la otra desigualdad. ∎

Se calcula por programación dinámica. Implementación: `prism.stratified_cost`.

## 8. Acoplamiento parcialmente conocido: la familia $\Pi_\gamma$

**Estado: demostrado aquí. Hay que revisar la literatura de cotas de Fréchet con información de dependencia.**

**Definición.** $\Pi_\gamma=\{P\in\Pi_n: P_{ii}\ge(1-\gamma)/n\ \forall i\}$. Es decir, cada fila conserva al menos una fracción $1-\gamma$ de su masa con su pareja física. Con $\gamma=0$ es la diagonal y con $\gamma=1$ el acoplamiento libre. El acoplamiento independiente pertenece a $\Pi_\gamma$ si y solo si $\gamma\ge1-1/n$.

**Lema 6.** $\Pi_\gamma=\{(1-\gamma)I/n+\gamma Q:\ Q\in\Pi_n\}$.

*Demostración.* La inclusión ⊇ es inmediata. Para ⊆ con $\gamma>0$, $Q=(P-(1-\gamma)I/n)/\gamma$ es no negativa y tiene sumas $1/n$. Con $\gamma=0$ la restricción obliga a $P=I/n$. ∎

**Proposición 7.** Sea $d$ el número de pares dañinos en la diagonal. Entonces $n\max_{P\in\Pi_\gamma}R(P)=(1-\gamma)\,d+\gamma\,\nu$, que es no decreciente en $\gamma$ porque los pares dañinos de la diagonal forman un emparejamiento y así $d\le\nu$.

El **emparejamiento de ruptura** es el mayor $\gamma$ con $(1-\gamma)d+\gamma\nu\le B$, donde $B=n\delta$:
- vale 1 si $\nu\le B$;
- no existe si $d>B$;
- en otro caso vale $(B-d)/(\nu-d)$.

Se informa junto a cada decisión, como parámetro de sensibilidad al estilo de Rosenbaum. Implementación: `prism.breaking_gamma`.

**Teorema 8 (coste de certificar bajo $\Pi_\gamma$).** $C^*_\gamma(x,B)=\min\{c(A): (1-\gamma)d(w^A)+\gamma\nu(w^A)\le B\}$ se calcula de forma exacta en $O(n^4)$.

*Demostración.*
1. Por el Lema 1 y porque $\gamma\ge0$, la condición equivale a que exista $t$ con $(1-\gamma)d(w^A)+\gamma c_t(w^A)\le B$.
2. Con $t$ fijo, el par $(i,n+i)$ influye en $d$ y en $c_t$ solo a través de $A\cap\{i,n+i\}$, que tiene cuatro opciones. Una programación dinámica sobre los $n$ pares, con estado $(D,M)\in[0,n]\times[0,2n]$, da el coste mínimo de cada combinación alcanzable.
3. Basta recorrer $t\in T$, porque para cada $A$ el mínimo en $t$ de $c_t(w^A)$ se alcanza en $\{-\infty\}\cup\{w^A_v\}\subseteq T$. ∎

Tres propiedades más:
- $C^*_\gamma$ no decrece con $\gamma$;
- con $\gamma=1$ coincide con el Teorema 2 para $h=\lfloor B\rfloor$;
- su versión con $x^{fav}$ es una cota prospectiva, como en el Corolario 3.

Implementación: `prism.gamma_certificate_cost`.

## 9. Competitividad

Una regla de auditoría es **válida** si solo autoriza con un certificado, y **completa** si autoriza toda realización certificable cuando el crédito es ilimitado. Es **α-competitiva** si, para toda instancia certificable, gasta como mucho $\alpha\cdot C^*(x,h)$.

*Antecedente.* Es el argumento estándar del OR con intervalos cerrados (Charikar et al., 2000; Sui y Tang, 2026, apéndice H). La Proposición 4 de Sui y Tang (2026) da la cota $n$ frente a 1, y $(n+1)/2$ aleatorizada, con el mismo argumento de búsqueda en intervalos cerrados. Por eso descartan una razón competitiva universal para su problema. Aquí el testigo de refutación tiene como mucho $2(h+1)$ vértices, y eso permite cotas ajustadas (Teoremas 9 y 10c, Proposición 10f).

**Teorema 9 (cota inferior). Estado: demostrado aquí.** Para todo $h\ge0$ y $n\ge h+1$:
- ninguna regla determinista válida y completa es mejor que $2(h+1)$-competitiva, ni siquiera con precios unitarios y $\varepsilon=0$;
- ninguna regla aleatorizada baja de $h+\tfrac32$ frente a un adversario que no la observa.

*Demostración.* Tomamos $h+1$ filas por brazo con intervalo $[0,1]$. Si $n>h+1$, el resto de pares son exactos e inocuos: transferidas en 0 y locales en 1. Sin revelar, las transferidas valen 1 y las locales 0, y hay un emparejamiento dañino perfecto de tamaño $h+1>h$. Revelar una transferida con valor 0, o una local con valor 1, deja como mucho $h$ filas que pueden dañar. Por el Lema 2, eso certifica.

El predicado es, por tanto, el OR de $2(h+1)$ indicadores. El adversario responde con el valor inútil (1 en las transferidas, 0 en las locales) hasta que queda un solo vértice, y ese lo hace útil. Antes de eso la realización "todo inútil" sigue siendo compatible y no certificable, así que una regla válida no puede autorizar. Pero tampoco puede rechazar, porque la instancia es certificable y la regla es completa. Paga $2(h+1)$ cuando el óptimo es 1.

Para la versión aleatorizada, con el vértice útil en una posición uniforme, cualquier orden necesita en media $(2(h+1)+1)/2$ consultas, y se aplica el principio de Yao. ∎

La Proposición 3 del informe es el caso de un solo brazo, con cota $h+1$. Prueba: `test_two_sided_or_adversary`.

**Conjetura 10 (regla secuencial de cortes). Estado: demostrada para $h=0$ y $h=n-1$, abierta para $1\le h\le n-2$.** Se conjetura que `run_policy(rule="cuts")`, que vuelve a calcular el certificado optimista después de *cada* consulta, gasta a lo sumo $2(h+1)C^*(x,h)$ en toda realización certificable con precios no negativos. Suponemos crédito ilimitado en las comparaciones de competitividad.

**Proposición 10b (caso $h=0$). Estado: demostrado aquí.** Para precios no negativos arbitrarios, la regla secuencial gasta a lo sumo $2C^*(x,0)$. Vale para cualquier desempate e incluso si se compra cualquier vértice del certificado optimista de coste mínimo.

*Demostración.* Fijemos una realización certificable $x$, un certificado verdadero óptimo $O$ y el certificado optimista de mínimo coste $S$ en el estado actual. Si ponemos $S$ en sus extremos favorables, el peor grafo compatible no tiene ninguna arista. Al sustituir el extremo favorable del vértice comprado $v\in S$ por $x_v$, las únicas aristas que pueden aparecer son incidentes en $v$. Sea $D$ el conjunto de sus extremos opuestos. Ninguno está revelado ni pertenece a $S$: en cualquiera de esos casos estaría en su valor real o en un valor al menos tan favorable como el real, y ninguna pareja de $x$ es dañina.

Para cada $u\in D$, fijar $v$ a $x_v$ y mantener $u$ en su extremo desfavorable deja una arista dañina cualquiera que sea el resto del panel. Por eso $u\in O$: si faltase, la realización igual a $x$ salvo en $u$ sería compatible con $O$ y dañina. Además, tras la compra, todo certificado optimista debe incluir $u$ mientras siga sin revelar. Por tanto los conjuntos $D$ que aparecen en pasos distintos son disjuntos. Revelar favorablemente $(S\setminus\{v\})\cup D$ en el estado siguiente elimina todas las aristas: en cada pareja nueva el vecino pasa a un valor al menos tan favorable como el real. Así, con $c(D)=\sum_{u\in D}c_u$,

$$C_{\rm pos}^{\rm siguiente}\le C_{\rm pos}^{\rm actual}-c_v+c(D).$$

Sumando hasta autorizar, el gasto es a lo sumo $C_{\rm pos}^{\rm inicial}+\sum_D c(D)\le C^*(x,0)+c(O)=2C^*(x,0)$. Si $C^*=0$, todas las compras cuestan cero. El Teorema 9 alcanza el factor 2. Para $h=n-1$, cada una de las a lo sumo $2n$ compras cuesta como máximo el certificado optimista actual, de coste a lo sumo $C^*$; esto demuestra el otro extremo de la conjetura. ∎

**Teorema 10c (regla por rondas). Estado: demostrado aquí.** *Antecedente:* el argumento de que todo certificado corta toda refutación es clásico en la evaluación de funciones monótonas con precios (Charikar et al., 2000; Cicalese y Laber). La cota $2d$ de Erlebach, Hoffmann y Kammer (2016) para conjuntos de tamaño $d$ es la misma plantilla con $d=h+1$. Para todo $0\le h<n$, existe una regla determinista cuya razón al autorizar es exactamente $2(h+1)$ en el peor caso. Al principio de cada ronda, `run_policy(rule="rounds")` aplica las paradas del Corolario 3. Si procede comprar, fija el certificado optimista mínimo completo y revela todos sus vértices antes de volver a decidir. Cada ronda paga como máximo $C^*(x,h)$ en una realización certificable, porque los vértices aún pendientes de cualquier certificado verdadero inicial siguen bastando si se revelan favorablemente.

*Demostración del número de rondas.* Si hubo compras, elijamos una realización negativa $z$ compatible justo antes de la última ronda. Existe porque, de lo contrario, el estado ya autorizaría. En $z$ hay un emparejamiento dañino de tamaño $h+1$; fijar a sus valores en $z$ los $2(h+1)$ extremos $W$ basta para forzar rechazo. La misma $z$ era compatible antes de cada ronda anterior. En cualquiera de esas rondas, incluida la última, su certificado optimista $S$ tiene que contener algún vértice de $W$ aún sin revelar. Si fueran disjuntos, podríamos combinar los valores favorables de $S$, los de $z$ en $W$ y las respuestas ya observadas, por la hipótesis rectangular. La combinación autorizaría por $S$ y contendría el emparejamiento dañino de $W$. Como cada ronda compra todo $S$, consume un vértice distinto de $W$. Hay a lo sumo $2(h+1)$ rondas, incluso con compras gratuitas. El Teorema 9 aporta la cota inferior. ∎

**Verificación en Lean 4.** `Prism.theorem10c_upper` comprueba la cota para precios no negativos y todo desempate entre certificados optimistas mínimos. `Prism.theorem9_lower` comprueba la cota inferior determinista con la familia OR para cada $n\ge h+1$. Ambas demostraciones se compilan con `lake build` desde `formal/`. [Demostraciones e instrucciones](../formal/README.md)

La regla por rondas establece la razón determinista óptima **al autorizar**. Al refutar no está acotada (Proposición 10e), así que no sirve por sí sola como regla del protocolo. La prueba usa que se compra todo $S$; al recalcular el corte tras su primer vértice se podría abandonar $S$ antes de tocar $W$. Las comprobaciones de ambas políticas están en [las pruebas de competitividad](../tests/test_competitividad.py). También queda probado un subcaso para $h$ intermedio: si todos los precios son iguales y positivos y un solo vértice verdadero certifica, el coste optimista en cada estado pendiente es a lo sumo ese precio. Luego cada certificado optimista mínimo contiene exactamente un vértice y ambas reglas coinciden. En particular, una búsqueda de contraejemplos con precios unitarios debe permitir que el certificado verdadero mínimo contenga al menos dos vértices.

**Proposición 10d (cota general para la regla secuencial).** En toda realización certificable con $0\le h<n$ y precios no negativos, el gasto de `cuts` es a lo sumo $(n+h+1)C^*$. Además, si cada precio positivo supera $C^*/2$, la regla satisface la cota conjeturada $2(h+1)C^*$.

*Demostración.* El caso sin compras es inmediato. Si hay compras, fijemos una realización negativa compatible justo antes de la última consulta y los extremos $W$ de un emparejamiento dañino de tamaño $h+1$ en esa realización. En cada estado anterior, incluido el de la última consulta, el certificado optimista elegido $S$ contiene algún vértice aún pendiente de $W$, por la misma incompatibilidad de certificados usada en el Teorema 10c. Si el vértice comprado $v$ está fuera de $W$, entonces $S$ contiene al menos dos vértices y $v$ es el más barato. Por tanto $2c_v\le c(S)\le C^*$. Si $v$ está en $W$, basta la cota $c_v\le C^*$. Cada vértice se consulta a lo sumo una vez. Al sumar sobre los $2(h+1)$ vértices de $W$ y los $2n-2(h+1)$ restantes se obtiene $(n+h+1)C^*$. Bajo la hipótesis adicional sobre los precios, las compras fuera de $W$ son gratuitas. Esto prueba el segundo enunciado, incluido $C^*=0$. ∎

**Proposición 10e (comprar el certificado entero no es competitivo al refutar). Estado: demostrado aquí.** Para todo $M\ge1$ hay un panel con $n=1$, $h=0$ y $R^*=1$ en el que la regla por rondas gasta $M+1$. Si $M>1$, en el mismo panel la regla secuencial gasta exactamente $R^*$.

*Demostración.* Tomamos $\varepsilon=0$, la fila transferida en $[1,2]$ con precio $M$ y valor 1, y la local en $[0,1]$ con precio 1 y valor 0. Como $1>0$, el panel no certifica. Revelar sólo la local refuta: la transferida en su extremo favorable 1 sigue superando a 0, así que $R^*=1$.

El certificado optimista inicial necesita ambos vértices. La transferida sola, en su valor favorable 1, sigue dañando a la local en su peor valor 0. La local sola, en su valor favorable 1, sigue dañada por la transferida en su peor valor 2. Con los dos favorables, $1>1$ es falso, así que $S=\{\text{transferida},\text{local}\}$ y cuesta $M+1$.

La regla por rondas compra $S$ entero. Con $M>1$, la secuencial compra primero la local, que es la más barata, ve el 0 y se detiene por imposibilidad. ∎

Prueba: `test_rounds_is_not_competitive_when_refuting`. Verificado en Lean 4 (`Prism.prop10e`, [RoundsRefute.lean](../formal/RoundsRefute.lean)): la refutación mínima cuesta 1 y toda primera ronda legal cuesta $M+1$. La parte sobre la regla secuencial se comprueba solo con la prueba de Python. Por tanto, una regla que deba decidir en ambos sentidos tiene que equilibrar los dos lados. La regla secuencial es candidata: es $2n$-competitiva al refutar (Proposición 14) y $(n+h+1)$-competitiva al autorizar (Proposición 10d), con $2(h+1)$ conjeturado. Las cotas inferiores para cualquier regla determinista son $2n-h$ y $2(h+1)$. La Proposición 10f da una regla con las dos garantías a la vez.

**Proposición 10f (regla de saldos, con garantía en los dos sentidos). Estado: demostrado.** Propuesta de Codex (4 de diciembre de 2026), revisada aquí. **Antecedente:** en el lado de autorizar es el planificador primal-dual CAS-PD de Sui y Tang (2026, apéndice C.6), con $C_{alg}\le\Gamma_{run}C^*$, y la técnica de testigos con razón local (Halldórsson y de Lima, 2021; Bampis et al., 2021). Lo específico aquí es que $\Gamma\le2(h+1)$ de forma uniforme y el análisis del lado de refutar. Con precios no negativos y crédito ilimitado, la regla `run_policy(rule="balance")` gasta a lo sumo:
- $2(h+1)\,C^*(x,h)$ al autorizar, que alcanza la cota inferior del Teorema 9;
- $2n\,R^*(x,h)$ al refutar, que para $h=0$ alcanza la de la Proposición 14.

*Regla.* Cada vértice lleva un saldo $s_v$, que empieza en $c_v$. Un *testigo de refutación posible* es un conjunto $W$ de vértices pendientes tal que, con $W$ en sus extremos desfavorables, los demás pendientes en los favorables y lo revelado en sus valores, hay más de $h$ pares dañinos. En cada estado indeciso:
1. Elegir un testigo de **precio original** mínimo. Es la Proposición 13 aplicada a la completación desfavorable, así que tiene como mucho $2(h+1)$ vértices y se calcula por emparejamiento (`cheapest_witness`).
2. Restar $\delta=\min_{v\in W}s_v$ a cada saldo de $W$.
3. Revelar el primer vértice de $W$ cuyo saldo ha quedado en cero.

Existe testigo porque la completación desfavorable tiene un emparejamiento dañino de tamaño $h+1$ con algún extremo pendiente. Se revela un vértice por paso, así que la regla termina.

*Al autorizar.* Sea $O$ un certificado verdadero óptimo.
- **Todo testigo corta $O\setminus Q$.** Si no, por rectangularidad, la realización con lo revelado, $O$ en sus valores verdaderos y $W$ en sus desfavorables sería segura por $O$ y dañina por $W$.
- **Las reducciones cargadas a $O$ suman al menos $\sum_t\delta_t$**, porque cada paso reduce algún vértice de $O$. Como ningún saldo baja de cero, suman como mucho $c(O)$. Así, $\sum_t\delta_t\le C^*$.
- **Gasto.** Un vértice revelado ha recibido reducciones por exactamente su precio. Por eso el gasto es como mucho $\sum_t|W_t|\delta_t\le2(h+1)C^*$. ∎

*Al refutar.* Sea $B$ una refutación verdadera de coste $R^*$. En cada estado, los extremos en $B\setminus Q$ de un emparejamiento dañino de la realización ($B$ verdadero y los demás favorables) forman un testigo de como mucho $2(h+1)$ vértices y coste $\le R^*$. Llevarlos a sus extremos desfavorables no deshace el daño. Así, $c(W_t)\le R^*$, cada compra cuesta como mucho $R^*$ y hay como mucho $2n$ compras. ∎

*Los dos usos del precio.* El precio original elige el testigo y el saldo decide qué vértice revelar. Revisado por separado:
- **El saldo es imprescindible.** Si se revela el vértice más barato del testigo, se rompe la cota al autorizar. Con $n=2$, $h=0$, precios unitarios, transferidas en $[0,1]$ con valores $(0,1)$ y locales $[0,1]$ y $\{1\}$ con valor 1, se tiene $C^*=1$. Esa variante paga 3, por encima de la cota de 2, porque vuelve a elegir el mismo testigo y no recuerda que la local ya estaba medio pagada. La regla de saldos paga 2.
- **El precio original para elegir el testigo no es imprescindible.** Elegirlo por saldo también da las dos cotas. La prueba al autorizar no depende de cómo se elige el testigo. Al refutar, el testigo elegido por saldo cuesta en saldo $\le R^*$. La primera vez que un vértice entra en un testigo su saldo es aún su precio original, así que todo vértice comprado cuesta $\le R^*$.

**Verificación en Lean 4.** `Prism.balance_authorize` y `Prism.balance_refute_ratio` ([Balance.lean](../formal/Balance.lean)) comprueban las dos cotas con precios naturales, sin `sorry` ni axiomas nuevos. La cota al autorizar se demuestra para cualquier elección de testigo, así que cubre también la variante "testigo por saldo". Al refutar se usa que el testigo es el más barato por precio original.

Comprobado en [`experiments/bilateral.py`](../experiments/bilateral.py), que intercambia cada uso. En la búsqueda ([`bilateral-variants.json`](../results/fase1/bilateral-variants.json)), la variante "más barato del testigo" llega al doble de la cota al autorizar, y la de "testigo por saldo" no supera ninguna cota. Pruebas: `tests/test_bilateral.py`.

*Precio en el caso típico.* En los tres paneles sellados del piloto, la regla de saldos compra 5 vértices opcionales, frente a 3 de `cuts` y `rounds`, que es el óptimo. Persigue testigos de refutación y revela filas locales que no hacían falta para autorizar. La garantía de peor caso no la hace preferible por sí sola: la regla del protocolo debe elegirse también por su coste medio en paneles realistas.

*Prioridad.* Reducir saldos por igual sobre un testigo y comprar el que llega a cero es la técnica de razón local o primal-dual (Bar-Yehuda y Even para la cubierta por vértices ponderada). En información con precios aparecen esquemas de equilibrio parecidos (Charikar et al.; el algoritmo de programación lineal de Cicalese y Laber). Antes de reivindicarla hay que cotejar esas fuentes. Lo propio de este caso es que el testigo elegido se obtiene por emparejamiento y tiene como mucho $2(h+1)$ vértices; un testigo cualquiera puede ser mayor, pero todo testigo minimal por inclusión cumple esa cota.

Evidencia, de [`experiments/competitive.py`](../experiments/competitive.py) y [`results/fase1/`](../results/fase1):

| Búsqueda | Paneles | Peor razón, cortes | Peor razón, orden fijo |
|---|---|---|---|
| Exhaustiva, $n=2$, valores 0–3, $\varepsilon\in\{0,1\}$, precios unitarios | 251.712 certificables | 2 con $h=0$; 4 con $h=1$ | 4 |
| Escalada aleatoria, $n=3$–$5$, todo $h<n$, precios unitarios | 165.552 | exactamente $2(h+1)$ | $2n$ |
| Igual, con precios 1–5 | 166.244 | ≤ $2(h+1)$ (máx. 8,75 con $h=4$) | hasta 9 |
| Escalada, $n=6,7$, $h\le3$, valores 0–8, precios unitarios y 1–5 | 129.182 | ≤ $2(h+1)$ | $2n$ con precios unitarios |
| Familia en escalera dirigida, $h=0$, $n\le7$, precios 1–13 (`--staircase`) | 204.858 certificables de 400.000 sorteos | 2 | — |

Ninguna instancia superó $2(h+1)$. Los valores exactos por $(n,h)$ están en los JSON.

*Por dónde va la demostración.*

**Lema 10a (contabilidad). Estado: demostrado aquí.** Llamamos *útil* a una compra que saca el vértice del conjunto contado en el corte perseguido, y *fallida* a la que no. Sean $C^{(0)}$ la cota optimista inicial y $C_f^{+}$ la cota optimista justo después de la compra fallida $f$. Entonces el gasto total cumple

$$S\le C^{(0)}+\sum_{f\ \text{fallida}}C_f^{+}\le(1+F)\cdot C^*(x,h),$$

donde $F$ es el número de compras fallidas.

*Demostración.* Una compra útil del vértice $v$ baja la cota optimista al menos en $c_v$, porque $v$ estaba entre los más baratos del certificado elegido. En una compra fallida, $c_v$ no supera la cota anterior $C_f^-$. Sumando las variaciones de la cota optimista, que acaba en 0, se obtiene la primera desigualdad. La segunda se sigue de que la cota optimista nunca supera $C^*$ del estado actual, que a su vez no supera el $C^*$ inicial. ∎

**Observación.** Esto *no* basta. La cota $F\le 2h+1$, que daría la conjetura, es falsa. Con $h=0$, $n=2$, todos los intervalos $[0,3]$ y valores $(1,2\,|\,2,2)$, la regla hace 3 compras fallidas, pero su razón es 1: el óptimo también tenía que revelar los cuatro vértices. Fallar respecto al corte perseguido no equivale a desperdiciar.

**Contraejemplo a una cota por el corte óptimo.** Escribamos $E^*=E_{t^*}(x)$ y $F^*=U_{t^*}\setminus E^*$ para un corte que atestigua el óptimo. Se cumple $|F^*|\le h$, pero las compras en $U_{t^*}$ pueden costar más que $C^*$. Para $n=2$, $h=1$ y $\varepsilon=0$, sean las dos transferidas inciertas en $[0,1]$ con valores $(1,0)$ y ambas locales exactas en 0. Con costes unitarios, el corte $t^*=0$ cuenta inicialmente las dos transferidas. Revelar sólo la segunda certifica con coste 1. La regla desempata por índice y compra primero la de valor 1 y luego la de valor 0, ambas dentro de $U_{t^*}$. La ruta para $h$ intermedio necesita controlar también ese gasto.

*Por qué 2(h+1) es el valor natural.* Una refutación mínima (Proposición 13) tiene como mucho $2(h+1)$ vértices. En la evaluación de funciones booleanas monótonas con precios, la razón extremal óptima es $\max\{k(f),l(f)\}$, los tamaños máximos de certificado positivo y negativo mínimos (Cicalese y Laber; véase Cicalese, Gagie, Laber y Milanič, [arXiv:1006.4136](https://arxiv.org/abs/1006.4136)). Aquí los dos lados se separan:
- en las instancias certificables manda el tamaño de la refutación, $2(h+1)$;
- en las refutables manda el tamaño del certificado, hasta $2n$ (ver abajo).

El marco booleano no cubre directamente este problema, porque cada consulta revela un número real que decide a la vez todos los umbrales. Adaptar la técnica de su algoritmo basado en programación lineal es la vía más prometedora para la demostración.

**Proposición 11 (los órdenes fijos pagan el panel entero). Estado: demostrado aquí.** Para todo $n\ge2$ hay instancias con $h=0$ y $C^*=1$ en las que comprar el vértice más barato primero (o cualquier orden fijo por índice) cuesta $2n$, mientras que la regla guiada por cortes paga 1.

La instancia es esta: $n$ filas transferidas en $[0,1]$ con valor 1, $n-1$ locales en $[2,3]$ con valor 2 y una local en $[0,3]$ con valor 3. Hasta revelar esa última local, su peor valor (0) queda por debajo de cada transferida, así que hay daño. El orden fijo compra antes los otros $2n-1$ vértices, aunque no pueden ayudar. Prueba: `test_fixed_order_pays_whole_panel`.

Esta es la ventaja algorítmica que el piloto no podía mostrar. En sus tres paneles bastaba revelar filas de la candidata, y con precios unitarios el orden por índice elegía las mismas filas que la regla guiada.

### Refutar: la otra mitad de la decisión

Una auditoría también puede terminar rechazando. Para medir lo que eso cuesta hace falta el análogo de $C^*$.

**Proposición 13 (refutación más barata). Estado: demostrado aquí.** $B$ *refuta* si, con los demás vértices en su extremo favorable, el peor daño sigue superando $h$. Entonces ninguna realización compatible certifica. Para cada par $(i,j)$ definimos $\kappa(i,j)$ como el coste mínimo de revelar algo dentro del par que lo haga dañino con seguridad:
- 0 si $\ell_i-\varepsilon>u_j$;
- $c_i$ si $x_i-\varepsilon>u_j$;
- $c_j$ si $\ell_i-\varepsilon>x_j$;
- $c_i+c_j$ si $x_i-\varepsilon>x_j$;
- $\infty$ en otro caso.

La refutación más barata, $R^*(x,h)$, es el **emparejamiento de coste mínimo de tamaño $h+1$** con esos costes. Se calcula en tiempo polinómico por caminos de aumento más cortos.

*Demostración.*
- (≤) Revelar la unión de las elecciones de un emparejamiento deja $h+1$ pares disjuntos dañinos. Revelar más vértices de un par no deshace su daño, por monotonía.
- (≥) Si $B$ refuta, hay un emparejamiento dañino de tamaño $h+1$ en la realización favorable. Para cada arista $e$ se cumple $\kappa(e)\le c(B\cap e)$, y las aristas son disjuntas. ∎

Así, **certificar es un problema de cubierta (un corte) y refutar es un problema de emparejamiento**: la dualidad de König se traslada a los costes de consulta. Además, exactamente uno de $C^*$ y $R^*$ es finito. Implementación: `prism.certificate.refutation_cost`, contrastada con enumeración.

**Proposición 14 (coste competitivo al refutar). Estado: demostrado aquí.** Para $0\le h<n$, toda regla determinista que decide correctamente ambas salidas tiene razón de peor caso al menos $2n-h$ al refutar. La regla secuencial `cuts` tiene razón a lo sumo $2n$ con precios no negativos. Para $h=0$ la razón de la regla y la razón determinista óptima al refutar son exactamente $2n$.

*Demostración de la cota inferior.* Con precios unitarios y $\varepsilon=0$, fijemos $h$ transferidas en 4, dejemos $n-h$ transferidas en $[1,3]$ y las $n$ locales en $[0,2]$. En la realización base las transferidas inciertas valen 1 y las locales 2. Sólo las $h$ filas de valor 4 dañan. Para cualquiera de las $2n-h$ incógnitas basta una sola respuesta distinta para refutar: una transferida en 3 supera a todas las locales incluso en su extremo favorable 2; una local en 0 forma una arista con alguna transferida de $[1,3]$ incluso en su extremo favorable 1. En ambos casos las $h$ filas exactas se emparejan con otras $h$ columnas. El adversario sigue la realización base hasta la última incógnita y entonces da la respuesta que refuta. Antes de esa consulta seguían siendo posibles ambas decisiones. Se pagan $2n-h$ consultas con $R^*=1$.

*Demostración de la cota superior.* Fijemos una refutación óptima verdadera $W$ y sea $Q$ lo ya revelado. Mientras hay un certificado optimista $S$ no vacío, $S$ debe tocar $W\setminus Q$. En otro caso podrían combinarse los valores verdaderos en $W\cup Q$ con los extremos favorables en $S$, contradiciendo que $W$ refuta. La regla compra el vértice más barato de $S$, por lo que su precio no supera $c(W)=R^*$. Hay a lo sumo $2n$ compras, también cuando $R^*=0$. ∎

**Consecuencia práctica.** Una auditoría que va a terminar en rechazo puede gastar casi el panel entero. El crédito máximo y la prueba de presupuesto del Corolario 3 no son un detalle del protocolo: son lo único que acota ese gasto. Abstenerse sin auditar es barato, pero sacrifica las transferencias buenas (informe, p. 6).

**Cota inferior aleatorizada al refutar. Estado: demostrado aquí.** Ninguna regla aleatorizada válida y completa tiene razón esperada menor que $\tfrac{2n-h+1}{2}$ al refutar. Por el principio de Yao basta una distribución sobre instancias: en la construcción de la Proposición 14, la incógnita que refuta se coloca al azar, uniformemente, entre las $2n-h$. Una regla determinista consulta en un orden fijo hasta encontrarla, lo que cuesta $(2n-h+1)/2$ consultas en media, con $R^*=1$. Al autorizar, la misma idea sobre la construcción del Teorema 9 da $h+\tfrac32$.

**Proposición 14b (la regla de cortes puede comprar el panel entero al refutar). Estado: demostrado aquí.** Con $n=3$, $h=1$, $\varepsilon=0$ y precios unitarios, sean las filas candidatas $[3,5]$, $[1,3]$, $[1,3]$ con valores $4,2,1$ y las incumbentes $[1,5]$, $[1,2]$, $[0,4]$ con valores $2,2,0$. Entonces $R^*=1$, pero la regla secuencial de cortes revela los $2n=6$ vértices, con cualquier elección entre certificados optimistas de coste mínimo.

*Demostración.* Numeramos las candidatas 1, 2, 3 y las incumbentes 4, 5, 6. Revelar solo la fila 6 refuta: en los extremos favorables las candidatas valen $3,1,1$ y las incumbentes $5,2,0$, y los pares $(1,5)$ y $(2,6)$ son dañinos, así que $\nu\ge2>h$. Ningún estado refuta gratis, de modo que $R^*=1$. Con la elección del barrido, los certificados optimistas sucesivos son $\{1,4,6\}$, $\{4,6\}$, $\{2,3,6\}$, $\{3,5,6\}$, $\{5,6\}$ y $\{6\}$; la regla revela el índice menor de cada uno, en el orden $1,4,2,3,5,6$. Que cualquier otra elección entre certificados de coste mínimo también revela los seis vértices se comprueba por enumeración exhaustiva en `test_cut_rule_can_buy_the_whole_panel_to_refute`. ∎

Así, en $(n,h)=(3,1)$ la cota $2n$ de la Proposición 14 es exacta para `cuts` y queda por encima de la cota inferior determinista $2n-h=5$. Con precios unitarios, la búsqueda por escalada encontró `cuts` en $2n$ para todo $h\le\lfloor n/2\rfloor$ con $n\le5$ (exhaustiva para $n=2$).

**Conjetura 14c (regla de saldos al refutar). Estado: conjetura.** La regla de saldos (Proposición 10f) tiene razón $2n-h$ al refutar, es decir, alcanza la cota inferior de la Proposición 14.

*Evidencia.* `python -m experiments.competitive --refute --rules balance --out results/fase1/competitive-refute-balance.json` (semilla 20261201, 60 reinicios de 400 pasos):
- con precios unitarios, la peor razón encontrada es exactamente $2n-h$ en todas las celdas $(n,h)$ con $n\le5$ (exhaustiva para $n=2$);
- con precios de 1 a 5 ($n=3$ a $5$), nunca supera $2n-h$.

Un argumento de conteo no basta para demostrarla: la regla puede revelar más de $2n-h$ vértices. Con $n=2$, $h=1$, $\varepsilon=0$, precios unitarios, candidatas $[0,5]$, $[0,5]$ con valores $4,2$ e incumbentes $[2,6]$, $[0,4]$ con valores $2,1$, se tiene $R^*=4$ y la regla revela los cuatro vértices, uno más que $2n-h=3$, aunque su gasto (4) es igual a $R^*$. Prueba: `test_balance_can_reveal_more_than_two_n_minus_h`.

## 10. Puente calibrado hacia la geometría

**Estado: aplicación de un resultado conocido** (Learn-then-Test; Angelopoulos et al., 2021).

El certificado protege una propiedad de la pérdida de estabilidad, no del ATE (informe, p. 7). Para que la decisión diga algo en metros hay que calibrar el margen.

**Montaje.**
- Las escenas de desarrollo $s_1,\dots,s_m$ son unidades independientes (por lugar o sesión) y tienen trayectoria de referencia.
- La puerta queda congelada salvo el margen $\varepsilon$.
- El daño geométrico es $H(s)=\mathbf 1[\Delta\text{ATE}(s)>\eta]$, con $\eta$ en metros, por ejemplo 0,10.
- El riesgo es $\rho(\varepsilon)=\Pr(\text{autoriza}_\varepsilon\wedge H)$.

**Procedimiento.**
1. Fijar una rejilla $\varepsilon_1<\varepsilon_2<\dots$, de la más estricta a la más laxa.
2. Para cada $k$, con $X_k=\sum_s\mathbf 1[\text{autoriza}_{\varepsilon_k}(s)\wedge H(s)]$, calcular el p-valor $p_k=\Pr(\mathrm{Bin}(m,\beta)\le X_k)$.
3. Avanzar por la rejilla mientras $p_k\le\alpha$ y tomar como $\hat\varepsilon$ el último valor aceptado.

**Garantía.** $\Pr(\rho(\hat\varepsilon)>\beta)\le\alpha$.

*Demostración.* Sea $k_0$ el primer índice con $\rho(\varepsilon_{k_0})>\beta$. Que $\rho(\hat\varepsilon)>\beta$ exige rechazar la hipótesis nula verdadera $\rho(\varepsilon_{k_0})>\beta$. El p-valor binomial es superuniforme bajo esa nula, porque la binomial crece estocásticamente con su parámetro. El orden fijo de la rejilla no necesita corrección por multiplicidad. ∎

Si $\rho$ es monótona en $\varepsilon$, el procedimiento además tiene potencia.

**Ilustración en el piloto.** No es una calibración: son tres comparaciones y las mismas escenas de test. Las fronteras de decisión calculadas a partir de los paneles completos ([`results/fase1/pilot-sensitivity.json`](../results/fase1/pilot-sensitivity.json)), en unidades de pérdida, son:

| Comparación | ΔATE | Pérdida media (candidata / local) | Se rechaza si ε ≤ (físico / independiente / libre) |
|---|---:|---:|---|
| 01 · control | **+0,404 m** | 0,100 / 0,054 | 0,0510 / 0,0537 / 0,0540 |
| 08 · BO | +0,028 m | 0,028 / 0,023 | 0,0050 / 0,0053 / 0,0053 |
| 08 · control | −0,003 m | 0,031 / 0,023 | 0,0100 / 0,0100 / 0,0103 |

Cualquier ε entre ~0,011 y 0,054 habría rechazado la única transferencia geométricamente dañina y autorizado las otras dos. El margen del protocolo, 0,10, era unas dos veces demasiado holgado para la escala de pérdidas de este backend.

Dos lecturas más de la misma tabla:
- **El emparejamiento apenas importó.** Las fronteras física y libre difieren en ≤ 0,003, así que la elección del acoplamiento solo cambia la decisión en una franja muy estrecha.
- **Es el mayor riesgo para la tesis en SLAM.** Corresponde al criterio 1 del informe (p. 11) y hay que medirlo en la fase 3.

## 11. Intervalos probabilísticos

**Estado: demostrado aquí. Es elemental.**

En el piloto, el átomo pendiente se acotaba en [0, 1000] milésimas. Ese intervalo no informa y obliga siempre a 3 compras.

**Proposición 12.** Supongamos que cada fila transferida tiene un intervalo $\hat I_v$, construido antes de la auditoría, con $\Pr(x_v\in\hat I_v)\ge1-\alpha_v$. Para las locales basta el extremo inferior determinista (la suma observada, porque las pérdidas son ≥ 0). Entonces

$$\Pr(\text{autoriza}\wedge\nu(x)>h)\le\sum_v\alpha_v.$$

*Demostración.* En el suceso de que todos los intervalos cubran su valor, la puerta es correcta por el Teorema 2 y el Corolario 3. La cota de la unión abarca los $n$ intervalos fijados antes de empezar, así que no importa qué vértices se revelen después. ∎

Si un valor revelado cae fuera de su intervalo, el certificado deja de valer y la auditoría debe marcarse como no válida. El código lanza una excepción.

**Construcción.** Usar conformal partido sobre paneles de desarrollo: $\hat I_v=[L_v,L_v+\hat q]$, con $\hat q$ el cuantil conformal $1-\alpha$ del átomo pendiente.

**Ilustración en el piloto** (dentro de la muestra, no calibrada). El mayor átomo pendiente fue 0,108 en 01 y 0,032 en 08.
- Con anchura 0,150, las tres comparaciones certifican sin compras, frente a 3 cada una: un ahorro de 3 de 21 ejecuciones, el 14 %.
- Con anchura 0,100, una fila de 01 quedaría sin cubrir.

## 12. Abierto

1. Demostrar o refutar la Conjetura 10 para la política secuencial cuando $1\le h\le n-2$. La variante por rondas alcanza la razón determinista óptima al autorizar en todo el rango, pero no está acotada al refutar (Proposición 10e). La regla de saldos (Proposición 10f) ya consigue a la vez $2(h+1)$ al autorizar y $2n$ al refutar, pero en el piloto cuesta más que `cuts`. Queda por ver si `cuts`, más barata en la práctica, también tiene las dos garantías. Para reglas aleatorizadas, la razón óptima al autorizar queda entre $h+\tfrac32$ y $2(h+1)$.
2. Cerrar la brecha de competitividad al refutar para $1\le h<n$. La razón determinista óptima está entre $2n-h$ y $2n$ (Proposición 14). La regla de cortes llega a $2n$ (Proposición 14b), así que cerrarla exige otra regla o un mejor análisis de la de saldos (Conjetura 14c).
3. Estudiar la variante de $\Pi_\gamma$ con presupuesto global ($\operatorname{tr}P\ge1-\gamma$) en lugar de por fila, incluido su coste de certificación.
4. Emparejamientos en banda, donde una semilla solo puede confundirse con sus vecinas: ¿se mantiene la estructura de cadena?
5. La versión estocástica, con una distribución previa sobre los valores pendientes y coste esperado mínimo. Conecta con la evaluación estocástica de funciones booleanas (Gkenosis et al., 2018).
6. Átomos que se compran por separado o ejecuciones compartidas entre filas: el informe ya advierte de que cambian el problema de coste.
7. El puente con riesgo condicional y con escenas que llegan en secuencia, usando inferencia válida en cualquier instante.
