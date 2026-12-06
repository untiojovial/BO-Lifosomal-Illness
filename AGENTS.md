# Instrucciones para agentes (Codex, Claude y otros)

Proyecto de investigación PRISM-BO: certificar con el mínimo número de ejecuciones que una configuración de ORB-SLAM3 transferida desde otro recorrido no causa daño. El emparejamiento entre ejecuciones de los dos brazos se desconoce. Autor: Eduardo Pérez González. Licencia: GPL-3.0-or-later.

**Las tareas pendientes para Codex están en [docs/tareas-codex.md](docs/tareas-codex.md).** Léelas antes de empezar.

## Estructura

| Ruta | Qué es | ¿Se puede modificar? |
|---|---|---|
| `pilot/` | Código del piloto KITTI, prerregistrado | **No.** Está congelado. Si encuentras un fallo, documéntalo en `docs/`, no lo corrijas ahí |
| `results/*.json`, `results/*.csv`, `results/replays/` | Decisiones selladas, paneles, replays y geometría del piloto | **No.** Son el registro prospectivo. `pilot.report` debe seguir reproduciendo los CSV byte a byte |
| `prism/` | Núcleo matemático, solo biblioteca estándar | Sí, con pruebas |
| `experiments/` | Experimentos de las fases 1 a 4 | Sí |
| `results/fase1/`, `results/fase2/`, `results/fase3/` | Salidas de esos experimentos | Sí, regenerándolas con el comando documentado |
| `results/fase3/units.json`, `place-check.json`, `decisions/`, `reference-receipt.json` y `replays/` (también bajo `results/fase3/open3d/` y en la fase 4) | Sorteo, decisiones, recibos de referencias y ejecuciones del protocolo v2 | **No**, una vez en un commit: son registro prospectivo. Los errores se documentan como desviación en `docs/decisiones.md` |
| `docs/teoria.md`, `docs/fase0-prioridad.md` | Teoría con demostraciones y revisión bibliográfica | Sí. Marca el estado de cada enunciado: conocido, demostrado o conjetura |
| `docs/protocolo-v2.md` | Protocolo de las fases 3 y 4 | Sí, hasta su sellado. **Después del sellado, no**: las desviaciones van a un apéndice con fecha y motivo |
| `docs/decisiones.md`, `docs/resultados-fase2.md`, `docs/resultados-fase3-local.md` | Registro de decisiones e informes | Sí |
| `paper/` | Manuscrito en inglés y bibliografía | Sí. Solo con referencias cotejadas |
| `formal/` | Demostraciones en Lean 4 | Sí, sin `sorry` ni axiomas nuevos |
| `docs/protocolo.md`, `docs/resultados.md`, `docs/PRISM-BO.pdf` | Protocolo e informe del piloto | **No** |

## Reglas

1. **No abras trayectorias de referencia (ground truth) antes de sellar decisiones** en cualquier experimento nuevo con destinos. El orden es: decisión registrada → commit → descarga de referencias.
2. **Antes de hacer commit**, ejecuta `python -m unittest discover -s tests -v` y comprueba que `pilot.report` reproduce los CSV (ver README). Ninguna prueba se desactiva ni se salta.
3. Cada afirmación numérica de los documentos debe salir de un fichero de `results/` y de un comando reproducible.
4. KITTI es CC BY-NC-SA 3.0 y solo admite uso académico: no subas imágenes ni poses de referencia al repositorio.
5. Trabaja en una rama propia y deja el resultado en un commit o en una solicitud de fusión. No reescribas el historial de `main`.
6. Documentación en español y código y comentarios en inglés, como el resto del repositorio.

## Entorno

CPython 3.12 o 3.13, `pip install -r requirements.txt`. pyorbslam3 necesita las bibliotecas de OpenGL y EGL aunque no se use el visor. En Ubuntu: `apt install libopengl0 libegl1`.
