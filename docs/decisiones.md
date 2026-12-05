# Registro de decisiones de la dirección científica

Cada entrada recoge la decisión, la evidencia y quién la propuso. Las del comité interno proceden de informes de subagentes independientes, revisados por la dirección; sus guiones de trabajo no forman parte del repositorio.

## D1 · Rama `codex/soporte-compartido` (F9): no se fusiona

**6 de diciembre de 2026.**

**Evidencia.** El revisor de software del comité comprobó:
- que la rama se fusiona sin conflictos;
- que sus 48 pruebas pasan sobre la fusión;
- que `experiments.shared_atoms` se reproduce byte a byte;
- que `cut_bounds` y `mixed_cut_bound` coinciden con un emparejamiento bipartito de SciPy en 3.000 paneles.

La matemática de sus secciones 3 a 5 es correcta.

**Motivos para no fusionarla:**
1. **El modelo no es el de PRISM.** Supone que una consulta revela a la vez las pérdidas de los dos brazos, ligadas por un estado binario. En PRISM cada ejecución revela una sola pérdida y se paga aparte. Con cajas rectangulares, un único corte ya es exacto (Lema 1), así que las mezclas de cortes no aportan nada aquí.
2. **Procedencia no verificable.** La definición se toma de otro repositorio, `untiojovial/BO_PROJECT_PROTEINS`, al que esta sesión no tiene acceso. El texto arrastra términos de otro proyecto ("reserva HEK", "adjunto", "Dictamen editorial").
3. **La prioridad está mal descrita.** Dice que Sui y Tang no se pudo cotejar en el texto primario, cuando en `main` ya está cotejado.

La rama se conserva tal cual en el remoto por si el modelo de observación compartida llega a interesar en otro trabajo.

## D2 · Corrección del encuadre de originalidad

**6 de diciembre de 2026.**

**Evidencia.** El bibliógrafo y el revisor adversarial lo detectaron de forma independiente, y la dirección lo comprobó en el texto primario: el apéndice C.6 de Sui y Tang (CAS-PD) ya contiene la regla de saldos del lado de autorizar, con $C_{alg}\le\Gamma_{run}C^*$.

**Decisión.** La Proposición 10f y el Teorema 10c se presentan como **especializaciones** de técnicas conocidas: testigos con razón local, y el argumento de que todo certificado corta toda refutación. La aportación se limita a cuatro puntos:
- la cota uniforme $\Gamma\le2(h+1)$ para este predicado;
- el análisis del lado de refutar;
- la refutación como emparejamiento;
- la formulación.

Cambios en [fase0-prioridad.md](fase0-prioridad.md) y [teoria.md](teoria.md).
