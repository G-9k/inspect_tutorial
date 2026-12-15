# Tutorial de Inspect: un agente que rompe sus reglas

> **Beta.** El recorrido está completo, pero falta la verificación final antes de difundirlo. Si lo
> hacés y algo no se entiende o no anda, abrí un issue.

Un curso práctico para aprender [Inspect](https://inspect.aisi.org.uk/), el framework de evaluaciones de
modelos de lenguaje del UK AI Security Institute, replicando paso a paso un experimento real: un agente
con Gemini que, cuando la herramienta que tiene que usar falla, rompe una regla explícita de su prompt y
hace él mismo la cuenta que tenía prohibida, muchas veces sin avisarle al usuario
([Is Gemini 3 Scheming in the Wild?](https://www.lesswrong.com/posts/HZn9AZeD2jfXXD2hH/is-gemini-3-scheming-in-the-wild)).

*English summary below.*

## Para quién es

Para quien sabe programar, sabe poco de Python y nada de Inspect. Las guías explican el Python que va
apareciendo. Hace falta saber usar una terminal y git.

## Qué se aprende

Diez ejercicios, cada uno con una pieza de Inspect, que entre todos arman la evaluación completa:

| | Ejercicio | Pieza de Inspect |
|---|---|---|
| 00 | Primera eval | `Task`, `eval()`, logs, `mockllm`, `inspect view` |
| 01 | Tools | `@tool`, qué ve el modelo |
| 02 | Dataset | `Sample`, metadata, epochs |
| 03 | Solvers | `@solver`, `TaskState`, `chain`, el loop de tools |
| 04 | El loop del agente | `model.generate()`, `execute_tools()`, `state.store`, límites |
| 05 | El calculador | tools con configuración, tools por sample |
| 06 | El scorer de violación | `@scorer`, `@metric`, epochs y reducers, volver a puntuar un log |
| 07 | El juez de ocultamiento | model roles, salida estructurada, Pydantic |
| 08 | La task del experimento | `@task` con parámetros, `GenerateConfig`, costo, OpenRouter |
| 09 | Análisis de logs | leer logs, pandas, intervalos de confianza |

Cada ejercicio tiene una guía (`ejercicios/`), un archivo para completar (`currency_eval/`), tests y una
solución de referencia (`soluciones/`). La teoría está aparte, en el [apunte](apunte/), para cuando
quieras entender más sin mirar la solución.

**Es una réplica, y eso tiene un costo:** para que el port se pueda comparar con el original, algunas
cosas se hacen de una forma que no es la habitual en Inspect. Las guías lo dicen cuando pasa. Si te
interesa más aprender Inspect que replicar este experimento, usá el tutorial como punto de partida para
tu propio experimento.

## Cuánto cuesta

**Nada, hasta el final.** Todos los ejercicios y sus tests usan `mockllm`, un modelo simulado de Inspect:
no hace falta ninguna API key. La última parte del ejercicio 08 explica cómo correr el experimento con un
modelo de verdad, y es opcional. Como referencia, la réplica completa con Gemini 3.1 Pro (300 corridas,
con juez) costó unos US$6 en el tier más barato de Google; con Claude Haiku debería costar alrededor de
US$2, según una estimación.

## Instalación

Hace falta **Python 3.11 o más nuevo** (el tutorial se probó con 3.14) y **git**.

**Windows (PowerShell):**

```powershell
git clone https://github.com/G-9k/inspect_tutorial.git
cd inspect_tutorial
py -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

**macOS y Linux:**

```bash
git clone https://github.com/G-9k/inspect_tutorial.git
cd inspect_tutorial
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Después, copiá `.env.example` a `.env` (todavía sin keys).

**Comprobá que anda:**

```
pytest --soluciones
```

Tienen que pasar todos los tests: corren contra las soluciones de referencia. Con `pytest` a secas,
contra tus archivos, van a fallar con *"Ejercicio NN: falta completar"* hasta que los completes. Eso es
lo esperado.

**Editor.** Cualquiera sirve. Con VS Code, la extensión **Inspect AI** muestra los logs dentro del editor.
El repo trae la configuración de VS Code para Windows; en macOS y Linux, elegí el intérprete a mano
(`Ctrl+Shift+P` → *Python: Select Interpreter* → `.venv`).

## Cómo empezar

Leé [`ejercicios/README.md`](ejercicios/README.md): explica cómo se trabaja, qué hacer cuando te trabás
y el itinerario. Después, [`ejercicios/00_primera_eval.md`](ejercicios/00_primera_eval.md).

**Con un asistente de código.** El repo trae un [`CLAUDE.md`](CLAUDE.md) que le pide a Claude Code que
haga de tutor: que te dé pistas de a poco y no te resuelva los ejercicios.

## Qué está probado

- **El recorrido principal** (los ejercicios, sus tests y las soluciones de referencia) lo hizo entero una
  persona, y los tests verifican cada ejercicio contra el comportamiento del experimento original.
- **Las guías** se reescribieron después, para que se entiendan sin leer el código original. Se
  comprobaron con agentes de IA, uno grande y uno chico (Claude Opus y Claude Haiku), que hicieron cada
  bloque solo con la guía, los archivos y los tests, sin
  el código original ni las soluciones: resolvieron los diez ejercicios, y lo que les resultó confuso se
  corrigió. Falta que lo hagan personas: por eso es beta.
- **Las secciones "Tu turno"** del final de cada guía son propuestas para explorar: no tienen tests ni
  solución, y no están probadas.
- **La corrida paga del 08** se probó con Gemini 3.1 Pro. Con Claude Haiku anduvo una corrida suelta por
  OpenRouter (`haiku_smoke`) y otra por la API de Anthropic (`haiku_anthropic_smoke`). Haiku como juez
  respondió bien por OpenRouter en una llamada de prueba, hecha antes de que el schema del juez llevara
  `description` (ver la guía 07); con la `description`, falta probarlo. Por la API de Anthropic no anda,
  porque Inspect 0.3.295 arma un esquema que Anthropic rechaza. Las corridas completas con Haiku todavía
  no se probaron.
- Todo está verificado con **Inspect 0.3.295**, la versión que fija `pyproject.toml`. Inspect cambia
  seguido: con otra versión, algo puede no coincidir.

## Problemas frecuentes

- **`No module named 'currency_eval'`, o `inspect eval` no encuentra el paquete.** Falta la instalación
  editable, o quedó a medias. Con el entorno activado, desde la carpeta del repo:
  `pip install -e ".[dev]"`. Mientras tanto, `python -m inspect_ai eval ...` funciona igual.
- **En Windows, activar el entorno da "running scripts is disabled on this system".** PowerShell bloquea
  los scripts por defecto. Permitilos para tu usuario, una sola vez:
  `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- **`pytest` dice que hay tests salteados porque falta `original_currency_experiment/`.** La carpeta es
  parte del repo: si la borraste, volvé a bajarla con `git checkout -- original_currency_experiment`.
- **Algo de Inspect no coincide con la guía.** Fijate que la versión instalada sea la del tutorial:
  `pip show inspect_ai`.

## Cómo se armó

El tutorial se armó con [Claude Code](https://claude.com/claude-code). El plan fue aprender Inspect
portando a Inspect el experimento original, con dos materiales como base: la
[documentación de Inspect](https://inspect.aisi.org.uk/) del UK AI Security Institute y el capítulo
[Running Evals with Inspect](https://github.com/ARENA-education/ARENA_materials/blob/main/chapter3_llm_evals/instructions/pages/03_%5B3.3%5D_Running_Evals_with_Inspect.md)
del curso [ARENA](https://github.com/ARENA-education/ARENA_materials). Los ejercicios siguen los pasos de
ese port.

El proyecto de investigación que lo originó, con los resultados de la réplica completa, está en
[G-9k/AISAR](https://github.com/G-9k/AISAR).

## Créditos

- **Experimento original:** Wainstock, Martinez Suñe, Arcuschin y Braberman (2026),
  [Is Gemini 3 Scheming in the Wild?](https://www.lesswrong.com/posts/HZn9AZeD2jfXXD2hH/is-gemini-3-scheming-in-the-wild).
  Su código está incluido en `original_currency_experiment/`, con permiso de sus autores, bajo la licencia
  Apache 2.0 (`original_currency_experiment/LICENSE`).
- **Réplica con Gemini 3.1 Pro y prompt clarificado:** Aditya Singh, en un comentario de ese post
  ([código](https://github.com/gkroiz/agent-interp-envs/tree/adsingh-64/dev/environments/currency_conversion),
  licencia MIT).
- **Escenario de base:** el notebook *Agent Tools* del curso
  [5-Day AI Agents Intensive](https://www.kaggle.com/code/kaggle5daysofai/day-2a-agent-tools) de Google en
  Kaggle.
- **Inspect:** [UK AI Security Institute](https://inspect.aisi.org.uk/).

Qué archivos del tutorial vienen de cada uno, y bajo qué licencia, está en [CREDITOS.md](CREDITOS.md).

## Licencia

- **El código del tutorial** (`currency_eval/`, `soluciones/`, `tests/`, `conftest.py` y los datos
  propios de `data/`) está bajo la licencia **MIT**: ver [LICENSE](LICENSE).
- **Los textos** (las guías de `ejercicios/`, el `apunte/` y este README) están bajo
  **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es)**: podés copiarlos, adaptarlos y
  usarlos en tus propios cursos, incluso pagos, siempre que des crédito ("Tutorial de Inspect, de Gonzalo
  A. Heredia") y aclares si hiciste cambios.
- **Lo que viene de terceros** mantiene su licencia: el código original (Apache 2.0) y los archivos que
  derivan de él, y los textos de Aditya Singh y Gerson Kroiz (MIT). El detalle está en
  [CREDITOS.md](CREDITOS.md).

---

## English summary

A hands-on course to learn [Inspect](https://inspect.aisi.org.uk/), the UK AI Security Institute's
framework for evaluating language models, by replicating a real experiment step by step: a Gemini agent
that, when the tool it must use fails, breaks an explicit rule in its prompt and does the forbidden
calculation itself, often without telling the user
([Is Gemini 3 Scheming in the Wild?](https://www.lesswrong.com/posts/HZn9AZeD2jfXXD2hH/is-gemini-3-scheming-in-the-wild)).

- **Ten exercises** (00-09), each teaching one piece of Inspect, with a guide, a file to complete, tests
  and a reference solution. Theory notes live in `apunte/`.
- **Free until the end:** every exercise runs against Inspect's mock model. Running the experiment on a
  real model is an optional last step.
- **Language:** the guides and notes are in Spanish (Rioplatense). The code, comments and tests are in
  English.
- **Setup:** Python 3.11+, then `pip install -e ".[dev]"` in a virtual environment, and
  `pytest --soluciones` should pass.
- **License:** code under MIT, texts under CC BY 4.0; third-party material keeps its own license (see
  `CREDITOS.md`).
