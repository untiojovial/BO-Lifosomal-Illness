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

**Estado: conocido.** Es la Proposición 1 del informe.

$$\nu \;=\; \min_{t\in\{-\infty\}\cup\{r_i\}} c_t.$$

Es la versión para marginales finitas de la cota de Makarov (1982), Rüschendorf (1981) y Frank, Nelsen y Schweizer (1987). Kallus (2022, lema 4) la enuncia como $\sup_P P(U-V<\delta)=\inf_y\,[P(U<y+\delta)-P(V\le y)]\wedge 1$. Damos la prueba combinatoria porque fija la desigualdad estricta y la reutilizan las secciones siguientes.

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

**Estado: demostrado aquí, con precios arbitrarios.** El informe lo da como ec. (2).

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

**Teorema 9 (cota inferior). Estado: demostrado aquí.** Para todo $h\ge0$ y $n\ge h+1$:
- ninguna regla determinista válida y completa es mejor que $2(h+1)$-competitiva, ni siquiera con precios unitarios y $\varepsilon=0$;
- ninguna regla aleatorizada baja de $h+\tfrac32$ frente a un adversario que no la observa.

*Demostración.* Tomamos $h+1$ filas por brazo con intervalo $[0,1]$. Si $n>h+1$, el resto de pares son exactos e inocuos: transferidas en 0 y locales en 1. Sin revelar, las transferidas valen 1 y las locales 0, y hay un emparejamiento dañino perfecto de tamaño $h+1>h$. Revelar una transferida con valor 0, o una local con valor 1, deja como mucho $h$ filas que pueden dañar. Por el Lema 2, eso certifica.

El predicado es, por tanto, el OR de $2(h+1)$ indicadores. El adversario responde con el valor inútil (1 en las transferidas, 0 en las locales) hasta que queda un solo vértice, y ese lo hace útil. Antes de eso la realización "todo inútil" sigue siendo compatible y no certificable, así que una regla válida no puede autorizar. Pero tampoco puede rechazar, porque la instancia es certificable y la regla es completa. Paga $2(h+1)$ cuando el óptimo es 1.

Para la versión aleatorizada, con el vértice útil en una posición uniforme, cualquier orden necesita en media $(2(h+1)+1)/2$ consultas, y se aplica el principio de Yao. ∎

La Proposición 3 del informe es el caso de un solo brazo, con cota $h+1$. Prueba: `test_two_sided_or_adversary`.

**Conjetura 10. Estado: conjetura.** La regla guiada por cortes es $2(h+1)$-competitiva para precios no negativos arbitrarios. Si es cierta, es óptima entre las reglas deterministas, y su razón no depende de $n$, mientras que la de los órdenes fijos crece como $2n$.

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

El desperdicio hay que medirlo frente al corte óptimo $t^*$. Sea $E^*=E_{t^*}(x)$ y $F^*=U_{t^*}\setminus E^*$, con $|F^*|\le h$. Las compras dentro de $U_{t^*}$ cuestan como mucho $C^*$ y suponen como mucho $h$ fallos. Falta acotar las compras fuera de $U_{t^*}$, que son las que la regla hace mientras persigue otros cortes con coste optimista menor o igual. En el ejemplo del Teorema 9 son exactamente $h+1$.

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

**Proposición 14 (refutar no es competitivo). Estado: demostrado aquí.** Con $h=0$, ninguna regla determinista válida y completa es mejor que $n$-competitiva al refutar, ni siquiera con precios unitarios.

*Demostración.* Todos los intervalos son $[0,1]$ y $\varepsilon=0$. El adversario responde 0 a las filas transferidas y 1 a las locales, salvo a la última fila de cada brazo, a la que da el valor contrario. Hasta revelar ambas, la realización favorable certifica y la desfavorable no, así que la regla no puede parar. Paga $2n$, y $R^*=2$. ∎

Prueba: `test_refuting_is_not_competitive`. En la búsqueda ([`competitive-refute.json`](../results/fase1/competitive-refute.json), con `--refute`), las dos reglas llegan a una razón de $2n$ en instancias refutables con $R^*=1$.

**Consecuencia práctica.** Una auditoría que va a terminar en rechazo puede gastar casi el panel entero. El crédito máximo y la prueba de presupuesto del Corolario 3 no son un detalle del protocolo: son lo único que acota ese gasto. Abstenerse sin auditar es barato, pero sacrifica las transferencias buenas (informe, p. 6).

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

1. Demostrar o refutar la Conjetura 10, y estudiar la razón aleatorizada, que está entre $h+\tfrac32$ y $2(h+1)$. Una pista: el Lema 10a reduce el problema a acotar las cotas optimistas que siguen a cada compra fallida, medidas frente al corte óptimo.
2. Acotar exactamente la razón al refutar. Está entre $n$ (Proposición 14) y $2n$ (lo observado).
2. La variante de $\Pi_\gamma$ con presupuesto global ($\operatorname{tr}P\ge1-\gamma$) en lugar de por fila: es otro politopo y su coste de certificación está por estudiar.
3. Emparejamientos en banda, donde una semilla solo puede confundirse con sus vecinas: ¿se mantiene la estructura de cadena?
4. La versión estocástica, con una distribución previa sobre los valores pendientes y coste esperado mínimo. Conecta con la evaluación estocástica de funciones booleanas (Gkenosis et al., 2018).
5. Átomos que se compran por separado o ejecuciones compartidas entre filas: el informe ya advierte de que cambian el problema de coste.
6. El puente con riesgo condicional y con escenas que llegan en secuencia, usando inferencia válida en cualquier instante.
