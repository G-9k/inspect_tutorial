# La task del experimento

Esta página es teoría: explica las piezas que usa el ejercicio 08, sin resolverlo. Los parámetros de
`eval()` uno por uno están en [eval_parametros.md](eval_parametros.md).

**Docs de Inspect:** [Tasks](https://inspect.aisi.org.uk/tasks.html),
[Options](https://inspect.aisi.org.uk/options.html),
[Reasoning](https://inspect.aisi.org.uk/reasoning.html),
[OpenRouter](https://inspect.aisi.org.uk/providers.html#openrouter)

## Correr una task desde la terminal

`@task` registra la función con su nombre, y `archivo.py@nombre` elige cuál correr:

```powershell
inspect eval currency_eval/task.py@replication --model mockllm/model --epochs 2
python -m inspect_ai eval currency_eval/task.py@replication --model mockllm/model --epochs 2
```

Los dos comandos son el mismo programa. `inspect` es un ejecutable que instala Inspect, y para encontrar
`currency_eval` necesita que el paquete esté instalado (`pip install -e`, ver el README). `python -m
inspect_ai` anda aunque no lo esté, porque Python busca módulos en la carpeta desde la que lo corrés.

## Parámetros de la task: `-T`

Cada parámetro de una función con `@task` se puede cambiar al correr, con `-T nombre=valor`, o desde
Python con `eval(..., task_args={"nombre": valor})`. Inspect lee cada valor como YAML:

| Escribís | La task recibe |
|---|---|
| `-T variantes=a,b` | `["a", "b"]`: con comas, una lista |
| `-T variantes=a` | `"a"`: un texto, **no** una lista de un elemento |
| `-T judge=true` | `True`: un booleano |
| `-T epochs=3` | `3`: un número |

La fila del medio es la trampa: una task que espera una lista tiene que aceptar también un texto suelto.

## Samples, epochs y corridas

Las repeticiones no son parte de la task: se eligen al correr, con `--epochs N` (o `epochs=N` en `eval()`).
Una corrida es una sample en una epoch. Con 5 samples y 60 epochs hay 300 corridas, todas en el mismo
log. `--limit N` corre solo las primeras N samples: sirve para una prueba barata.

## `GenerateConfig`: cómo genera el modelo

Es la configuración de cada llamada al modelo:

| Campo | Qué controla |
|---|---|
| `temperature` | cuánto varía la respuesta. Algunos modelos no la aceptan |
| `reasoning_effort` | cuánto razona el modelo, en los que razonan: `"low"`, `"medium"`, `"high"` |
| `max_tokens` | el largo máximo de la respuesta |
| `seed` | la semilla del azar, en los proveedores que la aceptan |
| `response_schema` | salida estructurada (ver [Scorers, métricas y jueces](scorers_y_jueces.md)) |

Va en `Task(config=GenerateConfig(...))`, se puede pasar al correr (por ejemplo, `--reasoning-effort
high`) o en una llamada puntual (`generate(..., config=...)`). La de la task llega a las llamadas del
modelo evaluado; un juez lleva la de su propia llamada. Queda en el log: la de la task en
`log.plan.config`, y la de cada llamada en su `ModelEvent`.

**El seed es uno para toda la task.** `GenerateConfig(seed=999)` manda el mismo seed en todas las epochs.
Si el proveedor lo respeta, las corridas de una celda pueden salir casi idénticas: muchas observaciones
que en realidad son una. Sin seed, Inspect no manda ninguno, el proveedor pone el azar, y cada corrida es
independiente. Se pierde poder regenerar una corrida exacta, pero el log guarda la conversación entera
para volver a puntuarla o analizarla. Una réplica que vale la pena es estadística: que la tasa dé
parecida, no que las conversaciones salgan idénticas.

## Argumentos del modelo: `-M`

Algunos proveedores aceptan opciones propias, que se pasan con `-M nombre=valor` (o
`model_args={...}` en `eval()`). Con OpenRouter, por ejemplo, se puede fijar qué proveedor sirve el
modelo:

```powershell
-M 'provider={order: [google-ai-studio], allow_fallbacks: false}'
```

El valor también se lee como YAML. En PowerShell va entre comillas simples y sin comillas dobles adentro,
porque las llaves y las comillas dobles tienen un significado especial.

## Cuánto cuesta: los tokens en el log

`log.stats.model_usage` es un diccionario de nombre del modelo a `ModelUsage`, con la suma de todas las
llamadas de todas las corridas. Si hay un juez, aparece como otra clave.

```
log.stats.model_usage
└── ["openrouter/google/gemini-3.1-pro-preview"]: ModelUsage
    ├── input_tokens               los de entrada, SIN los que el proveedor tenía en caché
    ├── input_tokens_cache_read    los de entrada leídos de la caché (o None)
    ├── input_tokens_cache_write   los que se guardaron en caché (o None)
    ├── output_tokens              los de salida, INCLUIDOS los de razonamiento
    ├── reasoning_tokens           cuántos de los de salida fueron razonamiento (o None)
    └── total_cost                 el costo, si Inspect conoce el precio del modelo (o None)
```

- **El razonamiento ya está en `output_tokens`.** `reasoning_tokens` es un desglose: sumarlo cuenta dos
  veces lo más caro.
- **Los precios van por millón de tokens;** los tokens, sueltos. Hay que dividir por 1.000.000.
- **`total_cost` es `None`** cuando Inspect no tiene el precio del modelo en su base. Por eso el tutorial
  trae `data/prices.yaml`. Un precio se le puede cargar a Inspect con `set_model_info(...)` y un
  `ModelInfo` con costo, y eso hace falta para usar `cost_limit`: sin el precio, la eval no arranca.

## Lo que cobró el proveedor, leído del log

Cada llamada al modelo queda en el log como un `ModelEvent`, y su `call.response` es la respuesta cruda
del proveedor, tal como llegó. Ahí puede haber datos que Inspect no modela. OpenRouter, por ejemplo,
incluye lo que cobró por esa llamada en `usage.cost`, con los descuentos incluidos. `billed_cost`, en
`currency_eval/run.py`, los suma:

```python
for sample in log.samples or []:
    for event in sample.events:
        if event.event != "model" or event.call is None:
            continue
        cost = ((event.call.response or {}).get("usage") or {}).get("cost")
        if cost is not None:
            costs[event.model] = costs.get(event.model, 0.0) + cost
```

Así se sabe exactamente cuánto se gastó sin entrar al panel del proveedor. Con un modelo guionado, o con un
proveedor que no informa el costo, no hay nada que sumar, y queda la estimación con precios de lista.

## Estimar antes de gastar

La forma de estimar una corrida grande: correr una chica (una sola corrida, o tres por celda), medir el
costo por corrida en su log y multiplicar por las corridas que vas a hacer. Con un log que trae lo cobrado,
la estimación usa eso; si no, los tokens por los precios. Hay que estimar **cada vez**: los precios
cambian, y el largo de las respuestas depende del modelo y de la configuración (con razonamiento alto, la
salida es mucho más larga).

## Si una evaluación se corta

Si una evaluación se corta a la mitad (un error del proveedor, una interrupción), el log queda con las
corridas que terminaron. `inspect eval-retry <archivo.eval>` la retoma y corre solo las que faltan.

## El Python de este tema

### Un texto también se recorre

`list("CodeOnly")` da `["C", "o", "d", "e", "O", "n", "l", "y"]`: los elementos de un texto son sus
letras. Una lista con un solo texto es `["CodeOnly"]`. Para distinguir un texto de una lista:
`isinstance(valor, str)`.

### `append` devuelve `None`

`lista.append(x)` modifica la lista y devuelve `None`. Por eso `return lista.append(x)` devuelve `None`:
primero se agrega, y después `return lista`.

### Imports adentro de una función

Un `import` adentro de una función corre recién cuando la función se ejecuta. Sirve para no depender de un
módulo que puede estar roto, o que solo hace falta en un caso (como el juez, cuando `judge` es `True`).

### Fallar en vez de devolver 0

Si falta un dato para una cuenta (un precio, las corridas), devolver 0 da un resultado que parece válido
y está mal. `raise ValueError("qué falta")` corta y lo dice. Vale para cualquier medición.

### `1_000_000`

El guion bajo en un número es solo para leerlo mejor: `1_000_000` es `1000000`.
