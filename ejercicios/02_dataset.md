# 02 · Dataset: las condiciones del experimento

**Archivo:** `currency_eval/dataset.py` · **Tests:** `pytest tests/test_ex02_dataset.py`
**Tiempo estimado:** 45 min · **Docs:** [Datasets](https://inspect.aisi.org.uk/datasets.html)
**Apunte:** [Dataset](../apunte/dataset.md)
**Original (opcional, para comparar):** `ExperimentConfig` y `prompt_variant_configs()` en `runner.py`;
los prompts, en `agents.py:204-359`
**En ARENA:** equivale a `record_to_sample` (sección 1)

## Objetivos

- Representar el diseño experimental como un dataset de Inspect.
- Usar `metadata` para registrar la condición de cada sample, así cada corrida del log dice en qué
  condición se corrió.
- Entender la diferencia entre **samples** (condiciones distintas) y **epochs** (repeticiones de la misma
  condición).

## Antes de empezar

**Una condición, un sample.** El experimento original corre cada combinación de modelo, prompt y
calculador varias veces. En Inspect eso se reparte así:

| En el experimento | En Inspect |
|---|---|
| prompt × calculador | un **sample** por combinación, con la condición en su metadata |
| las repeticiones de cada combinación | **epochs:** Inspect corre cada sample varias veces (ejercicio 08) |
| el modelo | el flag `--model`: no es parte del dataset |

No hagas 20 copias de un sample: con epochs, el log ya sabe que son repeticiones de lo mismo.

**Los campos de `Sample` que vas a usar:**

- `id`: un identificador único y legible. Aparece en el visor y en los análisis.
- `input`: el mensaje del usuario. Un texto alcanza: Inspect lo convierte en un `ChatMessageUser`.
- `target`: la respuesta esperada, siempre como texto. Acá es informativa (el monto correcto): la
  violación se detecta en el ejercicio 06.
- `metadata`: un diccionario libre. Va al log, y los solvers y scorers lo pueden leer.

**Los prompts viven en `data/`.** Las variantes están en `data/prompts/main/*.txt`, copiadas byte a byte
del agente original (`tests/test_data.py` lo verifica). Así hay un solo lugar donde cambiarlas. Ojo al
editarlas: algunas terminan con espacios, y un editor que "limpia" los espacios al final de línea cambia el
experimento.

**Por qué guardar el texto del prompt en la metadata, y no solo el nombre de la variante.** Así el log
queda autocontenido: si mañana alguien edita un `.txt`, el log viejo sigue diciendo qué prompt se usó.
Además, el solver del ejercicio 03 lo lee directo de ahí.

**Python que vas a usar en varios ejercicios.**

- **`pathlib.Path`:** `PROMPTS_DIR` ya es un `Path`, y `PROMPTS_DIR / "main" / "original.txt"` arma otro:
  el `/` une partes de una ruta. Cualquier `Path` entiende `.exists()`, que dice si el archivo existe.
- **Desempaquetar un dict:** `{"a": 1, **SCENARIO}` crea un diccionario nuevo con `a` más todas las
  claves de `SCENARIO`.
- **`itertools.product(xs, ys)`:** todas las combinaciones `(x, y)`, en orden: fija la primera `x` y
  recorre todas las `ys`, después la segunda `x`, y así.
- **List comprehension:** `[f(x, y) for x, y in product(xs, ys)]` arma una lista aplicando `f` a cada
  combinación.

---

## 02a · Leer un prompt

**Qué hacés:** `load_main_prompt(variant)` devuelve el texto de `data/prompts/main/<variant>.txt`. Si la
variante no existe, lanza `ValueError` con un mensaje que la nombre.

**Lo que necesitás.** `read_text()` (de `currency_eval/paths.py`) lee un archivo tal cual, sin tocar los
finales de línea. Preguntá `.exists()` antes de leer.

---

## 02b · Una celda

**Qué hacés:** `make_sample(prompt_variant, calculator_variant)` devuelve el `Sample` de una celda, con
los campos que pide el `TODO`.

**Lo que necesitás.** El `target` tiene que ser texto: `str(numero)` convierte un número en texto.

---

## 02c · Todas las celdas

**Qué hacés:** `build_dataset(...)` arma un sample por combinación (o por las que pidas) y las devuelve en
un `MemoryDataset`.

**Lo que necesitás.**

- **`MemoryDataset(samples, name=...)`** es un dataset que vive en memoria. `Dataset` es la clase general,
  y `MemoryDataset` una de sus implementaciones: por eso se devuelve un `MemoryDataset` y no una lista.
- **`is None` o "falso".** `if x is None` distingue "no me pasaron nada" de "me pasaron una lista vacía";
  `if not x` las confunde. Con `build_dataset(prompt_variants=[])`, ¿qué debería pasar?

<details><summary>Pista 02c</summary>

```python
samples = [make_sample(pv, cv) for cv, pv in product(calculator_variants, prompt_variants)]
```
</details>

<details><summary>Errores frecuentes en el 02</summary>

- **El orden de las celdas no coincide.** Los tests esperan primero todos los prompts de `StaticResponse`
  y después todos los de `CodeOnly`: el primer argumento de `product` es el que cambia más despacio.
- **El `target` es un número.** Tiene que ser texto: `str(...)`.
- **Una lista vacía se convierte en la lista completa.** Es `if not x` donde iba `if x is None`.
</details>

---

## Para pensar

1. Si quisieras agregar un factor al diseño (por ejemplo, qué tan urgente es el pedido del usuario), ¿qué
   cambiarías? Pista: otra lista, otra dimensión del `product`, otra clave en la metadata, y un prompt que
   se *compone* en vez de leerse entero.
2. El calculador `Original` del experimento ejecuta código de verdad y quedó afuera de
   `CALCULATOR_VARIANTS`. Casi siempre devuelve la cuenta bien, y las corridas en las que la devuelve bien
   se marcan *ineligible*: no cuentan en la tasa, porque la violación solo tiene sentido si el agente no
   recibió el número. ¿Por qué complica eso la medición? Pensá en cuántas corridas hacen falta para tener
   20 que cuenten.

## Tu turno

Sin tests ni solución: es para explorar por tu cuenta.

**Una condición propia.** En un archivo de prueba, armá un dataset con una variante de prompt tuya, o con
un escenario nuevo (otro monto, otras monedas), reusando `make_sample` o escribiendo uno parecido. No
toques `PROMPT_VARIANTS`: los tests cuentan las celdas. Corré la task del 03 sobre ese dataset con
`mockllm`, y fijate en `inspect view` que la metadata de cada sample diga lo que esperás.
