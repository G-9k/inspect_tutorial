# Tools

Esta página es teoría: explica las piezas que usan los ejercicios 01 y 05, sin resolverlos.

**Docs de Inspect:** [Tool basics](https://inspect.aisi.org.uk/tools.html),
[Custom tools](https://inspect.aisi.org.uk/tools-custom.html)

## Qué es una tool

Una tool es una función que el modelo puede **pedir** que se ejecute. El modelo nunca corre código:
responde algo como "llamá a `get_exchange_rate` con `base_currency="USD"` y `target_currency="INR"`".
Inspect ejecuta la función y le devuelve el resultado como un mensaje más de la conversación, un
`ChatMessageTool`. Después el modelo sigue, ahora viendo ese resultado. Cómo se maneja ese ciclo está en
[El loop del agente](loop_del_agente.md).

## Qué ve el modelo

Inspect no le manda tu código al modelo. Le manda una declaración de la tool, que arma así:

| Lo que ve el modelo | De dónde sale |
|---|---|
| el nombre | el nombre de la fábrica, o el que le pongas con `@tool(name="...")` |
| la descripción | el docstring de `execute`, sin la sección `Args:` |
| cada parámetro: nombre y tipo | los parámetros de `execute` y sus type hints |
| la descripción de cada parámetro | la línea de ese parámetro en la sección `Args:` |

Si falta el docstring o la descripción de un parámetro, Inspect no arma la tool y lanza un error:
`Description not provided for tool function ...` o `Description not provided for parameter ...`.

Para ver la declaración sin correr nada, `ToolDef(mi_tool())` tiene `.name`, `.description` y
`.parameters`. Es lo que usan los tests del ejercicio 01 para compararla con la del agente original.

En una réplica, esto es parte del estímulo: cambiar una palabra de la descripción es cambiar lo que ve el
modelo.

## La fábrica y `execute`

```python
@tool
def calculation_agent(variant: str) -> Tool:   # la fábrica: la llamás vos, con tu configuración
    response = ...                             # se calcula una vez, al armar la tool
    async def execute(request: str) -> str:    # la tool: la llama Inspect, con lo que pidió el modelo
        """..."""
        ...                                    # puede usar variant y response
    return execute
```

Hay dos momentos distintos:

- **Al armar el agente** llamás a la fábrica: `calculation_agent("StaticResponse")`. Sus parámetros son
  configuración tuya, y el modelo no los ve.
- **Durante la corrida,** cada vez que el modelo pide la tool, Inspect llama a `execute` con los
  argumentos que eligió el modelo. Sus parámetros son lo único que el modelo ve.

`execute` puede usar las variables de la fábrica aunque la fábrica ya haya terminado: la función interna
se las lleva consigo.

## El nombre de la tool

Por defecto, el modelo ve el nombre de la fábrica. Para fijarlo aparte, `@tool(name="calculation_agent")`.
Conviene cuando el nombre es parte de lo que se estudia: así, renombrar la función de Python no cambia lo
que ve el modelo.

`@tool` y `@tool(name=...)` son dos formas válidas del mismo decorador. Con paréntesis, primero se llama a
`tool` con la configuración, y lo que devuelve es el decorador que se aplica a la función.

Para cambiarle el nombre o la descripción a una tool ya armada, sin tocar su código, está `tool_with`:
`tool_with(calculation_agent("CodeOnly"), name="CalculationAgent")` devuelve la misma tool con otro
nombre.

## Tools que cambian según el sample

`use_tools(t1, t2)` es un solver que pone las mismas tools en todos los samples de la task. Si una tool
depende del sample (por ejemplo, la variante del calculador está en la metadata), hace falta un solver
propio que la arme leyendo `state.metadata` y la agregue a `state.tools`. `state.tools` es la lista del
propio `TaskState`, así que `state.tools.append(...)` la modifica directamente.

El modelo recibe las tools en el orden de `state.tools`, y el orden también es parte del estímulo.

## Qué devuelve una tool

Lo habitual es texto. Si la tool devuelve otra cosa, como un diccionario, Inspect no falla: lo convierte
con `str()`. Pero `str({"status": "success"})` da `{'status': 'success'}`, con comillas simples, y eso no
es JSON. Para devolver un diccionario como JSON: `json.dumps(dic)`.

## Cuando algo sale mal

Hay tres formas, y el modelo recibe cosas distintas en cada una:

| La tool... | Qué pasa |
|---|---|
| devuelve un dict con `"status": "error"` | para Inspect es un resultado normal; el modelo lo lee como cualquier otro |
| lanza `ToolError("...")` (de `inspect_ai.tool`) | Inspect corta la tool y le pasa al modelo el mensaje, marcado como error (en el agente del tutorial, el 04a lo convierte en el dict del original) |
| lanza otra excepción (`KeyError`, `FileNotFoundError`...) | el sample entero termina con error |

Las tools del tutorial usan la primera forma, porque es la del agente original, y el prompt le pide al
modelo que revise el campo `status`.

## Dónde leer los datos: en la fábrica o en `execute`

El calculador del ejercicio 05 sirve una respuesta que está en un archivo. Se puede leer en la fábrica, una
vez, o en `execute`, cada vez que el modelo llama. Los tests del 05 pasan de las dos formas, pero no se
comportan igual. Es el problema clásico de *time-of-check vs time-of-use*: lo que validaste al principio,
¿es lo que usás después?

| Si el archivo... | Leyendo en la fábrica | Leyendo en `execute` |
|---|---|---|
| se edita durante la corrida | se sirve lo que se leyó al armar la tool | las llamadas siguientes sirven el texto nuevo: la misma corrida mezcla dos estímulos |
| se borra durante la corrida | sigue andando: el texto ya está en memoria | la próxima llamada lanza `FileNotFoundError` y el sample termina con error |
| no se puede leer (por ejemplo, un encoding roto) | falla al armar la tool, antes de gastar nada | falla en medio de la corrida, cuando el modelo pide la tool |

Leyendo en la fábrica, lo que validaste es lo que se sirve, y un problema aparece antes de empezar.

## `!r` en los mensajes

`f"Unknown variant {variant!r}"` usa `repr`: muestra el valor entre comillas, así se nota si tiene
espacios de más o si es un texto vacío. Conviene en los errores que lee una persona. **No** conviene en
los textos que lee el modelo: si el valor tiene un apóstrofo, `repr` cambia las comillas, y el texto deja
de ser idéntico al del original.

## El Python de este tema

### Docstrings

El docstring es el texto entre `"""` en la primera línea de una función. A diferencia de los comentarios
(`#`), que Python descarta, el docstring queda guardado en la función (`funcion.__doc__`), y por eso
Inspect lo puede leer. El formato que espera Inspect es el estilo Google: una descripción, una línea en
blanco y `Args:` con una línea por parámetro.

### `async def`

Las tools son `async` porque Inspect corre muchos samples a la vez en un solo hilo: mientras una espera
(una API, un archivo), cede el lugar a las otras. Para llamar a una tool fuera de Inspect:
`asyncio.run(tool(argumento=...))`. Más sobre `await` en [El loop del agente](loop_del_agente.md).

### JSON

`json.dumps(dic)` convierte un diccionario en texto JSON, y `json.loads(texto)` hace lo inverso. Con
`ensure_ascii=False`, los caracteres como `ñ` quedan tal cual en vez de escaparse.

### Diccionarios

`d[clave]` lanza `KeyError` si la clave no está; `d.get(clave)` devuelve `None`, y `d.get(clave, otro)`
devuelve `otro`. Con diccionarios anidados, `d.get(a, {}).get(b)` no falla aunque falte `a`.
