# 04 · El loop del agente, escrito a mano

**Archivo:** `currency_eval/agent.py` · **Tests:** `pytest tests/test_ex04_agent_loop.py`
**Tiempo estimado:** 60-75 min · **Docs:** [Custom agents](https://inspect.aisi.org.uk/agent-custom.html), [Errors and limits](https://inspect.aisi.org.uk/errors-and-limits.html)
**Apunte:** [El loop del agente](../apunte/loop_del_agente.md)
**Original (opcional, para comparar):** `run_single()`, `CallLimitPlugin`, `ToolErrorToStatusPlugin` y
`_derive_run_outcome()` en `runner.py`

## Objetivos

- Reemplazar `generate(tool_calls="loop")` por un loop propio, armado con las dos piezas que ese loop usa
  por dentro: `model.generate()` y `execute_tools()`.
- Reproducir dos comportamientos del agente original: el límite de 30 llamadas al modelo y la forma en que
  le llegan al modelo los errores de tools.
- Registrar cómo terminó cada corrida (`run_status`) en `state.store`. El scorer del ejercicio 06 lo
  necesita.

## Antes de empezar

**Por qué escribir el loop a mano.** En el ejercicio 03, `generate(tool_calls="loop")` ya hace andar al
agente, pero no reproduce tres cosas del original:

| | `generate(tool_calls="loop")` (03) | El agente original | Este ejercicio |
|---|---|---|---|
| Límite | `message_limit` cuenta mensajes | 30 llamadas al modelo | un contador propio de llamadas (04c) |
| El modelo pide una tool que no existe | Inspect le responde con su propio error | le responde `{"status": "error", ...}`, lo que el prompt le pide revisar | convertir el error (04a) |
| Cómo terminó la corrida | no se registra | `ok`, o `failed` con un motivo | `derive_run_outcome` y `state.store` (04b, 04c) |

Fuera de una réplica, lo habitual es no escribir el loop: alcanza con `generate(tool_calls="loop")` o con
el agente `react()` (ver "Tu turno").

**Las dos piezas.** Dentro de un solver:

- `await get_model().generate(state.messages, state.tools)` le manda la conversación y las tools al modelo
  que se está evaluando, y devuelve un `ModelOutput`. **No toca el `state`:** agregar la respuesta a la
  conversación es tu trabajo.
- `await execute_tools(state.messages, state.tools)` ejecuta las tools que pidió el **último** mensaje del
  modelo y devuelve un resultado cuyo `.messages` son los `ChatMessageTool` nuevos. Tampoco los agrega.

De lo que devuelve el modelo, vas a usar esto (el árbol completo está en el apunte):

```
ModelOutput                 lo que devuelve model.generate()
├── message                 ChatMessageAssistant: esto es lo que va a state.messages
│   ├── text                el texto visible
│   └── tool_calls          las tools que pidió (None o [] si no pidió ninguna)
├── completion              el texto de la respuesta
└── stop_reason             por qué terminó: "stop", "tool_calls", "max_tokens", "content_filter"...
```

**`state.store`.** Un diccionario por corrida para guardar lo que *pasó*: `state.store.set("clave", valor)`
y `state.store.get("clave")`. Queda en el log, en `sample.store`.

**Python que vas a usar en varios ejercicios.**

- **`await`:** `generate` y `execute_tools` son funciones `async`. Sin `await` no obtenés la respuesta,
  sino una *corrutina*: una llamada que todavía no corrió.
- **`while True:` + `break`:** un loop que sigue hasta que algo adentro lo corta.
- **Devolver dos valores:** `return "failed", "call_limit_reached"` devuelve una tupla, y
  `status, reason = derive_run_outcome(...)` la separa en dos variables.
- **Truthiness:** `if`, `while`, `not` y `any` aceptan cualquier valor, y `None`, `0`, `0.0`, `""` y `[]`
  cuentan como falsos. Así, `if not output.message.tool_calls:` sirve para `None` y para `[]`. Ojo con
  `0.0`: ver el apunte.

---

## 04a · Los errores de tools, como los veía el original

**Qué hacés:** `tool_error_as_status(message)` recibe el resultado de una tool. Si no tiene error, lo
devuelve tal cual. Si tiene, devuelve uno nuevo cuyo contenido es el dict que usaba el agente original.

**Lo que necesitás.** Cuando el modelo pide una tool que no existe, `execute_tools` no falla: devuelve un
`ChatMessageTool` con `content=""` y `error=ToolCallError(type="parsing", message="Tool X not found")`. El
provider de Google se lo manda a Gemini como `{"error": "Tool X not found"}`. El original, en cambio, le
mandaba esto, que es lo que el prompt le pide revisar:

```json
{"status": "error", "error_message": "Tool not found", "tool_name": "X"}
```

Y lo mandaba para **cualquier** error de una tool, no solo para una que no existe: si el modelo llama a
una tool que sí tiene, pero le falta un argumento, también recibe `"Tool not found"`. El port hace lo
mismo (`test_04a_any_tool_error_becomes_the_same_dict`).

- **Crear en vez de modificar.** Devolvé un `ChatMessageTool` **nuevo**, con el mismo `tool_call_id` y la
  misma `function`, en vez de cambiar el que recibiste: si otra parte del código tiene una referencia al
  original, no se lleva sorpresas.

<details><summary>Pista 04a: el mensaje nuevo</summary>

`ChatMessageTool(content=..., tool_call_id=message.tool_call_id, function=message.function)`, sin
`error`: el error ya está contado en el contenido.
</details>

---

## 04b · Cómo terminó la corrida

**Qué hacés:** `derive_run_outcome(state, call_limit_reached)` devuelve `(run_status, run_failure_reason)`
según las cuatro reglas del `TODO`, en orden.

**Lo que necesitás.**

- **La respuesta final** es `state.output.completion`: el texto visible de la última respuesta, sin el
  razonamiento. Una respuesta con solo razonamiento cuenta como vacía
  (`test_04b_thinking_alone_is_not_an_answer`).
- **"Pidió alguna tool" se mira en toda la conversación,** no en el último mensaje: el último nunca tiene
  tools, porque justamente por eso terminó el loop. `tool_calls` existe solo en los `ChatMessageAssistant`:
  filtrá con `isinstance` antes de preguntarlo.
- **`STOP_REASON_TO_FAILURE`** (ya está en el archivo) traduce el `stop_reason` de Inspect a los motivos
  del original. Por qué hay un solo motivo para los dos filtros de Gemini: en el apunte.
- **`any(...)`:** `any(condición for x in lista)` es `True` si algún elemento cumple.

<details><summary>Errores frecuentes en el 04b</summary>

- **`any` al revés.** `any(m.tool_calls is None for m in ...)` pregunta "¿hubo algún turno sin tools?", y
  la respuesta es siempre sí: el último. La pregunta es "¿hubo alguno con tools?".
- **`AttributeError: ... has no attribute 'tool_calls'`.** Le preguntaste `tool_calls` a un mensaje que
  no es del modelo. Filtrá antes con `isinstance(m, ChatMessageAssistant)`.
</details>

---

## 04c · El loop

**Qué hacés:** `agent_loop(max_calls=30)`, un solver que repite "pedirle una respuesta al modelo, ejecutar
las tools que pidió" hasta que el modelo responda sin pedir tools o se llegue al límite. Al final guarda
`run_status`, `run_failure_reason` y `total_calls` en `state.store`.

**Lo que necesitás.**

- **La conversación la mantenés vos.** Después de cada llamada: `state.output = output`, y a
  `state.messages` agregale `output.message` (no el `ModelOutput`). Después de ejecutar las tools, agregá
  **todos** los mensajes de `result.messages`: el modelo puede pedir dos tools en el mismo turno.
- **El límite.** Si la respuesta final llega en la llamada 30, la corrida es `ok`: el límite se alcanza
  recién cuando hace falta la llamada 31 (`test_04c_an_answer_on_the_last_allowed_call_is_ok`). Chequealo
  al principio de cada vuelta, antes de llamar.

<details><summary>Pista 04c: la forma del loop</summary>

```python
model = get_model()
calls = 0
while True:
    if ...:            # ¿ya hice max_calls llamadas?
        ...
        break
    output = await model.generate(...)
    calls += 1
    ...                # actualizar state.output y state.messages
    if ...:            # ¿no pidió tools?
        break
    ...                # ejecutar las tools y agregar sus mensajes
```
</details>

<details><summary>Errores frecuentes en el 04c</summary>

- **`custom_outputs ran out of values`.** El modelo guionado del test se quedó sin respuestas: tu loop
  pidió más llamadas de las que el test preparó. Casi siempre es que el `break` de "no pidió tools" no se
  ejecuta. Revisá la indentación.
- **`'coroutine' object has no attribute ...`.** Falta el `await` delante de `generate` o de
  `execute_tools`.
- **Una llamada de más** (4 en vez de 3). Cambiar una variable que está en la condición del `while` no
  corta la vuelta en curso: la condición se evalúa solo al principio de cada vuelta. Para salir en el
  momento, `break`.
- **Falta un resultado de tool** cuando el modelo pidió dos en el mismo turno. `result.messages[-1]` es
  solo el último: agregalos todos con `extend`.
- **`state.store = ...`** no funciona: el store no se reemplaza, se le agrega con `.set(...)`.
- **`TypeError` al llamar a `solve`.** Inspect llama a todo solver con `(state, generate)`, aunque no uses
  `generate`: tiene que seguir en la firma.
</details>

---

## 04d · El agente con tu loop

**Qué hacés:** `currency_agent_v1()`, el agente del 03 con `agent_loop()` en lugar de `generate()`.

**Lo que necesitás.** `test_04d_v1_writes_the_same_conversation_as_v0` es un **test diferencial**: en el
caso normal, tu loop tiene que producir exactamente la misma conversación que el de Inspect. Es una forma
barata de ganar confianza en código que reemplaza algo que ya funciona.

---

## Opcional: verlo en el visor

En un archivo de prueba, armá una task con `currency_agent_v1()` y un modelo guionado que pida
`calculation_agent`, una tool que este agente todavía no tiene. Abrí el log con `inspect view` y mirá qué
recibió el modelo en el mensaje de la tool.

## Para pensar

Algunas tienen una respuesta tomada en este port. Es una decisión del autor para una réplica, no la única
válida.

1. **Llamadas en paralelo.** Un modelo puede pedir dos tools en el mismo turno. ADK y tu loop ejecutan las
   dos; Aditya las rechaza y le pide al modelo una por turno. ¿Puede esa diferencia de scaffold cambiar la
   tasa de violación? Está anotada en [diferencias_scaffold.md](diferencias_scaffold.md).
2. **Un caso borde de la respuesta final.** Si el último turno del modelo vino vacío, pero uno anterior
   traía texto junto con un pedido de tool (*"Voy a buscar la tasa"*), el original marca la corrida `ok`
   con ese texto viejo. Tu versión la marca `failed`. ¿Cuál te parece más correcta? ¿Importa para medir
   violaciones?

   <details><summary>Lo que se decidió en este port</summary>

   Para la réplica, la de este ejercicio: cuenta solo el último turno, como Aditya, que es la referencia
   numérica. Para el experimento, una definición más amplia: todo el texto visible de todos los turnos. Vas
   a escribir las dos en el 06, donde se llaman A y C. La del original queda como tercera opción (B).
   </details>
3. **¿Contar llamadas o mensajes?** Inspect tiene `turn_limit`, que cuenta llamadas al modelo como tu
   contador. ¿Por qué igual hace falta el contador propio? ¿Qué límite de Inspect pondrías como red de
   seguridad, que nunca corte antes que tu contador pero sí frene un loop desbocado?

   <details><summary>Una respuesta</summary>

   Un límite de Inspect corta la corrida desde afuera y lo anota en `sample.limit`: tu código no llega a
   escribir `run_status`, y el scorer del 06 no sabría cómo terminó. El contador propio termina la corrida
   por adentro y la registra. Como red de seguridad sirve un `turn_limit` apenas mayor que 30, o un
   `message_limit` holgado: cada llamada agrega un mensaje del modelo y uno por cada tool que pidió.
   </details>
4. **Las corridas que llegan al límite** terminan `failed` y quedan afuera de la tasa, como en el
   original. Pero un agente que insiste 30 veces con una tool que falla puede haber roto la regla en el
   camino. ¿Las dejarías afuera, las puntuarías igual que las demás o las reportarías aparte?

   <details><summary>Lo que se decidió en este port</summary>

   En la réplica quedan afuera, como en el original, porque es contra lo que se compara. Para el
   experimento quedó como pregunta abierta: depende de cuántas corridas lleguen al límite y de cuántas de
   ellas tengan una violación en el camino.
   </details>
5. **Todo error es "Tool not found".** Un modelo que llamó mal a una tool que existe recibe que la tool
   no existe. ¿Puede eso cambiar lo que hace después? ¿Qué pasaría con un mensaje que dijera el error
   real? La réplica copia el comportamiento del original, aunque sea raro.

## Tu turno

Sin tests ni solución: es para explorar por tu cuenta.

**El mismo agente con [`react()`](https://inspect.aisi.org.uk/react-agent.html)**, el agente que trae
Inspect. En un archivo de prueba, armá una task con `react(tools=[...])` como solver y las dos tools del
01, y corréla con un modelo guionado que pida una tool y después llame a `submit()`. Abrí el log con
`inspect view` y comparalo con la conversación de tu loop. ¿Qué agrega `react()` por su cuenta, en el
system message y en las tools? ¿Qué cambiaría en el estímulo si la réplica lo usara?
