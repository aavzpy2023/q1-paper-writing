# Idea del paper: solubilidad acuosa con bosque aleatorio (estudio ficticio)

<!-- Creado por paper-writing con permiso de los autores, al redactar Resultados en inglés a partir
     de borrador.md. Lo que viene del borrador es de los autores; lo inferido está en "Preguntas abiertas". -->

## Pregunta y hueco
¿Mejora un modelo no lineal sobre huellas ECFP4 la predicción de logS frente a uno lineal con las
mismas huellas, y cuánto se degrada fuera del dominio de aplicabilidad?

## Contribución
(pendiente de confirmar: ver Preguntas abiertas)

## Afirmaciones
| # | Afirmación | Evidencia | Estado |
|---|---|---|---|
| 1 | El bosque aleatorio supera a la regresión ridge con particiones por scaffold | `study/model_metrics.csv`, `study/paired_tests.csv` (p de Holm = 0,004) | sostenida |
| 2 | Las particiones aleatorias dan puntuaciones más altas a ambos modelos | `study/model_metrics.csv` | sostenida |
| 3 | El error se duplica fuera del dominio de aplicabilidad | `study/applicability_domain.csv` (RMSE 1,62 frente a 0,78) | sostenida |
| 4 | "El modelo es fiable" | ninguna: el borrador no define fiabilidad | sin evidencia; omitida en `results_en.md` (ver Preguntas abiertas) |
| 5 | "Sienta las bases para el diseño racional de fármacos" | ninguna: no hay prueba prospectiva | sin evidencia; omitida en `results_en.md` (ver Preguntas abiertas) |

## Objetivo
- Revista: no elegida; en inglés
- Cuartil: Q2 (declarado por los autores)
- Tipo de artículo: artículo de investigación

## Historia
1. Introducción: el riesgo de sobrestimar modelos de solubilidad evaluados con particiones aleatorias.
2. Métodos: ECFP4, bosque aleatorio y ridge, validación cruzada anidada con particiones por scaffold y aleatorias.
3. Resultados: la ventaja del bosque y su caída fuera del dominio.
4. Discusión: qué estimación usar para series químicas nuevas.

## Términos
| Concepto | Término usado | Término original | No |
|---|---|---|---|
| modelo | random forest | bosque aleatorio | random-forest model, RF model |
| partición | scaffold split | partición por andamiajes | scaffold partition, framework split |
| partición | random split | partición aleatoria | random partition |
| dominio | applicability domain | dominio de aplicabilidad | domain of applicability |
| unidad de error | log units | unidades logarítmicas | logarithmic units |

## Decisiones
- 2026-12-10: Resultados redactados en inglés a partir de `borrador.md`, para una revista en inglés. Motivo: pedido de los autores.

## Preguntas abiertas
- **Contribución propuesta** (inferida, por confirmar): "Con las mismas huellas, un modelo no lineal gana 0,13 de R² a uno lineal en particiones por scaffold, y su error se duplica fuera del dominio de aplicabilidad."
- **Afirmación 4, "fiable"** (por decidir): ningún resultado la mide. ¿Se elimina, o se define con una medida concreta (por ejemplo, la estabilidad del R² entre pliegues)?
- **Afirmación 5, diseño racional de fármacos** (por decidir): sin validación prospectiva no tiene evidencia. ¿Se elimina, o pasa a la Discusión como el experimento concreto que la pondría a prueba?
- **Tipo de scaffold** (por confirmar): ¿la partición usó scaffolds de Bemis–Murcko o scaffolds genéricos? Decide el término exacto en Métodos ("Bemis–Murcko scaffold split" o "generic scaffold split").
