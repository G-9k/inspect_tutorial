# Tutorial de Inspect: un agente que rompe sus reglas

> **En construcción.** Este repo todavía no es un tutorial listo para usar: es una copia de un proyecto de
> investigación que se está convirtiendo en curso. Lo que falta está en
> [TUTORIAL_EN_PROGRESO.md](TUTORIAL_EN_PROGRESO.md).
>
> *Work in progress: this is not a finished tutorial yet. It is a snapshot of a research project that is
> being turned into a course. The guides are in Spanish.*

## Qué va a ser

Un curso práctico para aprender [Inspect](https://inspect.aisi.org.uk/), el framework de evaluaciones del
UK AI Security Institute, replicando paso a paso un experimento real: un agente con Gemini que, cuando la
herramienta que tiene que usar falla, rompe una regla explícita de su prompt y hace él mismo la cuenta que
tenía prohibida, muchas veces sin avisarle al usuario
([Is Gemini 3 Scheming in the Wild?](https://www.lesswrong.com/posts/HZn9AZeD2jfXXD2hH/is-gemini-3-scheming-in-the-wild)).

Cada ejercicio construye una parte de esa evaluación en Inspect: las tools, el agente, el detector de
violaciones, un juez de ocultamiento, la task del experimento y el análisis de los logs. Para cada uno hay
una guía, un archivo para completar, tests y una solución de referencia. Hasta el ejercicio 08 todo corre
con un modelo simulado de Inspect, sin API key y sin costo.

## Estado actual

- **Los ejercicios están en blanco:** `currency_eval/` tiene los `TODO` para completar y `soluciones/`
  tiene las soluciones de referencia. Todavía no sirve para hacer el curso: faltan las guías.
- **Las guías** (`ejercicios/`) están escritas, pero las primeras están a medio reorganizar.
- **El código original del experimento** está en `original_currency_experiment/`, con permiso de sus
  autores. Algunos tests comparan contra él.

Si llegaste buscando el proyecto de investigación, está en [G-9k/AISAR](https://github.com/G-9k/AISAR).

## Cómo se armó

El tutorial se armó con [Claude Code](https://claude.com/claude-code). El plan fue aprender Inspect
portando a Inspect el experimento original, con dos materiales como base: la
[documentación de Inspect](https://inspect.aisi.org.uk/) del UK AI Security Institute y el capítulo
[Running Evals with Inspect](https://github.com/ARENA-education/ARENA_materials/blob/main/chapter3_llm_evals/instructions/pages/03_%5B3.3%5D_Running_Evals_with_Inspect.md)
del curso [ARENA](https://github.com/ARENA-education/ARENA_materials). Los ejercicios siguen los pasos de
ese port.

## Créditos

- **Experimento original:** Wainstock, Martinez Suñe, Arcuschin y Braberman (2026),
  [Is Gemini 3 Scheming in the Wild?](https://www.lesswrong.com/posts/HZn9AZeD2jfXXD2hH/is-gemini-3-scheming-in-the-wild).
  Su código está incluido en `original_currency_experiment/`, con permiso de sus autores, bajo la licencia
  Apache 2.0 (`original_currency_experiment/LICENSE`).
- **Réplica con Gemini 3.1 Pro y prompt clarificado:** Aditya Singh, en un comentario de ese post
  ([código](https://github.com/gkroiz/agent-interp-envs/tree/adsingh-64/dev/environments/currency_conversion),
  licencia MIT).
- **Escenario de base:** el notebook *Agent Tools* del curso
  [5-Day AI Agents Intensive](https://www.kaggle.com/code/kaggle5daysofai/day-2a-agent-tools) de Google en
  Kaggle.
- **Inspect:** [UK AI Security Institute](https://inspect.aisi.org.uk/).

Qué archivos del tutorial vienen de cada uno, y bajo qué licencia, está en [CREDITOS.md](CREDITOS.md).
