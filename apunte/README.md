# Apunte de Inspect

La teoría del tutorial, por tema. Las guías de [`ejercicios/`](../ejercicios/) dicen qué hacer en cada
ejercicio y son cortas a propósito. Este apunte explica el porqué, sin resolver los ejercicios: sirve para
cuando te trabaste y no querés mirar la solución, o para entender más de lo que el ejercicio pide.

Cada guía enlaza las páginas que le sirven. Un tema puede servir para varios ejercicios: el loop del
agente, por ejemplo, se usa en el 04 y en el 05.

## Temas

| Tema | Ejercicios | Estado |
|---|---|---|
| [Nociones básicas](nociones_basicas.md): Task, Sample, `eval()`, el log | 00 | listo |
| [Tools](tools.md) | 01, 05 | listo |
| [Dataset](dataset.md) | 02 | listo |
| [Solvers y mensajes](solvers_y_mensajes.md) | 03 | listo |
| [El loop del agente](loop_del_agente.md) | 04, 05 | listo |
| [Scorers, métricas y jueces](scorers_y_jueces.md) | 06, 07 | listo |
| [La task del experimento](task_del_experimento.md): parámetros, epochs, configuración, costo | 08 | listo |
| [Análisis de logs](analisis_de_logs.md): leer logs, pandas, intervalos de confianza | 09 | listo |

## Material de consulta

Páginas de referencia, para consultar en cualquier momento. Las `.html` se abren en el navegador.

- [`inspect-mapa.html`](inspect-mapa.html): cada pieza de Inspect, con lo que permite y sus límites.
- [`evallog_arbol.html`](evallog_arbol.html) y [`taskstate_arbol.html`](taskstate_arbol.html): qué hay
  adentro de un log y de un `TaskState`.
- [`eval_parametros.md`](eval_parametros.md): los parámetros de `eval()`.
- [`scorer.md`](scorer.md): cómo se arma un scorer.
