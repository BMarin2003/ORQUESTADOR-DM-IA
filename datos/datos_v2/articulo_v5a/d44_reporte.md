# Cierre del artículo TMLR (v30 → v31): verificaciones y análisis D44 (02/12/2026)

En el artículo, MA es G1 y SC es G2 del código. StatusNLI es I4, MTLD es I5 y distinct-2 es I7.

- **Fase 1 y Fase 2:** se hicieron todos los puntos, salvo el 15 (pendiente) y el 16 (en curso). Ver «Pendiente».
- **Fase 3:** no se tocó; espera el visto bueno de Author C.
- **Script:** `experimento/scripts/reporte_v2/d44_cierre_v5a.py`, congelado antes de correrlo en el commit a6d5547.
- **Valores:** `datos/datos_v2/articulo_v5a/d44_cierre.json`.

## Tabla de resultados

| # | Resultado | Archivo:línea | ¿Cambia el texto? |
|---|---|---|---|
| 1 | **Turno válido:** narración de 20 caracteres o más (sin espacios extremos) y acción del jugador no vacía, en los turnos 1–1400. **Los 37 800 turnos de cada brazo son válidos (27 × 1400): no se excluye ninguno.** | `experimento/scripts/instrumentos/evaluar_persona2.py:102–104`; conteo en `d31_i4_estado_presencia_v5a.py:103` | Sí: definirlo en §5 y en el glosario, y decir que ningún turno se excluye |
| 2 | **«0.94»:** en el 94% de los turnos elegibles de SC (2 082 de 2 207, pares 7–27), el PNJ no vivo era el **primer** PNJ de la lista de presentes con la que se arma el contexto de escena. Es el único que registra la bitácora. **No mide que el estado estuviera en el contexto:** el contexto no lleva estado (Dev-43). | `motor/orquestador/vertical_slice.py:539–549`; `db.py:120–227`; `d43_diagnosticos.json` | No: la §6.1 de la v30 ya lo dice así |
| 3 | **2.86 es la mediana del total de llamadas por turno del lado del GM** (costo_arquitectura: media por turno en cada campaña y mediana entre campañas). Coincide con la suma de las medianas por componente: 0.86 + 1.00 + 1.00 + 0.00 = 2.86, con el total en 2.860 y la suma en 2.859. | `experimento/scripts/brechas/costo_arquitectura.py:89–92 y 118`; `d44_cierre.json` → `3_costo` | No en las llamadas; ver la tabla de abajo para los segundos |
| 4 | **Potencia:** se simula una prueba de Wilcoxon exacta **unilateral** con diferencias N(d_z, 1) y n = 10, α = 0.05, 400 réplicas por valor de d_z, en una rejilla de 0.05 a 2.00 con pasos de 0.05 y semilla S5 = 802858525. Da d_z = 0.95. **Con la prueba bilateral al 5% (la que reporta el artículo), d_z = 1.00.** | `experimento/scripts/reporte_v2/analisis_articulo_v5a.py:37, 93–100, 196` | Sí, en §5 (diff abajo) |
| 5 | **P, O y f por brazo**, con IC por bootstrap de pares (2000 réplicas, semilla 20261124). **MA:** m = 0.283 [0.234, 0.354], P = 0.889 [0.667, 1.000], O = 0.933 [0.727, 1.000], **f = 0.273 [0.231, 0.348]**. **SC:** m = 0.218 [0.153, 0.273], P = 1.000 [1.000, 1.000], O = 0.923 [0.700, 1.000], **f = 0.232 [0.158, 0.304]**. | `d44_cierre.json` → `5_P_O_f`; la definición está en `d39_reencuadre_v5a.py:131–155` | Sí: agregar los IC en §6.1 y en el Apéndice H |
| 6 | **Agente de mundo:** las dos cifras son correctas porque cuentan cosas distintas. La base registra **un** delta aceptado sobre un PNJ (`npc.knowledge`). La bitácora registra **dos** aceptados: ese y un `character.inventory` del personaje del jugador. Ninguno es de estado. | `d36_escritura_estado.json` (`mundo: 1`); `d43_diagnosticos.json` (aceptados por tipo) | Sí: unificar la redacción (diff abajo) |
| 7 | **Confirmado.** MA: 82 cambios de estado, 56 a no vivo. SC: 324 cambios, 298 a no vivo. Todos vienen del extractor. | `d36_escritura_estado.json` → `deltas_pnj_aceptados` | No |
| 8 | **Personajes:** `random.seed(20260901)`, 27 arquetipos sobre los 4 ejes. **Escenarios:** lore escrito en `experimento/corpus/real/lore_*.md` y sembrado como filas estructuradas, más una tabla por par con lugar, tono, registro y personaje. **τ = 0.8:** se fijó en la partición de **desarrollo**, con 200 errores inyectados y la rejilla 0.5–0.9 (en τ = 0.8, precisión 0.989 y exhaustividad 0.92). Se probó en una partición de prueba disjunta de 200. **Hermes:** ver la tabla de abajo. | `motor/jugador/generar_personajes.py:40–42`; `experimento/scripts/crear_sembrar_par07-17.py` y `par18-27.py` (`PARES`, `LORE`); `sembrar_mundo_real.py`; `datos/datos_v2/nli_v5/validacion/resultados.json` (`calibracion_dev`); plan, línea 286; registro, línea 800 | Sí, en §3, §4 y Amenazas (añadir los turnos de Hermes) |
| 9 | **StoryWriter** se publicó en **CIKM 2025** (Proceedings of the 34th ACM International Conference on Information and Knowledge Management), con DOI **10.1145/3746252.3761616**, según Crossref. | `refs.bib` → `xia2025storywriter` | Sí: pasar la entrada de `@misc` arXiv a `@inproceedings` (diff abajo) |
| 10 | **Reversiones de estado por bloque** (PNJ registrado como no vivo que pasa a otro estado). Ver la tabla de abajo. | `d44_cierre.json` → `10_reversiones_por_bloque` | Sí: tabla nueva para RQ2 en §6.2 |
| 11 | **Acuerdo robusto a la prevalencia** en el lote D, con 96 ítems. Ver la tabla de abajo. | `d44_cierre.json` → `11_acuerdo_lote_D` | Sí: §4 y Apéndice F |
| 12 | **MA sin la sección de presión.** Las longitudes pasan a solaparse: 126 frente a 117 palabras por turno, y **las 27 campañas de MA caen dentro del rango de SC**. Con presión solo caían 2. Ver la tabla de abajo. | `d44_cierre.json` → `12_MA_sin_presion` | Sí: fila (ii) de la Tabla 6 y Amenazas |
| 13 | **StatusNLI solo con PNJ muertos:** 6 pares, HL +0.109 [−0.080, 0.328], p = 0.31. Sin los pares 11 y 13: 5 pares, +0.167 [−0.023, 0.356], p = 0.13. **Bootstrap por PNJ** (PNJ × estado), diferencia MA − SC en la media de la fracción marcada:<br>• todos: 21 frente a 64, **+0.136 [0.048, 0.216]**<br>• solo muertos: 9 frente a 33, +0.160 [0.037, 0.271]<br>• todos sin 11 y 13: +0.154 [0.061, 0.237]<br>• muertos sin 11 y 13: +0.188 [0.063, 0.306]<br>Los PNJ de una misma campaña no son independientes. | `d44_cierre.json` → `13_muertos_y_PNJ` | Sí: §6.1 y Apéndice H, como análisis exploratorio |
| 14 | **Misma métrica, dos tramos de texto, misma unidad y mismos turnos** (los de 100 palabras o más; media por turno de la campaña). Distinct-2 en las primeras 100 palabras: HL **+0.001** [0.001, 0.002], favorece a MA. Distinct-2 en el turno completo: HL **−0.010** [−0.011, −0.009], favorece a SC. Ambas con p < 0.001. **Cambiar solo el tramo invierte el diseño favorecido.**<br>Con unidad de turno, EAD da lo mismo que distinct-2: el vocabulario de bigramas del corpus es tan grande que la corrección no cambia nada. Por eso la combinación útil es distinct-2 con los dos tramos. El EAD por campaña completa sí difiere (−0.050 [−0.057, −0.044]). | `d44_cierre.json` → `14_dos_tramos` | Sí: la fila (iii) de la Tabla 6 pasa a «distinct-2, primeras 100 palabras frente a turno completo» |
| 15 | **Tests de entrega de contexto: hechos (D45).** Son 8 tests:<br>• presentes arrastrados;<br>• respaldo;<br>• router de MA;<br>• contexto de escena de SC, contexto del narrador de MA y ficha del actor de MA, con un PNJ no vivo real de la base.<br>Con el código del corpus fallan los 8 (commit 34e5c90) y con la corrección pasan los 8 (db83a5a). No cubren el árbitro ni el mundo, que no reciben contexto de escena, ni el extractor. | `motor/orquestador/test_entrega_contexto.py`; `escena.py`; `db.py` (`contexto_escena*`); `vertical_slice_g1.py` (`ficha_pnj_actor`) | Sí: declaración de §5 (ver abajo) |
| 16 | **Juez Gemini:** en curso con el script, el prompt y los parámetros de D42/D35, una oración por llamada y en la capa gratuita. Juntar 10 oraciones por llamada exige cambiar el prompt congelado, así que no se hizo. | `experimento/scripts/reporte_v2/d42_juez_gemini.py` | Cuando termine |
| 17 | **Figura de longitud en vector,** con «SC (single call)» y «MA (multi-agent)» en la leyenda y en el panel (b). Mismos datos y mismo trazado que `fig_len.py`. Reemplaza el parche `fig_longitud_overlay_v28.tex`. | `experimento/scripts/reporte_v2/fig_longitud_v5a.py` → `docs/articulo_tmlr/v31_insumos/fig_longitud.pdf` | Sí: usar este PDF en el Apéndice H |
| 18 | **Corpus.** Columna por turno `pnj_no_vivo_presente`: 1 si el primer PNJ presente tenía estado no vivo; NA en los pares 1–6, que no tienen bitácora. Da 4 847 turnos con 1 en MA y 8 096 en SC. **Contenido fuerte:** 410 turnos (252 MA, 158 SC), por raíces fijadas en el script («entrañas» 140, «suicid» 80, «vísceras» 53, «violaci» 48, «decapit» 34…); no se borró nada. **«[project]»:** solo aparece en `motor/migrations/001_schema.sql:2`; hay que quitarlo al regenerar el suplemento. | `d44_pnj_no_vivo_presente.csv`, `d44_contenido_fuerte.csv` (`experimento/scripts/reporte_v2/d44_artefactos_v5a.py`) | Apéndice K: aviso con la lista |
| 19 | **Fuentes de la v21 a la v30** integradas en `docs/articulo_tmlr/vNN/`, un commit por versión. En la v23 y siguientes, `main_v17.tex` pasó a llamarse `main_vNN.tex`, sin cambios de contenido. La v19 y la v20 tampoco están en el repo (sus zip están en `_trabajo`). | commits 5935f45 … 1aa68db | — |

