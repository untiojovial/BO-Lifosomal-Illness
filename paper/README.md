# Borrador del artículo

`main.tex` es el primer borrador del manuscrito, en inglés, el idioma de las revistas candidatas. El resto del proyecto sigue en español. Fecha: 5 de diciembre de 2026.

**Estado.**
- **Compila** con `latexmk -pdf main.tex` (TeX Live de la sesión del 6 de diciembre de 2026; 11 páginas).
- **El apéndice A** (`proofs.tex`) contiene las demostraciones completas, trasladadas de [docs/teoria.md](../docs/teoria.md).
- **Las marcas `\todo{...}` señalan lo pendiente:** afiliación, resultados del estudio confirmatorio, URL del repositorio tras renombrarlo y limitaciones definitivas.

**Bibliografía.** `refs.bib` solo contiene entradas cotejadas en el proyecto: páginas de arXiv, el propio PDF o listas de referencias de artículos leídos. Las dos que faltaban (Cicalese y Milanič, 2011; Bar-Yehuda y Even, 1985) se cotejaron en Crossref el 6 de diciembre de 2026; su texto no se ha leído.

**Correspondencia con la teoría.** Cada enunciado remite a su demostración completa en [docs/teoria.md](../docs/teoria.md); la tabla está en el apéndice B. Los teoremas 9 (lado de autorizar) y 10c y las proposiciones 10e y 10f están formalizados en [formal/](../formal).

## Compilar

```sh
cd paper
latexmk -pdf main.tex
```

Requiere una distribución TeX con `amsmath`, `amsthm`, `booktabs`, `natbib`, `hyperref` y `xcolor`.

## Qué falta antes de enviarlo

1. **Resultados de las fases 3 y 4**, según el [protocolo v2](../docs/protocolo-v2.md).
2. **Prioridad:** leer los apéndices de Sui y Tang (2026) y las fuentes primarias de información con precio ([memorando](../docs/fase0-prioridad.md)).
3. **Revisión humana completa** de cada demostración por el autor, y declaración del uso de IA según la política de la revista.
4. **Elegir la revista y adaptar** el formato y la extensión.
