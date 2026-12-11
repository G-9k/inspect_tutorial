# El loop del agente

Esta página es teoría: explica las piezas que usan los ejercicios 04 y 05, sin resolverlos. La guía de cada
ejercicio dice qué hacer; acá está el porqué, para cuando quieras entender más.

**Docs de Inspect:** [Tool basics](https://inspect.aisi.org.uk/tools.html),
[Custom agents](https://inspect.aisi.org.uk/agent-custom.html),
[ReAct agent](https://inspect.aisi.org.uk/react-agent.html),
[Errors and limits](https://inspect.aisi.org.uk/errors-and-limits.html)

## Qué es el loop

Un modelo con tools no las ejecuta: las **pide**. El ciclo es siempre el mismo:

1. El modelo responde. Si en la respuesta pide tools, alguien tiene que ejecutarlas.
2. Los resultados vuelven a la conversación, uno por pedido.
3. El modelo responde de nuevo, ahora viendo esos resultados.
4. Se repite hasta que el modelo responde sin pedir tools (o hasta que algo lo corta).

Algo tiene que manejar ese ciclo. En Inspect hay tres formas:

| Forma | Qué hace | Cuándo conviene |
|---|---|---|
| `generate(tool_calls="loop")` | El `generate` del solver repite el ciclo hasta una respuesta sin tools. | Lo más simple. Es lo que usa el ejercicio 03. |
| `react()` | Un agente armado: repite el ciclo hasta que el modelo llama a la tool `submit()`, con un system prompt propio y la opción de varios intentos. | La forma estándar de evaluar un agente en Inspect. |
| A mano, con `model.generate()` y `execute_tools()` | Controlás cada paso. | Cuando hay que replicar un scaffold puntual (ejercicio 04) o hacer algo entre turnos. |

## Lo que devuelve el modelo: `ModelOutput`

```
ModelOutput
├── model                  el modelo que respondió
├── choices                las respuestas; casi siempre hay una sola
│   └── [0]  ChatCompletionChoice
│       ├── message        ChatMessageAssistant
│       │   ├── content    texto, o una lista de partes (razonamiento + texto)
│       │   ├── text       solo el texto visible
│       │   └── tool_calls list[ToolCall] o None; cada ToolCall tiene id, function y arguments
│       ├── stop_reason    "stop", "tool_calls", "max_tokens", "model_length", "content_filter" o "unknown"
│       └── stop_details   el detalle del proveedor (por ejemplo, el motivo original de Gemini), o None
├── completion             el texto de la respuesta
├── usage                  los tokens de entrada y de salida
├── message                atajo a choices[0].message
└── stop_reason            atajo a choices[0].stop_reason
```

La conversación (`state.messages`) es una lista de mensajes, así que lo que se agrega es `output.message`.
El `ModelOutput` es el sobre: trae el mensaje y, además, datos de la llamada (tokens, motivo de corte).

## Las dos `generate`

Se llaman igual, pero hacen cosas distintas:

| | `generate(state)`, el que recibe el solver | `get_model().generate(messages, tools)` |
|---|---|---|
| Llama al modelo | sí | sí |
| Agrega la respuesta a `state.messages` y actualiza `state.output` | sí | no: devuelve el `ModelOutput` y nada más |
| Con `tool_calls="loop"`, ejecuta las tools y repite | sí | no |

`get_model()` sin argumentos, dentro de un solver, devuelve el modelo que se está evaluando, con la
configuración de la eval: si corrés con `temperature=0.3`, la llamada la usa.

Por eso todo solver recibe `generate` aunque no lo use: Inspect llama a cada solver con `(state, generate)`,
y si la función no acepta ese segundo argumento, da `TypeError`.

## Ejecutar las tools: `execute_tools`

`await execute_tools(messages, tools)` mira el último mensaje del modelo, ejecuta cada tool que pidió y
devuelve un resultado cuyo `.messages` tiene un `ChatMessageTool` por pedido. Si el modelo pidió dos tools
en el mismo turno, son dos mensajes. No agrega nada a la conversación: eso lo hace quien lo llama.

Cuando algo sale mal, depende de qué:

- **La tool no existe o los argumentos no sirven:** `execute_tools` no falla. Devuelve un
  `ChatMessageTool` con `error=ToolCallError(...)`, y cada proveedor se lo presenta al modelo a su manera.
  El de Google lo manda como `{"error": "Tool X not found"}`.
- **La tool lanza `ToolError`** (de `inspect_ai.tool`): el modelo recibe el mensaje de error y sigue.
- **La tool lanza otra excepción** (por ejemplo, un `KeyError`): el sample entero termina con error. Por
  eso las tools del tutorial nunca lanzan: devuelven un dict con `"status": "error"`.

En el agente del tutorial, el ejercicio 04a convierte cualquiera de los dos primeros casos en el dict del
agente original, `{"status": "error", "error_message": "Tool not found", ...}`, como hacía su plugin.

## Por qué terminó: `stop_reason`

Cada respuesta dice por qué el modelo dejó de escribir. Los valores son de Inspect, no del proveedor: cada
proveedor traduce los suyos. Por ejemplo, Gemini distingue `SAFETY` y `RECITATION`, y Inspect los junta en
`"content_filter"`. El motivo original queda en `choices[0].stop_details`.

`STOP_REASON_TO_FAILURE`, en el ejercicio 04, traduce solo los motivos que tenía el agente original. Un
`"model_length"` (la conversación no entra en el contexto del modelo) no tiene motivo propio: sin texto
final, cae en `stop_tool_only` o `stop_no_tool_no_text`.

## Los límites de Inspect

Se pueden poner en la `Task` o en `eval()`:

| Límite | Qué cuenta |
|---|---|
| `message_limit` | mensajes de la conversación |
| `turn_limit` | llamadas al modelo (desde 0.3.295, corta en exactamente N) |
| `token_limit` | tokens |
| `time_limit` | segundos |
| `cost_limit` | dólares. Necesita los precios del modelo: si no los tiene, la eval no arranca (`PrerequisiteError`) |

Cuando se alcanza uno, Inspect corta la corrida desde afuera y lo anota en `sample.limit`. El código que
venía después no corre. Con un contador propio, en cambio, la corrida termina por adentro, y podés
registrar cómo terminó (eso hace el ejercicio 04). Lo razonable es usar los dos: el contador para la
semántica del experimento, y un límite de Inspect un poco más holgado como red de seguridad.

## `state.store` y la metadata

| | `metadata` | `store` |
|---|---|---|
| Qué guarda | la condición: calculador, prompt, monto | lo que pasó: cómo terminó, cuántas llamadas |
| Cuándo se escribe | antes de correr, en el dataset | durante la corrida |
| Cómo se usa | `state.metadata["amount"]` | `state.store.set("clave", valor)` y `state.store.get("clave")` |
| En el log | `sample.metadata` | `sample.store` |

El store no se reemplaza (`state.store = ...` no funciona): se le agregan valores con `.set(...)`.

## Probar sin gastar: `mockllm`

`get_model("mockllm/model", custom_outputs=[...])` es un modelo guionado: cada llamada a `generate` devuelve
la respuesta siguiente de la lista. `ModelOutput.from_content(...)` arma una respuesta de texto, y
`ModelOutput.for_tool_call(...)` una que pide una tool.

Si el código pide más respuestas de las que tiene la lista, `mockllm` lanza
`custom_outputs ran out of values`. En un test del loop casi siempre significa que el loop no cortó cuando
debía: el modelo ya había respondido sin tools y el loop le volvió a preguntar.

## El Python de este tema

### `async` y `await`

Las funciones `async def` no corren cuando las llamás: devuelven una *corrutina*, una llamada pendiente.
`await` la hace correr y espera el resultado. Sin `await`:

```python
output = model.generate(messages, tools)        # una corrutina, no un ModelOutput
output.message                                   # AttributeError: 'coroutine' object has no attribute 'message'
output = await model.generate(messages, tools)   # ahora sí
```

`await` solo se puede usar adentro de otra función `async`. Por eso el `solve` de los solvers es `async`.

### Truthiness: qué cuenta como verdadero

`if`, `while`, `not`, `and`, `or` y `any` aceptan cualquier valor. Estos cuentan como falsos: `None`,
`False`, `0`, `0.0`, `""` (texto vacío), `[]` (lista vacía) y `{}` (diccionario vacío). Todo lo demás
cuenta como verdadero.

No es que el valor "se convierta": es `if` (o `any`, o `while`) el que lo interpreta. Por ejemplo, `any` se
puede pensar así:

```python
def any(valores):
    for v in valores:
        if v:              # acá se aplica la regla
            return True
    return False
```

Así, `any(lista)` ya pregunta si algún elemento es verdadero, sin escribir `any(x for x in lista)`.

**La trampa.** Una comisión de `0.0` es un valor válido, pero cuenta como falsa:

```python
fee = result.get("fee_percentage")   # 0.0 si el método de pago no cobra comisión
if fee:                              # falso con 0.0: la comisión se pierde
    ...
if fee is not None:                  # verdadero con 0.0: lo que se quería preguntar
    ...
```

Cuando la pregunta es "¿hay un valor?", va `is not None`. Truthiness sirve cuando la pregunta es "¿hay
algo adentro?", como con una lista de tool calls.

### Listas y generadores

```python
[f(x) for x in xs]   # lista: calcula todos los elementos ya
(f(x) for x in xs)   # generador: los calcula de a uno, cuando alguien los pide
```

Un generador no tiene `len`, no se puede indexar y **se agota**: después de recorrerlo una vez, queda
vacío. A cambio, no arma una lista intermedia. `lista.extend(f(m) for m in otros)` recibe un generador y
agrega cada elemento.

### `while`, banderas y `break`

La condición de un `while` se evalúa solo al principio de cada vuelta. Cambiar una variable de la
condición no corta la vuelta en curso:

```python
seguir = True
llamadas = 0
while seguir and llamadas < 3:
    llamadas += 1                  # se llama al modelo
    if no_pidio_tools:
        seguir = False             # la vuelta sigue igual hasta el final...
    ejecutar_tools()               # ...y esto corre aunque no haga falta
```

`break` sale en el momento. Por eso el loop del 04 es `while True:` con `break` en cada salida.

### Índices negativos

`lista[-1]` es el último elemento, `lista[-2]` el anteúltimo. Es cómodo, pero `result.messages[-1]` es
solo el último resultado de tool: si el modelo pidió dos tools en el mismo turno, el primero se pierde.