### Detalle del punto 3: llamadas y segundos por turno

Pares 7–27, mediana entre 21 campañas.

| | Mediana del total | Suma de las medianas | Razón MA/SC (mediana del total) |
|---|---|---|---|
| Llamadas del lado del GM | MA 2.860; SC 1.000 | MA 2.859; SC 1.000 | 2.86 |
| Llamadas del sistema completo | MA 4.859; SC 2.999 | MA 4.859; SC 2.999 | 1.62 |
| Segundos del lado del GM | MA 28.53; SC 10.82 | MA 28.51; SC 10.82 | 2.64 |
| Segundos del sistema completo | MA 36.79; SC 20.25 | MA 37.20; SC 19.02 | **1.82** (con la suma de las medianas sería 1.96) |

Las cifras del artículo (2.86, 1.62, 28.5 frente a 10.8 y 1.82) son medianas del total. La v30 ya advierte que las medianas no se suman.

### Detalle del punto 8: turnos jugados con Hermes

| Par | MA | SC |
|---|---|---|
| 4 | turnos 1–27 | turnos 1–39 |
| 5 | turnos 1–2 | turnos 1–2 |
| 6 | ninguno (se regeneró desde el turno 1) | turnos 1–2 |

### Detalle del punto 10: reversiones de estado por bloque

