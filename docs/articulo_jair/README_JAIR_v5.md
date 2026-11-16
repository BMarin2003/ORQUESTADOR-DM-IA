# Artículo JAIR, versión v5 (15/11/2026)

**Archivos de esta carpeta**

| Archivo | Qué es |
|---|---|
| `main_v5.tex` | Manuscrito en inglés, IMRyD, con resumen estructurado. Reemplaza a `main.tex` (01/11), que **no se borra**. |
| `main_v5.pdf` | Compilación de verificación (14 páginas). |
| `refs.bib` | Las 41 referencias anteriores + 21 nuevas (62 en total). |

**Marcas dentro del texto**

| Marca | Color | Qué significa |
|---|---|---|
| `\RES{...}` | Azul | Hueco que se llena **solo** con la salida de `analisis_confirmatorio_v5.py` y `multiverso_v5.py`. No se llena a mano ni antes de que se libere el candado. |
| `\PEND{...}` | Naranja | Paso de validación o dato administrativo que todavía falta. |

---

## 1. Por qué no se podía enviar el borrador del 01/11

El borrador anterior se escribió sobre la **batería previa**. Si se enviaba tal cual, contradecía el plan v5 y la tesis.

| Lo que afirmaba el borrador | Estado en v5 |
|---|---|
| «Respuesta a la acción (z)» como instrumento confirmatorio reactivo. | Es un instrumento propio y está en el anexo. Lo reemplazan I1 e I2 (G-Eval). |
| persona2 como «confirmatorio condicional», con el resultado 27/27 pares en el resumen. | Es I8 y está en el **anexo**: exhaustividad 0.26 con las plantillas de Luis. |
| Ningún instrumento longitudinal confirmatorio. | Ahora I4 es confirmatorio. |
| Sin prerregistro, sin invarianza entre brazos y sin la declaración de que v5 se congeló después de la batería previa. | Todo eso es ahora parte central del diseño. |

Un revisor que comparara el artículo con el repositorio (que es público y está sellado) encontraría la contradicción. En JAIR eso basta para un rechazo, y no hay segunda vuelta con revisiones mayores.

---

## 2. Cómo se reencuadró para apuntar a que se apruebe

**Título nuevo:** *Validate Before You Compare: A Preregistered Matched-Pairs Comparison…*

**Por qué este encuadre:**
- JAIR rechaza sin revisión los trabajos que «solo aplican técnicas conocidas».
- Una comparación MAS frente a monolítico con resultados mixtos es un aporte modesto.
- La **validación** sí tiene un hallazgo con valor general, que no depende de cómo salga G-Eval:
  - I3 llega a una precisión de 0.90 con errores inyectados, pero **0/40** de sus marcas son confirmadas por humanos en narración real.
  - persona2 recupera solo 0.26 de las usurpaciones redactadas por otra persona.
  - La lectura general: pasar una prueba de inyección es necesario pero no suficiente.
- Ese hallazgo, sumado a la invarianza entre brazos (algo que casi nadie prueba), convierte el artículo en uno **metodológico con un caso empírico**, que es lo que JAIR publica.

**Cuatro aportes (sección 1):**
1. El protocolo de pares controlados (memoria compartida).
2. El protocolo de validación prerregistrado con invarianza.
3. La evidencia de que la validez por inyección no se transfiere a la narración real.
4. Los resultados confirmatorios (hueco `\RES`).

**Lo que ya está escrito con cifras reales:** métodos, plan, umbrales, la Tabla 2 de validación (I3–I8), la normalidad y la sección «What validation changed».

**Lo que espera a G-Eval y al candado:**
- el estado de I1 e I2;
- la Tabla 3 (degradación) y la Tabla 4 (comparación);
- el multiverso;
- la discusión sustantiva;
- la conclusión;
- dos frases del resumen.

---

## 3. Respuestas para el formulario de envío (en inglés, pegar tal cual)

### 3.1 Why is your work important? (≤ 150 palabras: tiene 142)

