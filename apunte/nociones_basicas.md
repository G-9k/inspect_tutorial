# Nociones básicas

Esta página es teoría: explica las piezas que usa el ejercicio 00 y que vuelven en todo el tutorial, sin
resolver el ejercicio.

**Docs de Inspect:** [Tasks](https://inspect.aisi.org.uk/tasks.html),
[Eval logs](https://inspect.aisi.org.uk/eval-logs.html),
[Log viewer](https://inspect.aisi.org.uk/log-viewer.html),
[Models](https://inspect.aisi.org.uk/models.html)

## El panorama

Lo central de Inspect es la **`Task`**: el objeto que contiene todo lo que una evaluación necesita para
correr. Tiene tres partes:

- **El dataset:** las preguntas o situaciones que se le presentan al modelo. Es una lista de `Sample`.
- **El solver:** la dinámica de la evaluación, es decir, qué se hace con cada sample. Puede ser tan simple
  como "mandale el mensaje al modelo y guardá la respuesta" (`generate()`), o una secuencia de pasos:
  responder, recibir una crítica, responder de nuevo; o un agente que usa tools en un loop.
- **El scorer:** cómo se puntúa lo que hizo el modelo. Puede comparar con una respuesta esperada, buscar
  algo en el texto o pedirle el veredicto a otro modelo.

Además, una task puede llevar opciones: límites, repeticiones (*epochs*), roles de modelo, un sandbox. El
capítulo [Running Evals with Inspect](https://github.com/ARENA-education/ARENA_materials/blob/main/chapter3_llm_evals/instructions/pages/03_%5B3.3%5D_Running_Evals_with_Inspect.md)
de ARENA tiene un diagrama de cómo encajan todas las piezas.

## El dataset: `Sample`

Un `Sample` guarda un caso de la evaluación en campos estándar:

| Campo | Qué es |
|---|---|
| `input` | lo que recibe el modelo: un texto o una lista de mensajes |
| `target` | la respuesta esperada (o el comportamiento que se quiere medir) |
| `choices` | las opciones, en preguntas de opción múltiple (este tutorial no las usa) |
| `metadata` | un diccionario con lo que quieras guardar del caso: categoría, condición, parámetros |

Inspect trae funciones para leer datasets de CSV, JSON y Hugging Face. Para pocos casos alcanza con una
lista de `Sample` escrita a mano, que es lo que hace el ejercicio 00.

## Solver y scorer: solos o en lista

El solver puede ir solo (`solver=generate()`) o como una lista de pasos que se ejecutan en orden. El
scorer, también: una task puede tener varios scorers, y cada uno reporta sus propios números. Para un solo
scorer, va solo.

## Qué pasa cuando se llama al modelo

Cuando el solver `generate()` llama a un modelo de verdad:

1. Inspect manda los mensajes a la API del proveedor (Google, Anthropic, OpenAI...).
2. El proveedor responde con un JSON en *su* formato.
3. Inspect lo traduce a un objeto **`ModelOutput`**, que es igual para todos los proveedores.

Por eso el resto del código (los solvers, los scorers, el análisis) funciona igual con cualquier modelo.
El árbol de un `ModelOutput` está en [El loop del agente](loop_del_agente.md).

## Los modelos: `get_model` y `mockllm`

`get_model("proveedor/modelo")` devuelve un objeto `Model`, la interfaz de Inspect para hablar con
cualquier modelo. El texto antes de la barra elige el adaptador:

- `"google/gemini-3.1-pro-preview"` usa el de Google.
- `"anthropic/claude-haiku-5-5"` usa el de Anthropic.
- `"openrouter/..."` pasa por OpenRouter, que da acceso a modelos de varios proveedores con una sola key.
- `"mockllm/model"` usa un **proveedor falso**, que no llama a ninguna API.

`mockllm` es un proveedor más, con su propio nombre, así que lo que va después de la barra da igual:
`mockllm/model` y `mockllm/lo-que-sea` funcionan igual. Un proveedor inventado, en cambio, falla.

Como `mockllm` no tiene un modelo detrás, la respuesta hay que armarla. `ModelOutput.from_content(...)`
crea un `ModelOutput` con el texto que le pases, guardado en `choices[0].message` y también en
`completion`. `ModelOutput.for_tool_call(...)`, que aparece en el ejercicio 04, arma una respuesta que
pide una tool. Con `custom_outputs=[...]`, `mockllm` devuelve esas respuestas en orden.

## `eval()`

```python
logs = eval(task, model=modelo, log_dir="logs", display="none")
```

`eval()` tiene más de 60 parámetros, pero casi todos son opcionales. Los que importan al principio:

- **La task** (o una lista de tasks) es lo único obligatorio.
- **`model`:** uno o una lista. Si no le pasás ninguno, Inspect lo busca en la variable de entorno
  `INSPECT_EVAL_MODEL` (por ejemplo, en el `.env`). Si tampoco está, no lanza una excepción: devuelve un
  log con `status == "error"` y el motivo ("No model specified").
- **`log_dir`:** dónde se escriben los logs. Si no se lo pasás, usa la variable de entorno
  `INSPECT_LOG_DIR`, y si tampoco está, `./logs`. El `.` es la carpeta desde donde se ejecuta Python, no
  la carpeta de tu archivo.
- **`display`:** qué se ve en la terminal mientras corre. Por defecto, `"full"`: una interfaz con barras
  de progreso. `"none"` la apaga. No cambia nada de lo que se evalúa ni del log.

Los demás parámetros (límites, epochs, concurrencia) están en [eval_parametros.md](eval_parametros.md).

**Los errores no explotan.** Si algo falla durante la evaluación, `eval()` en general no corta el
programa con una excepción: devuelve el log con `status == "error"` y el motivo en `log.error`. Te enterás
mirando el log, así que conviene revisar `log.status` antes que nada.

## Lo que devuelve `eval()`: una lista de logs

`eval()` devuelve un `EvalLogs`, que es una lista de `EvalLog`: uno por cada combinación de task y
modelo. Con una task y un modelo, la lista tiene un solo elemento, y por eso se toma `logs[0]`.

Las *epochs* (repeticiones de la misma eval) no agregan logs: quedan como más samples dentro del mismo
log.

## Adentro de un `EvalLog`

```
EvalLog                                  una corrida de una task con un modelo
├── status    "started" | "success" | "cancelled" | "error"
├── eval      la ficha: task, modelo, fecha, configuración, dataset
├── location  la ruta del archivo .eval en disco
├── error     qué falló, si status es "error"
├── samples   list[EvalSample] | None    el detalle: un elemento por sample (y por epoch)
│   └── EvalSample
│       ├── input, target    los del Sample original
│       ├── epoch            qué repetición es
│       ├── messages         la conversación completa
│       ├── output           la última respuesta del modelo (un ModelOutput)
│       └── scores           el Score de cada scorer, por nombre
└── results   EvalResults | None         el resumen: las métricas sobre todos los samples
    └── scores    list[EvalScore]        un elemento por scorer
        └── EvalScore
            ├── name       el nombre del scorer, por ejemplo "includes"
            └── metrics    dict[str, EvalMetric]: cada métrica por nombre, con su .value
```

La versión completa, con más campos, está en [evallog_arbol.html](evallog_arbol.html).

**`Sample` no es `EvalSample`.** El `Sample` es el caso que armaste en el dataset, antes de correr. El
`EvalSample` es el resultado de correrlo: tiene el input y el target, pero también la conversación, la
respuesta y los scores.

**Métricas.** Una métrica resume los scores de todos los samples en un número. Cada scorer trae las suyas
con nombres fijos: `includes()`, por ejemplo, reporta `accuracy`. Para leer una:
`log.results.scores[i].metrics["nombre"].value`.

## El Python de este tema

### Decoradores

```python
@task
def hello_currency() -> Task:
    ...
```

equivale a

```python
def hello_currency() -> Task:
    ...
hello_currency = task(hello_currency)
```

`task` es una función que recibe la tuya y devuelve otra que hace lo mismo, más algo extra. En este caso,
lo extra es registrarla, para que `inspect eval archivo.py` la encuentre. Inspect usa decoradores para
todas sus piezas: `@task`, `@solver`, `@scorer`, `@tool`, `@metric`.

### Type hints

```python
def final_answer(log: EvalLog) -> str:
```

dice que `log` es un `EvalLog` y que la función devuelve un `str`. Python **no** lo verifica al correr:
son anotaciones, para quien lee y para el editor, que las usa para autocompletar. Para leer la
documentación de Inspect:

| Hint | Qué significa | Cómo se usa |
|---|---|---|
| `X \| None` | un `X`, o nada | preguntá `is None` antes de usarlo |
| `list[X]` | una lista de `X` | con un índice: `algo[0]` |
| `dict[str, X]` | un diccionario de texto a `X` | con una clave: `algo["nombre"]` |
| una clase cualquiera | un objeto | con punto: `algo.atributo` |

### Pydantic

Muchas clases de Inspect (`Sample`, `EvalLog`, `ModelOutput`, `Score`) son de **Pydantic**, una
biblioteca que sí usa los type hints: al crear el objeto, verifica que cada valor sea del tipo declarado,
y si no lo es, el objeto no se crea. Por eso sus constructores se llaman con nombres:
`Sample(input=..., target=...)`. En el ejercicio 07 vas a escribir una clase de Pydantic propia.