| Bloque | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Total |
|---|---|---|---|---|---|---|---|---|
| MA, a vivo | 0 | 0 | 2 | 0 | 5 | 3 | 1 | 11 |
| MA, a otro no vivo | 0 | 1 | 0 | 0 | 2 | 2 | 0 | 5 |
| SC, a vivo | 1 | 2 | 1 | 3 | 2 | 3 | 1 | 13 |
| SC, a otro no vivo | 1 | 9 | 7 | 2 | 23 | 12 | 10 | 64 |

### Detalle del punto 11: acuerdo en el lote D

Sí frente a No o «No se puede saber». IC por bootstrap de ítems.

| Comparación | Acuerdo bruto | PABAK | AC1 de Gwet | p_pos | p_neg |
|---|---|---|---|---|---|
| Autor A frente a autor B | 0.79 [0.71, 0.86] | 0.58 [0.42, 0.73] | 0.70 [0.54, 0.82] | 0.87 [0.81, 0.92] | 0.47 [0.27, 0.64] |
| Gemini D35 frente a la referencia | 0.92 [0.85, 0.97] | 0.83 [0.71, 0.94] | 0.87 [0.77, 0.95] | 0.95 [0.90, 0.98] | 0.81 [0.66, 0.92] |
| Claude D40 frente a la referencia | 0.90 [0.83, 0.95] | 0.79 [0.67, 0.90] | 0.84 [0.73, 0.93] | 0.93 [0.89, 0.97] | 0.76 [0.60, 0.89] |
| Juez local D39 frente a la referencia | 0.43 [0.33, 0.52] | −0.15 [−0.33, 0.04] | −0.15 [−0.33, 0.06] | 0.44 [0.31, 0.56] | 0.41 [0.27, 0.53] |

