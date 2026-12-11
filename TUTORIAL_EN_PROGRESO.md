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
- **El código de Ale** (`original_currency_experiment/`) ya está incluido: sus autores dieron permiso el
  2026-12-10. Los créditos y las licencias están en [CREDITOS.md](CREDITOS.md).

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

1. ~~**Restaurar los stubs.**~~ Hecho el 2026-12-11 en la rama `limpieza`, desde los commits de cada
   bloque, incluido `solvers.py`, que faltaba en la tabla. Las soluciones del autor quedaron en el tag
   `mis-soluciones`.
2. ~~**Corregir los TODO de los stubs restaurados.**~~ Hecho: el `await` del 04c, el `run_status` del 07d
   y el comentario nuevo del 09b. Además se corrigieron el nombre del calculador (`calculation_agent`,
   como piden la guía 05 y los tests) y el `TODO` del 04b, y se mejoraron dos mensajes: el 01b trae un
   docstring de relleno y los tests del 07a avisan "falta completar".
3. **Reorganizar las guías 00 a 05** con la estructura de la 06 y la 07, y sacarles las analogías con
   Smalltalk.
4. **Sacar lo personal y lo del proyecto:** los resultados de `docs/` y las menciones a personas y al
   presupuesto. La copia del material de ARENA ya se reemplazó por un link (2026-12-10).
5. **README y `CLAUDE.md` propios del tutorial.** El `CLAUDE.md` le pide a Claude que dé pistas en vez de
   completar los stubs.
6. ~~**Resolver el código de Ale.**~~ Resuelto el 2026-12-10: Ale dio permiso, la carpeta se incluye con
   su `LICENSE`, y los créditos están en [CREDITOS.md](CREDITOS.md).
7. **Fijar la versión de Inspect** en `pyproject.toml` (`inspect_ai==0.3.285`).
8. **Verificar:** `pytest --soluciones` pasa entero, y `pytest` falla solo con mensajes
   `"Ejercicio NN: falta completar ..."`.
9. **Decidir el historial.** Hoy tiene todo el historial del proyecto, así que las soluciones quedan a un
   `git log` de distancia. Al publicarlo terminado se puede arrancar con un historial nuevo (un solo
   commit con el tutorial limpio y un link al proyecto como origen).
10. **Antes de difundirlo,** avisarles a Ale y a Aditya.

Cuando todo eso esté hecho, este archivo se borra.
