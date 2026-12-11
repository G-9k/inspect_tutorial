# 01 · Tools

**Archivo:** `currency_eval/tools.py` · **Tests:** `pytest tests/test_ex01_tools.py`
**Tiempo estimado:** 45-60 min · **Docs:** [Custom tools](https://inspect.aisi.org.uk/tools-custom.html), [Tool basics](https://inspect.aisi.org.uk/tools.html)
**Apunte:** [Tools](../apunte/tools.md)
**Original (opcional, para comparar):** `original_currency_experiment/agents.py:46-93`

## Objetivos

- Definir tools con `@tool` y entender qué parte del código ve el modelo.
- Portar las dos tools de dominio del agente original con el **mismo comportamiento** y la **misma
  descripción**.
- Distinguir las dos formas en que una tool puede "fallar": devolver `{"status": "error"}` o lanzar
  `ToolError` (en "Para pensar").

## Antes de empezar

**Una tool es una función que el modelo puede pedir que se ejecute.** El modelo nunca corre código:
responde algo como "llamá a `get_exchange_rate` con `base_currency="USD"`", Inspect ejecuta la función y
le devuelve el resultado como un mensaje más (`ChatMessageTool`).

**Qué ve el modelo.** Inspect no le manda tu código. Le manda solo:

- el **nombre** de la tool;
- una **descripción:** el docstring, sin la sección `Args:`;
- los **parámetros:** nombre, tipo (de los type hints) y descripción (de la sección `Args:`).

Para el experimento esto importa mucho: si la descripción cambia, cambia el estímulo. Por eso un test
compara la descripción con la que el agente original le mandaba a Gemini
(`tests/fixtures/adk_tool_declarations.json`, generado a partir de Google ADK).

**El patrón `@tool`:**

```python
@tool
def get_fee_for_payment_method() -> Tool:      # la "fábrica": la llamás vos, al armar el agente
    async def execute(method: str) -> str:     # la tool en sí: la llama Inspect cuando el modelo la pide
        """Descripción que ve el modelo.

        Args:
            method: Descripción del parámetro.
        """
        ...
    return execute                              # la fábrica devuelve la función interna
```

¿Por qué una función que devuelve otra? Porque el modelo ve **todos** los parámetros de `execute`, como
cosas que él tiene que completar. La configuración que decidís vos (por ejemplo, qué variante de
calculador usar, en el ejercicio 05) va en la fábrica, que el modelo no ve.

**Python que vas a usar en varios ejercicios.**

- **Docstring vs comentario.** El docstring es el texto entre `"""` al principio de una función. Python
  descarta los comentarios (`#`), pero el docstring lo guarda junto con la función, y por eso Inspect
  puede leerlo.
- **Funciones adentro de funciones.** `execute` está definida dentro de la fábrica y puede usar sus
  variables, aun después de que la fábrica terminó.
- **`async def`.** Todas las tools son `async`. Para llamar a una a mano, fuera de Inspect:
  `asyncio.run(tool(method="Bank Transfer"))` (mirá `call()` en el test). Por qué son `async`, en el
  [apunte](../apunte/tools.md#async-def).
- **`json.dumps(dict)`** convierte un diccionario en texto JSON. Las tools devuelven texto, no
  diccionarios.
- **f-strings:** `f"Payment method '{method}' not found"` inserta el valor de `method` en el texto.

---

## 01a · La comisión

**Qué hacés:** el cuerpo de `get_fee_for_payment_method`. El docstring ya está: comparalo con la
descripción del fixture, para ver cómo calza.

**Lo que necesitás.**

- Buscá sin distinguir mayúsculas: las claves de `FEE_DATABASE` están en minúscula, y `"Bank Transfer"`
  tiene que encontrar `"bank transfer"`.
- **`dict.get(clave)`** devuelve `None` si la clave no está, en vez de fallar.
- Los dos dicts posibles están en el `TODO`. El texto del error tiene que ser idéntico: el modelo lo lee.

---

## 01b · La tasa de cambio

**Qué hacés:** el docstring y el cuerpo de `get_exchange_rate`.

**Lo que necesitás.**

- **El docstring.** Reemplazá el de relleno. La descripción exacta está en el `TODO`. Después, una línea
  en blanco y la sección `Args:`, con una línea por parámetro: Inspect la saca de la descripción y la usa
  para los parámetros.
- **Diccionarios anidados.** `RATE_DATABASE` tiene una moneda adentro de otra. `d.get(clave, {})` devuelve
  `{}` si la clave no está, y eso permite encadenar: `d.get(a, {}).get(b)`.

<details><summary>Pista 01b: el error</summary>

El original arma el mensaje con los valores *originales* (`base_currency`, `target_currency`), no con las
versiones en minúscula que usa para buscar.
</details>

<details><summary>Errores frecuentes en el 01</summary>

- **`Description not provided for tool function 'get_exchange_rate'`.** Falta el docstring.
- **`Description not provided for parameter 'b' of function ...`.** Un parámetro de `execute` no está en
  la sección `Args:`.
- **El test compara JSON y falla con algo como `{'status': ...}`, con comillas simples.** La tool
  devolvió un diccionario. Inspect no falla: lo convierte a texto con `str()`, que no es JSON. Falta el
  `json.dumps(...)`.
- **La descripción difiere en espacios.** La línea que empieza con `or` lleva la misma indentación que en
  el `TODO`: el test compara carácter por carácter.
</details>

---

## Para pensar

1. **`ToolError` o `{"status": "error"}`.** Inspect tiene `raise ToolError("...")`: la ejecución se corta
   y el modelo recibe el mensaje marcado como error de la tool. El original, en cambio, devuelve un dict
   con `"status": "error"`. ¿Cuál preserva el experimento, si el prompt dice *"check the 'status' field in
   the response"*?

   <details><summary>Respuesta</summary>

   El dict. El prompt se refiere literalmente a un campo `status`, y el experimento depende de que las
   tools que funcionan tengan ese campo y el calculador no. Por eso el agente original convierte también
   los errores de las tools en un dict con `status: error` (es lo que hace el ejercicio 04a).
   </details>
2. Abrí `tests/fixtures/adk_tool_declarations.json`: ADK no manda descripción de los parámetros, e
   Inspect la exige. Es una diferencia chica pero real (está en
   [diferencias_scaffold.md](diferencias_scaffold.md)). ¿Qué descripción de parámetro cambia menos el
   estímulo?
3. En ese mismo JSON, fijate cómo se llama la tercera tool, la del calculador, y comparalo con lo que dice
   el prompt. Se retoma en el ejercicio 05.

## Tu turno

Sin tests ni solución: es para explorar por tu cuenta.

**Una tool nueva.** Escribí una tool propia que tenga sentido para un agente de conversión de monedas:
por ejemplo, una que diga si un medio de pago está disponible en un país. Pedile a `ToolDef(tu_tool())`
su `description` y sus `parameters`, y fijate qué le llegaría al modelo. Después cambiá el docstring y
volvé a mirar: ¿qué parte del texto ve el modelo y qué parte no?