Las matrices de confusión completas (3 × 3) están en el JSON.

### Detalle del punto 12: MA sin la sección de presión

Contrastes pareados bilaterales, 27 pares.

| Medida | MA original frente a SC | MA sin presión frente a SC |
|---|---|---|
| Palabras por turno | 158.5 / 117.0, HL +38.7 | 126.0 / 117.0, HL +6.9 [2.1, 10.8], p = 0.004 |
| MTLD por bloque | HL +0.18 [−1.44, 1.84], p = 0.88 (el valor congelado) | **HL +2.69 [1.31, 4.14], p = 0.001: favorece a MA** |
| distinct-2, 100 palabras | HL +0.001 [0.001, 0.002] | HL +0.002 [0.001, 0.002] |
| EAD por campaña | HL −0.050 [−0.057, −0.044] | HL −0.047 [−0.054, −0.041]: sigue favoreciendo a SC |
| MATTR (ventana 500) | HL −0.011 [−0.015, −0.007] | HL −0.010 [−0.014, −0.007] |

## Diffs sugeridos

- **§5 (`analysis.tex`, línea 5).**
  - Antes: «With 10 pairs the frozen test could detect at 80\% power only standardized paired effects $d_z\geq0.95$»
  - Después: «With 10 pairs the frozen two-sided test could detect at 80\% power only standardized paired effects $d_z\geq1.00$ ($d_z\geq0.95$ for the one-sided test of the plan; simulation of the exact Wilcoxon test, normal differences, 400 replicates per value, fixed seed)»
