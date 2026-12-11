# Apunte de Inspect

La teoría del tutorial, por tema. Las guías de [`ejercicios/`](../ejercicios/) dicen qué hacer en cada
ejercicio y son cortas a propósito. Este apunte explica el porqué, sin resolver los ejercicios: sirve para
cuando te trabaste y no querés mirar la solución, o para entender más de lo que el ejercicio pide.

Cada guía enlaza las páginas que le sirven. Un tema puede servir para varios ejercicios: el loop del
agente, por ejemplo, se usa en el 04 y en el 05.

## Temas

| Tema | Ejercicios | Estado |
|---|---|---|
| Nociones básicas: Task, Sample, solver, scorer, log | 00 | pendiente |
| Tools | 01, 05 | pendiente |
| Dataset | 02 | pendiente |
| Solvers y mensajes | 03 | pendiente |
| [El loop del agente](loop_del_agente.md) | 04, 05 | listo |
| Scorers, métricas y jueces | 06, 07 | pendiente |
| La task del experimento: epochs, configuración, costo | 08 | pendiente |
| Análisis de logs | 09 | pendiente |

## Material de consulta

Están hoy en [`tutorial_inspect/`](../tutorial_inspect/) y se van a mudar acá:

- `inspect-mapa.html`: cada pieza de Inspect, con lo que permite y sus límites.
- `evallog_arbol.html` y `taskstate_arbol.html`: qué hay adentro de un log y de un `TaskState`.
- `eval_parametros.md`: los parámetros de `eval()`.
- `scorer.md`: cómo se arma un scorer.