> Multi-agent LLM architectures are increasingly adopted for interactive storytelling on the assumption that agent specialization improves narrative coherence, yet comparisons rarely hold the model, the memory and the scenario constant, and the automatic instruments they rely on are seldom validated for the language, genre or systems being compared. We contribute a preregistered, hash-frozen comparison of multi-agent and monolithic game masters over 27 matched pairs of 1,400-turn Dungeons & Dragons campaigns with a shared model and shared structured memory, in which every instrument had to pass thresholds fixed in advance on injected errors, blind human judgments on real output and between-arm equality of error before deciding any hypothesis. Two instruments that passed or approached synthetic tests failed on real narration, a result that bears directly on how narrative and dialogue systems are evaluated. All data, code and a timestamped verification manifest are released.

Cuando estén los resultados, conviene cambiar la penúltima oración por una que diga el hallazgo de la comparación, cuidando de no pasar de 150 palabras.

### 3.2 Closest JAIR papers (≤ 150 palabras: tiene 86)

> Riedl and Young (2010, JAIR 39) frame interactive and generated narrative as a balance between plot coherence and character believability; we test whether an architectural choice in LLM game masters moves that balance. Gatt and Krahmer (2018, JAIR 61) survey natural language generation and its evaluation, including the weak agreement between automatic metrics and human judgment that motivates our validation protocol. Gundersen, Helmert and Hoos (2024, JAIR 81) describe JAIR's reproducibility mechanisms; our preregistration, deviations log, hash manifest and single-command verifier are designed to meet them.

✅ Las tres referencias se verificaron en Crossref el 15/11 y están en el `.bib` y en el trabajo relacionado.

### 3.3 Prior publication

> This article has not been published or submitted elsewhere. Parts of the work are reported in the authors' undergraduate thesis at Universidad Privada Antenor Orrego (Peru), which is not a peer-reviewed publication. The preregistered plan, data and code are publicly available in the authors' repository.

Ajustar la redacción si la tesis ya está depositada en el repositorio de UPAO al momento del envío.

---

## 4. Lista de reproducibilidad

El borrador de las respuestas está en el **Apéndice A** del manuscrito. Hay que pasarlas al formulario oficial con la redacción exacta de cada ítem (Gundersen et al., 2024).

Datos que faltan:
- temperatura, *top-p* y tokens máximos de gemma-4-31B-it, tanto del orquestador como del jugador;
- llamadas, tokens, costo y horas por arquitectura (salen de `costo-por-arquitectura`).

---

## 5. Pendientes antes de enviar, por responsable

### Bloqueantes (sin esto no se envía)

- [ ] **Bryan y Luis:** traducción doble ITC → congelar rúbricas → `correr_geval.cmd` → lote B → invarianza (Zou) → estatus de I1 e I2.
- [ ] **Claude:** liberar el candado, correr el análisis confirmatorio y el multiverso, y llenar todos los `\RES` **con la salida textual**, sin redondeos nuevos.
- [ ] **Claude:** reescribir la discusión y la conclusión sin pasar de lo que deciden las familias.
  - Si I1 e I2 caen, Hg no se sostiene por construcción, y el artículo pasa a ser casi por completo metodológico. El encuadre actual ya lo soporta.
- [ ] **Luis:** commit y tag, y **release en Zenodo con DOI**. Llenar `\PEND{tag and Zenodo DOI}`.
- [ ] **Sello:** completar el anclaje en Bitcoin (`actualizar_ots.py`) y poner la altura del bloque.

### Formato JAIR (desk reject si falta)

- [ ] Pasar el texto a la **plantilla oficial** en Overleaf: https://www.overleaf.com/read/hycbzkdksrzz#8106d4.
  - Quitar `\RES`, `\PEND`, `xcolor`, `xurl` y `plainnat`, y usar el estilo bibliográfico que trae la plantilla.
- [ ] El PDF debe pesar menos de 15 MB.
- [ ] Los apéndices en línea (código y datos) requieren el formulario de liberación de código fuente **al aceptarse**.

### Resuelto el 15/11

