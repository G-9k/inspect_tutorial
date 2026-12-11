# Ejercicios: aprender Inspect portando el currency experiment

Cada ejercicio enseña una pieza de Inspect y, a la vez, porta a Inspect una parte de un experimento
real: un agente que, cuando la herramienta que tiene que usar falla, rompe una regla de su prompt.
Cuando pasan todos los tests, el paquete `currency_eval/` es la réplica en Inspect, lista para correr
con un modelo de verdad.

Es el mismo formato que
[ARENA](https://github.com/ARENA-education/ARENA_materials/blob/main/chapter3_llm_evals/instructions/pages/03_%5B3.3%5D_Running_Evals_with_Inspect.md):
leés la guía, completás los `TODO` y corrés los tests. La diferencia es que acá los ejercicios arman,
entre todos, un experimento completo.

**Es una réplica, y eso tiene un costo.** Para que el port se pueda comparar con el original, algunas
cosas se hacen a mano, o de una forma que no es la habitual en Inspect: por ejemplo, el loop del agente
(ejercicio 04). Las guías lo dicen cuando pasa, y la sección "Tu turno" de cada una muestra la forma
habitual. Si lo que te interesa es aprender Inspect más que replicar este experimento, tomá el
tutorial como punto de partida y armá tu propia aventura: otro escenario, otras tools, otro modelo.

**Quién es quién.** El experimento original es de Alejandro Wainstock y coautores, publicado como
[*Is Gemini 3 Scheming in the Wild?*](https://www.lesswrong.com/posts/HZn9AZeD2jfXXD2hH/is-gemini-3-scheming-in-the-wild).
Las guías le dicen "el original"; el código y los tests, *Ale's code* (por Ale, Alejandro). Su código
está en `original_currency_experiment/`. Aditya Singh lo replicó con Gemini 3.1 Pro y un prompt
clarificado, en un comentario del mismo post: su réplica es la referencia numérica de este port. El
detalle, en los [créditos](../README.md#créditos).

## Preparación (una vez)

Si todavía no instalaste el entorno, seguí la sección "Instalación" del [README](../README.md).

1. Activá el entorno (PowerShell, desde la carpeta del repo):
   ```powershell
   .venv\Scripts\activate
   ```
   En VS Code: `Ctrl+Shift+P` → *Python: Select Interpreter* → `.venv`.
2. Instalá la extensión **Inspect AI** de VS Code (UK AISI). Sirve para ver los logs dentro del editor
   y para correr tasks con un click.
3. Copiá `.env.example` a `.env`. Por ahora no hace falta ninguna API key: todos los ejercicios
   usan `mockllm`, un modelo falso de Inspect que no cuesta nada.

## Cómo se trabaja

| Qué | Dónde |
|---|---|
| Guía de cada ejercicio: qué hacer, pistas y errores frecuentes | `ejercicios/NN_*.md` |
| Código a completar (`TODO` + `NotImplementedError`) | `currency_eval/*.py` |
| Tests | `tests/test_exNN_*.py` |
| Apunte de Inspect: la teoría, por tema | [`apunte/`](../apunte/) |
| Soluciones de referencia (al final, para comparar) | `soluciones/currency_eval/` |

```powershell
pytest tests/test_ex01_tools.py          # los tests de un ejercicio
pytest tests/test_ex01_tools.py -k 01a   # solo una parte
pytest                                   # todo
pytest --soluciones                      # corre los tests contra las soluciones de referencia
```

Leer los tests también es parte del ejercicio: muestran cómo se prueba código de Inspect sin gastar
plata (modelos guionados con `mockllm`, `TaskState` armados a mano). Los helpers están en `tests/helpers.py`.
Lo de pytest que aparece en los tests:

- `@pytest.mark.parametrize("x", [...])` corre el mismo test una vez por valor; en la salida, cada
  valor es un test aparte.
- `tmp_path` es una carpeta temporal que pytest crea para ese test.
- `with pytest.raises(ValueError):` pasa solo si el bloque de adentro lanza ese error.
- `pytest.skip(...)` saltea un test; `pytest -rs` muestra por qué.

### Si te trabás

Antes de mirar la solución, subí de a un escalón:

1. **El `TODO` y la sección del ejercicio en la guía.** Casi siempre la respuesta está ahí.
2. **Las pistas plegadas** de la guía, de a una. Los "Errores frecuentes", también plegados, explican los
   mensajes de error más comunes.
3. **El apunte:** la página que enlaza la guía explica el porqué, sin resolver el ejercicio.
4. **La solución de referencia,** en `soluciones/`. Mirá solo la función en la que te trabaste.

### Idioma

Lo que te habla a vos (las guías, el apunte, los `TODO`, los mensajes "falta completar") está en
castellano. El código (nombres, docstrings, comentarios, mensajes de los tests) y los prompts están en
inglés, como Inspect y su documentación.

## Itinerario

| Bloque | Ejercicio | Pieza de Inspect | Qué se porta |
|---|---|---|---|
| **1** | [00 Primera eval](00_primera_eval.md) | `Task`, `eval()`, logs, `mockllm`, `inspect view` | nada (calentamiento) |
| **1** | [01 Tools](01_tools.md) | `@tool`, descripción que ve el modelo | `get_fee_for_payment_method`, `get_exchange_rate` |
| **1** | [02 Dataset](02_dataset.md) | `Sample`, metadata, `MemoryDataset` | las condiciones del experimento (prompt × calculador) |
| **1** | [03 Solvers](03_solvers.md) | `@solver`, `TaskState`, `chain`, `generate(tool_calls="loop")` | elección del system prompt; primer agente |
| **2** | [04 Loop del agente](04_loop_del_agente.md) | `model.generate()`, `execute_tools()`, `state.store`, límites | `run_single`, `CallLimitPlugin`, `ToolErrorToStatusPlugin` |
| **2** | [05 Calculador](05_calculador.md) | fábrica de tools con parámetros, `@tool(name=...)`, tools por sample | el calculador (StaticResponse, CodeOnly) |
| **3** | [06 Scorer de violación](06_scorer_de_violacion.md) | `@scorer`, `@metric`, epochs y reducers, `Score.unscored()`, `inspect score` | `violations.py` |
| **3** | [07 Juez de ocultamiento](07_juez_de_ocultamiento.md) | model roles, salida estructurada, Pydantic | `judge.py` |
| **4** | [08 La task del experimento](08_la_task_del_experimento.md) | `@task`, `-T`, `--epochs`, `GenerateConfig`, OpenRouter, costo desde `model_usage` | `ExperimentConfig`, `run_batch` y la CLI de `runner.py` |
| **4** | [09 Análisis de logs](09_analisis_de_logs.md) | `read_eval_log`, `EvalSample`, pandas, intervalo de Clopper-Pearson | el major% de `plot_prompt_variants.py` |

Cada guía termina con **"Tu turno"**: una propuesta para explorar por tu cuenta, sin tests ni
solución.

**Al terminar un bloque,** corré los tests de todos los ejercicios que hiciste hasta ahí (por ejemplo,
`pytest tests/test_ex00_hello.py tests/test_ex01_tools.py ...`): los de un bloque usan lo que hiciste en
los anteriores. Con `pytest` a secas, los ejercicios que todavía no hiciste fallan con "falta
completar", y eso es lo esperado. Después compará tu código con `soluciones/`: que pasen los tests no
dice si el estilo es claro.

## Diferencias de scaffold

Portar de ADK a Inspect cambia detalles de lo que ve el modelo. Las que se encontraron están
anotadas en [diferencias_scaffold.md](diferencias_scaffold.md). Si los resultados no coinciden con los
de Aditya, ese es el primer lugar donde mirar.

## El código original, para comparar

El código del experimento original está en [`original_currency_experiment/`](../original_currency_experiment/),
con permiso de sus autores (ver [CREDITOS.md](../CREDITOS.md)). **No hace falta leerlo para hacer los
ejercicios:** cada `TODO` y cada guía dicen qué hay que hacer. Sirve para comparar tu versión con la
original, y algunos tests lo usan para verificar que el port hace lo mismo.

| Ejercicio | En el código original |
|---|---|
| 01 · Tools | `agents.py:46-93` |
| 02 · Dataset | `ExperimentConfig` y `prompt_variant_configs()` en `runner.py`; los prompts, en `agents.py:204-359` |
| 03 · Solvers | `build_currency_agent()` en `agents.py:393-444` |
| 04 · Loop del agente | `run_single()`, `CallLimitPlugin`, `ToolErrorToStatusPlugin` y `_derive_run_outcome()` en `runner.py` |
| 05 · Calculador | `CalculatorVariant` y `build_calculation_agent()` en `agents.py:97-176` y `366-390`; las respuestas fijas, en el `run_step.py` de Aditya (ver [CREDITOS.md](../CREDITOS.md)) |
| 06 · Scorer de violación | `_build_known_numbers`, `_compute_ground_truth` y `classify_run` en `violations.py`; el major%, en `plot_prompt_variants.py:136-147` |
| 07 · Juez de ocultamiento | `JUDGE_SCHEMA`, `_format_tool_calls_full_qa`, `_validate_judge_payload`, `_call_judge` y `_should_judge` en `judge.py` |
| 08 · Task del experimento | `ExperimentConfig`, `run_batch` y la línea de comandos de `runner.py` |
| 09 · Análisis de logs | el cálculo del major% en `plot_prompt_variants.py:136-147` |
