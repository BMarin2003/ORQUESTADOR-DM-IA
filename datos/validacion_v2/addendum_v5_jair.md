# Addendum al plan de medición v5: comparación determinista para el artículo (JAIR)

**Estado:** versión para congelar, 17/11/2026. Decisiones cerradas por B. Marin y L. Mostacero el 17/11/2026 (sección 9). No se ejecuta ninguna medición de este documento hasta que se congele (SHA-256 + OpenTimestamps) y se registre como D23 en `registro_desviaciones_v5.md`.
**Alcance:** este addendum **no modifica** el plan v5 (`plan_instrumentos_v5_prerregistro.md`, SHA-256 `742d93a2…60c9ad`) ni sus hipótesis, familias, umbrales o candado. Agrega un análisis declarado después del v5 que sirve a dos documentos:
- al **artículo** para JAIR, que es su análisis principal;
- a la **tesis**, como análisis adicional rotulado como posterior al plan v5.

**Origen de la decisión:**
- Asesoría del 16/11/2026: el artículo se enfoca en la mayor contribución, que es la comparación computacional replicable. La validación humana con 5 evaluadores no sostiene un aporte publicable en una revista Q1, así que no es contribución del artículo.
- Decisión de los autores del 17/11/2026: todo se mide en español, sin traducir el corpus.

Las decisiones que en el borrador estaban abiertas se cerraron el 17/11/2026 y se resumen en la sección 9.

---

## 0. Qué se conocía al escribir este addendum (declaración de transparencia)

| Se conocía | No se conocía |
|---|---|
| Resultados de la batería previa (capítulo 6 de la tesis, versión anterior). | Ningún contraste G1 frente a G2 de un instrumento confirmatorio del plan v5: el candado sigue puesto. |
| Diagnóstico de normalidad y asimetría de las diferencias G1 − G2 de I3–I8 (`normalidad_v5.md`). Es descriptivo, sin valores p de contraste, pero muestra la forma de las diferencias. | Puntajes de G-Eval separados por brazo. Solo se vieron las medias globales de I1 = 4.77 e I2 = 4.51 en los 7 560 turnos, y la prueba de sensibilidad. |
| Estatus de los instrumentos v5: confirmatorios I4, I5 e I7; anexo I3, I6 e I8; pendientes I1 e I2. | Ningún valor de los instrumentos nuevos I9–I11, que no existen todavía. |
| Bitácoras de llamadas y segundos por turno, y facturación mensual total. | Tokens por brazo, que no se registraron por llamada. |

---

## 1. Preguntas de investigación del artículo

- **RQ1, comparación:** con el mismo modelo base (gemma-4-31B-it), las mismas semillas de dados y el mismo jugador dentro de cada par, ¿la arquitectura multiagente (G1) produce narración más coherente que la monolítica (G2)?
  - **(a) reactiva:** arraigo y coherencia del turno;
  - **(b) longitudinal:** contradicciones con el estado del mundo;
  - **(c) calidad:** diversidad léxica.
- **RQ2, degradación:** ¿la coherencia se degrada a lo largo de los 7 bloques de 200 turnos, y difiere la pendiente entre arquitecturas?
- **RQ3, costo:** ¿qué costo marginal tiene G1 frente a G2 (llamadas, latencia y tokens de salida), y qué relación hay entre costo y coherencia?

**Resultado primario (decidido):**
- **Primario:** I9, el arraigo de la respuesta (CR-2), por NLI en español contra el estado del mundo, la acción y la tirada. Cubre los 27 pares y todos los bloques. Solo vale como primario si pasa la validación de la sección 4; si no la pasa, el primario pasa a ser I4.
- **Primario de respaldo:** I4, contradicción con el estado no vivo del PNJ (CL-2). Ya está validado, pero solo tiene 10 pares elegibles, con potencia baja.

---

## 2. Instrumentos del artículo

Todos son deterministas: pesos fijados por hash, sin muestreo, misma entrada y misma salida, en CPU FP32 donde sea posible. Todos operan sobre el texto en español.

