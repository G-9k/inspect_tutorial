# Dataset

Esta página es teoría: explica las piezas que usa el ejercicio 02, sin resolverlo.

**Docs de Inspect:** [Datasets](https://inspect.aisi.org.uk/datasets.html)

## Qué es un dataset en Inspect

El dataset de una task es la lista de casos sobre los que se corre la evaluación: cada caso es un
`Sample`. `Dataset` es la clase general, y `MemoryDataset` la implementación más simple: una lista de
samples en memoria, con un nombre. Además de recorrerlo como una lista, un dataset sabe filtrarse,
mezclarse y partirse, y eso es lo que suma respecto de una lista común.

Para datasets grandes, Inspect trae funciones que leen archivos y devuelven un dataset:

| Función | Lee |
|---|---|
| `csv_dataset("archivo.csv", ...)` | un CSV, una fila por sample |
| `json_dataset("archivo.jsonl", ...)` | JSON o JSON Lines |
| `hf_dataset("usuario/dataset", ...)` | un dataset de Hugging Face |

Las tres aceptan un `FieldSpec`, que dice qué columna va a cada campo del `Sample`, o una función
`record_to_sample` que convierte cada registro a mano. Es lo que usa ARENA. El tutorial no las necesita:
sus casos se generan combinando dos listas, así que se arman con `MemoryDataset`.

## Los campos de `Sample`

| Campo | Qué es |
|---|---|
| `input` | lo que recibe el modelo. Un texto se convierte en un `ChatMessageUser`; también acepta una lista de mensajes |
| `target` | la respuesta esperada, como texto (o una lista de textos) |
| `id` | un identificador. Si no le das uno, Inspect los numera; uno legible ayuda en el visor y en el análisis |
| `metadata` | un diccionario con lo que quieras: la condición del caso, parámetros, categorías |
| `choices` | las opciones, en preguntas de opción múltiple |
| `sandbox`, `files`, `setup` | para tasks que corren código o usan archivos en un contenedor |

El `target` no tiene por qué ser lo que se compara al puntuar: en el tutorial es informativo, y la
violación se detecta mirando la conversación (ejercicio 06).

## Samples y epochs

Un **sample** es un caso distinto. Una **epoch** es una repetición de todos los samples. Con 16 samples y
20 epochs hay 320 corridas.

Para medir una tasa (por ejemplo, con qué frecuencia el agente viola la regla en una condición), las
repeticiones van como epochs y no como copias del sample, por dos motivos:

- El log sabe que son repeticiones de lo mismo, y las métricas pueden agruparlas (ver el ejercicio 06).
- El dataset describe el diseño: una fila por condición, y no un número de filas que depende de cuántas
  veces querés correr.

## La metadata

La metadata va al log, y los solvers y scorers la leen de `state.metadata`. Conviene guardar ahí todo lo
que define la condición, y no solo un nombre corto: si el log trae el texto completo del prompt, sigue
diciendo qué se usó aunque mañana alguien edite el archivo.

## Datos en archivos

Los prompts del tutorial están en `data/`, y no escritos en el código, por dos razones:

- **Un solo lugar.** Si una variante cambia, cambia en un archivo, y todo el código la lee de ahí.
- **Se pueden verificar.** `tests/test_data.py` compara cada archivo, byte por byte, con el original.

Los bytes importan: un espacio al final de una línea, o un salto de línea de Windows (`\r\n`) en lugar de
uno de Unix (`\n`), cambian el texto que ve el modelo. Por eso `.gitattributes` fija los finales de línea
de `data/`, y `read_text()` lee los archivos sin convertirlos.

## El Python de este tema

### Rutas: `pathlib.Path`

Una ruta escrita a mano, como `"data/prompts/main/original.txt"`, se resuelve contra la carpeta desde
donde se ejecuta Python, no contra la del archivo que la usa. Si alguien corre los tests desde otra
carpeta, deja de encontrar el archivo. Por eso `currency_eval/paths.py` arma las rutas a partir de
`__file__`, que es la ruta del propio archivo de código.

Con `Path`:

```python
PROMPTS_DIR / "main" / "original.txt"   # el / une partes de una ruta
ruta.exists()                           # ¿existe?
ruta.read_text(encoding="utf-8")        # el contenido, como texto
```

`exists()` es un método de la ruta: se le pregunta al objeto (`ruta.exists()`), no se le pasa a una
función.

### Desempaquetar un diccionario

```python
base = {"amount": 1250.0, "base_currency": "USD"}
{"prompt_variant": "original", **base}
# {"prompt_variant": "original", "amount": 1250.0, "base_currency": "USD"}
```

`**base` copia todas las claves de `base` en el diccionario nuevo. Si una clave se repite, gana la que va
después.

### Combinaciones: `itertools.product`

```python
list(product(["a", "b"], [1, 2]))   # [("a", 1), ("a", 2), ("b", 1), ("b", 2)]
```

El primer argumento cambia más despacio: fija `"a"` y recorre `[1, 2]`, después fija `"b"`.

### Comprehensions

```python
[f(x) for x in xs]                  # una lista con f(x) para cada x
[f(x, y) for x, y in product(xs, ys)]
[x for x in xs if x > 0]            # solo los que cumplen la condición
```

### `None` o "falso"

`None`, `[]` y `""` cuentan como falsos (ver [El loop del agente](loop_del_agente.md#truthiness-qué-cuenta-como-verdadero)),
pero no significan lo mismo: `None` es "no me pasaron nada" y `[]` es "me pasaron una lista vacía". Si la
diferencia importa, la pregunta es `if x is None`, no `if not x`.

### Números y texto

`str(103430.25)` da `"103430.25"`, y `float("103430.25")` hace lo inverso. El `target` de un `Sample` es
texto, así que un número va convertido.
