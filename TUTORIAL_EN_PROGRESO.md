# Tutorial de Inspect: trabajo en progreso

Este repo **todavía no es un tutorial terminado.** Empezó como una copia del repo del proyecto de
investigación, [G-9k/AISAR](https://github.com/G-9k/AISAR), tal como quedó el 2026-11-25, cuando terminó
la réplica (commit `c3feced`). Primero fue la rama `tutorial` de ese repo, y el 2026-11-30 pasó a ser un
repo propio, con todo su historial. Por eso tiene cosas que un tutorial no debería tener:

- **`currency_eval/` tiene las soluciones de Gonzalo, no los stubs vacíos.** Quien siga el tutorial tiene
  que encontrar los `TODO` y los `NotImplementedError`.
- **Las guías del 00 al 05** todavía tienen analogías con Smalltalk y una estructura distinta de la del 06
  en adelante.
- **Hay material personal y del proyecto:** menciones a Gonzalo, al mentor, el presupuesto, los resultados
  de la réplica en `docs/`.
- **Falta el código de Ale** (`original_currency_experiment/`): en el proyecto está en `.gitignore`, así
  que nunca se subió. Sin él, 49 tests se saltean (los que comparan contra su código). Ver el punto 6.

El proyecto de investigación sigue en G-9k/AISAR. Los dos repos no se mezclan: si aparece un bug en algo
compartido (un test, un archivo de `data/`), se arregla allá y se trae acá:

```
git remote add proyecto https://github.com/G-9k/AISAR.git
git fetch proyecto
git cherry-pick <commit>
```

## Qué falta para que sea un tutorial

El plan completo está en [plan_rama_tutorial.md](plan_rama_tutorial.md): el paso 3 ("Armar el tutorial")
y la sección "Para que otros lo puedan usar". Está escrito pensando en ramas, pero los pasos son los
mismos. En resumen:

1. **Restaurar los stubs** de cada bloque desde el commit en que llegaron (verificado el 2026-11-25:
   todos tienen sus `NotImplementedError`):

   | Bloque | Archivos | Commit |
   |---|---|---|
   | 1 (00 a 03) | `ex00_hello.py`, `tools.py`, `dataset.py` | `c4f0790` |
   | 2 (04 y 05) | `calculator.py`, `agent.py` | `a5d4282` |
   | 3 (06 y 07) | `violations.py`, `judge.py` | `394dc83` |
   | 4 (08 y 09) | `task.py`, `analysis.py` | `d04f205` |

   Por ejemplo: `git checkout c4f0790 -- currency_eval/tools.py`. Los archivos que se dan hechos
   (`number_extraction.py`, `stats.py`, `run.py`) quedan como están en la punta. Ojo: `stats.py` cambió
   después del bloque 4 (ahora usa SciPy), así que **no** hay que restaurarlo.
2. **Corregir tres TODO de los stubs restaurados:** el del 04c muestra `get_model().generate(...)` sin
   `await`; el del 07d tiene que decir "si `run_status` no es `"ok"`"; y el del 09b (`cell_table`) se
   reescribió el 2026-11-25, después del commit del bloque 4: hay que copiar el comentario nuevo, que está
   en la versión resuelta de `analysis.py` de este repo.
3. **Reorganizar las guías 00 a 05** con la estructura de la 06 y la 07, y sacarles las analogías con
   Smalltalk.
4. **Sacar lo personal y lo del proyecto:** los resultados de `docs/`, las menciones a personas y al
   presupuesto, `arena_running_evals_with_inspect.txt` (reemplazarlo por un link a ARENA).
5. **README y `CLAUDE.md` propios del tutorial.** El `CLAUDE.md` le pide a Claude que dé pistas en vez de
   completar los stubs.
6. **Resolver el código de Ale.** Tiene licencia Apache 2.0, pero en el proyecto quedó afuera de git. Antes
   de incluirlo, confirmar con Ale que se puede redistribuir; si no, explicar en el README cómo
   conseguirlo, y aceptar que sin él esos 49 tests se saltean.
7. **Fijar la versión de Inspect** en `pyproject.toml` (`inspect_ai==0.3.285`).
8. **Verificar:** `pytest --soluciones` pasa entero, y `pytest` falla solo con mensajes
   `"Ejercicio NN: falta completar ..."`.
9. **Decidir el historial.** Hoy tiene todo el historial del proyecto, así que las soluciones quedan a un
   `git log` de distancia. Al publicarlo terminado se puede arrancar con un historial nuevo (un solo
   commit con el tutorial limpio y un link al proyecto como origen).
10. **Antes de difundirlo,** avisarles a Ale y a Aditya.

Cuando todo eso esté hecho, este archivo se borra.
