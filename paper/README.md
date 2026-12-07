# Borrador del artículo

`main.tex` es el primer borrador del manuscrito, en inglés, el idioma de las revistas candidatas. El resto del proyecto sigue en español. Fecha: 5 de diciembre de 2026.

**Estado.**
- **Compila** con `latexmk -pdf main.tex` (TeX Live de la sesión del 7 de diciembre de 2026; 24 páginas en formato `article` de 11 pt).
- **Cifras del estudio prerregistrado, del estudio de elección de regla y de la evidencia de la Conjetura:** salen de `generated/`, que escribe `python -m experiments.phase3_report` a partir de `results/`. El texto no copia esas cifras a mano; solo se regeneran esos ficheros:

  ```
  python -m experiments.phase3_report results/fase3 --prefix dev --tag Orb
  python -m experiments.phase3_report results/fase3/open3d --prefix dev --tag Dense
  python -m experiments.phase3_report --rule-choice results/fase3/rule-choice.json \
      --conjecture results/fase1/competitive.json results/fase1/competitive-large.json
  python -m experiments.phase3_report results/fase4 --prefix test --tag Orb
  python -m experiments.phase3_report results/fase4/open3d --prefix test --tag Dense
  python -m experiments.phase4_exploratory
  python -m experiments.phase4_baselines
  ```
- **El apéndice A** (`proofs.tex`) contiene las demostraciones completas, trasladadas de [docs/teoria.md](../docs/teoria.md).
- **La única marca `\todo{...}` que queda** es la afiliación y el contacto del autor.
- **Enfoque (7 de diciembre de 2026).** El título y el resumen presentan el método como una auditoría de dos configuraciones con emparejamiento desconocido, con la transferencia como caso de uso. El certificado se refiere al proxy de estabilidad en la ventana auditada; el daño geométrico se mide aparte y el artículo informa de que el proxy no lo predijo.

**Bibliografía.** El 6 de diciembre de 2026 se cotejaron los metadatos de las 36 primeras entradas de `refs.bib`, y el 7 de diciembre las cuatro sobre pruebas secuenciales:

- **Dónde.** Crossref para los DOI, la página de Dagstuhl para LIPIcs y la página de arXiv para los preprints. Cuando hay versión publicada en revista, sustituye al preprint (Learn then Test, BO con números aleatorios comunes, Cicalese et al. 2011, Bampis et al.).
- **Texto leído** (entero o en las secciones citadas): Sui y Tang, Diwan et al., Merino y Soto, Erlebach et al. 2022, Blanc, Lange y Tan, Kallus, Fontan et al., Cicalese et al. (arXiv), Zhang y Richardson, Gupta et al. y los artículos de los datos y del software.
- **Solo metadatos o fuentes secundarias:**
  - Charikar et al., Kahan y Feder et al.: se cotejaron a través de Blanc, Lange y Tan §1.4 y de Erlebach et al. 2022 §1.1.
  - Makarov, Rüschendorf y Frank, Nelsen y Schweizer: se cotejaron a través de Kallus.
  - Cicalese y Milanič, Bar-Yehuda y Even, el survey de Erlebach y Hoffmann, Kim y Nelson, Nelson y Matejcik, e irace. De la revisión de R&S de Hong, Fan y Luo se leyó el §3; de LeapsAndBounds y de Kleinberg et al., los resúmenes.

  - Wald (1945), Howard et al. (2021), Ramdas et al. (2023) y Kaufmann et al. (2016): metadatos en Project Euclid y en JMLR, y sus resúmenes. Se citan solo por la pregunta que responden (pruebas secuenciales, secuencias de confianza válidas con parada opcional, identificación del mejor brazo), no por teoremas concretos.

  El artículo solo les atribuye modelos y resultados que confirman esas fuentes. El argumento del OR del Teorema 9 se presenta como propio.

**Correspondencia con la teoría.** Cada enunciado remite a su demostración completa en [docs/teoria.md](../docs/teoria.md); la tabla está en el apéndice B. Los teoremas 9 (lado de autorizar) y 10c y las proposiciones 10e y 10f están formalizados en [formal/](../formal).

## Compilar

```sh
cd paper
latexmk -pdf main.tex
```

Requiere una distribución TeX con `amsmath`, `amsthm`, `booktabs`, `natbib`, `hyperref` y `xcolor`.

## Qué falta antes de enviarlo

1. **Resultados de las fases 3 y 4:** incorporados (7 de diciembre de 2026).
2. **Prioridad:** las atribuciones a Sui y Tang (2026) están cotejadas con su versión 1 de arXiv. Faltan las fuentes primarias de información con precio que solo conocemos por relatos secundarios, entre ellas Cicalese y Milanič (2011) ([memorando](../docs/fase0-prioridad.md)).
3. **Revisión humana completa** de cada demostración por el autor, y declaración del uso de IA según la política de la revista.
4. **Elegir la revista y adaptar** el formato y la extensión.