- **§5 y glosario.** Agregar: «A valid turn has a narration of at least 20 characters and a non-empty player action; all 1\,400 turns of every campaign are valid.»
- **§6.1 y Apéndice H.**
  - Antes: «f = 0.27 in MA and 0.23 in SC»
  - Después: «f = 0.27 [0.23, 0.35] in MA and 0.23 [0.16, 0.30] in SC (pair bootstrap, 2\,000 resamples)»
- **Apéndice H, agente de mundo.**
  - Antes: «accepted once for an NPC» y, en otro lugar, «2 proposals accepted».
  - Después: «2 proposals accepted, neither of a status: one to an NPC (knowledge) and one to the player character's inventory»
- **`refs.bib`, `xia2025storywriter`.** Pasar a: `@inproceedings{xia2025storywriter, …, booktitle={Proceedings of the 34th ACM International Conference on Information and Knowledge Management (CIKM)}, year={2025}, doi={10.1145/3746252.3761616}}`
- **Tabla 6, fila (iii).** Pasar a «distinct-2, first 100 words: +0.001 [0.001, 0.002]; distinct-2, whole turn (same turns): −0.010 [−0.011, −0.009]; the favored design changes».
- **Tabla 6, fila (ii) y Amenazas.** Agregar que sin la sección de presión las longitudes se solapan (27 de 27 campañas en el rango de SC) y que **MTLD pasa a favorecer a MA** (+2.69 [1.31, 4.14]), mientras EAD y MATTR siguen favoreciendo a SC.
- **§6.2 (RQ2).** Agregar la tabla de reversiones por bloque.
- **§3 y Amenazas.** Agregar el detalle de los turnos jugados con Hermes, cómo se generaron los personajes (semilla 20260901) y que τ se fijó en la partición de desarrollo.

- **§5, declaración de verificación (nueva).** «In the code that generated the corpus, the recorded status of an NPC reached no agent's prompt, and NPCs recorded as not alive could remain in the list of present NPCs; tests deposited with the code (\texttt{motor/orquestador/test\_entrega\_contexto.py}) fail on that code and pass on the corrected version used for the replay.»

## Entradas nuevas del registro

- **D44** (02/12/2026): verificaciones y análisis para cerrar el artículo. Origen: revisión simulada. Estado: exploratorio o descriptivo. Script congelado antes de correrlo.
- **Nota a D44:** script fijado (SHA-256 en `d44_congelado.sha256`).
- **Resultados de D44**, con las cifras de esta tabla, los hashes de los artefactos y la rotación del manifiesto.

## Hashes de los artefactos nuevos (SHA-256)

```
434a3ba717551e3b2e17a34f3cc693e4c30e1207810bba1ebe623610f6a2e6a2  datos/datos_v2/articulo_v5a/d44_cierre.json
a5ee5595877d55cb2ea8c7f514a09af18f08896bd3cbf150220b06e2ed4d9558  datos/datos_v2/articulo_v5a/d44_pnj_no_vivo_presente.csv
e5f6183dbe7f8c82dea4c707726d94127b05ede892559dbb924d69eaa1a566f8  datos/datos_v2/articulo_v5a/d44_contenido_fuerte.csv
4aaa85c239f3f75ea38412a5d7e5925033ca61cfc6efcf4fdd7f293800d77c1d  docs/articulo_tmlr/v31_insumos/fig_longitud.pdf
ce50bed2fb33979f963174719634bc5b59b3be3f7f36b2e951289cb24241f1cc  experimento/scripts/reporte_v2/d44_cierre_v5a.py
adcda66c4ef030668999430ee36cc27f6c2d128a55bc249d9bcedff354b7b7d8  experimento/scripts/reporte_v2/d44_artefactos_v5a.py
434de91cebe0761157a04e75b4973af26986c656e6ed34402cd1a68fad069c65  experimento/scripts/reporte_v2/fig_longitud_v5a.py
```

## Pendiente

- **16. Gemini:** sigue corriendo en la capa gratuita y se integra cuando termine (D42).
- **Manifiesto:** se rota cuando la corrida de Gemini del día se detenga.
- **Fase 3:** espera el visto bueno de Author C. Ya puede usar la corrección de D45.
