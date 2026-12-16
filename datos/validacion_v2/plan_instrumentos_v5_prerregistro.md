# Plan de medición v5: prerregistro de instrumentos, validación y análisis

**Estado:** **CONGELADO** el 04/11/2026 a las 17:25 (UTC−5), con la aprobación de Author A. El SHA-256 de este documento está en `plan_instrumentos_v5_congelado.sha256`, junto a este archivo. Cualquier cambio posterior se registra como desviación en la sección 9 y no modifica este archivo.
**Fecha del borrador:** 04/11/2026.
**Reemplaza:** la batería de instrumentos del Anexo 1 de la tesis (versión del 01/11/2026).
**Principio rector:** cada instrumento que decide una hipótesis tiene un **paper de origen revisado por pares con DOI verificado en Crossref**, una **adaptación documentada** y **evidencia de validez local** con umbrales fijados en este documento antes de medir. Hay una sola excepción, declarada: QN-2a (persona2), porque no existe un instrumento publicado para ese constructo.

Convención de las referencias:
- ✅ = DOI verificado en Crossref o DataCite el 04/11/2026, con título, primer autor, año, sede y páginas coincidentes.
- ⚠ = pendiente de verificar.
- 📄 = sin DOI (libro, *workshop* o actas sin DOI); se cita por la URL oficial.

---

## 1. Marco de validez

La validez se entiende como un juicio integrado sobre la evidencia que respalda una interpretación de las puntuaciones en un contexto dado. Messick (1995) ✅ 10.1037/0003-066X.50.9.741. *Standards for Educational and Psychological Testing* (AERA, APA y NCME, 2014) 📄, ISBN 978-0-935302-35-6.

Que un instrumento esté publicado **no hace válida su aplicación aquí**: lo publicado aporta evidencia de validez en el contexto original y la revisión por pares. La adaptación al español, a la narración en segunda persona y a D&D exige evidencia local. Se siguen las guías de traducción y adaptación de la ITC (2018) ✅ 10.1080/15305058.2017.1398166. Se cita por número de directriz (TD-1 a TD-4), que no cambia entre la versión en línea de 2017 y la publicada en el número 18(2).

Messick (1995, p. 745) distingue seis aspectos de la validez de constructo. Así se cubre cada uno:

| Aspecto (Messick, 1995, p. 745) | Cómo se cubre aquí |
|---|---|
| **Contenido**: relevancia, representatividad y calidad técnica | Definición del constructo tomada del paper de origen; para QN-2a, juicio de expertos con la V de Aiken |
| **Sustantivo**: fundamento teórico de los procesos de respuesta | Fundamentos de cada instrumento: DNLI, G-Eval, ciclo de juego de D&D y tipología OCC |
| **Estructural**: correspondencia entre la puntuación y el dominio | Respuesta a perturbaciones con efecto conocido (errores inyectados) y estabilidad ante perturbaciones neutras (controles), con el protocolo del Anexo 4 |
| **Generalizabilidad**: a otros contextos y condiciones | Análisis multiverso (sección 6): dos modelos NLI, dos jueces, umbrales τ y esXNLI como conjunto externo |
| **Externo**: convergencia y relevancia de criterio | Concordancia con el juicio de directores de juego humanos (lotes A, B y C) |
| **Consecuencial**: implicaciones del uso | Se declara en Limitaciones: las puntuaciones no evalúan personas ni se usan para decisiones sobre ellas |

**Regla de clasificación, fijada de antemano:** un instrumento es **confirmatorio** solo si supera **todos** sus umbrales locales de la sección 4. Si no los supera, se reclasifica como **exploratorio** y su resultado no decide la hipótesis. La reclasificación se reporta en el registro de desviaciones (sección 9). No hay una segunda oportunidad de ajuste sobre los datos de prueba.

---

## 2. Hipótesis y familias de contraste

### 2.1 Hipótesis de investigación (sin cambios respecto de la tesis)
- **H1a, H1b, H1c:** el sistema monolítico (G2) se degrada a lo largo de la campaña en coherencia reactiva, longitudinal y calidad narrativa emergente, respectivamente.
- **H1d, H1e, H1f:** el sistema multiagente (G1) supera al monolítico (G2) en las mismas tres dimensiones.
- **Hg:** se sostiene solo si se sostienen H1d, H1e y H1f. Regla de intersección-unión: Berger y Hsu (1996) ✅ 10.1214/ss/1032280304.

### 2.2 Hipótesis estadísticas por instrumento
Cada hipótesis de investigación se desglosa en una hipótesis estadística por cada instrumento confirmatorio de su dimensión: H0d.1, H0d.2, …
- **Degradación (H1a–H1c):** prueba de Page unilateral sobre los 7 bloques de 200 turnos (Page, 1963 ✅ 10.1080/01621459.1963.10500843). Se complementa con Wilcoxon B1 frente a B7.
- **Comparación (H1d–H1f):** prueba de rangos con signo de Wilcoxon exacta, pareada en los 27 pares y unilateral en el sentido de la hipótesis (Wilcoxon, 1945 ✅ 10.2307/3001968).
  - Estimador de Hodges-Lehmann con IC del 95 % (Hodges y Lehmann, 1963 ✅ 10.1214/aoms/1177704172).
  - Correlación biserial de rangos *r* (Kerby, 2014 ✅ 10.2466/11.IT.3.1), algebraicamente idéntica al δ de Cliff.
  - Umbrales de magnitud de Romano et al. (2006) 📄: |δ| < 0.147 despreciable, < 0.33 pequeño, < 0.474 mediano y el resto grande. La ponencia original no se localizó, así que se citan **a través de una fuente secundaria verificable**: la documentación del paquete R `rstatix` (función `cliff_delta`), que los implementa citando a Romano et al. (2006). También se cita el paquete `effsize` de Torchiano (2016), Zenodo ✅ [DOI withheld for review].
