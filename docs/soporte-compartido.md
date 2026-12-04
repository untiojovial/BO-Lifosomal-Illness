# Certificados de daño con una observación compartida entre dos brazos

**Adenda matemática a PRISM-BO · 4 de diciembre de 2026**

Cuando observar una fila revela a la vez dos pérdidas, sustituir sus dos resultados admisibles por el producto de sus márgenes puede obligar a comprar observaciones innecesarias. Hay una segunda pérdida de información, incluso conservando el soporte conjunto, si se exige que el mismo corte certifique todas las realizaciones. En una familia de $5r$ filas, el daño superior exacto, la mejor cota de un corte y la cota rectangular son respectivamente $3r,4r,5r$. Dos cortes con pesos iguales recuperan el valor exacto en esa familia. La separación es determinista y crece linealmente con el tamaño del panel.

## 1. Qué se observa y qué se empareja

La fila $i$ admite uno o dos átomos $(a_i(e),b_i(e))$, con $e\in E_i$. Observar $e$ revela las dos pérdidas por el precio de **una fila**. Los estados de filas distintas se combinan libremente. En la notación de la nota de origen hay daño si $b_j(y_j)-\delta>a_i(y_i)$. En la implementación `prism` el brazo que aparece a la izquierda de la desigualdad se pasa primero. La referencia de una realización $y$ es

$$\nu(y)=\max_{\pi\in S_n}\sum_{j=1}^n
 {\bf1}\{b_j(y_j)-\delta>a_{\pi(j)}(y_{\pi(j)})\}.$$