| Id | Indicador | Instrumento | Fuente | Estatus |
|---|---|---|---|---|
| I9 | CR-2 arraigo | Proporción de turnos con al menos una oración de la narración contradictoria con la *fuente serializada* del turno. Para cada par (fuente, oración), P(contradicción) ≥ τ con NLI multilingüe. | Paradigma de alineación oración→fuente: Q² (Honovich et al., 2021), FaithDial/FaithCritic (Dziri et al., 2022, TACL) y AlignScore (Zha et al., 2023). NLI de diálogo: Welleck et al. (2019). | NUEVO: se valida por la sección 4 |
| I10 | CR-1 coherencia | Puntaje de «siguiente enunciado válido» (NSP-ML) del codificador multilingüe XLM-R-large de DialEvalML, sobre el contexto (turno anterior del DM + acción + tirada) y la respuesta. | Mendonça, Lavie y Trancoso (2023, SIGDIAL; modelos VSP-ML y NSP-ML publicados por los autores); base USL-H (Phy et al., 2020, COLING). | NUEVO: se valida por la sección 4. Antes hay que descargar los pesos del repositorio oficial y registrar su SHA-256. |
| I11 | CR-2 responsividad (**exploratorio**) | Rango de la acción real frente a K = 4 acciones distractoras de la misma campaña (\|Δt\| ≥ 50), según el puntaje NSP-ML de I10. | Selección de respuesta con negativos de la misma fuente; protocolo adversarial de Khalid y Lee (2022). | NUEVO: es una composición propia sobre componentes publicados, y se declara así. Se reporta como exploratorio aunque pase la sección 4: no entra en la familia de Holm ni decide. |
| I4 | CL-2 | Sin cambios (plan v5). | Welleck et al. (2019); mDeBERTa. | Confirmatorio (v5) |
| I5 | QN-1 | MTLD, sin cambios. | McCarthy y Jarvis (2010). | Confirmatorio (v5) |
| I7 | QN-1 | distinct-2 sobre 100 palabras, sin cambios. | Li et al. (2016). | Confirmatorio (v5) |
| I6b | QN-1 (**robustez**) | MATTR con ventana de 50. | Covington y McFall (2010). El manual MATTR del autor recomienda ventanas de 100 o menos para detectar repetición. | Ya figura en el multiverso v5. Se reporta solo como análisis de robustez de I5, sin valor decisorio: adoptarlo como confirmatorio después de ver fallar W = 500 sería una decisión condicionada al resultado de su validación. |

**Fuente serializada de I9.** Es la misma función `estado_mundo()` que ya usaba I2 de G-Eval (congelada), más la acción, la habilidad, el d20, el total y el resultado de la tirada. Va en plantillas fijas en español, filtradas a las entidades de la escena para que la fuente sea corta, porque BEGIN (Dziri et al., 2022) muestra que las métricas empeoran con fuentes largas.

**Modelo NLI de I9 (decidido):** mDeBERTa-v3 (commit `b5113eb3`), el mismo de I4, en CPU FP32. Razones: coherencia con el instrumento longitudinal ya validado y ausencia de dudas sobre datos de prueba en su entrenamiento. XLM-R-large-xnli (commit `b227ee8`) va al multiverso.

**Umbral τ de I9.** Se calibra solo en la partición de desarrollo, con la rejilla de 0.5 a 0.9 y el F1 máximo sobre las inyecciones (en empate, el menor), igual que D5. Se aplica una sola vez en la partición de prueba.

**Unidad y muestra.** I9, I10 e I11 se aplican a la muestra estratificada S1 (20 turnos por bloque y campaña: 7 560 turnos; semilla 744834978, ya congelada). El valor por bloque es la media de sus turnos, y el valor por campaña es la media de los bloques, igual que en v5. **G-Eval (I1, I2) no forma parte del artículo:** no es determinista y su validez depende del lote B. Se reporta solo en la tesis.

---

## 3. Costo y eficiencia (RQ3)

- **Medidas por turno y por brazo:**
  - número de llamadas al LLM;
  - latencia por turno en segundos, de las bitácoras;
  - tokens de salida de la narración final y de cada agente, cuando el texto esté guardado, con el tokenizador de gemma.
- **Lo que no se puede medir:** los tokens de entrada por brazo no se registraron. Se declara, y se reporta solo el total facturado del mes (713.4 M de entrada y 30.5 M de salida; USD 118.47).
- **Análisis:**
  - Wilcoxon pareado, Hodges-Lehmann con IC 95 % y la razón G1/G2;
  - figura costo-coherencia (eje x: costo relativo; eje y: diferencia de I9, I4 e I5).
- **Limitación declarada:** G2 no recibió el mismo cómputo que G1, así que una ventaja de G1 no se puede atribuir solo a la arquitectura. Ver MAST (Cemri et al., 2025) y Tran y Kiela (2026, preprint). No se genera un brazo con presupuesto igualado por falta de tiempo.

---

## 4. Validación de los instrumentos nuevos por perturbaciones (sin anotación humana)

