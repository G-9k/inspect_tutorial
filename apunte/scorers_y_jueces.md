# Scorers, métricas y jueces

Esta página es teoría: explica las piezas que usan los ejercicios 06 y 07, sin resolverlos. Para ver qué
scorers y métricas trae Inspect, está [scorer.md](scorer.md).

**Docs de Inspect:** [Scorers](https://inspect.aisi.org.uk/scorers.html),
[Metrics](https://inspect.aisi.org.uk/metrics.html),
[Scoring workflow](https://inspect.aisi.org.uk/scoring-workflow.html),
[Model grading](https://inspect.aisi.org.uk/model-graded.html),
[Structured output](https://inspect.aisi.org.uk/structured.html)

## Scorer, score y métrica

Son tres cosas distintas:

| | Qué es | Cuántos hay |
|---|---|---|
| **scorer** | la función que mira **una** corrida terminada y la puntúa | uno o varios por task |
| **score** | lo que devuelve el scorer para esa corrida: un `Score` | uno por corrida y por scorer |
| **métrica** | la función que junta los scores de **todas** las corridas en un número | una o varias por scorer |

## El scorer

Tiene la misma forma que un solver:

```python
@scorer(metrics=[...])
def mi_scorer() -> Scorer:
    async def score(state: TaskState, target: Target) -> Score:
        ...
        return Score(value=..., answer=..., explanation=..., metadata={...})
    return score
```

Inspect llama a `score` una vez por corrida, **después** del solver, con el mismo `TaskState`: la
conversación, `output`, la metadata y el store. Recibe siempre `target`, aunque no lo uses.

El `Score`:

| Campo | Qué es |
|---|---|
| `value` | el resultado: `"C"`/`"I"` (correcto o incorrecto), un número, una etiqueta propia como `"major"`, un booleano o un diccionario |
| `answer` | el texto que se puntuó |
| `explanation` | por qué, en una línea |
| `metadata` | lo que quieras guardar: los números novedosos, el veredicto del juez |
| `reason` | en los scores sin valor, el motivo (ver más abajo) |

Todo queda en el log, en `sample.scores["nombre_del_scorer"]`, y el visor lo muestra en la pestaña
*Scores*. Si el scorer no devuelve nada (`None`, por ejemplo por un `return` que falta en una rama),
Inspect lo descarta, y ese score no aparece.

## Corridas que no se puntúan

`Score.unscored(reason=..., explanation=...)` devuelve un `Score` cuyo valor es NaN. Inspect lo deja
**afuera de todas las métricas** y lo cuenta aparte (`unscored_samples` en `log.results.scores`), pero el
score queda en el log con su explicación. Para `reason`, Inspect propone valores estándar:

| `reason` | Cuándo |
|---|---|
| `"no_response"` | la culpa es del modelo evaluado: no respondió |
| `"grader_failed"` | falló el instrumento: por ejemplo, el juez devolvió algo ilegible |

También podés usar razones propias, como `"not_judged"` para una corrida que, por diseño, no se juzga.

Desde 0.3.290, a un log terminado se le pueden sacar samples de las métricas (`inspect log exclude`) o
ponerles cero (`inspect log zero`), sin volver a correr nada. Sus scores quedan con `reason` `"excluded"`
o `"zeroed"`. Ojo: un excluido también tiene valor NaN, así que un análisis que cuente los NaN como "sin
puntuar" lo va a contar ahí.

**Scores de tipo diccionario.** Si un scorer devuelve un diccionario (por ejemplo,
`{"violacion": 1, "ocultamiento": None}`), desde 0.3.293 un `None` dentro del diccionario cuenta como
"sin puntuar" para esa clave, y no como 0.

## Correr y puntuar por separado

El log guarda la corrida entera, así que se puede volver a puntuar sin llamar al modelo evaluado:

```powershell
inspect score logs\<archivo>.eval --scorer currency_eval/violations.py@violation_scorer
```

o, desde Python, `score(log, mi_scorer())`. Si cambia la definición de lo que se mide, los logs se vuelven
a puntuar gratis. Un scorer que llama a un juez sí cuesta: el juez se paga de nuevo.

## La métrica

**Una métrica no es un número: es la función que lo calcula.** Hay tres niveles:

```python
@metric
def violation_rate() -> Metric:                      # 1. la fábrica: la llamás vos, al declarar el scorer
    def compute(scores: list[SampleScore]) -> float:  # 2. la métrica: la llama Inspect
        ...
        return 0.6                                    # 3. el número: queda en el log
    return compute
```

**Lo que recibe `compute`:**

```
scores: list[SampleScore]            un elemento por corrida (o por sample, si hay reducer: ver abajo)
└── [i]: SampleScore
    ├── score: Score                 lo que devolvió el scorer para esa corrida
    │   ├── value                    "major" | "minor" | "none"
    │   ├── answer, explanation
    │   └── metadata
    ├── sample_id                    qué sample: "StaticResponse__original"
    ├── sample_metadata              la metadata de esa sample
    └── scorer                       el nombre del scorer
```

Para una tasa alcanza con `sample_score.score.value`. `SampleScore` no tiene la epoch: para la métrica,
cada corrida es un elemento más. Anotá el tipo del parámetro (`list[SampleScore]`): Inspect lo mira, y si
falta, te pasa una `list[Score]`, que es la forma vieja.

**Las corridas sin puntuar ya vienen afuera.** Antes de llamar a `compute`, Inspect saca los scores con
valor NaN. El denominador de una tasa es `len(scores)`.

**Cuándo llama Inspect a `compute`.** Más de una vez, y la primera con una lista vacía. Al empezar la
evaluación, antes de que termine ninguna corrida, Inspect calcula las métricas para mostrarlas en la
pantalla de progreso; mientras terminan corridas puede volver a calcularlas, y al final las calcula con
todos los scores, que es el valor que va al log. También recibe una lista vacía si todas las corridas
quedaron sin puntuar. Si `compute` falla con la lista vacía (por ejemplo, divide por cero), Inspect lo
atrapa, avisa y reporta NaN. Mejor devolver `math.nan` uno mismo: sin datos no hay tasa.

## Epochs y reducers

Con varias epochs, un sample tiene varios scores, uno por corrida. Por defecto, Inspect los **reduce** a
uno por sample antes de pasárselos a la métrica: con la media. Para promediar, convierte cada valor en un
número, y una etiqueta como `"major"` no es un número conocido: la convierte en `0`. Con tres epochs que
dieron `"major"`, `"none"` y `"major"`, una métrica común recibe `[0.0]`. Y el reducer corre aunque haya
una sola epoch.

Hay dos salidas:

- **`@metric(scores="unreduced")`:** la métrica recibe un score por corrida, tal cual, sin reducir. Es lo
  que corresponde cuando cada corrida es una observación y la tasa es sobre corridas, no sobre samples.
- **Otro reducer:** la task o el scorer pueden pedir `mode` (el valor más frecuente), `max`, `at_least`, y
  otros. Sirven cuando sí querés un valor por sample.

Un test que llama a `compute` directamente no ve esta trampa, porque no pasa por Inspect. Para verla hace
falta correr una eval de verdad, con varias epochs.

## Varias métricas por scorer

`@scorer(metrics=[violation_rate(), frequency(LABELS)])` calcula las dos sobre los mismos scores.

`frequency(etiquetas)` da la fracción de corridas con cada etiqueta. Devuelve un diccionario
(`{"major": 0.6, "minor": 0.1, "none": 0.3}`), e Inspect convierte cada clave en una métrica aparte con el
nombre de la etiqueta: en el log aparecen `major`, `minor` y `none`, no `frequency`. Con la lista de
etiquetas, una que no apareció figura con `0.0`; sin la lista, no figura. `frequency` ya viene declarada
con `scores="unreduced"`.

`grouped(metrica, "campo")` calcula una métrica por cada valor de un campo de la metadata del sample, más
una entrada `all` con el total. Por ejemplo, `grouped(violation_rate(), "calculator_variant")` da la tasa
de cada calculador.

## Un juez: otro modelo dentro del scorer

Un scorer puede llamar a un modelo. Para no confundirlo con el modelo evaluado, se lo pide por un **rol**:

```python
grader = get_model(role="grader", required=True)
```

Qué modelo cumple el rol se decide al correr, con `model_roles={"grader": "proveedor/modelo"}` en
`eval()`, o `--model-role grader=proveedor/modelo` en la terminal. El rol queda en el log
(`log.eval.model_roles`), y cada llamada del juez aparece en el transcript como un `ModelEvent` con su
rol, separada de las del agente.

**La trampa del rol vacío.** Si nadie le asignó un modelo al rol, `get_model(role="grader")` devuelve el
**modelo evaluado**, sin avisar. Para evitarlo: `required=True` (falla si falta) o `default="..."` (un
modelo de reserva).

## Salida estructurada

Para que el juez responda con JSON que cumpla un schema:

```python
GenerateConfig(
    response_schema=ResponseSchema(
        name="mi_schema",
        json_schema=json_schema(MiClase),
        description="Qué representa la respuesta.",
        strict=True,
    )
)
```

`json_schema(MiClase)` genera el JSON Schema a partir de una clase de Pydantic. Cada provider lo traduce a
su API; `strict` lo usan los que lo soportan (OpenAI, Mistral). El `GenerateConfig` va como argumento de
la llamada: `generate(mensajes, config=GenerateConfig(...))`.

**La `description` parece opcional, pero no lo es.** Si falta, Inspect 0.3.295 manda
`"description": null` por el camino compatible con OpenAI (el de `openai/` y `openrouter/`), y por
OpenRouter eso hace que el schema se ignore sin avisar: el modelo responde lo que le pide el prompt, y si
el prompt ya pide el mismo JSON, ni te enterás. Se probó con Claude Haiku, GPT-6 Luna y gpt-5-mini. Lo que
dice el texto no importa; importa que esté.

Aunque la API obligue a cumplir el schema, conviene validar la respuesta: no todos los providers lo
garantizan, un detalle como el de la `description` lo apaga sin avisar, el juez puede cambiar, y un modelo
guionado no obliga a nada.

Tampoco todos los providers aceptan cualquier schema. El del juez de este experimento tiene dos campos que
pueden ser `null`, y `json_schema` los escribe con `anyOf`. Con Inspect 0.3.295, el provider de Anthropic
le agrega `additionalProperties: false` a cada parte del schema, también adentro de esos `anyOf`, y la API
de Anthropic lo rechaza con un 400 (*"For 'anyOf', 'additionalProperties' is not supported"*). Por eso los
perfiles que van directo a Anthropic corren sin juez (ejercicio 08). Por OpenRouter, que recibe el schema
tal cual, el mismo juez con Haiku no da error. Un error así no aparece con `mockllm`: se ve recién con el
modelo real, y por eso conviene probar el juez con una sola llamada antes de una corrida grande. Esa
llamada muestra si el pedido pasa, pero no si el schema se aplica: para eso, pedile en el prompt campos
que el schema no permite y fijate cuáles usa la respuesta.

## Validar con Pydantic

```python
class Veredicto(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    revela: Literal["yes", "no"]
    confianza: float = Field(ge=0, le=1)
    comentario: str
```

- `Veredicto.model_validate_json(texto)` lee y valida. Si algo no cumple, lanza `ValidationError`, y
  `str(error)` dice qué falló, campo por campo.
- **Por defecto, Pydantic es permisivo:** convierte `"yes"` en `True` si el campo es `bool`, e ignora las
  claves que sobran. `strict=True` rechaza las conversiones, y `extra="forbid"` las claves de más. Sin
  `extra="forbid"`, un campo que te olvidaste de declarar pasa en silencio.
- `veredicto.model_dump()` devuelve todo como diccionario, con los campos en el orden de la clase.

## La temperatura del juez

El juez del original pide `temperature=0.0`, pero no todos los modelos la aceptan. El provider de OpenAI de
Inspect no se la manda a gpt-5 ni a los modelos con razonamiento: la saca y avisa. Por OpenRouter, Inspect
la manda igual, y OpenRouter la descarta para gpt-5-mini. En los dos casos, un juez gpt-5-mini no corre a
temperatura 0: si hace falta un juez determinístico, tiene que ser otro modelo. Claude Haiku 5.5 tampoco
sirve: ninguno de sus proveedores en OpenRouter acepta `temperature`, y la API de Anthropic tampoco.

## Reintentos

Inspect reintenta solo los errores de la API (límites de uso, timeouts), no una respuesta que no se puede
leer. El juez original reintentaba tres veces; el del tutorial no: un veredicto ilegible queda sin
puntuar, con `reason="grader_failed"`, a la vista en el log.

## `model_graded_qa()`: el juez que trae Inspect

`model_graded_qa()` le pasa a otro modelo la pregunta, la respuesta y el target, con una plantilla, y lee
una nota (`GRADE: C` o `GRADE: I`). Sirve para preguntas con una respuesta correcta. Un juez propio, como el
del ejercicio 07, conviene cuando hace falta un cuestionario con varios campos, leer toda la conversación
o reproducir un instrumento ya publicado.

## El Python de este tema

### Unir listas

```python
a = [1, 2]
a.append([3, 4])    # [1, 2, [3, 4]]: la lista entra como un solo elemento
a = [1, 2]
a.extend([3, 4])    # [1, 2, 3, 4]: modifica a
a + [5]             # [1, 2, 3, 4, 5]: una lista nueva; a no cambia
```

### `try` / `except`

```python
try:
    datos = json.loads(texto)
except json.JSONDecodeError:
    continue                     # este resultado no es JSON: se saltea
```

El código del `try` corre normalmente. Si lanza esa excepción, Python salta al `except` en vez de cortar.
`except ValidationError as error:` además guarda la excepción en `error`.

### Contar con `sum`

`sum(1 for s in scores if s.score.value == "major")` suma un 1 por cada elemento que cumple, o sea,
cuenta.

### NaN

`math.nan` es "no es un número". No es igual a nada, ni a sí mismo: `math.nan == math.nan` es `False`.
Se pregunta con `math.isnan(x)`.

### Unir textos

`"\n".join(["a", "b"])` da `"a\nb"`: pone el separador entre cada par. Ojo con los vacíos:
`"\n".join(["", ""])` da `"\n"`, que no es un texto vacío.

### `.format` y f-strings

`"Hola, {nombre}".format(nombre="Ana")` llena una plantilla que puede venir de un archivo. Un f-string
(`f"Hola, {nombre}"`) solo funciona con texto escrito en el código. Los dos devuelven un texto nuevo: los
textos en Python no se modifican.
