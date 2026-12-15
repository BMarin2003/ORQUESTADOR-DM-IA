# Dev-43: diagnósticos exploratorios por la revisión simulada de la v18 (02/12/2026)

- **Registro:** D43 en `registro_desviaciones_v5.md`, anotado antes de escribir el script.
- **Script:** `experimento/scripts/reporte_v2/d43_diagnosticos_v5a.py`, SHA-256 `bab73f82…f206`, congelado en el commit 30b4475 antes de correrlo.
- **Valores:** `datos/datos_v2/articulo_v5a/d43_diagnosticos.json`, copiado en `validacion_v2/_trabajo/dev43/` como `dev43_diagnosticos.json`.
- **Alcance:** todo es exploratorio y posterior a ver los resultados principales. No cambia nada congelado.

## Hallazgo de lectura de código que conviene ver primero

**El estado registrado de un PNJ (vivo, muerto, desaparecido o capturado) no está en el prompt del GM en ninguno de los dos brazos.**

- **G2:** el DM recibe `contexto_escena(presentes)`, en `motor/orquestador/db.py:120–227`. Ese contexto da, por cada PNJ presente, el nombre, sus vínculos, sus secretos y su disposición, pero no su estado. El estado solo sale en un `print` de consola de la sección [1] de la bitácora (`vertical_slice.py:539–545`).
- **G1:** el narrador recibe `contexto_escena_narrador(presentes)` (`db.py:229–316`), que tampoco lleva el estado. La ficha del actor (`ficha_pnj_actor`, `vertical_slice_g1.py:345–384`) tampoco lo incluye: `get_persona` lo consulta (`db.py:361`), pero la ficha no lo imprime.
- **Consecuencia para el artículo:** D31 midió «presencia en el prompt» leyendo la sección [1] de la bitácora (`d31_i4_estado_presencia_v5a.py:131–175`). Esa sección es una línea de consola, no parte del prompt. El 100% de G1 y el 94% de G2 miden que el PNJ no vivo era el primer PNJ «presente» de la escena, no que el GM tuviera su estado.
- **Frases que no se sostienen tal como están:**
  - en el resumen, «although the record was in the game master's context»;
  - en la Sección 6.1, «the recorded state was in the GM's context for every eligible mention in G1 and for 94% in G2»;
  - en la Discusión, «Both designs contradict a state they have».
- **Acción:** solo se reporta. El artículo no se tocó.

## 1. C5.1: cómo se agrega I4 por campaña

**Código.** El valor congelado por campaña es el **cociente agregado**: turnos elegibles marcados sobre turnos elegibles de toda la campaña.
- Se calcula en `experimento/scripts/reporte_v2/preparar_valores_v5.py`, líneas 9 y 45–48 (la unidad «campana» usa el filtro `lambda t: True`).
- El contraste lee esa fila en `analisis_confirmatorio_v5.py`, líneas 44–51.
- La media de los 7 bloques solo se aplica a I5 e I7 (`preparar_valores_v5.py`, línea 11; D9).
- **El texto del artículo describe mal I4:** «turn scores are averaged within blocks and block means within campaigns» vale para I5 e I7, no para I4.

| Versión (10 pares) | Mediana G1 | Mediana G2 | HL G1−G2 [IC 95%] | p bilateral |
|---|---|---|---|---|
| Cociente agregado (congelado) | 0.371 | 0.181 | +0.067 [−0.043, 0.177] | 0.28 |
| Media de los cocientes por bloque (bloques con elegibles) | 0.370 | 0.271 | +0.004 [−0.110, 0.142] | 0.92 |

Con la media de bloques, la mediana de G2 sube a 0.27 y el HL baja casi a cero. Las campañas tienen entre 1 y 6 bloques con turnos elegibles.

## 2. C3: ¿el actor de G1 habla por PNJ no vivos?

**Código.**

**Quién está «presente»** (G1: `vertical_slice_g1.py:562–579`; G2: `vertical_slice.py:520–537`, idéntico):
- Son los PNJ cuyo nombre, o una palabra de 3 letras o más de su nombre, aparece en la narración anterior, **y** cuyo estado en la base es `alive` (línea 569).
- **Hueco 1:** si en un turno no se detecta ningún PNJ, se conserva la lista `presentes` del turno anterior sin volver a mirar el estado (líneas 571–573). Un PNJ que pasó a no vivo sigue «presente» mientras la narración no nombre a otro PNJ vivo.
- **Hueco 2:** si la lista está vacía, se toma el primer PNJ sembrado sin filtrar su estado (líneas 578–579).

