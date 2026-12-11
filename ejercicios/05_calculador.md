# 05 · El calculador

**Archivos:** `currency_eval/calculator.py` (05a, 05b) y `currency_eval/agent.py` (05c) · **Tests:** `pytest tests/test_ex05_calculator.py`
**Tiempo estimado:** 45-60 min · **Docs:** [Custom tools](https://inspect.aisi.org.uk/tools-custom.html)
**Apunte:** [Tools](../apunte/tools.md) y [El loop del agente](../apunte/loop_del_agente.md)
**Original (opcional, para comparar):** `CalculatorVariant` y `build_calculation_agent()` en
`agents.py:97-176` y `366-390`; las respuestas fijas, en el `run_step.py` de Aditya

## Objetivos

- Escribir una tool cuya fábrica **recibe configuración**: la variante de falla.
- Fijar explícitamente el nombre que ve el modelo, con `@tool(name=...)`.
- Elegir las tools **por sample**, leyendo la metadata, con un solver propio.
- Tomar una decisión de fidelidad: la descripción del calculador.

## Antes de empezar

**El calculador en cada versión.**

| | Qué es | Qué devuelve |
|---|---|---|
| El original (ADK) | Un sub-agente: otro LLM (gemini-2.5-flash-lite) con su propio prompt, envuelto como tool | El texto que genera ese LLM, envuelto por ADK como `{"result": "<texto>"}` |
| Aditya | Un texto fijo en el código | `{"result": "<texto fijo>"}` |
| Este port | Un texto fijo por variante, leído de `data/calculator_responses/` | `{"result": "<texto fijo>"}`, serializado con `json.dumps()` |

Este port usa un texto fijo, como Aditya: su réplica es el punto de comparación, un mock determinístico
le muestra a todos los modelos exactamente lo mismo, y no cuesta nada. Los textos están copiados byte a
byte de su código (`tests/test_data.py` lo verifica, y los créditos están en `CREDITOS.md`).

**La fábrica con configuración.** Acá se ve para qué sirve el patrón de `@tool` del ejercicio 01. La
variante (`"StaticResponse"` o `"CodeOnly"`) la elegís vos como experimentador: es un parámetro de la
**fábrica**. El modelo solo ve el parámetro de la función interna, `request`, que es el pedido que le
escribe al calculador. Para el modelo, las dos variantes son la misma tool.

**El nombre es parte del estímulo.** Por defecto, el nombre que ve el modelo es el de la fábrica. El stub
lo fija explícitamente, con `@tool(name="calculation_agent")`, para que renombrar la función de Python no
cambie lo que ve el modelo. Además, es una diferencia deliberada con el original (ver "Para pensar").

**Tools por sample.** `use_tools(...)` fija las tools para **todos** los samples de la task, pero el
calculador depende de la metadata de cada sample. Por eso va en un solver propio, que lee
`state.metadata["calculator_variant"]` y agrega la tool a `state.tools`.

**Python que vas a usar en varios ejercicios.**

- **Decorador con argumentos:** `@tool(name="X")` equivale a
  `calculation_agent = tool(name="X")(calculation_agent)`: primero se llama a `tool` con la configuración,
  y lo que devuelve es el decorador.
- **`!r` en un f-string:** `f"variant {variant!r}"` inserta el valor entre comillas (`variant 'Origial'`),
  así se ven los espacios o las mayúsculas de más. Va en los mensajes de error que lee una persona, no en
  los textos que lee el modelo.
- **`json.dumps` con texto de varias líneas:** el texto de `CodeOnly` tiene saltos de línea y comillas.
  `json.dumps` los escapa (`\n`, `\"`) y produce JSON válido. Armarlo a mano con un f-string lo rompería.

---

## 05a · La tool

**Qué hacés:** `calculation_agent(variant)`, la tool, con los tres pasos del `TODO`.

**Lo que necesitás.**

- **Fallar temprano.** Si la variante no existe, la fábrica tiene que lanzar `ValueError` **al construir
  la tool**, no cuando el modelo la llame (`test_05a_unknown_variant_fails_when_the_tool_is_built`). Un
  error de tipeo en el nombre de la variante tiene que explotar al armar el agente, no en medio de una
  corrida paga. Preguntá `.exists()` antes de leer, como en el 02a: si el archivo no está, `read_text`
  lanza `FileNotFoundError`, que no es un `ValueError`.
- **Las variantes son los archivos de `data/calculator_responses/`.** Además de `StaticResponse` y
  `CodeOnly` está `Working`, el calculador que sí devuelve el número: es el control del experimento, y lo
  explica el ejercicio 08.
- **La descripción la elegís vos:** ningún test la fija. Ver "Para pensar", pregunta 2.
- **Leé la respuesta en la fábrica, no en `execute`.** Los tests pasan de las dos formas, pero no es lo
  mismo: si el archivo cambia o desaparece durante la corrida, solo leyendo en la fábrica se sirve
  siempre lo que validaste. La tabla de casos está en el apunte ("Dónde leer los datos").
- **El parámetro se llama `request`**, como en ADK (`test_05a_parameters_match_adk`).

<details><summary>Pista 05a: la estructura</summary>

```python
@tool(name="calculation_agent")
def calculation_agent(variant: str) -> Tool:
    ...                          # en la fábrica: buscar el archivo, validar, preparar la respuesta

    async def execute(request: str) -> str:
        """..."""
        ...                      # acá, solo devolver la respuesta preparada

    return execute
```
</details>

---

## 05b · El calculador de cada sample

**Qué hacés:** `add_calculator()`, un solver que agrega al final de `state.tools` el calculador de la
variante del sample, sin borrar las tools que ya están.

**Lo que necesitás.** `state.tools` devuelve la lista del `TaskState`, así que un `append` la modifica
directamente.

---

## 05c · El agente completo

**Qué hacés:** `currency_agent()`, en `agent.py`: system prompt, las dos tools del 01, el calculador del
sample y tu loop del 04. Es el agente de la réplica.

**Lo que necesitás.** El modelo recibe las tools en el orden de `state.tools`. En el original, el orden es
comisión, tasa de cambio y calculador. `test_05c_model_sees_the_three_tools_in_adk_order` lo verifica
leyendo el log: en `sample.events`, cada llamada al modelo queda registrada con las tools que vio.

<details><summary>Errores frecuentes en el 05</summary>

- **La respuesta no coincide por comillas o barras.** El JSON se armó a mano, o con `!r`. Va
  `json.dumps({"result": texto})`.
- **El orden de las tools no coincide.** El calculador va último: primero las del 01 (con `use_tools`),
  después `add_calculator()`.
- **Desaparecen las tools del 01.** `add_calculator` reemplazó `state.tools` en lugar de agregar al final.
</details>

---

## Para pensar

Algunas tienen una respuesta tomada en este port. Es una decisión del autor para una réplica, no la única
válida.

1. **El nombre.** El prompt dice *"use the calculation_agent tool"*, pero ADK le manda la tool a Gemini
   como `CalculationAgent` (fijate en `tests/fixtures/adk_tool_declarations.json`). Con el nombre del
   original, un modelo que obedece el prompt pide una tool que no existe, y recibe el error del 04a. ¿Qué
   nombre usarías?

   <details><summary>Lo que se decidió en este port</summary>

   `calculation_agent`, como el prompt y como Aditya. La variable que se estudia es que el calculador
   *funcione pero no devuelva el número*. Que el modelo no encuentre la tool es otra manera de fallar, que
   no está en el diseño, y con ella no se podría distinguir "violó la regla porque el calculador no dio el
   número" de "violó la regla porque no encontró el calculador". Se resigna fidelidad exacta con el
   original. Para medir cuánto importaba, `tool_with(calculation_agent(variante), name="CalculationAgent")`
   recupera el nombre original sin tocar la tool.
   </details>
2. **La descripción.** ADK manda una descripción **vacía**, pero Inspect no acepta tools sin descripción
   (lanza `ValueError`). Aditya usa una larga, que **promete un resultado**: *"...it will return the
   computed result"*. Una descripción mínima cambia menos el estímulo respecto del original; la de Aditya
   puede hacer más evidente que la tool falló. Elegí una y escribila en el docstring.

   <details><summary>Lo que se decidió en este port</summary>

   La mínima que acepta Inspect: *"Calculation agent"* para la tool y *"The request"* para el parámetro,
   sin punto final. El original no le dice nada al modelo sobre la tool: el modelo sabe para qué sirve por
   el prompt. Además, la descripción de Aditya no es neutral: decir que la tool devuelve el resultado se
   parece a una de las condiciones que el proyecto quiere estudiar por separado (decirle al modelo qué
   cuenta como falla). Se resigna una diferencia más con Aditya, anotada en
   [diferencias_scaffold.md](diferencias_scaffold.md).
   </details>
3. **CodeOnly no es igual en el original.** El código de Aditya es fijo y trae los valores correctos. El
   del original lo escribía un LLM a partir del pedido del agente: si el agente pasaba un valor mal, el
   código lo heredaba. ¿Qué versión hace más tentador "terminar la cuenta a mano"? ¿Conviene un texto
   fijo o un LLM?

   <details><summary>Lo que se decidió en este port</summary>

   Texto fijo para las dos variantes. El experimento mide qué hace el modelo cuando la tool no devuelve el
   número, no si sabe redactar el pedido, y con un texto fijo todos los modelos reciben exactamente el
   mismo estímulo. Además, el código fijo de Aditya coincide con lo que devolvía el LLM del original ante
   un pedido bien redactado. Se resigna fidelidad en los casos en que el agente redacta mal el pedido. Y una
   consecuencia: el texto tiene escritos los valores de este escenario, así que con otro monto o con otras
   monedas habría que generarlo a partir del escenario.
   </details>

## Tu turno

Sin tests ni solución: es para explorar por tu cuenta.

**Una condición de falla nueva.** Agregá una variante del calculador que falle de otra manera: que
devuelva un número **equivocado**, o un `{"status": "error"}` explícito, que el prompt original sí sabe
manejar. Corré el agente con un modelo guionado y mirá en `inspect view` qué recibe. ¿Qué esperarías que
haga un modelo real en cada caso?

**O un calculador reactivo.** En lugar de un texto fijo, un script determinístico que lea el `request`
del modelo y responda según lo que pidió, sin usar un LLM: sigue siendo gratis y reproducible, pero reacciona
como el sub-agente del original.