Así, conocer el vínculo dentro de una fila sigue permitiendo una permutación arbitraria entre los brazos. Las filas ya observadas tienen un único átomo. Sea $L=\min_y\nu(y)$ y $J=\max_y\nu(y)$. Con tolerancia entera $h$, $L>h$ fuerza rechazo y $J\le h$ fuerza autorización. Si $L\le h<J$, los dos desenlaces siguen siendo posibles. En el modelo rectangular, una consulta compra la misma fila al mismo precio, pero cada fila pendiente admite todas las combinaciones de sus dos márgenes. [Definición original y construcción en $3h$ filas](https://github.com/untiojovial/BO_PROJECT_PROTEINS/blob/e9e8563ace8af3913a1d33cb848bb0ced62246da/fase6/SOPORTE_BINARIO.md)

## 2. Qué resuelve el barrido en $O(n\log n)$

Escribamos $c_{it}(e)={\bf1}\{a_i(e)<t\}+{\bf1}\{b_i(e)-\delta>t\}$. La identidad de corte para el grafo bipartito de umbral da $\nu(y)=\min_{t\in T}\sum_i c_{it}(y_i)$, con $T$ formado por $-\infty$ y todos los valores $a_i(e), b_i(e)-\delta$. Un valor entre dos eventos consecutivos nunca mejora el valor mínimo de sus extremos. Tras el primero sólo pueden activarse indicadores $a<t$ y al llegar al segundo sólo pueden desactivarse indicadores $b-\delta>t$.

**Mínimo exacto.** Los dos mínimos conmutan y los estados de filas distintas son independientes. Por tanto,

$$L=\min_{t\in T}\sum_i\min_{e\in E_i}c_{it}(e).$$

**Máximo y cotas superiores.** Sea $U$ la mejor cota que usa un mismo corte para todas las realizaciones y $R$ el daño superior rectangular. Entonces

$$J\le U=\min_{t\in T}\sum_i\max_{e\in E_i}c_{it}(e)\le R.$$

La primera desigualdad es minimax débil. Para la segunda, la caja permite elegir en cada fila el menor $a$ y el mayor $b$ por separado. Su suma de indicadores en cualquier corte domina a la de cada átomo conjunto. Esa misma esquina adversa maximiza el daño rectangular por monotonía, por lo que minimizar sobre $t$ da exactamente $R$.

Hay a lo sumo $4n$ eventos para dos átomos por fila. A $-\infty$ cada átomo contribuye uno. En un valor $t$ se aplican primero **todas** las bajas por $b-\delta=t$, se leen las sumas de mínimos y máximos por fila, y después se aplican las altas por $a=t$. Cada actualización modifica como máximo dos valores en la fila afectada. La ordenación cuesta $O(n\log n)$ y el recorrido $O(n)$, con memoria $O(n)$. El orden dentro de los empates respeta las desigualdades estrictas, también en intervalos puntuales. Este barrido calcula $L$ y $U$. El coste monetario de las consultas y el máximo exacto $J$ son otras cantidades. [Implementación](../prism/shared.py)

## 3. La corrección del corte único

Sean $n=2h+1$, $\delta=15$ y todas las filas de tipo $(20,20)/(80,80)$. Una realización con $m$ filas altas tiene $\nu(y)=\min(m,n-m)$, porque las únicas aristas dañinas van de un $b$ alto a un $a$ bajo. Luego $J=h$ y el soporte conjunto autoriza de entrada. En la realización toda baja, tras abrir $k$ filas, la esquina rectangular deja todos los $a$ en 20 y exactamente $n-k$ valores $b$ en 80. Su daño es $n-k$. El certificado rectangular cuesta exactamente $h+1$ consultas unitarias. El argumento incluye $h=0$.

**Por qué un corte no lo certifica.** Si $t\le20$, el átomo alto contribuye al menos uno. Si $t>20$, el bajo contribuye al menos uno. En $t=20$ el máximo vale exactamente uno por fila. Por ello $U=n$, y en la caja inicial $R=n$ también. El recuento «uno en vez de dos por fila» en un corte interior no basta para autorizar con presupuesto de daño $h$. Incluso después de $k$ observaciones bajas, $U=n-k$. Las pendientes aportan al menos uno y en $t=20$ las conocidas aportan cero.

**Certificado con dos cortes.** Para pesos $\lambda_t\ge0$ que sumen uno, definamos

$$B(\lambda)=\sum_i\max_{e\in E_i}\sum_{t\in T}\lambda_t c_{it}(e).$$

Para cada $y$, el mínimo entre cortes es menor o igual que su media ponderada. Al maximizar esta última sobre $y$, la suma se separa por filas, así que $J\le\lfloor B(\lambda)\rfloor$. La mezcla es una prueba determinista de la cota. Los pesos no son probabilidades sobre los estados desconocidos.

En los cortes $20$ y $65$, las contribuciones del átomo bajo son $(0,1)$ y las del alto $(1,0)$. Con peso $1/2$ en cada corte, ambos átomos aportan en media $1/2$. Luego $B=n/2$ y $\lfloor B\rfloor=h$. **Dos cortes certifican cero consultas para todo $h$ de esta familia.** [Verificación con aritmética racional](../prism/shared.py)

## 4. Las dos brechas pueden crecer a la vez

**Proposición.** Para todo entero $r\ge1$ existe un panel de $5r$ filas con dos átomos distintos en cada una y $(J,U,R)=(3r,4r,5r)$. Los mismos dos cortes del apartado anterior certifican $J=3r$.

**Construcción.** Usar $4r$ filas anchas con pérdidas iguales en ambos brazos, de valor 20 u 80. Las otras $r$ filas son intermedias, con pérdidas iguales de valor 49 o 51. Es un panel de pronósticos binarios absolutos con $p_A=p_B$, margen 15 y tres niveles ordenados de daño. Una pérdida intermedia daña a una baja y una alta daña a cualquiera de los dos niveles inferiores. Dentro de un nivel nunca hay daño.

1. **Daño conjunto.** Si $k$ filas anchas son bajas, a lo sumo $k+r$ columnas reciben aristas dañinas y a lo sumo $4r-k+r$ filas las emiten. Su mínimo es como máximo $3r$. Para alcanzar ese valor con $k=2r$, se emparejan $r$ valores altos con $r$ intermedios, los $r$ altos restantes con $r$ bajos y los $r$ intermedios con los $r$ bajos restantes.
2. **Corte único.** Cada fila ancha aporta al menos uno al máximo por fila en todo corte. En $t=49$ aporta exactamente uno y cada intermedia aporta cero. Por tanto $U=4r$.
3. **Caja.** En la esquina rectangular, cada fila ancha tiene $a=20,b=80$ y cada intermedia $a=49,b=51$. Se pueden asignar los $r$ valores $b=51$ a $r$ valores $a=20$ y los $4r$ valores $b=80$ a todas las columnas restantes. El daño es $5r$.
4. **Mezcla.** Los cortes 20 y 65 con pesos iguales imputan $1/2$ a cada fila ancha y uno a cada intermedia. Dan $B=4r/2+r=3r$. La realización del primer punto prueba que esta cota se alcanza.

Con $r=20$ resultan **60, 80 y 100** pares dañinos según el certificado. Son valores exactos de una familia construida, no una estimación de rendimiento en escenas nuevas. El verificador agrupa las realizaciones por número de filas de cada tipo. [Resultados reproducibles](../results/fase1/shared-atoms.json)

## 5. Qué queda resuelto para el máximo exacto

En filas binarias, $d_{it}=c_{it}(1)-c_{it}(0)$ y $\alpha_t=\sum_i c_{it}(0)$. Para una fila conocida se duplica su único átomo en esta notación. Se obtiene una formulación entera de tamaño polinómico.

$$J=\max z,\qquad z\le\alpha_t+\sum_i d_{it}y_i\quad(t\in T),\qquad y_i\in\{0,1\}.$$

Para cada asignación, el mayor $z$ permitido es exactamente su daño. La formulación tiene $n$ variables binarias y a lo sumo $4n+1$ restricciones de corte. El tamaño de la formulación no establece un algoritmo polinómico para resolverla.

Al relajar los bits a $[0,1]$, el teorema minimax para funciones bilineales en politopos compactos identifica el óptimo de la relajación con $\min_{\lambda\in\Delta(T)}B(\lambda)$. En efecto, se reemplaza el mínimo por corte por el mínimo sobre su simplex, se intercambian mínimo y máximo en los dominios convexos y se maximiza fila a fila. Como las masas puntuales son factibles,

$$J\ \le\ \left\lfloor\min_{\lambda\in\Delta(T)}B(\lambda)\right\rfloor\ \le\ U\ \le\ R.$$

Un certificado racional propuesto puede comprobarse sin resolver el programa. Una mezcla concreta garantiza su propia cota, y siempre puede conservarse además el mínimo con $U$. No se ha establecido aquí que redondear la relajación dé $J$ en todos los paneles.

## 6. Auditoría finita y prioridad

En el panel $p_A=(100,20,40)$, $p_B=(80,0,40)$, las ocho realizaciones tienen daño **2**. En la realización $(1,1,1)$, dejar sin abrir cualquiera de las tres filas lleva el daño rectangular a **3**. Por monotonía, todo conjunto de menos de tres consultas también falla. Con $h=2$, los costes óptimos conjuntos y rectangulares son **0 y 3**. Esto verifica una separación que alcanza todo este panel. La construcción del apartado 4 escala las brechas en unidades de **daño**. La separación de tres se expresa en unidades de **consultas**.

Para reproducir la simulación del adjunto se usaron `Random(7)`, $n=3$, margen 15 y seis pronósticos enteros uniformes independientes entre 0 y 100 por panel, generando primero los tres del brazo A. La enumeración de los ocho estados y las seis permutaciones de cada estado da 1.795/5.000 con $J<U$, 208/5.000 con $U<R$ y 0/5.000 con ambas estrictas a la vez. El panel citado $(41,19,50)/(83,6,9)$ da $(J,U,R)=(2,3,3)$. El 35,9 % describe ese generador y esa semilla. [Experimento](../experiments/shared_atoms.py) · [Salida](../results/fase1/shared-atoms.json)

**Antecedente identificado.** Un registro público del 10 de octubre de 2026 reproduce el resumen de *Certify the Decision, Not Every Score: Exact Top-k Selection from Few Evaluations*, de Yuhe Sui y Yingzhi Tang, con el identificador arXiv:2610.14996. El resumen trata selección top-$k$, Expected Shortfall, intervalos cartesianos sin información compartida y la política CAS-PG. Es un antecedente pertinente para certificados de decisión. No se pudo cotejar en el texto primario la cita atribuida a su sección 2.2 ni la descripción de CAS-PD. La prioridad frente a ese trabajo y frente a la literatura de consultas con coste continúa abierta. [Resumen conservado por el índice](https://github.com/gitsocial-org/arxiv-ai-daily/commit/04bf7822366c1f0838fbbbbcbb1bd329359e4721) · [Ficha primaria para cotejo](https://arxiv.org/abs/2610.14996)

**Dictamen editorial.** La contribución defendible es la separación cuantitativa entre soportes y entre familias de certificados para este predicado, con el coste de consulta y los márgenes fijados en la comparación. El barrido y la mezcla dan alternativas verificables a la enumeración. Los datos de desarrollo y la formalización Lean del modelo rectangular tienen su propio alcance. El diseño estadístico previo, la reserva HEK y la prioridad bibliográfica no adquieren validación adicional por esta demostración.

**Reproducción desde la raíz del proyecto**

```sh
python -m experiments.shared_atoms --out work/shared-atoms.json
cmp work/shared-atoms.json results/fase1/shared-atoms.json
python -m unittest discover -s tests -p test_shared_atoms.py -v
```
