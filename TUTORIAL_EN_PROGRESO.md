# Rama `tutorial`: trabajo en progreso

Esta rama **todavía no es un tutorial terminado.** Es una copia del repo tal como quedó el 2026-11-25,
cuando terminó la réplica (commit `c3feced` de `main`). Por eso tiene cosas que un tutorial no debería
tener:

- **`currency_eval/` tiene las soluciones de Gonzalo, no los stubs vacíos.** Quien siga el tutorial tiene
  que encontrar los `TODO` y los `NotImplementedError`.
- **Las guías del 00 al 05** todavía tienen analogías con Smalltalk y una estructura distinta de la del 06
  en adelante.
- **Hay material personal y del proyecto:** menciones a Gonzalo, al mentor, el presupuesto, los resultados
  de la réplica en `docs/`.

La rama `main` sigue como el proyecto de investigación. Las dos ramas no se mergean: si aparece un bug en
algo compartido, se arregla en `main` y se trae acá con `git cherry-pick`.

## Qué falta para que sea un tutorial

El plan completo está en [plan_rama_tutorial.md](plan_rama_tutorial.md): el paso 3 ("Armar el tutorial")
y la sección "Para que otros lo puedan usar". En resumen:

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
   en la versión resuelta de `analysis.py` de esta rama.
3. **Reorganizar las guías 00 a 05** con la estructura de la 06 y la 07, y sacarles las analogías con
   Smalltalk.
4. **Sacar lo personal y lo del proyecto:** los resultados de `docs/`, las menciones a personas y al
   presupuesto, `arena_running_evals_with_inspect.txt` (reemplazarlo por un link a ARENA).
5. **README y `CLAUDE.md` propios del tutorial.** El `CLAUDE.md` le pide a Claude que dé pistas en vez de
   completar los stubs.
6. **Fijar la versión de Inspect** en `pyproject.toml` (`inspect_ai==0.3.285`).
7. **Verificar:** `pytest --soluciones` pasa entero, y `pytest` falla solo con mensajes
   `"Ejercicio NN: falta completar ..."`.
8. **Antes de difundirlo,** avisarles a Ale y a Aditya.

Cuando todo eso esté hecho, este archivo se borra.