- [x] Walter Cueva es **asesor, no autor**: se quitó de la lista de autores y va en los agradecimientos.
- [x] **Repositorio:** `github.com/BMarin2003/ORQUESTADOR-DM-IA`, **público**. Es el mismo repo del proyecto (`origin`) y no hace falta crear otro.
  - El trabajo está en la rama `cierre-brechas-2026-10`.
  - `main` está atrás (13/10).
  - El último push fue el 04/11 y hay 85 cambios locales sin commit.
  - Antes del release, Luis debe hacer commit, push y merge (o un tag en la rama) para que el DOI de Zenodo apunte al estado de los resultados.
  - `privado_no_publicar/` y `.env` están en `.gitignore`. El único consentimiento versionado es la plantilla en blanco.
- [x] **Parámetros de generación** (de `vertical_slice.py` y `vertical_slice_g1.py`), escritos en el Apéndice A.
- [x] **Jugador:** en los pares 1–3 usó Hermes-3-Llama-3.1-70B y desde el par 4 usa gemma, el mismo modelo que el DM. El borrador decía «otra familia de modelos», lo cual era incorrecto. Ya se corrigió en Métodos y se agregó a Limitations.
- [x] **Cómputo:** llamadas y segundos de modelo por turno (pares 7–27), escritos en el Apéndice A. No se registraron tokens.
- [x] **Referencias verificadas en Crossref:**
  - Laban et al. (2022) y D'Agostino (1970) están correctas.
  - Riedl y Young (2010, JAIR 39:217–268) y Gatt y Krahmer (2018, JAIR 61:65–170) están correctas; se agregaron al `.bib` y al trabajo relacionado.
  - Se agregó el DOI de Gundersen et al. (2024).
- [x] **I4, elegibilidad:** el análisis empareja los pares con un valor de campaña en ambos brazos (`analisis_confirmatorio_v5.py`, línea 49). La redacción quedó correcta.
- [x] **κ y α de los lotes C1, C2 y C3:** se llenaron desde `resultados_lote_C.json`. Falta el lote B.

- [x] **ORCID** (verificados en pub.orcid.org el 16/11): Bryan Marin Yupanqui 0009-0001-0637-5095 y Luis David Mostacero Cieza 0009-0007-8318-5782. Ya están en el manuscrito.

### Pendiente de Bryan

- [x] **Costo** (CSV de DeepInfra de agosto a octubre): la generación fue en septiembre y costó USD 118.47, con 713.4 M de tokens de entrada y 30.5 M de salida. Ya está en el Apéndice A.
- [x] **Financiamiento:** no hubo. Los autores cubrieron el costo en partes iguales; así quedó en los agradecimientos.
- [ ] Revisar la redacción de «Use of AI Tools».

### Opcional (sube la probabilidad de aceptación)

- [ ] Una figura con la tasa por bloque de I4 y de MTLD en G1 frente a G2, cuando estén los resultados.
- [ ] Un ejemplo cualitativo de un falso positivo de I3: un hecho de apariencia y una oración no relacionada, traducidos al inglés.
  - Es el argumento más convincente para el revisor.
  - No debe incluir datos de los evaluadores.

---

## 6. Riesgos de rechazo y cómo se cubren

| Riesgo | Cobertura en el texto |
|---|---|
| «Solo aplica técnicas conocidas» (desk reject). | El aporte 3 es un hallazgo empírico sobre la validez, y el aporte 2 (la invarianza) es poco común. La carta lo subraya. |
| «Un solo modelo, un idioma, un jugador LLM». | Se declara en Limitations; el encuadre no pretende generalizar más allá. |
| «v5 se congeló después de ver datos». | Se declara en la sección 4 (*Disclosure*) y en Limitations, antes de que el revisor lo encuentre. |
| «Poca potencia longitudinal». | Se declara: I4 cuenta con 10 pares y deja contradicciones sin marcar (10 de 17 no marcados muestreados eran contradicciones; el recall no se puede estimar). |
| «Acuerdo humano bajo en C1». | Se declara en Limitations. Hay que reportar κ y α con la advertencia de prevalencia. |
| «JAIR no acepta revisiones mayores». | Por eso el artículo se envía **solo** con todos los `\RES` llenos y sin ningún `\PEND`. |
