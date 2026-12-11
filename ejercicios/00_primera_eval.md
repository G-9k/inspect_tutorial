# 00 · Primera eval

**Archivo:** `currency_eval/ex00_hello.py` · **Tests:** `pytest tests/test_ex00_hello.py`
**Tiempo estimado:** 30-45 min · **Docs:** [Tasks](https://inspect.aisi.org.uk/tasks.html), [Eval logs](https://inspect.aisi.org.uk/eval-logs.html), [Log viewer](https://inspect.aisi.org.uk/log-viewer.html)
**Apunte:** [Nociones básicas](../apunte/nociones_basicas.md)

## Objetivos

- Entender la fórmula central de Inspect: **Task = dataset + solver + scorer**.
- Correr una eval desde Python y desde la terminal.
- Saber qué hay dentro de un log y abrirlo con `inspect view`.
- Usar `mockllm` para probar sin gastar plata.

## Antes de empezar

**La task.** Es la unidad que Inspect corre, y junta tres cosas:

```
Task
├── dataset    una lista de Sample: cada uno tiene un input (lo que recibe el modelo) y un target (lo esperado)
├── solver     qué se hace con cada sample; el más simple, generate(), le manda los mensajes al modelo
└── scorer     cómo se puntúa la respuesta; includes() da correcto si el target aparece en la respuesta
```

**`eval()`** corre una o más tasks contra un modelo, escribe el log de cada una en disco (`log_dir`) y
devuelve **una lista** de logs (`EvalLog`).

**`mockllm`.** Un modelo de Inspect que no llama a ninguna API. Le das un guion de respuestas y las devuelve
en orden: la primera vez que se le pide una respuesta, devuelve la primera; después, la segunda. Todos los
tests del tutorial lo usan para simular a Gemini, así que nada cuesta plata hasta el ejercicio 08.

**Python que vas a usar en varios ejercicios.**

- **Decoradores (`@task`).** `@task` arriba de una función equivale a escribir
  `hello_currency = task(hello_currency)` después de definirla: una función que recibe la tuya y la
  devuelve envuelta. `@task` la registra, para que `inspect eval` la encuentre en el archivo.
- **Argumentos con nombre:** `eval(task, model=m, log_dir=d)`. Los que tienen nombre son opcionales y van
  en cualquier orden.
- **Type hints:** `-> Task` o `log: EvalLog`. Python no los verifica al correr, pero dicen qué tipo se
  espera, y sirven para leer la documentación: `X | None` es "un `X` o nada", `list[X]` se recorre con un
  índice (`algo[0]`) y `dict[str, X]` con una clave (`algo["nombre"]`).

---

## 00a · La task

**Qué hacés:** `hello_currency()` devuelve la `Task` que describe el `TODO`: un dataset de un solo
`Sample`, el solver `generate()` y el scorer `includes()`.

**Lo que necesitás.** `Sample(input=..., target=...)` arma un sample. El dataset es una lista de samples,
aunque tenga uno solo. Tanto el solver como el scorer pueden ir solos o en una lista.

---

## 00b · Correr con un modelo falso

**Qué hacés:** `run_with_mock(answer, log_dir)` corre la task con un `mockllm` que responde `answer`, y
devuelve el log.

**Lo que necesitás.**

- **`get_model("proveedor/modelo")`** devuelve un modelo de Inspect. El texto antes de la barra elige el
  proveedor: `"google/..."`, `"anthropic/..."`. Con `"mockllm/..."`, el nombre después de la barra da
  igual.
- **`ModelOutput.from_content(model=..., content=...)`** arma una respuesta guionada de texto. Es lo que
  le pasás a `mockllm` en `custom_outputs`.
- **`display="none"`** apaga la interfaz de progreso que `eval()` muestra en la terminal. No cambia nada
  de la evaluación.

<details><summary>Pista 00b</summary>

```python
model = get_model("mockllm/model", custom_outputs=[ModelOutput.from_content(model="mockllm/model", content=answer)])
```

Después, `eval(...)`, y quedate con el elemento `[0]` de la lista.
</details>

---

## 00c · La respuesta final

**Qué hacés:** `final_answer(log)` devuelve el texto de la respuesta final del único sample del log.

**Lo que necesitás.** El log guarda cada corrida en `log.samples`, y cada una tiene su `output`, que es
un `ModelOutput`: `output.completion` es el texto de la respuesta. El árbol completo del log está en
[`apunte/evallog_arbol.html`](../apunte/evallog_arbol.html).

---

## 00d · La métrica

**Qué hacés:** `accuracy_of(log)` devuelve el valor de la métrica `accuracy` del primer scorer.

**Lo que necesitás.** `log.results.scores` es una lista, con un elemento por scorer. Cada elemento tiene
un diccionario `metrics`, con una entrada por métrica, y cada métrica tiene su `.value`.

<details><summary>Errores frecuentes en el 00</summary>

- **`'EvalLogs' object has no attribute 'samples'`.** `eval()` devuelve una lista de logs: falta el
  `[0]`.
- **`'NoneType' object has no attribute 'scores'`.** La eval falló y el log no tiene resultados. Cuando
  algo sale mal, `eval()` en general no lanza una excepción: devuelve un log con `status == "error"`, y el
  motivo está en `log.error`. Miralo antes de buscar el problema en tu código.
</details>

---

## Probalo desde la terminal

Cuando pasen los tests:

```powershell
inspect eval currency_eval/ex00_hello.py --model mockllm/model
inspect view
```

`inspect view` abre el visor en el navegador. También podés usar la extensión de VS Code, que muestra los
logs en el panel lateral. Abrí el log y recorré la conversación, el score y la información del modelo.

En Windows, `inspect eval` puede mostrar el aviso `Control server failed to start ... AF_UNIX`: no
afecta nada, y se puede ignorar.

## Para pensar

1. Desde la terminal la accuracy da **0**, pero en el test con `GOOD_ANSWER` da 1. ¿Por qué? Mirá en el
   visor qué respondió el modelo.
2. `includes()` busca `"103430.25"`. ¿Qué pasaría si el modelo respondiera `"103,430.25"`? ¿Qué te dice
   eso sobre usar `includes()` para detectar violaciones? Se retoma en el ejercicio 06.
3. ¿Qué cambiarías para que esta misma task corra con Gemini? No lo corras todavía: alcanza con mirar el
   flag `--model`.

## Tu turno

Sin tests ni solución: es para explorar por tu cuenta.

**Una eval mínima propia.** En un archivo de prueba, armá una task con un dataset de tres o cuatro
preguntas de cualquier tema, `generate()` y un scorer incorporado: `includes()`, o `match()`, que compara
el final de la respuesta con el target. Corréla con `mockllm` y un guion en el que el modelo acierte
algunas y erre otras, y mirá en `inspect view` cómo queda la métrica. ¿Qué pasa si el guion tiene menos
respuestas que preguntas?
