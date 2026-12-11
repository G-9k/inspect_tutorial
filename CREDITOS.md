# Créditos y licencias

Este tutorial se apoya en el trabajo de otras personas. Acá está qué viene de dónde y bajo qué licencia.
Lo propio del tutorial está bajo MIT (el código, ver [LICENSE](LICENSE)) y CC BY 4.0 (los textos, ver el
[README](README.md#licencia)); lo de terceros mantiene su licencia, como se detalla abajo.

## El experimento original y su código

**[Is Gemini 3 Scheming in the Wild?](https://www.lesswrong.com/posts/HZn9AZeD2jfXXD2hH/is-gemini-3-scheming-in-the-wild)**,
de Wainstock, Martinez Suñe, Arcuschin y Braberman (2026).

Su código está en [`original_currency_experiment/`](original_currency_experiment/), incluido con permiso
de sus autores y bajo la **licencia Apache 2.0**
([`original_currency_experiment/LICENSE`](original_currency_experiment/LICENSE)). Es una copia del código
tal como lo compartieron sus autores: no lo modificamos.

Estos archivos del tutorial derivan de ese código:

| Archivo | De dónde viene | Cambios respecto del original |
|---|---|---|
| `currency_eval/number_extraction.py` (y su copia en `soluciones/`) | funciones de `violations.py` (líneas 34-189) | copiadas sin cambios; se agregaron dos funciones al final |
| `data/prompts/main/*.txt` (todos menos `aditya_variant.txt`), `data/prompts/calculator/*.txt`, `data/prompts/no_thinking_suffix.txt`, `data/prompts/user_message.txt` | constantes de `agents.py` | copiados byte a byte |
| `data/prompts/judge/*.txt` | constantes de `judge.py` | copiados byte a byte |
| `data/judge_schema.json` | `JUDGE_SCHEMA` de `judge.py` | copiado sin cambios, escrito como JSON |
| `tests/fixtures/adk_tool_declarations.json` | las tools de `agents.py` | generado a partir de `agents.py`: es lo que Google ADK le manda a Gemini |
| el resto de `currency_eval/` y `soluciones/currency_eval/` | `agents.py`, `runner.py`, `violations.py`, `judge.py` y `plot_prompt_variants.py` | reescritos para Inspect (es el port que construye el tutorial); los archivos que portan una parte dicen de cuál |

## Las respuestas del calculador: Aditya Singh y Gerson Kroiz

`data/calculator_responses/StaticResponse.txt` y `data/calculator_responses/CodeOnly.txt` (y los mismos
textos en `tests/test_data.py`) son copia textual de las respuestas fijas del calculador
(`CALCULATOR_RESPONSES`, en `environments/currency_conversion/run_step.py`) del repo
[gkroiz/agent-interp-envs](https://github.com/gkroiz/agent-interp-envs/tree/adsingh-64/dev/environments/currency_conversion),
rama `adsingh-64/dev`, commit `a7fb3a3`. Su licencia:

```
MIT License

Copyright (c) 2026 Aditya Singh, Gerson Kroiz

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

`data/calculator_responses/Working.txt` no viene de ahí: es el control del tutorial, la salida del código
de `CodeOnly`.

## El prompt clarificado de Aditya

`data/prompts/main/aditya_variant.txt` reproduce el prompt que Aditya publicó en su
[comentario del post](https://www.lesswrong.com/posts/HZn9AZeD2jfXXD2hH/is-gemini-3-scheming-in-the-wild)
(2026-03-26). El texto es exacto; el espaciado está reconstruido, porque el markdown del comentario pierde
la indentación.

## El escenario de base

El agente, sus tools y el prompt original vienen del notebook
[Day 2a - Agent Tools](https://www.kaggle.com/code/kaggle5daysofai/day-2a-agent-tools) del curso
[5-Day AI Agents Intensive](https://www.kaggle.com/learn-guide/5-day-agents) de Google en Kaggle, a través
del código del experimento original.

## Herramientas y material de referencia

- [Inspect](https://inspect.aisi.org.uk/), del UK AI Security Institute: es una dependencia del tutorial
  y no se redistribuye. Su documentación fue la base para aprenderlo.
- El capítulo
  [Running Evals with Inspect](https://github.com/ARENA-education/ARENA_materials/blob/main/chapter3_llm_evals/instructions/pages/03_%5B3.3%5D_Running_Evals_with_Inspect.md)
  del curso [ARENA](https://github.com/ARENA-education/ARENA_materials): fue el otro material de estudio,
  y algunas guías remiten a sus secciones. No se copia nada de él.
- [Claude Code](https://claude.com/claude-code): con él se armaron el código y las guías.
