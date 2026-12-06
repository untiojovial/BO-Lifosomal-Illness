# Paquete de prerregistro en OSF · PRISM-BO, protocolo v2

Este paquete registra el estudio confirmatorio tal y como queda **exactamente en el commit `c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8`**, que cierra el desarrollo. El protocolo, el código, la partición y la η de test se toman de ese commit con `git show` y `git archive`.

Solo hay tres cosas posteriores, y van marcadas:

- los textos de registro;
- el anexo **D6** (`7d76ac7`), con la regla de revista;
- el anexo **D7** (`73a2e5e`), con las aclaraciones previas al registro.

Los dos anexos son anteriores a cualquier dato de test.

**No se ha ejecutado la fase confirmatoria.**

## Contenido

| Ruta | Qué es |
|---|---|
| `01_COMMIT_AND_HASHES.txt` | Hash completo de cada commit, huella del protocolo, enlaces y órdenes de verificación |
| `SHA256SUMS.txt` | Huella de cada fichero del paquete |
| `02_protocol/PRISM-BO_protocol_v2.pdf` | **PDF del protocolo.** Lleva el resumen en inglés, la traducción, el texto sellado en español y los anexos |
| `02_protocol/protocolo-v2_SEALED_es.md`, `sello.txt` | Protocolo sellado, literal, y su huella |
| `02_protocol/protocol-v2_translation_en.md` | Traducción al inglés, marcada como traducción |
| `03_registration_summary_en.md` | Resumen en inglés: hipótesis, métricas, estadística, partición, criterios de éxito, D6 y D7 |
| `04_osf_fields_en.md` / `.txt` | **Texto en inglés de cada campo de OSF**, listo para copiar |
| `05_data_split/` | `units.json`, `place-check.json` y las η de `c81b963`, y una versión legible |
| `06_addenda/` | D6 y D7 en inglés y en español literal, y `decisiones.md` en `c81b963` y en su versión actual |
| `07_development_report/` | Informe de desarrollo en `c81b963`, su versión corregida, la nota de erratas y los `analysis.json` |
| `08_verification/` | Verificación de que no quedan decisiones pendientes y comprobaciones automáticas |
| `09_repository_snapshot/` | Instantánea `git archive` del repositorio en `c81b963` (sin imágenes ni referencias) |
| `10_attachments_for_osf_fields/` | Los ficheros que se adjuntan dentro de los campos del formulario |

## Pasos en OSF

1. **Crear el proyecto.** Entra en https://osf.io y crea un proyecto llamado `PRISM-BO`. Es privado por defecto.
2. **Subir archivos.** En *Files → OSF Storage* sube:
   - la instantánea `09_repository_snapshot/BO-Lifosomal-Illness-c81b963.zip`;
   - el PDF `02_protocol/PRISM-BO_protocol_v2.pdf`;
   - los ficheros de `10_attachments_for_osf_fields/`.
   
   Si quieres, sube también el ZIP completo de este paquete.
3. **Abrir la plantilla.** Ve a *Registrations → New registration* y elige la plantilla **OSF Preregistration**.
4. **Rellenar los metadatos.** Copia de `04_osf_fields_en.md` los campos Title, Description, Contributors, License, Subject y Tags.
5. **Rellenar el resto del formulario.** Copia una a una las respuestas de `04_osf_fields_en.md`, que siguen los nombres y el orden del formulario actual (Overview, Research Design, Sampling, Variables, Analysis Plan, Other). Las opciones recomendadas:
   - *Foreknowledge of data or evidence*: **Authors' limited observation of the data could not influence their analysis decisions.** El campo siguiente explica por qué y qué se ha tocado de las secuencias de test.
   - *Study type*: **Simulation study**.
   - *Intention for causal interpretation* (opcional): **Direct inference on causal relationship(s)**.
   - *Blinding of experimental treatments*: **No blinding is involved.** El cegamiento procedimental frente a las referencias se explica en el campo siguiente.
6. **Adjuntar ficheros.** Los textos citan los ficheros subidos al almacenamiento del proyecto. Si un campo ofrece adjuntar, adjunta:
   - en *Study design*, el PDF;
   - en *Data collection procedures*, `units.json` y `data-split_en.md`;
   - en *Statistical models*, `phase3_analysis.py`.
7. **Enviar.** Revisa y envía el registro. Puedes poner un embargo de hasta cuatro años, pero la fecha del registro queda fija en cualquier caso. Sin embargo, el repositorio de GitHub ya es público, así que un embargo apenas oculta nada.
8. **Avisarme con el enlace o el DOI.** Lo guardo en `docs/osf/registro.txt` y hago commit. Sin ese commit, el código se niega a lanzar el test. Si lo prefieres, crea tú ese fichero con el enlace en una línea y haz commit.

## Antes de enviar, revisa tres cosas

- **Declaración de IA** (campo *Context and additional information*). La última frase declara que el código, los análisis y los documentos se desarrollaron con un asistente de IA bajo tu dirección. Recomiendo mantenerla: el historial de commits lo muestra, y las revistas candidatas piden declararlo.
- **Financiación y conflictos de interés.** No los conozco. Si aplican, añádelos al campo *Context and additional information*.
- **Persistencia del commit.** Hoy `c81b963` solo está en la rama de trabajo. Conviene avanzar `main` o crear una etiqueta (`prereg-v2`) para que el commit no dependa de esa rama. Puedo hacerlo yo si me das permiso.

## Verificar el paquete

```sh
sha256sum -c SHA256SUMS.txt
# En un clon del repositorio:
git show c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8:docs/protocolo-v2.md | sha256sum
#   → 1ffd95f3c65841bca0bfb2e23c9186350749215067702f715d1939d74cf1058f
```

El paquete se reconstruye con `docs/osf/paquete/build.sh DIRECTORIO_DE_SALIDA`.
