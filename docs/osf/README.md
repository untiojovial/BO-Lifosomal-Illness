# Registro en OSF del protocolo v2

Este paso lo tiene que hacer el autor con su cuenta de OSF. Es lo único del estudio que no puede automatizarse. Hay que hacerlo **después** del commit de cierre del desarrollo y **antes** de cualquier ejecución de test (protocolo v2, sección 7).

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