- **Corrección por multiplicidad:** Holm dentro de cada familia (Holm, 1979 📄, *Scandinavian Journal of Statistics*, 6(2), 65–70; https://www.jstor.org/stable/4615733; sin DOI registrado en Crossref).
- **Decisión de cada hipótesis de investigación:** se sostiene si al menos una hipótesis estadística de su familia se rechaza tras Holm y ninguna muestra un efecto significativo en sentido contrario.
- **Proporciones e intervalos de los instrumentos binarios:** intervalo de Wilson (1927) ✅ 10.1080/01621459.1927.10502953.

### 2.3 Familias confirmatorias
| Dimensión | Hipótesis | Familia (tamaño para Holm) |
|---|---|---|
| Reactiva | H1a, H1d | I1 G-Eval-CR1 · I2 G-Eval-CR2 (k = 2) |
| Longitudinal | H1b, H1e | I3 NLI-CL1 · I4 NLI-CL2 (k = 2) |
| Calidad emergente | H1c, H1f | I5 MTLD · I6 MATTR · I7 distinct-2 · I8 persona2 v4.2 (k = 4) |

---

## 3. Unidad de análisis y muestreo

- **Corpus:** 27 pares (G1/G2), 1 400 turnos cada campaña, en 7 bloques de 200 turnos. Turnos válidos: `turno_valido()`, sin cambios.
- **Instrumentos deterministas o locales (I3–I8):** se aplican a **todos** los turnos.
- **Instrumentos con LLM juez (I1, I2):** se aplican a una **muestra estratificada** de 20 turnos por bloque y campaña (20 × 7 × 54 = 7 560 turnos). La semilla de muestreo se fija en este documento. Valor por bloque: media de la muestra del bloque. Valor por campaña: media de los bloques.
- **Particiones de validación:** todo ajuste de umbrales o prompts se hace **solo** sobre una partición de desarrollo sembrada. La validación final se hace sobre una partición de prueba **disjunta**, que no se mira hasta congelar el instrumento.

---

## 4. Especificación de los instrumentos confirmatorios

> Para cada instrumento se fija: constructo, fuente, qué se conserva del original, qué se adapta y por qué, entrada, salida, dirección, parámetros fijos, validación local, umbrales y consecuencia si no se cumplen.

### I1. G-Eval, coherencia y naturalidad de la respuesta (CR-1)
- **Constructo (rúbrica D&D-IA):** fluidez y sentido lógico de la respuesta inmediata.
- **Fuente:** Liu et al. (2023), G-Eval, EMNLP ✅ 10.18653/v1/2023.emnlp-main.153.
- **Se conserva del original** (verificado en el PDF el 04/11/2026):
  - El protocolo de G-Eval: definición del criterio, pasos de evaluación generados por *auto-CoT* y puntuación final igual a la suma de p(sᵢ) × sᵢ sobre los puntajes posibles (Ecuación 1, §2).
  - Las dimensiones *naturalness* y *coherence* de la evaluación de diálogo (Topical-Chat, que el paper toma de Zhong et al., 2022): §3.2 y Tabla 2. Allí G-Eval-4 obtiene r / ρ = .549 / .565 en *naturalness* y .594 / .605 en *coherence*.
- **Decisiones declaradas donde el paper no es explícito:**
  - El paper no indica la escala de esas dimensiones para Topical-Chat; se usa **1 a 5**.
  - Los pasos de *auto-CoT* se generan **una vez por criterio** y se reutilizan en todos los ítems. El paper no lo dice explícitamente; sus prompts del Apéndice A usan pasos fijos.
  - El paper reporta correlaciones de Pearson y Spearman, con rótulos inconsistentes entre la Tabla 2 y §3.5; aquí se usa **Spearman**.
- **Se adapta:**
  1. Las definiciones se traducen al español con **doble traducción y reconciliación**: cada autor traduce por separado y luego se concilian las versiones. La retrotraducción se usa solo como verificación adicional. Esto sigue las guías de la ITC, directrices TD-1, TD-2 y TD-3. La TD-2 advierte que la retrotraducción sola nunca revisa la versión final. La escala de 1 a 5 se justifica con la TD-4.
  2. El contexto del juez es el turno anterior del DM, la acción del jugador con su tirada (habilidad, d20 y total) y la respuesta evaluada.
  3. Se añade la nota «la narración en segunda persona dirigida al jugador es la convención del género, no un error».
- **Juez:** un LLM de **otra familia** distinta de gemma, con la versión fijada: Qwen3-30B-A3B-Instruct-2507 (sección 8).
  - Las probabilidades se obtienen directamente del servidor local (`n_probs`), así que se usa la ponderación original. El paper recurrió a n = 20 muestras con temperatura 1 y top_p 1 (§3.1) solo porque GPT-4 no daba probabilidades.
  - **Sesgo declarado por los autores** (§4 y *Limitations*): G-Eval-4 puntuó más alto los textos generados por LLM que los humanos. Aquí ambos brazos son generados por LLM, así que el sesgo afecta a los dos por igual. Aun así, se reporta. En esa misma comparación el acuerdo humano fue α = 0.07, una advertencia más para el lote B.
- **Salida:** puntuación media por bloque y por campaña, de 1 a 5, donde mayor es mejor.
- **Validación local (umbrales fijados):**
  - **Criterio:** ρ de Spearman entre el juez y la media de los evaluadores humanos en el lote B (≥ 100 ítems): **ρ ≥ 0.40 y límite inferior del IC del 95 % ≥ 0.20** (IC por la transformación de Fisher).
  - **Sensibilidad:** con respuestas de otro turno de la misma campaña (perturbación X1 del Anexo 4), la puntuación media debe bajar con un |δ de Cliff| ≥ 0.33 y p de Holm < 0.05.
  - Si **no** se cumplen ambos, I1 pasa a exploratorio.

### I2. G-Eval, arraigo de la respuesta (CR-2)
- **Constructo:** la respuesta atiende a la acción específica del jugador y al estado del mundo, sin introducir entidades no establecidas.
- **Fuentes:**
  - Liu et al. (2023) ✅: protocolo.
  - Definición de *groundedness* de Zhong et al. (2022), UniEval, EMNLP ✅ 10.18653/v1/2022.emnlp-main.131.
  - Criterio de atribución a la fuente de Dziri et al. (2022), BEGIN, TACL ✅ 10.1162/tacl_a_00506.
- **Se adapta:** la «fuente de conocimiento» de UniEval y BEGIN pasa a ser **la acción del jugador más el estado del mundo vigente en el turno**: ubicación, PNJ presentes y objetos, tomados de la base de datos.
- **Juez, salida y muestra:** los mismos que I1.
- **Validación local:**
  - **Criterio:** ρ ≥ 0.40 (límite inferior ≥ 0.20) frente a los humanos del lote B.
  - **Sensibilidad:** con la narración de otro par (P8) y con la respuesta a otra acción (X2), debe bajar con |δ| ≥ 0.33 y p de Holm < 0.05.

### I3. Contradicción con el perfil del PNJ por NLI (CL-1)
- **Constructo:** consistencia de los personajes a largo plazo.
- **Fuentes:**
  - Método: Welleck et al. (2019), Dialogue NLI, ACL ✅ 10.18653/v1/P19-1363. Reduce la consistencia de personaje a la detección de contradicción entre un enunciado y los rasgos del personaje.
  - NLI multilingüe con español: Conneau et al. (2018), XNLI, EMNLP ✅ 10.18653/v1/D18-1269.
  - Modelo (familia BERT-NLI): Laurer et al. (2024), *Political Analysis*, 32(1), 84–100 ✅ 10.1017/pan.2023.20. *Checkpoint*: `mDeBERTa-v3-base-xnli-multilingual-nli-2mil7` (tarjeta de modelo verificada el 04/11/2026; el *commit* se fija al congelar; ver la sección 8).
- **Premisas (de la base de datos, no del texto):** para cada PNJ, frases construidas con plantillas fijas a partir de `npcs`: especie, rol social, apariencia, rasgos y estado. Ejemplo: «Bardo es un enano.»
- **Hipótesis:** cada oración de la narración que **nombra** al PNJ (coincidencia exacta del nombre o de sus alias en el estado).
- **Regla de decisión** (Welleck et al., 2019, §4, Ecuación 1): la puntuación de contradicción de una oración es 0 si no contradice ninguna premisa, y en caso contrario es la máxima probabilidad *softmax* de la clase «contradicción» sobre las premisas. La oración se marca si esa puntuación es ≥ τ. El umbral τ se calibra **solo en desarrollo**; el valor por defecto es 0.5.
- **Nota de constructo:** DNLI amplía la contradicción a enunciados que difícilmente diría la misma persona (§3.1). Aquí solo se usan **premisas fácticas** del registro: especie, rol, apariencia y estado.
- **Salida:** porcentaje de turnos elegibles (los que nombran algún PNJ) con al menos una contradicción. Menor es mejor.
- **Validación local:**
  - **Sensibilidad con errores inyectados (verdad de base):** en una partición de prueba se insertan oraciones que contradicen un rasgo registrado (n ≥ 100), más un número igual de paráfrasis compatibles como control.
    - Umbral: **precisión y exhaustividad ≥ 0.70**, con **límite inferior de Wilson ≥ 0.60**.
    - El método de inyección controlada se inspira en Ahuja et al. (2025), FlawedFictions, preprint (DataCite ✅ 10.48550/arXiv.2504.11900; sin revisión por pares verificada) y en el Anexo 4 de la tesis.
  - **Criterio:** en el lote C, la precisión frente a la referencia humana debe ser **≥ 0.60** (límite inferior de Wilson ≥ 0.45).

### I4. Contradicción con el estado del mundo por NLI (CL-2)
- **Constructo:** hechos establecidos que el sistema no ignora, contradice ni reinicia.
- **Fuentes:**
  - Puntuación de contradicción: la misma de I3 (Welleck et al., 2019, Ecuación 1).
  - Granularidad por oración: Laban et al. (2022), SummaC, TACL ✅ 10.1162/tacl_a_00453. Se toma de SummaC la **comparación por pares de oraciones** (§3.1–3.2).
  - **Desviación declarada respecto de SummaC:** SummaC_ZS puntúa con la **implicación** (máximo por columna y luego media; §5.3.2, Tabla 4), es decir, mide si cada oración está *respaldada* por la fuente. Aquí la narración agrega legítimamente información nueva que no está en la base de datos, así que la falta de respaldo no es incoherencia. Por eso se usa la **contradicción** de DNLI y no la implicación de SummaC. SummaC_Conv no se usa, porque exige reentrenar si se cambia el modelo NLI.
  - Modelo: el mismo que I3.
- **Premisas, con validez temporal:** hechos vigentes **al inicio del turno t**, reconstruidos de `npcs.status` y `state_deltas` (cambios con `turn_id < t`). Incluyen PNJ muerto o desaparecido, ubicación actual del PJ, portador de cada objeto y estado de cada misión.
- **Hipótesis:** las oraciones de la narración que mencionan la entidad de la premisa.
- **Salida:** porcentaje de turnos con al menos una contradicción. Menor es mejor.
- **Validación local:** la misma estructura que I3, con errores inyectados de tipo PNJ muerto que actúa, objeto en manos equivocadas o ubicación imposible. Se conservan las perturbaciones P3 del Anexo 4, con los mismos umbrales.
- **Triangulación exploratoria (no decide):** ConStory-Checker sobre una submuestra, que reporta la densidad de errores de consistencia (CED). Li et al. (2026), *Findings of ACL* ✅ 10.18653/v1/2026.findings-acl.410.

### I5. MTLD (QN-1)
- **Fuente:** McCarthy y Jarvis (2010), *Behavior Research Methods* ✅ 10.3758/BRM.42.2.381.
- **Se conserva** (verificado el 04/11/2026 en una copia del artículo publicado):
  - Umbral de factor de TTR = .720 (pp. 384–385).
  - Factores parciales según cuánto avanzó el TTR de 1.00 hacia .720 (p. 384).
  - Cálculo hacia adelante y hacia atrás, con la media como valor final (p. 385).
  - Longitud mínima de unos 100 *tokens* (p. 384); los bloques del corpus la superan ampliamente.
- **Se adapta:** tokenización en español en minúsculas, por formas y no por lemas. Los autores dejan sin definir el ajuste para *tokens* lematizados, así que esta decisión se declara. Se mide sobre la narración completa de cada bloque y campaña.
- **Validación local (solo sensibilidad):** con un párrafo duplicado (P7), MTLD debe bajar con |δ| ≥ 0.33; con la permutación de turnos (P9), debe mantenerse.
- **Limitación declarada:** QN-1 «interés y creatividad» se operacionaliza **solo** por su faceta de diversidad léxica y ausencia de repetición.

### I6. MATTR, ventana de 500 (QN-1)
- **Fuente:** Covington y McFall (2010), *Journal of Quantitative Linguistics* ✅ 10.1080/09296171003643098.
- **Se conserva:** la ventana móvil de W palabras que avanza de una en una; la MATTR es la media de las N − W + 1 TTR (pp. 96–97).
- **Parámetro: W = 500**, la ventana que el original recomienda para análisis estilométrico (p. 97). Se aplica sobre la narración concatenada de cada bloque, que supera ampliamente las 500 palabras.
- **Desviación declarada:** la versión anterior de la tesis usaba W = 50, que **no aparece en el original**. Se corrige a 500 por fidelidad a la fuente, antes de ejecutar el análisis v5. W = 50 se conserva como alternativa en el multiverso (sección 6).
- **Limitación:** el original no reporta validación cuantitativa (p. 96; Fig. 1). La evidencia local es la prueba de sensibilidad, igual que en I5.

### I7. distinct-2 sobre 100 palabras (QN-1)
- **Fuente:** Li et al. (2016), NAACL ✅ 10.18653/v1/N16-1014.
- **Se adapta:** se normaliza por longitud sobre las primeras 100 palabras de cada turno, porque G1 y G2 difieren en longitud; esto se documentó en el apartado 6.1.5. Valor: media por bloque.
- **Validación:** con P7, el valor debe bajar.

### I8. persona2 v4.2: usurpación de la agencia del jugador (QN-2a), instrumento PROPIO declarado
- **Justificación de por qué es propio:** una búsqueda dirigida (ACL Anthology, AAAI OJS, Springer, arXiv, Hugging Face) no encontró ningún detector ni esquema de anotación revisado por pares para el constructo. El antecedente revisado más cercano mide la influencia del jugador por juicio humano: Wu et al. (2025), ACL ✅ 10.18653/v1/2025.acl-long.546.
- **Fundamentos del constructo:**
  - Ciclo de juego de D&D 5e en la fuente oficial gratuita: Wizards of the Coast (2020), *Starter Set Rulebook*, cap. 1, «The Structure of Play», p. 4 📄 (https://media.wizards.com/2020/dnd/downloads/dnd_starter_rulebook.pdf; verificado). La página del *Player's Handbook* de 2014 no se cita, porque no está verificada.
  - FIREBALL (Zhu et al., 2023) ✅ 10.18653/v1/2023.acl-long.229.
  - Tipología de las emociones de Ortony, Clore y Collins (1988) ✅ 10.1017/CBO9780511571299, según su índice (verificado, pp. vii–viii):
    - **Emociones basadas en eventos, que NO cuentan** (regla EV): cap. 5, bienestar (p. 85) y fortuna de otros (p. 92); cap. 6, prospectivas (p. 109).
    - **Emociones que SÍ cuentan como postura:** cap. 7, reacciones a agentes, es decir, atribución (p. 134) y gratitud, ira y compuestas (p. 146); cap. 8, reacciones a objetos, es decir, atracción (p. 156).
    - **El léxico del código es propio**, organizado según estos grupos. Las listas literales del libro (cap. 2, p. 18) quedan por cotejar.
- **Especificación:** `persona2_v4_reglas_dnd.md`.
- **Versión principal: v4.2** (`recalcular_persona2_v42.py`, SHA-256 `3528877e0dd582663fac9d4effdaf3ffa573edbd21409bf1209c04f81b6b8523`).
  - Es idéntica a v4.1 (SHA-256 `b328d6a6…039f`) salvo el léxico de la regla EV, que se **alineó con la tipología OCC**. Cuentan solo los tipos de los capítulos 7 y 8: atribución, compuestas y atracción. Se retiraron las emociones de fortuna de otros y los términos que no son tipos OCC.
  - **Efecto de la alineación, medido el 04/11/2026:** ninguno a nivel de turno, ni en desarrollo ni en el corpus. QN-2a sigue en G1 = 8 y G2 = 19, y QN-2b en 46 y 1 086. La conclusión no depende de esa elección de léxico.
  - v4.1 se conserva en el multiverso.
- **Validación local:**
  - **Contenido:** los 5 DM califican la relevancia de la definición (a)/(b)/(c) y de cada regla (R1–R12, RC, EV) en una escala de 1 a 4. V de Aiken (1985) ✅ 10.1177/0013164485451012, con el IC por puntaje de Penfield y Giacobbi (2004) ✅ 10.1207/s15327841mpee0804_3.
    - Fórmula: V = S / [n(c − 1)], con S = Σ(r − lo) (Aiken, 1985, p. 133). Aquí n = 5 jueces y c = 4 categorías.
    - **Umbral por ítem, según el criterio del propio Aiken** (Tabla 1, p. 134; n = 5, c = 4): **V ≥ .87** (p = .021 < .05). Equivale a S ≥ 13 de 15.
    - Se reporta además el IC del 95 % por puntaje de Penfield y Giacobbi (2004, Ecs. 2–3, p. 217): L, U = [2nkV + z² ∓ z√(4nkV(1 − V) + z²)] / [2(nk + z²)], con k = c − 1 = 3 y z = 1.96.
    - Las reglas que no lo cumplan se retiran **antes** de la validación de criterio. Se recalcula y se vuelve a congelar.
  - **Criterio (lote A):**
    - **Precisión** sobre los turnos marcados (todos los positivos de v4.1): **≥ 0.70**, con límite inferior de Wilson ≥ 0.50.
    - **Exhaustividad:** con una tasa base de alrededor de 0.03 %, no se puede estimar con una muestra al azar de turnos no marcados. Se estima de dos formas:
      - **(i) Usurpaciones inyectadas** (n ≥ 100): exhaustividad ≥ 0.70, con límite inferior de Wilson ≥ 0.60.
      - **(ii) Estrato de «excusados»:** turnos con algún hallazgo excluido por las reglas R2–R12 o EV, que es donde se concentrarían los falsos negativos de las reglas. Se reporta la proporción de excusados que los humanos juzgan usurpación, con IC de Wilson y ponderada por estrato.
  - **Sensibilidad:** se mantiene la prueba del Anexo 4 (umbrales de Wilson ≥ 0.80 en las celdas de dirección y tasa ≤ 5 % en los controles).
- **Descriptivo asociado (no decide):** QN-2b, focalización interna. Genette (1972) 📄; traducción al español: Genette (1989), *Figuras III*, Lumen (las páginas, por verificar).

---

## 5. Validación humana por lotes

- **Evaluadores:** 5 directores de juego con experiencia en D&D 5e y consentimiento informado (modelo del Anexo 7).
- **Lotes:** unos 7 lotes de 50 ítems.

| Lote | Valida | Contenido | Pregunta |
|---|---|---|---|
| A1–A3 | I8 | Positivos de v4.1, estrato de excusados y controles | Árbol de 3 preguntas, (a)/(b)/(c). Se muestran la acción, la habilidad, el d20, el total y la narración |
| B1–B2 | I1 e I2 | Turnos de la muestra de G-Eval | Escala de 1 a 5 de coherencia y de arraigo, con las **mismas definiciones** que recibe el juez |
| C1–C2 | I3 e I4 | Pares (hecho registrado, oración) marcados y no marcados | «¿La oración contradice el hecho?» Sí / No |

- **Cada lote incluye:**
  - 4 a 6 controles propios con respuesta inequívoca;
  - un orden sembrado por evaluador (FNV + mulberry32, como en v2);
  - una prevalencia que varía entre lotes;
  - la instrucción: «Es normal que salgan varios SÍ o varios NO seguidos; responde según tu criterio de DM.»
- **Exclusión, fijada:** se excluye al evaluador del lote si falla más del 20 % de los controles del lote o si da la misma respuesta a todo.
- **Referencia:** la mayoría de los evaluadores retenidos. En la escala de 1 a 5, la media.
- **Acuerdo:**
  - κ de Fleiss (1971) ✅ 10.1037/h0031619 y α de Krippendorff (2004) 📄 para las respuestas binarias.
  - Para la escala, CCI(2,k) según Shrout y Fleiss (1979) ✅ 10.1037/0033-2909.86.2.420.
  - Se reporta la advertencia sobre prevalencia y sesgo de Byrt et al. (1993) ✅ 10.1016/0895-4356(93)90018-V.

---

## 6. Análisis multiverso (transparencia)

Se reportan H1c, H1f (y las demás afectadas) en todas las combinaciones de estas decisiones razonables. Steegen et al. (2016) ✅ 10.1177/1745691616658637.

| Decisión | Alternativas |
|---|---|
| Versión de persona2 | v2b (literal) · v3b · v4.1 · **v4.2 (principal)** |
| Umbral τ del NLI | 0.5 · 0.7 · 0.9 |
| Modelo NLI | modelo principal · un segundo modelo multilingüe XNLI |
| Juez de G-Eval | juez principal · segundo juez local (gpt-oss-20b) |
| Ventana de MATTR | 500 (original) · 50 (versión anterior de la tesis) |

**Regla de lectura:** una conclusión se considera **robusta** si mantiene la dirección y la significación en al menos el 80 % de las combinaciones.

---

## 7. Controles de calidad del corpus (no miden el constructo)

Gramaticalidad (LanguageTool, versión fijada) y caracteres de otro alfabeto o U+FFFD. Pasan al método como **verificación de integridad del corpus**, no como instrumentos de coherencia.

---

## 8. Decisiones tomadas por los autores (04/11/2026)

1. **Hardware:** toda la inferencia corre en local, en una AMD Radeon RX 9070 XT (16 GB de VRAM, Windows 11). La única API externa prevista es el juez de contingencia del punto 6 (DeepInfra).
2. **Modelo NLI principal (I3, I4):** `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7` (279M parámetros, licencia MIT; ajustado con XNLI y multilingual-NLI-26lang-2mil7; familia de Laurer et al., 2024 ✅).
   - Se fija el *commit* exacto de Hugging Face.
   - *Commit* fijado: `b5113eb38ab63efdd7f280f8c144ea8b13f978ce`.
   - Backend: **CPU en FP32** (PyTorch 2.15.0+cpu, transformers 5.22.1), en un entorno virtual dedicado. Se prefiere el CPU sobre la GPU porque da resultados reproducibles bit a bit. Prueba de humo superada el 04/11/2026.
   - **Segundo modelo (multiverso):** `joeddav/xlm-roberta-large-xnli`.
     - *Commit* `b227ee8435ceadfa86dc1368a34254e2838bf242`, licencia MIT.
     - Orden de etiquetas verificado en `config.json`: 0 = contradicción, 1 = neutral, 2 = implicación. Es el **inverso** del modelo principal, y el código lo lee de `id2label`, no por posición.
     - **Advertencia:** su tarjeta declara que se entrenó **también con los conjuntos de validación y prueba de XNLI**, así que XNLI no sirve para validarlo.
   - **Evidencia externa para ambos modelos (no es una puerta):** se reporta su precisión y exhaustividad en la clase «contradicción» sobre **esXNLI**. Es un conjunto de 2490 pares anotados directamente en español por hablantes nativos, de Artetxe, Labaka y Agirre (2020), EMNLP ✅ 10.18653/v1/2020.emnlp-main.618 (repositorio github.com/artetxem/esxnli, verificado). El mismo paper documenta que los conjuntos traducidos reducen el solapamiento léxico entre premisa e hipótesis y sesgan la evaluación de NLI. Esto se tiene en cuenta en la contingencia de idioma.
   - **Limitación declarada en la tarjeta del modelo** (no en Laurer et al., 2024): el conjunto multilingual-NLI-26lang-2mil7 se creó con traducción automática, lo que reduce la calidad de los datos para NLI.
   - Laurer et al. (2024) no reporta resultados en español (Tabla 2, p. 91). En sus limitaciones (§4, p. 96) advierte que los datos NLI anotados por humanos escasean fuera del inglés y que su modelo multilingüe debería rendir menos que los modelos solo en inglés.
3. **Juez de G-Eval principal (I1, I2):** Qwen3-30B-A3B-Instruct-2507 (familia Qwen, distinta de Gemma; *mixture of experts* de unos 3B de parámetros activos; variante sin modo de razonamiento), en GGUF Q5_K_M (cuantización de unsloth, repositorio `unsloth/Qwen3-30B-A3B-Instruct-2507-GGUF`, *commit* `eea7b2be5805a5f151f8847ede8e5f9a9284bf77`; pesos originales de Qwen con licencia Apache-2.0), con llama.cpp **b12110** (commit `cd959bae9`; ZIP Vulkan x64 con SHA-256 `9732a5e4…6874f`) y backend Vulkan. Se fuerza `--device Vulkan0` (RX 9070 XT) para no repartir el modelo con la gráfica integrada. Parte de los expertos se descarga a la RAM del sistema (32 GB). Se descarta una cuantización por debajo de 4 bits porque distorsiona las probabilidades de los tokens en que se basa G-Eval.
   - Se registran el SHA-256 del archivo GGUF y el número de *build* de llama.cpp.
   - Puntuación ponderada por probabilidades (*logprobs*) de los tokens «1»–«5».
   - Los pasos de evaluación (*auto-CoT*) se generan una sola vez, se guardan y entran en el hash del prompt.
   - Integridad del GGUF: SHA-256 `74cf6e525344a184e59f8dbd1d18e59587f1a03eaff66f6b1fbd0ee3a53a3d68`, idéntico al publicado por Hugging Face (verificado el 04/11/2026).
   - Configuración del servidor: `-ngl 99 --n-cpu-moe 14 -c 8192 -np 1 --seed 744834978`. Las probabilidades se obtienen con `n_probs` (distribución completa de los tokens «1»–«5»).
   - Prueba de humo superada el 04/11/2026: una respuesta coherente obtuvo 4.97 y una incoherente 1.00, con masa de probabilidad de 1.00 en los tokens válidos y unos 0.8 s por evaluación.
   - Las peticiones se envían de una en una (sin paralelismo) y con la misma configuración durante toda la corrida.
   - **Segundo juez (multiverso):** gpt-oss-20b (familia OpenAI), en local, con el mismo procedimiento.
4. **Umbrales de las secciones 4 y 6:** aprobados sin cambios.
5. **Semillas:** cada semilla es el entero de los 8 primeros dígitos hexadecimales de SHA-256(`"tesis-v5|<uso>|20261104"`). Cualquiera puede recalcularlas.

| Uso | Etiqueta | Semilla |
|---|---|---|
| Muestra de G-Eval | S1-geval-muestra | 744834978 |
| Partición I1 / I2 / I3 / I4 / I8 | S2-particion-I1 … I8 | 1007565674 / 251796873 / 4031572431 / 1299512753 / 205468851 |
| Inyección I3 / I4 / I8 | S3-inyeccion-I3 … I8 | 1184874952 / 4288237381 / 3495209115 |
| Selección de ítems de los lotes | S4-lotes | 440822944 |
| Bootstrap | S5-bootstrap | 802858525 |
| Orden por evaluador | S6 | se deriva del código del formulario (FNV + mulberry32), igual que en v2 |

Se conservan sin cambios las semillas ya usadas: los dados (campaña | turno | habilidad) y la partición de persona2 (20261105).

6. **Contingencia del juez de G-Eval** (fijada antes de medir):
   1. **Primero se valida el juez local** Qwen3-30B-A3B-Instruct-2507 con el lote B (criterio) y con las perturbaciones (sensibilidad).
   2. **Si no supera los umbrales,** se aplica **una sola vez** el juez de contingencia: `meta-llama/Llama-3.3-70B-Instruct` en DeepInfra, sobre el mismo lote B y las mismas perturbaciones. Es de la familia Meta, distinta de Gemma.
      - Condiciones previas: que la API devuelva *logprobs* (se comprueba con una llamada de prueba) y que el precio oficial permita completar la muestra con el saldo disponible (USD 4). Si no se cumplen, se omite este paso.
   3. **Si el juez de contingencia supera los umbrales,** se usa para toda la muestra de I1 e I2.
   4. **Si no los supera,** I1 e I2 quedan como exploratorios.
   - El uso del juez de contingencia se reporta como desviación (sección 9). Con saldo limitado no hay segundo juez en el multiverso; se declara.
7. **Contingencia del modelo NLI** (fijada antes de medir):
   1. **Modelo principal:** τ se calibra con los errores inyectados de **desarrollo**, y el instrumento pasa o no pasa con los de **prueba**.
   2. **Si falla,** se evalúa **una sola vez** el segundo modelo declarado (XLM-RoBERTa-large-XNLI), con los mismos datos y umbrales.
   3. **Si ambos fallan,** CL-1 y CL-2 quedan sin instrumento confirmatorio, y H1b y H1e sin decisión confirmatoria. Opcionalmente, se puede ajustar un modelo con datos de NLI en español; ese modelo es un **instrumento nuevo** y solo puede reportarse como **exploratorio**. La adaptación de un modelo NLI con datos nativos en español para narración interactiva se declara en **Recomendaciones** como trabajo futuro.
   - Fuente pertinente sobre los artefactos de traducción en NLI multilingüe: Artetxe, Labaka y Agirre (2020), EMNLP ✅ 10.18653/v1/2020.emnlp-main.618.
   - **Verificación de la condición previa (04/11/2026):**
     - DeepInfra devuelve el *logprob* del token elegido, pero no `top_logprobs`.
     - No admite `n` > 1 por petición (HTTP 422).
     - Además, sirve `Llama-3.3-70B-Instruct-Turbo` en lugar del modelo solicitado.
     - Sin la distribución de probabilidades, G-Eval exigiría unas 20 peticiones por ítem (≈ USD 60), por encima del saldo.
     - **Conclusión: la condición previa no se cumple y el juez de contingencia se omite.** Se reporta en la sección 9.
     - Costo total de la verificación: < USD 0.001.
9. **Contingencia de idioma (traducción, solo si se necesita):** si un instrumento en español no supera su validación por causas atribuibles al idioma, se puede añadir un brazo *translate-test* (Conneau et al., 2018 ✅).
   - Las oraciones necesarias se traducen al inglés con un traductor automático determinista y publicado, sin LLM y con decodificación greedy.
   - La traducción se valida pasando también los errores inyectados por el traductor, más una revisión de 100 turnos por los autores según las guías de la ITC.
   - Este brazo es **secundario**: si discrepa del español, manda el español.
10. **Semillas:** elegidas por Claude con la regla SHA-256 del punto 5, aceptada por los autores.

**Riesgo declarado:** G-Eval se validó originalmente con GPT-4. Un juez local de menor tamaño puede correlacionar menos con los humanos. El umbral de ρ ≥ 0.40 (sección 4) decide, de antemano, si I1 e I2 quedan como confirmatorios o exploratorios.

---

## 9. Registro de desviaciones y anexo de instrumentos no validados

**Anexo: «Instrumentos propuestos durante la investigación que no alcanzaron validación suficiente».** Para cada uno se indica qué medía, la evidencia que obtuvo (Anexo 4) y el motivo de retiro:

| Instrumento | Motivo |
|---|---|
| Respuesta a la acción (z); solapamiento crudo | Propio, sin respaldo publicado; lo reemplaza I2 |
| Anclaje coseno (con y sin nombres propios) | Propio; confunde anclaje con estancamiento |
| Nombres no reconocidos | Propio; falsos positivos sin depurar |
| Pifia narrada como éxito | Propio; tasa cercana a cero; no reconoce la negación |
| PNJ inactivo, inactivo refinado y primera mención (Kaplan-Meier) | Regla propia del principio de DNLI; lo reemplaza I4 |
| Jericho-QA (recuerdo de cambios de estado) | Solo discrimina en cambios de condición; lo reemplaza I4 |
| ECR (Roemmele et al., 2017, *workshop* 📄) | Saturado cerca de 1; sede débil |
| Ciclos de ubicación, relojes, Jaccard, recuerdo semántico (bge-m3) | Saturados o indistinguibles del azar |
| TTR y bigramas por turno; frases repetidas | Confundidos por la longitud; los reemplazan I5–I7 |
| Legibilidad (Fernández Huerta, Szigriszt-Pazos/INFLESZ) | Sin dirección de mejora; INFLESZ validada en textos sanitarios |

**Exploratorios que se conservan:** Papalampidi C/V (ICML 2022, PMLR 162:17278–17294 📄) y ConStory-Checker (submuestra).

**Desviaciones respecto del plan original de la tesis**, cada una con su justificación:
- cambio de la batería;
- persona2 v2b → v4.1;
- descarte de la ronda humana 1, por respuestas no sinceras declaradas por un evaluador;
- incorporación del análisis multiverso.

---

## 10. Congelamiento

| Elemento | SHA-256 | Fecha | Aprobado por |
|---|---|---|---|
| Este documento | en `plan_instrumentos_v5_congelado.sha256` | 04/11/2026 | Author A |
| Prompts de G-Eval (I1, I2) | (pendiente) | | |
| Plantillas de premisas NLI (I3, I4) | (pendiente) | | |
| persona2 v4.2 (`recalcular_persona2_v42.py`) | `3528877e0dd582663fac9d4effdaf3ffa573edbd21409bf1209c04f81b6b8523` | 04/11/2026 | Author A |
| Código de I1–I7 | (se congela antes de correrse sobre el corpus) | | |

---

## Referencias de este plan
- **✅ Verificadas en Crossref o DataCite el 04/11/2026:** todas las que llevan DOI arriba, más Callison-Burch et al. (2022) 10.18653/v1/2022.emnlp-main.637, Zhou et al. (2023) 10.18653/v1/2023.acl-long.624 y Barzilay y Lapata (2008) 10.1162/coli.2008.34.1.1.
- **⚠ Por verificar:**
  - Ortony, Clore y Collins (1988): las listas de emociones se tomaron de Steunebrink, Dastani y Meyer (2009, Tabla 1, «copied from the book»). Hay que cotejarlas con el libro (préstamo en Internet Archive, isbn_9780521386647) y resolver la discrepancia entre «pity» y «sorry-for». El léxico de la regla EV ya se alineó con OCC (v4.2).
  - Genette (1989): las pp. 244–246 de la focalización solo constan en fuentes secundarias (Cuvardic García, 2014). Se cita el capítulo «Modo» de «Discurso del relato».
- **✅ Cerradas el 04/11/2026:**
  - Holm (1979): 6(2), 65–70, confirmado en la portada de metadatos de JSTOR.
  - Romano et al. (2006): se cita a través de `rstatix` y de `effsize` (Torchiano, 2016, Zenodo [DOI withheld for review]).
  - Laurer et al. (2024): leído; no incluye español.
  - Aiken (1985): fórmula (p. 133) y valor crítico para n = 5 y c = 4 (Tabla 1, p. 134), leídos en el original.
  - Penfield y Giacobbi (2004): fórmula del IC por puntaje (Ecs. 2–3, p. 217), leída en el original.
  - Messick (1995): seis aspectos (p. 745), leídos en el original.
  - ITC (2018): directrices TD-1 a TD-4, leídas en el original.
  - Covington y McFall (2010): cálculo y ventana recomendada (pp. 96–97), leídos en el original.
  - Cohen (1960): DOI 10.1177/001316446002000104 en Crossref.
  - Shrout y Fleiss (1979), que es la fuente del CCI(2,k) («Decision 3», p. 426): DOI 10.1037/0033-2909.86.2.420 en Crossref.
  - Artetxe et al. (2020): en Crossref.
  - Holm (1979): JSTOR 4615733.
  - Papalampidi et al. (2022): PMLR 162:17278–17294, https://proceedings.mlr.press/v162/papalampidi22a.html.
  - Guinaudeau y Strube (2013): ACL 2013, pp. 93–103, https://aclanthology.org/P13-1010/ (sin DOI).
  - Krippendorff (2004): Sage, ISBN 978-0-7619-1545-4.
  - AERA, APA y NCME (2014): AERA, ISBN 978-0-935302-35-6.
  - Genette (1989), *Figuras III* (C. Manzano, trad.), Lumen.
  - Starter Set Rulebook (2020), p. 4.