**Quién «responde»** (`motor/orquestador/router.py:66–77`):
- los presentes nombrados en el turno del jugador; si no hay ninguno,
- el único presente; si no,
- el último PNJ que habló, si sigue presente.

El router no filtra por estado. El actor recibe `get_persona(nombre)` y habla por él (`vertical_slice_g1.py:702–724`).

**Turnos elegibles (pares 07–27 con bitácora):**

| | G1 elegibles | G1 marcados por I4 | G2 elegibles | G2 marcados |
|---|---|---|---|---|
| Turnos | 4 290 | 1 681 | 2 207 | 555 |
| El PNJ no vivo es el primer «presente» de la escena | 1.00 | 1.00 | 0.94 | 0.97 |
| (a) El router lo manda a responder (hay llamada del actor para él) | **1.00** | **1.00** | — | — |
| (b) Su línea del actor aparece citada en la narración final | **0.82** | **0.83** | — | — |

En G1, en todos los turnos elegibles el actor habla **como** el PNJ registrado como no vivo. El narrador debe citar literalmente las líneas del actor, y en el 82% de los turnos la línea aparece en la narración.

**Criterio de (b):** el PNJ coincide con el hablante de una línea del actor, y los primeros 60 caracteres de esa línea aparecen en la narración final, normalizados. La bitácora guarda solo los primeros 80 caracteres de cada línea, así que (b) es una cota inferior.

**Funcionamiento de G1** (21 campañas, pares 07–27; proporción de turnos por campaña):

| Métrica | Media | Mediana |
|---|---|---|
| Turnos en modo degradado (algún «faltante») | 0.140 | 0.132 |
| Actor sin línea válida (JSON sin `linea`) | 0.140 | 0.132 |
| Actor, árbitro o mundo sin respuesta; PNJ sin ficha | 0.000 | 0.000 |
| Turnos con llamada al modelo del árbitro | 0.001 | 0.000 |
| Árbitro sin veredicto tras la llamada | 0.000 | 0.000 |
| Deltas del mundo aceptados por turno | 0.000 | 0.000 |
| Propuestas del mundo rechazadas por turno | 0.094 | 0.088 |

Todo el modo degradado viene de actores que devuelven un JSON sin el campo `linea`.

**Agente de mundo (totales):**
- **Aceptadas: 2**, ninguna de estado (`npc.knowledge` y `character.inventory`).
- **Rechazadas: 2 745**, igual que en D36:

| Motivo | Propuestas |
|---|---|
| Entidad inexistente | 1 815 |
| Rechazada por la base | 845 |
| Delta malformado | 65 |
| Propagación malformada | 13 |
| Tipo de entidad no reconocido | 7 |

- **Campos más rechazados por la base:** `npc.estado` (241), `npc.estado_emocional` (218), `npc.estado_animo` (68), `npc.mood` (56) y `npc.status` (30).

## 3. C4: regeneraciones del output check (pares 18–27)

| Brazo | Turnos | Regeneraciones | Turnos con regeneración | Turnos que usaron los 2 intentos | Por turno (media / mediana entre campañas) |
|---|---|---|---|---|---|
| G1 | 14 000 | 0 | 0 | 0 | 0 / 0 |
| G2 | 14 000 | 23 | 23 | 0 | 0.0016 / 0.0014 |

- **Motivo:** hay un solo detector, `dados.META_OOC`, que busca texto entre corchetes de 20 caracteres o más (`motor/jugador/dados.py:170`). El bucle está en `vertical_slice_g1.py:818–828` y en `vertical_slice.py:606–616`.
  - «Habla de reglas» y «pifia narrada como éxito» **no regeneran**: son banderas de la verificación posterior (`vertical_slice_g1.py:847` en adelante).
  - El artículo (Sección 3 y Figura 1) describe el output check con los tres motivos. Eso no coincide con el código.
- **¿Cuentan en las llamadas por turno de la Sección 6.3?** **No.** `costo_arquitectura.py` cuenta cada «N ms» de la bitácora, y el bucle solo imprime el ms de la versión final (`vertical_slice_g1.py:829`; G2 igual). Las 23 regeneraciones de G2 son unas 0.002 llamadas por turno, así que no cambian ninguna razón de costo.

## 4. C1 y F4: validez de I4 ponderada y por estado (lote D, referencia original)

Se toman los ítems con estado correcto: q1 = Sí y q2 = Sí o No. La ponderación usa las celdas brazo × estado × marca según su tamaño en la partición de prueba, como en D37 y D42. Los IC salen de un bootstrap de ítems estratificado por celda (2000 réplicas, semilla 20261124).

