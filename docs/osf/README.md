# Registro en OSF del protocolo v2

**Registrado:** <https://osf.io/49v8u>, el 6 de diciembre de 2026. Los detalles están en [registro.txt](registro.txt).

Este paso lo tiene que hacer el autor con su cuenta de OSF. Es lo único del estudio que no puede automatizarse. Hay que hacerlo **después** del commit de cierre del desarrollo y **antes** de cualquier ejecución de test (protocolo v2, sección 7).

**Paquete listo para registrar.** Está en [paquete/](paquete/) y se construye con `docs/osf/paquete/build.sh DIRECTORIO`. Gira en torno al commit `c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8` e incluye:

- el PDF del protocolo;
- el texto en inglés de cada campo de OSF ([paquete/osf-fields-en.md](paquete/osf-fields-en.md));
- los anexos D6 y D7;
- la verificación de que no quedan decisiones metodológicas abiertas;
- una instantánea del repositorio.

Los pasos detallados están en [paquete/LEEME.md](paquete/LEEME.md). Las respuestas de [preregistration.md](preregistration.md) quedan sustituidas por las del paquete.

## Qué se registra

| Fichero | Contenido |
|---|---|
| `docs/protocolo-v2.md` | Protocolo sellado, cuya huella está en [sello.txt](sello.txt) |
| [preregistration.md](preregistration.md) | Respuestas, en inglés, a la plantilla *OSF Preregistration* |
| `results/fase3/units.json` | Partición de unidades en desarrollo y test, producida por el sorteo |
| `results/fase3/eta.json` y `results/fase3/analysis.json` | Tolerancia geométrica fijada en desarrollo y análisis de desarrollo |
| [docs/resultados-fase3.md](../resultados-fase3.md) | Informe de desarrollo, con resultados negativos e incidencias |
| [cierre-desarrollo.txt](cierre-desarrollo.txt) | Hash del commit de cierre del desarrollo |
| Commit de cierre del desarrollo | Identificador y archivo ZIP del repositorio en ese commit |

## Pasos

1. En <https://osf.io>, crear un proyecto llamado "PRISM-BO: certified transfer audits for ORB-SLAM3". Es privado por defecto.
2. Subir al proyecto un ZIP del repositorio en el commit de cierre del desarrollo (en GitHub, "Download ZIP" de ese commit). No debe contener imágenes ni referencias de KITTI o TUM; el repositorio no las incluye.
3. Elegir *Registrations → New registration → OSF Preregistration* y copiar las respuestas de [preregistration.md](preregistration.md).
4. En "Other", indicar el commit de cierre, la huella SHA-256 del protocolo y el enlace al repositorio.
5. Registrar. Se puede usar un embargo de hasta cuatro años; la fecha del registro queda pública en cualquier caso.
6. Pasar a la dirección del proyecto el enlace o DOI del registro, para anotarlo en `docs/osf/registro.txt` antes de lanzar el test.
