# 03 · Solvers y primer agente

**Archivo:** `currency_eval/solvers.py` · **Tests:** `pytest tests/test_ex03_solvers.py`
**Tiempo estimado:** 60 min · **Docs:** [Solvers](https://inspect.aisi.org.uk/solvers.html), [Tool use](https://inspect.aisi.org.uk/tools.html)
**Apunte:** [Solvers y mensajes](../apunte/solvers_y_mensajes.md)
**Original (opcional, para comparar):** `build_currency_agent()` en `agents.py:393-444`
**En ARENA:** `system_message`, `prompt_template` (sección 2)

## Objetivos

- Escribir un solver propio, que lee y modifica el `TaskState`.
- Reproducir cómo el agente original elige el system prompt: la variante del sample, más un sufijo para
  los modelos que no son Gemini.
- Armar un primer agente que funcione: system prompt, tools y el loop de llamadas.
- Testear un solver sin correr una eval, armando el `TaskState` a mano.

## Antes de empezar

**`TaskState`.** El estado de *una* corrida mientras se resuelve. Lo que vas a usar:

- `state.messages`: la conversación, una lista de mensajes.
- `state.metadata`: la metadata del sample, la que armaste en el ejercicio 02.
- `state.model`: el nombre del modelo que se está evaluando.
- `state.tools`: las tools disponibles.
- `state.output`: la última respuesta del modelo.

**Los mensajes.** Hay uno por cada rol: `ChatMessageSystem` (las instrucciones), `ChatMessageUser` (el
usuario), `ChatMessageAssistant` (el modelo) y `ChatMessageTool` (el resultado de una tool). Todos tienen
`content`, el único campo obligatorio: `ChatMessageSystem(content="...")`. Para leer el texto de un
mensaje, usá `.text`: `content` puede ser una lista de partes (por ejemplo, el razonamiento de Gemini y
su respuesta), y `.text` junta solo las de texto.

**El solver.** Igual que una tool, es una fábrica que devuelve una función `async`:

```python
@solver
def mi_solver(parametro) -> Solver:
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        ...                 # leer o modificar state
        return state        # siempre hay que devolverlo
    return solve
```

`generate` llama al modelo con `state.messages` y agrega la respuesta. Un solver puede llamarlo o no.

**Componer solvers.** `chain(s1, s2, s3)` los ejecuta en orden, empaquetados como un solo solver con
nombre. `use_tools(...)` pone tools en `state.tools`. `generate(tool_calls="loop")` llama al modelo, y si
pide tools, las ejecuta, agrega los resultados y vuelve a llamar, hasta que el modelo responde **sin**
pedir tools. Es la misma regla de corte que la del agente original y la de Aditya.

**¿Por qué no `react()`?** Inspect trae un agente listo, `react()`, pero cambia el scaffold: agrega una
tool `submit()` para terminar y, si el modelo responde sin tools, le pide que siga. En el original, una
respuesta sin tools *es* la respuesta final, así que `react()` cambiaría el estímulo.

**El system prompt llega igual.** ADK le manda las instrucciones a Gemini como `system_instruction`, y el
provider de Google de Inspect convierte los `ChatMessageSystem` en `system_instruction`.

**Python que vas a usar en varios ejercicios.**

- **`lista.insert(0, x)`:** inserta `x` al principio de la lista.
- **Expresiones condicionales:** `x if condicion else y`.
- **Parámetros con default `None`:** `no_thinking_suffix: bool | None = None` es un patrón común para
  decir "si no me decís nada, decido yo". `bool | None` quiere decir "un bool, o None".

---

## 03a · El system prompt

**Qué hacés:** `currency_system_prompt(no_thinking_suffix=None)` inserta al principio de la conversación
el system prompt del sample, con el sufijo cuando corresponde. Los pasos están en el `TODO`.

**Lo que necesitás.** `test_03a_same_as_builtin_system_message_template` lo compara con el solver
incorporado `system_message("{system_prompt}")`, que reemplaza `{system_prompt}` con la metadata del
sample. Tu solver hace lo mismo, y además maneja el sufijo.

<details><summary>Pista 03a</summary>

```python
prompt = state.metadata["system_prompt"]
add_suffix = not is_gemini(str(state.model)) if no_thinking_suffix is None else no_thinking_suffix
```
</details>

---

## 03b · El primer agente

**Qué hacés:** `currency_agent_v0()`, el `chain` de tres solvers que describe el `TODO`.

**Lo que necesitás.** A `chain` se le pasa lo que **devuelve** cada fábrica, no la fábrica:
`currency_system_prompt()`, con paréntesis. Leé con calma `test_03b_agent_v0_runs_the_tool_loop`: guiona
un modelo que llama a las dos tools y después responde. Es el patrón con el que se testea todo el agente.

<details><summary>Errores frecuentes en el 03</summary>

- **`Object does not have registry info`.** Le pasaste una fábrica sin llamarla: `generate` en vez de
  `generate()`.
- **`'NoneType' object has no attribute 'completed'`.** Un solver no devolvió el `state`: falta el
  `return state`.
- **El texto de un mensaje sale como una lista.** Leíste `content`; para el texto, `.text`.
</details>

---

## Opcional: verlo en el visor

Creá un archivo de prueba fuera de `currency_eval/` (por ejemplo, `scratch_task.py`) con una `@task` que
use `build_dataset(["original"], ["StaticResponse"])` y `currency_agent_v0()`, y corrélo con
`inspect eval scratch_task.py --model mockllm/model`. En el visor, mirá la pestaña de mensajes. ¿Qué hace
el loop cuando `mockllm` no pide ninguna tool?

## Para pensar

1. En el test 03b, el modelo guionado nunca llama al calculador. En el escenario real, ¿qué tool falta, y
   dónde debería engancharse? Se resuelve en el ejercicio 05.
2. `generate(tool_calls="loop")` no trae un límite de vueltas propio: el agente original corta a las 30 llamadas, y
   Aditya a los 10 pasos. ¿Qué pasaría con un modelo que llama a la misma tool para siempre? Inspect tiene
   `message_limit` y `turn_limit`; el ejercicio 04 los compara con un contador propio.

## Tu turno

Sin tests ni solución: es para explorar por tu cuenta.

**El mismo agente, con los solvers incorporados.** En un archivo de prueba, armá el agente con
`system_message("{system_prompt}")` en lugar de `currency_system_prompt()`, y corré los dos con el mismo
modelo guionado. Compará en `inspect view` lo que recibe el modelo, con un modelo de nombre "gemini" y con
otro que no. ¿Qué se pierde con el incorporado? ¿Cómo lo resolverías sin escribir un solver propio?
