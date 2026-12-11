# Solvers y mensajes

Esta página es teoría: explica las piezas que usa el ejercicio 03, y que vuelven en el 04 y el 05, sin
resolverlos.

**Docs de Inspect:** [Solvers](https://inspect.aisi.org.uk/solvers.html),
[Tool use](https://inspect.aisi.org.uk/tools.html)

## El `TaskState`

Mientras una corrida se resuelve, Inspect lleva su estado en un `TaskState`. Los solvers lo reciben, lo
leen, lo modifican y lo devuelven; al final, los scorers lo reciben para puntuar.

| Atributo | Qué es |
|---|---|
| `messages` | la conversación: una lista de mensajes |
| `metadata` | la metadata del sample |
| `input`, `input_text` | el input del sample (`input_text`, como texto) |
| `target` | el target del sample |
| `model` | el nombre del modelo que se está evaluando |
| `tools` | las tools disponibles para el modelo |
| `output` | la última respuesta del modelo (un `ModelOutput`) |
| `store` | un diccionario para guardar lo que pasa durante la corrida (ver [El loop del agente](loop_del_agente.md)) |

El árbol completo está en [taskstate_arbol.html](taskstate_arbol.html).

## Los mensajes

`state.messages` es una lista de mensajes de cuatro clases, una por rol:

| Clase | Rol | Atributos propios | Quién la crea |
|---|---|---|---|
| `ChatMessageSystem` | `"system"` | ninguno | vos, en un solver (ejercicio 03) |
| `ChatMessageUser` | `"user"` | ninguno que uses | Inspect, a partir del `input` del sample |
| `ChatMessageAssistant` | `"assistant"` | `tool_calls`: las tools que pidió el modelo; `model`: qué modelo lo generó | el modelo, al responder (vos, solo en tests) |
| `ChatMessageTool` | `"tool"` | `tool_call_id`: a qué pedido responde; `function`: qué tool se ejecutó; `error`: si falló | Inspect, al ejecutar una tool |

Y todos comparten estos:

| Atributo | Qué es |
|---|---|
| `content` | el contenido. Es el único obligatorio |
| `.text` | el texto del mensaje: solo las partes de texto de `content`, unidas |
| `role` | fijo según la clase. No se pasa |
| `id` | un identificador. Si no lo pasás, lo genera Inspect |
| `source` | de dónde salió: `"input"`, `"generate"`... Lo completa Inspect |
| `metadata` | datos extra, libres |

**Por qué `content` puede ser texto o una lista.** Un mensaje puede tener varias partes: texto, imágenes,
razonamiento. Cuando Gemini razona, su respuesta llega como una lista con un `ContentReasoning` (el
resumen del razonamiento) y un `ContentText` (la respuesta). Si leés `content`, a veces tenés texto y a
veces una lista. `.text` siempre te da el texto visible, sin el razonamiento.

## El solver

Un solver es una fábrica, igual que una tool:

```python
@solver
def mi_solver(parametro) -> Solver:      # la fábrica: la llamás vos, con tu configuración
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        ...                              # lo que hace con cada corrida
        return state
    return solve
```

- **`solve` siempre recibe `(state, generate)`**, aunque no use `generate`, porque así lo llama Inspect.
- **`solve` siempre devuelve el `state`.** Si no, el siguiente paso recibe `None` y la corrida termina
  con un error poco claro (`'NoneType' object has no attribute ...`).
- **`generate`** es el `generate` del solver: llama al modelo con la conversación, agrega la respuesta a
  `state.messages` y actualiza `state.output` (las diferencias con `get_model().generate()` están en
  [El loop del agente](loop_del_agente.md)).

## Componer solvers

Una task tiene un solo solver, pero ese solver puede ser una secuencia:

```python
Task(..., solver=[paso1(), paso2(), paso3()])         # una lista
Task(..., solver=chain(paso1(), paso2(), paso3()))     # lo mismo, empaquetado
```

`chain` arma un solver nuevo a partir de otros. La ventaja frente a una lista es que el resultado es un
solver más, con nombre: se puede pasar, reusar y meter adentro de otro `chain`, como hace el agente del
tutorial.

A `chain` (y a `Task`) se le pasa lo que **devuelve** cada fábrica: `generate()`, con paréntesis. Si le
pasás la fábrica misma, Inspect no la reconoce como solver (`Object does not have registry info`).

## Los solvers que trae Inspect

| Solver | Qué hace |
|---|---|
| `generate()` | llama al modelo una vez y agrega la respuesta |
| `generate(tool_calls="loop")` | llama al modelo; si pide tools, las ejecuta y vuelve a llamar, hasta una respuesta sin tools |
| `system_message("texto {campo}")` | agrega un mensaje de sistema; reemplaza `{campo}` con la metadata del sample |
| `prompt_template("texto {prompt}")` | reescribe el mensaje del usuario con una plantilla |
| `use_tools(t1, t2)` | pone tools en `state.tools` |
| `chain(s1, s2)` | ejecuta solvers en orden |

Para agentes, Inspect trae además `react()`, que tiene su propio loop (ver
[El loop del agente](loop_del_agente.md)).

## El Python de este tema

### `None` como "decidí vos"

```python
def currency_system_prompt(no_thinking_suffix: bool | None = None):
```

Con un default `None`, el parámetro tiene tres valores posibles: `True` y `False` (quien llama decidió) y
`None` (no decidió, y la función elige). Es un patrón común en Python.

### Expresiones condicionales

```python
add_suffix = not is_gemini(modelo) if no_thinking_suffix is None else no_thinking_suffix
```

`x if condicion else y` vale `x` si la condición es verdadera, y si no, `y`. Es una expresión: se puede
asignar o pasar como argumento.

### Insertar al principio

`lista.insert(0, x)` mete `x` en la posición 0 y corre todo lo demás un lugar. `lista.append(x)`, en
cambio, lo agrega al final.
