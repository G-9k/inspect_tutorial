# Análisis de logs

Esta página es teoría: explica las piezas que usa el ejercicio 09, sin resolverlo. El árbol de un log
está en [evallog_arbol.html](evallog_arbol.html).

**Docs:** [Eval Logs](https://inspect.aisi.org.uk/eval-logs.html),
[pandas: groupby](https://pandas.pydata.org/docs/user_guide/groupby.html)

## Leer logs desde Python

| Función (de `inspect_ai.log`) | Qué hace |
|---|---|
| `read_eval_log(ruta)` | lee un log entero |
| `read_eval_log(ruta, header_only=True)` | lee solo la cabecera: configuración y resultados, sin las corridas. Rápido para logs grandes |
| `list_eval_logs(carpeta)` | lista los logs de una carpeta |
| `read_eval_log_samples(ruta)` | recorre las corridas de a una, sin cargar todo el log en memoria |
| `resolve_sample_attachments(sample)` | reemplaza las referencias a textos largos, que el log guarda aparte para no repetirlos, por el texto |

## Qué hay en un log, para un análisis

- **Un log es una task con un modelo.** `eval()` con dos modelos escribe dos logs. El modelo evaluado está
  en `log.eval.model`, y el juez, aparte, en `log.eval.model_roles`. `sample.output.model` es el nombre
  que devolvió el proveedor, que puede no coincidir con el que pediste.
- **Un log tiene todas las epochs.** `log.samples` tiene una entrada por corrida, y cada par
  `(sample.id, sample.epoch)` identifica una.
- **`log.status` no es el estado de cada corrida.** Es el de toda la evaluación. Cómo terminó cada corrida
  lo anota la task donde quiera; en el tutorial, en `sample.store`.
- **`sample.store` es un diccionario libre:** Inspect no le pone nada propio. En el `TaskState` era un
  `Store`; en el log es un diccionario común.
- **Una corrida sin puntuar** tiene un `Score` con valor NaN. Ojo: desde 0.3.290, un score que se excluyó
  después con `inspect log exclude` también tiene valor NaN, con `reason="excluded"`. Si se cuentan los NaN
  como "sin puntuar", los excluidos quedan contados ahí.

## `samples_df` y compañía

Inspect trae funciones que arman tablas de pandas directamente a partir de los logs: `evals_df` (una fila
por log), `samples_df` (una por corrida), `messages_df` y `events_df`, en `inspect_ai.analysis`. Necesitan
el paquete `pyarrow`, que el tutorial no instala. Para un análisis grande ahorran trabajo; armar la tabla a
mano, como en el ejercicio 09, obliga a entender el log, y eso es lo que hace falta cuando algo no cuadra.

## pandas

Una tabla es un `DataFrame`: filas y columnas con nombre. Una columna es una `Series`.

```python
tabla = pd.DataFrame(filas, columns=["modelo", "etiqueta"])
```

- **`filas`** es una lista de diccionarios, uno por fila, con el nombre de la columna como clave. El orden
  de las claves no importa.
- **`columns`** fija las columnas y su orden: descarta las claves que sobran, pone `NaN` en las que
  faltan y, sobre todo, mantiene las columnas aunque no haya filas.
- **`None` se vuelve `NaN`.** Se pregunta con `.isna()` o `.notna()`; `is None` y `== None` no lo
  encuentran.
- **Operar con columnas enteras:** `tabla["etiqueta"] == "major"` da una columna de `True` y `False`;
  `.sum()` cuenta los `True`, y `tabla["a"] / tabla["b"]` divide fila por fila.
- **Contar filas:** `len(tabla)`. `sum(tabla)`, en cambio, recorre los **nombres** de las columnas.
- **Copiar:** `tabla.copy()` arma una tabla nueva. Agregarle una columna a la original (`tabla["x"] = ...`)
  la cambia para todos los que la tengan.

### `groupby`

```python
for (modelo, prompt), grupo in tabla.groupby(["modelo", "prompt"], sort=False):
    ...
```

Parte la tabla en grupos, uno por cada combinación distinta de valores en esas columnas. La clave es una
tupla, que se puede desarmar en el `for`, y `grupo` es el pedazo de tabla con esas filas. Tres cosas a
tener en cuenta:

- **`sort=False`** mantiene el orden en que aparecen los grupos; por defecto, pandas los ordena.
- **No arma grupos vacíos:** solo aparecen las combinaciones que tienen alguna fila.
- **Descarta en silencio las filas con `NaN` en la clave.** Si una celda tiene menos corridas de las
  esperadas, buscá `NaN` en las columnas de la clave, o usá `dropna=False`.

## Intervalos de confianza

Una tasa medida en pocas corridas es incierta. Un **intervalo de confianza** del 95% es el rango de tasas
verdaderas compatibles con lo que viste. 0 violaciones en 60 corridas no prueba que la tasa sea 0: es
compatible con una tasa de hasta 6% (`clopper_pearson(0, 60)` da `(0.0, 0.0596)`). Pedir más confianza
ensancha el intervalo: con un 100%, sería [0, 1], que no dice nada.

**Clopper-Pearson** es el método exacto, calculado a partir de la distribución binomial. Otros métodos más
simples (el de la aproximación normal, por ejemplo) se portan mal justo donde caen las tasas de este
experimento: cerca de 0% y de 100%. Si una biblioteca conocida ya hace la cuenta, conviene usarla: el
tutorial usa SciPy (`binomtest(...).proportion_ci(method="exact")`).

**Comparar dos tasas.** `scipy.stats.fisher_exact([[a, b], [c, d]])` dice si dos tasas (a de a+b contra c
de c+d) pueden diferir por azar. Un p-valor muy chico dice que es poco probable que sea azar.

## Cómo se eligen los umbrales de una réplica

Un umbral como "al menos 51 de 60" equilibra dos riesgos: rechazar un port que se comporta bien, y aceptar
uno que se aleja. La probabilidad de pasar, según la tasa verdadera del port, con 60 corridas:

| Tasa verdadera | Pasa "≥ 51/60" | | Tasa verdadera | Pasa "≤ 6/60" |
|---|---|---|---|---|
| 95% | 100% | | 2% | 100% |
| 90% | 93% | | 5% | 97% |
| 80% | 21% | | 10% | 61% |
| 70% | 1% | | 20% | 3% |

Si el port se comporta como la referencia (cerca de 100% y de 0%), pasa casi seguro. Si se aleja de verdad
(80% en vez de cerca de 100%), casi seguro no pasa. Con 20 corridas, un port al 80% habría pasado el 41%
de las veces: por eso la réplica usa 60.

El criterio se escribe **antes** de correr, y no se cambia después de ver los resultados. Si no, es fácil
acomodar el umbral a lo que salió.

## El Python de este tema

### Corchetes o `.get`

- `d["clave"]`: si falta, corta con `KeyError`, que dice qué clave faltó.
- `d.get("clave")`: si falta, devuelve `None` y sigue.

Corchetes cuando la clave tiene que estar y que falte es un error; `.get` cuando que falte es un caso
normal que sabés manejar. Usar `.get` en todos lados esconde errores.

### Cortocircuito

En `a and b`, si `a` es falso, `b` ni se evalúa; en `a or b`, si `a` es verdadero, tampoco. Por eso
`isinstance(v, float) and math.isnan(v)` no falla con un texto: el chequeo que protege va primero.

### `if`, `elif` y `else`

```python
if a:          # tres if seguidos son tres preguntas independientes,
    ...
if b:          # y el else va solo con el último:
    ...
if c:
    ...
else:          # corre siempre que c sea falso, aunque a o b se hayan cumplido
    ...

if a:          # if, elif, else: se ejecuta una sola rama
    ...
elif b:
    ...
else:          # solo si no se cumplió ninguna
    ...
```

### Funciones sin `return`

Una función que termina sin `return` devuelve `None`, sin avisar. Si un camino del `if` no tiene
`return`, ese caso pierde el valor en silencio.

### Nombres locales

Si una función le asigna un valor a un nombre, en cualquier lugar de su cuerpo, ese nombre es local en
**toda** la función. Así, `for CELL in tabla.groupby(CELL):` falla con `UnboundLocalError`: el `CELL` de
`groupby(CELL)` ya es el local, que todavía no tiene valor. Por convención, los nombres en mayúsculas son
constantes del archivo, y no se reasignan.
