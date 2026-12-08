# Paquete de prerregistro en OSF · PRISM-BO, protocolo v3

Este paquete registra la fase 5 (protocolo v3) tal y como queda en el commit de cierre del desarrollo. El protocolo, el código, el plan de unidades y la η de EuRoC se toman de ese commit con `git show` y `git archive`. Solo los textos de registro de esta carpeta pueden ser posteriores, y la comprobación automática dice de qué commit salen.

**No se ha ejecutado ningún paso de test.** Tampoco se ha descargado ninguna referencia de test.

## Contenido

| Ruta | Qué es |
|---|---|
| `01_COMMIT_AND_HASHES.txt` | Hash de cada commit, huella del protocolo, η de EuRoC y órdenes de verificación |
| `SHA256SUMS.txt` | Huella de cada fichero del paquete |
| `02_protocol/PRISM-BO_protocol_v3.pdf` | **PDF del protocolo**: traducción al inglés, texto sellado en español, D10 y desviaciones |
| `02_protocol/protocolo-v3_SEALED_es.md`, `sello-v3.txt` | Protocolo sellado, literal, y su huella |
| `02_protocol/protocol-v3_translation_en.md` | Traducción al inglés, marcada como traducción |
| `03_osf_fields_en.md` | **Texto en inglés de cada campo de OSF**, listo para copiar |
| `04_units/units.json` | Plan de unidades: desarrollo, test, recuentos y exclusiones |
| `05_development/` | D10 y desviaciones, informe de desarrollo, análisis, η y recibo de referencias de desarrollo |
| `06_verification/comprobaciones.txt` | Comprobaciones automáticas |
| `07_repository_snapshot/` | Instantánea del repositorio en el commit de cierre, sin imágenes ni referencias |
| `08_attachments_for_osf_fields/` | Ficheros que se adjuntan en los campos del formulario |

## Pasos en OSF

Se registra en el **mismo proyecto** del protocolo v2 (https://osf.io/49v8u), como registro nuevo.

1. **Subir archivos.** En *Files → OSF Storage* del proyecto sube:
   - la instantánea de `07_repository_snapshot/`;
   - el PDF `02_protocol/PRISM-BO_protocol_v3.pdf`;
   - los ficheros de `08_attachments_for_osf_fields/`.
2. **Abrir la plantilla.** Ve a *Registrations → New registration* y elige **OSF Preregistration**.
3. **Rellenar el formulario.** Copia de `03_osf_fields_en.md` cada bloque en el campo del mismo nombre, en el orden del formulario. Las opciones recomendadas:
   - *Foreknowledge of data or evidence*: **Authors' limited observation of the data could not influence their analysis decisions.**
   - *Study type*: **Simulation study**.
   - *Blinding of experimental treatments*: **No blinding is involved.**
4. **Adjuntar ficheros.** Donde el formulario lo permita:
   - en *Study design*, el PDF;
   - en *Data collection procedures*, `units.json`;
   - en *Statistical models*, `phase5_analysis.py` y `phase5.py`.
5. **Enviar.** La fecha del registro queda fija aunque pongas embargo.
6. **Pasarme el enlace o el DOI.** Lo guardo en `docs/osf/registro-v3.txt` y hago commit. Sin ese commit, el código se niega a ejecutar el test. Si lo prefieres, crea tú el fichero con el enlace en una línea y haz commit.

## Antes de enviar, revisa

- **Declaración de IA** (campo *Context and additional information*): recomiendo mantenerla.
- **Financiación y conflictos de interés**: añádelos a ese campo si aplican.

## Verificar el paquete

```sh
sha256sum -c SHA256SUMS.txt
# En un clon del repositorio (la huella está en 01_COMMIT_AND_HASHES.txt):
git show <commit de cierre>:docs/protocolo-v3.md | sha256sum
```

El paquete se reconstruye con `docs/osf/paquete-v3/build.sh <commit de cierre> DIRECTORIO_DE_SALIDA`.
