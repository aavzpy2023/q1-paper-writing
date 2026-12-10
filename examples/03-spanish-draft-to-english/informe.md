# Informe de redacción: Resultados, del borrador en español al inglés

Pedido: *"Tengo los resultados en español, pásalos al inglés para una revista Q2."* Modo
`write`: el borrador es contenido, no redacción. El informe va en español porque es el idioma
en que escriben los autores; el manuscrito, en inglés, el de la revista.

## Qué se escribió
- `results_en.md`: Resultados en inglés, 58 palabras, escritos de nuevo a partir del plan y no
  traducidos frase por frase. Cada número sale de `study/` y es el mismo del borrador; solo
  cambió la coma decimal por el punto.
- `paper_idea.md`: creado con permiso de los autores, a partir del borrador.

## Lo que no pasó al inglés, y por qué
| Borrador | Decisión |
|---|---|
| "En los últimos años, la predicción de la solubilidad acuosa ha cobrado gran relevancia." | eliminado: es una frase de Introducción sin dato ni cita, no un resultado |
| "Esto demuestra que el modelo juega un papel crucial en la predicción." | eliminado: no dice nada que los números no digan |
| "el modelo no solo es preciso, sino también fiable" | **pasaje ambiguo**: ningún resultado define ni mide "fiable". Lectura elegida: se reportan los números del dominio de aplicabilidad y se omite "fiable". |
| "estos resultados sientan las bases para el diseño racional de nuevos fármacos" | eliminado: no hay validación prospectiva; sería una afirmación por encima de la evidencia |
| "con una diferencia significativa (p de Holm = 0,004; prueba de Wilcoxon)" | conservado: hay prueba y p. Se nombra la prueba completa (Wilcoxon signed-rank). |

## Términos
| Término original | Término en inglés | Fuente | Estado |
|---|---|---|---|
| bosque aleatorio | random forest | Breiman (2001), en `references.bib` | confirmado |
| partición por andamiajes | scaffold split | uso del campo | **por confirmar el tipo de scaffold** (Bemis–Murcko o genérico) |
| dominio de aplicabilidad | applicability domain | uso del campo (QSAR) | confirmado |
| unidades logarítmicas | log units | uso del campo | confirmado |

## Lint
- `borrador.md` (detectado: español): 4 bloqueantes y 6 de revisión (`lint_borrador.txt`):
  *cabe destacar*, *juega un papel crucial*, *sientan las bases*, *en este sentido*,
  *no solo… sino también*, y una cadena de conectores al inicio de frase.
- `results_en.md` (detectado: inglés): ningún hallazgo (`lint_results_en.txt`).

## Cambios en `paper_idea.md`
- Creado: pregunta, cinco afirmaciones con su evidencia y estado, objetivo, historia, términos
  con su forma original.
- Decisiones: una, con fecha y motivo (Resultados en inglés, por pedido de los autores).
- Preguntas abiertas: cuatro. La frase de contribución propuesta, el tipo de scaffold y qué hacer
  con las afirmaciones 4 y 5, que se omitieron del inglés por falta de evidencia. Pasan a
  "Contribución", "Términos" o "Decisiones" cuando los autores las resuelvan.

*Todos los datos de este ejemplo son ficticios; ver [`../study/`](../study/).*