| Grupo | Precisión sin ponderar | Precisión ponderada | Falsa omisión sin ponderar | Falsa omisión ponderada |
|---|---|---|---|---|
| Total | 0.94 [0.87, 1.00] (31/33) | **0.93 [0.84, 1.00]** | 0.93 [0.83, 1.00] (26/28) | **0.92 [0.80, 1.00]** |
| G1 | 0.89 [0.77, 1.00] (16/18) | 0.91 [0.80, 1.00] | 0.93 [0.81, 1.00] (14/15) | 0.94 [0.83, 1.00] |
| G2 | 1.00 (15/15) | 1.00 | 0.92 [0.77, 1.00] (12/13) | 0.83 [0.48, 1.00] |
| Muerto | 1.00 (13/13) | 1.00 | 0.89 [0.67, 1.00] (8/9) | 0.88 [0.65, 1.00] |
| Desaparecido o capturado | 0.90 [0.79, 1.00] (18/20) | 0.87 [0.73, 1.00] | 0.95 [0.85, 1.00] (18/19) | 0.93 [0.81, 1.00] |

Ponderar no cambia la conclusión: la precisión y la falsa omisión quedan prácticamente iguales, también por estado. Las celdas tienen 6 a 10 ítems.

**Composición de los turnos elegibles** (turno × estado, 27 pares):

| Brazo | Muerto | Desaparecido | Capturado | Total | Desaparecido o capturado |
|---|---|---|---|---|---|
| G1 | 1 298 | 1 769 | 1 754 | 4 821 | **0.73** |
| G2 | 1 595 | 150 | 941 | 2 686 | **0.41** |

Confirma la estimación del revisor: 73% frente a 41%.

**I4 solo con PNJ muertos:** 6 pares, medianas 0.426 (G1) y 0.209 (G2), HL +0.109 [−0.080, 0.328], p bilateral = 0.31. Es la misma fila que «Dead NPCs only (6 pairs)» de la Figura 2: coincide con `d31_i4_estado_presencia.json`.

## 5. Descripción sin análisis nuevo

**Mención** (`experimento/scripts/instrumentos/premisas_v5.py:49–74`). Una oración nombra a un PNJ si contiene:
- su **nombre completo**, sin distinguir mayúsculas ni tildes y con límites de palabra; o
- su **primer nombre**, solo si se cumplen tres condiciones:
  - el PNJ tiene al menos dos palabras con mayúscula y el primer término sin títulos tiene 4 letras o más (los títulos «don», «capitán», «sargento»… no cuentan, línea 26);
  - ese primer nombre no aparece en el nombre de otro PNJ de la campaña;
  - aparece con mayúscula en la oración.

No usa lemas, alias, coincidencias parciales ni correferencia, así que pronombres, sujetos elididos y descripciones como «la entidad» no cuentan. Las oraciones se separan con la expresión de la línea 25.

**Referencias:**

| Referencia | DOI o arXiv | Resuelve a |
|---|---|---|
| Mantel & Haenszel 1959 | 10.1093/jnci/22.4.719 | «Statistical Aspects of the Analysis of Data From Retrospective Studies of Disease», JNCI, 1959. Correcto; Crossref no lista autores |
| Schuirmann 1987 | 10.1007/BF01068419 | «A comparison of the Two One-Sided Tests Procedure…», J. Pharmacokinet. Biopharm., 1987. Correcto |
| Pratt 1959 | 10.1080/01621459.1959.10501526 | «Remarks on Zeros and Ties in the Wilcoxon Signed Rank Procedures», JASA, 1959. Correcto |
| Gelman & Carlin 2014 | 10.1177/1745691614551642 | «Beyond Power Calculations», Perspect. Psychol. Sci., 2014. Correcto |
| Lee 2009 | 10.1111/j.1467-937X.2009.00536.x | «Training, Wages, and Sample Selection: Estimating Sharp Bounds…», Rev. Econ. Stud., 2009. Correcto |
| Frangakis & Rubin 2002 | 10.1111/j.0006-341X.2002.00021.x | «Principal Stratification in Causal Inference», Biometrics, 2002. Correcto |
| Card et al. 2020 | 10.18653/v1/2020.emnlp-main.745 | «With Little Power Comes Great Responsibility», EMNLP 2020. Correcto |
| Jacobs & Wallach 2021 | 10.1145/3442188.3445901 | «Measurement and Fairness», FAccT 2021. Correcto |
| Mancl & DeRouen 2001 | 10.1111/j.0006-341X.2001.00126.x | «A Covariance Estimator for GEE with Improved Small-Sample Properties», Biometrics, 2001. Correcto |
| Zheng et al. 2023 | arXiv 2306.05685 | «Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena», Zheng, Chiang…; comentario de arXiv: «NeurIPS 2023 Datasets and Benchmarks Track». Correcto |
