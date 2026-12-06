# Erratas del informe de desarrollo

El informe `resultados-fase3_at_c81b963.md` es el del commit registrado y se deja tal cual. Tenía cuatro errores descriptivos. Ninguno afecta a una decisión, a η, a P1, a P2 ni a ningún registro sellado. La versión corregida es `resultados-fase3_corrected.md`, y las correcciones se anotan en la D7.

| Dónde | En `c81b963` | Correcto | Fuente |
|---|---|---|---|
| Reglas frente al óptimo a posteriori | "cotas demostradas: 2(h+1) = 6 al autorizar, para las reglas de cortes, saldos y rondas" | La cota demostrada de `cuts` al autorizar es n + h + 1 = 11. La de 6 vale para rondas y saldos | Tabla de cotas del manuscrito; `docs/teoria.md` |
| Tabla de P1, "Rechazadas sin daño / rechazadas" | 6/8 y 3/9 | Las mismas cifras, y además, con geometría definida: 6/7 (ORB-SLAM3) y 3/8 (Open3D) | `paper/generated/devOrb-macros.tex` y `devDense-macros.tex`, generados desde `results/fase3` |
| Criterio relativo | "se autorizaron dos transferencias que lo superan" | Una transferencia (fr1_plant) y un par de control (fr3_structure_notexture_near, donde las dos búsquedas coincidieron) | `results/fase3/decisions/tum-freiburg3_structure_notexture_near.json` (`coincidence: true`) |
| Sensibilidad ε | 15,8 % y 8,6 % | 15,7 % y 8,5 % (redondeo). Corregido en `3ce88c4` | `results/fase3/analysis.json` |