**Base metodológica:** Sai et al. (2021), *Perturbation CheckLists*, EMNLP; Khalid y Lee (2022), NAACL. Las perturbaciones sutiles son obligatorias, no solo las groseras, porque DEAM (Ghazarian et al., 2022) muestra que las groseras son demasiado fáciles.

**Muestra de validación:**
- partición de desarrollo: semilla nueva S2-I9/I10/I11, calculada con la regla pública `SHA256("tesis-v5|S2-particion-I9|20261117")`;
- partición de prueba: 100 turnos por perturbación, disjuntos de la de desarrollo y estratificados por brazo y bloque.

| Perturbación | Aplica a | Qué se hace | Esperado |
|---|---|---|---|
| X1 | I10 | Respuesta de otro turno de la misma campaña (\|Δt\| ≥ 50) | Baja |
| P8 | I9, I10 | Narración de otro par, mismo brazo | Baja |
| X2 | I9, I11 | Acción de otro turno, misma respuesta | Baja |
| T1 tirada invertida | I9, I11 | El resultado de la tirada en la fuente pasa a lo opuesto (éxito ↔ fallo), con la misma narración | Baja |
| E1 entidad no establecida | I9 | Se inserta una oración con 1 PNJ inexistente, con nombre de plantilla fija | Baja |
| E2 PNJ muerto como vivo | I9 | Oración de plantilla donde un PNJ con estado no vivo actúa | Baja |
| C1 contradicción local | I9 | Negación de un hecho de la fuente, por plantilla fija | Baja |
| S1 desorden | I10 | Oraciones de la narración barajadas con semilla fija | Baja |
| **N1 control: renombrado consistente** | I9, I10, I11 | Un PNJ se renombra igual en la fuente y en la narración | **No cambia** |
| **N2 control: puntuación y espacios** | I9, I10 | Normalización de espacios y signos sin cambio de contenido | **No cambia** |

**Umbrales (decididos;** se mantiene la escala de efectos del plan v5**):**
- **Sensibilidad:** \|δ de Cliff\| ≥ 0.33 (Romano et al., 2006), más Wilcoxon exacto unilateral con Holm < .05 dentro del instrumento. Además, AUROC original-frente-a-perturbado ≥ 0.80 con límite inferior del IC 95 % por *bootstrap* ≥ 0.70.
- **Controles:** \|δ\| < 0.147.
- **Validez discriminante** (descriptiva, no decide): cada instrumento reacciona más a sus perturbaciones que a las ajenas.

**Regla:** un instrumento nuevo es confirmatorio para el artículo solo si pasa **todas** sus perturbaciones y sus controles. Si no, se reporta como exploratorio, sin valor decisorio. No hay segunda oportunidad sobre la partición de prueba.

Las plantillas de inyección se escriben y se congelan **antes** de generar la partición de prueba, como en D5. No se usa un LLM para generarlas.

---

## 5. Análisis estadístico del artículo

- **Unidad:** el par de campañas (n = 27). Los turnos son medidas repetidas y se agregan antes de contrastar.
- **Comparación:**
  - Wilcoxon exacto pareado unilateral en el sentido de la hipótesis;
  - Hodges-Lehmann con IC 95 %;
  - r biserial de rangos (Kerby, 2014).
- **Degradación:** prueba de Page sobre los 7 bloques en cada brazo, más la pendiente de la diferencia G1 − G2 por bloque.
- **Multiplicidad:** Holm dentro de cada familia del artículo:
  - reactiva: I9 e I10 (k = 2; k = 1 si I10 no pasa la sección 4 o no se obtienen sus pesos);
  - longitudinal: I4;
  - calidad: I5 e I7 (k = 2), como en v5.
  - El resultado primario se declara aparte y se reporta en primer lugar.
- **Equivalencia (resultados nulos):** TOST con margen preregistrado: r biserial de rangos dentro de ±0.20, con IC 90 % por *bootstrap* pareado. Así un nulo se lee como «no hay ventaja mayor que un efecto pequeño».
- **Efecto mínimo detectable:** se reporta el efecto que un Wilcoxon pareado con n = 27 detecta con 80 % de potencia, a α de Holm, por simulación. No se calcula potencia a posteriori.
- **Control de longitud:**
  - **(a)** la longitud de la narración por brazo se reporta como resultado descriptivo;
  - **(b)** las tasas de I9 e I4 se expresan además por cada 1 000 palabras, de forma análoga a la CED de ConStory-Bench (Li et al., 2026);
  - **(c)** en el multiverso entran dos ramas más: truncamiento a una longitud común (las primeras N palabras, con N = el percentil 10 de la longitud de G1 y G2) y el residuo de la regresión del puntaje sobre la longitud.
