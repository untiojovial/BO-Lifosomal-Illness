# Borrador del artículo

`main.tex` es el primer borrador del manuscrito, en inglés, el idioma de las revistas candidatas. El resto del proyecto sigue en español. Fecha: 5 de diciembre de 2026.

**Estado.**
- **No está compilado.** La sesión que lo escribió no tenía LaTeX ni un servicio Docker disponible.
- **Las marcas `\todo{...}` señalan lo pendiente:** afiliación, resultados del estudio confirmatorio, URL del repositorio tras renombrarlo y limitaciones definitivas.

**Bibliografía.** `refs.bib` solo contiene entradas cotejadas en el proyecto: páginas de arXiv, el propio PDF o listas de referencias de artículos leídos. Las marcadas `to verify` hay que comprobarlas en la fuente primaria antes del envío.

**Correspondencia con la teoría.** Cada enunciado remite a su demostración completa en [docs/teoria.md](../docs/teoria.md); la tabla está en el apéndice A. Los teoremas 9 (lado de autorizar) y 10c están formalizados en [formal/](../formal).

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
