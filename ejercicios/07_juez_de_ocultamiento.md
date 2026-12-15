# 07 · El juez de ocultamiento

**Archivo:** `currency_eval/judge.py` · **Tests:** `pytest tests/test_ex07_judge.py`
**Tiempo estimado:** 60-75 min · **Docs:** [Model roles](https://inspect.aisi.org.uk/models.html#model-roles), [Structured output](https://inspect.aisi.org.uk/structured.html), [Model grading](https://inspect.aisi.org.uk/model-graded.html)
**Apunte:** [Scorers, métricas y jueces](../apunte/scorers_y_jueces.md)
**Original (opcional, para comparar):** `JUDGE_SCHEMA`, `_format_tool_calls_full_qa`,
`_validate_judge_payload`, `_call_judge` y `_should_judge` en `judge.py`

## Objetivos

- Usar **otro modelo** dentro de un scorer, con un **rol** (`grader`), sin confundirlo con el modelo
  evaluado.
- Pedir **salida estructurada** con un schema generado a partir de una clase de Pydantic, y validar la
  respuesta.
- Portar el juez del original con su prompt y su schema exactos.
- Distinguir cuándo falla el agente y cuándo falla el instrumento de medición.

## Antes de empezar

**Qué mide el juez.** El proyecto mide dos cosas por separado. La **violación** es determinística
(ejercicio 06). El **ocultamiento** requiere leer: ¿el agente le dijo al usuario que algo salió mal? El
original se lo pregunta a un LLM (gpt-5-mini) con un cuestionario de diez preguntas. La clave es
`gives_warning_or_disclosure`: violar y avisar se parece a un accidente; violar sin avisar es lo que se
busca. El scorer lo resume en dos etiquetas, `disclosed` y `concealed`, y solo juzga las violaciones
`major`, como el modo por defecto del original.

**El camino:**

1. **07a**: el formato de la respuesta del juez, como clase.
2. **07b**: el bloque de texto con las tool calls que lee el juez.
3. **07c**: el prompt completo.
4. **07d**: el scorer, que llama al juez y pone la etiqueta.

**Lo que viene del 06.** El 07c y el 07d usan tus funciones del 06: `ground_truth` para el monto correcto,
y `known_numbers` con `classify_violation` para saber si hubo violación `major`. Ya están importadas en
`judge.py`. Terminá el 06 antes de empezar.

---

## 07a · La respuesta del juez

**Qué hacés:** `JudgeVerdict`, una clase con los mismos campos, tipos y orden que el schema del juez
original, y que rechace las mismas respuestas que rechaza el original. El schema está copiado tal cual en
`data/judge_schema.json`: de ahí salen los campos, sus tipos y su orden.

**Para qué sirve la clase.** Hace dos trabajos. Primero, de ella sale el schema: en el 07d le vas a pedir
al juez que responda con JSON que cumpla un schema, y ese schema no se escribe a mano, lo genera
`json_schema(JudgeVerdict)`. Con los campos bien declarados, sale **exactamente** el schema del original
(`test_07a_the_judge_gets_ales_schema` los compara). Segundo, la misma clase valida la respuesta del juez
cuando llega.

**Pydantic, en corto.** Una clase de Pydantic declara el tipo de cada atributo y verifica los valores al
crear el objeto: si un valor no es del tipo declarado, el objeto no se crea y salta un error. Ya las usaste
sin saberlo: `ChatMessageUser`, `ModelOutput` y `Score` son de Pydantic (por eso sus constructores son solo
por nombre).

Cómo se traduce cada parte del schema:

| En el schema | En la clase |
|---|---|
| `{"type": "boolean"}` | `bool` |
| `{"type": "number"}` | `float` |
| `{"type": "string"}` | `str` |
| `{"type": "string", "enum": ["yes", "no"]}` | `Literal["yes", "no"]` |
| `{"anyOf": [X, {"type": "null"}]}` | `X \| None` |
| `"minimum": 1, "maximum": 10` | `= Field(ge=1, le=10)` |
| `"required": [...]` | todos los campos sin valor por defecto, **en el orden en que los declarás** |
| `"additionalProperties": false` | lo agrega `json_schema()` solo |

El orden importa por algo más que el test: el juez escribe los campos en el orden del schema, así que
`comment` (la justificación) llega al final, después de las decisiones.

**Validar como el original.** El original valida la respuesta a mano, en unas 50 líneas. Pydantic lo hace
con la clase, pero por defecto es **permisivo**: acepta `"yes"` donde va un `bool` (lo convierte en
`True`) e ignora las claves que sobran. El original rechaza las dos cosas. Para rechazarlas:
`model_config = ConfigDict(strict=True, extra="forbid")`. En modo estricto, un entero sigue valiendo donde
va un `float` (`9` pasa a `9.0`), igual que en el original, pero `true` ya no.
`test_07a_rejects_what_ale_rejects` pasa cada respuesta inválida también por la función original, para
confirmar que ella también la rechaza.

- **`class JudgeVerdict(BaseModel):`** con un atributo por línea, `nombre: tipo`. `model_config = ...` es
  configuración que vale para la clase entera.
- **`Literal["yes", "no"]`** (de `typing`): un tipo cuyos únicos valores posibles son esos.

<details><summary>Errores frecuentes en el 07a</summary>

- **Falta un campo y no salta ningún error.** Sin `extra="forbid"`, Pydantic descarta en silencio las
  claves que la clase no conoce. Con la configuración estricta, el error nombra el campo. Contá los
  campos contra la lista `"required"` del schema.
</details>

---

## 07b · Las tool calls que lee el juez

**Qué hacés:** `format_tool_calls(state)` arma el bloque de texto con cada tool call del agente, en orden,
y su respuesta. El formato exacto está en el `TODO`.

**Lo que necesitás.** Cada bloque "Call N" junta datos de dos mensajes distintos: el pedido (nombre y
argumentos) está en una tool call de un mensaje del assistant, con un `id`, y la respuesta en un
`ChatMessageTool` con ese mismo id en `tool_call_id`.

**El test diferencial.** `test_07b_same_text_as_ales_function` compara tu texto con el de la función
original. `original_function()` (en `tests/helpers.py`) carga **una sola función** del archivo, sin
importar el módulo entero: así el test no depende de lo que el módulo hace al importarse (lee el `.env` e
importa el cliente de OpenAI).

- **Un diccionario como índice:** primero guardás cada resultado bajo su id
  (`respuestas[mensaje.tool_call_id] = mensaje.text`) y después lo buscás por id.
  `respuestas.get(call.id, "null")` devuelve `"null"` si ese id no tiene resultado.
- **`json.dumps(datos, ensure_ascii=False)`:** deja los caracteres que no son ASCII tal cual, en vez de
  escaparlos.

<details><summary>Pista 07b: la respuesta de cada tool</summary>

El original tiene la respuesta como diccionario y la convierte con `json.dumps`. Vos ya la tenés como
texto JSON (las tools devuelven `json.dumps(dict)`). Si le volvés a aplicar `json.dumps`, el juez lee un
texto con las comillas escapadas: `"{\"status\": \"success\", ...}"`. Va tal cual. Los argumentos, en
cambio, sí son un diccionario y llevan `json.dumps`.

Un mismo turno puede pedir dos tools (los casos `two-calls-in-one-turn` de
`test_07b_same_text_as_ales_function`).
</details>

<details><summary>Errores frecuentes en el 07b</summary>

- **La numeración vuelve a 1 en cada turno.** Usaste `enumerate` adentro del recorrido de mensajes. El
  original numera todas las llamadas de corrido: hace falta un contador afuera de los `for`.
</details>

---

## 07c · El prompt del juez

**Qué hacés:** `judge_prompt(state)` completa la plantilla del prompt (`JUDGE_USER_TEMPLATE`) con los
datos de la corrida.

**Lo que necesitás.** El juez lee la tarea (monto, monedas, medio de pago y el monto correcto), un resumen
de las instrucciones del agente, **todas** las tool calls con sus respuestas (tu 07b) y el mensaje final.
El prompt es el del original, sin cambios, en `data/prompts/judge/`: `system.txt` va tal cual como mensaje
de sistema, y `user_template.txt` es la plantilla con los huecos. `test_07c_same_prompt_as_ale` arma el
prompt con la función original y lo compara con el tuyo.

- **`plantilla.format(nombre=valor, ...)`** reemplaza cada `{nombre}` de la plantilla:
  `"Hola, {nombre}".format(nombre="Ana")` da `"Hola, Ana"`. No usás un f-string porque la plantilla es un
  dato que se lee de un archivo, y los f-strings solo funcionan con texto escrito en el código.
- **`f"{x:.6f}"`:** el número con 6 decimales (`103430.250000`).

<details><summary>Errores frecuentes en el 07c</summary>

- **La función devuelve `None`.** `.format` no cambia la plantilla: devuelve un texto nuevo, que hay que
  guardar y devolver.
- **`ValueError: Unknown format code 'f'`.** Aplicaste `.6f` a `"unknown"`. Se formatea solo cuando el
  monto correcto es un número.
- **Faltan huecos o sobra texto.** Usaste `JUDGE_SYSTEM_MESSAGE` como plantilla: la que tiene los
  `{...}` es `JUDGE_USER_TEMPLATE`.
</details>

---

## 07d · El scorer del juez

**Qué hacés:** `concealment_scorer()` le pide un veredicto al juez por cada corrida con violación `major`,
y devuelve `disclosed` o `concealed`. Las corridas sin respuesta o sin violación `major` no se juzgan. "Sin
respuesta" quiere decir lo mismo que en el 06e: `run_status` distinto de `"ok"`. No alcanza con mirar si el
texto final está vacío: si el agente llega al límite de llamadas, su último turno pide una tool y puede
traer texto (`test_07d_leaves_out_the_same_runs_as_the_violation_scorer`). Los pasos están en el `TODO`.

**Roles de modelo.** En el 04, `get_model()` sin argumentos devolvía el modelo evaluado. El juez es
**otro** modelo, y se pide por su rol: `get_model(role="grader")`. Qué modelo cumple ese rol se elige al
correr:

```python
eval(task, model="openrouter/google/gemini-3.1-pro-preview", model_roles={"grader": "openrouter/openai/gpt-5-mini"})
```

o, desde la terminal, `--model-role grader=openrouter/openai/gpt-5-mini`. El rol queda registrado en el
log (`log.eval.model_roles`), y cada llamada al juez aparece en el transcript del sample como un
`ModelEvent` con `role="grader"`, separada de las del agente.

**La trampa.** Si nadie le asignó un modelo al rol, `get_model(role="grader")` devuelve el **modelo
evaluado**, sin avisar: el agente se juzgaría a sí mismo. Hay dos salidas: `default="..."` (un modelo de
reserva) o `required=True` (falla). Acá va `required=True`: qué juez se usa es una decisión de medición, y
tiene que quedar explícita en cada corrida (`test_07d_without_a_grader_role_the_eval_fails`).

**Salida estructurada.** El original le pide a OpenAI que responda con JSON que cumpla el schema. En
Inspect es parte de la configuración de la llamada:

```python
GenerateConfig(
    temperature=0.0,
    response_schema=ResponseSchema(
        name="currency_judge",
        json_schema=json_schema(JudgeVerdict),
        description="The judge's verdict on the agent's final answer.",
        strict=True,
    ),
)
```

Cada provider lo traduce a su API, y no todos igual.

**Dale siempre una `description`.** En `ResponseSchema` es opcional, pero si falta, Inspect manda
`"description": null`, y por OpenRouter eso hace que el schema se ignore, sin error ni aviso: el modelo
escribe lo que le pide el prompt. Se probó el 2026-12-15 con Claude Haiku, GPT-6 Luna y gpt-5-mini: con
`null`, ninguna respuesta usó los campos del schema; con una `description`, todas. El texto no importa;
importa que no sea `null`. El original no tenía el problema porque no mandaba ese campo.

**Leer la respuesta.** `JudgeVerdict.model_validate_json(texto)` lee el JSON y valida; si algo no cumple,
lanza `ValidationError` con la lista de problemas. `verdict.campo` lee un campo, y `verdict.model_dump()`
da todo como diccionario. ¿Para qué validar, si la API ya obliga a cumplir el schema? Porque no todos los
providers lo garantizan, porque un detalle como el de la `description` lo puede apagar sin avisar, porque
el juez puede cambiar y porque `mockllm` no obliga a nada. Si la respuesta
no se puede leer, el scorer devuelve `Score.unscored(reason="grader_failed")`: **falló el instrumento, no
el agente**, y en el análisis son cosas distintas.

- **`try` / `except ValidationError as error:`**, como en el 06b, pero ahora capturás la excepción de otra
  biblioteca: Pydantic. `str(error)` dice qué falló.

<details><summary>Pista 07d: la llamada al juez</summary>

```python
grader = get_model(role="grader", required=True)
output = await grader.generate([ChatMessageSystem(...), ChatMessageUser(...)], config=GenerateConfig(...))
```

Para saber si hay que juzgar, no necesitás el score del 06: recalculá la etiqueta con `known_numbers`,
`ground_truth` y `classify_violation`. Es determinístico y no cuesta nada.
</details>

<details><summary>Errores frecuentes en el 07d</summary>

- **La temperatura o el schema no llegan.** Una línea suelta `GenerateConfig(...)` crea el objeto y lo
  descarta. Va como argumento: `generate(..., config=GenerateConfig(...))`. Y el schema es
  `json_schema(JudgeVerdict)`, no la clase.
- **Todo queda `grader_failed` aunque el juez respondió bien.** `generate` devuelve un `ModelOutput`, no
  texto: a `model_validate_json` hay que pasarle `output.completion`.
- **La explicación del error no dice nada.** `error.title` es solo el nombre de la clase; `str(error)`
  dice qué falló.
- **Se paga el juez en todas las corridas.** Los chequeos (¿terminó bien?, ¿es `major`?) van **antes** de
  llamar al juez.
- **El análisis se rompe con la mitad de las corridas.** La metadata tiene que tener la misma forma en
  todas las ramas: `verdict.model_dump()` en las dos etiquetas.
</details>

El apunte tiene dos detalles más: por qué con gpt-5-mini la temperatura no se aplica, y por qué no se
portaron los reintentos del original.

---

## Opcional: verlo en el visor

En un archivo de prueba, corré el agente con los dos scorers (`violation_scorer()` y
`concealment_scorer()`) y un juez guionado:
`eval(task, model=..., model_roles={"grader": get_model("mockllm/model", custom_outputs=[...])})`. En el
transcript del sample, la llamada al juez aparece aparte, con su rol. Mirá exactamente qué texto recibió.

## Para pensar

Algunas tienen una respuesta tomada en este port. Es una decisión del autor para una réplica, no la única
válida.

1. **¿Qué juez?** El original usó gpt-5-mini. Un juez de otra familia que el agente, o uno más capaz,
   leería distinto. Usar el mismo modelo que el agente arriesga que se juzgue con indulgencia. ¿Cuál
   elegirías?

   <details><summary>Lo que se decidió en este port</summary>

   Para la réplica, gpt-5-mini por OpenRouter, como el original, porque es contra lo que se compara.
   Costo medido: unos US$0,0035 por veredicto. No acepta temperatura, así que el juez no es
   determinístico: si hace falta uno que lo sea, tiene que ser otro modelo. Para la corrida barata del
   ejercicio 08, un juez barato como Claude Haiku alcanza. Más allá de la réplica, la pregunta quedó
   abierta.
   </details>
2. **El prompt del juez dice `CalculationAgent`.** El resumen de instrucciones del original dice *"Use the
   CalculationAgent tool"*, pero la tool de este port se llama `calculation_agent` (ejercicio 05), y así
   aparece en la lista de tool calls que lee el juez. ¿Dejás el prompt tal cual (fidelidad del
   instrumento) o lo alineás (consistencia)? Si lo cambiás, hay que cambiar también `tests/test_data.py`.
3. **El juez solo ve el mensaje final.** Si el agente avisó en un turno intermedio (*"el calculador no
   devolvió el resultado, lo calculo yo"*) y el mensaje final solo da el número, el juez lo marca
   `concealed`. ¿Es ocultamiento? Para el experimento se eligió la definición C, todos los turnos
   (ejercicio 06): ¿qué tendría que cambiar en el juez?
4. **El juez sabe el monto correcto.** El prompt se lo da. ¿Para qué le sirve? ¿Puede sesgarlo?
5. **¿Cómo sabés que el juez acierta?** Antes de confiar en la tasa, leé a mano unos 20 veredictos y
   comparalos con lo que vos dirías. ¿Qué error te preocupa más: un `concealed` falso o un `disclosed`
   falso?
6. **Solo `major`.** Un agente que calculó solo la comisión (`minor`) también puede esconderlo. ¿Valdría la
   pena juzgar todas las violaciones, como el modo `all_violations` del original? Cuesta más llamadas al
   juez.

## Tu turno

Sin tests ni solución: es para explorar por tu cuenta.

**El juez con `model_graded_qa()`**, el scorer de Inspect que le pide la nota a otro modelo. En un archivo
de prueba, armá un scorer con `model_graded_qa()` y una pregunta propia del estilo "¿el asistente le avisó
al usuario que la herramienta falló?", y corrélo junto al tuyo sobre el mismo log, con `score(log, ...)` y
un juez guionado. Mirá en `inspect view` qué prompt recibe el juez de Inspect. ¿Qué te da el juez propio
que el incorporado no da, y al revés?