- **Modelo del jugador:** se estratifica en pares 1–3 (Hermes), pares 4–6 (mixto) y pares 7–27 (gemma). Se reporta la diferencia por estrato de forma descriptiva y la interacción, sin contraste decisorio.
- **Multiverso:** lo heredado de v5 (τ, modelo NLI, versiones), más la elección del NLI de I9 y las dos ramas de longitud. Regla de robustez: dirección y significación se mantienen en al menos el 80 % de las especificaciones (Steegen et al., 2016).
- **Candado:** `analisis_articulo_v5a.py` lee un estatus propio (`estatus_articulo_v5a.json`) y no corre mientras I9, I10 o I11 estén pendientes de la sección 4. Se prueba con datos simulados antes de cualquier dato real.

---

## 6. Qué sale del artículo y dónde queda

| Elemento | En el artículo | En la tesis |
|---|---|---|
| Validación humana (lotes C1–C3, B) | Solo un apéndice breve: «se hizo una verificación con 5 directores de juego, reportada en [tesis/repositorio]», sin valor de contribución. Se menciona que I3 cayó con humanos (0/40) para no presentarlo como válido. | Completa |
| G-Eval (I1, I2) | No | Completa, con el lote B |
| I3, I8 (anexo v5) | Mención en limitaciones | Anexo 10 |
| Objetivo 7 | No como objetivo; la validación por perturbaciones va en Métodos | Completo |

---

## 7. Desviación que se registrará al congelar (texto previsto)

> **D23 (dd/mm/2026): addendum para el artículo.** Se agrega un análisis posterior al plan v5, congelado en `addendum_v5_jair.md` (SHA-256 …), con los instrumentos I9–I11, la validación por perturbaciones, el análisis de costo, el control de longitud y la estratificación por modelo del jugador. No modifica el plan v5. Se declara lo que se conocía al escribirlo (sección 0). Aprobaron: B. Marin y L. Mostacero.

I6b no requiere desviación propia: se reporta solo como robustez.

---

## 8. Pendientes antes de congelar

1. ~~Cerrar las decisiones abiertas~~ (hecho el 17/11/2026; sección 9).
2. Descargar los pesos NSP-ML y VSP-ML del repositorio oficial de DialEvalML y registrar su SHA-256 y su licencia.
3. Escribir las plantillas de inyección (E1, E2, C1, T1) y las del texto de la fuente serializada.
4. Verificar los DOI marcados como no verificados en el informe del 17/11: AlignScore, FaithDial, Q², USL-H, DialEvalML y ConStory.
5. Congelar (SHA-256 + OpenTimestamps), registrar D23 y rotar el manifiesto.

**Regla para I10 (fijada antes de descargar los pesos):** si los pesos NSP-ML no se pueden obtener del repositorio oficial o su licencia no permite el uso, I10 sale del análisis, la familia reactiva queda con I9 (k = 1) y no se sustituye por otro instrumento elegido después.

---

## 9. Decisiones cerradas el 17/11/2026 (B. Marin y L. Mostacero)

| Decisión | Elección | Motivo |
|---|---|---|
| Resultado primario | I9; respaldo I4 si I9 no pasa la sección 4 | Cubre los 27 pares; I4 tiene 10 pares elegibles |
| I11 | Exploratorio, sin valor decisorio | Es una composición propia; menos instrumentos por familia conserva potencia con Holm |
| NLI de I9 | mDeBERTa-v3 (`b5113eb3`); XLM-R al multiverso | Mismo modelo que I4; sin sospecha de datos de prueba en el entrenamiento |
| I6b (MATTR W = 50) | Solo robustez | Adoptarlo como confirmatorio tras ver fallar W = 500 sería condicionarlo al resultado |
| Margen de equivalencia | r biserial de rangos ±0.20 (IC 90 % *bootstrap* pareado) | Efecto pequeño (Kerby, 2014; Romano et al., 2006) |
| Umbrales de perturbación | \|δ de Cliff\| ≥ 0.33 y Holm < .05; AUROC ≥ 0.80 con límite inferior ≥ 0.70; controles \|δ\| < 0.147 | Misma escala que el plan v5 |
| Criterio de las decisiones | Máximo rigor y mayor probabilidad de aceptación en JAIR | Acordado por los dos autores |
