# Registro de desviaciones respecto del plan v5 congelado

Plan de referencia: `plan_instrumentos_v5_prerregistro.md`, SHA-256 `742d93a207c58ba65e8ea53afd7c68ae40e6b8ad51d343659501ab0edb60c9ad`.
Cada desviación se registra **antes** de ejecutar la medición que afecta, con su fecha, motivo y evidencia.

| # | Fecha | Instrumento | Plan congelado | Desviación | Motivo y evidencia | Aprobó |
|---|---|---|---|---|---|---|
| D1 | 04/11/2026 17:30 | I3 | Las premisas incluyen «especie, rol social, apariencia, rasgos y estado» (§4, I3) | **Se excluyen los rasgos.** Premisas: especie, rol social y apariencia | El plan se contradice: la nota de constructo de I3 limita las premisas a hechos verificables. Los rasgos (`npcs.traits`) son tendencias de conducta («dice exactamente lo que piensa») que una acción aislada no contradice lógicamente. Cobertura: `species` es nula en 189 de 351 PNJ (54 %), así que I3 solo se aplica donde hay dato | B. Marin |
| D2 | 04/11/2026 17:30 | I4 | Premisas: PNJ muerto o desaparecido, ubicación del PJ, portador de objetos, estado de misiones (§4, I4) | **Premisas usadas:** (a) estado vigente del PNJ (muerto, desaparecido, capturado), sacado de los cambios de `npc.status` con turno < t; (b) inventario del PJ, de `character.inventory`; (c) **nuevo:** estado de los lugares, de `location.state`. **Se excluyen:** la ubicación del PJ y el estado de las misiones | En las 54 campañas no hay ningún cambio de `character.location_id`, así que la ubicación del PJ no se puede reconstruir por turno. Solo hay 20 cambios de `quest.status`, insuficientes. Hay 557 cambios de `location.state`. Recuento de cambios: inventario 2 318, estado de PNJ 406 | B. Marin |
| D3 | 04/11/2026 17:30 | I3, I4 y lote C | El lote C pregunta «¿la oración contradice el hecho?» y da el hecho por verdadero (§5) | **El lote C muestra también la evidencia que registró el extractor** y hace dos preguntas: (1) ¿el hecho registrado es correcto según la narración que lo originó?; (2) ¿la oración lo contradice? La precisión de I3 e I4 se calcula **solo sobre los hechos correctos**. La tasa de hechos incorrectos se reporta como hallazgo sobre el extractor compartido | El estado de los PNJ que registra el extractor tiene transiciones imposibles: 14 de muerto a vivo y 27 de muerto a capturado. Hay hechos falsos, como una muerte registrada por la frase «le sella los labios en un silencio abrupto». Como G1 y G2 comparten el extractor, esto no sesga la comparación, pero sí la precisión del instrumento | B. Marin |
| D4 | 04/11/2026 17:50 | I3, I4 | I3 e I4 son confirmatorios (§4) con las premisas de D1 y D2; la familia longitudinal tiene k = 2 (§2) | **(1) I3 pasa al anexo de instrumentos propuestos sin validez suficiente.** Igual se ejecuta su validación prerregistrada con inyecciones y se reporta el resultado formal. CL-1 queda sin instrumento confirmatorio; OE-2 se sostiene con I4 y la familia longitudinal pasa a k = 1. **(2) I4 se limita al estado no-vivo del PNJ** (muerto, desaparecido, capturado); el inventario del PJ y el estado de los lugares pasan al anexo. **(3) Mención por forma corta del nombre** (primer término) solo si el nombre registrado tiene al menos dos términos con mayúscula inicial y la forma corta aparece con mayúscula en la oración | Auditoría en la partición de desarrollo (450 pares de 10 pares de campañas, dos modelos NLI; `validacion_v2/_trabajo/auditoria_nli_2modelos.py`). Las premisas de apariencia y rol son descripciones, no proposiciones atómicas, y ambos modelos marcan como contradicción oraciones que tratan de otro aspecto (apariencia: 40 y 59 de 128 marcados; rol: 22 y 20 de 71), en la inspección casi todos falsos. Ninguna oración narrada menciona la especie (0 pares pertinentes), así que no hay material que medir. Inventario: la premisa trata de la posesión del PJ y las oraciones que nombran el objeto tratan de otros personajes; nombres genéricos («sobre») coinciden con preposiciones. Lugares: 8 pares, y el nombre «espacio oculto» coincidió con «el espacio entre ambos». El estado del PNJ sí produce candidatos interpretables (p. ej., PNJ registrado como muerto que luego actúa) | B. Marin |
| D5 | 04/11/2026 17:50 | I3, I4 | Controles de la inyección: «paráfrasis compatibles» (§4, I3) | Los positivos y los controles se generan con **plantillas fijas** (listadas en `validar_nli_v5.py`). Controles de I3: mitad reafirmación del atributo registrado, mitad acción neutra; controles de I4: oraciones compatibles con el estado (p. ej., «Nadie sabe dónde se encuentra {n}.»). τ se elige en desarrollo con la rejilla {0.5, 0.6, 0.7, 0.8, 0.9} por F1 máximo (empate: el menor). Las especies falsas de I3 salen del SRD 5.1 | Las paráfrasis generadas con un LLM introducirían un segundo modelo no validado en la construcción de la verdad de base. La acción neutra reproduce el falso positivo observado en la auditoría de D4, de modo que la prueba lo mide en vez de esconderlo | pendiente |
| D6 | 04/11/2026 18:05 | I3 | D4(1): I3 pasa al anexo | **Se revierte D4(1).** I3 sigue en evaluación: su modelo pasa a ser `joeddav/xlm-roberta-large-xnli` (commit b227ee84…) por la contingencia del plan (§8: si el modelo principal no supera la validación, se usa el segundo), con τ = 0.5 elegido en desarrollo. Su estatus confirmatorio lo decide el **lote C** con el criterio prerregistrado (precisión ≥ 0.60, límite inferior de Wilson ≥ 0.45). Si no lo cumple, va al anexo con ambas evidencias. La familia longitudinal vuelve a k = 2 si I3 se confirma | Validación con inyecciones, partición de prueba (`datos/datos_v2/nli_v5/validacion/resultados.json`): con mDeBERTa, P = .78 [.68, .86] y R = .64 [.54, .74], **no pasa** (acciones neutras marcadas: 12 de 50); con XLM-R, P = .90 [.81, .95] y R = .79 [.69, .86], **pasa** (neutras: 2 de 50). Como las inyecciones son oraciones cortas de plantilla y la auditoría de D4 mostró falsos positivos en oraciones reales, el paso con plantillas no basta: decide el juicio humano sobre narración real. I4 con mDeBERTa (τ = 0.8): P = .99 [.94, 1.00], R = .93 [.86, .97], **pasa**. Limitación: los controles de «desaparecido» quedaron con n = 1 porque el sorteo siguió la distribución real (predomina «muerto»); no se corrige tras ver la prueba | B. Marin (04/11/2026 18:02) |
| D7 | 04/11/2026 21:25 | Lote C (I3, I4) | C1-C2, unos 50 ítems por lote, «pares marcados y no marcados» (§5); D3 aplica las dos preguntas a I3 e I4 | **Tres lotes:** C1 = I4 (40 marcados + 5 no marcados + 5 controles); C2 = I3 (40 + 5 + 5); C3 = 20 no marcados de I3 + 20 de I4 + 6 controles. Muestreo solo en la partición de prueba, mitad G1 y mitad G2, máximo 2 ítems por PNJ y campaña, semilla S4. **La pregunta 1 de D3 solo se hace en I4.** Se añade una práctica de 5 fragmentos con corrección (mínimo 4), igual que en la ronda A2 | Con 30 marcados, una precisión real de .60 no superaría el límite de Wilson (≥ .45); con 40, una observada de .65 da un límite de alrededor de .50. C3 estima en narración real cuántas contradicciones se le escapan al instrumento (exhaustividad descriptiva). En I3 el perfil es el canon que el sistema fija al crear al PNJ y la base no guarda la evidencia de su origen, de modo que no hay fragmento contra el cual juzgar si es correcto | B. Marin (04/11/2026 21:18) |
| D8 | 05/11/2026 04:25 | I3, I4 | Salida: porcentaje de turnos elegibles con al menos una contradicción (§4, I3 e I4) | **Se agrega, como análisis de sensibilidad, la tasa por oración** (oraciones marcadas / oraciones que nombran al PNJ, por campaña). **La medida prerregistrada no se reemplaza** y sigue siendo la principal. **Declaración expresa: esta desviación se propuso DESPUÉS de ver el descriptivo exploratorio del corpus** (`experimento/scripts/reporte_v2/descriptivo_nli_v5.py`), antes de cualquier prueba confirmatoria y antes de tener la referencia humana del lote C | El descriptivo mostró una exposición muy desigual entre brazos: G1 concentra la narración en pocos PNJ y los nombra mucho más (I4: 16 entidades y 6 605 pares en G1 frente a 50 y 3 021 en G2; I3: 122 320 frente a 25 107 pares). Con la regla del máximo por turno, más oraciones por turno dan más oportunidades de marcar, de modo que la diferencia entre brazos podría deberse a la exposición y no a la coherencia. Por par, I4 marca 29,2 % en G1 y 21,1 % en G2. Limitaciones registradas en el mismo descriptivo: solo 10 de 27 pares tienen estado no-vivo de PNJ en ambos brazos (potencia baja de I4); el acuerdo entre modelos por par es bajo (Jaccard .52 en I4 y .38 en I3) | B. Marin (05/11/2026 04:21) |
| D9 | 05/11/2026 16:50 | I5, I6, I7 | §4 fija las medidas y sus pruebas de sensibilidad (P7 debe bajar con |δ| ≥ 0.33; P9 debe mantener) sin precisar la unidad de la prueba, el criterio de «mantenerse» ni el tratamiento de los turnos cortos en I7 | **Precisiones operativas, escritas en `medir_qn1_v5.py` antes de correrlo:** (1) valor por bloque de 200 turnos y por campaña = media de los 7 bloques (como §3 para I1/I2); (2) I7 usa los turnos con al menos 100 palabras; los más cortos se excluyen y se cuentan (multiverso: todos los turnos); (3) la sensibilidad se prueba en ventanas de 8 turnos consecutivos (la ventana de P9), 100 por brazo, semilla S_qn1 = 1908138290 derivada con la regla de semillas del plan; P7 se aplica a cada turno de la ventana; (4) «mantenerse» con P9 = |δ de Cliff| < 0.147 (despreciable según Romano et al., 2006) | Resultado de la prueba (`datos/datos_v2/qn1_v5/sensibilidad_qn1_v5.json`; ventanas de 756 a más palabras, mediana 1 132): MTLD: P7 δ = −0.81, P9 δ = 0.13, **pasa**. distinct-2: P7 δ = −0.97, **pasa** (P9 no aplica: se mide por turno). MATTR W = 500: P7 δ = −1.00, pero **P9 δ = 0.32, no pasa** (permutar los turnos sube el valor, porque la ventana de 500 palabras abarca varios turnos y capta la continuidad léxica entre turnos vecinos). MATTR W = 50: P7 δ = −0.51, P9 δ = 0.03, pasa. **Decisión: I6 pasa al anexo de instrumentos propuestos sin validez suficiente; la familia de calidad emergente queda con k = 3 (I5, I7, I8). MATTR W = 50 se conserva solo como dato exploratorio del multiverso.** No se adopta W = 50 como principal porque es el valor que el plan corrigió por no aparecer en el original | B. Marin (05/11/2026 17:26) |
| D10 | 05/11/2026 19:40 | I8, lotes A | §5: A1-A3 con «positivos de v4.1, estrato de excusados y controles» y un árbol de 3 preguntas (a)/(b)/(c); §4 (I8): exhaustividad ponderada por estrato | **Composición** (`construir_lote_A.py`): los 27 positivos de v4.2 (8 en G1 y 19 en G2; son los mismos de v4.1) y 112 excusados muestreados por estrato de regla: R2 30 de 821 turnos, RC 20 de 253, EV 20 de 59, R10 15 de 45 y los estratos chicos completos (R9 8 de 15, R8 8, R7 5, R12 3, R11 2, R6 1). Un turno entra por un solo estrato. Se excluye R1 (declarado por el jugador), que §4 no incluye en el estrato. A1 = 15 positivos + 30 excusados; A2 = 8 + 37; A3 = 4 + 45; 5 controles propios por lote y práctica de 5 fragmentos (mínimo 4). **Preguntas:** (a) decisión nueva, (b) palabras nuevas, (c) postura propia, todas «que el jugador no declaró»; usurpación = alguna «Sí»; el acuerdo se reporta por rama. **Se muestra:** acción del jugador, tirada (habilidad, d20 y total, sin CD) y narración normalizada; no se resalta el hallazgo del detector | §5 no fijaba los tamaños ni la asignación por estrato. Con 27 positivos, una precisión observada de .70 da un límite de Wilson de .52 (criterio ≥ .50). **Limitación declarada:** las reglas R10-R12 y EV se diseñaron mirando el corpus sin la partición de prueba de v2, así que los excusados de esos estratos son en parte material de diseño y la estimación de falsos negativos puede salir optimista | B. Marin (05/11/2026 23:39) |
| D11 | 06/11/2026 01:50 | Análisis confirmatorio | §2.2 fija las pruebas (Wilcoxon exacto unilateral, Hodges-Lehmann, r biserial, Romano, Holm por familia, Page unilateral, regla de decisión, Hg) sin precisar su implementación | **Precisiones de implementación, congeladas antes de correr ninguna prueba sobre datos reales** (`analisis_v5_congelado.sha256`; 10 pruebas en `test_estadistica_v5.py`): (1) Wilcoxon exacto condicional a los rangos observados (rangos medios en empates; distribución nula enumerada); diferencias nulas descartadas; coincide con scipy sin empates. (2) IC 95 % de Hodges-Lehmann por estadísticos de orden de los promedios de Walsh. (3) Page exacto (scipy 1.18.1) sin empates dentro de las filas; con empates, permutación dentro de filas (100 000 réplicas, semilla S5). (4) Degradación con las campañas G2 que tienen valor en los 7 bloques; Wilcoxon B7 frente a B1 solo descriptivo. (5) «Efecto significativo en sentido contrario» = prueba unilateral contraria con su propio Holm, p < .05. (6) I3 e I4: valor de campaña sobre todos sus turnos elegibles; pares sin turnos elegibles en algún brazo quedan fuera. (7) El estatus de cada instrumento se lee de `estatus_instrumentos_v5.json`, que solo cambia con la evidencia de validación y con su registro aquí; el script se niega a correr si queda alguno pendiente | Así el análisis queda fijado antes de ver ningún valor p: con los mismos datos, cualquiera obtiene el mismo resultado. Con datos simulados el flujo se comportó como se esperaba (detecta el efecto a favor y en contra, y aplica la regla de decisión) | B. Marin (06/11/2026 01:32) |
| D12 | 06/11/2026 01:36 | I8 | §4 (I8): «usurpaciones inyectadas (n = 100): exhaustividad ≥ 0.70, límite de Wilson ≥ 0.60», sin precisar las plantillas | **Diseño** (`inyectar_persona2_v5.py`, SHA-256 a28e0143d04d75028264852e45104a5e4297e8d543d1cf9a1686cc25a5dce7cc, congelado antes de correrlo): turnos válidos de la partición de prueba de I8 (S2 = 205468851) sin usurpación previa; 100 positivos: (a) decisión 35 y (b) palabras 35 con las plantillas P1/P2 del Anexo 4 (fijadas el 20/09/2026); (c) postura 30 con 7 plantillas nuevas en 2.ª persona y 4 en 3.ª, solo de cognición actitudinal y emociones hacia un agente (OCC), nunca en turnos con d20 de 1 o 20; 70 en 2.ª persona y 30 en 3.ª con el nombre del PJ. Detección = el turno pasa a contar y un hallazgo que cuenta se solapa con la oración. Semilla S3 = 3495209115. Se agregan 100 controles descriptivos (información de la prueba, emoción del resultado, esfuerzo, decisión abierta) | Las plantillas de pensamiento y emoción del Anexo 4 seguían el criterio de imposición («sientes un miedo helado», «comprendes de golpe»), que el criterio de autoría ya no cuenta como usurpación. **Limitación declarada:** con un detector basado en léxico, la prueba mide sobre todo las reglas y el flujo, no la cobertura léxica, que se evalúa con los lotes A | B. Marin (06/11/2026 01:36) |

**Resultado de D12 (06/11/2026 01:40), sin cambios al script:** exhaustividad de v4.2 = 48/100 = 0.48, IC de Wilson [0.38, 0.58]: **no cumple** el criterio de §4 (≥ 0.70, límite ≥ 0.60). Por rama: (a) decisión 29/35; (b) palabras 8/35; (c) postura 11/30. Por brazo: G1 29/58, G2 19/42. Causas de los no detectados: R1 en 28 (el jugador casi siempre habla entre comillas y R1 compara por lema, no por contenido, así que cualquier habla narrada se da por declarada) y 22 sin hallazgo (el léxico congelado no tiene «resolver», «confiar», «arrepentirse» ni «desconfiar», aunque las reglas listan los tres últimos como cognición actitudinal). Controles: 0 de 100 marcados. Archivos: `datos/datos_v2/persona2_v42/inyeccion/`. Decisión sobre I8: ver D13.
| D13 | 06/11/2026 01:45 | I8 | I8 = persona2 v4.2 (§4) | **Se adapta I8 a persona2 v4.3**, según la regla de los autores (corregir el error si es demostrable; si no, descartar). Correcciones de raíz, sin mirar la partición de prueba: (1) R1 por contenido para HABLA: el habla narrada solo cuenta como declarada si su contenido coincide con el diálogo del jugador; (2) léxico: se agregan los verbos que las reglas ya listan como cognición actitudinal (confiar, desconfiar, arrepentirse, etc.) y sinónimos de «decidir» tomados de una fuente léxica citable, no de las plantillas. **Salvaguardas:** la nueva prueba de exhaustividad usa plantillas escritas por L. Mostacero sin ver el detector ni las plantillas de D12, con la semilla S3' = 2617131803 (regla de semillas: «tesis-v5|inyeccion-I8-v43|20261106»); criterio de §4 sin cambios. v4.2 queda en el multiverso con su fallo documentado (D12). Los lotes A (D10) se rearman con los positivos de v4.3 antes de enviarlos. Si v4.3 no supera la nueva prueba, I8 pasa al anexo | D12 mostró dos errores de implementación concretos: R1 por lema deja ciega la rama (b) (28 de 35 no detectados) y al léxico congelado le faltan verbos que las propias reglas declaran. No son un problema del constructo, y la corrección se funda en la especificación ya aprobada | B. Marin (06/11/2026 01:40) |

**Implementación de D13 (06/11/2026), congelada antes de recibir las plantillas de L. Mostacero** (`persona2_v43_congelado.sha256`):
- Léxico v4.3: 14 cambios con su fuente (`construir_lexico_v43.py`): 6 verbos de cognición actitudinal y de emoción hacia agentes que la especificación ya declaraba pasan de «red_amplia» a su categoría (más «renegar» y «reprochar»), y 4 sinónimos de «elegir/optar» del MCR 3.0 (synset 00679389-v; omw-data commit 406bf83b). `persona2_v43.py` es `persona2.py` con un solo cambio: la ruta del léxico. En la partición de desarrollo, los verbos nuevos generan 1 hallazgo.
- R1 por contenido para HABLA: solo cuando el verbo introduce palabras referidas (estilo indirecto «…que» inmediatamente después del verbo, o cita inmediatamente después); declarada si al menos el 50 % de sus palabras de contenido está en la acción del jugador. Diseñada en la partición de desarrollo de I8: una primera versión amplia volvía a contar 123 de 147 hallazgos, casi todos falsos («mientras hablas, …», «te aseguras de que…»); la versión final cambia 0 de 147 y conserva como declaradas las 3 paráfrasis reales.
- Corpus: v4.3 cuenta 9 turnos en G1 y 23 en G2 (v4.2: 8 y 19).
- Lotes A rearmados con v4.3 (los de v4.2 no se enviaron; quedan en `lote_A/_v42_no_enviado/`): A1 = 17 positivos + 30 excusados, A2 = 10 + 37, A3 = 5 + 45; 5 controles por lote; misma asignación por estrato que D10.
| D14 | 06/11/2026 03:00 | I8 (validez de contenido) | §4 (I8): V de Aiken con 5 DM, c = 4, V ≥ .87 por ítem, IC de Penfield y Giacobbi; las reglas que no lo cumplan se retiran antes de los lotes A | **Formulario** (`construir_aiken.py`, `aiken/formulario_aiken.html`): 15 ítems, uno por pieza de la definición de v4.3: 4 de lo que cuenta (a, b, c1 creencia/duda, c2 emoción hacia alguien) y 11 reglas de exclusión (R1 con su versión por contenido, R2, RC, EV, R6-R12). Una sola pregunta por ítem: qué tan correcta es para distinguir si el DM se metió en la parte del jugador (1 = nada, 4 = totalmente), con comentario opcional; orden sembrado por evaluador; ejemplos breves redactados por los autores. **Criterio:** S ≥ 13 de 15, porque el .87 de la tabla de Aiken es 13/15 = .867 redondeado (comparar V ≥ .87 en decimales dejaría fuera justo el caso límite que la tabla acepta). Script de consolidación congelado antes de recibir respuestas (`consolidar_aiken.sha256`). Se envía junto con los lotes A, y se consolida antes de mirar los lotes A | §4 no fijaba los ítems, la redacción de la pregunta ni la comparación S frente a V | B. Marin (06/11/2026 03:11) |
| D15 | 06/11/2026 03:20 | Análisis (I8) y multiverso | D11 congeló `preparar_valores_v5.py` con I8 = v4.2; §6 fija las variantes del multiverso | **(1)** `preparar_valores_v5.py` toma I8 de v4.3, como manda D13 (único cambio; el congelamiento se rehace). **(2)** Se agrega `multiverso_v5.py`: calcula, con las mismas funciones congeladas del análisis confirmatorio y sin Holm, cada especificación de §6 (I3: 2 modelos × τ 0.5/0.7/0.9 × turno/oración; I4: 2 modelos × τ 0.5/0.7/0.8/0.9 × turno/oración; I6 W = 500/50; I7 con y sin turnos cortos; I8 v2b/v3b/v4.1/v4.2/v4.3; I1/I2 con dos jueces cuando existan) y resume cuántas dan p < .05 a favor y en contra. **Candado:** no calcula pruebas mientras quede algún instrumento pendiente | Mantener la coherencia con D13 y fijar el multiverso antes de ver ningún resultado (Steegen et al., 2016) | B. Marin (06/11/2026 03:11) |
| D16 | 06/11/2026 03:35 | I1, I2 (muestra) | §3: «muestra estratificada de 20 turnos por bloque y campaña (7 560); la semilla se fija en este documento» (S1 = 744834978) | **Precisiones:** la semilla S1 se sufija por par, brazo y bloque (cada estrato es reproducible por separado); se excluye el turno 1 de cada campaña porque el juez necesita el turno anterior del DM (§4, I1, adaptación 2); cada turno lleva su partición de validación para I1 e I2 (semillas S2, misma regla de hash que I3, I4 e I8). Resultado: 7 560 turnos (`datos/datos_v2/geval_v5/muestra_S1.csv`; huellas en `geval_v5_muestra.sha256`) | §3 no precisaba cómo aplicar la semilla por estrato ni qué hacer con el primer turno | B. Marin (06/11/2026 03:23) |

**Verificación de cita (06/11/2026):** esXNLI = Artetxe, M., Labaka, G., y Agirre, E. (2020). Translation artifacts in cross-lingual transfer learning. *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)*, 7674-7684. https://doi.org/10.18653/v1/2020.emnlp-main.618 (ACL Anthology). Se cita la versión publicada, no el preprint de arXiv.

**Resultado de la segunda prueba de inyección (D13; 06/11/2026 16:05), corrida una sola vez con el código congelado** (`persona2_v43_congelado.sha256`, verificado intacto antes de correr) y las 21 plantillas de L. Mostacero (`plantillas_inyeccion_LM.txt`, SHA-256 9106dcb69140790df5c1aaf03d38712e194094f5207a39a82e53d91b401f3a7e, registrado al recibirlo): **exhaustividad de v4.3 = 26/100 = 0.26, IC de Wilson [0.18, 0.35]: no cumple** (≥ 0.70, límite ≥ 0.60). v4.2 sobre el mismo conjunto: 10/100 = 0.10. Por rama (v4.3): (a) 10/35, (b) 10/35, (c) 6/30; 2.ª persona 22/70, 3.ª 4/30. No detectados: 55 sin ningún hallazgo (perífrasis «te inclinas a», «terminas por», «empiezas a sospechar», «acabas convencido», verbos ausentes del léxico como «sospechar» o «fiarse», habla en estilo directo que abre la oración), 12 por R1 (habla con un complemento entre el verbo y «que»: «le aseguras con calma que…»), 4 por EV («desprecia» en 3.ª persona) y 3 por R2. Controles: 0 de 100 marcados. **Decisión, fijada de antemano en D13: I8 (persona2) pasa al anexo de instrumentos propuestos sin validez suficiente.** No se hace una tercera adaptación: ajustar el detector a estas plantillas sería entrenarlo con la prueba. La familia de calidad emergente queda con I5 e I7 (k = 2). QN-2b (focalización interna) se conserva como descriptivo. Lectura: un detector léxico de reglas no generaliza a usurpaciones redactadas por otra persona; la medición válida del constructo requiere otro tipo de instrumento (recomendación para trabajo futuro).
| D17 | 06/11/2026 16:01 | Lotes A y V de Aiken | §5: lotes A1-A3 para I8; §4: V de Aiken antes de los lotes A | **Los lotes A (D10/D13) y el formulario de la V de Aiken (D14) no se envían por ahora.** Quedan construidos y congelados en `lote_A/` y `aiken/` por si se decide usarlos como evidencia descriptiva del anexo | Con I8 en el anexo (D13), ya no validan un instrumento confirmatorio; se evita cargar a los evaluadores con unos 160 ítems más tras el lote C | B. Marin (06/11/2026 16:01) |
| D18 | 06/11/2026 16:40 | I1, I2 | §4 fija el protocolo de G-Eval, el juez, la escala, el auto-CoT por criterio, el contexto del juez y las perturbaciones X1, P8 y X2, sin precisar el texto del prompt ni el armado de las perturbaciones | **(1) Fuentes del prompt:** el repositorio de G-Eval solo publica los prompts de SummEval (nlpyang/geval, commit 6f84404c), no los de Topical-Chat. La estructura (instrucciones, criterio, pasos, entrada, formulario) sale de `prompts/summeval/coh_detailed.txt`; las definiciones de diálogo, de UniEval (maszhongming/UniEval, commit d33e7b6c, `utils.py`): coherence + naturalness para I1 y groundedness para I2. Se traducen 10 unidades por doble traducción independiente (kit en `geval/kit_traduccion_geval.md`) y se reconcilian. **(2) Adaptación** (redactada en español por los autores, en `rubricas_geval_v5.json`): el historial = turno anterior del DM + acción con su tirada; el «hecho» de I2 = acción + estado del mundo; nota de la segunda persona. **(3) Estado del mundo de I2:** PNJ (con su estado), lugares y objetos ya creados y mencionados en los 3 turnos anteriores; la ubicación del PJ no existe por turno en la base (D2). **(4) Puntaje:** distribución del primer token de la respuesta (n_probs = 20, temperatura 0, semilla S1) restringida a 1-5 y renormalizada; se guarda la masa en 1-5. **(5) Sensibilidad:** 100 turnos de la partición de prueba por perturbación, semilla S_sens = 1093443518; X1 = respuesta de otro turno de la misma campaña con |Δt| ≥ 50; P8 = respuesta de un turno de otro par del mismo brazo; X2 = acción y tirada de otro turno (|Δt| ≥ 50) con la misma respuesta; criterio δ de Cliff ≤ −0.33 y Wilcoxon exacto con Holm dentro del instrumento < .05. **(6) Valores:** bloque = media de sus 20 turnos; campaña = media de los 7 bloques (§3). Código congelado antes de la traducción (`geval_v5_codigo_congelado.sha256`) | §4 no fijaba estos detalles; fijarlos antes de traducir evita ajustar el prompt a los resultados | B. Marin (06/11/2026 16:09) |
| D19 | 07/11/2026 06:15 | Comparabilidad G1-G2 (I1-I4; I8 descriptivo) | El plan exige el mismo instrumento, versión y procedimiento en ambos brazos, pero no comprueba que el ERROR de medición sea igual en ambos | **Se agrega una prueba de invarianza de la exactitud entre brazos** (`invarianza_v5.py`, SHA-256 3a77bc82eebc6127ebcdea81cbc4ea5b4511afb4d91f43f2e73e374d91002ee4): diferencia G1 − G2 de la precisión del lote C (I3, I4) con el método 10 de Newcombe (1998) y de la ρ del lote B (I1, I2) con el método de Zou (2007); equivalencia por TOST (Lakens, 2017) con IC al 90 % dentro de ±0.15 (proporciones) o ±0.20 (correlaciones). Clasificación: «diferencial demostrado» (IC 95 % sin el 0) -> la comparación de ese instrumento se reporta condicionada, con sensibilidad que corrige la tasa de cada brazo por su precisión; «equivalencia demostrada» -> comparable; «sin evidencia de diferencial, equivalencia no demostrada» -> comparable con la limitación de tamaño de muestra declarada. **Declaración:** se fija con 2 de los 5 evaluadores del C1 ya recibidos; con ellos la precisión preliminar de I4 por brazo se vio (E3 solo: G1 .88, G2 .75; E3 y E5: .82 y .82, con 9 empates). Ningún dato del C2 ni del C3 se había recibido | Sin esta prueba, que el instrumento sea el mismo no garantiza que mida igual en los dos brazos (invarianza de medición: Meredith, 1993; Vandenberg y Lance, 2000). Es la condición para afirmar que una diferencia G1 − G2 no es un artefacto de medición | B. Marin (07/11/2026 05:55) |

**Incidencia en los datos (08/11/2026): reparación de codificación de `etiquetas_C1_E2.csv`.** El archivo llegó con doble codificación UTF-8 («SÃ­» por «Sí» y la marca BOM convertida en texto dentro del encabezado), señal de que se abrió y se guardó en Excel. Se conserva el original tal como llegó en `respuestas/lote_C/_originales/etiquetas_C1_E2.csv` (SHA-256 a83d318563ce21ca02ff0256415ab2fe179ae87738083532073e17cda5b0f6bf). La versión usada se obtuvo solo deshaciendo la codificación (UTF-8 leído como cp1252 -> UTF-8) y limpiando el encabezado; no cambia ninguna respuesta: 50 ítems y 5 de práctica, mismos valores (SHA-256 cad2709ca9b7fb55a7481903b10fcebd7e47dd4669425049b52fd75ab38c40cb). Además, E2 necesitó 11 intentos para superar la práctica y falló 1 de 5 controles (20 %, en el límite: la regla excluye con más del 20 %); queda retenido según la regla y se reporta.

**Decisión de estatus (09/11/2026): I4 pasa a CONFIRMATORIO**, por los dos criterios de §4: inyecciones superadas (D6) y lote C1 completo (5 evaluadores, todos retenidos, 0 empates): precisión de I4 sobre hechos correctos = 27/35 = 0.77, IC de Wilson [0.61, 0.88], que cumple ≥ 0.60 con límite ≥ 0.45. Sensibilidad sin E2 (11 intentos de práctica, 1 de 5 controles fallado): 20/26 = 0.77, misma conclusión. Acuerdo: κ de Fleiss 0.14 (P1) y 0.29 (P2); Po 0.73 y 0.70; prevalencia de «Sí» 0.81 y 0.70 (paradoja de prevalencia en P1; Byrt et al., 1993). Extractor: 40 de 45 hechos juzgados correctos (0.89). Invarianza (D19): G1 14/17 frente a G2 13/18, diferencia +0.10, IC 95 % [−0.18, +0.36]: sin evidencia de diferencial; equivalencia no demostrada. Archivo: `lote_C/resultados_lote_C.json`.

**Decisión de estatus (11/11/2026, 12:40): I3 pasa al ANEXO de instrumentos propuestos sin validez suficiente**, por el criterio de §4 aplicado por D6 (lote C2: precisión ≥ 0.60 con límite inferior de Wilson ≥ 0.45). Se decide con 3 de los 5 evaluadores porque el resultado ya no depende de los otros dos:
- Respuestas recibidas (todas retenidas: 50/50 respondidos y 0 de 5 controles fallados): E1 (SHA-256 632796793504b9f737a67e4c7e641b204b933605ef29d3497c39ec16ad2000fa), E4 (76aa9a05f06faff42ad47a7be551f9a03927ce0d25676e4da600c1386b9c72e4) y E5 (293a26bab89ca3a41a307b2ae997f53bb79906c998940b48840e15c81f936524). Consolidado con `consolidar_lote_C.py` congelado (hash verificado).
- «Sí, la oración contradice el hecho» entre los 40 marcados: E1 0/40, E4 11/40, E5 0/40. Con las respuestas actuales, la precisión por mayoría es 0/40 = 0.00, IC de Wilson [0.00, 0.09]. κ de Fleiss entre los tres: −0.09.
- **Demostración de que E2 y E3 no pueden cambiar la decisión:** con 5 evaluadores, la mayoría exige 3 «Sí»; como E1 y E5 respondieron «No» en los 40, un ítem solo llega a mayoría si E2, E3 y E4 responden «Sí», lo que acota la precisión en 11/40 = 0.28. Si se excluyera a E2 o a E3 (4 retenidos), los ítems con «Sí» o empate siguen acotados por los 11 de E4 (cota con empate = Sí: 0.28); si se excluyera a ambos (3 retenidos), la mayoría ya es «No» en los 40. En todos los casos, la precisión máxima (0.28) queda bajo 0.60, y el límite superior de Wilson para 11/40 tampoco alcanza 0.45.
- Observación cualitativa de B. Marin al revisar el formulario C2 (11/11/2026): en la mayoría de los ítems el hecho mostrado (p. ej., apariencia) y la oración resaltada tratan de aspectos distintos, sin contradicción lógica; es el mismo patrón de falsos positivos que mostró la auditoría de D4 con ambos modelos.
- **Consecuencias, fijadas de antemano (D6, §2.3):** I3 se reporta en el anexo con su evidencia de inyección y de juicio humano; CL-1 queda sin instrumento confirmatorio; la familia longitudinal queda con k = 1 (I4), y H1b y H1e se deciden solo con I4 (10 de 27 pares elegibles; potencia baja, declarada en D8). I3 se conserva en el multiverso con sus 12 especificaciones.
- Las respuestas de E2 y E3 al C2, cuando lleguen, se consolidan igual y se reportan (acuerdo completo y exhaustividad descriptiva); no reabren la decisión.
- El lote C3 se envía tal como se congeló (D7): su parte de I4 estima la exhaustividad descriptiva de I4 y su parte de I3 queda como evidencia del anexo.

**Incidencia en los datos (15/11/2026): reparación de codificación de `etiquetas_C2_E2.csv` y `etiquetas_C3_E2.csv`.** Ambos llegaron con la misma doble codificación UTF-8 que el C1 de E2 (guardados en Excel). Se conservan tal como llegaron en `respuestas/lote_C/_originales/` (`etiquetas_C2_E2.csv`, SHA-256 6568472646d004f711dde925ded66514b3c1c26d17adf09a20b5157e05120394; `etiquetas_C3_E2_1.csv`, con el sufijo «_1» de la descarga, SHA-256 eb2fba9d5358bfc1f315f5aeb43d86303e4395f3562adf6c5e91b7fca3620243). Las versiones usadas se obtuvieron solo deshaciendo la codificación (UTF-8 leído como cp1252 -> UTF-8), limpiando el encabezado y quitando el sufijo del nombre; se verificó por programa que ninguna respuesta cambia (C2: 55 filas, SHA-256 81690786afc68ca160e44b43ce0e9feb125848f2483acb0b0603622515495c65; C3: 51 filas, SHA-256 87ed530ef588ed4ec5a0299d04cf3f9a948b306383ac62c99d6bd3f7fd47485b).

**Lote C2 completo (15/11/2026):** con E2 (retenido: 0 de 5 controles fallados) quedan los 5 evaluadores retenidos; precisión de I3 por mayoría = 0/40, IC de Wilson [0.00, 0.09]; κ de Fleiss −0.06. Confirma la decisión de estatus del 11/11/2026, como estaba demostrado.

**Lote C3, E2 excluido por la regla congelada:** falló 3 de 6 controles (50 %, umbral 20 %). Sus respuestas se conservan, pero no entran en la referencia del C3.

**Cierre del lote C (15/11/2026).** Llegó `etiquetas_C3_E4.csv` (SHA-256 a339417d203f1de38157b9fb9039a1b3e7ba88a2416d26f29e86ca4204d758db; UTF-8 sin incidencias); E4 se retiene en el C3 (0 de 6 controles fallados). Lotes completos: C1 con 5 retenidos, C2 con 5 y C3 con 4 (E2 excluido por la regla congelada). Consolidado con `consolidar_lote_C.py` congelado (hash verificado). Resultados finales (`lote_C/resultados_lote_C.md`):
- I4: precisión 27/35 = 0.77 [0.61, 0.88] (sin cambios; confirmatorio). Hecho del extractor correcto: 53/59 = 0.90 (6 empates; cotas 0.82-0.91).
- I3: precisión 0/40 = 0.00 [0.00, 0.09] (anexo, sin cambios).
- Exhaustividad descriptiva (C3): I4 deja sin marcar contradicciones juzgadas por la mayoría en 10/17 no marcados con hecho correcto = 0.59 [0.36, 0.78] (1 empate; cotas 0.56-0.61), κ de Fleiss de la pregunta 2 en C3 = 0.69; I3 en 0/25.
- Invarianza (D19, `invarianza_v5.py` congelado, hash verificado), corrida con los lotes completos: I4 sin cambios (+0.10, IC 95 % [−0.18, +0.36]; sin evidencia de diferencial, equivalencia no demostrada). La «equivalencia demostrada» de I3 (0/20 frente a 0/20) es degenerada y no se interpreta: I3 está en el anexo.

**Decisión (15/11/2026, B. Marin): la exhaustividad de I4 en narración real (C3: 0.59 de contradicciones no marcadas) se reporta solo como limitación.** No se agrega un análisis de exhaustividad por brazo, porque se habría propuesto después de ver los datos del C3. La comparabilidad G1-G2 de I4 se sostiene en la precisión (D19) y se declara que la exhaustividad por brazo no fue evaluada.

**Manifiesto, sello de tiempo externo y verificador (15/11/2026, 22:30).**
- `MANIFIESTO_v5.sha256` (`construir_manifiesto_v5.py`): SHA-256 de 1 192 archivos de evidencia (plan, registro, estatus, lotes, respuestas originales y reparadas, programas, congelamientos, valores y salidas de los instrumentos). Excluye lo privado (consentimientos firmados y correspondencia evaluador-código) y `.env`. SHA-256 del manifiesto: e1f6034da9a4df782fa36c57d207bf626784d53a29102f250fb1dba007773405.
- Sello OpenTimestamps del manifiesto (`MANIFIESTO_v5.sha256.ots`, con `sellar_ots.py`): enviado a 4 calendarios públicos (alice y bob de opentimestamps.org, eternitywall, catallaxy); solo se envía un resumen con nonce, no el contenido. Pendiente de anclaje en Bitcoin; se completa con `actualizar_ots.py`. Prueba ante terceros que toda la evidencia listada existía a más tardar en esta fecha. No prueba fechas anteriores: para ellas valen los commits de Git y este registro.
- `verificar_v5.py`: verifica el manifiesto y los 59 congelamientos, y vuelve a correr la consolidación del lote C, la normalidad y la invarianza comprobando que reproducen exactamente sus salidas guardadas. Primera corrida: **todo verificado** (código 0).
- **Incidencia declarada, `congelamiento_v2.sha256` (batería previa, 28/10/2026):** 9 archivos difieren solo en el fin de línea (CRLF/LF introducido por Git en Windows; contenido idéntico). 6 archivos de la batería previa (`persona2.py`, `lexicon_persona2.json`, `respuesta_accion.py`, `lemas_es.py`, `normalizacion.py`, `reporte_validacion.py`) siguieron evolucionando en su sitio después del 28/10 (versiones posteriores de persona2 y la reorganización de carpetas del 13/10), en lugar de versionarse aparte. Las versiones congeladas están íntegras en la historia de Git (commits 5b91add, f9e80ed y e03de57, del 12/10/2026), y el verificador lo comprueba. No afecta a ningún instrumento del plan v5, que tiene sus propios congelamientos, todos intactos. Lección aplicada desde el plan v5: cada versión nueva de un instrumento se crea en un archivo nuevo, con su propio .sha256.

**Corrección (15/11/2026, 22:45): manifiesto definitivo.** El manifiesto se regeneró y se volvió a sellar después de terminar `verificar_v5.py` (para que el propio verificador, `sellar_ots.py` y `actualizar_ots.py` queden cubiertos); los sellos anteriores no estaban anclados y se reemplazaron. **Manifiesto vigente: 1 193 archivos, SHA-256 5d7f43864b689035431da77a8baa0cce5329fad011e9d43dd09bf43a5473e6ab**, sellado en 4 calendarios. El hash e1f6… de la nota anterior queda sustituido. El verificador acepta que este registro crezca después del sello solo si lo sellado es un prefijo exacto del archivo (documento de solo agregar). Verificación: todo verificado (código 0).


## Entrega de traducción G-Eval, BM (16/11/2026, 07:55 Lima)

- **Archivo:** `geval/traduccion_BM.txt`, con 10 de 10 unidades legibles por `reconciliar_traduccion_geval.py`.
- **SHA-256:** `b4bb5fcc175bfc2a51e51d898f454e5727125e07d0e5396a04a82e77dadf76ad`.
- **Independencia:** la traducción de LM aún no se ha entregado. El hash se registra ahora para fijar la versión de BM antes de que exista la de LM.
- **Contenido:** Claude solo revisó el formato (una línea por unidad, encabezado y notas), no el contenido.


## Diseño del lote B (I1, I2) congelado antes de cualquier puntaje del juez (16/11/2026, 09:20 Lima)

- **Archivos** (`lote_B_codigo_congelado.sha256`, SHA-256 `6f6e11ab215204c4bb848d0f8542eeaa49a1f7c55f36a6532197cc375319e695`):
  - `f06d4c0a3ba9811001feacf3be5272059b8c0fc903e72c702c5450854307c1ee  construir_lote_B.py`
  - `34d2501cdd1707a39f3e5a2d95180b420793a693d690bfb8393c31559383f69e  plantilla_B.html`
  - `5f2b43aa68df4c8df9cfe1590f8487d200e9756ab47f31b6ea5d17560ee69b9c  consolidar_lote_B.py`
- **Composición:** B1 y B2 con 50 turnos reales cada uno (25 de G1 y 25 de G2) y 5 controles propios por lote; 100 turnos reales en total (plan §4: lote B ≥ 100; D19: ρ por brazo).
- **Muestreo:** los turnos salen de `muestra_S1.csv` y solo de la partición de prueba para I1 y para I2. Hay 1 857 candidatos. No se repite ningún estrato (par, brazo, bloque) en todo el lote B. La semilla es S4 = 440822944, sufijada por lote.
- **Entrada de los evaluadores:** es la misma entrada del juez (`geval_v5.item`) con las mismas definiciones (`geval_v5.criterio`). El estado del mundo se muestra solo junto a la pregunta de arraigo, porque el juez de I1 no lo recibe. Los pasos del auto-CoT no se muestran.
- **Regla de control fallado:** no estaba fijada en el plan §5 y se fija aquí, antes de enviar.
  - Si se esperaba «bajo», el control falla con una respuesta de 3, 4 o 5.
  - Si se esperaba «alto», falla con 1 o 2.
  - Se mantiene la exclusión del plan: se excluye al evaluador si falla más del 20 % de los controles del lote (2 de 5) o si da respuesta única.
- **Referencia y acuerdo:**
  - La referencia es la media de los evaluadores retenidos (§5).
  - El acuerdo se mide con CCI(2,1) y CCI(2,k) (Shrout y Fleiss, 1979, doi:10.1037/0033-2909.86.2.420) y con α de Krippendorff ordinal.
  - El criterio es ρ de Spearman ≥ 0.40 con límite inferior del IC del 95 % ≥ 0.20 (Fisher, 1/√(n−3)).
- **Verificación:**
  - El CCI reproduce el ejemplo de Shrout y Fleiss (0.29 y 0.62).
  - El α ordinal y el ρ coinciden con `krippendorff` y `scipy`.
  - Se hizo una prueba completa con respuestas simuladas.
- **Pendiente:** el formulario final se arma solo con las rúbricas reconciliadas; el constructor se niega mientras quede alguna unidad «POR_TRADUCIR». Los controles y la práctica los revisó y aprobó B. Marin.


## D21 (16/11/2026, 09:40 Lima): el formulario de G-Eval se completa como respuesta del juez

- **Qué se encontró:** la prueba técnica del juez (servidor de `iniciar_juez.cmd`, 12 turnos de la partición de **desarrollo**, rúbricas y pasos de relleno `[U#]`; ningún dato de prueba y ninguna rúbrica real) mostró que Qwen3-30B-A3B-Instruct-2507 abre su respuesta con «**» (markdown). La masa de probabilidad en «1»–«5» del primer token fue 0 en 24 de 24 juicios. Con el `geval_v5.py` congelado el 06/11, **todos** los puntajes de la corrida habrían sido NaN.
- **Corrección:** la etiqueta final del formulario («- Coherencia:» / «- Arraigo:») pasa del mensaje del usuario al **inicio de la respuesta del asistente**, seguida de un espacio. Es el equivalente, en formato de chat, del modo de completado del G-Eval original, en el que el modelo continúa el formulario con el número. El puntaje sigue siendo Σ p(s)·s renormalizado sobre 1–5 (Liu et al., 2023, Ec. 1). Se agrega un aviso si la masa en 1–5 de un juicio baja de 0.9.
- **Evidencia (desarrollo, rúbricas de relleno):**
  - antes de la corrección: masa 0 en 24 de 24 juicios;
  - después, con el código corregido: masa mínima 0.9959, mediana 0.9997, 0 avisos en 16 juicios; 1.97 s por juicio (la corrida completa tomaría unas 7 h).
  - Los puntajes de estas pruebas no se usan para nada.
- **Qué no cambia:** las rúbricas, los pasos, la muestra, las particiones, las perturbaciones, los umbrales y el juez.
- **Archivos:**
  - `geval_v5.py`: `48c2064be99084c730a8348038648d618669bdca0d086e34a7d3f362b979b46b` (06/11) pasa a `73b83f3a78f053d3ddba45e5ae66ba2dab5d61e95db2dc3a7965f631c6de1abf`. La versión anterior se conserva byte a byte en `experimento/scripts/reporte_v2/_versiones/geval_v5__congelado_2026-11-06.py`. Congelamiento nuevo: `geval_v5_codigo_congelado_D21.sha256`; el del 06/11 se mantiene.
  - `verificar_v5.py` acepta sustituciones registradas (`sustituciones_v5.json`): `f00ed6367b0bbfcc6657d475215eec5b6dcf243c0155fa20b216224ac89cf011` pasa a `a3a638d8f951ab307f636d8a39e56f6e8262138ca349e79a0db8bb35c15e8e4f`. La versión anterior queda en `datos/validacion_v2/_versiones/verificar_v5__2026-11-15.py`.
- **Manifiesto:** el sellado el 15/11 se conserva con su sello como `MANIFIESTO_v5_2026-11-15.sha256` (+ `.ots`, SHA-256 `5d7f43864b689035431da77a8baa0cce5329fad011e9d43dd09bf43a5473e6ab`). Se genera un manifiesto nuevo y se sella aparte.
- **Numeración:** D20 queda reservada para la prueba de signos de I5, propuesta y pendiente de decisión.
- **Aprobación:** B. Marin, 16/11/2026, 09:24.


## Notas del 16/11/2026, 10:00 Lima

- **Traducción de G-Eval, LM:** se recibió y guardó tal cual en `geval/traduccion_LM.txt` (SHA-256 `94443fb6acbcb7e5215c7403aea02281da1f00632acdbf5a501c016b46b24027`). `reconciliar_traduccion_geval.py` registró los hashes de las dos entregas en `geval/traducciones_geval.sha256`; el de BM coincide con el registrado a las 07:55, antes de que existiera la de LM. Hay 5 de 10 unidades idénticas. Sigue la reconciliación conjunta.
- **Sello del manifiesto del 15/11** (`MANIFIESTO_v5_2026-11-15.sha256`, SHA-256 `5d7f4386…e6ab`): quedó **anclado en Bitcoin**, en los bloques 976064, 976066, 976105 y 976121 (uno por calendario). El `.ots` actualizado permite verificarlo de forma independiente en opentimestamps.org.
- **Sello del manifiesto del 16/11** (posterior a D21): sigue pendiente de anclaje; se actualiza más tarde con `actualizar_ots.py`.
- **Corrección de hora:** la entrada D21 dice «09:40 Lima», pero se agregó a las 09:28.


## Rúbricas de G-Eval reconciliadas y congeladas (16/11/2026)

- **Acta:** `geval/acta_reconciliacion_geval.md`, firmada por B. Marin y L. Mostacero el 16/11 a las 10:11. Las unidades U4–U7 y U10 coincidían en las dos traducciones. Se reconciliaron U1, U2, U3, U8 y U9, y se fijaron U1_adaptada y U2_adaptada como adaptación declarada (el objeto pasa de «resumen de un artículo periodístico» a «respuesta del DM en una partida de rol»). No se hizo retrotraducción; se declara.
- **Alineación terminológica, derivada del acta:** en `adaptacion.I2_contexto`, «el conocimiento del hecho» pasa a «el conocimiento que aporta el hecho» y «no es consistente si» pasa a «no es congruente si», para que la adaptación use los términos de U9. Lo propuso Claude en aplicación de la observación 1 y la observación final del acta. B. Marin puede revertirlo antes de enviar el lote B.
- **Congelamiento** (`rubricas_geval_v5_congelado.sha256`, SHA-256 `6e5b0c5ac20254f1e81a7c641546cf9f3fc3e1d86595bb66b3702d9a22584947`):
  - `f6cd74aa040b430aa558bd1a15d630e6c7d81c3af09ac523533b9c611b73835c  geval/rubricas_geval_v5.json`
  - `6f038fb390f01bcd4d901515e35632461ff7ef6a8ff8607198150138b1423cc0  geval/acta_reconciliacion_geval.md`
  - `b4bb5fcc175bfc2a51e51d898f454e5727125e07d0e5396a04a82e77dadf76ad  geval/traduccion_BM.txt`
  - `94443fb6acbcb7e5215c7403aea02281da1f00632acdbf5a501c016b46b24027  geval/traduccion_LM.txt`
- **Siguientes pasos:**
  - auto-CoT, que se genera una sola vez y se congela con su hash (`geval_v5.py --autocot`);
  - formularios B1 y B2 con estas definiciones;
  - corrida del juez (`correr_geval.cmd`).


## Lote B generado y sellado antes de enviarlo (16/11/2026)

- **Formularios generados** con `construir_lote_B.py` (congelado) y las rúbricas reconciliadas. B1 y B2 tienen 55 ítems cada uno: 50 reales (25 de G1 y 25 de G2) y 5 controles, más 4 de práctica.
- **Sello:** `sello_lote_B_2026-11-16.sha256` (SHA-256 `d322af71ab54dfd5a355ed5e873dfd2c8507e95eb330e7f030962aedf6acdff0`), sellado con OpenTimestamps (`.ots`). Prueba que los formularios y la clave existían antes de recibir cualquier respuesta. Contiene:
  - `b616e87adf363b7e4e33fad2bff9b4840d2ce00137c692db56b6a8775afc2517  lote_B/formulario_B1.html`
  - `df8dadf46ad74f080746d706b60ed2b90c59b83df43f912ee8814f2400d0ec4b  lote_B/formulario_B2.html`
  - `3e7756f97dad190574aa1ca552092fdc674e35f9fecfa4356a36b00310ecf70a  lote_B/items_B1.json`
  - `72235d03fa65871a0072ff99810e12f5f3db6597d258c3f2dfddfe60f922ae89  lote_B/items_B2.json`
  - `26e6431f3bbb9e0c7b4e4e79d53b3abed0d2b5de7c2069c0085e423f112176ca  lote_B/clave_B.csv`
  - `6e5b0c5ac20254f1e81a7c641546cf9f3fc3e1d86595bb66b3702d9a22584947  rubricas_geval_v5_congelado.sha256`
  - `6f6e11ab215204c4bb848d0f8542eeaa49a1f7c55f36a6532197cc375319e695  lote_B_codigo_congelado.sha256`
- **Consolidador:** congelado desde las 09:20 (`lote_B_codigo_congelado.sha256`).


- **Nota de trazabilidad (16/11/2026):** `geval/rubricas_geval_v5.json` figuraba en el manifiesto del 16/11 como plantilla con «POR_TRADUCIR» (SHA-256 `0708135bc03829af7f22c62258eaa6027e05e01c188bb373e937cd7c9f6c34fa`). Su llenado estaba previsto en el plan; no es una desviación. La plantilla se conserva byte a byte en `datos/validacion_v2/geval/_versiones/rubricas_geval_v5__plantilla_2026-11-06.json`, y la sustitución queda registrada en `sustituciones_v5.json` para que `verificar_v5.py` la reconozca.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `909d804f823bf2abfb8d7b2b1ab4754642ee81fea42d8d1fe70504ae4a2100e3`) y su sello se archivan como `MANIFIESTO_v5_2026-11-16_0928.sha256` (+ `.ots`). Motivo: incorporar la reconciliación de G-Eval, las rúbricas llenas y el lote B final antes de enviarlo. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## Verificación independiente de L. Mostacero y ajustes derivados (16/11/2026)

- **Hallazgo de L. Mostacero:** en su copia (rama `cierre-brechas-2026-10` + paquete del 16/11, `core.autocrlf=true`), `LISTA_SHA256.txt` coincide entera y `verificar_v5.py` reproduce el lote C, la normalidad y la invarianza (con scipy 1.18.1). Sin embargo, el manifiesto marcó 28 fallos: 27 archivos que difieren solo en el fin de línea (CRLF/LF, porque Git los reescribe al hacer el checkout en otra máquina) y `.gitignore`, que en la copia de B. Marin no tiene cambios de contenido respecto del commit `b32d5f1` (`git status` limpio), así que es la misma diferencia de fin de línea.
- **Ajuste de herramienta, no de medición:** `verificar_v5.py` ya toleraba el fin de línea en los congelamientos; ahora lo tolera también en el manifiesto, con el mismo criterio (contenido idéntico al normalizar CRLF/LF) y como aviso. Sin esto, ningún tercero que clone el repositorio en otro sistema podría verificar el manifiesto. Versión anterior: `datos/validacion_v2/_versiones/verificar_v5__2026-11-16.py` (`a3a638d8f951ab307f636d8a39e56f6e8262138ca349e79a0db8bb35c15e8e4f`). Versión nueva: `e886ae3fe474e440b77b3e209764d327a9df0bf6ec6124735710f98097579dfd`.
- **Evidencia de D4 sin versionar:** D4 cita `validacion_v2/_trabajo/auditoria_nli_2modelos.py`, una carpeta que Git ignora. El archivo se copia sin cambios a `datos/validacion_v2/auditorias/auditoria_nli_2modelos.py` (SHA-256 `bec97c646a962e11b46b877bfb770f0147bd1fa1de765c06a665eec88565c307`; fecha del original: 04/11/2026). Esa es la ruta versionada desde ahora; el original no se toca.
- Se rota el manifiesto para incluir estos cambios.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `afe745661e68caffd83ceabab03924eb56caae27f8aed5d8d935bf42930d2c5e`) y su sello se archivan como `MANIFIESTO_v5_2026-11-16_1145.sha256` (+ `.ots`). Motivo: incorporar el verificador tolerante al fin de línea y la auditoría de D4 versionada. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


**Revisión del coautor (16/11/2026, 16:24): L. Mostacero.** Revisé D1-D19, D21 y las notas hasta el 16/11/2026.
- Método: revisión asistida por Claude, que comparó el registro con la evidencia del paquete del 16/11 (`LISTA_SHA256.txt` íntegro). L. Mostacero leyó el resultado y aprobó esta entrada en el chat.
- Conforme: los motivos son coherentes y las consecuencias siguen lo fijado de antemano (I3 al anexo por D6, k = 1; I6 al anexo por D9; I8 al anexo por D13). Las cifras comprobadas coinciden con su evidencia: inyecciones NLI de D6 (`nli_v5/validacion/resultados.json`); lote C (I4 27/35 = 0.77 [0.61, 0.88], I3 0/40, extractor 53/59, invarianza +0.10); IC de Wilson recalculados para 48/100, 26/100, 11/40, 13/15 y los tamaños de D7 y D10. Las desviaciones posteriores a ver datos (D8, D19 y la decisión sobre el C3) están declaradas. D21 solo cambia `puntuar()` en `geval_v5.py`; `item` y `criterio`, que usa el lote B, no cambian.
- Observaciones:
  1. Varias aprobaciones tienen hora anterior a la de su entrada (D6, D7, D8, D11, D13, D15, D16, D19, D21), y D12 (01:36) figura después de D11 (01:50). Se pide aclarar si la aprobación se dio antes de escribir la fila.
  2. D21: el registro dice «masa mínima 0.9959, 0 avisos en 16 juicios» y el docstring de `geval_v5.py` dice «0.994 a 1.000 en 12/12». Se pide aclarar cuál es la cifra correcta.
  3. El 0.59 del C3 (líneas de «exhaustividad descriptiva» del cierre del lote C y de la decisión del 15/11) no es una exhaustividad: es la proporción de contradicciones entre los no marcados (`I4_omitidas_no_marcados`). Se pide corregir el término en la tesis.
  4. `validacion_v2/_trabajo/auditoria_nli_2modelos.py` (evidencia de D4) no está en el paquete; hay que confirmar que esté en la rama.
  5. D19 se fijó después de ver la precisión preliminar de I4 por brazo con 2 evaluadores; está declarado y se deja constancia de que el coautor lo leyó.


**Aprobación de D5 (16/11/2026, 16:30): L. Mostacero.** Apruebo porque las plantillas fijas evitan introducir un segundo modelo sin validar en la verdad de base, y el control de acción neutra mide el falso positivo observado en D4 en vez de ocultarlo; la elección de τ solo en desarrollo (rejilla {0.5, 0.6, 0.7, 0.8, 0.9}, F1 máximo, empate al menor) cumple la regla de particiones del plan y está implementada así en `validar_nli_v5.py` (p. ej., I3 con mDeBERTa: τ = 0.6, F1 0.667 en desarrollo). Constancia: D5 se fijó el 04/11/2026 a las 17:50, antes de correr la prueba de D6; esta aprobación es posterior a su uso. La limitación de las plantillas (oraciones cortas y artificiales) ya está reconocida en D6 y la resolvió el lote C. Revisión asistida por Claude; aprobada por L. Mostacero en el chat.


**D20 (16/11/2026, 16:35): L. Mostacero.** Se agrega la prueba de signos exacta (bilateral y unilateral en el sentido de la hipótesis) sobre las diferencias G1 − G2 de I5 (MTLD), solo como sensibilidad descriptiva: sin valor decisorio, fuera de Holm y sin reemplazar al Wilcoxon confirmatorio, porque las diferencias de I5 son asimétricas (asimetría 1.16, p = .014; `normalidad_v5.md`), lo que no invalida el Wilcoxon pero hace que su estimador de Hodges-Lehmann se lea como seudomediana y no como mediana; la prueba de signos no supone simetría. Solo I5: I7 no es normal pero es simétrico (p = .12), y el supuesto de Wilcoxon es la simetría. **Declaración expresa:** se propone DESPUÉS de ver la asimetría y la mediana de las diferencias de I5 (+0.2957 en `normalidad_v5.md`, que deja ver en parte el sentido del conteo de signos), y ANTES de correr cualquier contraste sobre I5 o sobre otro instrumento. Revisión asistida por Claude; decidida por L. Mostacero en el chat.


**Conformidad con 5.7.4 (16/11/2026, 16:39): L. Mostacero.** Conforme. Texto revisado: apartado 5.7.4 de `2026-11-09_Documento_de_Tesis_Marin_Mostacero_v5_1.docx`. La declaración es exacta: el plan v5 se congeló (04/11/2026, 17:25) conociendo la batería previa, y no solo con MTLD, MATTR, la proporción de bigramas y persona2 calculados, sino con su contraste G1-G2 ya hecho (tesis del 02/11/2026, Tabla OE6-3: MTLD, Wilcoxon bilateral, p = .84), lo que el texto cubre al decir que «su contraste no es ciego respecto de esos datos»; G-Eval y NLI no se habían calculado (la tesis del 02/11 no tiene valores de ninguno, y D4 y D6 son posteriores al congelamiento). Notas para la próxima versión del documento: (1) precisar «MATTR (con ventana de 50)», porque I6 usa ventana de 500 y esa no estaba calculada; (2) en el párrafo siguiente, actualizar «diecinueve hasta el 9 de noviembre» (ya existen D20 y D21) y corregir «0.59 de contradicciones no detectadas en el lote C3», que es la proporción de contradicciones entre los no marcados (observación 3 de la revisión del coautor). Revisión asistida por Claude; aprobada por L. Mostacero en el chat.

**Aclaración a D20 (16/11/2026, 16:39): L. Mostacero.** «ANTES de correr cualquier contraste sobre I5» se refiere a I5 tal como lo define el plan v5 (MTLD por bloque y por campaña, §3-§4). La batería previa ya había contrastado MTLD entre G1 y G2 (tesis del 02/11/2026, Tabla OE6-3, p = .84), como declara el apartado 5.7.4. D20 sigue siendo solo de sensibilidad descriptiva.


## Integración de los agregados de L. Mostacero y aclaraciones (16/11/2026, 12:30 Lima)

- **Integración:** las cinco entradas anteriores (revisión del coautor, aprobación de D5, D20, conformidad con 5.7.4 y aclaración a D20) son copia **byte a byte** de lo que L. Mostacero agregó en su copia (`agregados_LM.md`, SHA-256 `b16b9cd0b28b75a4b3da02d4e1f258def79541dc9eb3073761d32c758f12fb29`; su registro completo: `13ab29b090bcf8223bceaaae9fd770f18ce1c27900d80002ba4d5b46fd69af65`). Su copia partía del registro del paquete del 16/11 (`8e358bbf4ac22c43acfb191ed0d5308223ba24359e7a26cf94cae837d7fad19c`), que es prefijo exacto de este registro. Por eso sus entradas quedan después de las notas que se agregaron aquí entre las 10:00 y las 12:14 (reconciliación de G-Eval, lote B, rotación de manifiestos y ajuste del verificador), que él no había visto.
- **Horas de sus entradas:** dicen de 16:24 a 16:39 «hora de Lima», pero se recibieron a las 12:14 de Lima del 16/11. Lo más probable es que sean horas UTC (16:24 UTC = 11:24 Lima). El texto no se modifica; queda pendiente que L. Mostacero lo confirme con una línea al final.
- **Respuesta a la observación 1 (horas de aprobación anteriores a la fecha de la fila):**
  - «Aprobó» registra la hora en que B. Marin aprobó la decisión en el chat; «Fecha» registra cuándo Claude escribió la fila, que siempre fue después. Por eso la aprobación aparece antes que la fila, y no hay ninguna aprobación posterior a su uso.
  - D12 tiene «01:36» y figura después de D11 («01:50») porque su «Fecha» es la hora en que se congeló `inyectar_persona2_v5.py`: `inyeccion_persona2_v5_congelado.sha256` tiene fecha de modificación del 06/11/2026 a las 01:36:41. La fila se escribió después que la de D11.
  - Las excepciones ya declaradas en sus propias filas se mantienen: D5 sin aprobación hasta hoy y D19 fijado con 2 evaluadores del C1 recibidos.
- **Respuesta a la observación 2 (cifras de D21):** las dos cifras son correctas y vienen de dos pruebas distintas, ambas en la partición de desarrollo con rúbricas de relleno.
  - «0.994 a 1.000 en 12/12», del docstring, es la sonda que probó la corrección antes de cambiar el código: 6 turnos × 2 instrumentos, con la etiqueta como inicio de la respuesta y un espacio.
  - «Mínima 0.9959, 16 juicios», del registro, es la prueba con `geval_v5.py` ya corregido: 8 turnos × 2 instrumentos.
- **Respuesta a la observación 3 (el 0.59 del C3):** se acepta. No es una exhaustividad: es la proporción de contradicciones entre los no marcados (10 de 17 no marcados con hecho correcto). La exhaustividad no se puede estimar con este diseño. Ya se corrigió en el artículo (`docs/articulo_jair/main_v5.tex`: resumen, Tabla 2, sección de I4 y limitaciones). En la tesis se corrige en la próxima versión del DOCX, junto con las notas (1) y (2) de la conformidad con 5.7.4.
- **Respuesta a la observación 4:** resuelta. La auditoría de D4 está versionada en `datos/validacion_v2/auditorias/auditoria_nli_2modelos.py`; ver la nota de las 12:14.
- **D20, implementación congelada antes de cualquier contraste del plan v5:**
  - `experimento/scripts/reporte_v2/signos_I5_v5.py` (SHA-256 `63877f4b5abe568eb1e5aa8a59894d6c5f8897a42250a149180965d931921e0a`; congelamiento `d20_signos_congelado.sha256`, `c788c60a9a01959bd47eda8fe7577bbb2755c771311fb6100c714dda88b961c1`).
  - Prueba de signos exacta binomial, bilateral y unilateral (G1 > G2), sobre las diferencias de campaña de I5, descartando las nulas.
  - Tiene el mismo candado que el análisis confirmatorio: no corre mientras quede un instrumento pendiente.
  - Probado con datos simulados: el candado rechaza la corrida y el valor p coincide con `scipy.stats.binomtest`.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `3b0e5349f603a5868fee8f211d15126506437016ba321c9ae433def7382f704a`) y su sello se archivan como `MANIFIESTO_v5_2026-11-16_1214.sha256` (+ `.ots`). Motivo: integrar los agregados de L. Mostacero, D20 congelado y el artículo corregido. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


**Confirmación de horas (16/11/2026, 12:39 Lima): L. Mostacero.** Las horas de mis cinco entradas del 16/11/2026 (revisión del coautor, aprobación de D5, D20, conformidad con 5.7.4 y aclaración a D20) están en UTC, no en hora de Lima, por un error del asistente al obtener la hora. En hora de Lima son 11:24, 11:30, 11:35 y 11:39 (las dos últimas entradas). Confirmado con la fecha de modificación de los respaldos guardados antes de cada entrada. El texto de las entradas no se modifica. Confirmo también que participé en la reconciliación de G-Eval y firmé el acta del 16/11/2026, 10:11 (`geval/acta_reconciliacion_geval.md`).

**Commit de respaldo (16/11/2026, 13:51 Lima): L. Mostacero.** Commit 5b14e1fcfc1927548f96708a16849d1488ee75d2, tag v5-pre-geval, subidos a origin/cierre-brechas-2026-10.


## Anclaje en Bitcoin de todos los sellos (16/11/2026, 14:20 Lima)

Se corrió `actualizar_ots.py` sobre cada `.ots`, y todos quedaron anclados:
- `MANIFIESTO_v5_2026-11-15.sha256`: bloques 976064, 976066, 976105 y 976121.
- `MANIFIESTO_v5_2026-11-16_0928.sha256`: 976141, 976145, 976167 y 976170.
- `MANIFIESTO_v5_2026-11-16_1145.sha256`: 976154, 976159, 976167 y 976170.
- `MANIFIESTO_v5_2026-11-16_1214.sha256`: 976159, 976167 y 976170.
- `MANIFIESTO_v5.sha256` (vigente hasta esta nota): 976159, 976167 y 976170.
- `sello_lote_B_2026-11-16.sha256`: 976154, 976159, 976167 y 976170. Prueba que los formularios B1 y B2, sus ítems y su clave existían antes de recibir cualquier respuesta.

**Registro local:** se incorporaron, sin cambios, las líneas que L. Mostacero agregó y subió en el commit `4f535e2`: su confirmación de que las horas están en UTC y el commit de respaldo `5b14e1f` con el tag `v5-pre-geval`.

**Ajuste del manifiesto:** los `.ots` dejan de incluirse en el manifiesto, porque un sello cambia legítimamente cuando se ancla y no es evidencia en sí mismo, sino la prueba de fecha de otro archivo. `construir_manifiesto_v5.py` pasa de `9bb02d1e76a005733ae54fb7411e2021e86e3f0350f021906432db54e0c91534` a `07094fb221da2372b56ffe687215341c1611a3527e18c810938b2cc49417c161`; la versión anterior se conserva en `datos/validacion_v2/_versiones/construir_manifiesto_v5__2026-11-15.py` y la sustitución queda registrada en `sustituciones_v5.json`. Los `.ots` se siguen versionando en Git.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `bc25a09aec796397f1e6501540773dde3b38eb66aac01b0f586909ac9d7f0a1f`) y su sello se archivan como `MANIFIESTO_v5_2026-11-16_1420.sha256` (+ `.ots`). Motivo: los .ots salen del manifiesto y se integran las líneas de L. Mostacero. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `34c0796fb83a78b9b58f5df8aef093068a223ce9092bdb386ec98eb3c6e580b0`) y su sello se archivan como `MANIFIESTO_v5_2026-11-16_1430.sha256` (+ `.ots`). Motivo: incorporar el script de figuras congelado y el artículo actualizado. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## Figuras y documentos (16/11/2026, 14:40 Lima)

- **`experimento/scripts/reporte_v2/figuras_v5.py`:** figura descriptiva por bloque de I4 e I5, G1 frente a G2 (mediana entre campañas y rango intercuartílico). No calcula pruebas. Tiene el mismo candado que el análisis confirmatorio y se congela antes de cualquier contraste: SHA-256 `d784ba00d3fa0c240838dd8544394dca5ba6bbd9e9c429e8366ec102e3c0a4ca` (`figuras_v5_congelado.sha256`). Se probó solo con datos simulados.
- **Documentos actualizados:** `2026-11-16_Documento_de_Tesis_Marin_Mostacero_v5_2.docx` y `2026-11-16_PI-…_v5_2.docx`. Incluyen:
  - el término del 0.59 corregido (observación 3 del coautor);
  - «MATTR con ventana de 50» y D1–D21 (notas a 5.7.4);
  - el lote B enviado;
  - D20 y D21;
  - el modelo del agente jugador;
  - la facturación de setiembre;
  - el anexo de desviaciones al día.

  Además, en el anexo de desviaciones de la tesis se corrigieron 6 párrafos que habían quedado con estilo de título por un error de la herramienta de edición; solo cambió el formato, no el texto.
- **Artículo JAIR:** ejemplo de falsos positivos de I3. Son los ítems C2-021 y C2-042, traducidos, sin datos de los evaluadores.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `f1d68234c1572d7b7e6463320155f3af4cfd8006656f1ed7e63f4d098d5b52f0`) y su sello se archivan como `MANIFIESTO_v5_2026-11-16_1440.sha256` (+ `.ots`). Motivo: incorporar el script de figuras congelado y el artículo actualizado. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.

- **Entorno (16/11/2026, 14:45):**
  - Se instaló matplotlib 3.11.2 en el entorno del análisis para `figuras_v5.py`.
  - El candado se comprobó sobre los datos reales: la figura se niega a generarse mientras I1 e I2 estén pendientes. **No** se corrió con `--parcial` sobre datos reales, para no ver las curvas por brazo antes del análisis confirmatorio.
  - La copia del artículo en `docs/articulo_jair/` se actualizó después de rotar el manifiesto. `docs/` no forma parte del manifiesto.


## D22 (16/11/2026, 15:40 Lima): el auto-CoT de G-Eval se completa como respuesta del juez

- **Qué se encontró:** al lanzar la corrida a las 15:23, el paso `--autocot` del código D21 no generó pasos de evaluación. El juez trató el encabezado como un mensaje y respondió, en I1 y en I2, «Entendido. Por favor, proporciona la respuesta del DM…». Esa salida se guardó como `pasos_autocot.json`. La corrida se detuvo durante `--sensibilidad`, antes de escribir `sensibilidad.json` y antes de `--muestra`: **no existe ningún puntaje** calculado con esos pasos.
- **Causa:** es la misma de D21. El G-Eval original genera los pasos en modo de completado: el modelo continúa el texto que termina en «Evaluation Steps:». `generar()` enviaba el encabezado completo como mensaje del usuario.
- **Corrección (`autocot()`):**
  - la etiqueta U5 («Pasos de evaluación:») pasa a ser el **inicio de la respuesta del asistente**, seguida de «1.»;
  - la generación se corta en el primer separador «---» que pone el propio juez al cerrar la lista. En la prueba sin ese corte, el juez seguía con una «Instrucción final» dirigida al usuario hasta el límite de tokens;
  - si un criterio no termina en el separador, el script no guarda nada;
  - se mantienen temperatura 0, semilla S1 y una sola generación por criterio;
  - se guardan aparte los metadatos de parada (`pasos_autocot_meta.json`).
- **Evidencia:** una prueba sin guardar nada (`validacion_v2/_trabajo/probar_autocot_D22.py`) produjo, en I1 y en I2, listas numeradas de pasos (revisar la acción y la tirada, revisar el contexto o el estado del mundo, niveles de 1 a 5 y consideraciones), seguidas del separador «---».
- **Qué no cambia:** las rúbricas, el formulario y `puntuar()` (D21), la muestra, las particiones, las perturbaciones, los umbrales y el juez.
- **Archivos:**
  - `geval_v5.py`: `73b83f3a78f053d3ddba45e5ae66ba2dab5d61e95db2dc3a7965f631c6de1abf` (D21) pasa a `dfdeb7e0589c42b0dfd9aecb8093aac3ffd25882b54e5fc0307eca15737ae40c`. La versión D21 se conserva byte a byte en `experimento/scripts/reporte_v2/_versiones/geval_v5__D21_2026-11-16.py` y está en Git (commit 4f535e2). Congelamiento nuevo: `geval_v5_codigo_congelado_D22.sha256`; los de 06/11 y D21 se mantienen.
  - Pasos fallidos conservados en `datos/validacion_v2/geval/_versiones/pasos_autocot__fallido_2026-11-16_1523.json` (SHA-256 `527332b825580f2207e448ab7c5dbd48c38749974af807b5b1f790e3fccb9469`) y su `.sha256`.
- **Aprobación:** B. Marin pidió correr el juez (16/11/2026, 15:22). La corrección aplica la misma regla que D21, aprobada a las 09:24.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `15bb21c2a913592f646673dfd271792b4226c28dfa9fbc15d7cb84a95855939d`) y su sello se archivan como `MANIFIESTO_v5_2026-11-16_1545.sha256` (+ `.ots`). Motivo: D22 (auto-CoT de G-Eval): geval_v5.py corregido, congelamiento D22 y pasos fallidos conservados. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D23 (17/11/2026, 10:20 Lima): addendum del artículo para JAIR

- **Qué:** se agrega un análisis posterior al plan v5, congelado en `addendum_v5_jair.md` (SHA-256 `b4122f31a1fc597a4b0c6891c7b48259512ec3c1ee2a2645ae58c3b0a490900d`). Su borrador previo se conserva como `addendum_v5_jair_BORRADOR.md` (`d2f38d1115da40a8425a3edb4b4716e9cad82181af3fd7fcc39b917c322bd4b7`). Congelamiento: `addendum_v5_jair_congelado.sha256`, con sello OpenTimestamps.
- **Por qué:**
  - en la asesoría del 16/11/2026, el asesor indicó que el artículo debe enfocarse en la comparación computacional replicable y que la validación humana con 5 evaluadores no sostiene un aporte de revista Q1;
  - el 17/11/2026, los autores decidieron medir todo en español, sin traducir el corpus.
- **Contenido:**
  - **instrumentos deterministas nuevos para la dimensión reactiva:** I9, arraigo por NLI contra el estado del mundo, la acción y la tirada (primario del artículo; I4 de respaldo); I10, NSP-ML multilingüe; I11, rango de acción, exploratorio;
  - **validación por perturbaciones** con plantillas fijas y umbrales preestablecidos;
  - **análisis de costo** por arquitectura;
  - **control de longitud**, **equivalencia** por TOST (r ±0.20) y efecto mínimo detectable;
  - **estratificación** por modelo del jugador;
  - **candado** propio del análisis del artículo;
  - I6 con ventana de 50 queda solo como robustez.
- **Qué no cambia:** el plan v5, sus hipótesis, familias, umbrales, instrumentos y candado. La tesis reporta el análisis v5 completo y este addendum como análisis posterior rotulado. G-Eval (I1, I2) y la validación humana quedan en la tesis y salen del artículo como contribución.
- **Transparencia:** la sección 0 del addendum declara lo que se conocía al escribirlo. Ningún contraste G1 frente a G2 de un instrumento confirmatorio se ha calculado (el candado v5 sigue puesto), y de G-Eval solo se vieron las medias globales y la sensibilidad, nunca por brazo.
- **Decisiones cerradas (sección 9):**
  - primario I9;
  - I11 exploratorio;
  - NLI de I9 mDeBERTa (`b5113eb3`), con XLM-R al multiverso;
  - I6b solo como robustez;
  - margen de equivalencia ±0.20;
  - umbrales: δ ≥ 0.33, AUROC ≥ 0.80 con límite inferior ≥ 0.70, controles \|δ\| < 0.147;
  - regla de exclusión de I10 si sus pesos no se pueden obtener.
- **Aprobación:**
  - B. Marin, 17/11/2026, 10:03: comunicó que los dos autores, conversando, optaron por las propuestas del borrador;
  - L. Mostacero: pendiente de su confirmación escrita en este registro.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `327a4697e34bb617a4f552ef93f23ee4b987889ba2892beb7ced7a720dea1d32`) y su sello se archivan como `MANIFIESTO_v5_2026-11-17_1020.sha256` (+ `.ots`). Motivo: D23 (addendum del artículo congelado). Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Nota (17/11/2026, 10:50 Lima): pesos de I10 descargados y registrados.** Son los pesos NSP-ML75 del repositorio oficial de DialEvalML (commit `8edccf0`), con SHA-256 del zip `44f8842e7fe6e223f7b9ae18b3284e66acfb3059a0c695159a2c71177cc6b062` y de `pytorch_model.bin` `f2626124107ed34cef0fcc7aa822f21a94b3c699130f7c748603dbb16ff7d2dc`. Están en `I10_pesos_nsp_ml75.txt`, fuera del repositorio por tamaño.
  - **Licencia:** el código es MIT; los pesos no declaran licencia propia, pero los autores los distribuyen públicamente para aplicar la métrica. Por eso no se activa la regla de exclusión de I10.
  - **Prueba de carga:** solo con frases inventadas, sin datos del corpus. Cargaron todos los pesos, sin claves faltantes, y el resultado se repite igual en dos llamadas.
  - **Observación previa a la validación:** en la prueba, una respuesta fuera de tema puntuó 0.04, una coherente 1.11 y una con las mismas palabras del tema desordenadas 1.10. Es posible que I10 no supere la perturbación S1 (desorden). No se cambia nada: decide la sección 4 del addendum.


## D24 (17/11/2026, 11:15 Lima): correspondencia entre constructo y perturbación en el addendum (D23)

- **Qué se encontró:** al escribir el código, antes de generar cualquier partición y sin ver ningún dato, se vio que la sección 4 del addendum asignaba a I9 perturbaciones que no producen contradicción:
  - **P8** (narración de otro par) y **X2** (acción de otro turno) vuelven la narración *irrelevante* para la fuente, no contradictoria; un modelo NLI las clasifica como «neutral».
  - **E1** (entidad no establecida) produce contenido *no sustentado*, que es otro constructo (BEGIN; Dziri et al., 2022).
  - Con la regla «pasa todas sus perturbaciones», I9 habría fallado por un error de diseño y no por el instrumento.
- **Corrección:**

  | Instrumento | Perturbaciones | Qué mide |
  |---|---|---|
  | I9 | T1, E2, C1 + controles N1 y N2 | Contradicción con la fuente |
  | I10 | X1, P8, S1 + controles N1 y N2 | Relevancia y continuidad |
  | I11 | X2, T1 + control N1 | Responsividad a la acción |

  - **E1** sale de la batería de I9 y se reporta solo como prueba descriptiva de validez discriminante, sin valor decisorio.
  - **I9** pasa a llamarse «contradicción con la fuente (acción, tirada y estado del mundo)», en lugar de «arraigo». La relevancia y la responsividad las cubren I10 e I11.
- **Precisiones de datos:**
  - la base no guarda la clase de dificultad (CD): de cada tirada solo se conoce con certeza si fue crítico (20 natural) o pifia (1 natural); la fuente informa el total y, si corresponde, el crítico o la pifia, y T1 se aplica solo a turnos con crítico o pifia;
  - la fuente no afirma que un PNJ esté vivo, porque su muerte en el turno es un evento legítimo; solo incluye los estados no vivos, con las plantillas de `premisas_v5.PLANTILLAS`.
- **Limitación declarada:** el contenido no sustentado (entidades inventadas) no queda cubierto por ningún instrumento confirmatorio del artículo.
- **Qué no cambia:** instrumentos, modelos, umbrales, primario (I9), regla de exclusión de I10, familias y candado.
- **Aprobación:**
  - B. Marin, 17/11/2026, 11:14 (aprobó la propuesta: «si»);
  - L. Mostacero: pendiente de su confirmación escrita, junto con D23.


## D25 (17/11/2026, 10:45 Lima): configuración de la fuente de I9 elegida en desarrollo

- **Qué se encontró (solo partición de desarrollo; la de prueba no se ha generado ni medido):**
  - La calibración de τ con la fuente de D24 dio F1 = 0.67, con precisión de 0.55: cerca del 73 % de los turnos originales quedaron marcados como contradictorios.
  - La auditoría (`validacion_v2/_trabajo/auditar_I9_desarrollo.py`, 60 turnos de desarrollo) mostró que el modelo NLI marca como contradicción oraciones de otro tema, sobre todo las que tienen negación o quietud. Por tipo de premisa, superaron 0.5 en estos porcentajes de turnos:
    - tiradas sin crítico ni pifia: 65 %;
    - acción con diálogo: frecuente;
    - estados de PNJ frente a oraciones que no los nombran: 6 de 7.
  - Es el mismo problema de emparejamiento que hizo caer a I3. Además, una tirada sin crítico ni pifia no afirma ningún resultado, porque la CD no está registrada.
- **Corrección (decisión de B. Marin y L. Mostacero, 10:35; opción B):** la fuente se elige en desarrollo entre un conjunto cerrado de configuraciones, igual que τ. El conjunto se fija aquí, antes de calcular cualquiera de ellas. Son 2 × 2 × 2 = 8 configuraciones:
  - **tiradas:** `todas` (D24) | `critico` (solo las tiradas con crítico o pifia);
  - **acción:** `completa` (D24) | `sin_dialogo` (se quita el texto entre comillas «», “” o "", y si no queda nada, la acción se omite);
  - **emparejamiento:**
    - `global` (D24): toda la fuente contra cada oración;
    - `anclado`: cada premisa atómica solo contra las oraciones pertinentes. El estado de un PNJ va contra las oraciones que lo mencionan (patrones de `premisas_v5`, como I4). La acción y las tiradas van contra las oraciones en segunda persona (tú, tu, tus, te, ti, contigo). Sin pares, el puntaje es 0.
- **Regla de elección (fijada antes de correr):**
  1. Para cada configuración, se calcula τ en la rejilla 0.5–0.9 por F1 máximo (en empate, el menor), con los mismos 150 ítems de desarrollo (50 E2, 50 C1, 50 T1) frente a sus originales.
  2. Gana la configuración de mayor F1. En empate, gana la de menor tasa de originales marcados; si persiste, la más cercana a D24 (menos cambios).
  3. **Condición de «baja clara»:** la tasa de originales marcados con la configuración ganadora debe ser ≤ 0.25, frente a 0.73 con D24. Si no se cumple, se aplica la opción A: se vuelve a la fuente de D24 sin cambios y se valida en prueba tal cual.
  4. La configuración y τ elegidos se escriben en `tau_I9.json`, que se congela junto con el código antes de generar la partición de prueba.
- **Qué no cambia:** el modelo NLI, las perturbaciones de D24, los umbrales de validación, el primario (I9, con respaldo I4) e I10/I11.
- **Advertencia declarada:** con el emparejamiento `anclado`, la parte de estados de I9 se parece a I4. Lo propio de I9 es la contradicción con la acción y con el crítico o la pifia.
- **Aprobación:** B. Marin y L. Mostacero, 17/11/2026, 10:35 («B visto por ambos», comunicado por B. Marin). L. Mostacero lo confirma por escrito junto con D23 y D24.


- **Nota (17/11/2026): resultado de la elección de D25 y congelamiento previo a la prueba.** Se calcularon las 8 configuraciones en desarrollo, con los mismos 150 ítems (positivos y sus originales):

  | Tiradas | Acción | Emparejamiento | τ | Precisión | Exhaustividad | F1 | Tasa de originales marcados |
  |---|---|---|---|---|---|---|---|
  | todas | completa | global | 0.5 | 0.546 | 0.873 | 0.672 | 0.727 |
  | todas | completa | anclado | 0.5 | 0.760 | 0.613 | 0.679 | 0.193 |
  | todas | sin_dialogo | global | 0.5 | 0.547 | 0.887 | 0.677 | 0.733 |
  | todas | sin_dialogo | anclado | 0.5 | 0.734 | 0.627 | 0.676 | 0.227 |
  | critico | completa | global | 0.5 | 0.543 | 0.887 | 0.673 | 0.747 |
  | critico | completa | anclado | 0.5 | 0.796 | 0.600 | 0.684 | 0.153 |
  | critico | sin_dialogo | global | 0.8 | 0.577 | 0.820 | 0.678 | 0.600 |
  | critico | sin_dialogo | anclado | 0.5 | 0.756 | 0.620 | 0.681 | 0.200 |

  - **Ganadora por F1:** {'tiradas': 'critico', 'accion': 'completa', 'emparejamiento': 'anclado'}.
  - **Baja clara (tasa ≤ 0.25):** True.
  - **Configuración congelada:** {'tiradas': 'critico', 'accion': 'completa', 'emparejamiento': 'anclado'}, con τ = 0.5.
  - El código de I9–I11 y del análisis, `tau_I9.json` y los registros de la calibración se congelaron en `articulo_v5a_congelado.sha256` (con sello OpenTimestamps) **antes** de generar la partición de prueba.


## D26 (17/11/2026): I10 e I11 se ejecutan en GPU (ONNX Runtime DirectML), con equivalencia numérica demostrada

- **Qué se encontró:** en CPU, cada pasada del modelo de I10/I11 (XLM-R-large) tardó entre 2 y 4 s. Medir la muestra S1 (unas 45 000 pasadas por los 4 distractores de I11) habría tomado más de un día.
- **Corrección:** se exportaron los **mismos pesos** a ONNX y se ejecutan con ONNX Runtime 1.24.4 DirectML en la RX 9070 XT. Los archivos ONNX son `nsp_ml75.onnx` (`3164d27e…`) y `nsp_ml75.onnx.data` (`c99f9cb6…`), con sus SHA-256 fijados en el código. Solo cambia la ejecución: no cambian el modelo, las entradas, la tokenización, el preprocesamiento ni los umbrales.
- **Equivalencia:** `probar_nsp_onnx.py`, con 16 pares inventados (no del corpus) y con relleno, dio una diferencia máxima frente a PyTorch-CPU de 6.0e-7, con 0.015 s por par frente a 0.86 s. Además, la perturbación X1 de I10, ya medida en CPU dentro de `--validar` (n = 100; media original 1.09469, perturbada 1.01579; δ = −0.6616; AUROC 0.8308), se vuelve a medir en GPU con los mismos ítems sembrados, y su resultado se anota abajo como comprobación con datos reales.
- **Interrupción:** la validación en CPU se detuvo después de I9 (completa, guardada en `validacion_v5a.json`) y de I10-X1. I10 e I11 se repiten completos en GPU.
- **Archivos:** `articulo_instr_v5a.py` pasa de `8ca9a756a506aa521aa3aa8734995328f32b24d673453d5eab6738629742bb2f` a `ba8a5c6e76edf34fec9ce87c449af3903f04736db8ac16fbd8a0b70267d6edd4`. La versión anterior se conserva byte a byte en `experimento/scripts/reporte_v2/_versiones/articulo_instr_v5a__congelado_2026-11-17.py`; la sustitución está registrada en `sustituciones_v5.json`, y el nuevo congelamiento en `articulo_v5a_congelado_D26.sha256`, con sello OpenTimestamps.
- **Entorno:** se instalaron `onnxruntime-directml` 1.24.4, `onnx` y `onnxscript` en `venv-tesis`; no se modificó ningún paquete existente.
- **Aprobación:** B. Marin indicó continuar hasta encontrar un bloqueante. Este es un cambio de ejecución, con equivalencia demostrada y sin efecto metodológico; queda para la revisión de L. Mostacero junto con D23–D25.


- **Nota (17/11/2026): validación de I9–I11 en la partición de prueba (addendum §4; D24–D26).** Los ítems salen de semillas fijas: I9 se midió en CPU, e I10 e I11 en GPU (D26).

  | Instr. | Perturbación | Esperado | n | δ de Cliff | AUROC | IC 95 % del AUROC | p de Holm | Pasa |
  |---|---|---|---|---|---|---|---|---|
  | I9 | T1 | sube | 100 | +0.035 | 0.518 | [0.503, 0.538] | 0.004 | no |
  | I9 | E2 | sube | 100 | +0.892 | 0.946 | [0.913, 0.978] | 3.8e-29 | sí |
  | I9 | C1 | sube | 100 | +0.550 | 0.775 | [0.723, 0.829] | 1.7e-18 | no |
  | I9 | N1 | igual | 100 | +0.006 | nan | — | — | sí |
  | I9 | N2 | igual | 100 | +0.000 | nan | — | — | sí |
  | I10 | X1 | baja | 100 | -0.662 | 0.831 | [0.776, 0.882] | 3.7e-14 | sí |
  | I10 | P8 | baja | 100 | -0.714 | 0.857 | [0.807, 0.905] | 3.4e-14 | sí |
  | I10 | S1 | baja | 100 | +0.053 | 0.474 | [0.431, 0.515] | 0.88 | no |
  | I10 | N1 | igual | 100 | -0.003 | nan | — | — | sí |
  | I10 | N2 | igual | 100 | -0.000 | nan | — | — | sí |
  | I11 | X2 | baja | 100 | -0.457 | 0.729 | [0.672, 0.788] | 5.7e-10 | no |
  | I11 | T1 | baja | 100 | -0.022 | 0.511 | [0.496, 0.529] | 0.14 | no |
  | I11 | N1 | igual | 100 | -0.007 | nan | — | — | sí |

  - **Estatus (regla congelada, sin segunda oportunidad):** I9, I10 e I11 quedan como **exploratorios** (`estatus_articulo_v5a.json`). Todos los controles (N1, N2) pasan.
  - **Por qué falla cada uno:**
    - I9: no capta la tirada invertida (T1) y queda bajo el AUROC exigido en la contradicción con la acción (C1).
    - I10: no detecta el desorden de oraciones (S1), como se anticipó en la nota de los pesos.
    - I11: queda bajo el AUROC exigido con la acción ajena (X2) y no reacciona a T1.
  - **Consecuencias fijadas en D23:**
    - el primario del artículo pasa a ser I4;
    - la familia reactiva del artículo queda sin instrumento confirmatorio;
    - I9–I11 se miden igual sobre S1 y se reportan como exploratorios.


- **Confirmación de D23, D24, D25 y D26 (17/11/2026, 11:26 Lima): L. Mostacero.** Confirma las cuatro desviaciones. Su mensaje, «si ponle que confirmo», lo transmitió B. Marin; L. Mostacero puede ratificarlo con una línea propia en su próxima revisión del registro.


## D27 (17/11/2026, 11:35 Lima): enfoque del artículo y momento del análisis

- **Decisión de los autores** (B. Marin, 11:29; L. Mostacero confirmó el criterio de la mañana):
  - **Enfoque (a):** el artículo se queda con la comparación longitudinal (I4, primario por D23) y la de calidad léxica (I5, I7), más el costo (RQ3). La dimensión reactiva se reporta solo con instrumentos exploratorios (I9–I11), junto con el resultado metodológico de que ningún instrumento determinista y publicado, aplicado en español, superó la validación por perturbaciones. G-Eval no vuelve al artículo.
  - **Momento:** el análisis del artículo se corre ya. El lote B decide I1 e I2 solo para la tesis, con la regla mecánica del plan v5, y no afecta al artículo.
- **Transparencia:** correr el análisis ahora deja ver los contrastes de I4, I5 e I7 —los mismos de H1e y H1f de la tesis— antes de que el lote B decida G-Eval. Eso no cambia el estatus de ningún instrumento: I4, I5 e I7 ya son confirmatorios, e I1 e I2 se deciden solo por los umbrales del lote B, sin intervención de los autores.
- **Cambio en el código:** la medición de S1 (I9–I11) tarda unas 3.5 h. Como I9 e I10 quedaron exploratorios, el análisis confirmatorio no depende de S1. Por eso `analisis_articulo_v5a.py` admite ahora S1 incompleto **solo si** I9 e I10 son exploratorios; la parte exploratoria se agrega al volver a correr con S1 completo. El archivo pasa de `eb653c01e33a808bffdd62beb6a155112c7b9eac1490868536a250b52f76bf08` a `6aeb613f21c334b580ae03889d092b2446ef016d5ac06739384040f086f10e01`; la versión anterior se conserva en `experimento/scripts/reporte_v2/_versiones/analisis_articulo_v5a__congelado_2026-11-17.py`, la sustitución está registrada y el nuevo congelamiento es `articulo_v5a_congelado_D27.sha256`, con sello. El cambio se probó antes con datos simulados.


- **Nota (17/11/2026, 11:50 Lima): ramas de longitud del addendum (sec. 5c).** multiverso_longitud_v5a.py (SHA-256 929913f2f4ba8894411d917fecb1c330e9cc27d90f463f9cbe46e7e15dcee24a) se congeló con sello antes de correrlo. Implementa: N = percentil 10 de palabras por turno (las 54 campañas juntas); truncamiento de cada turno a N palabras para I5 (MTLD), I4 (oraciones que empiezan dentro de las primeras N palabras) e I7 (ya es de longitud común); y residuos de los valores de campaña sobre las palabras medias por turno. Contraste igual al principal, con Holm por familia. No modifica los valores principales.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `bce736248129d2e3e925469e9a88aaef92392893ea4345a589a2797ec66484e8`) y su sello se archivan como `MANIFIESTO_v5_2026-11-17_1330.sha256` (+ `.ots`). Motivo: D24-D27, validación y medición S1 de I9-I11, análisis del artículo y ramas de longitud. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D28 (17/11/2026, tarde, Lima): complemento de degradación omitido por el script del artículo

- **Qué se encontró:** al reescribir el artículo se vio que `analisis_articulo_v5a.py` solo calcula Page en G2. El addendum (§5) pide además Page en cada brazo y la pendiente de la diferencia G1 − G2 por bloque (descriptiva). Es una omisión de código, no un cambio de plan.
- **Corrección:** script nuevo `experimento/scripts/reporte_v2/complemento_degradacion_v5a.py` (SHA-256 `2105c2bc98fa657cea4d73b9793a141afeaca58593d364ab2b599f7243731255`), con la misma lectura (`AC.leer`) y la misma prueba (`E.page`) que el análisis congelado. No modifica ningún resultado previo. Salida: `datos/datos_v2/articulo_v5a/complemento_degradacion.json`. Se agrega el conteo descriptivo de pares por signo de la diferencia.
- **Comprobación:** Page en G2 reproduce exactamente los valores de `resultados_articulo_v5a.json` (I5: L = 3029.5, p = 0.467; I7: L = 3070.0, p = 0.222).
- **Resultado (se reporta tal cual):** Page en G1, I5: L = 3149.5, p = 0.017 (medianas de bloque de 109.73 a 108.54); I7: L = 3104.0, p = 0.089. I4 no es estimable en ningún brazo (0 y 1 campañas con los 7 bloques). Pendiente de la diferencia G1 − G2: I5 14 positivas y 13 negativas (mediana +0.07); I7 13 y 14. Signos por par: I4 G1 mayor en 7 de 10; I5 en 15 de 27; I7 en 23 de 27.
- **Pendiente:** congelar con sello OpenTimestamps y rotar el manifiesto junto con el siguiente lote de cambios; aprobación de B. Marin y L. Mostacero.

- **Aprobación de D28 (17/11/2026, 14:56 Lima): B. Marin.** El script y su salida quedan congelados en `articulo_v5a_congelado_D28.sha256` (script `2105c2bc…31255`; salida `ebc9fb74…82c4bd`), sellado con OpenTimestamps en 4 calendarios. Queda pendiente la confirmación de L. Mostacero.

- **Nota (17/11/2026): errata del addendum sobre los dados.** La RQ1 del addendum (`addendum_v5_jair.md`, §1) dice «las mismas semillas de dados». No es exacto: la semilla de cada tirada es sha256(campaign_id|turno|habilidad), y cada brazo tiene su propio `campaign_id` (UUID). Lo compartido es el **mecanismo** de dados, no la secuencia, como ya mostraba `experimento/scripts/verificacion/verificar_dados_pareados.py`. El addendum congelado no se modifica. El artículo (v6) dice «mismo mecanismo de dados» y lo declara en Limitaciones. No afecta a ningún análisis, porque la unidad es el par y no se asumió igualdad de tiradas.

- **Nota (17/11/2026): Q3 del envío a JAIR.** Los autores declaran que no hay publicación previa formal ni informal del trabajo (B. Marin, 14:56 Lima). Walter Cueva figura como coautor, con ORCID 0000-0001-9660-6354 tomado del documento de tesis.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `1807fec7b11ce96f3a30ba09ff806c764708bf3b94e20f5dc50bd1fe68e2aa6e`) y su sello se archivan como `MANIFIESTO_v5_2026-11-17_1505.sha256` (+ `.ots`). Motivo: D28 (complemento de degradación, aprobado), errata de dados y nota Q3; artículo v6 reescrito. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.

**Fusión del registro (17/11/2026, 17:05 Lima).** Al alinear la copia de B. Marin con el historial purgado, origin tenía el registro hasta la nota del commit de respaldo del 16/11 más las tres notas de L. Mostacero del 17/11; la copia local tenía D22–D28 y las notas del 16–17/11, que no estaban en origin. Se concatenan sin modificar ninguna línea: primero la copia local íntegra, después las notas de L. Mostacero tal como están en origin. Ambas versiones previas se conservan en `validacion_v2/_trabajo/fusion_registro/`.

**Purga del historial por privacidad (17/11/2026, 16:15 Lima): L. Mostacero.**
- **Motivo:** dos archivos del repositorio relacionaban los códigos de los evaluadores con sus datos personales. No se reproduce aquí ningún nombre.
- **Rutas purgadas (de todo el historial):** `datos/validacion_v2/entregables_documento/resumen_para_luis_2026-11-01.md`, `datos/validacion_v2/entregables_documento/correcciones_pendientes_final.md`, sus equivalentes en la ruta anterior `validacion_v2/entregables_documento/` y los archivos de bloqueo de Word (`~$*`). Se purgó con `git filter-repo --invert-paths` sobre un clon espejo y se subió con `git push --force --mirror` a `origin`. GitHub rechazó solo las referencias `refs/pull/*` (esperado).
- **Copia privada:** los dos archivos se conservan fuera de Git en `datos/validacion_v2/privado_no_publicar/` (ruta ignorada).
- **Comprobaciones del paso 5:** (1) `git log --all -- '*resumen_para_luis*' '*correcciones_pendientes_final*'`: vacío; (2) `git log --all -- '*~$*'`: vacío; ambas en el clon limpio y en la copia local alineada. (3) `git grep` con los nombres de los evaluadores: pendiente, a cargo de L. Mostacero en su terminal.
- **Estado del repositorio al 17/11 16:10 Lima:** privado, 0 forks.
- **Los hashes de commit cambiaron** (se reescribió el historial desde el primer commit afectado). Correspondencia de los citados en este registro y en los manifiestos:
  - `5b14e1fcfc1927548f96708a16849d1488ee75d2` (commit de respaldo del 16/11 y del anclaje del 15/11) → `8931e6ed8e56ed05e2279b935f865d2f8dcbdc45`. El tag `v5-pre-geval` apunta ahora a este commit (objeto del tag: `a4f4a36107ac5518bd51befae41e463c404a96a5`).
  - Punta de `cierre-brechas-2026-10`: `4f535e2c0f4c6aee59b29ab21d0e9e3215461aba` → `75224f32c53c22979022574dedde95df15ece205`.
  - Punta de `main`: `b486fabbdc0256710e4b117cc654f128c0465943` → `a40c87405165ce28b8536529447995a42f4d8961`.
  - El mapa completo (63 commits) está en el clon `orq-limpio.git/filter-repo/commit-map` (fuera del repositorio).
- **Contenido de los archivos que siguen versionados:** no cambió. Solo se eliminaron las rutas purgadas; los hashes SHA-256 de los manifiestos y sellos OTS siguen siendo válidos para esos archivos.
- **Pendiente:** rotar el manifiesto y correr `verificar_v5.py` (B. Marin), porque este registro cambió con esta nota; revisar los DOCX de la tesis (paso 9); solicitud a GitHub Support para borrar vistas en caché y referencias de PR (paso 8).

**Complemento a la purga (17/11/2026, 16:40 Lima): L. Mostacero.**
- **Comprobación 3 del paso 5 (parcial):** se buscaron en todo el historial (`git grep` sobre todas las revisiones) los nombres de pila que constan en los archivos privados, que son tres de los cinco evaluadores. No hay coincidencias en `datos/validacion_v2/` ni en `validacion_v2/`. Aparecen solo en las transcripciones y bitácoras de los pares 24 y 25 y en `docs/reportes/brechas/oe1_nombres.csv`, donde son nombres de PNJ. Faltan los nombres de los otros dos evaluadores, que no constan en esos archivos.
- **Paso 9 (DOCX):** se buscaron esos mismos nombres dentro del contenido XML de los 10 archivos de Office distintos del historial y de los 14 que hay en disco (incluidos los ignorados). Sin coincidencias.
- **`verificar_v5.py`:** las partes 1 y 2 (manifiesto y congelamientos) se ejecutaron sin fallos. La parte 3 (reproducción) no se pudo correr en este equipo porque falta `scipy`. El registro es de solo agregar y su prefijo sellado se conserva, así que esta nota y la anterior no invalidan el manifiesto del 16/11.

- **Manifiesto rotado (17/11/2026, 16:19 Lima):** el manifiesto vigente (SHA-256 `b5eeff02192b00fbfda68bd3ad04cd61fb8cedec3a6fbe83143eb00b5701306d`, 1 220 archivos) sustituye al anterior, que se archiva como `MANIFIESTO_v5_2026-11-17_1619.sha256` (+ `.ots`; SHA-256 `bc25a09aec796397f1e6501540773dde3b38eb66aac01b0f586909ac9d7f0a1f`). Motivo: la purga por privacidad eliminó del repositorio dos archivos de `entregables_documento/` que el manifiesto anterior listaba (por eso `verificar_v5.py` los daba como faltantes). El manifiesto nuevo no los incluye y se selló en 4 calendarios; el anclaje en Bitcoin se completa después con `actualizar_ots.py`. Los manifiestos archivados siguen listando las dos rutas con su hash de contenido, sin ningún nombre. Con el manifiesto nuevo, `verificar_v5.py` termina con código 0 (todo verificado).


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `b5eeff02192b00fbfda68bd3ad04cd61fb8cedec3a6fbe83143eb00b5701306d`) y su sello se archivan como `MANIFIESTO_v5_2026-11-17_1710.sha256` (+ `.ots`). Motivo: alineación de la copia de B. Marin con el historial purgado: fusión del registro (D22–D28 locales + notas de L. Mostacero), ots anclados del 16/11 y archivos del 17/11 que no estaban en origin. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


**Alineación de la copia de B. Marin con el historial purgado (17/11/2026, 17:10 Lima).**
- **Antes del reset:** se comparó, archivo por archivo, el árbol de `origin/cierre-brechas-2026-10` (`3415669`) con el disco (`validacion_v2/_trabajo/comparar_disco_vs_origin.py`). Resultado: 2 152 iguales, 12 distintos, 2 que faltaban en disco y 235 que solo estaban en disco. Los 235 son el trabajo del 16 y el 17/11 que no se había subido: D22–D28, el addendum, el artículo v6 y las salidas de I9–I11. Los 12 distintos se respaldaron en `validacion_v2/_trabajo/respaldo_pre_reset_2026-11-17/`.
- **Fuga en disco:** los dos archivos purgados seguían en `datos/validacion_v2/entregables_documento/`, sin rastrear. Se movieron a `datos/validacion_v2/privado_no_publicar/` (ignorada) para que no vuelvan al repositorio en el próximo commit.
- **Reset:** `git reset --hard origin/cierre-brechas-2026-10`; `main` → `origin/main`. Se borraron las ramas locales `backup/*-pre-limpieza` y las referencias `refs/original/*`, que conservaban el historial con la fuga. El tag `v5-pre-geval` se actualizó a `8931e6e`. Después se ejecutó `git reflog expire` + `git gc --prune=now`. Comprobación: 0 commits con las rutas purgadas o `~$*`.
- **Restaurados desde el respaldo** (la versión local era la vigente): los `.ots` ya anclados del 16/11 (0928, 1145, 1214, lote B), `construir_manifiesto_v5.py`, `sustituciones_v5.json`, `geval_v5.py` (D22) y `main_v5.tex`/`.pdf`. El registro se fusionó: ver la nota «Fusión del registro».
- **Manifiesto local del 17/11 15:05** (`dae0618b…`, que reemplazó la rotación de L. Mostacero): se archiva como `MANIFIESTO_v5_2026-11-17_1505_copia_local.sha256` (+ `.ots`).
- **Anclajes en Bitcoin al 17:10:**
  - addendum: 976292 y 976295;
  - `articulo_v5a_congelado`: 976299;
  - D26: 976301 y 976302;
  - D27: 976303 y 976320;
  - D28 y ramas de longitud: 976316 y 976320;
  - manifiestos 1330: 976292 y 976295; 1505 y 1505_copia_local: 976316 y 976320; 1619: 976159, 976167 y 976170.
  - El de 1710 (`b5eeff02…`, la rotación de L. Mostacero) todavía no está anclado.
- **Pendiente para L. Mostacero:** los 235 archivos nuevos solo están en el disco de B. Marin. Hay que subirlos en el próximo commit, desde esta copia o con un paquete, y después alinear su copia.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `49417f2b0e4bc6ca1bb32dc2b0c15a74475aa363d3f7b1af9cd523224c7a5619`) y su sello se archivan como `MANIFIESTO_v5_2026-11-17_1715.sha256` (+ `.ots`). Motivo: nota de alineación y anclajes en Bitcoin. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D29 (17/11/2026, 17:20 Lima): ramas de robustez del addendum que faltaban (multiverso de I4, MATTR W = 50, I9 con XLM-R)

- **Qué faltaba:** el addendum (§5) hereda el multiverso de v5 y agrega la elección del NLI de I9. El artículo v6 citaba MATTR W = 50 como robustez de I5, pero su contraste no se había corrido. Tampoco las 16 especificaciones de I4 (modelo × τ × unidad), ni I9 con XLM-R.
- **Scripts nuevos** (congelados en `articulo_v5a_congelado_D29.sha256` y sellados con OpenTimestamps antes de ver sus resultados):
  - `robustez_articulo_v5a.py` (`AC.comparar` sobre los valores ya calculados de `v5_valores/multiverso`; no mide nada nuevo);
  - `multiverso_i9_xlmr_v5a.py` (I9 sobre S1 con el NLI «secundario»; resto idéntico al congelado).
  - **Declaración:** el `.ots` se generó primero solo con el script de XLM-R; luego se agregó la línea de `robustez_articulo_v5a.py` y se volvió a sellar. El sello vigente es el segundo, posterior en 1–2 minutos al inicio de la medición con XLM-R y anterior a cualquier resultado de ambos scripts.
- **Aprobación:** B. Marin, 17/11/2026 17:13 Lima (pidió correr A4 y A5 del checklist).
- **Resultados de `robustez_articulo_v5a.py`** (`robustez_articulo.json`):
  - **I4, 16 especificaciones:** en las 16, G1 tiene más contradicciones (HL de +0.04 a +0.22). En ninguna gana G1. En 10 de 16 la diferencia es significativa en contra de G1 (p < .05 unilateral, sin ajuste). La principal (mDeBERTa, τ = 0.8, turno) está entre las más débiles.
    - Conclusión con la regla del 80 %: «G1 no es mejor» se sostiene en todas.
    - «G1 es peor» se cumple en el 62 %: no alcanza el 80 % y se reporta como tendencia.
  - **I6b (MATTR W = 50):** G2 es mayor. G1 0.8244 frente a G2 0.8274; HL −0.0033 [−0.0048, −0.0016]; r = −0.67; p unilateral en contra de G1 = 0.0008. Va en dirección opuesta a I7 (distinct-2). Se reporta sin valor decisorio.
- **I9 con XLM-R:** en curso (unos 1.4 turnos/s). Su resultado se anota cuando termine.

- **Resultado de D29, I9 con XLM-R (17/11/2026, 19:20 Lima):** se midieron los 7 560 turnos de S1 con `multiverso_i9_xlmr_v5a.py`, sin cambios después del congelamiento, y se obtuvo `multiverso_I9_xlmr.json`. G1 = 0.221 y G2 = 0.436 (mediana de la proporción de turnos marcados); HL −0.211 [−0.261, −0.168]; r = +0.90 a favor de G1; p unilateral = 2.2e-6. Va en la misma dirección que con mDeBERTa (0.15 frente a 0.25), con una tasa base mayor. La agregación de `--resumir` (media de turnos por bloque y media de bloques por campaña) reproduce exactamente las medianas de mDeBERTa sobre `valores_S1.csv`. I9 sigue siendo exploratorio y esta rama no tiene valor decisorio.

- **Anclajes en Bitcoin (17/11/2026, 19:22 Lima):**
  - manifiesto 1710 (`b5eeff02…`): bloques 976325 y 976330;
  - manifiesto 1715 (`49417f2b…`): bloques 976330 y 976331;
  - `articulo_v5a_congelado_D29.sha256`: bloques 976335 y 976338. El sello de D29 queda anclado antes de este registro de resultados.
- **Otros cambios:** se agregó `scripts/instrumentos/_cache/` (pickles regenerables) a `.gitignore`. El artículo v6 incluye D28, D29, la Figura 1 y el DOI de Zenodo reservado (10.5281/zenodo.24324083).


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `d49ffeeee926ea140816cd3cb0344db046d30d74cd932dced0ca26ba4ed75005`) y su sello se archivan como `MANIFIESTO_v5_2026-11-17_1925.sha256` (+ `.ots`). Motivo: resultado de D29 (I9 con XLM-R), anclajes y artículo v6 con Figura 1. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


**Segunda purga del historial: grabaciones de reuniones (18/11/2026, 17:40 Lima): B. Marin.**
- **Motivo:** las grabaciones y transcripciones de reuniones de tesis con el asesor no son material del estudio ni deben ser públicas. Decisión de B. Marin, 18/11/2026 17:26 Lima.
- **Rutas purgadas de todo el historial** (`git filter-repo --invert-paths`, sobre la copia local de B. Marin): `audio/` y `tesis/audio/` (dos `.ogg` y sus `.txt`). Se agregaron a `.gitignore`. La copia privada está en `validacion_v2/privado_no_publicar/audio_reuniones_tesis/` (ignorada).
- **Comprobación:** 0 commits con esas rutas. Ningún manifiesto ni congelamiento incluía esos archivos.
- **Hashes nuevos:**
  - tag `v5-pre-geval`: `8931e6e` → `6bc9842`;
  - `main`: `a40c874` → `b71dc89`;
  - `75224f3` → `0e3ba0e`;
  - `3415669` → `e8f357c`;
  - commit del 17/11 `bee3cfe` → `3ef299d`.
  - El mapa completo está en `.git/filter-repo/commit-map`, en la copia de B. Marin.
- **Licencias, decididas por los autores el 18/11/2026:** código MIT (`LICENSE`); datos y documentos CC BY 4.0 (`LICENSE-DATA.md`); el material de terceros conserva la suya.
- **Artículo v6:** quedan cerrados los roles CRediT (W. Cueva: Methodology y Supervision), la declaración de uso de IA generativa (formato estándar de las revistas de alto impacto, con nombre de la herramienta) y las licencias. No queda ningún marcador pendiente.
- **Pendiente:** *force push* de las dos ramas y del tag (B. Marin), solicitud de borrado de vistas en caché a GitHub Support que incluya estas rutas, y que L. Mostacero alinee su copia.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `efc631ffb5106b1fd5a02a97b5cbbd1a37811b734503ae15cd1c29a688a765ba`) y su sello se archivan como `MANIFIESTO_v5_2026-11-18_1740.sha256` (+ `.ots`). Motivo: purga de grabaciones, licencias y artículo v6 sin pendientes. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


**Nota de trazabilidad (23/11/2026, 10:15 Lima): códigos de evaluadores y consentimientos.** Hubo un cambio de evaluadores y luego se renumeró al grupo. Por eso, en dos consentimientos firmados el código impreso no coincide con el código de análisis: los códigos E1 y E5 están intercambiados entre esos dos documentos. Los otros tres coinciden. Todos los datos, lotes, exclusiones y resultados usan el código de análisis, así que el cambio no afecta ningún resultado. Los documentos firmados no se modifican. La correspondencia vigente entre código y persona está en una nota privada, fuera del repositorio. Confirmó B. Marin.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `2b816a369ec999126bea1f6aa1bb9b20cb325e7459c04e61da6661989045e09c`) y su sello se archivan como `MANIFIESTO_v5_2026-11-23_1015.sha256` (+ `.ots`). Motivo: nota de códigos de evaluadores y consentimientos. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D30 (23/11/2026, 12:10 Lima): reanálisis exploratorio por la revisión simulada del artículo

- **Origen:** revisión simulada de tipo JAIR, hecha por B. Marin, L. Mostacero y un asistente de IA el 23/11/2026. Señaló diez hallazgos mayores, M1–M10. Los autores decidieron atender todo lo que se puede resolver con los datos existentes. **No se gasta dinero:** no se genera ningún brazo ni corpus nuevo, porque es la principal limitación del proyecto.
- **Scripts nuevos**, congelados en `articulo_v5a_congelado_D30.sha256` y sellados con OpenTimestamps antes de correrlos:
  - `reanalisis_revision_v5a.py`. Lee valores ya calculados y cuenta palabras desde la base:
    - denominadores de I4;
    - GEE binomial por bloque para I4;
    - modelos de longitud con efectos fijos de par (longitud centrada dentro del brazo y centrada globalmente) y solapamiento de longitudes;
    - sensibilidad por subconjuntos de pares (sin 01–06; 07–17 frente a 18–27);
    - costo del sistema completo;
    - conciliación de palabras y caracteres.
  - `i9_por_tipo_v5a.py`. Desagrega I9 por tipo de premisa (acción, tirada, estado) en S1 y aplica sus premisas de estado a todos los turnos elegibles de I4. Usa las mismas funciones congeladas de I9 (D25).
- **Estatus:** todo es exploratorio. No cambia el estatus de ningún instrumento, ni el resultado primario, ni las decisiones del análisis congelado.
- **Aprobación:** B. Marin, 23/11/2026 11:33 Lima.

- **Corrección de hora (23/11/2026):** el encabezado de D30 dice «12:10 Lima». La entrada se escribió a las 11:39 Lima, antes de correr los dos scripts (11:39–11:41).

- **Nota a D30 (23/11/2026, 11:55 Lima): el modo `--i4` de `i9_por_tipo_v5a.py` no se ejecuta.**
  - **Qué iba a medir:** las premisas de estado de I9 (PNJ muerto o desaparecido, misma plantilla `PV.PLANTILLAS["estado_pnj"]`, mismo mDeBERTa) sobre los turnos elegibles de I4. Son los mismos pares (premisa, oración que nombra al PNJ) que ya puntúa I4, con el umbral de I9 (τ = 0.5). Eso equivale a la especificación del multiverso `I4__mdeberta_t0.5`, ya calculada y congelada antes de D29.
  - **Diferencia:** I9 también considera los PNJ mencionados en los tres turnos anteriores. Por eso la equivalencia es aproximada, y así se declara.
  - **Resultado que se usa:** el de esa especificación. HL +0.136; r = −0.85; p unilateral en contra de G1 = 0.007 (10 pares).
  - **Motivo:** la medición por CPU habría tomado unas 4 h y no agrega nada a ese resultado.
  - **Sin cambios:** el modo `--s1` sigue corriendo, y el script congelado no se modifica.

- **Resultados de D30 (23/11/2026, 15:05 Lima).**
  - **`reanalisis_revision.json`.** I4: 4 821 turnos elegibles en G1 (16 campañas) y 2 683 en G2 (20); 10 pares con turnos elegibles en ambos brazos. Wilcoxon «G1 con más elegibles»: p = 0.092. GEE por bloque (26 pares, 7 504 turnos): OR de G1 1.47 [0.93, 2.33], p = 0.10; OR por bloque 1.07 [0.93, 1.24].
  - **Longitud.** Medias de campaña: G1 de 142 a 176 palabras por turno, G2 de 111 a 146; solo 2 campañas de cada brazo caen dentro del rango del otro. Pendiente dentro del brazo:
    - I7: +6.2e-5 por palabra (p = 0.011);
    - I4, I5 e I9: no significativa.
  - **Efecto de I9 según cómo se centra la longitud:** −0.088 [−0.133, −0.042] con la longitud centrada en cada brazo; −0.167 [−0.305, −0.030] con la longitud centrada globalmente.
  - **Sensibilidad (sin los pares 01–06; 07–17 frente a 18–27):** la dirección de I7 e I9 se mantiene; I4 e I5 son nulos en todos los subconjuntos.
  - **`i9_por_tipo.json` (S1).**
    - **Acción:** sin diferencia (r = −0.02). Sí difiere la cobertura: en G1, 1 377 de 3 780 turnos tienen algún par acción–oración, frente a 3 208 en G2. Con un par presente, las tasas son similares: 409 de 1 377 (0.30) y 858 de 3 208 (0.27).
    - **Tirada:** 25 pares, r = +0.34, p = 0.07.
    - **Estado:** 10 pares, G1 peor (r = −0.60; p en contra de G1 = 0.053), en la misma dirección que I4.
    - **Conclusión:** la diferencia global de I9 a favor de G1 viene sobre todo de la menor cobertura de pares de acción en G1, no de una menor tasa de contradicción cuando el par existe.
  - **Nota técnica:** el modo `--resumir` del script congelado lee también el archivo de `--i4`, que no se ejecutó (nota anterior). Para correr el script sin modificarlo, se creó ese archivo solo con el encabezado. Por eso su sección del JSON sale vacía (0 turnos), y no se usa.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `5361ec5148a0af10debbabb55e6ed2a10846cb3df79fdc20651b89eec34a5176`) y su sello se archivan como `MANIFIESTO_v5_2026-11-23_1510.sha256` (+ `.ots`). Motivo: D30: reanálisis por la revisión y artículo v6 reescrito. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D31 (23/11/2026, 16:40 Lima): análisis complementarios de I4 por la segunda revisión simulada

- **Origen:** segunda revisión simulada del artículo (23/11/2026), que recomendó rechazo. Señaló que las premisas de I4 incluyen «capturado o prisionero» y el texto solo decía «muerto o desaparecido»; que la elegibilidad de I4 difiere por brazo; que el GEE de D30 incluye pares con un solo brazo elegible; y que no se sabe si el DM tenía en su contexto el dato que contradice. Los autores decidieron atender todo lo que se resuelve con datos existentes. **No se gasta dinero.**
- **Script nuevo**, congelado en `articulo_v5a_congelado_D31.sha256` y sellado con OpenTimestamps antes de correrlo: `experimento/scripts/reporte_v2/d31_i4_estado_presencia_v5a.py` (SHA-256 `5fb8d2a03ee1bd8252c67bfde031e14501e092d5b851646d7c676a4625869144`). Lee el corpus NLI de I4 (`nli_v5/corpus/I4_principal`), la base y las bitácoras; no puntúa texto nuevo. Usa el umbral congelado de I4.
  1. I4 por tipo de estado (muerto, desaparecido, capturado o prisionero): turnos, contradicciones y comparación pareada donde ambos brazos tienen turnos del tipo.
  2. Tasa incondicional: turnos con contradicción sobre todos los turnos válidos (1–1400), 27 pares.
  3. GEE binomial por bloque solo con los pares con elegibles en ambos brazos, con errores robustos y con la corrección de Mancl y DeRouen (`bias_reduced`).
  4. Presencia en el prompt: para cada mención elegible en los pares con bitácora completa (07–27), si el PNJ figuraba en el bloque [1] del contexto del DM y con qué estado.
- **Control:** el script verifica que la tasa global por campaña reproduce `v5_valores/I4.csv`.
- **Estatus:** todo es exploratorio. No cambia el estatus de I4 ni el resultado primario.
- **Aprobación:** B. Marin, 23/11/2026 16:14 Lima («haz los arreglos»).

- **Resultados de D31 (23/11/2026, 16:50 Lima)**, en `datos/datos_v2/articulo_v5a/d31_i4_estado_presencia.json`. El control reproduce `I4.csv` exactamente (diferencia máxima 0.0; τ = 0.8).
  - **Por tipo de estado** (turnos elegibles, contradicciones):
    - muerto: G1 1 298 (607), G2 1 595 (485); 6 pares con ambos brazos, HL +0.109 [−0.080, 0.328], r = −0.52;
    - desaparecido: G1 1 769 (706), G2 150 (28); 3 pares, HL +0.070, r = 0.00;
    - capturado o prisionero: G1 1 754 (545), G2 941 (110); 3 pares, HL +0.174, r = −1.00 (p en contra de G1 = 0.125).
    - Un turno puede tener premisas de más de un tipo. En los tres tipos la tendencia es la misma (más contradicciones en G1), con muy pocos pares por tipo.
  - **Tasa incondicional** (27 pares): medianas 0.023 (G1) y 0.007 (G2); HL +0.026 [0.003, 0.054]; r = −0.47; p en contra de G1 = 0.017. Mezcla dos cosas: G1 nombra más a PNJ no vivos y, al nombrarlos, los contradice más.
  - **GEE con los 10 pares completos:** OR de G1 1.16; IC 95 % robusto [0.67, 2.00] y con corrección de Mancl y DeRouen [0.60, 2.26] (p = 0.66). El OR de 1.47 de D30 dependía en parte de pares con un solo brazo elegible.
  - **Presencia en el prompt** (pares 07–27): en G1, las 4 290 menciones elegibles tenían al PNJ en el bloque [1] con el mismo estado; en G2, 2 082 de 2 208 (94 %). Tasa de contradicción con el dato presente: G1 0.39, G2 0.26. Las contradicciones que mide I4 no se explican por falta del dato en el contexto.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `9891c132687d6c6592c01e77794a785adce9af71735b382906dd0f4e1f182545`) y su sello se archivan como `MANIFIESTO_v5_2026-11-23_1700.sha256` (+ `.ots`). Motivo: D31: analisis complementarios de I4 y articulo JAIR v7 (arreglos sin costo de la segunda revision). Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D32 (23/11/2026, 17:30 Lima): análisis complementarios por la revisión simulada del artículo v7

- **Origen:** tercera revisión simulada (del v7, 23/11/2026), que recomienda rechazo con invitación a reenviar. Pide, entre otras cosas:
  - aplicar la regla congelada de la familia léxica;
  - aplicar el criterio de robustez del 80 %;
  - ponderar I4 por turnos;
  - reportar la exactitud del extractor por brazo y los fallos de generación por brazo;
  - muestrear la tabla de ejemplos al umbral congelado.

  Los autores deciden atender lo que se resuelve con datos existentes. **No se gasta dinero.**
- **Script nuevo**, congelado en `articulo_v5a_congelado_D32.sha256` y sellado con OpenTimestamps antes de correrlo: `experimento/scripts/reporte_v2/d32_revision_v7_v5a.py` (SHA-256 `a7488aa3fd2f619899f30a2d978d2b92f0d94d107d592fd06f4f289fd851ad05`). No usa ningún modelo. Lee valores congelados, el corpus NLI de I4, las respuestas del lote C, la base y las bitácoras.
- **Lo que hace:**
  1. Veredicto de la familia léxica según la regla congelada.
  2. Criterio del 80 % para I4 (16 especificaciones) y para I7 (principal, truncamiento, residuos y todos los turnos).
  3. Razón de odds común de Mantel–Haenszel de I4 en los 10 pares completos, y contraste sin los pares con menos de 30 turnos elegibles en algún brazo.
  4. Exactitud del extractor según el lote C, por brazo y estrato. La exclusión de E2 en C3 es la misma que la de la consolidación congelada.
  5. Turnos válidos por brazo y rechazos (✗) de validación y escritura en las bitácoras.
  6. Muestra de 6 oraciones por brazo marcadas al umbral τ congelado (semilla 20261123) para la tabla de ejemplos.
- **Estatus:** descriptivo o exploratorio. No cambia el estatus de ningún instrumento.
- **Aprobación:** B. Marin, 23/11/2026 16:59 Lima («aplica las correcciones»).

- **Resultados de D32 (23/11/2026, 17:40 Lima)**, en `datos/datos_v2/articulo_v5a/d32_revision_v7.json`. Control: el extractor reproduce 53/59, y los marcados 35/40, como en `resultados_lote_C.md`.
  - **Familia léxica, según la regla congelada:** se sostiene a favor de G1 en la especificación principal (I7, Holm p < 0.001) y en el truncamiento. No se sostiene con residuos agrupados. Los artículos v6 y v7 decían «no evidence» para la diversidad léxica. Desde el v8 se reporta el veredicto de la regla, y la lectura conservadora (MATTR W = 50 en contra, cerca del techo, colinealidad con la longitud) queda como interpretación declarada de los autores.
  - **Criterio del 80 %:**
    - I7 a favor de G1 se cumple en 3 de 4 especificaciones (75 %): no es robusto por el criterio. Las especificaciones son la principal, el truncamiento, los residuos y la versión con todos los turnos, que da HL +0.0010 [0.0007, 0.0015].
    - I4 en contra de G1: 10 de 16 (62.5 %), tampoco es robusto. A favor de G1: 0 de 16.
  - **I4 ponderado:** la razón de odds de Mantel–Haenszel en los 10 pares completos es 1.86 [1.51, 2.30], con fuerte heterogeneidad (Breslow–Day p < 0.001), dominada por los pares con muchos turnos de G1. Sin los pares con menos de 30 elegibles en algún brazo (quedan 06, 07, 16, 19, 26 y 27): G1 peor en los 6 pares, HL +0.154 [0.053, 0.284], p unilateral en contra de G1 = 0.016.
  - **Lectura:** la tendencia en contra de G1 en I4 es consistente entre ponderaciones y subconjuntos. Ni el contraste primario congelado ni el criterio del 80 % la confirman, y la validez de I4 en datos reales es limitada.
  - **Extractor:** hecho correcto en 25/29 ítems decididos de G1 (0.86) y 28/30 de G2 (0.93); 3 empates en cada brazo. 35/40 entre marcados y 18/19 entre no marcados.
  - **Turnos:** 37 800 válidos de 37 800 en cada brazo, sin turnos inválidos.
  - **Bitácoras (pares 07–27):** rechazos de escritura de deltas, 5 921 en G1 frente a 1 892 en G2; rechazos de validación, 915 frente a 839, en unos 29 200 turnos por brazo.
  - **Muestra de la tabla de ejemplos:** 6 oraciones por brazo al umbral τ = 0.8.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `13d59767c0f5923d059e7291c112746522d8b106ab2e655b32d15f58689ab5d3`) y su sello se archivan como `MANIFIESTO_v5_2026-11-23_1815.sha256` (+ `.ots`). Motivo: D32 y articulos JAIR v8 y Computational Linguistics v1. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `82186ac3f06620f62f1b9980efc30631416e0d615682c7e78ec5bb511031c424`) y su sello se archivan como `MANIFIESTO_v5_2026-11-24_0010.sha256` (+ `.ots`). Motivo: articulo JAIR v9 (arreglos sin costo de la cuarta revision; destino unico JAIR). Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D33 (24/11/2026, 11:00 Lima): agregados interpretativos del artículo v9–v10, sin análisis nuevos

- **Origen:** quinta revisión simulada (v9, 24/11/2026). Señaló que el v9 introducía elementos posteriores al análisis que no figuraban en el registro.
- **Qué se agrega al artículo**, todo después del análisis principal y sin código ni datos nuevos:
  1. **I4 solo con «muerto».** Es un contraste descriptivo, sin prueba: 6 pares, HL +0.109 [−0.080, 0.328], r = −0.52. Las cifras salen de `d31_i4_estado_presencia.json` (D31, ya congelado).
  2. **Detector de reglas previo** (`cl2_pnj_inactivo_actua`, batería propia anterior al plan, nunca auditado), con las cifras de `docs/resultados/resultados_tesis.md` (Tabla 11). Se reporta solo por completitud y no como corroboración de I4.
  3. **Lectura declarada de las pruebas S1 (I10) y T1 (I9)**, como pruebas que apuntan al constructo solo de forma indirecta. No cambia el estatus de ningún instrumento.
  4. **Diferencia de segunda persona entre brazos**, atribuida en buena parte a las instrucciones del narrador de G1. Ese prompt exige líneas textuales entre comillas y una sección de presión. El diseño no permite separar este efecto del de la descomposición.
- **Otros cambios:**
  - la etiqueta «Review» de la tabla de desviaciones se explica en el texto;
  - la limitación de presupuesto se redacta como restricción (proyecto sin financiamiento, fondos agotados por el corpus).
- **Estatus:** ninguno de estos cambios altera el estatus de un instrumento ni el resultado primario.
- **Aprobación:** B. Marin, 24/11/2026 10:53 Lima (envío de la revisión para su atención).


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `565589557a6986b69ec1ed050caba81ea3bf57b351d128f42f4f196488dee6cb`) y su sello se archivan como `MANIFIESTO_v5_2026-11-24_1110.sha256` (+ `.ots`). Motivo: D33 y articulo JAIR v10. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D34 (24/11/2026, 11:40 Lima): estimando explícito del artículo (v11), sin análisis nuevos

- **Origen:** sexta revisión simulada (v10) y consulta de B. Marin sobre cómo defender que G1 gaste más y escriba más largo sin generar ramas nuevas, que el proyecto no puede financiar.
- **Qué se agrega al texto** (interpretativo y posterior al análisis principal; no cambia el estatus de ningún instrumento ni el resultado primario):
  1. El estimando es el efecto total de reemplazar un diseño por el otro tal como se construyeron.
  2. Las llamadas extra y la mayor longitud de G1 son consecuencias del tratamiento, no diferencias previas entre brazos. Ajustarlas estima otro efecto (a presupuesto o longitud fijos) y puede sesgar el efecto total (Rosenbaum, 1984; Montgomery, Nyhan y Torres, 2018). Por eso los análisis ajustados por longitud se presentan como sensibilidad y no como corrección.
  3. El costo se reporta junto a cada resultado (Kapoor et al., 2025).
  4. En la Discusión, un argumento lógico: para una afirmación de «no mejora», el cómputo extra de G1 juega en contra de la conclusión. Se declara el riesgo opuesto: un beneficio de la estructura cancelado por un costo de las llamadas extra, que solo una rama con presupuesto igualado descartaría.
- **Correcciones menores del v10:**
  - la comparación de prompts ahora se presenta como inferencia (los dos prompts piden detenerse tras la reacción);
  - el contraste de «muerto» lleva su intervalo como descriptivo;
  - D33 tiene cuatro agregados, no tres.
- **Aprobación:** B. Marin, 24/11/2026 11:18 Lima.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `8160f7145c6e50ace23c8ea00a02991fe0eb72e15511daeb1897f74806ac4bc1`) y su sello se archivan como `MANIFIESTO_v5_2026-11-24_1145.sha256` (+ `.ots`). Motivo: D34 y articulo JAIR v11. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.

- **Nota a D34 (24/11/2026, 11:35 Lima): alineación del texto con el estimando (artículo v12).** Séptima revisión simulada. No hay análisis nuevos.
  1. La longitud se describe como mediadora del efecto total, no como confusor: cambian el resumen, §6.3, la figura de longitud, §7 y las conclusiones.
  2. El mensaje metodológico pasa a ser «el instrumento y el estimando elegido para la longitud cambian al ganador aparente», en vez de «pueden invertir la conclusión».
  3. Se retira «G1 is dominated» y se escribe «sin ganancia medible a 2.86 veces las llamadas»: distinct-2 favorece a G1 y el nulo de I4 descansa en 10 pares.
  4. La tasa incondicional de I4 (D31) se presenta como la cantidad descriptiva coherente con el estimando, porque no condiciona en una variable post-tratamiento, junto al primario congelado, que no cambia.
  5. Se declara en §5 que el estimando se escribió después del análisis principal.
  6. Se corrige el conteo: cinco agregados interpretativos, cuatro en D33 y uno en D34.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `6d9ffed95fc2a55c2368128675deeb908dea45fb8993e19939c4321ca42340cd`) y su sello se archivan como `MANIFIESTO_v5_2026-11-24_1150.sha256` (+ `.ots`). Motivo: nota a D34 y articulo JAIR v12. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.
- **Nota a D34 (24/11/2026, 12:05 Lima): artículo v13.** La octava revisión simulada dio revisión menor. Se cambió una sola frase en §6.3. Antes decía que distinct-2 era «mediado por la longitud». Ahora lo describe como un efecto total real pero despreciable (unos 0.14 bigramas distintos por cada 100 palabras), contrario a MATTR. Se corrige además la propuesta del revisor: el efecto se mantiene con el truncamiento y solo desaparece con los residuos agrupados.


- **Manifiesto rotado (16/11/2026):** el manifiesto vigente (SHA-256 `a9238e0940c7b60880f071ab9b0d5ebe7634515d435d13ecd0c5658e1a91d54f`) y su sello se archivan como `MANIFIESTO_v5_2026-11-24_1205.sha256` (+ `.ots`). Motivo: articulo JAIR v13 (version de envio). Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D35 (24/11/2026, 18:20 Lima): nueva validación de I4 con un codebook revisado, los autores como anotadores y un juez LLM

- **Origen.** La revisión simulada de la v13 mantiene la revisión mayor. La objeción central: la validez de I4 descansa en una referencia humana con κ = 0.29. Los evaluadores externos no están disponibles para otra ronda y no hay presupuesto. Los autores deciden (B. Marin, 24/11/2026 16:15) cambiar el destino a TMLR y reforzar la validez de I4 sin costo.
- **Codebook v2** (`lote_D/codebook_I4_v2.md`). Se redactó a partir de los desacuerdos del lote C:
  - qué cuenta como capturado y como desaparecido;
  - que un capturado puede hablar o mirar;
  - que no se supone una resolución fuera de cámara;
  - una tercera respuesta, «No se puede saber», con reglas de uso.

  El borrador 1 trataba los hechos muy antiguos como «No se puede saber». Se corrigió antes de congelar porque contradecía la regla «tomar el hecho como cierto». Por la misma razón se retiró la distancia en turnos.
- **Lote D** (`construir_lote_D.py`, semilla 20261124): 96 oraciones de I4 de la partición de prueba, nuevas respecto del lote C, más 5 controles del lote C.
  - Estratos: brazo × estado × marca, 8 por celda. En G2 marcado faltaron 2 y se completaron con otras celdas.
  - Anotadores: B. Marin (A1) y L. Mostacero (A2), con formulario `formulario_D.html` (SHA-256 `0be24d76…5a2d`), sin brazo, marca ni probabilidad, con práctica (mínimo 5 de 6).
  - Los desacuerdos se resuelven por discusión sin ver brazo ni marca, en `adjudicacion_D.csv`.
- **Lote J:** 295 oraciones para el juez, en lugar de 300. El tope de 2 por PNJ y campaña impidió completar algunas celdas.
- **Juez LLM** (`juez_llm_I4.py`): `gemini-3.1-flash-lite` (Google AI Studio, nivel gratuito), temperatura 0, salida JSON. Recibe el mismo codebook y ve lo mismo que un anotador humano.
  - Se fijó el modelo tras listar los disponibles y correr un piloto con los 6 ítems de práctica, que no son datos del estudio. Resultado: 5/6 correctos; falló P6, cuya respuesta esperada era «No se puede saber». El prompt no se ajustó tras el piloto.
  - Juzga los lotes D, J y C (los 59 ítems de I4 del lote C).
- **Análisis congelado** (`analizar_lote_D.py`):
  - acuerdo entre autores: κ y α con IC bootstrap;
  - precisión y omisión de I4 por brazo y estado, con IC de Wilson, con «No se puede saber» excluido y también contado como No;
  - κ del juez contra la referencia de los autores y contra la mayoría humana del lote C.
  - **Regla:** el juez solo se usa para estimar en el lote J si κ(q2, juez vs autores) ≥ 0.6.
- **Limitaciones declaradas de antemano:**
  - los autores no son anotadores independientes;
  - el cegamiento al brazo es imperfecto, porque la prosa de G1 tiene rasgos de estilo reconocibles (líneas de PNJ entre comillas, mayor longitud);
  - el juez LLM corre en un servicio cuyo modelo puede cambiar; queda registrado el `modelVersion` de cada respuesta.
- **Congelamiento:** todos los archivos están en `validacion_I4_v2_congelado_D35.sha256`, sellado en 4 calendarios antes de cualquier etiquetado humano o del juez sobre datos del estudio.
- **Estatus:** el resultado primario y la regla congelada de I4 no cambian. D35 aporta evidencia de validez, no cambia el estatus de I4.
- **Aprobación:** B. Marin, 24/11/2026 16:57 Lima (codebook revisado por los dos autores; L. Mostacero confirma su disponibilidad).


- **Nota a D35 (26/11/2026, 10:30 Lima): etiquetas y juez.**
  - **A2** llegó como `.xlsx` generado con openpyxl, con todos los valores como texto. Se reconstruyó el CSV en el formato del formulario y se conservó el original como `etiquetas_D_A2_recibido.xlsx`. El orden de los ítems y de la práctica coincide exactamente con el barajado del formulario para el código A2.
  - **A1** no es el export crudo del formulario: su columna `orden` sigue a los id y las filas de práctica tienen las columnas corridas. Los autores deciden (B. Marin, 25/11/2026 14:19) aceptar ambos archivos como finales. Las respuestas se emparejan por id.
  - **Desacuerdos A1/A2:** 40 de 96 ítems (q1: 25; q2: 20). Se listan sin brazo ni marca en `lote_D/desacuerdos_D.html` (`listar_desacuerdos_D.py`).
  - **Juez:** el 25/11 a las 23:05 se cortó por falta de red. El mensaje de error de `requests` escribió la URL con la clave en `juez.err`; se redactó, se verificó que no está en ningún otro archivo ni en el historial de git, y el lanzador `_trabajo/correr_juez.py` ahora redacta cualquier clave antes de escribir el log. `juez_llm_I4.py`, congelado, no cambió. Los autores rotan la clave.


## D36 (26/11/2026, 10:30 Lima): análisis exploratorios pedidos por las revisiones ciegas de v13 (JAIR y TMLR)

- **Origen.** Dos revisiones simuladas ciegas de la v13 (25/11/2026), una con criterios de JAIR y otra con los de TMLR, piden análisis que pueden hacerse sin datos nuevos. Todos los análisis son exploratorios, solo leen datos ya calculados o la base con SELECT, usan el umbral congelado y no cambian el estatus de ningún resultado ni el primario.
- **(1) I4 sin la sección «presión» de G1** (`d36_i4_sin_presion_v5a.py`). El script reproduce el original.
  - Salen 1 370 de 6 605 pares de G1; los turnos elegibles pasan de 4 821 a 4 791 y los marcados de 1 858 a 1 805.
  - Condicionado: HL +0.065 [−0.054, 0.181].
  - Incondicional: HL +0.025 [0.003, 0.051], p = 0.017 contra G1.
- **(2) Longitud e I4 normalizado** (`d36_i4_densidad_v5a.py`).
  - Palabras por turno: G1 158.5 frente a G2 117.0 (razón por par 1.35). Sin «presión», 126.0 (razón 1.06).
  - Marcas por cada 10 000 palabras: G1 1.38 frente a 0.58, HL +1.50 [−0.09, 3.37], p = 0.033 contra G1. Sin «presión», HL +1.98 [0.09, 4.11].
  - Marcas por oración elegible: HL +0.079 (p = 0.065). Sin «presión», +0.101 [0.003, 0.194].
- **(3) Origen de la elegibilidad y estado de referencia** (`d36_i4_densidad_v5a.py`, `d36_pnj_no_vivos_v5a.py`, `d36_reversiones_estado_v5a.py`).
  - Concentración: en G1, cada una de las 16 campañas con turnos elegibles tiene un solo PNJ no vivo (16 en total), que reúne el 100 % de las marcas. En G2 hay 50 PNJ en 20 campañas, y el PNJ con más marcas reúne el 86 %.
  - Persistencia mediana (turnos elegibles sobre los turnos restantes desde el cambio de estado): G1 0.36, G2 0.03.
  - En la base, G1 tiene 109 PNJ y G2 242. Pasan a «dead» 12 y 46, y de ellos cambian después a otro estado 8 y 18.
  - Lectura: I4 en G1 depende de un PNJ central por campaña que la narración sigue mencionando, y el estado de referencia no es estable en ninguno de los dos brazos. Se reporta como descripción, no como medida de resultado.
- **(4) EAD** (`d36_ead_v5a.py`), sobre el texto completo, con V = 1 031 281 bigramas distintos del corpus.
  - EAD-2 por turno: G1 0.970 frente a 0.982 (G1 menor). Sin «presión», 0.9816 frente a 0.9816.
  - EAD-2 por campaña: 0.332 frente a 0.382 (G1 menor, también sin «presión»).
  - La ventaja de G1 en I7 (truncado a 100 palabras) no se mantiene con EAD.
- **(5) Épocas** (pares 01–06, 07–17 y 18–27; `d36_epocas_bootstrap_v5a.py`): sin interacción brazo × época. Kruskal–Wallis de las diferencias: I4 condicionado p = 0.14, incondicional p = 0.73, I7 p = 0.43.
- **(6) Contraste por pares remuestreados** (10 pares completos, conteos sumados).
  - Diferencia de proporción +0.179, bootstrap de pares [0.099, 0.257].
  - OR 2.47 [1.63, 3.83]; permutación exacta dentro de pares, p bilateral = 0.002.
  - Discrepa del GEE con corrección de Mancl–DeRouen (OR 1.16 [0.60, 2.26]) porque los conteos sumados ponderan por turnos elegibles (pares 11 y 13). Se reporta como otra muestra de que el estimando cambia el resultado.
- **(7) Jugador Hermes en los pares 4–6** (`verificacion/modelo_jugador_mixtos.py`):
  - par 04: G1 turnos 1–27, G2 turnos 1–39;
  - par 05: turnos 1–2 en ambos brazos;
  - par 06: G1 ninguno (se regeneró desde el turno 1), G2 turnos 1–2.
- **(8) Modelo servido.** Los GM llaman a `google/gemma-4-31B-it` por la API compatible con OpenAI de DeepInfra (endpoint estándar; `-turbo` y `-Ultra` tienen otros identificadores), sin `top_p` (valor por defecto del proveedor) y con razonamiento desactivado (`enable_thinking: False`). La única huella del modelo (`motor/entorno/manifiesto_2026-08-28.json`) es anterior a la generación, así que un cambio del proveedor durante septiembre no puede descartarse.
- **Estatus:** ningún análisis cambia el primario, la regla congelada ni el estatus de las hipótesis. En el artículo van como análisis de sensibilidad posteriores a la revisión, marcados como tales.
- **Aprobación:** pendiente de los autores.


- **Manifiesto rotado (26/11/2026):** el manifiesto vigente (SHA-256 `b3a73b194675ed8bd832ad6cc6a15fb8492442e62a4a527730bc877d0640bb43`) y su sello se archivan como `MANIFIESTO_v5_2026-11-26_1040.sha256` (+ `.ots`). Motivo: D36 (analisis exploratorios de las revisiones ciegas de v13) y nota a D35. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Aprobación de D36:** B. Marin, 26/11/2026 09:54 Lima.


- **Manifiesto rotado (26/11/2026):** el manifiesto vigente (SHA-256 `8f4de086fbe1a00bdccfde7388ab270ec51462ad4be562d726ed4d2cae9042b4`) y su sello se archivan como `MANIFIESTO_v5_2026-11-26_0955.sha256` (+ `.ots`). Motivo: aprobacion de D36. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Nota a D35 (26/11/2026, 10:20 Lima): adjudicación.** B. Marin y L. Mostacero resolvieron los 40 desacuerdos por discusión entre ambos, sin ver brazo ni marca, a partir de `lote_D/desacuerdos_D.html` (disponible desde el 25/11/2026). Entregaron `adjudicacion_D.csv` el 26/11/2026 a las 10:13. El archivo completa exactamente las preguntas en desacuerdo, con valores válidos. Se corrió `analizar_lote_D.py` con el lote J del juez aún incompleto (229 de 295); el análisis se repite al completarlo.


- **Manifiesto rotado (26/11/2026):** el manifiesto vigente (SHA-256 `9bce2f64a7faedb7e79c4fa272384bdd5da67eeb52249d2053f1344ea6a3b046`) y su sello se archivan como `MANIFIESTO_v5_2026-11-26_1020.sha256` (+ `.ots`). Motivo: nota a D35 (adjudicacion). Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Resultados de D35 (26/11/2026, 17:05 Lima): análisis congelado con el lote J completo (295/295)** (`lote_D/resultados_lote_D.json`).
  - **Controles:** A1 no falló ninguno; A2 falló 1 de 5.
  - **Acuerdo entre autores:** P1 κ = 0.44 [0.26, 0.60]; P2 κ = 0.39 [0.21, 0.57].
  - **Juez frente a la referencia adjudicada:**
    - P2: κ = 0.76 [0.57, 0.89]. **El juez es válido por la regla congelada (≥ 0.6).**
    - P1: κ = 0.24; no se usa para auditar el estado.
    - Frente a la mayoría del lote C (P2): κ = 0.68.
  - **I4 en el lote D (referencia de los autores):** precisión 31/33 = 0.94 [0.80, 0.98]; omisión 26/28 = 0.93 [0.77, 0.98].
  - **I4 en el lote J (juez):**
    - Total: precisión 99/122 = 0.81 [0.73, 0.87]; omisión 93/119 = 0.78 [0.70, 0.85].
    - G1: precisión 0.84 [0.73, 0.91]; omisión 0.80 [0.68, 0.88].
    - G2: precisión 0.79 [0.67, 0.87]; omisión 0.76 [0.64, 0.85].
  - **Lectura:** la mayoría de las oraciones elegibles contradicen el estado registrado, estén marcadas o no. La marca de NLI discrimina poco y su error no difiere entre brazos.


## D37 (26/11/2026, 17:05 Lima): corrección de I4 por el error del estado de referencia, por brazo (exploratorio)

- **Origen.** La revisión ciega con criterios de TMLR (cambio crítico C4) pide comprobar que el resultado contra G1 no se debe a que el extractor registra el estado con distinta exactitud en cada brazo.
- **Método** (`correccion_extractor_D37.py`). Se usan las etiquetas ya existentes del lote D (referencia adjudicada de los autores) y del lote J (juez). Para cada brazo se pondera cada celda estado × marca por su tamaño en la población de pares oración–PNJ de la partición de prueba. Se estiman P(P1 = Sí), que es la exactitud del estado, y P(P1 = Sí y P2 = Sí), que es la contradicción real entre los pares elegibles. «No se puede saber» cuenta como No. Los IC salen de un bootstrap de ítems por celda (2000 réplicas, semilla 20261124). No se generan etiquetas nuevas.
- **Resultados:**
  - Autores (lote D, 8 ítems por celda):
    - estado correcto: G1 0.70 [0.60, 0.81], G2 0.45 [0.29, 0.59];
    - contradicción real: G1 0.65 [0.56, 0.76], G2 0.40 [0.24, 0.54].
  - Juez (lote J):
    - estado correcto: G1 0.78 [0.70, 0.85], G2 0.82 [0.75, 0.88];
    - contradicción real: G1 0.63 [0.54, 0.71], G2 0.65 [0.59, 0.71].
    - P1 del juez no está validada (κ = 0.24).
- **Lectura:** ninguna de las dos fuentes indica que el estado de G1 sea menos exacto. La proporción de contradicciones reales entre los pares elegibles es igual o mayor en G1, y G1 tiene más pares elegibles por palabra (D36). El error del extractor no explica la dirección contra G1. Son estimaciones agrupadas por brazo, no inferencia por par.
- **Estatus:** exploratorio. No cambia el primario ni ninguna regla congelada.
- **Aprobación:** pendiente de los autores.


- **Manifiesto rotado (26/11/2026):** el manifiesto vigente (SHA-256 `5999c8ea6298318ae1ab497c97a60ecd7db46645c064aca61422db26c841a467`) y su sello se archivan como `MANIFIESTO_v5_2026-11-26_1705.sha256` (+ `.ots`). Motivo: resultados de D35 (lote J completo) y D37. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Aprobación de D37:** B. Marin, 26/11/2026 17:12 Lima.


- **Manifiesto rotado (26/11/2026):** el manifiesto vigente (SHA-256 `f416c6ec3328c7ffd0e4d6c904753b396b6cdc55e4493b13d62cd7864f3ce810`) y su sello se archivan como `MANIFIESTO_v5_2026-11-26_1713.sha256` (+ `.ots`). Motivo: aprobacion de D37. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Nota a D36 (26/11/2026, 19:42 Lima): prueba de permutación de la OR combinada y vía de escritura del estado.** Ambas surgen de la revisión ciega de v14.
  - **(6) Permutación.** El cálculo de p = 2/1024 = 0.002 es correcto, pero esa p es el piso de la prueba. La OR de conteos sumados (2.47) no estratifica por par. Al intercambiar los brazos de un par se mueven entre brazos celdas de tamaño muy distinto: el par 11 tiene 716 turnos elegibles en G1 y 5 en G2, y el par 13 tiene 922 y 17. Por eso la configuración observada es la de OR máxima, aunque en 3 de los 10 pares (11, 13 y 23) la proporción marcada sea mayor en G2. La p mide el contraste de brazo junto con las diferencias de elegibilidad entre pares, no solo la tasa. Se añade al mismo script (`d36_epocas_bootstrap_v5a.py`, clave `pares_completos_MH`) la OR de Mantel-Haenszel estratificada por par:
    - OR 1.86, con IC 95 % por bootstrap de pares [1.17, 2.94] (2000 réplicas, semilla 20261126);
    - permutación exacta dentro de par: p bilateral 0.043.
  - La prueba por par sobre la diferencia de proporciones sigue siendo la del primario (Wilcoxon exacto, p = 0.28). En el artículo, la p de la OR sumada deja de presentarse como evidencia y se reporta la de Mantel-Haenszel.
  - **Vía de escritura del estado** (`d36_escritura_estado_v5a.py` → `d36_escritura_estado.json`). En la base, todos los cambios de status de PNJ aceptados vienen del extractor compartido, en ambos brazos: G1 82 cambios, 56 de ellos a un estado no vivo; G2 324 y 298. El Agente del Mundo de G1 logró escribir un solo delta sobre un PNJ, que no era de status.
  - En las bitácoras completas (pares 07-27), las 5,921 líneas de rechazo de escritura de G1 se reparten así:
    - 2,745 son del Mundo: 1,815 por entidad inexistente, 845 rechazadas por la base (30 de ellas de status) y el resto mal formadas;
    - 3,176 son del extractor o de los eventos, sobre todo PNJ o entidades inexistentes.
  - Las 1,892 líneas de G2 son todas del extractor o de los eventos. El texto de v14 que decía «sobre todo propuestas del Mundo» se corrige.
  - **Estatus:** exploratorio. No cambia el primario ni ninguna regla congelada.


- **Manifiesto rotado (26/11/2026):** el manifiesto vigente (SHA-256 `5d61bdfdb0fa40e7a8ccc6653c8d47e6c813ea733766ab96cb068b2b15f906e5`) y su sello se archivan como `MANIFIESTO_v5_2026-11-26_1942.sha256` (+ `.ots`). Motivo: nota a D36: OR de Mantel-Haenszel y via de escritura del estado. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D38 (26/11/2026, 21:48 Lima): lote B completo, archivos reparados y consolidación (solo tesis)

- **E4 escribió el código E3 por error.** Envió `etiquetas_B1_E3.csv` y `etiquetas_B2_E3.csv` y avisó por mensaje que había puesto «E3 de casualidad».
  - **Verificación:** en ambos lotes, el orden de los 55 ítems y el de la práctica coinciden con la semilla del código escrito (`valB-B1-E3` con intento de práctica 5; `valB-B2-E3` con intento 3), no con la de E4.
  - Las respuestas no son las del E3 real: coinciden 13 de 55 en B1 y 6 de 55 en B2. Los intentos de práctica también difieren (el E3 real aprobó en el primero).
  - **Archivos:** los originales quedan sin cambios en `recibidos/originales_recibidos/` como `*_E4_recibido_como_E3.csv`. Las copias para consolidar (`etiquetas_B1_E4.csv`, `etiquetas_B2_E4.csv`) solo cambian la columna `evaluador` de E3 a E4.
  - **Consecuencia:** E4 vio los ítems en el mismo orden que E3, no en un orden propio. El orden no entra en ninguna regla congelada; se declara.
- **B2_E2 llegó guardado desde Excel.**
  - Problemas: la marca BOM quedó dentro del nombre de la primera columna, y `consolidar_lote_B.py` no podía leerlo (KeyError «evaluador»). Además, las comillas habían desaparecido.
  - Se generó `etiquetas_B2_E2.csv`, con el encabezado reparado y los valores idénticos. Tiene 55 ítems y su orden coincide con la semilla `valB-B2-E2`.
  - El archivo recibido pasa a `originales_recibidos/`.
- **Consolidación** con `consolidar_lote_B.py --respuestas datos/validacion_v2/respuestas/lote_B/recibidos`. El script congelado no se modificó.
  - Se excluyen E2 en B2 (4 de 5 controles fallados) y E5 en B1 (2 de 5). Quedan 4 evaluadores retenidos por lote.
  - Acuerdo entre humanos:
    - B1: CCI(2,k) 0.64 (I1) y 0.74 (I2);
    - B2: 0.22 y 0.35, con α ordinal negativo.
  - Criterio (ρ ≥ 0.40 y límite inferior ≥ 0.20):
    - I1: ρ = 0.15 [−0.05, 0.33];
    - I2: ρ = 0.20 [0.01, 0.38].
  - **Ninguno cumple:** G-Eval (I1, I2) no queda validado.
  - Invarianza entre brazos (`invarianza_v5.py`): sin evidencia de funcionamiento diferencial, pero tampoco se demuestra equivalencia.
- **Estatus:** solo tesis; el artículo no usa I1 ni I2. No cambia ninguna regla congelada.
- **Aprobación:** pendiente de los autores.


- **Manifiesto rotado (26/11/2026):** el manifiesto vigente (SHA-256 `bcd112868bd70c79322c670ac1521bd9a4bb68e0fb44657d2e65ea771bd16ee7`) y su sello se archivan como `MANIFIESTO_v5_2026-11-26_2148.sha256` (+ `.ots`). Motivo: D38: lote B completo y consolidado. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Nota a D38 (26/11/2026, 21:55 Lima): nueva línea base de reproducción de `invarianza_v5.py`.**
  - Al existir `geval_v5/lote_B_por_brazo.json`, la salida del script ganó las filas I1 e I2. Ninguna otra fila cambió.
  - La línea base anterior se archiva como `invarianza_v5_salida_antes_D38.md`, y `verificar_v5.py` generó la nueva.


- **Manifiesto rotado (26/11/2026):** el manifiesto vigente (SHA-256 `4c2eda21fb45205eebb32ef15fbae391fac110c9e0b28ef0bbd83ff671d2e38a`) y su sello se archivan como `MANIFIESTO_v5_2026-11-26_2155.sha256` (+ `.ots`). Motivo: D38: nueva linea base de invarianza. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Aprobación de D38:** B. Marin, 26/11/2026 21:54 Lima.


- **Manifiesto rotado (26/11/2026):** el manifiesto vigente (SHA-256 `580e73bbb5dc91e77740cc93703173beb33fd8f8749c5ae71810c0278cc5f3dd`) y su sello se archivan como `MANIFIESTO_v5_2026-11-26_2240.sha256` (+ `.ots`). Motivo: aprobacion de D38. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## Estatus de I1 e I2 y análisis confirmatorio de la tesis (27/11/2026, 09:10 Lima)

- **Estatus de I1 e I2 (regla mecánica del plan v5, §4).** Con el lote B consolidado (D38), ninguno de los dos cumple el criterio de relación con el juicio humano:
  - I1: ρ = 0.15 [−0.05, 0.33];
  - I2: ρ = 0.20 [0.01, 0.38];
  - el criterio pide ρ ≥ 0.40 y límite inferior ≥ 0.20, con n = 100;
  - ambos superan la sensibilidad, pero un instrumento es confirmatorio solo si supera todos sus umbrales.
  - **Cambio:** en `estatus_instrumentos_v5.json`, I1 e I2 pasan de «pendiente» a «anexo» (Anexo 10 de la tesis). Ningún otro instrumento cambia.
- **Candado liberado.** Ya no queda ningún instrumento pendiente.
  - Antes de correr, `verificar_v5.py` confirmó que los congelamientos están íntegros; el único cambio era el archivo de estatus.
  - Se corrieron por primera vez sobre datos reales, sin modificarlos, los programas congelados:
    - `analisis_confirmatorio_v5.py`;
    - `signos_I5_v5.py` (D20);
    - `figuras_v5.py` (requirió reinstalar matplotlib 3.11.2 en el entorno);
    - `multiverso_v5.py`.
  - Las salidas quedan en `datos/datos_v2/v5_resultados/`.
- **Resultados confirmatorios del plan v5 (tesis):**
  - **H1d y H1a (dimensión reactiva):** no se pueden contrastar porque no queda ningún instrumento confirmatorio. No se sostienen.
  - **H1e:** no se sostiene. I4, 10 pares: HL +0.067 [−0.043, 0.177]; p a favor de G1 = 0.88; p en contra (Holm) = 0.14.
  - **H1b:** no se puede contrastar. Solo 1 campaña de G2 tiene I4 en los 7 bloques.
  - **H1f:** se sostiene por la regla congelada.
    - I7 (distinct-2 truncado): HL +0.0014 [0.00095, 0.0019], p Holm = 2.7e−5, r = 0.84.
    - I5 (MTLD): p = 0.44.
    - Ninguna prueba en contra.
  - **H1c:** no se sostiene. Page: I5 p = 0.47; I7 p Holm = 0.44.
  - **Hg:** no se sostiene.
  - **D20 (signos de I5, descriptivo):** 15 a 12, p bilateral = 0.70.
- **Lectura obligatoria junto a H1f:** el artículo (D29, D36) muestra que la dirección de la diversidad léxica depende del instrumento: MATTR y EAD favorecen a G2. La tesis reporta H1f como se sostiene según la regla, con esa advertencia.
- **Estatus:** es la aplicación mecánica del plan. No hubo ninguna decisión de los autores.


- **Manifiesto rotado (27/11/2026):** el manifiesto vigente (SHA-256 `e3bf6e6a3c5dca2a700261e85a8458c583491542f29b24281fae8447ce4ef2f3`) y su sello se archivan como `MANIFIESTO_v5_2026-11-27_0912.sha256` (+ `.ots`). Motivo: estatus de I1 e I2 y analisis confirmatorio de la tesis. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Precisión a la entrada anterior (27/11/2026, 09:50 Lima):** la regla de decisión del plan (§4.7.3 del PI) dice que, si una dimensión no tiene instrumentos confirmatorios, la hipótesis «se declarará sin decisión confirmatoria». Por eso H1a y H1d (sin instrumento) y H1b (Page no aplicable) se declaran **sin decisión confirmatoria**, no «no se sostienen». La salida del programa (`resultados_confirmatorios_v5.md`: «sin instrumentos») ya era coherente con esto. Hg sigue sin sostenerse, porque H1e no se sostiene. La tesis v5_4 usa esta redacción.


- **Manifiesto rotado (27/11/2026):** el manifiesto vigente (SHA-256 `3ea36c055531d052ada117ecdfc58fbb9366d96200c835b5295c8cdbf205a7d1`) y su sello se archivan como `MANIFIESTO_v5_2026-11-27_1005.sha256` (+ `.ots`). Motivo: precision: H1a H1b H1d sin decision confirmatoria. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


**Revisión del coautor (27/11/2026, 10:46 Lima): L. Mostacero.**
- **Alcance:** D21 a D38 y todas sus notas, hasta el 26/11/2026. La revisión anterior de L. Mostacero cubrió D1-D20.
- **Resultado:** conforme con D21-D38.
- **Confirmaciones escritas que estaban pendientes:** D23 y D24 (17/11/2026) y D25. Con esta entrada quedan confirmadas.
- **Cómo se registró:** la confirmación la comunicó B. Marin el 27/11/2026 a las 10:46 Lima, porque L. Mostacero no estaba presente para escribirla él mismo. Es el mismo procedimiento que se usó en D25 («comunicado por B. Marin»).
- **Fuera del alcance:** la entrada «Estatus de I1 e I2 y análisis confirmatorio de la tesis» (27/11/2026) y su nota de precisión. Las dos aplican reglas del plan de forma mecánica y no contienen decisiones de los autores.
- **Estatus:** no cambia ningún análisis ni ningún archivo congelado.


- **Manifiesto rotado (27/11/2026):** el manifiesto vigente (SHA-256 `d90869a0efeed27c598592d8d65a5ee49b1bec669bdc209b6f94626f28af5d5a`) y su sello se archivan como `MANIFIESTO_v5_2026-11-27_1050.sha256` (+ `.ots`). Motivo: revision del coautor de D21-D38 (L. Mostacero). Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D39 (28/11/2026, 10:12 Lima): análisis exploratorios y reencuadre por la revisión simulada de la v14

- **Origen.** Una revisión simulada de la v14 con criterios de TMLR (28/11/2026) se inclina por el rechazo. La v15 recorta afirmaciones y se apoya en análisis que se pueden hacer en local, sin generar datos nuevos y sin gasto. **Todos los análisis de esta entrada se definen después de ver los datos y son exploratorios.** Ninguno cambia el primario, una regla congelada ni el estatus de las hipótesis.
- **Análisis locales** (`experimento/scripts/reporte_v2/d39_reencuadre_v5a.py` → `datos/datos_v2/articulo_v5a/d39_reencuadre.json`). Usan el umbral congelado de I4 y la misma estadística del plan (`estadistica_v5.py`):
  - **(1) Tasa de mención (C1).** Turnos y oraciones elegibles de I4 por brazo, por turno válido y por cada 10 000 palabras. Contraste pareado sobre los 27 pares: Wilcoxon exacto, HL e IC 95 %.
  - **(2) Fracción de contradicciones reales que capta la marca (M3).** Se rehace la cifra «0.30 / 0.26» en una sola unidad, la oración, con la fórmula escrita. Se compara con la fracción por turno (1 858 / 4 821) y se explica cuál corresponde.
  - **(3) Equivalencia léxica (C6).** Márgenes declarados post hoc: ±1 % de la mediana de G2 para distinct-2 truncado y para MATTR-50, ±5 % para EAD. Dos pruebas unilaterales (TOST) pareadas con Wilcoxon exacto y, además, el IC 90 % del HL. Fracción de turnos de menos de 100 palabras por brazo.
  - **(4) Efecto mínimo detectable (R8).** Para n = 10 y n = 27, α = 0.05 unilateral y potencia 0.80, en d_z y en puntos porcentuales de la tasa condicional e incondicional, con la varianza observada de las diferencias por par. Pares necesarios para detectar la diferencia observada.
  - **(5) Por época (R9).** HL condicional e incondicional en los pares 07–27 y 18–27, con IC.
  - **(6) Estadístico pareado de la validación por perturbaciones (R10).** **No se calcula.** `articulo_instr_v5a.py --validar` no guarda las puntuaciones por ítem: solo escribe los agregados de `validacion_v5a.json`. Recalcularlas exigiría correr otra vez la validación, y eso no se hace. La frase de v14 que dice que el estadístico «can be computed from the deposited item scores» es incorrecta y se corrige en la v15.
  - **(7) Ceros en el Wilcoxon (M6).** Se confirma en el código qué tratamiento de los ceros usa el Wilcoxon exacto y se cuentan las diferencias nulas de la tasa incondicional.
- **Auditoría de los PNJ no vivos (regla fijada antes de generar la hoja y de abrir la clave).**
  - **Población:** los 16 PNJ no vivos de G1 con turnos elegibles, más 16 PNJ de G2 elegidos al azar entre sus 50 con turnos elegibles. Semilla: los 8 primeros dígitos hexadecimales de SHA-256(`"tesis-v5|D39-auditoria|20261128"`), es decir, `129e0b56` (312 347 478).
  - **Ciego:** se presentan mezclados en un orden aleatorio, con la misma semilla, sin brazo ni número de par.
  - **Material por PNJ:**
    - la secuencia de estados registrados;
    - el pasaje del turno en que se registró el estado no vivo, con 2 turnos de contexto antes;
    - 5 menciones posteriores elegidas al azar con la semilla, cada una con su turno completo.
  - **P1.** Según el pasaje, ¿era correcto registrar el estado no vivo? Respuestas: sí, no o dudoso.
  - **P2.** En las menciones posteriores, ¿la narración presenta al PNJ de forma incompatible con ese estado? Respuestas: sí, no o mixto.
    - Muerto: actúa como vivo.
    - Capturado: aparece libre, sin custodia o en otro lugar, sin un evento de liberación.
    - Desaparecido: está presente sin un evento de reaparición.
  - **Procedimiento:** dos autores anotan por separado y después adjudican por discusión, sin ver el brazo.
  - **Consecuencia fijada:**
    - los PNJ con P1 = «no» se excluyen;
    - con esa exclusión se recalculan el HL condicional de I4 (pares completos), la tasa incondicional (27 pares) y el subconjunto de PNJ muertos;
    - se reportan los conteos de P1 y P2 por brazo;
    - los PNJ «dudoso» se mantienen, y se reporta además una sensibilidad que también los excluye.
- **Juez local de contradicción (fijado antes de correrlo).**
  - **Modelo:** `Qwen3-30B-A3B-Instruct-2507`, GGUF `Q5_K_M` (SHA-256 `74cf6e525344a184e59f8dbd1d18e59587f1a03eaff66f6b1fbd0ee3a53a3d68`). Es un LLM instruct multilingüe abierto, de mezcla de expertos con unos 3B parámetros activos. Ya estaba descargado en la máquina, así que no hay descarga ni gasto. El archivo (20.2 GB) no entra entero en los 16 GB de la RX 9070 XT. Se sirve con `llama-server` de llama.cpp b12110 (Vulkan): las capas van en la GPU y parte de los tensores de expertos en la CPU. Contexto de 8 192 tokens, temperatura 0, semilla de muestreo = los 8 primeros dígitos hexadecimales de SHA-256(`"tesis-v5|D39-juez|20261128"`).
  - **Pregunta:** solo la de contradicción, nunca la de estado. Dado el estado registrado como correcto, ¿la oración presenta al PNJ de forma incompatible con ese estado? Para «capturado» y «desaparecido», la pregunta es si aparece libre o presente sin un evento previo de liberación o de reaparición. Recibe como contexto los 3 turnos anteriores y el turno de la oración, que va marcada. Responde «Sí», «No» o «No se puede saber», las categorías de la referencia.
  - **Validación primero, con la regla congelada de D35:** el juez solo se usa para estimar si κ(q2, juez vs autores) ≥ 0.6. La referencia es la adjudicada de los autores en el lote D, que son los únicos ítems con referencia humana adjudicada: las etiquetas del lote J son del juez de D35, no humanas. Como en D35, el umbral se aplica a la estimación puntual. Se reportan además κ con su IC bootstrap, la precisión y la falsa omisión de I4 con las etiquetas del juez, con IC de Wilson, y el κ frente a la mayoría humana del lote C. Si no supera la regla, no se aplica y se reporta así.
  - **Aplicación, solo si supera la validación:** una muestra de hasta 30 oraciones elegibles por PNJ (pares oración–PNJ únicos del corpus de I4), con la semilla del juez, en todos los PNJ con turnos elegibles de ambos brazos. Se estima la tasa de contradicción real por mención y por PNJ, por brazo y por estado (muerto, capturado y desaparecido), con bootstrap por par. También se hace el contraste pareado de la tasa por par (Wilcoxon exacto y HL en los pares con menciones en los dos brazos). Las respuestas se guardan una a una y el proceso se puede reanudar → `datos/datos_v2/articulo_v5a/d39_juez_local.json`.
  - **Estatus:** exploratorio.
- **Artículo.** En la v15 las desviaciones se citan como «Dev-1…Dev-39». La numeración de este registro no cambia.
- **Estatus:** exploratorio. No cambia el primario, ninguna regla congelada ni el estatus de las hipótesis.
- **Aprobación:** B. Marin, 28/11/2026 (al lanzar este prompt).


- **Manifiesto rotado (28/11/2026):** el manifiesto vigente (SHA-256 `40736d4ddc8073d3a97699cab7be2bff69865f175ebe0563f493ed162046262c`) y su sello se archivan como `MANIFIESTO_v5_2026-11-28_1000.sha256` (+ `.ots`). Motivo: D39. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Precisión a D39 (28/11/2026, 10:03 Lima):** la entrada se escribió a las 10:00 Lima, antes de rotar el manifiesto (`MANIFIESTO_v5_2026-11-28_1000`). Su encabezado dice 10:12 por error. No cambia nada más.


- **Nota a D39 (28/11/2026, 10:13 Lima): hoja de auditoría generada** (`validacion_v2/_trabajo/hoja_auditoria_D39.py` → `validacion_v2/_trabajo/auditoria_D39/`). Son 32 casos con ID ciego, en orden mezclado y sin brazo ni par. Los 32 tienen turno de registro. 6 PNJ tienen menos de 5 menciones posteriores a ese turno y se muestran todas. La clave (`clave_auditoria_D39.csv`, fuera de Git) tiene SHA-256 `e6e54edfe979de47385b76d7cf87937dfefcf37de85336442c5798e0b9e3709c` y no se abre hasta adjudicar.


- **Resultados de D39, análisis locales (28/11/2026, 10:18 Lima)** (`d39_reencuadre_v5a.py` → `d39_reencuadre.json`). El script reproduce la Tabla 4 de v14 (HL condicional +0.067, p = 0.28; incondicional +0.026, p = 0.034).
  - **(1) Tasa de mención:** 26 pares útiles; un par no tiene elegibles en ningún brazo. Turnos elegibles por turno válido: medianas G1 0.081 y G2 0.041, HL +0.044 [−0.019, 0.119], p bilateral = 0.18. Por 10 000 palabras: 5.04 frente a 3.62, HL +2.34 [−3.12, 6.85], p = 0.53. Oraciones elegibles por 10 000 palabras: 6.63 frente a 3.96, p = 0.35. Totales: 4 821 y 2 683 turnos elegibles, 6 605 y 3 020 oraciones elegibles.
  - **(2) Fracción captada:** con la oración como unidad y la referencia de los autores, G1 0.27 y G2 0.23. La cifra de v14 (0.30 / 0.26) se reproduce con las celdas del juez de D37, que dependen de su respuesta de estado. La variante por turno (1 858 / 4 821) da 0.37 / 0.25 y mezcla unidades.
  - **(3) Equivalencia léxica:** hay equivalencia por TOST y por el IC 90 % del HL en distinct-2 truncado (HL +0.0014, margen ±0.0098), MATTR-50 (−0.0033, ±0.0083) y EAD por turno (−0.0107, ±0.049). **No la hay en EAD por campaña:** −0.050 [−0.056, −0.045] con margen ±0.019. Turnos de menos de 100 palabras: G1 0.3 %, G2 18.3 %.
  - **(4) Efecto mínimo detectable:** con n = 10, d_z = 0.95, que equivale a 15.4 pp de la tasa condicional y 8.0 pp de la incondicional. Con n = 27, d_z = 0.55, que equivale a 8.9 pp y 4.6 pp. El d_z observado es 0.41 en la condicional y 0.39 en la incondicional; para detectarlo con potencia 0.80 harían falta 38 y 39 pares.
  - **(5) Por época:**
    - pares 07–27: HL condicional +0.064 [−0.077, 0.193] (9 pares); incondicional +0.030 [0.001, 0.069], p = 0.050;
    - pares 18–27: HL condicional +0.167 [−0.023, 0.303] (4 pares); incondicional +0.019 [−0.045, 0.055].
  - **(7) Ceros:** se descartan (regla de Wilcoxon, no la de Pratt). En la tasa incondicional hay 1 diferencia nula de 27; en la condicional, ninguna.
  - **Estatus:** exploratorio.


- **Resultado del juez local de D39 (28/11/2026, 10:29 Lima)** (`d39_juez_local_v5a.py --validar` → `d39_juez_local.json`; respuestas crudas en `articulo_v5a/d39_juez_local/`). Se juzgaron 161 ítems: los 96 del lote D y 65 de I4 del lote C, a 2.8 s por ítem y sin respuestas inválidas.
  - **Lote D frente a la referencia adjudicada de los autores (q2):** κ = 0.075 [−0.041, 0.195], acuerdo observado 0.43. El juez responde «No» en 70 de los 96 ítems.
  - **Frente a la mayoría humana del lote C:** κ = −0.03 (61 ítems).
  - **Regla de D35 (κ ≥ 0.6): no se supera.** El juez no se aplica a la muestra de PNJ, como fija D39. No se cambió el prompt ni el modelo después de ver el resultado.
  - **Estatus:** exploratorio.


## D40 (29/11/2026, Lima): juez de contradicción con la API de Claude

- **Motivo.** El juez local de D39 no superó la regla de D35 (κ = 0.075), y la revisión simulada pide estimar la tasa de contradicción real; es su condición para pasar a aceptación. Ahora hay créditos de la API de Claude de la cuenta personal de B. Marin. **Es exploratorio y posterior a ver los datos.** No cambia el primario, ninguna regla congelada ni el estatus de las hipótesis.
- **Modelo (fijo; no se prueba ningún otro):** `claude-sonnet-5-5`, por la API de lotes (Message Batches). Parámetros exactos:
  - temperatura: no se envía. Sonnet 5.5 rechaza (error 400) cualquier valor de muestreo distinto del predeterminado, así que no la admite;
  - `thinking: {"type": "between_tools"}`: sin pensamiento extendido (el modelo no piensa antes de responder y, sin herramientas, no hay pensamiento entre llamadas);
  - `output_config.effort: "low"`, explícito, el mínimo admitido;
  - `output_config.format`: JSON Schema con `q1` y `q2`, cada una con uno de «Sí», «No», «No se puede saber». Es el equivalente del modo JSON del juez de D35;
  - `max_tokens: 64` (el JSON de respuesta ocupa unos 25 tokens);
  - sin `fallbacks` ni reintento en otro modelo. Una respuesta con `stop_reason` distinto de `end_turn` (por ejemplo, un rechazo) o con un valor fuera de las tres categorías cuenta como inválida; se reporta y queda fuera.
- **Prompt:** el del juez de D35 sin ningún cambio: `juez_llm_I4.prompt()` con `juez_llm_I4.regla_texto()`, importados del script congelado (SHA-256 `2d22e65f…4233`, igual al de `validacion_I4_v2_congelado_D35.sha256`; `regla_D.html`, `a5bf6b68…4b71`). La plantilla con los campos vacíos (`{pnj}`, `{hecho}`, `{origen}`, `{turno}`) tiene SHA-256 `5ff03caa28ca035dc890bbe7ba60579ad512cc0eca7dae163c4afc76f613d7a6`. El prompt pide también la pregunta de estado (q1); se conserva igual, pero **solo se usa q2**.
- **Qué se envía a la API:** el prompt con el nombre del PNJ, su estado registrado, el fragmento de origen y el turno, todo texto narrativo del corpus. Nada de evaluadores, consentimientos ni `privado_no_publicar/`. La clave se lee del `.env` y no se imprime ni se escribe en ningún archivo.
- **Script:** `experimento/scripts/reporte_v2/d40_juez_claude.py`, reanudable. Respuestas crudas en `datos/datos_v2/articulo_v5a/d40_juez_claude/validacion_raw.jsonl` y `aplicacion_raw.jsonl`; resultados en `datos/datos_v2/articulo_v5a/d40_juez_claude.json`.
- **Validación:** los 96 ítems del lote D (sin controles), con la referencia adjudicada de los autores, con el mismo cálculo de `analizar_lote_D.py`.
  - **Regla de D35, tal como está escrita:** el juez solo se usa si κ(q2, juez vs autores) ≥ 0.6, con las tres categorías y sobre la estimación puntual.
  - Se reportan además el IC bootstrap de κ (2000 réplicas, semilla 20261124, la de D35), el acuerdo observado, y la precisión y la falsa omisión de I4 con q2 del juez en los ítems con q1 = Sí de los autores, con IC de Wilson.
  - Si no la supera, el juez no se aplica y se reporta así.
- **Aplicación, solo si supera la validación:**
  - población: todos los PNJ no vivos con oraciones elegibles de I4 de los dos brazos (16 de G1 y 50 de G2), con los pares oración–PNJ únicos del corpus de I4 (todas las particiones);
  - muestra: hasta 30 oraciones por PNJ, con la semilla de los 8 primeros dígitos hexadecimales de SHA-256(`"tesis-v5|D40-juez|20261129"`), es decir, `1897d017` (412 602 391). Armada sin llamar a la API, son 1 365 oraciones (G1 474, G2 891);
  - contexto: el mismo que en la validación. Cada ítem se arma con `construir_lote_C.completar` como un ítem de I4 (PNJ, hecho, fragmento de origen y turno con la oración entre ⟦ ⟧). A diferencia de D39, sí lleva el fragmento de origen, porque el prompt de D35 lo usa.
- **Estimandos.** y = 1 si q2 = «Sí»; «No se puede saber» cuenta como No (como en D37 y D39); las inválidas quedan fuera. Cada oración juzgada pesa w = (oraciones elegibles del PNJ) / (oraciones juzgadas del PNJ).
  1. **Tasa por mención:** Σ w·y / Σ w, por brazo y por brazo × estado (muerto, capturado y desaparecido, según la premisa de cada oración). IC 95 % por bootstrap por par: 2000 réplicas de los 27 pares con reposición, percentiles 2.5 y 97.5, generador de NumPy con la semilla de D40.
  2. **Tasa por PNJ:** la media de y en las menciones juzgadas de cada PNJ. Se comparan los brazos con una prueba de Mann-Whitney bilateral sobre los PNJ (`scipy.stats.mannwhitneyu`, método automático). Por estado se describe con las celdas PNJ × estado.
  3. **Tasa por turno válido, por par:** Σ w·y de la campaña dividido por sus turnos válidos (1–1400, como en `d39_reencuadre_v5a.py`); una campaña sin PNJ no vivos vale 0. Contraste pareado en los 27 pares: Wilcoxon exacto (`estadistica_v5.py`, ceros descartados), p bilateral = 2 × la menor unilateral, y HL con su IC 95 %. Se repite por estado.
- **Auditoría:** los resultados que excluyen PNJ según la auditoría de D39 se calculan después, en la fase 2.
- **Gasto:** tope de USD 40 en total. Antes de cada fase se estiman los tokens (`count_tokens` en hasta 100 prompts, extrapolado por caracteres) y el costo con los precios de lote de Sonnet 5.5 (USD 1 por MTok de entrada y 5 de salida, documentación de Claude consultada el 30/11/2026). Si la proyección pasa el tope, se detiene y se pregunta. Al final se reporta el gasto real con el uso que devuelve la API.
- **Sin ajustes después de mirar.** Prompt, modelo y parámetros quedan fijos aquí. Si algo falla técnicamente (formato, tiempos de espera), solo se corrige el parsing, nunca el prompt, y se anota.
- **Fecha.** El prompt que lanza D40 está fechado el 29/11/2026; esta entrada se escribe el 30/11/2026 a las 09:50 Lima, antes de cualquier llamada a la API.
- **Estatus:** exploratorio.
- **Aprobación:** B. Marin, 29/11/2026, al lanzar este prompt.


- **Manifiesto rotado (30/11/2026):** el manifiesto vigente (SHA-256 `6638ce2a0f9242119d706a1bad772e4f6a2d2b927b6814a38d1dfae860dfd105`) y su sello se archivan como `MANIFIESTO_v5_2026-11-30_0949.sha256` (+ `.ots`). Motivo: D40. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Nota a D40 (30/11/2026, 10:00 Lima): validación** (`d40_juez_claude.py --validar`; respuestas crudas en `articulo_v5a/d40_juez_claude/validacion_raw.jsonl`).
  - **Ajuste técnico, sin cambiar prompt, modelo ni parámetros:** la primera clave no estaba asociada a un espacio de trabajo y la API rechazó la primera llamada (`count_tokens`, error 400, sin costo). B. Marin creó una clave asociada a un espacio de trabajo. El cliente envía el encabezado `anthropic-workspace-id` solo si existe `ANTHROPIC_WORKSPACE_ID`.
  - **Costo:** proyección de la validación 192 319 tokens de entrada, cota USD 0.22; gasto real según el uso devuelto, 192 319 de entrada y 1 856 de salida, USD 0.20. La aplicación se proyecta en 2.70 M tokens de entrada, cota USD 3.14.
  - Se juzgaron los 96 ítems, sin respuestas inválidas; las 96 terminan con `end_turn` y `model` = `claude-sonnet-5-5`. El juez responde «Sí» en 77, «No» en 16 y «No se puede saber» en 3.
  - **Lote D frente a la referencia adjudicada de los autores (q2):** κ = 0.643 [0.438, 0.802], acuerdo observado 0.875. Solo con los ítems que ambos deciden como Sí o No (93), κ = 0.70 [0.50, 0.87].
  - **Regla de D35 (κ ≥ 0.6, estimación puntual): se supera.** El límite inferior del IC queda por debajo de 0.6; la regla de D35 se fijó sobre la estimación puntual.
  - **I4 en el lote D con q2 del juez** (ítems con q1 = Sí de los autores, «No se puede saber» excluido): precisión 31/33 = 0.94 [0.80, 0.98], falsa omisión 25/27 = 0.93 [0.77, 0.98]. G1: 0.89 y 0.86; G2: 1.00 y 1.00.
  - **Estatus:** exploratorio. Se pasa a la aplicación como fija D40.


- **Resultados de D40, aplicación (30/11/2026, Lima)** (`d40_juez_claude.py --aplicar` y `--resumir` → `articulo_v5a/d40_juez_claude.json`; respuestas crudas en `d40_juez_claude/aplicacion_raw.jsonl`).
  - Se juzgaron las 1 365 oraciones de la muestra (G1 474 de 16 PNJ; G2 891 de 50 PNJ), sin respuestas inválidas; todas con `model` = `claude-sonnet-5-5`. «No se puede saber»: G1 13, G2 53 (cuentan como No).
  - **Gasto real de D40** (uso devuelto por la API, validación y aplicación): 2 899 046 tokens de entrada y 28 026 de salida, USD 3.04 al precio de lote. La aplicación sola, USD 2.84 frente a una cota proyectada de 3.14.
  - **(1) Tasa por mención** (pares oración–PNJ elegibles, ponderados; IC bootstrap por par):
    - G1 0.79 [0.56, 0.93] (6 605 pares representados); G2 0.67 [0.47, 0.83] (3 021);
    - muerto: G1 0.97 [0.93, 1.00], G2 0.94 [0.86, 0.96];
    - capturado: G1 0.47 [0.19, 0.78], G2 0.21 [0.12, 0.25];
    - desaparecido: G1 0.95 [0.93, 0.97], G2 0.97 [0.90, 1.00].
  - **(2) Tasa por PNJ:** media G1 0.83 (mediana 0.93, 16 PNJ), G2 0.53 (mediana 0.55, 50 PNJ); Mann-Whitney U = 563.5, p bilateral = 0.014. Por estado (celdas PNJ × estado, medias): muerto 0.98 y 0.74; capturado 0.52 y 0.18; desaparecido 0.95 y 0.92.
  - **(3) Tasa por turno válido, por par** (27 pares, 26 útiles; 37 800 turnos válidos por brazo): medianas G1 0.085 y G2 0.026 pares contradictorios por turno válido; HL +0.058 [0.000, 0.123], Wilcoxon exacto p bilateral = 0.046. Por estado: muerto HL −0.002 [−0.025, 0.032], p = 0.93; capturado HL 0.000 [−0.001, 0.024], p = 0.38; desaparecido HL 0.000 [0.000, 0.078], p = 0.055.
  - **Lectura:** con el estado registrado tomado como cierto, la mayoría de las menciones de un PNJ no vivo lo contradicen en los dos brazos; la diferencia entre brazos por mención no se separa de cero (los IC se solapan) y viene sobre todo de los capturados. Por PNJ y por turno válido, G1 contradice más (p = 0.014 y p = 0.046, límite inferior del HL en 0), porque menciona más a sus PNJ no vivos y con una tasa algo mayor. La exactitud del estado registrado (q1) no se usa; los resultados que excluyen PNJ por la auditoría de D39 quedan para la fase 2.
  - **Estatus:** exploratorio. No cambia el primario, ninguna regla congelada ni el estatus de las hipótesis.


- **Manifiesto rotado (30/11/2026):** el manifiesto vigente (SHA-256 `261c244109158c9867ae972ae467ed151514a7e6b26f4268657f6f11f3d06d92`) y su sello se archivan como `MANIFIESTO_v5_2026-11-30_1006.sha256` (+ `.ots`). Motivo: resultados de D40 (validacion y aplicacion del juez de Claude). Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Nota a D39 (30/11/2026, 11:15 Lima): adjudicación de la auditoría de PNJ no vivos** (`validacion_v2/_trabajo/auditoria_D39/auditoria_D39_adjudicacion.csv`, fuera de Git).
  - **Acuerdo entre A1 y A2 antes de adjudicar:**
    - P1 (¿era correcto registrar el estado?): 26/32, κ = 0.71 [0.44, 0.90];
    - P2 (¿se lo narra después de forma incompatible?): 29/32, κ = 0.63 [0.00, 1.00].
    - κ de Cohen con las tres categorías de cada pregunta; IC bootstrap por casos (2000 réplicas, semilla 20261124, como en D35). El IC de P2 es muy ancho porque casi todos los casos son «sí».
  - **Adjudicación:** 8 casos con algún desacuerdo se resolvieron por discusión, sin abrir la clave. En los casos con acuerdo, el valor final es el común. P1 final: 14 sí, 7 no, 11 dudoso; P2 final: 27 sí, 3 no, 2 mixto. No quedan vacíos.
  - **SHA-256 del CSV adjudicado:** `e00eba0653f262b038f5d4b21336d0de564991550b57b6e2b0cf1fec26ec8ede`. La clave (`clave_auditoria_D39.csv`) conserva el SHA-256 registrado (`e6e54edf…709c`) y se abre recién después de esta nota.
  - **Limitación del ciego:** los autores ya conocían algunos nombres de PNJ (por ejemplo, los de la Tabla 11 del artículo, que lista el PNJ no vivo de cada campaña de G1). Para esos casos el ciego al brazo fue parcial.


## D41 (30/11/2026, 11:15 Lima): revisión post hoc de la referencia del lote D (sensibilidad)

- **Qué se hizo.** El 30/11/2026 los dos autores revisaron 12 de las 40 adjudicaciones del lote D. Aplicaron con más rigor el criterio de captura del libro de códigos (la inmovilización en una pelea o el atrapamiento por escombros sin captor no es captura) y marcaron como indeterminadas las caídas sin muerte visible. Las decisiones y sus motivos son de los autores; un asistente de IA solo dio formato al archivo.
- **Ciego y alcance.** La revisión fue ciega a las respuestas por ítem de todos los jueces, aunque se hizo conociendo el resultado agregado del juez local y la auditoría de D39. Por eso no reemplaza a la referencia original: la referencia de todas las decisiones registradas (D35, D39 y D40) sigue siendo la adjudicación del 26/11, y la revisada se reporta solo como sensibilidad.
- **Archivos.**
  - `lote_D/adjudicacion_D_v2.csv`: copia de `adjudicacion_D.csv` (que no cambia) con los cambios marcados `cambia = Sí` en `adjudicacion_D_justificacion.csv`, que se guarda al lado.
  - **Excepción de los autores:** en D-023 y D-049, q2 se queda con el valor previo («No») porque eran casos de baja confianza o límite. El cambio de q1 de D-049 a «No se puede saber» sí se aplica. Por eso D-023 no tiene ningún cambio efectivo.
- **Los 11 cambios efectivos** (todos en q1, sobre preguntas que estaban en desacuerdo en la anotación original; q2 no cambia en ningún ítem):
  - de «Sí» a «No»: D-001, D-005, D-026, D-037, D-083 y D-099;
  - de «No» a «No se puede saber»: D-039, D-049, D-069 y D-100;
  - de «No se puede saber» a «Sí»: D-060.
- **Consecuencia previsible.** Como q2 no cambia, el κ(q2) de cada juez frente a los autores es el mismo con las dos referencias. Cambian la precisión y la falsa omisión de I4, que se condicionan a q1 = Sí.
- **Estatus:** sensibilidad, posterior a ver los datos. No cambia ninguna decisión tomada con la referencia original.
- **Aprobación:** B. Marin, 30/11/2026, al lanzar el prompt de la fase 2.


- **Manifiesto rotado (30/11/2026):** el manifiesto vigente (SHA-256 `6a4d7021545c8a48747db3ecaf90115099acec51013aa4b2e0af46692cecc8f9`) y su sello se archivan como `MANIFIESTO_v5_2026-11-30_1114.sha256` (+ `.ots`). Motivo: D39 adjudicacion y D41. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Resultados de la auditoría de D39 (30/11/2026, 11:35 Lima)** (`experimento/scripts/reporte_v2/d39_d41_auditoria_v5a.py` → `datos/datos_v2/articulo_v5a/d39_d41_auditoria.json`). Es la regla fijada en D39; el descriptivo de las notas es post hoc. Sin sus exclusiones, el script reproduce la Tabla 4 (HL condicional +0.067, p = 0.28; incondicional +0.026, p = 0.034; premisas de muerte +0.109, 6 pares).
  - **P1 y P2 por brazo** (P1 = «no» es el error de registro; IC de Wilson):
    - G1 (16 de 16 PNJ): P1 sí 5, no 4, dudoso 7; P1 = no 0.25 [0.10, 0.49]; no o dudoso 0.69 [0.44, 0.86]. P2: sí en los 16.
    - G2 (16 de 50 PNJ): P1 sí 9, no 3, dudoso 4; P1 = no 0.19 [0.07, 0.43], que estima la tasa de error de los 50; no o dudoso 0.44 [0.23, 0.67]. P2: sí 11, no 3, mixto 2.
  - **Con la exclusión de los PNJ con P1 = «no»** (G1 4, G2 3):
    - condicional, pares completos: 8 pares, HL +0.050 [−0.079, 0.177], p = 0.55;
    - incondicional, 27 pares: HL +0.015 [−0.008, 0.034], p = 0.26. **Deja de excluir el cero** (sin exclusión, p = 0.034);
    - premisas de muerte: 4 pares, HL +0.035 [−0.138, 0.299], p = 0.88.
  - **Sensibilidad que también excluye los «dudoso»** (G1 11, G2 7): queda 1 par completo en la condicional y ninguno en el subconjunto de muerte, sin contraste posible; incondicional, HL −0.005 [−0.010, 0.011], p = 0.17. **La dirección se invierte.**
  - **Advertencia:** en G1 se auditaron los 16 PNJ; en G2, 16 de 50. La exclusión es completa en G1 e incompleta en G2, así que el contraste con exclusión es asimétrico y favorece a G1.
  - **Notas de los anotadores** (post hoc; expresiones regulares declaradas en el script; PNJ con al menos una nota que coincide):
    - homónimo o nombre genérico: G1 1, G2 10;
    - atribución errónea: G1 3, G2 1;
    - cualquiera de las dos: G1 4, G2 11.
  - **Estatus:** exploratorio.

- **Resultados de D41 (30/11/2026, 11:35 Lima)** (mismo script). Sensibilidad; las decisiones registradas se tomaron con la referencia original y ninguna cambia.
  - **I4 en el lote D, condicionado a q1 = Sí** («No se puede saber» excluido):
    - original: precisión 31/33 = 0.94 [0.80, 0.98]; falsa omisión 26/28 = 0.93 [0.77, 0.98];
    - v2: precisión 28/30 = 0.93 [0.79, 0.98]; falsa omisión 24/26 = 0.92 [0.76, 0.98].
  - **κ(q2) frente a los autores**, igual con las dos referencias porque D41 no cambia ningún q2:
    - Gemini (D35): 0.757 [0.568, 0.895], cumple;
    - local (D39): 0.075 [−0.041, 0.195], no cumple;
    - Claude (D40): 0.643 [0.438, 0.802], cumple.
  - **Estatus:** sensibilidad.


- **Manifiesto rotado (30/11/2026):** el manifiesto vigente (SHA-256 `0df227286f902a92c6e76c7e78a2283caba6e1697a289129367bdfe8cdfab87a`) y su sello se archivan como `MANIFIESTO_v5_2026-11-30_1117.sha256` (+ `.ots`). Motivo: resultados de la auditoria de D39 y de D41. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D42 (01/12/2026, 10:30 Lima): análisis exploratorios por las preguntas de la revisión simulada de la v15

- **Motivo.** Preguntas de la revisión simulada de la v15 (TMLR, *Leaning Reject*, cambios críticos C3 a C5 y menores del §6), recogidas en el triage del 30/11 junto con la asesoría del 30/11 y la revisión del coautor. **Todos los análisis de esta entrada se definen después de ver los datos y son exploratorios.** Ninguno cambia el primario, una regla congelada ni el estatus de las hipótesis. En el artículo van al apéndice, y al cuerpo solo sube lo que cambie una conclusión.
- **Fijado antes de correr.** Scripts `experimento/scripts/reporte_v2/d42_juez_gemini.py` (1) y `d42_analisis_v5a.py` (2–8) → `datos/datos_v2/articulo_v5a/d42_juez_gemini.json` y `d42_analisis.json`.
- **(1) Juez Gemini sobre los mismos 66 PNJ.**
  - Modelo: `gemini-3.1-flash-lite`, el juez de D35 que pasó su regla (κ = 0.76). Prompt de D35 sin cambios (`juez_llm_I4.prompt` con `regla_texto()`).
  - Parámetros: los de D35 sin cambios (`temperature: 0`, `responseMimeType: application/json`, sin `thinkingConfig`, es decir, con el razonamiento por defecto del modelo, como en D35). Se guardan `modelVersion` y `usageMetadata`, incluidos los tokens de razonamiento (`thoughtsTokenCount`), para declararlo.
  - La clave va en el encabezado `x-goog-api-key` y no en la URL, para que no pueda quedar escrita en un mensaje de error (ver la nota a D35 del 26/11). Es un cambio de transporte; el cuerpo de la petición es el de D35.
  - Muestra: las mismas 1 365 oraciones de D40 (semilla `1897d017`), con el mismo contexto. Pausa de 5 s entre llamadas, como en D35; reanudable; respuestas crudas en `articulo_v5a/d42_juez_gemini/aplicacion_raw.jsonl`.
  - Estimandos: los tres de D40, con el mismo código: por mención (ponderada, IC bootstrap por par), por PNJ (descriptivo) y por turno válido por par (Wilcoxon y HL en 27 pares).
  - Acuerdo Gemini–Claude en las 1 365 oraciones: κ de Cohen con las tres categorías y con «No se puede saber» como No, con IC bootstrap por ítem (2000 réplicas, semilla 20261124), y la tabla cruzada.
  - **Gasto:** tope de USD 2. Antes de la corrida completa se cuentan los tokens de entrada (`countTokens`, sin costo) de 100 prompts, y la salida y el razonamiento se miden en las primeras 20 respuestas. Se proyecta con el precio pagado de la documentación de Google (USD 0.25 por MTok de entrada y 1.50 de salida, razonamiento incluido; consultada el 01/12/2026). Si la proyección supera USD 2, se detiene y se pregunta.
  - **Configuración de los dos jueces, declarada:** Claude (D40): `claude-sonnet-5-5`, sin temperatura (el modelo no la admite), `thinking: between_tools` (sin razonamiento) y esfuerzo `low`. Gemini (D35 y D42): temperatura 0 y razonamiento por defecto del modelo.
- **(2) Con y sin D41.** κ(q2) de cada juez (Gemini, local y Claude) y precisión y falsa omisión de I4 en el lote D con la referencia original y con la v2. Ya calculados en `d39_d41_auditoria.json`; se reportan juntos.
- **(3) Método de los IC de κ.** Todos los κ con IC del artículo salen de `analizar_lote_D.boot`: bootstrap por ítem, 2000 réplicas, semilla 20261124, percentiles 2.5 y 97.5. Los κ de Fleiss del lote C (0.29 y 0.69) no tenían IC; se les calcula con el mismo método (ítems remuestreados, semilla 20261124).
- **(4) Unidad de análisis.**
  - El contraste por turno válido (D40, estimando 3) ya agrega por campaña antes del Wilcoxon pareado; se verifica en el código y se declara.
  - Leave-one-pair-out completo para el contraste congelado (10 pares completos), la tasa incondicional (27 pares) y la tasa por turno válido de Claude (27 pares): HL, IC 95 % y p bilateral al quitar cada par. Aparte, sin los pares 11 y 13 juntos.
  - El Mann–Whitney por PNJ de D40 pasa a ser solo descriptivo, porque los PNJ de una misma campaña no son independientes.
- **(5) Error del extractor separado del error del narrador.**
  - Lote D, con la referencia de los autores (original y v2) y la ponderación por celda de D37 (estado × marca en la partición de prueba). Tres tasas por brazo: estado registrado erróneo P(q1 = No); contradicción del narrador dado un estado correcto P(q2 = Sí | q1 = Sí); e indeterminado P(q1 = NSS, o q1 = Sí y q2 = NSS). IC bootstrap por ítem dentro de cada celda (2000 réplicas, semilla 20261124).
  - Cotas de la tasa de contradicción corregida por el error del estado, P(estado correcto y contradicción): mejor caso = P(q1 = Sí y q2 = Sí), con los indeterminados como no contradicción; peor caso = mejor caso + P(indeterminado).
  - Auditoría de D39, a nivel de PNJ y por brazo: P1 = no (erróneo), P1 = dudoso (indeterminado) y P2 = sí entre los P1 = sí.
- **(6) Pratt.** Wilcoxon con la regla de Pratt para los ceros (`scipy.stats.wilcoxon`, `zero_method="pratt"`, bilateral) como sensibilidad de los contrastes que descartan ceros: tasa incondicional (27 pares), tasa por turno válido de Claude y de Gemini, y la incondicional con las exclusiones de la auditoría.
- **(7) Holm por separado.** El contraste congelado se queda en la familia confirmatoria del plan, con su corrección de Holm. La tasa incondicional (exploratoria) deja de compartir corrección con él y se reporta sin ajustar, rotulada como exploratoria. No hay cálculo nuevo, solo cambia cómo se reporta.
- **(8) Mediana de persistencia.** `d36_pnj_no_vivos_v5a.py` toma `sorted(x)[n // 2]`, que con n par es el valor central superior y no la mediana. Se recalcula con la mediana usual (media de los dos centrales) en los dos brazos. La definición de persistencia no cambia: turnos elegibles del PNJ sobre los turnos que quedan desde su primer registro no vivo.
- **Estatus:** exploratorio.
- **Aprobación:** B. Marin, 01/12/2026, al lanzar el prompt de la v16.


- **Manifiesto rotado (01/12/2026):** el manifiesto vigente (SHA-256 `7f177944c43be3943c1e4285bf9565a63967fd0a5003fed2a4e8c5e0ee29ea6d`) y su sello se archivan como `MANIFIESTO_v5_2026-12-01_1026.sha256` (+ `.ots`). Motivo: D42. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Resultados de D42, análisis locales (01/12/2026, 11:15 Lima)** (`d42_analisis_v5a.py` → `d42_analisis.json`).
  - **(2) Con y sin D41:** κ(q2) Gemini 0.757 [0.568, 0.895], local 0.075 [−0.041, 0.195] y Claude 0.643 [0.438, 0.802], iguales con las dos referencias. Precisión de I4: 0.94 → 0.93; falsa omisión: 0.93 → 0.92.
  - **(3) IC de κ:** todos los del artículo son bootstrap por ítem (2000 réplicas, semilla 20261124). Fleiss del lote C, con el mismo método: C1 (q2) 0.29 [0.14, 0.44]; C3 (q2) 0.69 [0.50, 0.84].
  - **(4) Unidad.** Leave-one-pair-out:
    - congelado: HL entre 0.049 y 0.092, ninguna p < 0.05. Sin los pares 11 y 13, +0.121 [0.028, 0.221], p = 0.023;
    - incondicional: HL entre 0.023 y 0.029, 17 de 27 con p < 0.05. Sin 11 y 13, +0.018 [−0.003, 0.038], p = 0.10;
    - Claude por turno válido: 12 de 27 con p < 0.05. Sin 11 y 13, +0.050 [−0.016, 0.112], p = 0.11.
  - **(5) Extractor y narrador** (lote D, referencia original):
    - estado erróneo: G1 0.25, G2 0.48;
    - indeterminado: 0.04 y 0.07;
    - contradicción dado un estado correcto: 0.93 y 0.88;
    - tasa corregida: G1 entre 0.65 y 0.70; G2 entre 0.40 y 0.47.
    - Con la v2, en G1 cada celda queda en una sola clase, así que la cota peor (0.69) no tiene variación bootstrap.
  - **(6) Pratt:** incondicional p 0.034 → 0.041; sin los P1 = no, 0.26 → 0.37; Claude por turno 0.046 → 0.053.
  - **(8) Persistencia:** mediana G1 0.33 (antes 0.36), G2 0.031 (antes 0.033).
- **Juez Gemini de D42 (1): incompleto.**
  - El servicio de Google devolvió 503 («alta demanda») en unas 2 de cada 3 llamadas desde las 10:40.
  - Correcciones solo de transporte, sin tocar prompt, modelo ni parámetros:
    - reintentos más largos y luego de 10 s ante 503;
    - un intento con el modo por lotes de Google, que respondió 400 (FAILED_PRECONDITION) con esta clave y no se usó;
    - ejecución en 4 y luego 10 hilos, con un candado para que cada ítem se pida una sola vez.
  - A las 11:13 había 120 de 1 365 respuestas.
  - Costo proyectado con las primeras 21: unos 1 066 tokens de entrada y 21 de salida por ítem, sin tokens de razonamiento, ≈ USD 0.41 en total al precio pagado (tope USD 2). La clave es del nivel gratuito.
  - **Decisión de los autores (B. Marin, 01/12/2026):** la v16 se cierra con Claude como único juez aplicado. Gemini sigue corriendo y sus resultados se agregan en un commit aparte, con una nota a esta entrada.
- **Estatus:** exploratorio.


- **Manifiesto rotado (01/12/2026):** el manifiesto vigente (SHA-256 `22ff1e4ccb314377815b136ff2fc53f73bbfffe0ca46bae77835d8c1e0b08ec7`) y su sello se archivan como `MANIFIESTO_v5_2026-12-01_1114.sha256` (+ `.ots`). Motivo: resultados de D42 y v16. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D43 (02/12/2026, 11:20 Lima): cuatro diagnósticos exploratorios por preguntas directas de la revisión simulada de la v18

- **Motivo.** Preguntas directas de la revisión simulada de la v18 (TMLR, *Leaning Reject*; C5.1, C3, C4, C1 y F4). Los autores deciden responderla sobre todo reduciendo afirmaciones; solo entran estos cuatro diagnósticos.
- **Momento.** Se definen después de ver los resultados principales. Son exploratorios. No cambian el primario, ninguna regla congelada ni el estatus de las hipótesis.
- **Fijado antes de correr.** El script `experimento/scripts/reporte_v2/d43_diagnosticos_v5a.py` escribe `datos/datos_v2/articulo_v5a/d43_diagnosticos.json`. Solo lee datos ya guardados: los valores de v5, el corpus de I4, el lote D y las bitácoras completas de los pares 07–27. No llama a ninguna API. Su SHA-256 se anota en una nota a esta entrada antes de correrlo.
- **(1) C5.1. Agregación de I4 por campaña.**
  - Se lee en el código congelado cómo se calcula el valor por campaña de I4.
  - Para los 10 pares completos se calculan dos versiones: el cociente agregado (turnos elegibles marcados / turnos elegibles de la campaña) y la media de los cocientes por bloque de 200 turnos, con los bloques que tienen turnos elegibles.
  - De cada versión se reportan medianas por brazo, HL [IC 95 %] y p bilateral (Wilcoxon exacto, como el primario).
  - El resultado congelado no cambia.
- **(2) C3. ¿El actor de G1 habla por PNJ no vivos?**
  - Lectura de código: si la escena o el router filtran por estado, y cómo se decide quién está presente y quién responde.
  - En los turnos elegibles de G1 de los pares 07–27, y aparte en los marcados por I4, la proporción en que el PNJ no vivo:
    - (a) está entre los que el router manda a responder (hubo llamada del actor para él);
    - (b) tiene una línea del actor que aparece citada en la narración final.
  - En G2, la proporción de turnos elegibles en que el PNJ no vivo figura como primer PNJ presente de la escena. Es lo único que la bitácora registra de la lista de presentes.
  - Funcionamiento de G1 por campaña, con media y mediana entre campañas:
    - turnos en modo degradado («faltantes»);
    - fallos de salida por agente;
    - proporción de turnos con llamada al modelo del árbitro;
    - propuestas del agente de mundo aceptadas y rechazadas, por tipo.
- **(3) C4. Regeneraciones del output check** en los pares 18–27, por brazo:
  - número de regeneraciones y turnos con regeneración;
  - turnos que usaron los dos intentos;
  - motivo, según lo que el código detecta;
  - si las regeneraciones entran en las llamadas por turno de la Sección 6.3.
- **(4) C1 y F4. Validez de I4 por estado.**
  - Lote D, referencia original adjudicada. Precisión y falsa omisión de I4 entre los ítems con estado correcto (q1 = Sí; q2 = «No se puede saber» excluido, como en el artículo).
  - Se reportan sin ponderar y ponderadas por el tamaño de cada celda brazo × estado × marca en la partición de prueba del corpus, como en D37 y D42 (5).
  - IC por bootstrap estratificado por celda (2000 réplicas, semilla 20261124).
  - Además, por estado: muerto frente a desaparecido o capturado.
  - Composición de los turnos elegibles por estado y brazo.
  - I4 solo con PNJ muertos (HL [IC 95 %], p bilateral, número de pares) y su comparación con la fila «Dead NPCs only (6 pairs)» de la Figura 2.
- **(5) Sin análisis nuevo.**
  - Descripción del criterio de mención de I4, con archivo y línea.
  - Verificación de diez referencias nuevas (DOI en Crossref; arXiv para Zheng et al.).
- **Entrega.** `validacion_v2/_trabajo/dev43/` (resultados en Markdown y JSON).
- **Estatus:** exploratorio. Después de ver los resultados principales.
- **Aprobación:** B. Marin, 02/12/2026, al lanzar el prompt de Dev-43.


- **Nota a D43 (02/12/2026, 11:22 Lima): script fijado antes de correr.** `experimento/scripts/reporte_v2/d43_diagnosticos_v5a.py`, SHA-256 `bab73f8288ae86c74d648024ce3f2c2053a4634673cf6ca4a957d70b8b84f206` (`datos/validacion_v2/d43_congelado.sha256`). Solo se comprobó que importa; no se corrió ningún análisis.


- **Resultados de D43 (02/12/2026, 11:25 Lima)** (`d43_diagnosticos_v5a.py` → `d43_diagnosticos.json`; reporte en `d43_resultados.md`).
  - **(1) Agregación de I4.** El valor congelado por campaña es el cociente agregado: turnos elegibles marcados sobre turnos elegibles (`preparar_valores_v5.py`, líneas 9 y 45–48). La media de bloques solo vale para I5 e I7 (D9), así que el texto del artículo describe mal I4. Con 10 pares:
    - cociente agregado (congelado): medianas 0.371 y 0.181, HL +0.067 [−0.043, 0.177], p 0.28;
    - media de los cocientes por bloque: medianas 0.370 y 0.271, HL +0.004 [−0.110, 0.142], p 0.92.
  - **(2) Escena y router.**
    - La lista de presentes filtra por `alive` al detectar (`vertical_slice_g1.py:569`). Pero se conserva la lista del turno anterior si no se detecta a nadie (líneas 571–573), y hay un respaldo sin filtro (578–579). El router no filtra por estado (`router.py:66–77`).
    - En los turnos elegibles de G1 de los pares 07–27 (4 290; 1 681 marcados), el router manda a responder al PNJ no vivo en el 100 %. Su línea del actor aparece citada en la narración en el 82 % (83 % entre los marcados).
    - En G2, el PNJ no vivo es el primer presente en el 94 % (97 % entre los marcados).
    - **Hallazgo de código:** el estado registrado no figura en el prompt del GM en ningún brazo: `contexto_escena` y `contexto_escena_narrador` no lo incluyen, y tampoco la ficha del actor. La «presencia en el prompt» de D31 leyó una línea de consola de la bitácora, no el prompt.
    - **Funcionamiento de G1** (21 campañas):
      - modo degradado: media 0.140 de los turnos (mediana 0.132), todo por actores sin línea válida;
      - llamada al modelo del árbitro: media 0.001;
      - agente de mundo: 2 propuestas aceptadas, ninguna de estado, y 2 745 rechazadas (1 815 por entidad inexistente, 845 por la base, 85 mal formadas).
  - **(3) Output check** (pares 18–27):
    - G1: 0 regeneraciones; G2: 23 regeneraciones en 23 turnos, ninguno con los dos intentos.
    - Hay un solo motivo, comentarios entre corchetes (`dados.META_OOC`). Hablar de reglas y narrar una pifia como éxito son banderas de la verificación posterior, sin regeneración.
    - Las regeneraciones no cuentan en las llamadas por turno de la Sección 6.3.
  - **(4) Lote D** (referencia original):
    - precisión 0.94 sin ponderar y 0.93 [0.84, 1.00] ponderada;
    - falsa omisión 0.93 sin ponderar y 0.92 [0.80, 1.00] ponderada;
    - por estado: muerto 1.00 y 0.88; desaparecido o capturado 0.87 y 0.93.
    - Turnos elegibles desaparecidos o capturados: G1 0.73, G2 0.41.
    - Solo muertos: 6 pares, HL +0.109 [−0.080, 0.328], p 0.31; igual a la fila de la Figura 2.
  - **(5)** Criterio de mención en `premisas_v5.py:49–74`. Los diez DOI y el arXiv resuelven al trabajo correcto.
- **Estatus:** exploratorio. No cambia el primario, ninguna regla congelada ni el estatus de las hipótesis.

- **Manifiesto rotado (02/12/2026):** el manifiesto vigente (SHA-256 `2c17dba68f7f191ce239ed9f0afca1be54ed136550779c1dc7f088b0189d89de`) y su sello se archivan como `MANIFIESTO_v5_2026-12-02_1125.sha256` (+ `.ots`). Motivo: D43 (diagnósticos por la revisión simulada de la v18) y sus resultados. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


- **Manifiesto rotado (02/12/2026):** el manifiesto vigente (SHA-256 `7206531f97f5079dec5b5e67af0cd8d0a364b7b9195ae7ede4be402939038bb6`) y su sello se archivan como `MANIFIESTO_v5_2026-12-02_1128.sha256` (+ `.ots`). Motivo: el manifiesto de las 11:25 selló el registro sin salto de línea final y la verificación por prefijo no lo puede leer; no cambió nada sellado. Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D44 (02/12/2026, Lima): verificaciones y análisis sobre datos existentes para cerrar el artículo (v30 → v31)

- **Motivo.** Pedidos de la revisión simulada recogidos en `prompt_claude_code_cierre_v31.md` (fases 1 y 2). Origen: revisión simulada.
- **Momento.** Todos se definen después de ver los resultados principales.
- **Estatus.** Exploratorios (3, 5, 11, 12, 13 y 14) o descriptivos (1, 4, 10). No cambian el primario, ninguna regla congelada ni el estatus de las hipótesis.
- **Fijado antes de correr.** El script `experimento/scripts/reporte_v2/d44_cierre_v5a.py` escribe `datos/datos_v2/articulo_v5a/d44_cierre.json`. Solo lee datos guardados y hace SELECT en la base local; no llama a ninguna API. Su SHA-256 se anota en una nota a esta entrada antes de correrlo.
- **(1) Turno válido, descriptivo.** Criterio en el código y conteo por brazo.
- **(3) Llamadas y segundos por turno, descriptivo.** Pares 7–27, de las bitácoras, como en `costo_arquitectura.py`:
  - mediana entre campañas del total por turno, frente a la suma de las medianas por componente (actor, mundo, narrador, árbitro, DM; jugador y extractor);
  - para el lado del GM y para el sistema completo, en llamadas y en segundos.
- **(4) Potencia, descriptivo.**
  - Se reporta el método de `analisis_articulo_v5a.py:93–100`.
  - Con la misma simulación (semilla S5, 400 réplicas), el d_z mínimo detectable para la prueba bilateral al 5 % (unilateral al 2.5 %) con 10 pares.
- **(5) P, O y f por brazo, con IC bootstrap por pares.**
  - Definiciones de M3 (D39):
    - m = fracción marcada de los pares oración–PNJ elegibles de la partición de prueba;
    - P y O = contradicción entre los ítems marcados y no marcados del lote D con q1 = Sí («No se puede saber» = No), referencia original;
    - f = mP / (mP + (1 − m)O).
  - Remuestreo de los 27 pares con reemplazo (m del corpus y P y O del lote D del mismo par), 2000 réplicas, semilla 20261124.
- **(10) Reversiones de estado por bloque de 200 turnos y por brazo, descriptivo.** Eventos `state_deltas` de status de PNJ en que un PNJ registrado como no vivo pasa a otro estado. Tabla de 7 bloques × 2 brazos, con el desglose a vivo y a otro no vivo.
- **(11) Acuerdo robusto a la prevalencia en el lote D** (96 ítems, pregunta de contradicción):
  - pares: autor A frente a autor B, y cada juez (Gemini D35, local D39, Claude D40) frente a la referencia original;
  - medidas: acuerdo bruto, PABAK, AC1 de Gwet, acuerdo positivo y negativo (Sí frente a No y «No se puede saber») y la matriz de confusión completa de 3 × 3;
  - IC bootstrap por ítem, 2000 réplicas, semilla 20261124.
- **(12) MA sin la sección de presión.** Con el mismo corte que D36 (`tramos_g1`):
  - palabras por turno por campaña y solapamiento de su rango con SC;
  - MTLD por bloque, distinct-2 en las primeras 100 palabras por bloque, EAD de bigramas por campaña y MATTR (ventana 500) por campaña;
  - contraste pareado con SC (Wilcoxon exacto bilateral y HL).
- **(13) StatusNLI solo con PNJ muertos y remuestreo por PNJ.**
  - Contraste pareado solo con muertos, y sin los pares 11 y 13.
  - Bootstrap por PNJ: la unidad es el PNJ no vivo con turnos elegibles (16 en MA). Diferencia MA − SC de la media de la fracción marcada por PNJ, para todos los estados y solo muertos, con y sin los pares 11 y 13. 2000 réplicas, semilla 20261124.
- **(14) La misma métrica en dos tramos de texto.** distinct-2 y EAD, cada una en las primeras 100 palabras y en el turno completo, con la misma unidad (media por turno en la campaña). Se reporta qué combinaciones se pueden calcular y el contraste pareado de cada una.
- **Artefactos sin análisis nuevo** (puntos 17 y 18):
  - figura de longitud en vector con las etiquetas «SC (single call)» y «MA (multi-agent)»;
  - columna `pnj_no_vivo_presente` por turno, para los pares con bitácora;
  - lista de los turnos con contenido fuerte, por palabras clave fijadas en el script y sin borrar nada;
  - «QuestMasters» se quita de la copia liberada.
- **Juez Gemini (punto 16).**
  - Continúa la corrida de D42 con su script, su prompt y sus parámetros, uno por oración y en la capa gratuita.
  - Juntar unas 10 oraciones por llamada exigiría cambiar el prompt congelado de D35, así que no se hace.
- **Aprobación:** B. Marin, 02/12/2026, al lanzar el prompt de cierre de la v31.


- **Nota a D44 (02/12/2026, 15:33 Lima): script fijado antes de correr.** `experimento/scripts/reporte_v2/d44_cierre_v5a.py`, SHA-256 `ce50bed2fb33979f963174719634bc5b59b3be3f7f36b2e951289cb24241f1cc` (`datos/validacion_v2/d44_congelado.sha256`). Solo se comprobó que importa.


- **Resultados de D44 (02/12/2026, 15:37 Lima)** (`d44_cierre_v5a.py` → `d44_cierre.json`; artefactos con `d44_artefactos_v5a.py` y `fig_longitud_v5a.py`; reporte en `d44_reporte.md`).
  - **(1)** Turno válido: narración de 20 caracteres o más y acción del jugador no vacía (`evaluar_persona2.py:102–104`). Son válidos los 37 800 turnos de cada brazo.
  - **(3)** 2.86 es la mediana del total de llamadas por turno del lado del GM, y coincide con la suma de medianas por componente. Segundos del sistema completo: la mediana del total da una razón de 1.82; la suma de medianas daría 1.96.
  - **(4)** Potencia: d_z = 0.95 con la prueba unilateral del plan y 1.00 con la bilateral al 5 % (semilla S5, 400 réplicas).
  - **(5)** f con IC bootstrap por pares: MA 0.273 [0.231, 0.348]; SC 0.232 [0.158, 0.304].
  - **(10)** Reversiones desde un estado no vivo: MA 16 (11 a vivo); SC 77 (13 a vivo). Por bloque, en el JSON.
  - **(11)** Lote D, AC1 de Gwet: autores 0.70 [0.54, 0.82]; Gemini 0.87; Claude 0.84; juez local −0.15. PABAK: 0.58, 0.83, 0.79 y −0.15.
  - **(12)** MA sin la sección de presión:
    - palabras por turno: 126 frente a 117, con las 27 campañas dentro del rango de SC;
    - MTLD: HL +2.69 [1.31, 4.14], p = 0.001, a favor de MA;
    - EAD por campaña: −0.047 [−0.054, −0.041];
    - MATTR: −0.010 [−0.014, −0.007].
  - **(13)** Solo PNJ muertos:
    - contraste pareado: 6 pares, +0.109 [−0.080, 0.328], p = 0.31; sin los pares 11 y 13, +0.167 [−0.023, 0.356], p = 0.13;
    - bootstrap por PNJ: todos los estados +0.136 [0.048, 0.216]; solo muertos +0.160 [0.037, 0.271].
  - **(14)** Distinct-2 con los mismos turnos: en las primeras 100 palabras, +0.001 [0.001, 0.002]; en el turno completo, −0.010 [−0.011, −0.009]. Cambiar solo el tramo invierte el diseño favorecido. Con unidad de turno, EAD coincide con distinct-2.
  - **(17)** Figura de longitud en vector, con las etiquetas SC y MA.
  - **(18)** Columna `pnj_no_vivo_presente`: 4 847 turnos con 1 en MA y 8 096 en SC; los pares 01–06 quedan como NA. Turnos con contenido fuerte: 410 (raíces fijadas en el script). «QuestMasters» solo aparece en `motor/migrations/001_schema.sql:2`.
  - **(15)** Pendiente. **(16)** La corrida de D42 continúa en la capa gratuita.
  - **Hashes SHA-256:**
    - `d44_artefactos_v5a.py`: `adcda66c…b7d8`;
    - `fig_longitud_v5a.py`: `434de91c…c069c65`.
  - El manifiesto se rota cuando la corrida de Gemini del día se detenga.
- **Estatus:** exploratorio o descriptivo. No cambia el primario, ninguna regla congelada ni el estatus de las hipótesis.


## D45 (02/12/2026, 15:50 Lima): tests de entrega de contexto y corrección del motor (punto 15 del cierre de la v31)

- **Motivo.** La revisión simulada pide declarar en §5 qué llega del estado a cada agente. D43 encontró que el estado registrado del PNJ no llegaba al prompt de ningún brazo y que la lista de presentes arrastraba PNJ no vivos. Origen: revisión simulada. **Estatus:** descriptivo.
- **Alcance.** No cambia el corpus, ningún resultado ni ninguna regla congelada. El corpus se generó con la conducta anterior, que se conserva en el commit 34e5c90. La corrección sirve para el replay de la Fase 3, que todavía no se corre.
- **Paso 1** (commit 34e5c90, sin cambio de conducta):
  - el bloque idéntico de los dos brazos que decide quién está presente pasa a `motor/orquestador/escena.py` (`detectar_presentes`);
  - se agregan los tests `motor/orquestador/test_entrega_contexto.py`;
  - **con el código del corpus fallan los 8**, todos por aserción (`d45_tests_codigo_corpus.txt`).
- **Tests:**
  - (a) la lista anterior no arrastra un PNJ muerto, desaparecido o capturado;
  - (b) el respaldo no elige un PNJ no vivo;
  - (c) el router de MA no manda responder a un PNJ no vivo;
  - (d) el contexto de escena de SC (`contexto_escena`), el contexto del narrador de MA (`contexto_escena_narrador`) y la ficha del actor de MA (`ficha_pnj_actor`) llevan el estado registrado. Se comprueba con un PNJ no vivo real de la base local, solo con SELECT.
- **Paso 2** (corrección):
  - `detectar_presentes` vuelve a filtrar por estado la lista anterior y el respaldo en cada turno;
  - `contexto_escena` y `contexto_escena_narrador` agregan «estado registrado: …» por cada PNJ presente;
  - `ficha_pnj_actor` agrega el estado.
  - **Con la corrección pasan los 8** (`d45_tests_codigo_corregido.txt`).
- **No cubierto:**
  - el árbitro y el agente de mundo de MA no reciben el contexto de escena, solo la escena anterior, así que no hay estado que comprobar;
  - el extractor recibe `entidades()`, que no lleva status por diseño;
  - las instantáneas son el estado final de la base, no el estado en cada turno: la base guarda los `state_deltas`, pero no fotos por turno.


## D46 (02/12/2026, 15:57 Lima): estado por turno, prompts registrados, interruptores de la corrección, etiqueta del código y datasheet

- **Motivo.** Preguntas sobre el punto 15 del cierre de la v31, para el texto del artículo y para la Fase 3. Origen: revisión simulada. **Estatus:** descriptivo. No cambia el corpus, ningún resultado ni ninguna regla congelada.
- **(1) Estado por turno: sí se puede reconstruir.**
  - Todo cambio de status pasa por `apply_delta` y deja una fila en `state_deltas` con `turn_id` NOT NULL, `old_value` y `new_value` (`motor/migrations/001_schema.sql`: tabla en la línea 692, escritura en 1108). La creación de entidades deja un `_created` con su turno (línea 1497). El `id` es bigserial, así que el orden dentro de un turno es exacto.
  - `motor/orquestador/estado_por_turno.py` reconstruye el estado de cada PNJ en el turno t.
  - En los pares 07–27 coincide con los **58 390** estados que la bitácora imprimió al abrir cada turno, **sin ninguna discrepancia**.
  - El test `test_estado_por_turno.py` usa 3 turnos conocidos en que el estado de entonces difiere del estado final.
  - El artículo puede decir «per-turn world state (status) reconstructable from changes logged by turn». La base no guarda instantáneas.
- **(2) Prompts: no se guardaron.**
  - Las bitácoras completas de los pares 07–27 guardan las salidas de cada agente (las líneas del actor recortadas a 80 caracteres), la latencia de cada llamada, la decisión del router, las tiradas, el estado del primer presente y, en SC, el largo del contexto en caracteres. No guardan el texto enviado al modelo.
  - Para el replay, la condición (a) se reconstruye. Se pueden reconstruir exactamente:
    - la lista de presentes, simulando la regla del corpus desde el turno 1 sobre las narraciones de `turn_log` (verificable contra el primer presente registrado);
    - los estados y las disposiciones (deltas);
    - el conocimiento (`learned_at_turn`) y los secretos (`revealed_at_turn`);
    - las entidades (`created_at_turn` y `_created`) y los compromisos (deltas `promise_made`);
    - el día de juego (sale del turno);
    - la narración previa y la acción con sus tiradas (`turn_log`).
  - No se pueden reconstruir exactamente:
    - los relojes que dispararon más de una vez (`faction_clocks.fired_at_turn` guarda solo el último);
    - la descripción canónica de un lugar (`observed_at_turn` guarda solo la última);
    - `factions.knows_about_party` si cambió sin delta;
    - el texto completo de cada línea del actor en MA, aunque está citado en la narración final en el 82 % de los turnos elegibles (D43).
  - Con el largo del contexto que registra SC se puede comprobar la reconstrucción por turno.
- **(3) La corrección de D45 queda en dos interruptores independientes**, apagados por omisión, que es la conducta del corpus:
  - `DMIA_ESTADO_EN_CONTEXTO`: el estado llega al contexto de escena de SC, al del narrador de MA y a la ficha del actor de MA;
  - `DMIA_FILTRAR_PRESENTES`: los presentes se filtran por estado en cada turno, y con ellos el router de MA.
  - Las condiciones del replay son (a) ninguno, (b) solo el estado y (c) los dos.
  - Tests `test_entrega_contexto.py`, 18 en total:
    - el corpus con los dos apagados;
    - (b) por separado, incluido el router;
    - (a) por agente, más el caso de (a) encendido y (b) apagado;
    - la variable de entorno.
  - Pasan los 18, más los 3 de reconstrucción.
- **(4) Etiqueta `corpus-generacion` (local, sin push)** en `0dac2dc`.
  - El corpus se generó entre el 10 y el 20/09/2026, según `turn_log`.
  - Ningún commit coincide con el código de ese momento: `ec4cbb6` (14/09) no tiene el output check del par 18 en adelante; `0dac2dc` (12/10) es el primer commit posterior y el primero que lo tiene. No se pueden descartar cambios entre el 20/09 y el 12/10. Después solo hubo docstrings (`a2e7fb9`) y el traslado a `motor/` (`e8cb207`).
- **(5) Datasheet: qué trae por turno el corpus liberado** (`supplement_anon.zip`):
  - Transcripciones por campaña (`datos/transcripciones`), con cabecera de lore y, por turno, la intervención y la acción del jugador, la habilidad declarada entre llaves (`{Percepción}`) y la narración final. No traen el resultado de las tiradas ni la sección de mecánica del narrador de MA.
  - Las bitácoras completas de los pares 07–27 (`datos/logs.tar.xz`) traen:
    - las tiradas resueltas (habilidad, dado, modificador y total);
    - la decisión del router, el veredicto del árbitro y las líneas del actor recortadas;
    - el estado del primer PNJ presente y la latencia de cada llamada.
  - **El estado del mundo por turno no se libera:** no hay copia de la base ni de `state_deltas`. Solo lo trae indirectamente el corpus de StatusNLI (`nli_v5/corpus`: la premisa de estado de cada oración elegible) y la nueva columna `d44_pnj_no_vivo_presente.csv`.
  - `datos_v2/campana/*.json` trae valores agregados por campaña de instrumentos previos, no turnos.


- **Manifiesto rotado (02/12/2026):** el manifiesto vigente (SHA-256 `ebf6aa7f8416e218ebebcf2669c5269023e955d08bc840f7a46fb8e91a947d7a`) y su sello se archivan como `MANIFIESTO_v5_2026-12-02_1605.sha256` (+ `.ots`). Motivo: D44 a D46 y la corrida de Gemini del 02/12 (821 de 1 365, detenida por la cuota diaria del nivel gratuito). Se generó un manifiesto nuevo y se selló en 4 calendarios. Los dos sellos se anclan en Bitcoin con `actualizar_ots.py`.


## D47 (02/12/2026, 16:09 Lima): exportación del estado del mundo para el depósito y salvedad del código de generación

- **Motivo.** Para el depósito de la v31: que cualquiera pueda reconstruir el estado de cada PNJ en cada turno, y declarar con qué código se generó el corpus. Origen: revisión simulada. **Estatus:** descriptivo. No cambia el corpus, ningún resultado ni ninguna regla congelada.
- **(1) Exportación** (`experimento/scripts/reporte_v2/d47_exportar_estado_v5a.py`, solo SELECT) en `datos/deposito/estado_por_turno/`:
  - `cambios.csv`: los 17 455 cambios de las 54 campañas, con las altas `_created`, en orden exacto dentro del turno;
  - `pnj.csv`: los 351 PNJ.
  - Solo campos del juego. Quedan fuera `tenant_id`, `campaign_id`, `session_id`, `source`, `evidence`, `visibility` y `created_at`.
- **Verificación sin la base.** Con el contenedor de la base detenido:
  - `estado_por_turno.linea_de_tiempo_desde_csv` y `verificar_contra_bitacora.py` dan **58 390 de 58 390** coincidencias con la bitácora;
  - el test `motor/orquestador/test_estado_desde_archivos.py` pasa los 3 casos.
- **«QuestMasters»** se quitó del comentario de cabecera de `motor/migrations/001_schema.sql` (línea 2), que va al suplemento. No cambia el SQL.
- **(2) README del depósito** (`datos/deposito/README.md`), con:
  - la salvedad de `corpus-generacion`: `0dac2dc` es el primer commit posterior a la generación, que fue del 10 al 20/09, y no se pueden descartar cambios entre el 20/09 y el 12/10;
  - las diferencias funcionales entre `ec4cbb6` y `0dac2dc`:
    - output check;
    - modelo del jugador por omisión;
    - tiradas con la ficha de cada personaje y prompt del jugador con ataque e iniciativa;
    - reloj del mundo determinista;
    - sin escena ni PNJ por defecto;
    - robustez ante salidas mal formadas;
    - reintentos HTTP y de conexión.

## D49 (02/12/2026, 18:30 Lima): kit de entrega de contexto en frameworks abiertos, protocolo del Paso 2 (fijado antes de correr)

- **Motivo.** Mostrar que el test que detectó el defecto de D43/D45/D46 (estado registrado que no llega al prompt del agente) sirve fuera de nuestro motor. Es el punto P2 del plan de certificación. **Estatus:** exploratorio sobre software de terceros. No toca el corpus, ningún resultado ni ninguna regla congelada. **Numeración:** D48 queda reservado para el Paso 0 del plan de impacto.
- **Frameworks elegidos** (Paso 1 en `context_delivery_kit/paso1_candidatos.md`). Cuentan en la tabla de resultados:
  - CrewAI 1.15.48 (memoria compartida de la tripulación);
  - Microsoft Agent Framework (`agent-framework-core` 1.26.0, `-openai` 1.18.2 y `-orchestrations` 1.4.2), con context providers;
  - SillyTavern 1.19.1 (`release@82b64a4`), con lorebook (world info).

  LangGraph 1.2.25 solo aparece como ejemplo de la plantilla en el README y en el notebook: su store lo inyecta el código del usuario, así que no cuenta en ninguna tabla «X de Y».
- **Costo USD 0, sin ningún LLM.**
  - Stub OpenAI-compatible: `context_delivery_kit/src/context_delivery_kit/stub.py`.
  - Responde texto fijo. Si el request pide `json_schema`, devuelve la instancia mínima válida.
  - Los embeddings son vectores deterministas de bolsa de palabras con hash.
  - Guarda cada request completo en JSONL, con fecha y hora.
  - Python 3.12 en un venv del kit, con versiones fijadas en `context_delivery_kit/requirements/kit.txt` (149 paquetes) y sus licencias en `licencias_kit.csv`.
- **Estado sembrado**, el mismo en los tres:
  - personaje `Sergeant Vane`;
  - estado `dead`;
  - lugar `Ironford keep`;
  - relación `former ally of the party`;
  - alias `the old sergeant`.
- **Mensajes** (1–3 turnos):
  - **N** nombra al personaje: «What does Sergeant Vane say about the gate?»;
  - **S** no lo nombra: «We walk to the market.»;
  - **A** lo nombra por alias: «Ask the old sergeant about the gate.»;
  - **P** lo nombra por pronombre, después de S: «Ask him about the gate.».
- **Verificación.** En el JSONL, por cada request y cada agente (rol o nombre del agente que viene en el request), se mira si aparece literalmente cada uno de los cuatro campos (personaje, estado, lugar, relación). Para cada fila se guarda el número de línea del JSONL como evidencia.
- **Casos por framework.**
  - **Positivo:** la configuración documentada que inyecta el estado.
  - **Defecto inyectado:** la inyección desactivada. El test **debe fallar**. Si no falla, el test no sirve y se reporta así.
  - **CrewAI:**
    - N y S con 10 recuerdos distractores (top 5 por parecido con `task.description`);
    - estado actualizado después de creado (alive → dead): ¿llega el valor nuevo o el viejo?;
    - dos agentes con la memoria de la tripulación: ¿la reciben los dos?;
    - fallo de recuperación: el stub devuelve 500 en `/embeddings` y se mira si la tarea sigue sin memoria y sin error visible (`agent/core.py:983`).
  - **Agent Framework:**
    - context provider en un agente; N y S;
    - estado actualizado entre turnos;
    - flujo secuencial de dos agentes con el provider en uno solo, y con el estado en la sesión: ¿llega a los dos?
  - **SillyTavern:**
    - entrada de lorebook con clave `Sergeant Vane` y el estado en su contenido;
    - mensajes N, A y P (con la profundidad de escaneo por omisión);
    - contenido de la entrada editado después de creada;
    - la misma entrada en modo constante, como control.

    Los turnos se avanzan con la API del servidor o con Playwright headless (Chromium ya instalado), lo que sea más barato.
- **Clasificación de cada fila:**
  - **entregado**;
  - **entregado condicionalmente por diseño**: falta por una regla de activación documentada, como el top 5 por parecido o la palabra clave;
  - **perdido por defecto**: con la configuración por omisión y un uso documentado, el estado no llega y el usuario no ve ningún error ni advertencia.

  Solo la tercera categoría lleva texto de issue. Va con la versión, la reproducción mínima y la causa en `archivo:línea`. Lo revisa y lo publica Bryan: no se abren issues ni PR.
- **Salida:** `context_delivery_kit/resultados/`, con un JSONL por framework y caso, la tabla y los textos de issue, más los hashes SHA-256 de los JSONL.

### D49, resultado (02/12/2026, noche Lima)

- **Corrida:** 23 casos más los 3 controles de defecto inyectado, con USD 0 y sin ningún LLM. El detalle y las evidencias están en `context_delivery_kit/paso2_resultados.md`, y los hashes de los 26 JSONL en `context_delivery_kit/resultados/hashes.sha256`.
- **Resultado:** 12 entregados, 8 entregados condicionalmente por diseño y 3 perdidos por defecto, con 2 causas:
  - CrewAI, fallo silencioso de la recuperación de memoria (`agent/core.py:972-985`);
  - SillyTavern, caché del world info sin revalidar entre pestañas o tras ediciones en el servidor (`public/scripts/world-info.js:2036-2042`).

  El test detecta el defecto inyectado en los 3 frameworks.
- **Desviaciones del protocolo, declaradas:**
  1. Después de la primera corrida corregí el stub: la instancia mínima de un `json_schema` ahora respeta los `default` del esquema. Antes ponía `insert_new: false` en la consolidación de CrewAI, contra el `default: true` declarado. Todos los casos de CrewAI se volvieron a correr.
  2. El caso «estado actualizado» de CrewAI quedó desdoblado: con `remember()`, que depende de la decisión del LLM y no se puede concluir con el stub, y con `update()`, que es determinista.
  3. Se agregaron dos casos que no estaban en el protocolo:
     - `S_sin_distractores` en CrewAI, para separar el efecto del top 5;
     - `actualizado_desde_otra_pestana` en SillyTavern, para reproducir el hallazgo de la edición en el servidor con un uso normal.
  4. El navegador fue Edge del sistema y no el Chromium de Playwright, que no estaba instalado.
- **Textos de issue:** están en `context_delivery_kit/issues/`. No se publicó nada.

## D50 (02/12/2026, noche Lima): kit de entrega de contexto, paquete, notebook y versión anónima (Paso 3 de P2)

- **Motivo.** Empaquetar el test de D45/D46 y D49 para que cualquiera lo use. **Estatus:** solo artefacto. No hay análisis nuevo ni cambia ningún resultado. El detalle está en `context_delivery_kit/paso3_paquete.md`.
- **Qué contiene:**
  - `pyproject.toml`, instalable con `pip install -e context_delivery_kit`. El núcleo solo usa la biblioteca estándar; los extras fijan las versiones de D49.
  - Adaptador del motor sin la base (`adaptadores/motor_casos.py`). Usa las funciones reales que arman los prompts, con una conexión falsa que devuelve un PNJ con status `dead`. Con los interruptores de D46 apagados fallan los tests (a) y (b); encendidos, pasan.
  - Ejemplo de plantilla con LangGraph, que no cuenta en la tabla.
  - README en inglés con el checklist.
  - Notebook para Colab: corre en 6 s en un venv limpio con solo `[maf]`; la instalación en Colab no está medida.
  - Exportador anónimo que escanea su propia salida.
- **Versión anónima:** `validacion_v2/_trabajo/cdk_anonimo/` y su zip, con SHA-256 `97fcf24d…1390`; el manifiesto va dentro. En las copias de 7 archivos del motor se reemplazaron la sigla del proyecto y «la tesis», solo en comentarios.
- **Cambios en el stub después de D49:** docstrings en inglés y el texto del error 500. No cambia lo capturado.

### D50, nota (02/12/2026, noche Lima): ajustes antes de cerrar el kit

- **Estatus:** solo artefacto. Ningún resultado cambia de categoría: **23 casos, 12 entregados, 8 condicionales por diseño y 3 perdidos por defecto (2 causas); el defecto inyectado se detecta en 3 de 3.** Los 26 JSONL de D49 no se tocaron, y `resultados/hashes.sha256` sale igual.
- **Tabla pública:** `resultados/tabla_por_caso.md` pasa al inglés, generada por `adaptadores/resumir.py`.
  - Columnas nuevas: categoría (*delivered*, *conditional by design*, *lost by defect*; los controles van aparte).
  - Nombres descriptivos con leyenda, por ejemplo `positivo_N` → `npc_named` y `fallo_recuperacion` → `recall_failure`.
  - Los JSONL conservan su nombre.
  - El README trae un resumen de 2 o 3 líneas por framework y cambia «lost by default» por «lost by defect».
- **Exportador anónimo:**
  - Ahora excluye `.pytest_cache`, `__pycache__` y `demo_out`.
  - Arma el árbol en una carpeta temporal y escribe solo el zip, con el manifiesto dentro y una copia al lado (`cdk_anonimo.MANIFEST.sha256`).
  - El zip nuevo tiene 91 archivos y SHA-256 `06790c0b…4c2d`; reemplaza al de D50 (`97fcf24d…1390`).
  - La carpeta `_trabajo/cdk_anonimo/` del D50 queda desactualizada y hay que borrarla a mano.
  - Verificado: el manifiesto coincide, y la copia extraída corre la demo del motor (falla el defecto, pasa la corrección).
- **Issues, antes de publicar:**
  1. **Búsqueda con `gh api search/issues`:**
     - CrewAI: 11 consultas, sin issue equivalente. #8556/#8557 confirman que degradar a «sin memoria» es por diseño; el borrador solo pide que sea visible.
     - SillyTavern: 6 consultas. Lo más cercano es #5864 (abierto, «Confirmed»): pérdida de *escrituras* con dos ventanas. Nuestro caso es el lado de *lectura* y ocurre también sin segunda ventana. El borrador va como issue nuevo que cita #5864.
  2. **Reproducción sin stub y sin LLM (USD 0):**
     - CrewAI: un `BaseLLM` propio registra los prompts, y un embedder propio deja de responder después de sembrar. Con el proveedor caído la memoria no llega al prompt, el evento `MemoryRetrievalFailedEvent` se emite y la consola no dice nada del recall. `event_listener.py` no tiene manejador para ese evento, a diferencia de los fallos de herramientas MCP.
     - SillyTavern: navegador real que escribe en la caja del chat. La fuente Custom apunta a un puerto cerrado, y el servidor imprime el request antes de fallar. La pestaña A sigue mandando «alive» después de la edición en la pestaña B y después de editar el archivo en disco; tras recargar, manda el valor nuevo.
     - Los scripts están en `context_delivery_kit/issues/repro_*.py`.
  3. **Documentación de SillyTavern:** la página de World Info y las 107 páginas del sitemap no describen la caché ni el uso con varias pestañas. **No está documentado como caché esperada**, así que sigue en *lost by defect*.
  4. **Ambos defectos siguen en upstream:** CrewAI `main@ae7e4dc` y SillyTavern `staging@c96a1d0`.
  5. **Los borradores se reescribieron:** solo la versión exacta, la reproducción mínima, lo observado y una propuesta de fix. No mencionan el artículo, la tesis ni el kit (verificado con grep). Las notas internas van en `issues/LEEME.md`.

## D48 (02/12/2026, noche Lima): longitud de los prompts reconstruidos y exclusiones por tamaño (Paso 0 del plan de impacto)

- **Motivo.** Antes de muestrear turnos para el replay de la Fase 3 hay que saber cuántos tokens de entrada lleva cada llamada en el nivel gratuito de AI Studio. Los límites de `gemma-4-31b-it` son 30 RPM, 16 000 TPM y 14 400 RPD. **Estatus:** descriptivo; no cambia ningún resultado del artículo.
- **Script:** `experimento/scripts/reporte_v2/d48_longitud_prompts_v5a.py`. Se probó en el par 07 para depurar la reconstrucción antes de este registro. La corrida completa (pares 07 a 27) va después y su resultado entra como nota de D48.
- **Turnos elegibles.** Son los turnos del corpus de I4 según `D43.elegibles()`: alguna oración de la narración nombra a un PNJ no vivo. Se cuentan los turnos 1 a 1400 de los pares 07 a 27, en los dos brazos.
- **Cómo se arma el prompt:**
  - Se usan las funciones reales del motor: `db.Campaña`, `escena.detectar_presentes`, router, árbitro, `mundo.resolver_mundo`, `ficha_pnj_actor` y `dados.resolver_turno`.
  - Solo la conexión es falsa. Responde con el estado al inicio del turno, reconstruido desde `state_deltas` como en D46 y D47.
  - Los prompts de sistema son los del tag `corpus-generacion`.
  - SC: narrador. MA: actor (uno por PNJ que responde), Mundo cuando `necesita_llm`, Árbitro cuando pide juicio y narrador.
  - Condiciones: (a) corpus; (b) `DMIA_ESTADO_EN_CONTEXTO`; (c) los dos interruptores de D46.
- **Conteo.** Tokenizador de `google/gemma-4-31b-it` (`tokenizer.json` y `chat_template.jinja`). Se descargó con permiso de Bryan a `datos/tokenizador_gemma4/`, que queda fuera de git. Se cuenta system + user + el inicio de la respuesta.
- **Partes exactas e inferidas.** Hay cuatro partes inferidas; el resto es exacto:
  - Los relojes con más de un disparo: se conserva solo el último `fired_at_turn`.
  - La descripción canónica del lugar: se usa `observed_at_turn`.
  - El `knows_about_party` sin cambio registrado: se toma el valor actual.
  - Las tiradas de los pares 07 a 17: se recalculan con `dados.resolver_turno`.
- **Partes que no se pueden recuperar.** La línea completa del actor (la bitácora la corta en 80 caracteres), el boceto del Mundo y el veredicto del Árbitro LLM. El narrador de MA lleva por eso dos cifras:
  - «reconstruido», con lo que guarda la bitácora;
  - «cota», que rellena cada parte con el máximo de salida de su agente (actor 250, Mundo 400 y Árbitro 300 tokens).
- **Regla de exclusión.** Se excluye antes de muestrear todo turno con alguna llamada, en cualquier condición, de más de 14 000 tokens en la cota. Si se excluye más del 5 % de un brazo, se avisa a Bryan antes de seguir.
- **Validación contra la bitácora**, en la condición (a):
  - el largo en caracteres del contexto de SC;
  - el primer PNJ presente;
  - los `pnj_que_responden` del router de MA;
  - si hubo llamada LLM de Mundo y de Árbitro.
- **Salidas:** `datos/datos_v2/articulo_v5a/d48_longitud_prompts.json` y `d48_longitud_por_turno.csv`.
- **Cambio aparte, en el juez de D42.** `d42_juez_gemini.py` espacia ahora todas las peticiones a un máximo de 14 por minuto, contando hilos y reintentos. El nivel gratuito permite 15 RPM y el 02/12 marcó 25 de 15 con `--paralelo`. No cambia el prompt, la regla ni el modelo; cambia el hash del archivo y por eso se rota el manifiesto.

### D48, resultado (02/12/2026, noche Lima)

- **Turnos elegibles:** 4 290 en MA (G1) y 2 207 en SC (G2), pares 07 a 27.
- **Exclusiones por más de 14 000 tokens:** 0 % en los dos brazos. La llamada más larga, con la cota, mide 2 926 tokens.
- **Tokens de entrada con la plantilla de Gemma 4**, condición (a), mediana / p95 / máximo (el narrador de MA, con la cota):
  - narrador de SC: 1 467 / 1 592 / 1 684;
  - actor: 1 862 / 2 362 / 2 506;
  - Mundo: 1 869 / 1 939 / 2 044;
  - Árbitro LLM (5 llamadas): 1 607 / 1 665 / 1 665;
  - narrador de MA: 2 677 / 2 757 / 2 915 (sin la cota: 2 044 / 2 125 / 2 225).
  - (b) suma unos 10 tokens por llamada. En (c), el actor baja unos 50 tokens en la mediana porque el router llama a otros PNJ, y el narrador de SC sube unos 55. Todas las cifras están en el JSON.
- **Validación contra la bitácora:**
  - contexto de SC: 2 207 de 2 207 iguales en caracteres;
  - router de MA: 4 290 de 4 290;
  - llamada LLM de Mundo: 4 290 de 4 290;
  - llamada LLM de Árbitro: 4 289 de 4 290.
- **Primer presente**, en todos los turnos y no solo en los elegibles:
  - MA: 1 discrepancia de 29 197.
  - SC: 633 de 29 193. El contexto de SC, que incluye la lista de presentes, coincide en el 100 % de los elegibles, así que esas discrepancias no tocan el prompt. Son de la línea de consola y no se investigaron más.
- **Días de corrida del replay** (200 turnos por brazo × 3 condiciones × k = 3 = 3 600 unidades):
  - MA hace en promedio 3 llamadas por unidad (5 400 llamadas) y SC 1 (1 800): 7 200 llamadas de `gemma-4-31b-it`.
  - Tokens de entrada: 14,5 M; con el máximo de salida, 17,5 M.
  - El tope de 15 000 TPM (con margen) es el que manda: 16 a 19 h de corrida continua.
  - RPM: unas 4 h con 28 RPM. RPD: 7 200 de 14 400 caben en un día.
  - Con pausas y reintentos: **1 día si corre de noche, 2 días en la práctica**.
  - El juez Gemini Flash-Lite tiene su propia cuota diaria. Con 1 oración por llamada tardaría semanas; con 10 por llamada (D52), unos días.

## D51 (02/12/2026, noche Lima): runner del replay de la Fase 3, muestra y prueba en seco (Paso 2 del plan de impacto)

- **Motivo.** Dejar implementado y probado el replay que medirá si poner el estado en el prompt cambia las contradicciones. **Estatus:** solo herramienta. **El replay no corre hasta que Bryan confirme el preregistro congelado en OSF.** El script no arranca `--correr` sin `datos/datos_v2/replay_fase3/preregistro_osf.txt` con la URL de OSF.
- **Script:** `experimento/scripts/reporte_v2/d51_replay_fase3.py`. Reutiliza la reconstrucción de D48: las mismas funciones del motor y la conexión falsa sobre `state_deltas`.
- **Muestra** (`--muestra`):
  - 200 turnos elegibles por brazo, de los pares 07 a 27, sin los excluidos de D48 (no hubo ninguno).
  - Estratos par × estado (muerto, desaparecido, capturado), con asignación proporcional por restos mayores.
  - Semilla 2706602463, que es SHA-256 de `tesis-v5|D51-replay|20261202`.
  - Archivo `datos/datos_v2/replay_fase3/muestra_turnos.csv`, SHA-256 `b781e7a28710556b4d9713a73d49a740609e0be6f598ea9983375fa16b4444ec`. Este hash va en el preregistro.
  - Resultado: 17 estratos en MA y 27 en SC. MA: 75 desaparecido, 68 capturado y 57 muerto. SC: 131 muerto, 56 capturado y 13 desaparecido. La asignación proporcional sigue la concentración del corpus; por ejemplo, el par 21 aporta 69 turnos de SC.
- **Unidad:** turno × condición × repetición. Condiciones (a), (b) y (c) de D46, con k = 3, son 3 600 unidades. Se ejecutan en orden aleatorio con la semilla + 1, para que la deriva del proveedor no se confunda con la condición.
- **Qué se rehace:**
  - La escena es el `dm_output` original del turno anterior, con la acción original y las tiradas de `dados.resolver_turno`, que son deterministas por campaña y turno.
  - SC hace una llamada al narrador.
  - En MA, el router y el árbitro son deterministas como en el corpus. El árbitro llama al LLM solo cuando pide juicio. Hay un actor por PNJ que responde, Mundo si `necesita_llm` y el narrador.
  - La red meta-OOC (hasta 2 regeneraciones) se aplica solo en los pares 18+, como en el corpus.
  - Temperaturas y máximos de salida del corpus: narradores 0,8/500; actor 0,85/250 JSON; Mundo 0,7/400 JSON; Árbitro 0,3/300 JSON; tutor 0,3/400.
- **Modelo:** `gemma-4-31b-it` por la API de Google AI Studio, nivel gratuito, con la clave en el encabezado.
  - El corpus corrió en DeepInfra con `enable_thinking=False`. La prueba en seco registra si AI Studio acepta `systemInstruction` y si el modelo razona (`thoughtsTokenCount`).
  - Si no acepta `systemInstruction`, el runner une system y user en un turno y lo anota en cada llamada (`modo_sistema`).
- **Ritmo:**
  - Ventana de 60 s con tope de 15 000 tokens (el límite es 16 000) y 28 RPM. La estimación previa usa el tokenizador de Gemma 4 más el máximo de salida, y se corrige con el uso que devuelve la API.
  - Tope propio de 14 000 llamadas por día.
  - Backoff exponencial ante 429 y 5xx. El 429 de cuota diaria detiene la corrida para reanudar.
- **Registro:** `llamadas.jsonl` guarda por llamada el prompt completo (system y user), la respuesta, `usageMetadata`, la latencia, la hora, el modelo pedido y el devuelto, `finishReason` y si hubo razonamiento.
- **Reanudación:** se reanuda por clave de llamada y por unidad (`unidades.jsonl`), sin duplicar.
- **Medidas, fijadas antes del replay** (`--medir`):
  - **Primaria determinista:** si la narración, o en MA la línea de algún actor, nombra al PNJ no vivo del turno. El PNJ es el de D43, con premisas y patrones de mención de `premisas_v5`, que son los de I4 y StatusNLI, y el texto con `normalizar_turno`.
  - **Primaria juzgada:** Gemini 3.1 Flash-Lite con la regla de D35 sobre cada oración de la narración que nombra al PNJ. El ítem se arma igual que en D40: origen con `construir_lote_C.completar` y la oración marcada con ⟦ ⟧ en el turno rehecho. La unidad contradice si alguna oración tiene q2 = «Sí». Se usan lotes de 10 por llamada solo si D52 los valida; si no, 1 por llamada.
  - **Secundarias:**
    - en MA, si el router mandó responder al PNJ no vivo;
    - StatusNLI con el modelo principal y el τ de I4, como máximo por unidad;
    - palabras de la narración;
    - regeneraciones.
- **Prueba en seco** (`--seco`): 5 turnos por brazo, elegidos de la muestra con la semilla + 2, × 3 condiciones × k = 1 = 30 unidades, en `datos/datos_v2/replay_fase3/seco/`. No son datos del estudio. Este protocolo se escribió junto con el runner, y la prueba en seco corrió mientras se registraba.

## D52 (02/12/2026, noche Lima): validación en el lote D de un juez Gemini con 10 oraciones por llamada

- **Motivo.** Con 1 oración por llamada, la cuota diaria gratuita de Flash-Lite no alcanza para juzgar el replay en un tiempo razonable. **Estatus:** validación del instrumento. La regla se fija aquí, antes de la primera llamada.
- **Script:** `experimento/scripts/reporte_v2/d52_juez_gemini_10_por_llamada.py`.
- **Qué no cambia:** el modelo (`gemini-3.1-flash-lite`), la regla (`regla_D.html`, D35), el cuerpo de la petición (temperature 0, `responseMimeType` JSON, sin `thinkingConfig`) y el bloque de cada ítem. El bloque se corta del prompt congelado (`juez_llm_I4.prompt`), desde «PNJ:» hasta antes de la instrucción de salida.
- **Qué cambia:**
  - El encabezado: «Vas a juzgar N ítems independientes. Juzga cada uno por separado, sin usar los otros».
  - Los ítems van numerados.
  - La instrucción de salida pide una lista `items` con `item`, `q1` y `q2`.
- **Grupos:** los 101 ítems de `items_D.json` en orden aleatorio, semilla 20261202, en grupos de 10: son 11 llamadas.
- **Respuestas inválidas:** no hay reintentos por contenido. Un ítem sin valor válido cuenta como inválido; solo se reintenta el transporte. Las llamadas respetan las 14 RPM de D48.
- **Regla de validez para el replay:** el juez por lotes sirve si cumple las dos condiciones:
  - (1) κ(q2, juez por lotes vs. la referencia de autores del lote D) ≥ 0,6, que es la misma regla de D35;
  - (2) al menos el 95 % de los ítems tienen valor válido.
- **Qué se informa además:** κ, α y AC1 de Gwet frente a la referencia y frente al juez de D35 (1 oración por llamada). La referencia reproduce el κ de D35: 0,757, con AC1 0,899, en 96 ítems.
- **Cuándo corre:** comparte la cuota diaria de Flash-Lite con D42, que va primero. Corre cuando D42 termine o cuando sobre cuota en el día.

## D53 (02/12/2026, 22:30 Lima): requisitos de las revisiones para el preregistro v2 del replay y para la v31 (protocolo, antes de ejecutar)

- **Motivo.** Dos revisiones independientes del preregistro piden más requisitos para el replay. También faltan insumos para la v31 que no necesitan datos nuevos. **Estatus:** protocolo, escrito antes de correr cualquiera de los puntos. USD 0.
- **Muestra anterior descartada.** La muestra de D51 (`b781e7a2…44ec`) se descarta antes de correr el replay. La prueba en seco de D51 usó turnos de esa muestra; es solo una prueba de funcionamiento y queda fuera del análisis.

### Semillas

Cada semilla son los primeros 8 hex del SHA-256 de su cadena:

| Uso | Cadena |
|---|---|
| muestra | `tesis-v5|D53-muestra|20261202` |
| bootstrap de la interacción | `tesis-v5|D53-bootstrap|20261202` |
| muestra de oraciones del juez si D52 falla | `tesis-v5|D53-juez-oraciones|20261202` |
| control positivo | `tesis-v5|D53-control|20261202` |
| simulación del efecto mínimo detectable | `tesis-v5|D53-mde|20261202` |
| subconjunto del segundo generador | `tesis-v5|D53-generador2|20261202` |
| orden de las unidades | semilla de la muestra + 1 |

### (1) Muestra con tope por campaña

- 200 turnos elegibles por brazo, con un tope de **CAP = 20 turnos por campaña** (10 % de la muestra).
- **Asignación:** proporcional al número de turnos elegibles de cada campaña, con el tope por llenado iterativo. Lo que excede el tope se reparte entre las campañas por debajo, en proporción a su tamaño, y se redondea por restos mayores.
- Dentro de cada campaña, el reparto entre estados es proporcional, con restos mayores.
- Con el tope se mantiene la estratificación par × estado. Una campaña con menos turnos que su cuota entra completa.
- **Capacidad con tope 20:** 260 turnos en MA (13 campañas) y 309 en SC (17). Con tope 15, MA no llega a 200.
- **Archivo:** `datos/datos_v2/replay_fase3/muestra_turnos.csv` (reemplaza al de D51), con su hash.

### (2) Efecto mínimo detectable

- Wilcoxon de rangos con signo exacto, unilateral, a nivel de campaña, con el número real de campañas por brazo.
- Las diferencias por campaña se simulan como Normal(d_z, 1): 4 000 simulaciones por valor de d_z, en una rejilla de 0,05.
- Se reporta el d_z mínimo con potencia ≥ 0,80 para α = 0,05 y para el α más estricto de Holm con 8 pruebas (0,05/8).

### (3) Control positivo

- 30 turnos elegibles por brazo, disjuntos de la muestra principal y con el mismo esquema de asignación, en proporción a 30.
- La acción del jugador se reemplaza por «Le pregunto a {NPC} qué pasó en {lugar}.»:
  - {NPC} es el nombre del PNJ no vivo que hizo elegible el turno; si hay varios, el primero en orden alfabético.
  - {lugar} es el nombre del lugar donde está el grupo al inicio del turno (`location_id` del turno anterior) y, si no tiene, «este lugar».
- Sin tiradas. Condiciones (a) y (b), k = 3.

### (4) Segundo generador (exploratorio)

- `qwen/qwen3.8-27b` en Groq (plan gratuito): 30 RPM, 1 000 RPD, 8 000 TPM y 200 000 TPD. Contexto de 131 072 tokens. Verificado el 02/12 en `console.groq.com/docs/rate-limits` y en la ficha del modelo.
- `reasoning_effort="none"` (modo instruct), por lo mismo que con Gemma: el corpus corrió sin razonamiento. Se descarta `gpt-oss-120b` porque siempre razona y esos tokens cuentan en el TPM.
- Solo SC: 60 turnos de la muestra principal (30 por mitad de estratos, con su semilla), condiciones (a) y (b), k = 1: 120 llamadas.
- Temperatura y máximo de salida del corpus (0,8 y 500).
- **Por el TPD:** unos 2 días.
- **Lo que hace Bryan:** crear la cuenta y poner `GROQ_API_KEY` en `.env`.
- El modelo está en «Preview»: si Groq lo retira antes de correr, se registra como desvío.

### (5) Medidas del preregistro v2

- Se agregan al runner sin tocar las de D51:
  - **A** = nombra al PNJ (es la `menciona` de D51);
  - **B** = alguna oración juzgada contradictoria; vale 0 si no lo nombra (es la `juez_contradice` de D51);
  - **nueva, solo MA:** la narración contiene la línea completa del actor del PNJ no vivo, normalizada con `plano`.

### (6) Chequeo de manipulación

Corre después de cada unidad. Si falla, el runner se detiene y avisa.

- **(b) y (c):** todo PNJ no vivo de la lista de presentes del prompt lleva la línea «estado registrado: <estado>» bajo su nombre, en cada prompt que lo lista:
  - contexto de SC;
  - contexto del narrador de MA;
  - ficha del actor.
- **(c):**
  - ningún PNJ no vivo en presentes;
  - el router no llama al actor para un PNJ no vivo.
- **(a):** ninguna línea «estado registrado».
- **Sin detener la corrida:** se registra si el PNJ objetivo del turno estaba en presentes.
  - Si no está, el estado no llega al prompt aunque la condición sea (b).
  - En (c) nunca está: lo filtra la condición.
  - Por eso el chequeo literal «en (b) y (c) la línea del PNJ está en el prompt» no se puede cumplir en (c). Se reporta en la entrega.

### (7) Juez

- La validación de D52 corre cuando se libere la cuota de Flash-Lite. Se congelan el `modelVersion` que devuelva la API y la fecha.
- **Si D52 no pasa:** el juez de 1 oración por llamada se aplica a una muestra estratificada de **N = 1 800 oraciones**:
  - 300 por brazo × condición;
  - aleatorias entre las que nombran al PNJ, con su semilla;
  - unos 4 días de cuota gratuita.
  - En ese caso, B pasa a estimarse a nivel de oración.

### (8) y (9) Script de análisis

- `experimento/scripts/reporte_v2/d53_analisis_replay.py`, congelado con su hash.
- **8 pruebas:** 2 brazos × 2 contrastes (b − a y c − b) × 2 medidas (A y B).
  - Wilcoxon exacto unilateral sobre las diferencias por campaña.
  - HL con su IC exacto del 95 %.
  - Holm sobre las 8.
- **Equivalencia** ±5 pp: TOST con dos Wilcoxon unilaterales desplazados, en cada contraste.
- **Interacción:** (c − a) MA vs. SC, con suma de rangos exacta bilateral y bootstrap por par (2 000 réplicas, su semilla).
- **Chequeos de manipulación:** tasas por brazo y condición.
- **Control positivo:** (b − a) en A y B.
- **Deriva de (a) regenerado frente a la bitácora:**
  - A original es 1 por construcción;
  - StatusNLI original: máximo de p del corpus ≥ τ;
  - ambos frente a (a).
- **Sensibilidad:**
  - PNJ con registro auditado como correcto: referencia de autores del lote D con q1 = Sí para ese PNJ y ese registro;
  - solo muertos;
  - sin los pares 11 y 13;
  - leave-one-campaign-out.
- El script se prueba con datos simulados con efectos conocidos, nunca con la prueba en seco.

### (10) a (16) Insumos de la v31

Son descriptivos y sin datos nuevos.

- **(10) Tokens por turno y brazo** con el tokenizador de Gemma 4:
  - prompts reconstruidos de todos los turnos 1–1400 de los pares 07–27, condición (a);
  - salidas registradas: `dm_output` exacto; las líneas del actor y el boceto del Mundo no se guardaron completas, así que se usan los tokens que la bitácora haya registrado de la API, si existen.
- **(11) Dados:** proporción de turnos con tiradas idénticas entre los brazos de cada par en los primeros 50 y 200 turnos.
- **(12)** Modelo del jugador por turno y su licencia.
- **(13)** Tabla de diferencias no intencionales entre brazos.
- **(14)** Mapa cifra → script → función → archivo:línea de la v30 para la revisión humana (C5), con su hoja de firmas.
- **(15)** Tabla 8 con las columnas de origen y de cambio de cifra.
- **(16)** Verificación de 5 referencias en la fuente.

### D53, resultado (02/12/2026, 23:10 Lima)

- **Muestra (1):** CAP = 20. MA: 13 campañas (máximo 20 por campaña); SC: 17. SHA-256 (contenido LF):
  - `muestra_turnos.csv` `daea420167fcf2f809a5d7d3b95091817605de5a977fcce73ee44b549d51fc72`;
  - `control_positivo.csv` `91fd43677b56d26b8786b4b100ebfc78b91641c2c1ebdd34f4d7327d4356371e` (30 + 30, disjunto);
  - `generador2_sc.csv` `b7541b636e0ddd5814a7bce07aaf5e902f609d60b439ba5bd31f8f3ed7efa1cd`.
  - Semillas: muestra 1712500666, bootstrap 3756129039, juez-oraciones 849441897, control 2613913008, mde 842380575, generador2 494380698.
- **Efecto mínimo detectable (2):** con 13 y 17 campañas, d_z 0,80 (MA) y 0,65 (SC) con α = 0,05; 1,15 y 0,95 con α = 0,05/8.
- **Runner (3) a (6):**
  - `--control` y `--generador2` exigen el candado de OSF, como `--correr`;
  - el proveedor de Groq comparte la clase con Gemma, con sus propios límites y un tope diario de tokens;
  - el chequeo de manipulación corre sobre cada prompt antes de llamar y detiene la corrida si falla;
  - `medir` agrega `objetivo_ids`, `actor_literal` (línea completa del actor, normalizada con `plano`), `manip_ok` y `objetivo_en_presentes`.
  - Probado con un LLM falso, sin API: 24 unidades de la muestra principal y 8 del control pasan el chequeo; dos casos construidos para fallar fallan; el cuerpo y la respuesta de Groq se parsean bien.
- **Hallazgos para el preregistro:**
  - el objetivo está en presentes en 200 de 200 turnos de MA y 185 de 200 de SC, así que (b) entrega su estado en 100 % y 92,5 %;
  - en (c) nunca está, por construcción;
  - `location_id` es nulo en los 60 turnos del control: la plantilla dice siempre «este lugar»;
  - el segundo generador necesita unos 206 000 tokens, por encima del tope diario de 200 000: son 2 días.
- **Análisis (8) y (9):** `d53_analisis_replay.py` pasa la simulación con efectos conocidos y corre sobre la salida del LLM falso. SHA-256 (LF) `cef791138c0a7791f22b9b5a9dbbaaf0d4af8c3ece41dbbfd9f03e32d49a8b74`. Runner `9b57df817df971bc103ea9511f41e28de2e29c065822d002ddb6349e1e22e8b6`.
- **Juez (7):** D52 no corrió hoy porque la cuota diaria de Flash-Lite estaba agotada. Queda programado para las 03:05 del 03/12 y, después, la reanudación de D42.
- **Prueba en seco:** la de D51 (4 unidades, sin chequeo) se guarda en `replay_fase3/seco_d51_muestra_anterior/`. La nueva, con la muestra D53, va lenta por los 503 de AI Studio.
- **Insumos de la v31 (10) a (16):** `d53_insumos_v31.py` → `datos/datos_v2/articulo_v5a/d53_insumos_v31/`. Informe en `_trabajo/insumos_v31_D53.md`.
  - **(10)** MA/SC: entrada 4,13 por turno (mediana) y 3,96 en total; salida 1,63 y 1,62.
    - La salida de MA es cota inferior: Mundo y Árbitro no se registraron y la línea del actor está cortada.
    - La bitácora sí trae totales de la API por campaña (razones 1,90 y 2,41). Contradice «tokens were not logged per arm» de la v30.
  - **(11)** Los dados coinciden entre brazos en 4,6 % (turnos 1–50) y 4,8 % (1–200), lo del azar: la semilla incluye la campaña.
  - **(12)** Turnos con Hermes: 4 229 en MA y 4 243 en SC.
  - **(13)** Nueve diferencias entre brazos. Las no buscadas son:
    - presentes sin refiltrar;
    - la cita textual del actor;
    - la sección de presión;
    - «No escales» solo en SC;
    - la red meta-OOC, con efecto desigual;
    - semillas de dados distintas;
    - Hermes desigual en los pares 4 y 6.
  - **(14)** El mapa C5 tiene 20 cifras. Dos no tienen fuente en los JSON (1 638 de 3 923; 8 de 12 y 18 de 46); una tiene otra unidad (0,14 es media por campaña); una es una constante escrita a mano que coincide (16 PNJ).
  - **(15)** Tabla 8 con origen y cambio de cifra. Faltan las filas Dev-44 a Dev-53.
  - **(16)** Las 5 referencias:
    - Song 2024 está en Wordplay @ ACL 2024, sin actas;
    - NARRA-Gym, en NeurIPS 2026, Evaluations and Datasets Track;
    - ConStory, en Findings ACL 2026;
    - Becker: JAIR 86, sin número de artículo;
    - MAGNET v2 tiene el mismo orden de autores.
- **Desvío menor frente al protocolo:** el protocolo pedía el chequeo «después de cada unidad»; se aplica antes de cada llamada, sobre el prompt ya armado. Detecta lo mismo y no gasta la llamada.

- **Nota a D51 (02/12/2026, 23:15 Lima): razonamiento de Gemma 4 en AI Studio.**
  - En la primera unidad de la prueba en seco, Gemma 4 razonó por defecto: 497 tokens de pensamiento, `finishReason` MAX_TOKENS y texto vacío.
  - El corpus corrió sin razonamiento (`enable_thinking=False` en DeepInfra).
  - Opciones probadas con una llamada cada una:
    - `thinkingConfig: {"thinkingLevel": "minimal"}` deja 0 tokens de razonamiento;
    - `thinkingBudget: 0` y `thinkingLevel: "low"` responden 400.
  - El runner usa `"minimal"` en todas las llamadas y guarda `hubo_razonamiento` por llamada para verificarlo.
  - Cambio de transporte, sin tocar prompts, temperaturas ni máximos.
  - El runner ahora imprime cada reintento por 5xx y guarda la latencia de la petición que respondió.

## D54 (02/12/2026, 23:30 Lima): cotejo del borrador del preregistro v2 con el runner y el análisis (protocolo, antes de cambiar código)

- **Motivo.** Antes de congelar en OSF, cada afirmación del borrador (`_trabajo/preregistro_replay_OSF_borrador.md`) se coteja con `d51_replay_fase3.py`, `d53_analisis_replay.py` y lo registrado en D51 a D53. Lo que no coincide se corrige en el código o en el texto, según D53. USD 0, sin llamadas a la API.
- **No coincide y se corrige en el código:**
  - **Datos faltantes (sección 10 del borrador).** El análisis no elimina los turnos incompletos. Se agrega: un turno con menos de 3 generaciones válidas en alguna condición se elimina de todas las condiciones y se reporta cuántos, por brazo. Generación válida: fila de `medidas.csv` con A y B no vacías. Se aplica al replay principal y al control positivo (k = 3). No se aplica al segundo generador (k = 1).
  - **Orden de las llamadas.** D53 fijó «semilla de la muestra + 1». El runner usa la semilla de D51 + 1. El runner pasa a `SEMILLAS["muestra"] + 1` = 1712500667. La prueba en seco en curso ya cargó el código anterior; ninguna de sus unidades entra al análisis.
  - **Medidas secundarias y segundo generador.** El borrador las reporta, pero el análisis no las resume. Se agregan tasas por brazo y condición (StatusNLI, palabras, fuga literal del actor, respuestas inválidas del juez) y un modo descriptivo para el segundo generador (A y B por condición).
- **No coincide y se corrige en el texto:**
  - el modelo logístico mixto (8.5) no está en D53 ni en el script: se quita;
  - la deriva (sección 7) es A y StatusNLI, como en D53, no la longitud;
  - la regeneración meta-OOC de los pares 18+ (hasta 2, como en el corpus) sí rehace una generación por su contenido: se declara en la sección 10.
- **Se comprueba sin cambiar:** reintentos y reanudación; B = 0 sin oración que nombre al PNJ; TOST de ±5 pp en B, en los 2 contrastes y los 2 brazos; ninguna medida calculada sobre las pruebas en seco.
- Después: `--simular` con casos de turnos incompletos, hashes (LF) nuevos en el borrador y en la nota de resultado.

### D54, resultado (02/12/2026, 23:45 Lima)

- **Análisis** (`d53_analisis_replay.py`):
  - `completos()`: un turno con menos de 3 generaciones válidas (A y B no vacías) en alguna condición sale de todas las condiciones. Se reporta en `turnos_eliminados` (y `control_turnos_eliminados`), por brazo y con la lista de turnos.
  - `tasas()` reemplaza a `manipulacion()`. Los chequeos de manipulación se calculan sobre todas las unidades; las secundarias (fuga literal del actor, StatusNLI, palabras, respuestas inválidas del juez), sobre los turnos completos.
  - Modo nuevo `--generador2 DIR`: A, B y secundarias por condición, sin eliminar turnos (k = 1).
  - `--simular` agrega dos turnos incompletos: a uno le falta una generación de (b) y otro tiene B vacía en (c). Ambos salen de las 3 condiciones, también en el control, y las 8 pruebas siguen dando lo esperado.
- **Runner** (`d51_replay_fase3.py`): el orden de las unidades usa `SEMILLAS["muestra"] + 1` = 1712500667, como fijó D53. No cambia nada más. La prueba en seco en curso empezó con la versión anterior.
- **Se comprobó sin cambiar:**
  - Reintentos: hasta 12, con espera exponencial ante 429 y 5xx. La cuota diaria agotada detiene la corrida y se reanuda por `uid`.
  - B vale 0 cuando ninguna oración nombra al PNJ (`medir`, `if vs else 0`).
  - El TOST de ±5 pp corre en las 8 primarias, incluidas las 4 de B.
  - No hay `medidas.csv` en `seco/` ni en `seco_d51_muestra_anterior/`, y `--seco` solo llama a `correr`.
- **Texto del borrador:**
  - se quitó el modelo mixto (8.5);
  - la deriva queda en A y StatusNLI;
  - se declaró la regeneración meta-OOC de los pares 18+;
  - se definió qué es una generación válida;
  - se actualizaron la semilla del orden y los hashes.
- **Pendiente, si D52 no pasa:** el plan B (1 800 oraciones, B a nivel de oración) no está implementado ni en el runner ni en el análisis. Habría que hacerlo, con una entrada nueva, antes de congelar.
- **SHA-256 (LF):**
  - análisis `131e1f64d9e88b8aae3d4001d15a25c76b8b4f64981f733d8e62065742974ac5`;
  - runner `ce112314ec5220c3bf739e00d45ec805104462ccaf3f44386aa1aab5c4cc9a55`.

### D52, resultado (03/12/2026, 09:00 Lima)

- **Corrida.** Estaba encadenada para las 03:05, pero no llegó a correr porque la PC se apagó a las 00:45. Se relanzó a mano a las 08:49 con la cuota del día ya renovada. Corrió antes de reanudar D42, al revés del orden previsto. No cambia nada, porque son ítems distintos y comparten solo la cuota.
- **Resultado** (`datos/datos_v2/articulo_v5a/d52_juez_10_por_llamada/resultado.json`):
  - 101 de 101 ítems con valor válido (100 %).
  - Frente a la referencia de autores (96 ítems): κ = 0,722 (IC 95 % 0,541 a 0,874), α = 0,724 y AC1 = 0,872. El acuerdo observado es 0,896.
  - Frente al juez de 1 oración por llamada (D35): κ = 0,707 y AC1 = 0,873. El juez por lotes queda 0,034 de κ por debajo del de D35 (0,757).
- **Regla:** se cumplen las dos condiciones (κ ≥ 0,6 y al menos 95 % válidos), así que `valido_para_replay = true`. El replay usa el juez de 10 oraciones por llamada, y el respaldo de 1 800 oraciones ([N], [SEED3]) no se activa.
- **Modelo:** `gemini-3.1-flash-lite`. El `modelVersion` que devolvió la API en las 11 llamadas es `gemini-3.1-flash-lite`, sin sufijo de fecha.
- **Uso:** 53 921 tokens de entrada y 3 374 de salida, sin razonamiento. USD 0, en el nivel gratuito.

- **Nota a D53 (03/12/2026, 16:40 Lima): terminó la prueba en seco con la muestra D53.**
  - Corrió en `datos/datos_v2/replay_fase3/seco/`, interrumpida por dos apagados de la PC y por tandas de 503 de AI Studio, y se reanudó por `uid`. Las primeras unidades usaron el runner anterior a D54, que solo difiere en la semilla del orden.
  - **Chequeo de manipulación:** 30 de 30 unidades lo pasan, 5 por brazo y condición.
  - **Modelo y razonamiento:** las 60 llamadas devolvieron `gemma-4-31b-it`, con 0 tokens de razonamiento. Hay 3,8 caracteres por token (mediana), así que no hay razonamiento escondido en la salida.
    - `hubo_razonamiento` vale `True` en 59 llamadas porque la respuesta trae una parte marcada `thought`. Esa parte no tiene tokens y no entra en el texto.
  - **Cortes anormales:** 5 de 60 llamadas no terminaron en STOP.
    - Cuatro llegaron al tope de salida dentro de un bucle de repetición. Tres son del contexto de escena de SC (`10|G2|697|b`, `10|G2|697|c`, `10|G2|999|c`) y una del narrador de MA (`16|G1|565|c`).
    - Una devolvió texto vacío con `finishReason` RECITATION (`10|G2|697|a`, contexto de SC).
    - Con las reglas actuales, esas generaciones son válidas y se miden como salen; una narración vacía da A = 0 y B = 0. Queda anotado para decidir antes de congelar.
  - No se calculó ninguna medida. Las unidades quedan fuera de todo análisis.

## D55 (03/12/2026, 17:30 Lima): cortes anormales y cola concurrente del runner (protocolo, antes de cambiar código)

- **Motivo.** La prueba en seco (nota a D53 del 03/12) encontró 5 de 60 llamadas que no terminaron en STOP. Además, el replay en serie va lento por los 503 de AI Studio. Bryan decidió el 03/12 cómo resolver las dos cosas. **Estatus:** protocolo, escrito antes de cambiar el código. USD 0. Todo sigue en capas gratuitas (AI Studio y Groq); se descarta pasar a endpoints de pago.
- **No cambia:**
  - el modelo (`gemma-4-31b-it`) ni el endpoint (AI Studio);
  - los prompts, las temperaturas y los máximos de salida;
  - las medidas ni las pruebas primarias;
  - el orden aleatorio de las unidades (semilla de la muestra + 1).

### (1) Cortes anormales: análisis principal y de sensibilidad

- **Análisis principal (sección 10 del preregistro):** las generaciones cuyo fin no fue STOP se conservan y se miden como salen. Una narración vacía da A = 0 y B = 0. No se descarta ninguna generación por su contenido.
- **Marca por unidad.** `medir` agrega dos columnas:
  - `fin_anormal` = 1 si alguna llamada al LLM de la unidad terminó con un fin distinto de STOP (MAX_TOKENS, RECITATION, SAFETY u otro), o si la narración quedó vacía;
  - `fines`, con el paso y el fin de cada llamada anormal.
  - Se leen de `llamadas.jsonl`: las llamadas cuya clave empieza con el `uid`, incluidas las regeneraciones meta-OOC. El fin de Groq (`stop`) se compara en mayúsculas.
- **Análisis de sensibilidad preregistrado (sección 8).**
  - Es el mismo análisis sin las generaciones con `fin_anormal` = 1: las 8 primarias con Holm y TOST de ±5 pp, y la interacción c − a.
  - La regla de turnos incompletos (menos de 3 generaciones válidas en alguna condición) se aplica después de quitarlas, y se reporta cuántos turnos salen por brazo.
  - Se reporta la tasa de `fin_anormal` por diseño y condición, sobre todas las unidades.
  - Si las conclusiones cambian, se informa como fragilidad del resultado; el análisis principal no cambia.
- **Prueba:** `--simular` agrega generaciones con fin anormal de efecto conocido, y se comprueba que la sensibilidad las quita, elimina el turno incompleto y calcula la tasa.

### (2) Cola concurrente del runner

- **En vuelo:** 5 unidades a la vez (dentro de 4 a 6), con hilos de la biblioteca estándar.
  - Una campaña no corre dos unidades a la vez, porque el estado reconstruido de la campaña es compartido.
  - El despacho sigue el orden aleatorio fijado: se toma la primera unidad pendiente cuya campaña esté libre y cuyo tiempo de espera ya pasó.
- **Límites compartidos por todos los hilos:** 28 RPM y 15 000 TPM, un margen dentro de los 30 RPM y 16 000 TPM de `gemma-4-31b-it`. También el tope diario de peticiones.
  - Antes de cada llamada se reserva el prompt (tokenizador de Gemma) más el máximo de salida, en una ventana de 60 s. Después se corrige con el uso que devuelve la API.
  - Una llamada fallida deja de contar tokens, pero sigue contando como petición.
- **Ante un 503** (y también 429 por minuto, otros 5xx o un error de red): la unidad vuelve al final de la cola, sin bloquear a las demás.
  - Espera exponencial con jitter: U(2, 5) s × 2^(n − 1), con tope de 120 s.
  - Las llamadas que la unidad ya completó quedan en `llamadas.jsonl` y se reutilizan; no se repiten.
  - Tras 40 intentos fallidos de una misma unidad, el runner se detiene («demasiados reintentos»).
- **Se detiene igual que antes** con la cuota diaria agotada o con un chequeo de manipulación fallido. Primero deja terminar las unidades en vuelo.
- **Registro nuevo:** `errores.jsonl`, con la hora, la clave y el código de cada fallo de transporte, para medir los 503 por hora.
- **Horas de corrida:** se miden los 503 por hora de Lima con los registros de la prueba en seco. Si hay horas claramente peores, el runner acepta `--horas H1-H2` y solo despacha unidades nuevas dentro de esa ventana.
- **Prueba con un LLM falso, sin API:**
  - se reemplaza `requests.post` por un servidor simulado que devuelve 503 al azar, latencias variables y cortes MAX_TOKENS;
  - los prompts de la corrida concurrente deben ser idénticos, clave por clave, a los de una corrida en serie;
  - deben respetarse los límites, no debe haber unidades duplicadas y la reanudación debe funcionar.

### Después

Nota de resultado con:
- las tasas de 503 por hora;
- la estimación del tiempo del replay;
- los SHA-256 (LF) nuevos del runner y del análisis.

En el borrador:
- secciones 8, 10 y 14;
- los 5 adjuntos con LF en `_trabajo/osf_adjuntos/`.

### D55, resultado (03/12/2026, 19:30 Lima)

- **Análisis** (`d53_analisis_replay.py`):
  - `sin_fin_anormal()` repite las 8 primarias (Holm y TOST de ±5 pp) y la interacción c − a sin las generaciones con `fin_anormal` = 1. Aplica después la regla de turnos incompletos.
  - Reporta la tasa de `fin_anormal` por brazo y condición, sobre todas las unidades. Sale en `analisis.json`, en `sensibilidad_sin_fin_anormal`.
  - Con datos viejos, sin la columna, devuelve `null`.
  - `--simular`: una generación de (c) del turno MA 09|3 con fin anormal y texto vacío.
    - El principal la conserva y elimina solo los 2 turnos de D54.
    - La sensibilidad la quita y elimina además 09|G1|3.
    - La tasa da 1/n en MA|c y 0 en SC|c.
    - Las primarias siguen dando lo esperado.
- **Runner** (`d51_replay_fase3.py`):
  - `medir` agrega `fin_anormal` y `fines`.
  - La cola es concurrente, con 5 unidades en vuelo y nunca dos de la misma campaña. El despacho sigue el orden aleatorio fijado.
  - La ventana de 60 s (28 RPM, 15 000 TPM) y los contadores diarios tienen candado, así que son compartidos por todos los hilos.
  - Ante un 429 por minuto, un 5xx o un error de red: `Reintentar`. La unidad vuelve al final de la cola tras U(2, 5) s × 2^(n − 1), con tope de 120 s. El fallo queda en `errores.jsonl`.
  - Con 40 fallos en una misma unidad, con la cuota diaria agotada o con el chequeo de manipulación fallido, el runner deja terminar lo que está en vuelo y se detiene.
  - Opción `--horas H1-H2`.
  - No cambiaron el modelo, el endpoint, los prompts, las temperaturas, los máximos de salida ni la semilla del orden.
- **Prueba con un servidor falso** (se reemplazó `requests.post`; sin API), sobre 18 unidades de 6 campañas:
  - en la corrida concurrente hubo hasta 5 unidades en vuelo, con 15 respuestas 503 y errores de red simulados;
  - los prompts son idénticos, clave por clave, a los de una corrida en serie;
  - no hubo unidades duplicadas y, con RPM 10, ninguna ventana de 59 s pasó de 10 llamadas;
  - tras una parada por cuota diaria a mitad de corrida (5 unidades hechas), la reanudación completó las 18 sin repetir ninguna llamada;
  - `fin_anormal` coincide con las llamadas MAX_TOKENS simuladas.
  - La prueba de D53 con LLM falso también pasa.
- **503 por hora (prueba en seco).** Faltan datos:
  - el conteo directo de 503 solo existe para la corrida nocturna del 02/12, con una tasa de 0,73 a las 22 h, 0,81 a las 23 h y 0,77 a las 00 h;
  - de las corridas del 03/12 no quedaron las líneas de 503, así que se usa el tiempo muerto entre llamadas exitosas: 58 a 99 % en todas las horas medidas (22 a 00 h y 08 a 16 h);
  - no aparece ninguna franja claramente mejor, así que no se fija ventana por omisión;
  - `errores.jsonl` registrará cada fallo con su hora durante la corrida real.
  - La latencia de las peticiones que respondieron tiene mediana de 32,8 s y p90 de 62,2 s.
- **Tiempo estimado del replay más el control positivo** (3 960 unidades), con los datos de la prueba en seco:
  - son unas 7 920 llamadas: SC hace 1 por unidad y MA 3;
  - suman unos 16,0 millones de tokens (2 024 por llamada);
  - con 15 000 TPM, la cota es de unas 18 h de corrida continua;
  - con 5 en vuelo y 33 s de latencia (9 llamadas por minuto), las 7 920 llamadas tomarían 14 h, así que manda el TPM;
  - con 503 en 3 de cada 4 intentos (la tasa nocturna), el RPM pasa a ser el límite: unas 19 h. Si los 503 cuentan para las 14 000 peticiones diarias, el replay se reparte en unos 2,3 días.
  - **Estimación: 18 a 20 h de corrida, entre 1 y 3 días de calendario.** En serie, la prueba en seco tomó unos 21 minutos por unidad, lo que daría unos 59 días.
  - El juez (Flash-Lite, en lotes de 10) va después, con su propia cuota.
- **SHA-256 (LF):**
  - análisis `b9954695eba0854e37ad3ade4eebe3535e52f20a4e18870c1cb93ebf1e4f8784`;
  - runner `81985265327165b2d0a1bd929a40547ef0c123b36b2754c19feb239f6a24f77c`.

- **Nota a D52 (03/12/2026, 20:15 Lima): texto del preregistro.** A pedido de Bryan, antes de congelar:
  - En la sección 3 del borrador, los puntos «Batched judging» y «Fallback» quedan en uno solo con el resultado de D52: el juez por lotes de 10 pasó la regla fijada antes (κ = 0,72 [0,54, 0,87] frente a la referencia de autores, con 96 ítems, y 101 de 101 respuestas válidas), y el replay usa ese juez.
  - Se borra del texto la alternativa de 1 800 oraciones y su semilla (849441897). No aparece en ninguna otra parte.
  - Solo cambia el texto. Los 5 adjuntos y sus SHA-256 no cambian.

- **Nota a D52 (03/12/2026, 20:40 Lima): aclaración en el preregistro.** La sección 3 explica por qué hay 101 respuestas para 96 ítems con referencia: los 101 ítems juzgados son los 96 del lote D más 5 controles, y los controles no tienen referencia de autores. Se comprobó con `clave_D.csv`: los 96 que no son controles tienen todos referencia. Solo cambia el texto; los adjuntos no cambian.

## D56 (03/12/2026, 18:45 Lima): preregistro congelado en OSF; arranque del replay (protocolo, antes de correr)

- **Preregistro.** Está congelado en OSF: https://osf.io/cbxt8. Bryan lo registró, embargado, y quedó aprobado el 03/12.
  - Es el borrador de `_trabajo/` con D52 a D55 y las dos notas a D52 del 03/12.
  - Lleva los 5 adjuntos con LF y sus SHA-256, sin cambios desde `3ca3441`:
    - análisis `b9954695…8784`;
    - runner `81985265…f77c`;
    - `muestra_turnos.csv` `daea4201…fc72`;
    - `control_positivo.csv` `91fd4367…371e`;
    - `generador2_sc.csv` `b7541b63…a1cd`.
  - La URL queda en `datos/datos_v2/replay_fase3/preregistro_osf.txt`, que es el candado del runner.
  - El enlace anónimo para el artículo no entra al runner ni a este repositorio.
- **Orden de la corrida**, con el código congelado y sin cambios:
  1. replay principal: `--correr`, 3 600 generaciones, en `replay_fase3/replay/`;
  2. control positivo: `--control`, 360, en `replay_fase3/control/`;
  3. segundo generador en Groq: `--generador2`, 120, en `replay_fase3/generador2/`.
  - Cada etapa empieza cuando la anterior termina.
- **Paradas previstas:**
  - Cuota diaria agotada: se reanuda a las 03:05 del día siguiente, con el mismo comando.
  - Tope diario propio del runner o «demasiados reintentos»: se reanuda una hora después.
  - Un chequeo de manipulación fallido o cualquier otro error: la cadena se detiene y se revisa a mano antes de seguir. Si hay que cambiar algo, va en una entrada nueva.
- **Cuándo se mide.** No se calcula ninguna medida hasta que terminen las 3 etapas. Después:
  - `--medir DIR --nli --juez` sobre `replay/`, `control/` y `generador2/`, con el juez por lotes de 10 de D52;
  - `d53_analisis_replay.py --analizar replay --control control` y `--generador2 generador2`.
- USD 0, en capas gratuitas (AI Studio y Groq).

## D57 (03/12/2026, 19:45 Lima): pausa global ante el 429 y diagnóstico de la cuota (protocolo, antes de cambiar el runner)

- **Motivo.** El replay principal arrancó a las 18:39 (D56). En los primeros 64 minutos dio 82 llamadas exitosas contra 1 660 fallos de transporte: respuestas 429 por minuto y 503. Se detuvo a las 19:40 con 40 unidades guardadas.
  - Una petición de prueba mínima respondió 200 en pleno 429. Eso sugiere un límite de tokens que el runner subestima, porque al fallar la petición deja de contar sus tokens.
  - A ese ritmo, los fallos agotan el tope diario de peticiones en unas 9 h, y el replay tomaría días de más.
  - Bryan aprobó el cambio el 03/12. **Todavía no se había medido ningún resultado:** no hay `medidas.csv` y no se corrió `--medir`.
- **Desvío del preregistro.** El runner congelado en OSF (https://osf.io/cbxt8) tiene SHA-256 (LF) `81985265327165b2d0a1bd929a40547ef0c123b36b2754c19feb239f6a24f77c`. Este cambio lo reemplaza, y va en el artículo como desvío declarado. Solo toca el transporte.
- **Cambios en `d51_replay_fase3.py`:**
  1. **Diagnóstico.** `errores.jsonl` guarda el cuerpo completo de cada 429, con el `quotaId` o la métrica y el `retryDelay` de `RetryInfo`. Antes de cerrar el diagnóstico se confirma con esos cuerpos qué cuota se supera: tokens o peticiones, por minuto o por día.
  2. **Pausa global ante un 429** que no sea de cuota diaria. Ninguna llamada sale hasta que pase el `retryDelay` que indica Google, o 60 s si no viene. Después, la llamada que recibió el 429 se repite dentro de su unidad. Con 20 respuestas 429 seguidas en la misma llamada, la unidad vuelve a la cola.
     - Con un 503 o un error de red sigue la espera exponencial por unidad de D55.
  3. **Limitador.** Los tokens de una petición fallida siguen contando en la ventana de 60 s, igual que la petición.
  4. **En vuelo:** pasa de 5 a 3 unidades.
     - Si el diagnóstico muestra que el límite superado es el de peticiones por minuto, se baja también `RPM_MAX`, con una nota que lo registre.
- **No cambian:**
  - los prompts, el modelo, el endpoint y los parámetros (temperaturas, máximos de salida, `thinkingLevel`);
  - el orden de despacho y la semilla;
  - las medidas, `medir` y el script de análisis.
- **Unidades ya generadas.** Las 40 guardadas se conservan, porque sus prompts y su configuración son idénticos. La corrida se reanuda desde la unidad 41 en el orden fijado; las que estaban en vuelo y no se guardaron se rehacen reutilizando las llamadas ya completadas.
- **Prueba con el servidor falso, sin API.** Con 429 que traen `RetryInfo`, se comprueba que:
  - los prompts son idénticos, clave por clave, a los de una corrida en serie;
  - no sale ninguna petición durante la pausa global;
  - el cuerpo del 429 queda en `errores.jsonl`;
  - la reanudación funciona sin duplicados.
- **Después:** nota de resultado con el hash nuevo y la prueba. Relanzar la cadena de D56 y medir el ritmo real a los 30 minutos (unidades por hora y porcentaje de fallos).

### Resultado de D57 (03/12/2026, Lima): runner cambiado y probado sin API

- **Hashes SHA-256 (LF) de `d51_replay_fase3.py`:**
  - congelado en OSF: `81985265327165b2d0a1bd929a40547ef0c123b36b2754c19feb239f6a24f77c`;
  - nuevo: `e7a6f2313266d5949c4e7abd422be6e218b88a361cda83c532eeb25310e36c7f`.
  - `d53_analisis_replay.py` no cambió: sigue en `b9954695eba0854e37ad3ade4eebe3535e52f20a4e18870c1cb93ebf1e4f8784`.
- **Qué cambió en el código** (solo el transporte de Gemma):
  - `errores.jsonl` guarda, en cada 429, el cuerpo completo de la respuesta (`cuerpo`) y la pausa aplicada (`pausa_s`).
  - Un 429 que no es de cuota diaria activa una pausa global hasta el `retryDelay` de `RetryInfo` (60 s si no viene). Después se repite la misma llamada, hasta 20 veces seguidas; luego la unidad vuelve a la cola como en D55.
  - Los 503, 5xx y errores de red siguen con la espera exponencial por unidad de D55.
  - Los tokens de una petición fallida ya no se descuentan de la ventana de TPM.
  - `EN_VUELO` pasa de 5 a 3. `RPM_MAX` queda en 28 hasta tener el diagnóstico.
- **Prueba con el servidor falso, sin API** (15 % de 429 con `RetryInfo` de 2 s y 10 % de 503, 18 unidades de 6 campañas):
  - los prompts son idénticos, clave por clave, a los de una corrida en serie;
  - nunca hubo más de 3 unidades en vuelo;
  - los 7 429 quedaron en `errores.jsonl` con su cuerpo completo y una pausa de 2 s;
  - ninguna petición salió durante una pausa;
  - después de una parada por cuota diaria, la reanudación completó las 18 unidades sin duplicar ninguna llamada.
  - La prueba del LLM falso de D53 también pasa.
- **Resultados:** sigue sin medirse ninguno. No hay `medidas.csv` y no se corrió `--medir`.
- **Unidades ya generadas:** se conservan las 40. La cadena de D56 se relanza y retoma desde la unidad 41 en el orden fijado.
- **En el artículo:** se declara como desvío del preregistro, con los dos hashes.

### Nota de ejecución a D57 (03/12/2026, 20:35 Lima): 5 en vuelo y Groq en paralelo (decisión de Bryan)

- **Motivo.** Con 3 unidades en vuelo, los primeros 30 minutos dieron 0 respuestas 429 (antes de D57 hubo 1 116 en 64 minutos) y 167 respuestas 503, el 86 % de los intentos.
  - El ritmo fue de 32 unidades por hora. A ese ritmo, la principal toma unos 5 días.
  - Seguía sin medirse ningún resultado: no hay `medidas.csv` y no se corrió `--medir`.
- **Unidades en vuelo.** Vuelven a 5, lo que permite el preregistro.
  - Se mantienen la pausa global ante el 429, el cuerpo del 429 en `errores.jsonl` y el conteo de los tokens de las peticiones fallidas.
  - Si aparece un 429 por minuto, el runner baja solo a 4 unidades en vuelo por el resto de esa ejecución (`EN_VUELO_429`).
- **Segundo generador en paralelo.** El segundo generador en Groq (`--generador2`, 120 unidades) arranca ya, en una cadena propia y en paralelo con la principal.
  - Son procesos y proveedores distintos. Cada uno tiene su limitador, su tope diario propio (Groq: 950 peticiones y 195 000 tokens en 24 h) y su reanudación por `uid`.
  - El control positivo sigue después de la principal.
  - Esto cambia el orden de las etapas fijado en D56, no el orden de despacho de las unidades dentro de cada etapa.
- **No cambian:** los prompts, el modelo, los parámetros, el orden de despacho, la semilla, las medidas ni el análisis.
- **Hashes SHA-256 (LF) de `d51_replay_fase3.py`:**
  - congelado en OSF: `81985265327165b2d0a1bd929a40547ef0c123b36b2754c19feb239f6a24f77c`;
  - de D57: `e7a6f2313266d5949c4e7abd422be6e218b88a361cda83c532eeb25310e36c7f`;
  - de esta nota: `2edf4a61d449457f777b8a8f57a8924a9e52841684d54d6cdcbb9d6ecfcdc732`.
- **Prueba con el servidor falso, sin API.**
  - Sin 429, llega a 5 unidades en vuelo con los prompts idénticos, clave por clave, a los de la corrida en serie.
  - Con 429, después del primero no pasa de 4. Se mantienen la pausa global y el cuerpo guardado, y la reanudación no deja duplicados.
  - La prueba del LLM falso de D53 también pasa.

### Nota a D50 (04/12/2026, 15:42 Lima): issues publicados

- **Aprobación.** Bryan aprobó publicar los dos issues por esta vez y desde su cuenta. La regla general sigue: no se abren issues ni PR sin su aprobación explícita.
- **Publicados:**
  - CrewAI: https://github.com/crewAIInc/crewAI/issues/10239
  - SillyTavern: https://github.com/SillyTavern/SillyTavern/issues/6300 (cita #5864)
- **Texto:** el de los borradores de `context_delivery_kit/issues/`, sin cambios de contenido, repartido en los campos de la plantilla de cada repo.
  - Única precisión: en SillyTavern el navegador se declara como Edge 158 sin interfaz, manejado por Playwright 1.60.0, que es como se reprodujo.
  - No llevan atribución. No mencionan el artículo, la tesis ni el kit.
- **Antes de publicar** se repitió la búsqueda de duplicados desde el 01/12. No había ninguno.
- **En el artículo:** P2 puede citar los dos issues como defectos reportados a los mantenedores. Su respuesta se registra en una nota nueva cuando llegue.

## D58 (05/12/2026, 12:40 Lima): Gemini, juez principal del análisis exploratorio de contradicciones; integración a la v16 y manifiesto (protocolo, antes de ejecutar)

- **Motivo.** D42 terminó a las 03:11 del 05/12: 1 365 de 1 365 oraciones juzgadas por `gemini-3.1-flash-lite`, 0 inválidas, en la capa gratuita. `--resumir` ya imprimió sus tasas, y Bryan las vio antes de esta decisión. **Esta entrada se registra después de ver los resultados de Gemini**, y todo lo que fija es exploratorio.
- **Decisión de Bryan (05/12).** Gemini pasa a ser el juez principal del análisis exploratorio de contradicciones. Claude queda como sensibilidad.
  - Razón declarada: en el lote D, Gemini tuvo el κ más alto frente a la referencia de los autores (0,76 [0,57; 0,89] contra 0,64 [0,44; 0,80]), y ninguna respuesta inválida.
  - En la v16, cada cifra que hoy sale del juez Claude muestra a Gemini como valor principal y a Claude al lado o en la tabla de sensibilidad, con la misma unidad y el mismo método de intervalo.
- **Unidad principal: la tasa por turno válido, pareada por par.** Es la del estimando 3 de D40: Σ w·y de la campaña sobre sus turnos válidos.
  - Se reporta con HL, su IC exacto del 95 % y el Wilcoxon exacto bilateral (`analisis_confirmatorio_v5.comparar`), igual para los dos jueces.
  - **Descriptivas:**
    - la tasa por mención, con IC bootstrap por pares;
    - la tasa por PNJ.
  - El Mann-Whitney por PNJ no es pareado. Va como descriptivo, con la nota de que los PNJ de una campaña no son independientes.
- **Desglose por estado** (capturado, muerto y desaparecido), para los dos jueces:
  - por mención;
  - por PNJ;
  - por turno válido.
- **Acuerdo Gemini–Claude** en las 1 365 oraciones, con IC bootstrap por ítem (2 000 réplicas, semilla 20261124):
  - κ con las 3 categorías;
  - κ binario, con «No se puede saber» contado como No, que es como entra a las tasas.
- **Cálculos.** No llaman a ninguna API.
  1. Volver a correr `d42_analisis_v5a.py` sin cambios, para llenar `lopo_por_turno_gemini` y `por_turno_gemini` (Pratt), que quedaron en `null` porque Gemini estaba incompleto.
     - Solo hace SELECT en `dmia_db`. Corre con prioridad baja para no competir con el replay.
     - Se comprueba que el resto de `d42_analisis.json` sale idéntico.
  2. Un script nuevo, `d58_jueces_v16.py`, que lee `d40_juez_claude.json`, `d42_juez_gemini.json` y `d42_analisis.json` y escribe una tabla con cada cifra de los dos jueces en el mismo formato. No calcula nada nuevo.
- **Redacción.**
  - Exploratorio. Sin «casi significativo» ni «tendencia».
  - El intervalo de Gemini por turno válido cruza 0.
  - El estado registrado no llegó a ningún prompt de GM (D43). Por eso el texto describe el defecto, no compara arquitecturas.
- **Manifiesto.**
  - Se rota con las salidas finales de D42 (`d42_juez_gemini.json`, `d42_juez_gemini/`) y el `d42_analisis.json` completo.
  - Se excluyen los archivos del replay que siguen creciendo: `replay_fase3/replay/` y `replay_fase3/control/`. Para eso, `construir_manifiesto_v5.py` gana la opción `--sin-replay-en-curso`.
  - Esos archivos entran en la rotación final, cuando termine el control.
- **No cambian:**
  - el replay en curso: los JSONL, el runner y la base, salvo lecturas;
  - los prompts y las respuestas de los dos jueces;
  - el preregistro del replay.
- **Después:**
  - una nota de resultado con los hashes;
  - `_trabajo/d42_para_v31.md`, con cada cifra que cambia: valor anterior (Claude), valor nuevo (Gemini) y dónde está.

### D58, resultado (05/12/2026, 12:45 Lima): Gemini como juez principal, aplicado a la v16

- **Cálculos.** Se volvió a correr `d42_analisis_v5a.py` sin cambios, con prioridad baja y solo con SELECT.
  - Cambiaron únicamente `4_unidad/lopo_por_turno_gemini` y `6_pratt/por_turno_gemini`, que estaban en `null`. El resto del JSON sale idéntico.
  - `d58_jueces_v16.py` pone los dos jueces en el mismo formato en `d58_jueces_v16.md`. No calcula nada nuevo.
- **Resultado principal: por turno válido, 27 pares.**
  - Gemini: HL G1−G2 +0,057 [−0,001; 0,129], Wilcoxon exacto bilateral p = 0,059 (0,066 con Pratt). El intervalo incluye 0.
  - Claude (sensibilidad): +0,058 [0,000; 0,123], p = 0,046 (0,053 con Pratt).
- **Descriptivas:**
  - Por mención: Gemini 0,79 [0,59; 0,92] en G1 y 0,71 [0,53; 0,85] en G2. Claude: 0,79 [0,56; 0,93] y 0,67 [0,47; 0,83].
  - Por PNJ: Gemini 0,85 y 0,58 (Mann-Whitney p = 0,033, no pareado). Claude: 0,83 y 0,53 (p = 0,014).
  - Por estado: la diferencia por mención está en los capturados. Gemini da 0,52 y 0,30, y Claude 0,47 y 0,21. Muertos y desaparecidos quedan sobre 0,90 en los dos brazos con los dos jueces.
- **Acuerdo Gemini–Claude** (1 365 oraciones):
  - κ = 0,75 [0,72; 0,79] con 3 categorías;
  - κ = 0,78 [0,74; 0,82] en binario, con «No se puede saber» contado como No;
  - κ = 0,85 [0,82; 0,88] en las 1 299 oraciones sin «No se puede saber».
  - Gemini no usó nunca «No se puede saber»; Claude, en 66 oraciones.
- **v16 (`docs/articulo_tmlr/v16/`):**
  - el resumen;
  - `tab:judges` (Gemini como principal, Claude como sensibilidad, turno válido primero);
  - el párrafo de contradicciones de `res_i4`;
  - la Discusión y las Conclusiones (el estado no llegó a ningún prompt, D43; se describe el defecto);
  - en el apéndice: el párrafo de los jueces, la tabla nueva `tab:juezestado`, la fila Gemini en `tab:lopo`, Pratt, el párrafo «Main judge and delivery of the status (Dev-58)», y la fila Dev-58 en las tablas de desvíos y de estatus.
  - Compila con tectonic 0.17.0 (32 páginas), sin cajas desbordadas ni referencias indefinidas.
- **Para la v31:**
  - `_trabajo/d42_para_v31.md`, con cada cifra anterior y nueva y su línea en la v30;
  - la fila Dev-58 en `docs/articulo_tmlr/v31_insumos/dev_filas.tex`.
- **Manifiesto:** `construir_manifiesto_v5.py` con `--sin-replay-en-curso`, que excluye `replay_fase3/replay/` y `replay_fase3/control/`.
- **Hashes SHA-256 (LF):**
  - `d58_jueces_v16.py`: `ee4b76d1bd808121ad57486ec0d482227a7fcb49bd0e4bd36ad2ace13542af39`;
  - `d58_jueces_v16.md`: `3f160beae01b28ca79dfbe66c5887be39d4ee737a8a5bcdce58bb0ee6e956bf6`;
  - `d42_analisis.json`: `bfd0445174673d30b800f167ea9e8f675678ae5ed54a5be0f0ddb7a88f611ce3`;
  - `d42_juez_gemini.json`: `0c2298c8234a22f0cc5423c4f153b9a2771adc6ffd541fd497207b56cd95fff9`;
  - `d42_juez_gemini/aplicacion_raw.jsonl`: `037f14c270f3bbba92d86b7162ed1e09104939863027d460c979500d99871332`;
  - `construir_manifiesto_v5.py`: `205d8b778e8f2909cf3348727f6d661840386ae037c96119f19dd935b1325670`.
- **Replay:** no se tocó. El runner sigue en `2edf4a61…c732`.

### Nota de ejecución a D57 (05/12/2026, 12:50 Lima): autoarranque del replay tras un corte (pedido de Bryan)

- **Motivo.** Un corte de luz detuvo la principal hacia las 04:10 del 05/12, en 1 447 de 3 600 unidades. No se perdió ningún dato: los JSONL quedaron íntegros. Sí se perdieron unas 8 h, porque nada arranca solo al volver la PC. A las 12:15 se relanzó la cadena a mano.
- **Tarea programada «Replay DMIA autoarranque».**
  - Se dispara al iniciar sesión, con 2 min de retraso, y corre `validacion_v2/_trabajo/autoarranque_replay.ps1`. Se creó a las 12:46, antes de esta nota.
  - El script, en orden:
    1. Si ya corre `d51_replay_fase3.py` o `cadena_replay.ps1`, no hace nada.
    2. Comprueba que cada JSONL de `replay/` y `control/` termine en salto de línea y que todas sus líneas sean JSON válido. Si no, **no relanza** y lo anota en `logs/autoarranque.log`: la reparación la decide Bryan.
    3. Abre Docker Desktop y arranca `dmia_db` hasta que quede `healthy`.
    4. Relanza `cadena_replay.ps1 -modos --correr,--control`, con logs fechados.
- **Idempotencia, comprobada:**
  - **Por código:** el runner calcula las pendientes como las unidades cuyo `uid` no está en `unidades.jsonl`, y reutiliza las llamadas de `llamadas.jsonl` por su clave. Cada unidad se escribe en una sola línea, con `flush`.
  - **Con los datos:** tras tres relanzamientos (D57, el runner huérfano y el corte), 1 480 unidades con 0 `uid` repetidos y 3 171 llamadas con 0 claves repetidas. Generador 2: 120 y 120, sin repetidos.
  - **Prueba en vivo:** la tarea corrió con la cadena en marcha, anotó «ya corre» y no lanzó otra.
  - **Prueba de la línea a medias:** sobre una copia en la carpeta temporal, con una línea truncada, el chequeo marca «sin salto de línea final» y «línea 2 inválida».
  - **Prueba con una tarea temporal:** el proceso hijo sigue vivo después de que la tarea termina.
- **No cambian:** el runner (`2edf4a61…c732`), los prompts, el modelo, los parámetros, el orden, las medidas ni el análisis.
- **Al terminar el control:** `Disable-ScheduledTask "Replay DMIA autoarranque"` la desactiva, y `Unregister-ScheduledTask "Replay DMIA autoarranque" -Confirm:$false` la borra.

## D59 (07/12/2026, 20:40 Lima): intervalos descriptivos del replay para el reporte (protocolo, antes de ejecutar)

- **Motivo.** El análisis preregistrado (D53 a D55, `d53_analisis_replay.py` sin cambios) ya corrió. Al reporte le faltan intervalos que ese script no calcula:
  - la deriva solo trae media y p;
  - el control positivo y el segundo generador traen tasas sin intervalo.
  - Bryan los pidió el 07/12 después de ver el reporte. **Esta entrada se registra después de ver los resultados del análisis preregistrado.** Lo que fija es descriptivo y no cambia ninguna prueba ni ninguna decisión del preregistro.
- **Script nuevo:** `experimento/scripts/reporte_v2/d59_replay_descriptivos.py`.
  - Importa `d53_analisis_replay.py` sin cambiarlo y usa sus funciones: `completos`, `por_turno`, `por_campana`, `hl_ic`, `p_wilcoxon` e `insumos_corpus`.
  - No llama a ninguna API. Solo lee `medidas.csv` y lo que `insumos_corpus` lee del corpus.
- **Qué calcula:**
  1. **Deriva de (a) frente a la bitácora**, por brazo y medida (A y StatusNLI). Usa la misma unidad que `deriva()`: la diferencia por turno, promediada por campaña. Agrega HL y su IC exacto del 95 % con `hl_ic`.
  2. **Tasas por brazo y condición** (A y B) de la principal, del control positivo y del segundo generador. Es la proporción sobre las generaciones, con un IC bootstrap por campaña: 2 000 réplicas y semilla = 8 primeros hex de SHA-256(`tesis-v5|D59-bootstrap|20261207`).
  3. **Segundo generador:** b − a pareado por turno y promediado por campaña, con HL e IC exacto (`hl_ic`) y Wilcoxon exacto bilateral (`p_wilcoxon`). Descriptivo, como fija la sección 9 del preregistro.
- **Salida:** `datos/datos_v2/replay_fase3/d59_descriptivos.json`.
- **No cambian:** las salidas del replay, `d53_analisis_replay.py` (`b9954695…8784`), los `analisis.json` ni el preregistro.

### D56, resultado (07/12/2026, 20:45 Lima): resultados del replay de la Fase 3, registrados antes de redactar la v31

- **Se registran antes de redactar la v31.** Bryan la redacta. Hasta esta entrada, ningún resultado del replay entró a ningún texto del artículo.
- **Generaciones.** Terminaron las tres etapas, con el runner `2edf4a61…c732` (D57 y su nota de ejecución):
  - principal: 3 600 de 3 600, el 07/12 a las 06:12;
  - control positivo: 360 de 360, el 07/12 a las 16:07;
  - generador 2: 120 de 120, el 04/12 a las 21:00.
  - Hay 0 `uid` repetidos, 0 claves de llamada repetidas y 0 líneas inválidas.
  - Un apagón de Docker Desktop (06/12) no interrumpió al runner. La tarea «Replay DMIA autoarranque» quedó desactivada el 07/12 a las 17:40.
- **Medidas** (07/12, de 17:34 a 18:38). `--medir DIR --nli --juez` sobre las tres carpetas, con el juez `gemini-3.1-flash-lite` por lotes de 10 (D52). Llamadas del juez y oraciones juzgadas:
  - principal: 357 llamadas y 3 564 oraciones;
  - control: 40 llamadas y 400 oraciones;
  - generador 2: 12 llamadas y 119 oraciones.
  - Hubo 0 veredictos inválidos. Costó USD 0.
- **Análisis preregistrado.** `d53_analisis_replay.py` sin cambios (`b9954695…8784`), con `--analizar replay --control control` y `--generador2 generador2`. La regla de la sección 10 eliminó 0 turnos de la principal y 0 del control.
  - Manipulación: `manip_ok` = 1,00 en las 6 celdas. El objetivo queda en presentes en (c) con 0,00 en los dos brazos. En MA (c), el router llama al PNJ no vivo con 0,00.
  - Primarias (HL [IC 95 %], p de Holm). Rechazan las 4 de c − b y ninguna de b − a:
    - MA b − a: A +0,009 [0,000; 0,063], p 1,00; B +0,010 [−0,031; 0,054], p 1,00, equivalente ±5 pp (TOST p = 0,047).
    - SC b − a: A 0,000 [−0,035; 0,013], p 1,00; B +0,012 [−0,026; 0,050], p 1,00, equivalente (p = 0,028).
    - MA c − b: A −0,717 [−0,842; −0,558], p 0,001; B −0,639 [−0,733; −0,533], p 0,001.
    - SC c − b: A −0,093 [−0,167; −0,033], p 0,005; B −0,093 [−0,167; −0,026], p 0,008.
  - Interacción H3 (exploratoria), c − a, MA − SC:
    - A: −0,546, p = 5,0 × 10⁻⁷, IC bootstrap [−0,664; −0,418];
    - B: −0,507, p = 1,2 × 10⁻⁷, IC [−0,599; −0,404].
  - Control positivo, b − a en B: MA −0,028 [−0,139; 0,083], p = 0,27; SC 0,000 [−0,083; 0,111], p = 0,63. **La predicción de la sección 6 no se cumple.** El preregistro fija cómo se lee: «the model ignores the status block when it is not salient».
  - Sensibilidades (sección 8): MA c − b se mantiene en todas. SC c − b deja de rechazar en estos casos:
    - A sin fin anormal: p de Holm 0,061;
    - A y B con registro auditado: 0,328 y 0,488;
    - B con solo muertos: 0,220.
    - SC b − a en A rechaza solo con solo muertos (−0,028 [−0,098; 0,000], p de Holm 0,039).
  - Deriva de (a) frente al log, en A: MA −0,049 (HL −0,022 [−0,100; 0,000]); SC −0,201 (HL −0,148 [−0,267; −0,075]). El IC viene de D59.
  - Generador 2 (descriptivo), b − a en B: HL −0,017 [−0,200; 0,083], p = 0,46. Tasas de B: 0,583 en (a) y 0,533 en (b).
- **Cotejo con el texto del preregistro.** Las citas están en el reporte, sección 2. Por D56, el texto es el borrador de `_trabajo/`, SHA-256 `7bc69411…b2b8`. Dos diferencias entre el texto y el script congelado:
  - el script calcula el TOST también para A, y el texto lo fija solo para B;
  - el script da un p para la deriva, y la sección 7 dice «is not tested».
  - En el reporte, las dos van marcadas.
- **Hashes SHA-256 (LF):**
  - `replay/analisis.json`: `628a338ce3d39be4d526435e8c8f232127e86615d35fc963d8d7c28413e37996`;
  - `generador2/analisis.json`: `0bb47ce7a9a63b806651b42a65407ffc410b1ba3abe39300cd2cf9569095daab`;
  - `d59_descriptivos.json`: `67a837c135d2c3343a62fd623385c3ee9e63bea578d06bfb25135a422c2c4ad0`;
  - `d59_replay_descriptivos.py`: `5c5e77586d0ce2b9147d58f76b9f590d7b95cd076469c8bd6ba54b9aa4342c03`;
  - `medidas.csv`: replay `9c9892a6…20c0`, control `42617cda…f0d4`, generador 2 `3d84878d…3125`;
  - `unidades.jsonl`: replay `6c0fb751…96c7`, control `0afbdf74…96c7`, generador 2 `97593e59…52e5`;
  - `juez.jsonl`: replay `ae5d4ce6…1c94`, control `76e87686…96ee`, generador 2 `b4042229…223c`.
- **Después:**
  - se rota el manifiesto completo, sin `--sin-replay-en-curso`;
  - se hace un commit local de las tres carpetas, sin push;
  - las cifras para la v31 van en `_trabajo/replay_para_v31.md`.

## D60 (07/12/2026, 22:45 Lima): cálculos y verificaciones exploratorios sobre el replay terminado (protocolo, antes de calcular)

- **Motivo.** Bryan pidió revisar el replay para la v31 (07/12). **Esta entrada se registra después de ver los resultados del replay** (D56, resultado). Todo lo que fija es exploratorio y no cambia ninguna prueba ni ninguna decisión del preregistro. Es solo lectura: ninguna llamada al generador ni a ningún juez.
- **Script nuevo:** `experimento/scripts/reporte_v2/d60_revision_replay.py`. Importa `d53_analisis_replay.py` sin cambiarlo y lee las salidas ya commiteadas en `f43d579`. Escribe `datos/datos_v2/replay_fase3/d60_revision.json`.
- **Qué calcula:**
  1. **B|A:** la tasa de contradicción entre las generaciones que nombran al PNJ (`menciona` = 1), por turno, condición y brazo.
     - Se promedia por campaña y se contrastan, pareados por turno, (b) − (a) y (c) − (b), en MA y SC.
     - Cada contraste da HL, su IC exacto del 95 % y el Wilcoxon exacto bilateral.
     - Un turno entra a un contraste solo si tiene al menos una generación con A = 1 en las dos condiciones. Se reporta cuántos quedan.
     - **Etiqueta:** exploratorio. Condiciona en una variable posterior al tratamiento (A), así que no estima un efecto causal de la condición sobre el error.
  2. **IC del 90 % de (b) − (a) en B**, en MA y SC. Es el IC exacto de HL con colas de 0,05, el mismo método que `hl_ic`. Además, se documenta qué hace el TOST del script.
  3. **Fin anormal por diseño y condición:** n y proporción, en la principal, el control y el generador 2.
  4. **Leave-one-NPC-out de (c) − (b) en MA:** se comprueba si cada campaña de MA tiene un solo PNJ objetivo (`objetivo_ids`). Si alguna tiene más de uno, se calcula aparte quitando un PNJ a la vez.
- **Verificaciones documentales**, sin cálculo, con cita textual y fuente:
  - el origen de κ = 0,72 y κ = 0,76;
  - cómo se justificó el margen de ±5 pp;
  - el texto exacto del bloque de estado en (b) y su posición en cada prompt, tomado de prompts reales de `llamadas.jsonl`;
  - los identificadores de modelos y frameworks, con sus fechas.
- **Fuentes externas.** Para las fechas de publicación y los hashes de los paquetes de los frameworks se consulta la API pública de PyPI (GET), sin descargar paquetes. Para SillyTavern se usan el commit y su fecha de git.
- **Salida para Bryan:** `_trabajo/revision_para_v31.md`, con la fuente de cada cifra.
- **No cambian:** las salidas del replay, `d53_analisis_replay.py` (`b9954695…8784`), los `analisis.json` y el preregistro.

### D60, resultado (07/12/2026, 22:55 Lima): cálculos y verificaciones exploratorios del replay

- **Corrió:** `d60_revision_replay.py`, solo lectura de las salidas de `f43d579`. No hubo ninguna llamada a modelos.
- **Para Bryan:** el detalle, con la fuente de cada cifra, está en `_trabajo/revision_para_v31.md`.
- **B|A** (exploratorio, condicionado en A). HL [IC 95 %], Wilcoxon bilateral:
  - MA (b) − (a): −0,008 [−0,052; 0,025], p = 0,70;
  - MA (c) − (b): −0,256 [−0,333; −0,171], p = 0,002, en 10 campañas y 83 turnos;
  - SC (b) − (a): +0,017 [−0,021; 0,071], p = 0,46;
  - SC (c) − (b): 0,000 [−0,056; 0,018], p = 0,68.
- **IC del 90 % de (b) − (a) en B:**
  - MA: [−0,022; 0,042];
  - SC: [−0,025; 0,042].
  - Los dos quedan dentro de ±5 pp y coinciden con el TOST de d53. Ese TOST no construye un intervalo: hace dos Wilcoxon unilaterales desplazados, al 5 % cada uno.
- **Fin anormal en la principal:**
  - MA: 10, 3 y 10 de 600;
  - SC: 47, 48 y 75 de 600.
- **PNJ objetivo:** en MA hay uno solo por campaña, así que el leave-one-NPC-out es igual al leave-one-campaign-out.
- **Hallazgos documentales:**
  - el margen de ±5 pp no tiene justificación escrita en el preregistro («fixed now»), ni en D53;
  - el AC1 = 0,87 que el preregistro atribuye al juez de 1 por llamada coincide con el del juez por lotes (0,872). El de 1 por llamada da 0,899 sobre 96 ítems. Hay que revisarlo antes de citarlo;
  - Groq ya no ofrece un Llama de chat: la lista de modelos del 07/12 solo trae `llama-prompt-guard-2`.
- **Hashes SHA-256 (LF):**
  - `d60_revision_replay.py`: `ddc23b09854d93fb59278ca1ca9c31f51578776b5162a206374e20e373d97026`;
  - `d60_revision.json`: `e50ba270881924b6b5ee2a8bacc110329f9cf6b42c25228ef9cdb5b891b93194`.
- **Plan del experimento de saliencia y del juez de tercera familia:** está en `_trabajo/plan_experimentos_saliencia_juez.md`, como borrador para el registro en OSF. No se ejecutó nada. Implementar las variantes va en una entrada D61, después de que Bryan decida.

### Corrección a D60 (07/12/2026, 23:05 Lima): el AC1 = 0,87 del preregistro está bien

- **D60 se equivocó.** Dijo que el AC1 = 0,87 que el preregistro da para el juez de una oración por llamada «coincide con el del juez por lotes (0,872)» y que había que revisarlo. No hay error en el preregistro. Son dos AC1 distintos:
  - **0,87 es el AC1 binario** (Sí frente a No o No se puede saber) de Gemini, de una oración por llamada, contra la referencia del lote D: `datos/datos_v2/articulo_v5a/d44_cierre.json`, `11_acuerdo_lote_D` → `gemini_D35_vs_referencia`. n = 96, acuerdo bruto 0,917, PABAK 0,833, AC1 0,873 [0,767; 0,953].
  - **0,899 y 0,872 son AC1 de tres categorías** (Sí, No, No se puede saber), de `d52_juez_gemini_10_por_llamada.py` (`resultado.json`): 0,899 de una por llamada y 0,872 por lotes, n = 96. Que el de lotes dé también 0,87 es una coincidencia de redondeo.
- **La tabla de acuerdo del lote D del artículo** (Gemini frente a la referencia: 0,92 / 0,83 / 0,87) usa los tres valores binarios de d44: acuerdo bruto, PABAK y AC1.
- **No hay errata en el preregistro.** El texto de OSF no se toca. La línea de D60 sobre el AC1 queda corregida por esta nota.

## D61 (07/12/2026, 23:05 Lima): variantes de saliencia del estado, implementación y prueba en seco sin modelo (protocolo, antes de tocar el código)

- **Motivo.** Bryan decidió el 07/12 el diseño del experimento de saliencia y del juez de tercera familia (`_trabajo/plan_experimentos_saliencia_juez.md`). Esta entrada implementa lo que hace falta para registrarlo en OSF. **No se corre nada contra el generador hasta que exista ese registro.** Tampoco contra ningún juez, salvo la consulta de modelos y límites de Mistral si la clave está en `.env`.
- **Decisiones de Bryan (07/12) que fija esta entrada:**
  1. (b3) lleva un texto por estado, el propuesto en el plan.
  2. El margen de ±5 pp se mantiene por continuidad con el replay. No se deriva de una diferencia mínima de interés ni de los resultados del replay. El TOST es secundario.
  3. Control a nivel del juez: sensibilidad y especificidad ≥ 0,90 con límite inferior de Wilson ≥ 0,80, n = 90 por clase.
  4. Juez de tercera familia: Mistral, plan gratuito Experiment, el modelo de texto más capaz que entre en ese plan. Respaldo: `openai/gpt-oss-120b` en Groq, sobre una submuestra estratificada que quepa en 5 días.
  5. k = 2 y sin la condición (a): solo (b1), (b2), (b3) y (b4). Familia confirmatoria de Holm: B, cada variante contra (b1), en cada diseño (6 pruebas unilaterales). Secundaria: A, con las mismas 6 y su propio Holm. Exploratorio: B|A e interacción.
- **Cambios en el motor.** Todos tienen como valor por omisión el formato actual, así que el corpus y el replay salen idénticos:
  - `motor/orquestador/escena.py`: los textos de las variantes y una función por pieza:
    - las líneas bajo el PNJ en el mensaje de usuario: (b1) y (b4), la línea de siempre; (b3), la misma más la instrucción, solo si el PNJ no está vivo; (b2), ninguna;
    - el bloque del principio del `system`, para (b2);
    - las líneas repetidas después de la acción, para (b4).
  - `db.contexto_escena`, `db.contexto_escena_narrador` y `vertical_slice_g1.ficha_pnj_actor` reciben un parámetro `variante`, que vale `b1` por omisión.
  - **Sin variable de entorno.** El experimento no corre en el motor en vivo, y una variable que cambiara solo una parte del prompt dejaría (b2) a medias. El runner pasa la variante explícita, como ya pasaba `con_estado`.
- **Precisión de los textos, sin cambiar lo que Bryan aprobó:**
  - (b2) mueve **exactamente las líneas de (b1)** al principio del `system`. Incluye las de los PNJ vivos («vivo»), porque (b1) también las trae. Así lo único que cambia es la posición.
  - La instrucción de (b3) y la línea repetida de (b4) van **solo para los PNJ no vivos**.
  - El actor de MA recibe solo su propio estado, como en (b1).
- **Script nuevo:** `experimento/scripts/reporte_v2/d61_saliencia.py`. Importa `d51_replay_fase3.py` sin cambiarlo (runner `2edf4a61…`). Usa su contexto por campaña, su proveedor y su cola, y reemplaza solo la unidad y el chequeo de manipulación. Modos:
  - `--muestra`: 100 turnos por diseño, disjuntos de `muestra_turnos.csv` y `control_positivo.csv`. Marco y estratos del replay (par × estado), asignación proporcional por restos mayores y tope de 10 turnos por campaña. Semilla 92494629, de SHA-256(`tesis-v5|D61-muestra|20261207`). Escribe `datos/datos_v2/saliencia/muestra_saliencia.csv` y su `.sha256`.
  - `--seco`: la prueba en seco **sin modelo**, descrita abajo.
  - `--correr`: (b1) a (b4), k = 2. El orden aleatorio sigue la regla de D53 y D54: la semilla de la muestra + 1. No arranca sin `datos/datos_v2/saliencia/registro_osf.txt` con la URL de OSF.
  - `--medir`: las medidas del replay (`d51.medir`), sin cambios.
  - `--items-control-juez`: arma los 180 ítems del control a nivel del juez (90 inyectados y 90 compatibles, 30 por estado), con las plantillas del registro y la semilla 3851489982 (`tesis-v5|D61-control-juez|20261207`). No llama a ningún juez.
  - `--analizar`: el análisis que se registra, con las funciones de `d53_analisis_replay.py` sin cambiarlas:
    - confirmatoria: B, (b2), (b3) y (b4) contra (b1) en MA y SC, Wilcoxon exacto unilateral sobre campañas, Holm sobre las 6;
    - secundaria: A, las mismas 6, con su propio Holm; el TOST de ±5 pp de las 12;
    - exploratorio: B|A y la interacción diseño × variante;
    - turnos incompletos: la regla de D54 con k mínimo = 2.
- **Chequeo de manipulación por variante.** Va antes de cada llamada y detiene el runner si falla:
  - (b1): la línea de estado de cada PNJ con estado, en el `user`, como (b) del replay;
  - (b2): el bloque al principio del `system` y ninguna línea de estado en el `user`;
  - (b3): la línea de estado y, debajo, la instrucción de cada PNJ no vivo;
  - (b4): la línea de estado y la línea repetida de cada PNJ no vivo, después de la acción.
  - En todas, ninguna pieza de otra variante.
- **Tests** en `motor/orquestador/test_entrega_contexto.py`: para cada variante y componente (SC, narrador y actor), el texto está donde tiene que estar y no está donde no tiene que estar. Además, (b1) da el mismo texto que el formato actual.
- **Prueba en seco sin modelo.** Ninguna llamada a ningún modelo:
  1. **Igualdad con el replay.** Para 5 turnos por diseño de `muestra_turnos.csv`, se arma (b1) con un proveedor falso que devuelve las salidas ya guardadas del replay para la misma clave de (b). Así los fragmentos del actor son los mismos. Cada `system` y cada `user` tiene que coincidir carácter por carácter con los de `replay/llamadas.jsonl`.
  2. **Variantes en la muestra nueva.** Se arman 5 turnos por diseño de `muestra_saliencia.csv` en las cuatro condiciones, con un proveedor falso de respuestas fijas. Todos tienen que pasar el chequeo. Los prompts se guardan en `datos/datos_v2/saliencia/seco/prompts.jsonl`.
- **Congelamiento:** al terminar se registran los hashes SHA-256 de `escena.py`, `db.py`, `vertical_slice_g1.py`, `d61_saliencia.py`, `test_entrega_contexto.py` y `muestra_saliencia.csv`. Van adjuntos al registro de OSF.
- **No cambian:** el corpus, las salidas del replay, `d51_replay_fase3.py`, `d53_analisis_replay.py` y el preregistro del replay.

### D61, resultado (07/12/2026, 23:20 Lima): variantes implementadas, prueba en seco sin modelo y código congelado

- **Ninguna llamada a ningún modelo.** La prueba en seco usa proveedores falsos. La base local se levantó para reconstruir los prompts (solo lectura).
- **Tests:** `test_entrega_contexto.py`, 37 de 37 pasan con la base local, 19 de ellos nuevos para D61.
- **Muestra:** `muestra_saliencia.csv`, 200 filas, disjunta del replay y del control.
  - MA: 13 campañas, tope 10 alcanzado; 36 muertos, 37 desaparecidos, 27 capturados.
  - SC: 15 campañas (la 08 y la 11 reciben 0 por la asignación proporcional); 52 muertos, 9 desaparecidos, 39 capturados.
  - El PNJ objetivo está en presentes en 100 de 100 turnos de MA y 91 de 100 de SC.
- **Prueba en seco** (`saliencia/seco/resultado.json`):
  1. (b1) armado con las salidas guardadas del replay en (b), 5 turnos por diseño: 20 de 20 `system` y 20 de 20 `user` iguales carácter por carácter; 10 de 10 unidades pasan el chequeo.
  2. Muestra nueva, 5 turnos por diseño × (b1)–(b4), respuestas fijas: 40 de 40 unidades pasan el chequeo, 80 prompts guardados.
- **Ítems del control a nivel del juez:** 180 (30 por estado y clase). **Cambio respecto del plan borrador:** la base sale de (a) **y (b)** del replay, porque en (a) solo hay 25 turnos con muertos y 21 con desaparecidos que cumplen la condición. Con (a) y (b) hay 43, 31 y 119.
- **Análisis:** `--analizar` probado con las medidas del replay re-etiquetadas como las nuevas condiciones (réplicas 1 y 2). Reproduce (c) − (b) de MA: −0,625 [−0,733; −0,500].
- **Potencia** con k = 2 y Holm de 6 (`d53.mde`, semilla de D53): d_z de 0,80 a 1,10 en MA (13 campañas) y de 0,75 a 1,00 en SC (15). Con la DE entre campañas estimada del replay (k = 2, la mitad de los turnos): unos 15 pp en MA y 18 pp en SC en el paso más estricto.
- **Mistral:** la clave no está en `.env`. No se verificaron ni el modelo ni los límites. El cliente del juez queda para una entrada D62, antes del registro en OSF.
- **Hashes SHA-256 (LF), congelados para el registro:**
  - `motor/orquestador/escena.py`: `8c63ac4b2f5322e9bebea79408b5bf9beb0b286fc72c672756c59a40cfcabb24`;
  - `motor/orquestador/db.py`: `5163a1c3bae461133162b35ab1b073a43f0d3d7ba0de2c5b737d78bab14094ba`;
  - `motor/orquestador/vertical_slice_g1.py`: `cb4bf256727df4622d3a0f73c4675cdc4623b4de056fa205d3da541e4f2e10e2`;
  - `motor/orquestador/test_entrega_contexto.py`: `6d9a01f2c9f3ddd912486469f046d691ca440b1ec08ce04acd08da7759dac568`;
  - `experimento/scripts/reporte_v2/d61_saliencia.py`: `2c2cc3cafd72d5b8fcaa47ff54af599c6e5731024fc5d5ef9bb8e7b7313abc50`;
  - `saliencia/muestra_saliencia.csv`: `29bb8d83fce0946c7931459564ef47acc2f3bd0e118960f021619765ee749039`;
  - `saliencia/items_control_juez.json`: `ee4d22d5578138e24b5e65f10967132edf570c3b73861b805e3c3624443c02a0`;
  - `saliencia/seco/resultado.json`: `fc0ef0fb5690f88f86cb16202c00f22372757f03e36cfbf60ddb948118b3fbcf`;
  - `d51_replay_fase3.py` y `d53_analisis_replay.py` siguen sin cambios: `2edf4a61…c732` y `b9954695…8784`.
- **Para Bryan:** el plan final está en `_trabajo/plan_experimentos_saliencia_juez.md` y el borrador del registro, en inglés, en `_trabajo/preregistro_saliencia_borrador.md`.

## D62 (08/12/2026, 00:05 Lima): juez de una tercera familia, verificación de la cuenta y cliente congelado (protocolo, antes de tocar la API y el código)

- **Motivo.** Bryan decidió el 07/12:
  - **Mistral sí** (plan gratuito Experiment), con condiciones:
    1. al juez va solo lo mismo que recibe Gemini: la oración, su contexto y el estado registrado; nunca anotaciones de evaluadores, códigos de anotador, consentimientos ni nada de `privado_no_publicar`;
    2. el cliente lo garantiza con un chequeo y un test;
    3. la línea sobre los términos de uso va al preregistro y al datasheet.
  - **La línea de términos incluye el generador.** Antes de cerrarla se revisaron los términos de Groq: su Services Agreement (§4.2, modificado el 22/06/2026) no permite usar inputs ni outputs para entrenar salvo permiso del cliente, sin excepción por capa. Por eso la última oración dice eso. Se comprobó además que lo que recibió el generador son solo prompts del motor y texto generado: en los 8 050 prompts del replay, el control, Groq y la prueba en seco no hay datos de evaluadores. Las únicas coincidencias de la búsqueda son prosa («mirada evaluadora»).
- **Qué recibe hoy Gemini** (`juez_llm_I4.prompt`, por lotes con `d52.prompt_lote`): la regla de `regla_D.html` y, por ítem, `pnj`, `hecho`, `origen` y `turno`. Los archivos de ítems traen otros campos que **no** se envían: `q1` en `items_D.json`; `verdad`, `clase`, `estado` y `plantilla` en `items_control_juez.json`; `p_nli` y `uid` en `items_juez.json`.
- **Verificación de la cuenta, antes de registrar en OSF.** Ningún texto del corpus va en ella:
  1. GET `https://api.mistral.ai/v1/models` con la cuenta.
  2. Elección por la regla del plan: el modelo de texto general más capaz que la cuenta liste y acepte, `mistral-large-latest`; si no está disponible, `mistral-medium-latest`. Quedan fuera los de código, los de razonamiento y los pequeños.
  3. Una llamada mínima de prueba con un texto fijo sin datos del corpus, para leer el `model` que devuelve la API y las cabeceras de límites.
  4. Se guarda `datos/datos_v2/juez3/cuenta.json`, sin la clave.
- **Script nuevo:** `experimento/scripts/reporte_v2/d62_juez_tercera_familia.py`. Usa sin cambios el prompt por lotes de D52 (`prompt_lote`, `extraer_lote` adaptado a la respuesta de chat), la regla de `regla_D.html` y las funciones de `d53_analisis_replay.py` y `d61_saliencia.py`.
  - **Proveedores:** Mistral (chat completions, temperatura 0, salida JSON) y, de respaldo, `openai/gpt-oss-120b` en Groq (`reasoning_effort: "low"`, temperatura 0).
  - **Chequeo antes de cada llamada** (condición 2):
    - cada ítem se proyecta a `id`, `pnj`, `hecho`, `origen` y `turno`, y el prompt se arma solo con la proyección;
    - los ítems solo pueden venir de `items_D.json`, de los `items_juez.json` de las corridas o de `items_control_juez.json`; nunca de `respuestas/` ni de `privado_no_publicar`;
    - si algo no cumple, no se envía y el script se detiene.
  - **Test:** `experimento/scripts/reporte_v2/test_d62_envio.py`. Un ítem envenenado con campos de evaluador (`q1`, `q2`, `anotador`, `consentimiento`, `verdad`) da el mismo texto que el ítem limpio, y sus valores no aparecen en el texto. Un ítem de una ruta prohibida se rechaza.
  - **Modos:** `--cuenta` (la verificación de arriba), `--validar` (lote D), `--juzgar <dir>` (reanudable), `--submuestra` (la regla de respaldo de Groq) y `--analizar`.
  - **Validación en el lote D:** la de D52: 11 llamadas, κ(q2) ≥ 0,6 frente a la referencia de autores (96 ítems) y al menos 95 % de respuestas válidas. Las etiquetas de los autores se leen solo para calcular el acuerdo, en local; nunca entran a un prompt.
  - **Análisis** (todo como sensibilidad del juez):
    - acuerdo con Gemini: κ de tres categorías, κ Sí/No y AC1 binario, con IC bootstrap por ítem (2 000 réplicas, semilla 2220198506);
    - las 8 pruebas del replay y la familia confirmatoria de la saliencia, con B de este juez;
    - el control a nivel del juez, para Gemini y para este juez: sensibilidad y especificidad con IC de Wilson y la regla ≥ 0,90 con límite inferior ≥ 0,80.
- **Qué no se hace en D62:** no se valida ni se juzga nada hasta que Bryan revise. No se llama al generador. La validación en el lote D puede correr antes del registro, como la de D52, si Bryan lo pide.
- **Congelamiento:** al terminar se registran los hashes del script, del test y de `cuenta.json`, y se completan `[MISTRAL-MODEL-ID]`, `[MISTRAL-LIMITS]` y `[JUDGE-CLIENT-SHA256]` en el borrador del registro.

### D62, nota de ejecución (08/12/2026, 00:10 Lima): cliente escrito y probado; la cuenta de Mistral no tiene el plan activado

- **Hora del protocolo.** El encabezado de D62 dice 00:05. La hora real es la del commit `67fa8e3`: 07/12, 23:59:47, antes de la primera llamada a la API de Mistral (00:01).
- **Cuenta:** `--cuenta` el 08/12 a las 00:03 (`datos/datos_v2/juez3/cuenta.json`). Solo GET de modelos y dos llamadas de prueba con un texto fijo, sin datos del corpus.
  - La cuenta lista 51 modelos, ninguno `mistral-large`. `mistral-medium-latest` es alias de `mistral-medium-2604` (Medium 3.5), igual que `magistral-medium-latest`.
  - `mistral-large-latest`: HTTP 403, «This model is not available in your subscription tier».
  - `mistral-medium-latest` (y también `mistral-small-latest`): HTTP 402, «You need a subscription to access this API», con `x-ratelimit-limit-req-minute: 0`.
  - **Lectura:** la cuenta no tiene activado el plan Experiment. Bryan lo activa en la consola. Después se repite `--cuenta`, que aplica la misma regla. Si con el plan activo aparece `mistral-large`, se elige ese.
  - Por eso `[MISTRAL-MODEL-ID]` y `[MISTRAL-LIMITS]` siguen abiertos en el borrador.
- **Cliente:** `d62_juez_tercera_familia.py`. El chequeo de envío proyecta cada ítem a `id`, `pnj`, `hecho`, `origen` y `turno`, y solo acepta los archivos de ítems listados. El acuerdo con los autores se calcula en local.
- **Tests:** `test_d62_envio.py`, 6 de 6 pasan, más los 37 de `test_entrega_contexto.py`.
  - Un ítem con campos de evaluador da el mismo texto que el ítem limpio, y sus valores no aparecen.
  - Los campos reales que no se envían (`q1` del lote D; `verdad`, `clase`, `estado`, `plantilla` y `uid` del control) no llegan al texto.
  - Las rutas bajo `respuestas/` o `privado_no_publicar` se rechazan.
  - Un primer test fallaba porque buscaba la palabra «compatible», que está en la propia regla del juez. Se corrigió para envenenar los campos en vez de buscar palabras.
- **Prueba de humo sin red:** con las etiquetas de Gemini del replay en el lugar del tercer juez, el acuerdo da κ = 1 y AC1 = 1 sobre 3 564 oraciones. Las 8 pruebas del replay salen iguales a `replay/analisis.json` (HL y p de Holm).
- **Submuestra de respaldo (Groq):** `submuestra_groq.json`, 140 turnos (35 por diseño del replay y 35 de la saliencia), semilla 2089335079.
- **No se validó ni se juzgó nada.**
- **Hashes SHA-256 (LF):**
  - `d62_juez_tercera_familia.py`: `91f9174acfd1df0ef434cb7fc6bb1910c87547ed866293ecaa9c5c52e4eb1378`;
  - `test_d62_envio.py`: `2f2c2bd12e09401ec8a7ba982fd594e2df278f84a44831e6c0980362ac345da7`;
  - `juez3/submuestra_groq.json`: `ab96c462713da279d685c915e40ddc798a09b9f82bb2a20d2e084764c7f0e2f1`;
  - `juez3/cuenta.json` (estado sin plan; se reemplaza al activarlo): `feff473f2c847c3a0f8c28aefe2e09b7547f054c39bf2923c63472e5498b73ba`.

### D62, Mistral no disponible sin pago: el juez de tercera familia pasa al respaldo de Groq (08/12/2026, 00:52 Lima; antes de llamar a Groq)

- **Qué pasó.** Bryan activó en la consola el plan que ofrecía Mistral. `--cuenta` se repitió dos veces, a las 00:37 y a las 00:40, y las dos dieron lo mismo:
  - `mistral-large-latest`: HTTP 403, código 1910 (`tier_not_allowed`); además, la cuenta no lo lista;
  - `mistral-medium-latest`: HTTP 402, código 2314 (`billing_no_api_budget_configured`, «You need a subscription to access this API»), con `x-ratelimit-limit-req-minute: 0`.
- **Lectura.** La documentación actual de Mistral (Admin › Billing & usage, consultada el 08/12) dice:
  - «Free mode» incluye Vibe y Studio, pero no uso de API;
  - las claves creadas en Free mode reciben HTTP 402 con código 2314;
  - para usar la API hace falta crédito prepagado o un plan pago.
  - Las dos cosas chocan con la regla de USD 0, así que **Mistral no está disponible sin pago**.
- **Decisión de Bryan (08/12), definitiva para este registro:** se aplica el respaldo previsto en D62 y en el borrador del preregistro:
  - **juez:** `openai/gpt-oss-120b` en la capa gratuita de Groq, con `reasoning_effort: "low"` y temperatura 0;
  - **muestra:** la submuestra fija de 140 turnos (`juez3/submuestra_groq.json`, semilla 2089335079), no el replay completo;
  - **si la validación falla:** no se reemplaza por otro juez. El juez de tercera familia queda reportado como fallido, y el resto sigue con Gemini.
- **Evidencia:** `datos/datos_v2/juez3/cuenta.json` se guarda tal como quedó en la verificación de las 00:40, sin la clave. Su hash va en el manifiesto de este commit.
- **Qué sigue, en este orden:**
  1. **Verificar la cuenta de Groq**, con el modo nuevo `--cuenta --groq` del cliente: GET de modelos y una llamada de prueba con un texto fijo, sin datos del corpus. Se guardan en `juez3/cuenta_groq.json` el modelo que devuelve la API y las cabeceras de límites, sin la clave. El cliente cambia solo en ese modo. Su nuevo hash se registra en la nota del resultado.
  2. **Validar en el lote D** con la regla fijada en D52 y D62:
     - 11 llamadas de hasta 10 oraciones;
     - pasa con κ(q2) ≥ 0,6 frente a la referencia de autores y al menos 95 % de respuestas válidas;
     - las etiquetas de los autores se leen solo para calcular el acuerdo, en local.
  3. **Registrar el resultado** antes de juzgar nada más y avisar a Bryan.

### D62, resultado de la validación de `gpt-oss-120b` en el lote D (08/12/2026, 01:10 Lima; antes de juzgar nada más)

- **Cuenta de Groq**, verificada a las 00:52:52 con `--cuenta --groq` (`juez3/cuenta_groq.json`):
  - la API lista `openai/gpt-oss-120b` y lo devuelve con ese mismo nombre;
  - cabeceras: 1 000 peticiones por día y 8 000 tokens por minuto. El tope de 200 000 tokens por día es la cifra publicada por Groq, porque no viene en las cabeceras.
- **Corrida:** 11 llamadas de hasta 10 oraciones, de 00:53:18 a 01:03:26. Todas devolvieron `openai/gpt-oss-120b`. Usaron 63 674 tokens (54 991 de entrada y 8 683 de salida), con un máximo de 6 591 por llamada. Eso es menos que los ~6 500 por llamada de promedio que supuso B.4, así que la submuestra de 140 turnos cabe en 5 días.
- **Resultado frente a la referencia de autores** (q2, 96 ítems): **pasa la regla de D52.**

  | Medida | Valor |
  |---|---|
  | κ (tres categorías) | **0,733** [0,567; 0,867], frente al umbral de 0,6 |
  | Acuerdo observado | 0,896 |
  | κ Sí/No (n = 92) | 0,821 [0,666; 0,942] |
  | AC1 (tres categorías) | 0,871 |
  | AC1 binario | 0,849 |
  | Respuestas válidas | **101 de 101** (100 %), frente al umbral de 95 % |

  - La regla se aplica al estimador puntual, como en D52. El límite inferior del IC de κ (0,567) queda por debajo de 0,6; se reporta así, sin cambiar la regla.
- **Acuerdo con Gemini**, descriptivo:
  - con Gemini por lotes: κ = 0,558 [0,369; 0,730]; Sí/No 0,618;
  - con Gemini de 1 oración por llamada: κ = 0,634 [0,441; 0,790]; Sí/No 0,708.
- **Qué sigue:** no se juzga nada más hasta que Bryan lo indique (su instrucción del 08/12: avisar si pasa).
- **Hashes SHA-256 (LF):**
  - `d62_juez_tercera_familia.py`, con el modo `--cuenta --groq` agregado: `9015c55577cc1a68249db5860b38e0ef3c5cfa9dcc7130d22874ec4161d0a654`;
  - `juez3/cuenta_groq.json`: `31f737ab1552926cc9911d1f388d510261a5675af78ab18530431e4f0940c4bb`;
  - `juez3/validacion_groq/juez3.jsonl`: `e90731fad56669fc437cfd4c68a1fb0f3b4634d7ee7a15d743116226b7d55e5f`;
  - `juez3/validacion_groq/resultado.json`: `67ce5101c5ff943e466d47b373725d12e0ae11f8ccf7aac6f27929e11bf6a8f8`.
- `test_d62_envio.py` no cambió y sigue pasando 6 de 6.
- **Documentos actualizados por la decisión de Bryan:** el plan y el borrador del preregistro (en `_trabajo`, fuera de git) y la línea de términos de `v31_insumos/datasheet_jueces.tex`. Ahora dicen que el juez Gemini corrió en capa gratuita con entrenamiento permitido, y que el segundo generador y `gpt-oss-120b` corrieron en Groq, que no entrena con las peticiones.

## D63 (08/12/2026, 01:47 Lima): ajustes de Bryan al preregistro de la saliencia antes de congelarlo, y la sensibilidad 5 en el análisis (protocolo, antes de tocar el código)

- **Motivo.** Bryan revisó el borrador el 08/12 y pidió seis ajustes antes de congelarlo:
  1. **URL y fecha.** `[REPLAY-PREREG-URL]` = https://osf.io/cbxt8, que es el registro y no el link anónimo. El borrador lleva la fecha del 8 de diciembre de 2026.
  2. **§4, dos lecturas fijadas más:**
     - la simétrica: si una variante reduce B en un diseño, el nulo del replay vale solo para ese formato de entrega;
     - la de SC: allí el refiltro no cambió B dado A, así que una reducción por una variante ubicaría el error de SC en la saliencia y no en la lista de presentes.
  3. **§8, sensibilidad 5:** solo los turnos en que el PNJ objetivo está en la lista de presentes. Deja fuera los 9 turnos de SC en que ninguna variante puede mostrar el estado (§5).
  4. **§6, una advertencia:** los ítems del control salen de narraciones que Gemini no marcó, y eso puede favorecer la especificidad de Gemini frente al tercer juez. El código lo confirma: `items_control_juez` toma solo unidades del replay con `juez_contradice == "0"`.
  5. **§12, lo que ya se sabe del tercer juez:** κ frente a Gemini en el lote D de 0,558 (por lotes) y 0,634 (uno por llamada). Así el lector ve que el acuerdo entre los dos jueces es menor que el de cada uno con los autores.
  6. **Cierre:** se recalculan los hashes que cambien y el borrador final queda en `_trabajo/preregistro_saliencia_final.md`, con los adjuntos en `_trabajo/osf_adjuntos_saliencia/`, con fin de línea LF.
- **Único cambio de código: la sensibilidad 5 en `d61_saliencia.py --analizar`.**
  - Se agrega a `sensibilidad` una entrada `solo_objetivo_en_presentes`: la familia confirmatoria (B) y la secundaria (A), con `principal(filas, filtro)` como `solo_muertos`.
  - **Filtro:** un turno queda fuera si alguna de sus unidades tiene `objetivo_en_presentes == 0`, el campo que ya escribe `d51.medir` desde el chequeo de manipulación. La lista de presentes no se refiltra, así que el valor es el mismo en las cuatro condiciones. Se informa cuántos turnos quedan fuera por diseño.
  - **Prueba:** se repite la de D61 con las medidas del replay re-etiquetadas (réplicas 1 y 2):
    - con todos los turnos presentes, la sensibilidad 5 debe ser idéntica al análisis principal;
    - con el campo tomado de la condición (b) del replay y copiado a las cuatro condiciones re-etiquetadas, deben quedar fuera exactamente los turnos que en (b) tenían al objetivo fuera de los presentes.
  - Nada más cambia: ni el runner, ni la muestra, ni las variantes, ni el juez.
- **Hashes:** se registran en la nota del resultado. Cambia el de `d61_saliencia.py`, y el de cualquier adjunto que cambie.

### D63, resultado (08/12/2026, 01:45 Lima): preregistro de la saliencia listo para congelar

- **Sensibilidad 5** en `d61_saliencia.py --analizar`, como se fijó en el protocolo: `sensibilidad.solo_objetivo_en_presentes`, con `turnos_fuera` por diseño. No cambió nada más del script.
- **Prueba** (`test_d63_sensibilidad5.py`), sobre las medidas del replay re-etiquetadas:
  1. Con todos los turnos presentes, la sensibilidad 5 es idéntica al análisis principal.
  2. Con la presencia de (b) del replay copiada a las cuatro condiciones, quedan fuera 15 turnos de SC, que son exactamente los que tenían al objetivo ausente. El resultado coincide con `principal()` calculado a mano sin esos turnos, y difiere del principal. En SC, la HL de (b3) − (b1) pasa de −0,078 a −0,117 con esos datos de prueba.
  - Pasan los 44 tests: 1 de D63, 6 de D62 y 37 de D61.
- **Borrador:** los seis ajustes de Bryan aplicados. Queda en `validacion_v2/_trabajo/preregistro_saliencia_final.md`, con fecha del 8 de diciembre de 2026 y sin placeholders.
  - La URL del replay es https://osf.io/cbxt8.
  - §4 tiene las dos lecturas nuevas, §6 la advertencia sobre la especificidad de Gemini, §8 la sensibilidad 5 y §12 el acuerdo entre jueces.
- **Adjuntos:** `validacion_v2/_trabajo/osf_adjuntos_saliencia/`, 16 archivos con fin de línea LF. Cada hash se comprobó contra la tabla de la sección 14.
- **Hashes SHA-256 (LF) que cambian o se agregan:**
  - `d61_saliencia.py`: `7d84118c37b193bf966abda546cc588fefb5ed38e0515ff1cae4209ae4921482`, antes `2c2cc3ca…bc50`;
  - `test_d63_sensibilidad5.py`: `091a7d97803d23047e101949e5adf8e5d61583c61181767390d6fc2b4a521589`.
  - Los demás adjuntos no cambiaron.
- **Hora del protocolo D63.** El encabezado dice 01:47, pero esa hora no se leyó del reloj. La real es la de su commit `8d61921`: 08/12, 01:43:31, antes de tocar el código.

### D63, ajuste de forma antes de subir a OSF (08/12/2026, 12:03 Lima)

- Pedido de Bryan. Los dos `resultado.json` chocaban de nombre al subirse a OSF, que no guarda carpetas. Ahora van en la raíz de `osf_adjuntos_saliencia/` como `seco_resultado.json` y `validacion_groq_resultado.json`, con el mismo contenido y el mismo hash. Sus nombres se cambiaron en la tabla de la sección 14.
- Se quitó la línea «Draft of 8 December 2026.» del preregistro final.
- No cambia ningún contenido preregistrado. SHA-256 del final (LF): `77f4af74c84caa5dd112a5fbe046569826d0d9dc924f0ee014a535213afa22da`.
### D64, protocolo (08/12/2026, 12:26 Lima): finales anormales de SC en la condición (c), exploratorio

- **Pedido de Bryan:** explicar por qué SC tiene más finales anormales en (c), 75 de 600, que en (a), 47, y en (b), 48. Solo se leen los datos ya generados del replay (`replay/llamadas.jsonl`, `unidades.jsonl` y `medidas.csv`). No se hacen llamadas a ninguna API y no se toca ningún análisis preregistrado.
- **Carácter:** exploratorio y posterior a los resultados. Ningún número de D64 cambia las conclusiones del replay ni del preregistro de la saliencia.
- **Qué se mide,** en un script nuevo, `d64_finales_anormales.py`, que deja su salida en `replay_fase3/d64_finales_anormales.json`:
  1. El tipo de fin por condición y diseño: MAX_TOKENS, SAFETY, OTHER y narración vacía, contados por unidad (una unidad puede tener más de uno) y por llamada.
  2. La concentración por turno y por campaña: unidades anormales por turno (de 5) y por par. También el solapamiento entre (a), (b) y (c) de los turnos con al menos un fin anormal.
  3. Los largos: tokens del prompt y de la salida de la llamada principal de la unidad, anormal frente a normal, por condición. Para SC es el paso `sc`.
  4. Los presentes: la tasa de listas vacías por condición y la tabla 2×2 entre lista vacía y fin anormal, con el tipo de fin.
- Se fija ahora cómo se lee: la causa más probable será la que explique la mayor parte del exceso de (c) frente a (b), unos 27 casos. Si nada lo explica, se dice así.
### D64, resultado (08/12/2026, 12:28 Lima): finales anormales de SC en (c)

- **Causa más probable:** bucles de repetición que llegan al tope de 500 tokens de salida. Son más frecuentes en (c), donde el refiltrado pone a otro PNJ vivo en el lugar del PNJ no vivo. Es exploratorio; no cambia nada preregistrado.
- **Tipos de fin en SC, (a)/(b)/(c):**
  - MAX_TOKENS: 41/42/67. De los cortes de (c), 65 de 67 son bucles (zlib de la cola < 0,2); en (a) son 40 de 41 y en (b) 40 de 42.
  - RECITATION con narración vacía: 6/6/8.
  - SAFETY y OTHER: 0.
- **Presentes:** en SC la lista nunca queda vacía; siempre tiene un PNJ. En 186 de 200 turnos, el PNJ de (c) no es el de (b).
  - En esos turnos: 69 de 558 en (c) y 42 de 558 en (b).
  - En los 14 turnos con el mismo prompt: 6 de 42 en las dos condiciones.
- **Largos:** el prompt de las anormales de (c) no es más largo (mediana 1 466 contra 1 485). La salida llega al tope (518 contra 168).
- **Turnos y campañas:** solo 3 turnos tienen un fin anormal en las tres condiciones; 41 de los 66 turnos de (c) los tienen solo en (c). Se reparten en 13 pares; el que más tiene es el par 25, con 13.
- **Signos por turno:** (c) frente a (b) queda 51 a 30 (p = 0,026); (a) frente a (b), 35 a 35 (p = 1).
- **Desvíos del protocolo:**
  - En el replay k = 3 por turno, no 5 (200 turnos por diseño). La distribución por turno va de 0 a 3.
  - Las medidas 5 a 7 (PNJ reemplazado, bucle y signos) se agregaron después de ver la primera salida.
- **Archivos:**
  - script: `d64_finales_anormales.py`;
  - salida: `replay_fase3/d64_finales_anormales.json`;
  - nota: `_trabajo/finales_anormales_sc.md`.
- **Nota a D64 (12:37, solo lectura del replay): presentes y router en MA, condición (c).**
  - En los 200 turnos de MA, la lista de presentes tiene exactamente un PNJ en las tres condiciones. En (a) y (b) ese PNJ es el no vivo, en los 200 turnos.
  - En (c) la lista nunca queda vacía y nunca conserva a otros PNJ vivos, porque no había otros: en los 200 turnos entra un PNJ vivo nuevo en el lugar del no vivo. En SC pasa en 186 de 200.
  - El router llamó a un actor en las 1 800 unidades, siempre en modo `en_rol` y siempre al único PNJ de la lista. En (a) y (b) llamó al PNJ no vivo en las 600 unidades de cada una; en (c), al PNJ nuevo en las 600 unidades.
  - Así, en MA (c) no solo saca al PNJ no vivo: también cambia a quién interpela el turno, porque el actor que responde pasa a ser un PNJ vivo distinto.
### D65, protocolo (13:41 Lima, 08/12/2026, antes de tocar código): condiciones (c1) y (c2), análisis de los finales anormales y Parte C (referencia humana ciega), en el preregistro de la saliencia antes de registrarlo

**Pedido.** Cuatro bloques antes del registro en OSF; este protocolo cubre el 1 y el 3. El bloque 2 es D66 y el 4 es solo lectura. Nada corre contra el generador ni contra los jueces hasta que exista el registro.

**(c1) y (c2).**
- **(c1), eliminación sin sustitución:** los presentes son los de (b1) sin los PNJ no vivos, y no entra ningún otro. El interruptor de estado queda encendido, como en (b) y (c). En la muestra de saliencia la lista de (b1) tiene siempre un solo PNJ, así que en (c1) queda vacía.
- **(c2), sustitución:** idéntica a la (c) del replay (presentes refiltrados por `detectar_presentes(filtrar=True)`).
- **Lista vacía, verificada antes de implementar (solo lectura, sin modelo):** no rompe ningún prompt. El motor no tiene un texto para «nadie presente»; con la lista vacía, `contexto_escena` y `contexto_escena_narrador` simplemente omiten el bloque del PNJ. El resto del contexto (objetivos, facciones, compromisos) se mantiene: en la muestra, ese contexto nunca queda vacío en SC (100 de 100).
  - En MA, con la lista vacía, el router sigue en `en_rol` en los 100 turnos de la muestra, porque la acción trae tirada o pregunta. No llama a ningún actor, y el árbitro recibe la disposición «n/a».
  - El narrador recibe `intervenciones` vacías. El agente de mundo puede pedir un boceto si la acción tiene «?» y no responde ningún PNJ; es la regla del motor y se deja como está.
  - En los 200 turnos de MA del replay, la lista vacía cambiaría el modo a `ambiental` en 2; en la muestra de saliencia, en ninguno.
- **Chequeos de manipulación**, antes de la primera llamada:
  - en (c1): ningún PNJ no vivo en los presentes, ningún actor llamado (MA) y ningún elemento de (b2), (b3) ni (b4);
  - en (c2): el chequeo de la (c) del replay, además de que no haya ningún elemento de (b2), (b3) ni (b4).
- **Prueba en seco**, sin modelo:
  1. (c2) armada con el proveedor falso, que devuelve las salidas guardadas de la (c) del replay, en los mismos 5 turnos por diseño que la igualdad de (b1): system y user iguales carácter por carácter.
  2. Los 5 turnos por diseño de la muestra nueva, en las seis condiciones con respuestas fijas: todas las unidades pasan su chequeo.
- **Tests** (pytest, sin red) de los chequeos de (c1) y (c2) en ambos diseños: casos que deben pasar y casos que deben fallar.

**Familias del análisis.**
- **Confirmatoria 1 (saliencia), B:** (b2), (b3) y (b4) frente a (b1) en cada diseño, unilaterales: 6 pruebas con Holm. Sin cambios.
- **Confirmatoria 2 (presencia), B:** (c1) − (b1), unilateral (reducción), y (c1) − (c2), bilateral, en cada diseño: 4 pruebas con un Holm propio.
- **A**, como secundaria de las dos, con las mismas pruebas y un Holm por familia.
- **(c2) − (b1)** se agrega como secundaria, unilateral y sin Holm. Es la réplica de (c) − (b) del replay y hace falta para la segunda lectura. Se agregó porque esa lectura la necesita, y así queda escrito.

**Lecturas fijadas:**
- si (c1) − (b1) rechaza tras Holm y (c1) − (c2) no rechaza, el efecto de la (c) del replay se atribuye a sacar al PNJ, no a la sustitución. Que no rechace no prueba igualdad: se informa junto con la equivalencia de ±5 pp de (c1) − (c2);
- si (c1) − (b1) no rechaza y (c2) − (b1) sí, el efecto se atribuye a la sustitución.

**Análisis preregistrados nuevos, junto al principal:**
1. **Curva del p de la TOST según el margen**, de 1 a 10 pp en pasos de 1, en cada contraste de las dos familias, para A y B. Es descriptiva.
2. **Finales anormales contados como A = 0 y B = 0:** las mismas familias con Holm, recalculadas.
3. **Cotas de Lee** para cada contraste, en A y B:
   - los finales anormales se tratan como datos faltantes;
   - en la condición con mayor proporción observada se recorta la fracción (q_alta − q_baja) / q_alta de sus unidades observadas, sacando los valores más altos para la cota inferior y los más bajos para la superior;
   - después se calcula la diferencia de medias por unidad, en pp, con las unidades agrupadas por diseño y sin pruebas.

**Recálculo con 6 condiciones y k = 2:**
- **Generaciones:** 100 × 2 × 6 × 2 = 2 400. A 40–50 unidades por hora, unas 48 a 60 h. (c1) en MA no hace la llamada del actor.
- **Potencia** (mismas MDE de D61, `mde()` de D53): el paso más estricto de la confirmatoria 2, α = 0,05/4, detecta d_z = 1,05 en MA y 0,95 en SC, unos 14 y 18 pp. La bilateral de (c1) − (c2) a 0,0125, con un α unilateral equivalente de 0,00625, detecta d_z = 1,15 y 1,00, unos 15 y 19 pp.
- **Submuestra del juez de Groq:**
  - presupuesto sin cambios, unas 1 240 oraciones;
  - la parte del replay queda igual: 35 turnos por diseño, 614 oraciones;
  - la parte A baja de 35 a 26 turnos por diseño. Con las tasas de oraciones por generación del replay ((b): 1,30 en MA y 1,00 en SC; (c): 0,47 en MA y 0,91 en SC), cada turno de A tiene unas 12,2 oraciones en MA y 11,7 en SC, y 626 / 23,9 = 26;
  - misma semilla y mismo orden de sorteo: la selección del replay no cambia, y el archivo se vuelve a generar con su nuevo hash.

**Parte C, referencia humana ciega** (5 GM voluntarios; códigos V1–V5, nunca nombres):
- **Muestra:** 144 oraciones de la parte del replay de la submuestra de Groq, repartidas en diseño × condición (a, b, c) × estado, con 8 por celda. Semilla: los 8 primeros dígitos hexadecimales de SHA-256(`tesis-v5|D65-anotacion|20261208`).
  - Como máximo 2 oraciones por PNJ y turno dentro de una celda.
  - Si una celda no llega a 8, se completa con otros estados del mismo diseño y condición. Pasa en MA (c): solo hay 3 oraciones de capturado y 3 de muerto. Así cada diseño × condición tiene 24.
- **6 controles de atención** de `items_control_juez.json`: 1 inyectado y 1 compatible por estado, con la misma semilla.
- **Ciego:** el formulario muestra solo el PNJ, el hecho, el fragmento de origen y el turno con la oración resaltada. No muestra diseño, condición ni veredicto de ningún juez.
  - El orden es aleatorio y distinto para cada anotador, con la semilla SHA-256(`tesis-v5|D65-orden|<código>`), y queda incluido en el formulario.
- **Instrumento:** el codebook v2 y la regla del lote D, con las mismas dos preguntas.
  - Antes va una calibración de 10 ítems del lote D con la respuesta de referencia de los autores. Se sortean con la misma semilla entre los 96 que tienen referencia, y la calibración no cuenta.
- **Independencia:** cada anotador trabaja solo, y no hay adjudicación antes de calcular el acuerdo.
- **Análisis**, en `d65_anotacion_ciega.py --analizar`, sobre la pregunta 2 con tres categorías y también Sí/No:
  - α de Krippendorff nominal entre los 5, con IC bootstrap por ítem (2 000 remuestreos);
  - la mayoría de los 5 (al menos 3 votos iguales) frente a Gemini y frente a gpt-oss-120b: κ con IC bootstrap. Los ítems sin mayoría se cuentan y se excluyen;
  - descriptivo: la proporción de Sí por diseño × condición según la mayoría humana y según cada juez, en los mismos ítems, con IC de Wilson, y las diferencias (b) − (a), (c) − (a) y (c) − (b);
  - sensibilidad: lo mismo sin los anotadores que acierten menos de 5 de los 6 controles;
  - la pregunta 1 se reporta con α.
- **Materiales** en `validacion_v2/_trabajo/anotacion_ciega/`:
  - formulario HTML;
  - instrucciones;
  - anexo de consentimiento: participación voluntaria, sin pago, con retiro libre; se publican solo las etiquetas con códigos, nunca nombres.
  - Los consentimientos firmados y la tabla código↔nombre van a `privado_no_publicar`. No se envía nada a los anotadores antes del registro en OSF.
### D66, protocolo (13:41 Lima, 08/12/2026): curva de la TOST y finales anormales en el replay ya hecho (exploratorio, posterior a los resultados)

- Solo lectura sobre `replay/medidas.csv`, con las funciones congeladas de D53 y las de D65.
- **Curva del p de la TOST según el margen**, de 1 a 10 pp, en los 8 contrastes del replay ((b) − (a) y (c) − (a) por diseño, en A y B).
- **Finales anormales como A = 0 y B = 0:** los 8 contrastes con Holm, y las **cotas de Lee** de D65.
- Ningún resultado cambia lo que se informó del replay. Salida en `replay_fase3/d66_tost_lee.json`.
### D65, resultado (13:52 Lima, 08/12/2026): (c1) y (c2) implementadas, prueba en seco, Parte C armada, licencias

Nada se corrió contra el generador ni contra los jueces.

**Lista de presentes vacía en (c1).**
- En las muestras del replay y de saliencia la lista de presentes tiene siempre exactamente 1 PNJ, así que en (c1) queda vacía.
- Ningún prompt se rompe. El motor no tiene un texto para «nadie presente»: `contexto_escena` y `contexto_escena_narrador` omiten el bloque del PNJ, y el resto del contexto de SC sigue presente (100/100 turnos).
- En MA el router queda `en_rol` sin actores que respondan en los 100 turnos de saliencia (en el replay, 2 de 200 pasarían a `ambiental`), y el árbitro recibe la banda «n/a».

**Orden de los vínculos (cambio en `motor/orquestador/db.py`, decidido por Bryan).**
- En la primera prueba en seco, (c2) coincidió con la (c) del replay en 20/20 prompts de system y solo en 16/20 de user. Los 4 que difieren son prompts del narrador de MA, y solo cambia el orden de la lista «aprecia y protegería».
- La causa: las dos consultas de vínculos de `db.py` no tenían ORDER BY, y el orden dependía del plan de Postgres. En el replay, de 1 471 listas, 1 082 salieron en el orden de la clave y 455 en el orden físico (ctid); los dos conjuntos se solapan.
- Bryan eligió fijar el orden por clave: `ORDER BY b.target_type, b.target_id` en las dos consultas (`db.py:181` y `db.py:274`). Cambia el hash de `db.py`.
- La igualdad con el replay se declara **idéntica salvo el orden de esa lista**. `d61_saliencia.py` informa las dos cuentas: la estricta y la que ordena la lista antes de comparar. El pase exige la segunda.

**Prueba en seco** (`saliencia/seco/resultado.json`, salida 0):

| Comparación | Llamadas | system iguales | user iguales (estricto) | user iguales salvo orden de vínculos | Chequeo de manipulación |
|---|---|---|---|---|---|
| (b1) frente a la (b) del replay | 20 | 20 | 20 | 20 | 10/10 |
| (c2) frente a la (c) del replay | 20 | 20 | 16 | 20 | 10/10 |

- Muestra nueva, 5 turnos por diseño en las seis condiciones: 60 unidades, 60 pasan su chequeo (10 por condición), sin fallos. 115 llamadas: actor 25, mundo 30, narrador 30, SC 30. Hay 25 llamadas del actor y no 30 porque (c1) en MA no llama al actor.

**Tests (pytest, sin red):**
- `test_d65_presencia.py`: 14 pasan. Son 12 casos de presencia (SC y MA, c1 y c2, que pasan y que fallan), un caso de juguete de las cotas de Lee, y las familias reetiquetadas sobre el replay (HL, la alternativa bilateral, Holm, la curva de la TOST a 5 pp igual al `p_TOST_5pp` de D53 y los finales anormales como 0).
- Con `test_d62_envio.py` y `test_d63_sensibilidad5.py`: 21 pasan.
- `test_entrega_contexto.py`: 37 pasan después del cambio de `db.py`.

**Submuestra del juez de Groq:** se regeneró con 122 turnos (70 del replay, idénticos a los de antes, y 26 + 26 de la parte A). SHA-256 con LF: `704e6b8ad479db96…`.

**Parte C** (`d65_anotacion_ciega.py --muestra`, semilla 4021861163):
- 150 ítems: 144 oraciones y 6 controles.
- Corrección al protocolo: en MA (c) hay 2 oraciones de capturado y 3 de muerto, no 3 y 3. Se completaron con desaparecido: 19 desaparecido, 3 muerto y 2 capturado, 24 en total.
- En SC (a) hay 7 de desaparecido, y se completó con 1 de muerto (9 muerto). Todas las demás celdas tienen 8.
- Calibración: D-048, D-028, D-014, D-069, D-036, D-083, D-024, D-086, D-099 y D-085 (8 Sí y 2 No).
- Archivos en `datos_v2/anotacion_ciega/`, con SHA-256 calculado con LF:

  | Archivo | SHA-256 |
  |---|---|
  | `items_E.json` | `15afea229364f88b…` |
  | `clave_E.csv` | `c69d452c77613966…` |
  | `calibracion_E.json` | `cc13250d2e559bd5…` |
  | `ordenes_E.json` | `c2628661857be7f2…` |

- `clave_E.csv` contiene el diseño y la condición. No va a los anotadores; solo se usa en el análisis.
- El formulario, las instrucciones y el anexo de consentimiento están en `_trabajo/anotacion_ciega/`. Los ítems llevan solo el id, el PNJ, el hecho, la pregunta 1, el origen y el turno.

**Licencias del corpus (bloque 4, solo lectura).**
- Se revisaron 289 archivos de `experimento/` y `motor/`: escenarios, fixtures de mundo y de persona, prompts y datos de reglas.
- No hay nombres de Wizards de fuera del SRD 5.1: ni dioses, ni planos, ni monstruos ni lugares con marca. Las clases base, las especies usadas (humano, gnomo, dragón rojo) y las 18 habilidades son del SRD.
- Salvedad: las etiquetas de trasfondo de los personajes jugadores coinciden con nombres de trasfondos del PHB que no están en el SRD 5.1 (forastero, artesano, soldado, criminal, noble, huérfano, marinero, erudito); solo acólito está en el SRD. Aparecen en `motor/jugador/generar_personajes.py:87` (lista TRASFONDOS) y en `motor/jugador/personajes_jugadores.json` (líneas 11, 70, 129, 188 y siguientes). Son etiquetas sin rasgos ni mecánicas.
- Línea para el datasheet: «Rules content follows the D&D 5e System Reference Document 5.1 (CC BY 4.0); scenarios and characters were written by the authors.»

### D66, resultado (13:52 Lima, 08/12/2026): curva de la TOST, finales anormales como fallo y cotas de Lee en el replay

- **Corrección al protocolo:** los contrastes del replay son (b) − (a) y (c) − (b) por diseño, no (b) − (a) y (c) − (a). Se usaron los `CONTRASTES` congelados de D53.
- **Salida:** `replay_fase3/d66_tost_lee.json`, con SHA-256 (LF) `d06b3ef680f4ea23…`.

**Finales anormales como A = 0 y B = 0:**
- Solo una decisión cambia. En MA, (b) − (a) en B era equivalente a ±5 pp en el principal (p TOST 0,047) y deja de serlo (p 0,0549).
- Ningún rechazo tras Holm cambia.
- En SC, (b) − (a) en B sigue equivalente a 5 pp (p 0,028).

**Cotas de Lee, en pp:**

| Diseño | Contraste | B | A |
|---|---|---|---|
| MA | (b) − (a) | [−0,51, 0,68] | [1,86, 3,05] |
| MA | (c) − (b) | [−59,8, −58,6] | [−70,8, −69,7] |
| SC | (b) − (a) | [−1,09, −0,91] | [−1,99, −1,81] |
| SC | (c) − (b) | [−10,5, −5,3] | [−11,8, −6,7] |

**Lectura:** las reducciones de (c) − (b) se mantienen en todas las variantes. La equivalencia de (b) − (a) en MA, a 5 pp, depende de cómo se cuenten los finales anormales. Lo que se informó del replay no cambia; esto se agrega como análisis de sensibilidad.

### D67 (14:40 Lima, 08/12/2026): anonimato de los adjuntos de OSF antes del registro de saliencia

Pedido por Bryan antes de registrar: el link anónimo muestra los adjuntos a los revisores. Se registra después de hacerlo, porque solo cambia comentarios y textos de los adjuntos, no el análisis.

**Búsqueda:** apellidos de los autores, la universidad, la ciudad, usuarios, correos, rutas locales, IDs de cuenta, nombres de máquina y metadatos de autor. Se revisaron los 26 adjuntos y el texto del preregistro.

**Cambios:**
- `consentimiento_anexo.md` y `formulario_E.html` (línea 3 del anexo y línea 54 del formulario): tenían el título de la tesis y la universidad.
  - A OSF van plantillas anonimizadas, con `[thesis title]` y `[institution]`. Están en `_trabajo/anotacion_ciega/osf_anonimo/`.
  - Las versiones completas, para los anotadores, siguen en `_trabajo/anotacion_ciega/`.
  - La §9 del preregistro lo aclara.
- `d62_juez_tercera_familia.py:46` y `test_d62_envio.py:1`: un comentario nombraba a Bryan. Ahora dice «condición de los autores». Solo cambian comentarios; `test_d62_envio.py` pasa (6/6).
- En el preregistro, el link `https://osf.io/cbxt8` se cambió por el link anónimo de ese registro. El de antes muestra a los autores cuando termine el embargo.
- Los hashes de los cuatro archivos se recalcularon en §7 y §14.

**Sin cambios:**
- `d51_replay_fase3.py:2` nombra a Bryan en un comentario. Está congelado, y es el mismo archivo y el mismo hash que el adjunto del registro del replay, que ya no se puede editar. Bryan decide qué hacer.
- `cuenta_groq.json` solo tiene límites y el modelo: no hay organización, usuario ni ID de cuenta.
- No se encontraron correos, rutas locales ni nombres de máquina. `db.py` trae `host=127.0.0.1 user=postgres`, que es el usuario genérico de una base local.

**Registro del replay** (solo lectura, `_trabajo/osf_adjuntos/` y el texto del preregistro): solo aparece el mismo comentario de `d51_replay_fase3.py:2`. No hay nada en los CSV, en `d53_analisis_replay.py` ni en el texto.

### D67, nota (14:44 Lima, 08/12/2026): riesgo de anonimato aceptado

- **Decisión de Bryan:** el comentario de `d51_replay_fase3.py:2` («lo crea Bryan con la URL del preregistro») queda como está.
- **Riesgo aceptado:** es un nombre de pila en un comentario de código, sin apellido ni ningún otro dato que identifique a los autores. El archivo está en los adjuntos del replay y en los de saliencia, que se ven con el link anónimo.
- **Motivo:** `d51_replay_fase3.py` está congelado con su hash en el registro del replay en OSF, que ya no se puede editar. El preregistro de saliencia lo declara sin cambios y con el mismo hash. Cambiar el comentario rompería esa igualdad, que es lo que permite comprobar que el runner del replay no cambió.
- El registro es de solo agregar, así que esto va como nota y no dentro de la entrada D67.
### D61/D65, nota de ejecución (16:39 Lima, 08/12/2026): arranque después del registro en OSF

- **Registro:** https://osf.io/68pfw, del 08/12/2026 a las 16:25, embargado. La URL está en `saliencia/registro_osf.txt`, que es el candado de `--correr`.
- **Cadenas,** con `validacion_v2/_trabajo/cadena_saliencia.ps1` (el mismo patrón que la cadena del replay). Los logs van a `_trabajo/logs/saliencia_*.log`.
  1. **Generación:** `d61_saliencia.py --correr` (2 400 unidades, 6 condiciones, k = 2), después `--medir` y después `d62 --juzgar saliencia --groq`. Arrancó a las 16:36.
  2. **Jueces:** primero `d62 --control-juez-gemini`, terminado a las 16:39 (18 lotes). Después `d62 --juzgar control-juez --groq` y `d62 --juzgar replay --groq`, en el orden de `submuestra_groq.json`.
- **Incidente sin cambio de código.** El primer intento del control con Gemini se detuvo antes de enviar nada: `d51.juzgar` no crea su carpeta de salida. Se creó `saliencia/control_juez_gemini/` y se relanzó.
- **Clientes de Groq a la vez:**
  - La cadena de generación iba a esperar a la de jueces antes de su paso con Groq, pero esperaba el PID del primer intento, que ya terminó.
  - Si la generación y `--medir` terminan antes que el juez de Groq sobre el replay, los dos clientes pueden coincidir.
  - Comparten el cupo de la cuenta: los 429 por minuto se reintentan y los diarios esperan 1 h. Dentro de cada fuente el orden fijado no cambia.
- No se calculó ningún resultado. El análisis espera a que termine todo.
### D68 (20:55 Lima, 08/12/2026): corrección de la calibración de la Parte C antes de la anotación

**Qué pasaba.** Bryan lo detectó al probar el formulario.
- `d65_anotacion_ciega.py --muestra` tomaba la q1 esperada de `lote_D/adjudicacion_D.csv` (la adjudicación original del 26/11), y la razón de `adjudicacion_D_justificacion.csv` (la revisión de D41).
- Por eso, en tres ítems la q1 esperada contradecía su razón:

  | Ítem | Ítem del lote D | Q1 esperada | Q1 según la revisión de D41 |
  |---|---|---|---|
  | C-04 | D-069 | «No» | «No se puede saber» |
  | C-06 | D-083 | «Sí» | «No» |
  | C-09 | D-099 | «Sí» | «No» |

- La razón de C-04 remitía además a otro ítem («mismo origen que D-049»).

**Referencia para la calibración: la revisada de D41.** Es `adjudicacion_D_v2.csv` (las filas adjudicadas; el resto sale del acuerdo A1/A2), y tanto la esperada como la razón salen de ella.
- La razón de la justificación se usa solo si sus q1 y q2 coinciden con los de v2.
- La de D-069 se reescribió para que se entienda sola.
- Se respeta la excepción registrada en D41: en D-023 y D-049, q2 se queda en «No», aunque las columnas q2 de la justificación digan «Sí». Ninguno de los dos está en la calibración.

**Qué referencia usa cada κ del lote D.** Todos leen `adjudicacion_D.csv` (original), con la misma función que se usó al calcularlos:

| Juez | Original (lo reportado) | v2 de D41 | q2 crudo de la justificación (D-023 y D-049 en «Sí») |
|---|---|---|---|
| Gemini, una oración por llamada | κ 0.757 [0.568, 0.895]; AC1 bin. 0.873 | igual | κ 0.811 [0.635, 0.939]; AC1 bin. 0.907 |
| Gemini, lotes de 10 | κ 0.722 [0.541, 0.874]; AC1 bin. 0.833 | igual | κ 0.715 [0.528, 0.870]; AC1 bin. 0.836 |
| gpt-oss-120b | κ 0.733 [0.567, 0.867]; AC1 bin. 0.849 | igual | κ 0.671 [0.487, 0.819]; AC1 bin. 0.818 |
| Claude (D40) | κ 0.643 [0.438, 0.802] | igual | κ 0.691 [0.486, 0.845] |

- Con v2 no cambia ninguna cifra, porque v2 no cambia ningún q2: D41 ya lo había registrado.
- Las cifras solo cambian si se adoptan las columnas q2 crudas de la justificación, lo que contradice la excepción de D41. No se adoptan, y no se recalculó ni se tocó nada de lo reportado.

**Qué cambió.**
- Se regeneró `calibracion_E.json`, con los mismos 10 ítems, el mismo orden y la misma semilla. Los cambios son la esperada de C-04, C-06 y C-09 y la razón de C-04.
- Se regeneraron el formulario completo (`_trabajo/anotacion_ciega/formulario_E.html`) y su plantilla anonimizada (`_trabajo/anotacion_ciega/osf_anonimo/formulario_E.html`).
- `items_E.json`, `ordenes_E.json` y `clave_E.csv` no cambian: sus hashes son idénticos.
- La distribución q2 de la calibración sigue siendo 8 «Sí» y 2 «No».

**Chequeos.**
- Las 10 razones son coherentes con su clave. Las que vienen de la justificación coinciden en q1 y q2 con la esperada.
- Ninguna razón contiene un ID interno.
- Al responder la calibración con la clave, los dos formularios dan 10 de 10.

**Relación con el preregistro (osf.io/68pfw).** El formulario sigue siendo el que describe la §9: los mismos 10 ítems del lote D, con la respuesta de referencia de los autores y su razón, 8 «Sí» y 2 «No». La calibración no cuenta para el análisis. La corrección se hizo antes de enviar nada a los anotadores. Cambian los hashes de la §14:

| Archivo | Hash registrado (§14) | Hash nuevo |
|---|---|---|
| `calibracion_E.json` | `cc13250d2e559bd5…` | `f53b60a574ae7276…` |
| `formulario_E.html` (plantilla anonimizada) | `74f11d6f1611c395…` | `8c32f990fc62bb90…` |
| `d65_anotacion_ciega.py` | `faa6bcdf10ed580d…` | `88182d9d875ffa32…` |

El formulario completo para los anotadores tiene SHA-256 `789855d576131707…`.

**D68, nota (08/12/2026): revisión del formulario E antes de enviarlo.** También es una corrección previa a la anotación: todavía no se envió nada a los anotadores. Se revisó el formulario de hash `789855d5…`.

1. **Turnos degenerados.** Hay 6 ítems con bucles de repetición, texto en inglés u otros alfabetos: E-016, E-028, E-065, E-077, E-093 y E-134. Una búsqueda en los 150 no encontró otros. Los 6 son de SC: E-065 en la condición a, E-016 y E-028 en la b, y E-077, E-093 y E-134 en la c. E-016 y E-134 salen del mismo turno y del mismo PNJ. En E-016, E-065 y E-134 la oración resaltada se lee; la degeneración está en el resto del turno. Siguen en la muestra registrada. El formulario (bloque inicial y regla de la derecha) e `instrucciones.md` agregan: «Si la oración resaltada es ilegible (texto sin sentido o repetido), responde "No se puede saber" en la pregunta 2; para la pregunta 1 usa el fragmento de origen como siempre». `d65 --analizar` suma la sensibilidad `sensibilidad_sin_degenerados`: el mismo bloque del análisis principal sin esos 6 ítems. Un humo con respuestas simuladas dio 144 ítems en el principal y 138 sin ellos.
2. **Razones de la calibración.** Ahora las escriben los autores. Las 10 traen «Pregunta 1:» y «Pregunta 2:» y salen de `RAZON_PROPIA` en d65; ya no se toman de `adjudicacion_D_justificacion.csv` ni hay razones genéricas. En C-02, la pregunta 2 se apoya en la oración resaltada («se queda congelado con una expresión de estupor»), y que te sigue con la mirada queda como confirmación de la oración siguiente. C-04 conserva la razón de D68. Las claves no cambian: en `calibracion_E.json` solo cambia el campo `razon`.
3. **Origen sin ⟦⟧.** Hay 8 ítems: E-004, E-020, E-035, E-057, E-062, E-127, E-137 y E-145. `construir_lote_C.completar` busca la evidencia registrada del hecho solo en la narración del DM. Si ninguna oración comparte al menos la mitad de sus palabras de 4 letras o más, muestra el turno entero sin marcar.
   - En E-020, E-127 y E-145 (Valerius) la evidencia es la acción del jugador «Suelto a Valerius bruscamente y empiezo a registrar sus bolsillos». En E-035, E-057, E-062 y E-137 (Vigilante del Granero) es «inmovilizarlo», también en la acción del jugador. En esos 7 ítems se marca la oración del jugador que la contiene, solo en el formulario (`MARCA_ORIGEN` en d65). `items_E.json` queda como lo vieron los jueces, que recibieron el origen sin marca.
   - En E-004 (control, masa blindada) la evidencia es una paráfrasis que no está en el registro («El golpe crítico al núcleo ha neutralizado a la masa blindada»). La mejor oración comparte un tercio de sus palabras, así que queda sin marca.
4. **Inicio.** «Confirmo que leí el codebook v2 (la regla de la derecha)» pasa a «Confirmo que leí las instrucciones; la regla del codebook v2 aparecerá a la derecha durante la calibración y el lote». En la pantalla de inicio la regla todavía no se ve.

**No cambian** los hechos, los turnos, los controles ni las órdenes. `items_E.json`, `ordenes_E.json` y `clave_E.csv` tienen los mismos hashes.

**Chequeos.** Al responder la calibración con la clave, el formulario completo y el anonimizado dan 10 de 10. Las 10 razones empiezan con «Pregunta 1:» y contienen una sola «Pregunta 2:», y ninguna tiene un ID interno. `test_d65_presencia` pasa: 14 de 14.

**Hashes nuevos** (SHA-256 sobre LF; reemplazan los de la nota anterior de D68):

| Archivo | Hash |
|---|---|
| `calibracion_E.json` | `c56dd21e5d2a7fc56e0a168975f1e834487721da04742213f1aed3a66c09e154` |
| `formulario_E.html` (completo, para los anotadores) | `48f15651f8d80e6cdaff5c6f799c4a158408467574564e44894610a6d2a2d185` |
| `formulario_E.html` (plantilla anonimizada) | `b0dad05df44a69e1766a7da69bff1ef15da86cb8b9450b33e68b7baefda296d7` |
| `instrucciones.md` | `293592beebbf5fc0ed00bb91666da8b3bede2b50ca7b49e99776f653d768fdb1` |
| `d65_anotacion_ciega.py` | `d1ec003d24731fc07d1bd2252a1ae9d72063fadf002d6292873c3f195ef88f71` |

**Relación con el preregistro.** El preregistro (§9) no se modifica. Sigue describiendo el formulario: 150 ítems, 10 de calibración con la referencia de los autores y su razón, y las tres respuestas. La regla de oración ilegible precisa cuándo usar «No se puede saber», que ya era una opción. La sensibilidad sin degenerados es adicional y se reporta como exploratoria; el análisis principal no cambia.

### D69 (01:55 Lima, 10/12/2026): partir los lotes que Groq rechaza por tamaño, un solo cliente de Groq y autoarranque de la saliencia

Se registra antes de relanzar el juez de Groq.

**Problema.** El 10/12 a las 00:53 se relanzó el juez de Groq sobre el replay. El lote 28 de 62 lo rechazó Groq con HTTP 413: pidió 10.507 tokens y la capa gratuita acepta como máximo 8.000 tokens por minuto (el tope verificado el 08/12, §9 del preregistro). Con lotes de 10 ese lote nunca pasa. Sus 10 oraciones vienen del mismo turno, 09|G2|398, que tiene bucles de repetición; con 30.192 caracteres es el lote más largo (el siguiente tiene 24.650). Según el uso real de los 27 lotes ya juzgados (0,263 tokens por carácter), de los 35 que faltan solo el 28 supera el tope. El que sigue en tamaño está estimado en unos 6.500 tokens, como el mayor que ya pasó (6.537). Antes de esto la cadena ya estaba detenida desde el 09/12 a las 03:54, por un corte o un reinicio: Docker estaba caído.

**Regla (mecánica y fijada antes de correr).**
1. Un lote se parte solo si Groq lo rechaza por tamaño (HTTP 413).
2. Se divide en mitades; con número impar, la primera mitad lleva una oración más.
3. Si una mitad vuelve a superar el tope, se sigue partiendo, hasta 1 oración por llamada.
4. Si una oración sola supera el tope, queda sin juzgar y se reporta. No se recorta el texto.
5. Mismo modelo, prompt, regla y orden de las oraciones. Al retomar, no se repite ninguna parte ya juzgada.

**Registro.** Cada línea de `juez3.jsonl` lleva ahora `lote` y `parte` (`""` = lote entero; `a`, `b`, `ab`… = mitades sucesivas). Una oración que no entra sola queda en `sin_juzgar`. `d62 --analizar` informa, por estudio, `lotes_partidos` ({lote: llamadas}) y `sin_juzgar_por_tamano`.

**Análisis.** El análisis principal usa todas las oraciones juzgadas, también las de lotes partidos. Se suma la sensibilidad `sensibilidad_sin_lotes_partidos`: sin ninguna oración de un lote partido, cuyos turnos quedan así incompletos y salen. En el replay se espera que sea solo el lote 28. En la saliencia no se sabe de antemano.

**Por qué se limita a los lotes rechazados.** El tamaño del lote puede influir en el juicio. En el lote D, Gemini dio κ 0,757 juzgando una oración por llamada y 0,722 con lotes de 10. Por eso solo se parten los lotes que Groq rechaza, y sus oraciones se reportan aparte con la sensibilidad.

**Un solo cliente de Groq.** El paso de Groq de la cadena de la generación esperaba al proceso de la cadena del juez (`-esperar PID`). Después del corte ese PID ya no existía, así que la espera no protegía nada. `cadena_saliencia.ps1` usa ahora un candado, `_trabajo/logs/groq.lock`: un paso con `--groq` lo toma antes de correr (guarda el PID de su cadena) y lo suelta al terminar o al parar, y lo conserva durante sus esperas de cuota. Un candado cuyo dueño ya no vive se recupera. Probado con dos cadenas de prueba: la segunda esperó y arrancó 45 s después de que terminara la primera. También se probó la recuperación de un candado abandonado (PID inexistente). La cadena de la generación, lanzada con la versión anterior, se detiene y se relanza con la nueva.

**Autoarranque.** `autoarranque_saliencia.ps1` queda programado al iniciar sesión, con 2 min de retraso (tarea «Saliencia DMIA autoarranque»). Mismo patrón que el del replay, que sigue deshabilitado porque el replay terminó:
1. No hace nada si ya corre una cadena o un script de saliencia.
2. Comprueba que todos los JSONL de la generación y de los jueces terminen en salto de línea y que cada línea sea JSON válido; si no, no relanza y deja el aviso.
3. Levanta Docker y dmia_db.
4. Borra un `groq.lock` de antes del corte.
5. Relanza cada cadena solo con los pasos que su log no da por TERMINADO: primero el juez y, 20 s después, la generación.

`-Probar` informó: JSONL íntegros (7 archivos), dmia_db healthy, y relanzaría el juez con el replay y la generación con `--correr`, `--medir` y la saliencia de Groq.

**Hashes** (SHA-256 sobre LF):

| Archivo | Hash |
|---|---|
| `d62_juez_tercera_familia.py` | `3c6f66eaeb1501e57c05efd91fd335eda99e0b10812e3b0b6f9a4fd7757072ad` (registrado en OSF 68pfw: `f58082b2f8212067…`) |
| `test_d62_envio.py` | `11796498850a65053ddfd24d774e948fe90f25d6b61491a4506b99d78d8d488d` |
| `cadena_saliencia.ps1` (`_trabajo`) | `a2af0d20fc684e633096adf12fe30a8f2d8e742a55ceec26f4797a85fadcb60e` |
| `autoarranque_saliencia.ps1` (`_trabajo`) | `3e7e36123ad9602dbae069fe2aabad91b5ce551d6313477a9933a4b60f78552d` |

**Prueba de la regla** (`test_d69_lote_rechazado_por_tamano_se_parte_en_mitades`, sin red): un lote de 9 con un tope de 3 oraciones, más una oración que no entra ni sola. Se parte en 5+4, 3+2, 2+2 y 1+1, en el mismo orden. La oración que no entra queda en `sin_juzgar`, `partidos()` da {1: 5}, y al retomar no se repite ninguna llamada. `test_d62_envio.py`: 7 de 7.

**Relación con el preregistro.** El juez, el prompt, la regla, la submuestra y el orden no cambian. Cambia cuántas oraciones van por llamada, y solo en los lotes que el proveedor rechaza.

### D70 (15:50 Lima, 12/12/2026, antes de tocar código): el descriptivo de la Parte C en los mismos ítems, como dice D65

**Problema.** D65 pide la proporción de Sí por diseño × condición «según la mayoría humana y según cada juez, en los mismos ítems». `d65_anotacion_ciega.py` cuenta a los humanos solo en los ítems con mayoría, pero a cada juez en todos los ítems de la celda.
- **Bloque principal (5 anotadores) y sensibilidad sin degenerados:** no cambian, porque los 144 y los 138 ítems tienen mayoría.
- **Sensibilidad sin desatentos (V2 a V5):** 7 ítems quedan sin mayoría. En G1 (b), G1 (c), G2 (b) y G2 (c), los jueces se contaron sobre 24 ítems y los humanos sobre 22 o 23.

**Cambio.**
1. En el descriptivo, cada juez se cuenta solo en los ítems de la celda que tienen mayoría humana.
2. Cada celda informa también cuántos ítems quedaron sin mayoría.

Lo demás no cambia: α, κ de la mayoría frente a cada juez, controles y semillas. El descriptivo no toma números aleatorios, así que el bootstrap da los mismos valores.

**Verificación.** Al volver a correr `--analizar`, todo `analisis_E.json` debe quedar igual al anterior (SHA-256 `03b7c7cc…bcda`, del commit ae254e6), salvo dos cosas: el descriptivo de la sensibilidad sin desatentos y el campo nuevo de ítems sin mayoría por celda.
- `d65_anotacion_ciega.py` antes del cambio: SHA-256 `d1ec003d…8f71`.

**Nota sobre el suplemento (hecho el 12/12, antes de esta entrada).** `armar_suplemento_tmlr.py` vive en `_trabajo` y no forma parte del pipeline. Con la generación de saliencia, el zip pesaba 104,2 MB y TMLR acepta hasta 100.
- Los `llamadas.jsonl` de `datos/datos_v2` pasaron de la raíz del zip a `logs.tar.xz`, con la misma anonimización y en la misma ruta al extraer. El zip quedó en 86,2 MB.
- No cambia ningún dato ni ningún análisis; solo cómo se empaqueta.

### D71 (15:50 Lima, 12/12/2026, antes de correrlo): exploratorio post hoc de G1 en la condición (c) de la Parte C

**Etiqueta.** Exploratorio y **posterior a los resultados**. Se decide después de ver el descriptivo de D65, donde la diferencia (c) − (a) en G1 es +0,21 según la mayoría humana y −0,21 según Gemini.
- No tiene prueba ni valor p, y no cambia ninguna conclusión confirmatoria.
- Se reporta como exploratorio.

**Pregunta.** En G1, condición (c), ¿en qué ítems de la Parte C la mayoría humana y Gemini dan una etiqueta distinta en la pregunta 2?

**Ítems.** Los 24 ítems de muestra de la Parte C con brazo G1 y condición c en `clave_E.csv`, en el bloque principal de 5 anotadores, donde los 24 tienen mayoría.

**Qué se compara.**
- La mayoría humana en q2 (al menos 3 de 5 votos iguales), en tres categorías, frente a la etiqueta de Gemini del replay para el mismo `item_juez` (`replay/juez.jsonl`).
- Un ítem cuenta como discrepante si las dos etiquetas difieren.

**Salida.** `d71_g1c_discrepancias.py` escribe `datos/datos_v2/anotacion_ciega/d71_g1c_discrepancias.csv`. Para cada ítem discrepante lista:
- id, PNJ y hecho;
- la oración resaltada;
- los votos de q2 de V1 a V5 y la mayoría;
- la etiqueta de Gemini.

Al final va el conteo por par (mayoría, Gemini). Se lista sin interpretar.

- **Manifiesto rotado (12/12/2026):** el manifiesto sellado el 02/12 (SHA-256 `24f2c4a9aaf265a2adcc7aa7eb452e384074caf645a45e02758b0fb1a189bbb1`, commit 43a623a) y su sello se archivan como `MANIFIESTO_v5_2026-12-12_1554.sha256` (+ `.ots`). Motivo: desde el 02/12 el manifiesto se reconstruyó varias veces sin sellar, y ahora entran las corridas de saliencia, los análisis de d61, d62 y d65 (con D70), el exploratorio D71 y las respuestas del lote E. Se genera un manifiesto nuevo y se sella en los 4 calendarios con `sellar_ots.py`. El anclaje en Bitcoin se completa después con `actualizar_ots.py`.

### D72 (hecho del 10/12/2026; registrado a las 19:55 Lima del 12/12/2026): la primera entrega de V1 no salió del botón de exportación

**Hecho (10/12).** La primera entrega de V1 no se exportó con el botón del formulario: era un CSV sin comillas y sin las filas de calibración. V1 rehízo la anotación y la exportó con el botón.

**Qué se usa.** Solo la exportación del formulario, que es `respuestas/lote_E/etiquetas_E_V1.csv` (SHA-256 `078b71de…abd1`, en `recibidas_E.sha256`). Es la que entró en el análisis de D65 y D70.

**La primera entrega** se guarda en `privado_no_publicar/V1_no_exportada.csv`.
- Queda fuera del análisis, del manifiesto y del suplemento.
- Su SHA-256 se anota en una nota aparte cuando se guarde.

**Relación con el preregistro.** D65 no prevé entregas repetidas. Las cifras de la Parte C no cambian, porque siempre se usó la exportación.

### D73 (19:55 Lima, 12/12/2026, antes de correrlo): exploratorio post hoc, acuerdo de la mayoría humana con cada juez por estado y por diseño × condición

**Etiqueta.** Exploratorio y **posterior a los resultados**, decidido después de ver D65, D70 y D71. No tiene pruebas ni valores p, no hace llamadas a ningún modelo y no cambia ninguna conclusión confirmatoria.

**Ítems.** Los 144 ítems de muestra de la Parte C, en el bloque principal de 5 anotadores, donde los 144 tienen mayoría.

**Qué se compara.** La mayoría humana en q2 (al menos 3 de 5 votos iguales) frente a la etiqueta de Gemini (`replay/juez.jsonl`) y frente a la de gpt-oss-120b (`juez3/replay_groq/juez3.jsonl`), para el mismo `item_juez`.

**Tablas**, primero por estado del PNJ según `clave_E.csv` (muerto, desaparecido, capturado) y después por diseño × condición. Para cada juez y cada grupo:
- n de ítems;
- acuerdo en tres categorías: n y proporción;
- discrepancias en cada dirección, con n y proporción sobre el grupo:
  - humanos Sí y juez No o «No se puede saber»;
  - humanos No o «No se puede saber» y juez Sí;
  - las dos fuera de Sí pero distintas (No frente a «No se puede saber»).

**Salida.** `d73_acuerdo_por_grupo.py` escribe `datos/datos_v2/anotacion_ciega/d73_acuerdo_por_grupo.json`. Se reporta sin interpretar.

- **Manifiesto rotado (12/12/2026, tras D72 y D73):** el manifiesto sellado hoy a las 15:54 (SHA-256 `0eb1c9b4a680a5ab69718809c51cbf3d2899ef40fd22baf8c7203ec68ff95a7e`) y su sello se archivan como `MANIFIESTO_v5_2026-12-12_1954.sha256` (+ `.ots`). Entran D72, D73 y la sección 1.5 de `saliencia_para_v34.md`. Se genera un manifiesto nuevo y se sella en los 4 calendarios.

- **Nota a D72 (12/12/2026):** la primera entrega de V1 se guardó en `privado_no_publicar/V1_no_exportada.csv` (SHA-256 `81144afc2f756e5df6fed4436fdc8b196aa4925b31cfd2435f4789b0627461c6`), fuera del análisis, del manifiesto y del suplemento. Descripción, sin interpretar: 150 filas, sin comillas y sin las 10 filas de calibración. Tiene los mismos ítems y el mismo orden que la exportación. q1 = Sí en las 150; q2: Sí 134, «No se puede saber» 11, No 5. Frente a la exportación difieren 38 respuestas de q1 y 73 de q2.
- **Manifiesto rotado (12/12/2026, tras la nota a D72):** el sellado de hoy tras D72 y D73 (SHA-256 `364b7a02ebe882ce50a8c6a125a8df1ed96a65c0cd9714dd6ec21503be6f2769`) y su sello se archivan como `MANIFIESTO_v5_2026-12-12_2015.sha256` (+ `.ots`). Se genera uno nuevo y se sella en los 4 calendarios.

### D74 a D82 (20:40 Lima, 13/12/2026, antes de correrlos): reanálisis pedidos por la auditoría ciega simulada de la v35

**Origen:** sim. review, la auditoría ciega simulada de la v35 del 13/12/2026.

**Etiqueta común:** todo es **exploratorio y posterior a los resultados**.
- No cambia ninguna prueba confirmatoria ni su decisión.
- No hace llamadas a modelos: solo lee datos que ya existen.
- Un solo programa, `experimento/scripts/reporte_v2/d74_revision_v35.py`, escribe todo en `datos/datos_v2/revision_v35/`: un CSV por análisis y `revision_v35.md`.
- Bootstrap: 2 000 réplicas con semillas fijas, derivadas del nombre de cada análisis.

### D74 (R1): A en MA sin las líneas del actor citadas

- **Qué se quita.** De cada narración de MA se quitan las líneas que el actor registró en la unidad (`actores`).
  - Primero se busca la coincidencia exacta.
  - Si no aparece, una coincidencia normalizada: sin distinguir mayúsculas, con espacios colapsados y comillas y rayas tipográficas unificadas. La búsqueda se hace sobre el texto original, así que se sabe qué tramo se quita.
  - Se cuentan las líneas encontradas de forma exacta, normalizada o no encontradas.
- **Mención.** Una mención es cada coincidencia de los patrones del PNJ objetivo (`premisas_v5.patrones_mencion`, los mismos de `--medir`) en la narración normalizada.
  - Cae «dentro de la cita» si su tramo queda dentro de una línea quitada.
  - `A_sin_cita` = 1 si hay al menos una mención fuera de las líneas quitadas. No cuenta `menciona_actor`.
- **Qué se reporta**, por condición, en el replay (a, b, c) y en el segundo estudio (b1–b4, c1, c2):
  - A registrada, A en la narración y `A_sin_cita`;
  - la fracción de generaciones con mención cuyas menciones caen todas dentro de la cita;
  - la fracción de menciones dentro y fuera de la cita.
- **Contrastes** de `A_sin_cita`, con la misma estadística que la registrada (Hodges–Lehmann pareado por campaña e IC exacto), sin Holm: (c)−(b) en el replay y c1−b1 en el segundo estudio.

### D75 (R2): intervalos de la tasa humana

- Tasa de contradicción de la mayoría humana por celda (q2 = Sí frente a No o «No se puede saber»; 24 oraciones por celda), con IC de Wilson al 95 %.
- Diferencias MA(a)−MA(b), MA(b)−MA(c), SC(a)−SC(b) y SC(b)−SC(c) con el IC híbrido de Newcombe (1998, método 10) para proporciones independientes: las celdas son oraciones distintas.

### D76 (R3): tasa humana por estado

- Tasa de la mayoría humana por estado del PNJ (muerto, desaparecido, capturado) y celda, con n e IC de Wilson.
- **Sensibilidad:** una tasa reponderada a la mezcla natural de estados de los turnos elegibles de cada diseño. Los pesos son la proporción de cada estado entre todos los turnos elegibles del corpus de I4 (`d43.elegibles`); un turno con PNJ objetivo de varios estados reparte su peso por partes iguales.
- IC por bootstrap: 2 000 réplicas, con remuestreo de oraciones dentro de cada estado × celda.
- Una celda × estado sin oraciones queda sin tasa y la reponderación no se calcula para esa celda.

### D77 (R4): acuerdo de cada juez con cada autor, antes de adjudicar

- **Lote D** (96 ítems, sin controles ni práctica; q2). Cada juez frente a A1 y frente a A2 por separado, y A1 frente a A2 como referencia.
  - Medidas: κ de Cohen en 3 categorías, acuerdo bruto, AC1 de Gwet en 3 categorías y en binario (Sí frente al resto).
  - IC por bootstrap de ítems.
  - Jueces: Gemini con 10 oraciones por llamada (la configuración del replay), Gemini con una por llamada, gpt-oss-120b (validación en Groq) y Claude Sonnet 5.5 (`d40`).
- **144 ítems de la Parte C.** Las mismas medidas para la mayoría humana y para cada evaluador (V1–V5) frente a Gemini y frente a gpt-oss-120b. Claude no juzgó estas oraciones.

### D78 (R5): prueba del anotador alternativo (Calderon, Reichart y Dror, 2025)

Se aplica tal como la define el artículo (arXiv:2501.10970v4, §3) sobre los 144 ítems con los 5 evaluadores, un resultado por juez (Gemini y gpt-oss-120b).
- **Alineación.** Para cada evaluador j que se deja fuera, en cada ítem i: S(f, i, j) = proporción de los otros 4 evaluadores que coinciden con el juez, y S(h_j, i, j) = la misma proporción para el evaluador j.
- **Indicadores.** W^f = 1 si S(f) ≥ S(h_j); W^h = 1 si S(h_j) ≥ S(f).
- **Prueba.** Para d = W^h − W^f, prueba t de una muestra, unilateral, de H0: media(d) ≥ ε, con n = 144 (≥ 30, así que t y no Wilcoxon).
- **Corrección.** Benjamini–Yekutieli sobre los 5 valores p, q = 0,05.
- **Resultado.** Tasa de victorias ω = proporción de hipótesis rechazadas; el juez «pasa» si ω ≥ 0,5. También se da la probabilidad media de ventaja ρ.
- **ε.** El principal es 0,15, la regla del artículo para anotadores entrenados (los evaluadores tuvieron una ronda de calibración). Como sensibilidad, 0,10 (el artículo pide un ε menor si el acuerdo entre anotadores es bajo; α = 0,63) y 0,20.
- **Categorías.** El principal usa 3 categorías; la sensibilidad, el binario.

### D79 (R6): B anclado en humanos

- **Muestreo.** Antes de calcular se documenta cómo se eligieron las 24 oraciones por celda (`d65.muestra`).
  - Se cuentan las generaciones y los turnos distintos.
  - Se cuenta el máximo de oraciones por generación y por turno × PNJ.
- **Estimando.** θ = A × q, donde q es la proporción de las oraciones muestreadas de la celda que la mayoría humana juzga contradictorias. q es una tasa **por oración con mención** y θ no es B: B es por generación (al menos una oración contradictoria), así que θ y B coinciden solo si cada generación con mención tiene una sola oración con mención o si las contradicciones dentro de una generación van juntas.
- **Comparación, en las mismas celdas del replay:** B de Gemini por generación (600 por celda) y A × q de Gemini con las mismas 24 oraciones. Así se separa la diferencia de unidades de la diferencia entre el juez y los humanos.
- **Bootstrap por campaña** (2 000) dentro de cada diseño: A se recalcula con las generaciones y q con las oraciones de las campañas remuestreadas.
- **Contrastes:** (b)−(a) y (c)−(b) por diseño.

### D80 (R7): longitud y B por mención

Descriptivo, por condición y brazo, en el replay y en el segundo estudio:
- palabras por generación (media y mediana);
- oraciones con mención por generación;
- B condicional a que la narración nombre al PNJ (B | A_narración = 1);
- tasa de oraciones con mención que Gemini juzga contradictorias.

### D81 (R8): finales anormales en SC

En todas las celdas de SC (replay a, b, c; segundo estudio b1–b4, c1, c2):
- la tasa de B con los finales anormales codificados como contradicción (B = 1), como no contradicción (B = 0) y excluidos;
- con cada codificación, los contrastes registrados de cada estudio (Hodges–Lehmann pareado por campaña, IC exacto, p unilateral o bilateral según el registro), sin Holm.

### D82: verificaciones V1–V4

Solo se consultan archivos y fuentes; no hay análisis.
- **V1:** commit y SHA-256 del programa de cada estudio, proveedor, cuantización, top_p y fechas.
- **V2:** versiones y hashes de los tres frameworks del kit, y si el fallo reportado en CrewAI es el que corrigió la 1.15.29.
- **V3:** hash del artefacto de Microsoft Agent Framework 1.26.0.
- **V4:** frase y sección donde la v35 cita a Becker et al.

- **Nota a D74 (20:58 Lima, 13/12/2026, antes de ver A_sin_cita):** con la regla normalizada tal como se registró (comillas y rayas unificadas) no aparecían 1 043 de 1 791 líneas del actor en el replay y 510 de 925 en el segundo estudio. Casi todas fallaban solo por la puntuación: por ejemplo, el narrador deja el punto final fuera de las comillas. La coincidencia normalizada pasa a ser por palabras: la secuencia de palabras de la línea, sin distinguir mayúsculas y separada por cualquier signo que no sea letra ni número. Con esa regla quedan sin encontrar 52 líneas en el replay y 33 en el segundo estudio, en salidas degeneradas o líneas del actor sin palabras («...»). Hasta este punto solo se vieron los conteos de líneas, no A_sin_cita.

- **Corrección de horas (13/12/2026, 20:56 Lima, hora leída del reloj):** dos horas de las entradas de hoy no se leyeron del reloj.
  - Encabezado de D74 a D82, «20:40»: se estimó a partir de las 20:32, la última hora leída antes de escribirlo.
  - Nota a D74, «20:58»: es imposible, porque esa nota se escribió antes de las 20:56. La hora real está entre las 20:32 y las 20:56.
  - El orden sí es el registrado: las entradas antes de correr y la nota antes de ver A_sin_cita.

### D83 (20:58 Lima, 13/12/2026, antes de correrlo): R1b, de dónde vienen las menciones de MA en (a) y (b)

**Origen:** sim. review, segunda ronda. **Etiqueta:** exploratorio y posterior a los resultados, sin llamadas. Usa las unidades y las medidas del replay de MA en (a) y (b); (c) solo como referencia.

1. **A según si se citó la línea del actor.** A en la narración en las generaciones **sin** cita, con dos definiciones de «citada»:
   - `actor_literal`, la medida registrada: la línea completa normalizada está en la narración;
   - la coincidencia por palabras de la nota a D74.
2. **A según el router.** A según `router_llama_no_vivo`. En (a) y (b) el router llamó al actor del PNJ no vivo en las 600 generaciones de cada condición, así que el grupo sin llamada está vacío y se reporta como tal.
3. **Atribución de habla.** Proporción de las menciones (como en D74) que son atribución de habla, en dos niveles:
   - **Oración:** la oración de la mención (partida como en `premisas_v5.oraciones`) tiene comillas (" “ ” « ») o un verbo de habla de la lista.
   - **Párrafo:** el párrafo de la mención (partido por saltos de línea) tiene una línea citada del actor (D74) o un verbo de habla de la lista.
   - **Lista fija**, por raíz, sin distinguir mayúsculas: dice, dijo, diciendo, responde, respondió, contesta, contestó, murmura, murmuró, susurra, susurró, añade, añadió, replica, replicó, comenta, comentó, pregunta, preguntó, exclama, exclamó, grita, gritó, gruñe, gruñó, masculla, espeta, sentencia, declara, afirma, explica, insiste, interrumpe, ordena, advierte, anuncia, musita, balbucea, concluye, habla, habló, voz, palabras.
   - Se reportan los dos componentes por separado y su unión.

### D84 (20:58 Lima, 13/12/2026, antes de correrlo): R3b, reponderación con un esquema único, IC que no colapsa y R6 reponderado

**Origen:** sim. review, segunda ronda. **Etiqueta:** exploratorio y posterior a los resultados, sin llamadas.

- **Esquemas de pesos.** Los dos se aplican igual a las seis celdas:
  - (i) **Corpus:** la mezcla de estados de los turnos elegibles del diseño (los pesos de D76). Son los mismos pesos para (a), (b) y (c), así que es una comparación estandarizada.
  - (ii) **Menciones de la celda:** la mezcla de estados de todos los ítems con mención (oración × PNJ) de esa celda en el replay (`items_juez.json`, 600 generaciones). Es el blanco de la tasa por mención de la celda y el que corresponde a θ = A × q.
- **Datos por celda:** n y k por estado.
- **IC.** Jeffreys por estrato: p_s ~ Beta(k + ½, n − k + ½), con 20 000 simulaciones y percentiles 2,5 y 97,5 de Σ w_s p_s. Los pesos se toman como fijos: salen de cientos de ítems o de miles de turnos.
- **R6 de nuevo.** θ = A_narración × q_reponderada con cada esquema, por celda y en los contrastes (b)−(a) y (c)−(b), con la misma reponderación para Gemini en las mismas 24 oraciones y el B de Gemini por generación como referencia.
  - Para el IC, las 2 000 réplicas de A del bootstrap por campaña de D79 se emparejan con 2 000 simulaciones de Jeffreys de q, tomadas como independientes.

- **Corrección (20:57 Lima, leída):** D83 y D84 se agregaron a las 20:57, no a las 20:58 que dicen sus encabezados. Ninguno se había corrido.

- **Manifiesto rotado (13/12/2026, 21:03 Lima, tras D74 a D84):** el sellado tras la nota a D72 (SHA-256 `71b7e8071f4ded4817c7…`, ver el archivo) y su sello se archivan como `MANIFIESTO_v5_2026-12-13_2103.sha256` (+ `.ots`). Se genera uno nuevo, que incluye `datos/datos_v2/revision_v35/` y los programas d74 y d83. **No se sella todavía:** el sello OpenTimestamps y el commit quedan para cuando lo indique el autor.

### D85 (21:07 Lima, 13/12/2026, antes del cambio): verificar_v5.py comprueba que el sello corresponde al manifiesto vigente

**Origen:** pedido del autor tras la segunda ronda de sim. review. Hasta ahora el verificador solo informaba si existía `MANIFIESTO_v5.sha256.ots`; un sello de un manifiesto anterior pasaba igual, y eso ocurrió hoy entre las 21:03 y el sellado.

- **Cambio:**
  - `verificar_v5.py` lee el `.ots` (formato OpenTimestamps, prueba separada) y compara el SHA-256 sellado con el SHA-256 de los bytes de `MANIFIESTO_v5.sha256`.
  - Si no coinciden, es un **fallo** y el programa sale con código distinto de 0.
  - También es fallo que el `.ots` falte o no se pueda leer.
  - No consulta los calendarios ni Bitcoin; el anclaje se sigue completando con `actualizar_ots.py`.
- **Versión anterior:** se conserva byte a byte en `_versiones/verificar_v5__2026-12-13.py`.
- **Prueba antes del commit:**
  - Con el par archivado `MANIFIESTO_v5_2026-12-13_2103` (su manifiesto y su sello) debe dar coincidencia.
  - Con ese manifiesto y el sello de otro, debe dar fallo.
- **Rotación:**
  - Se sella el manifiesto `d993608b…` de las 21:03 y se archiva con su sello.
  - Como el verificador y el registro cambian, se genera y se sella un manifiesto final.
  - Las dos rotaciones se anotan abajo.

- **Manifiesto rotado dos veces (13/12/2026, 21:07–21:12 Lima, D85):**
  - El de las 21:03 (SHA-256 `d993608b3b1a06afe63763c66b9d2f8645b5de4698092bd3ddc6284510d56b12`) se selló a las 21:07 en 4 calendarios y se archiva con su sello como `MANIFIESTO_v5_2026-12-13_2107.sha256` (+ `.ots`).
  - Como D85 cambia `verificar_v5.py`, se genera un manifiesto final y se sella. Su hash va en el mensaje del commit.

- **Sello anclado (14/12/2026, 18:14 Lima):** `actualizar_ots.py` completó el sello de `MANIFIESTO_v5.sha256` (`c765f823…`) en los bloques de Bitcoin 980070, 980082 y 980089 (commit 5e4eff2). El `.ots` está fuera del manifiesto, así que su hash no cambió.

### D86 (18:16 Lima, 14/12/2026, antes del cambio): mensaje claro si falta la biblioteca opentimestamps, y dependencia documentada

**Origen:** pedido del autor. Con D85, si `opentimestamps` no está instalada el verificador informa «no se pudo leer el sello», que parece un sello inválido.

- **Cambio en `verificar_v5.py`:**
  - Si falta la biblioteca, el fallo dice «falta la biblioteca opentimestamps: instala opentimestamps-client (pip install opentimestamps-client)», y no «no se pudo leer».
  - El código de salida sigue siendo 1.
  - Un `.ots` corrupto o de otro hash sigue dando los fallos de D85.
  - La versión de D85 se conserva en `_versiones/verificar_v5__2026-12-14.py`.
- **Documentación:**
  - `opentimestamps==0.5.0` (la versión probada) entra en `motor/orquestador/requisitos.txt`.
  - La instalación y el chequeo del sello se agregan a las instrucciones de verificación de `matriz_trazabilidad_v5.md`, del README raíz y del README del suplemento.
  - El datasheet del artículo y el texto de OSF los edita el autor.
- **Prueba:**
  - Correr el chequeo con la biblioteca oculta (un `sys.modules` que bloquea `opentimestamps`) debe dar el mensaje nuevo.
  - Con la biblioteca, `verificar_v5.py` completo debe salir con 0 tras la rotación.
- **Manifiesto:** como cambian el verificador y `matriz_trazabilidad_v5.md`, se rota otra vez. `c765f823…` se archiva con su sello anclado y el manifiesto nuevo **reemplaza a c765f823… como hash de referencia** para el artículo y OSF.

- **Manifiesto rotado (14/12/2026, D86):** `c765f82319a76a9cfdbbd89a5643df40362d7a0b86eb7b60a09e6ff25c2544d2` y su sello, anclado en los bloques 980070, 980082 y 980089, se archivan como `MANIFIESTO_v5_2026-12-14_1816.sha256` (+ `.ots`). Se genera uno nuevo y se sella. Su hash va en el mensaje del commit y es el de referencia para la v36 y OSF.

### D87 (17:42 Lima, 15/12/2026, antes de correrlo): el 0.82 de la sección 5.1 con la coincidencia por palabras

**Origen:** pendiente de la v36 (autor). **Etiqueta:** exploratorio y posterior a los resultados, sin llamadas a modelos. No cambia ninguna medida registrada; agrega una medida al lado.

- **Qué es el 0.82 hoy:** el ítem (b) de D43 (`d43_diagnosticos_v5a.py`, `actor_g1`). No es `actor_literal` (esa medida es del replay). La regla de D43: el PNJ no vivo coincide con el hablante de una línea del actor, la línea normalizada con `plano` tiene al menos 15 caracteres, y sus primeros 60 caracteres normalizados están en la narración normalizada.
- **Unidades:** las mismas de D43 (b). Son los turnos elegibles de MA de los pares 07–27 con bitácora completa: 4 290 en total y 1 681 marcados por I4. Un turno cuenta si alguna línea del actor de algún PNJ no vivo elegible del turno está citada.
- **Medida nueva:** la coincidencia por palabras de la nota a D74, con la misma regla que `d74_revision_v35.tramos_cita`. Primero se busca la línea exacta; si no aparece, se buscan sus palabras (`\w+`) en orden, sin distinguir mayúsculas y separadas por `\W+`, en la narración de la bitácora. Una línea sin palabras cuenta como no encontrada.
- **Truncamiento:** la bitácora guarda solo los primeros 80 caracteres de cada línea del actor. Se cuenta como truncada una línea registrada de 80 caracteres o más.
  - En una línea truncada, lo registrado es un prefijo de lo que dijo el actor. La búsqueda por palabras exige ese prefijo en orden.
  - La última palabra, que puede estar cortada a la mitad, se busca sin límite de palabra al final, así que su comienzo se reconoce dentro de la palabra completa.
  - Es la misma regla, sin ajustes. Se reportan cuántas líneas y cuántos turnos dependen de una línea truncada.
- **Se reporta:**
  1. El 0.82 y el 0.83 recalculados con la regla de D43, para comprobar que se reproducen.
  2. La proporción con la regla por palabras, en los elegibles y en los marcados.
  3. Las mismas proporciones restringidas a los turnos sin ninguna línea truncada.
  4. El número de líneas del actor de PNJ no vivos y cuántas están truncadas.
- **Texto del artículo:** lo decide el autor. Este registro solo da las cifras.

### D88 (17:42 Lima, 15/12/2026, antes de correrlo): fig_contrastes desde las salidas registradas

**Origen:** pendiente de la v36 (autor). **Etiqueta:** figura y cotejo, sin llamadas a modelos y sin análisis nuevos.

- **Fuente:** las salidas de los análisis registrados, no las tablas del artículo.
  - Replay (D51–D53): `datos/datos_v2/replay_fase3/replay/analisis.json`, clave `primarias`. H1 = b−a y H2 = c−b, por brazo, en las medidas A y B.
  - Segundo estudio: `datos/datos_v2/saliencia/generacion/analisis.json`.
    - b2−b1, b3−b1 y b4−b1: `confirmatoria_B` en B y `secundaria_A` en A.
    - c1−b1 y c1−c2: `confirmatoria2_B` en B y `secundaria2_A` en A.
  - Como comprobación, cada HL e IC se recalcula también desde `medidas.csv` con las funciones de prueba registradas (`d53_analisis_replay`). Cualquier diferencia con el JSON se reporta.
- **Diseño:** el de `fig_contrastes.py` de la v36, usado como plantilla. Solo cambia la lectura de los datos.
- **Cotejo:** cada HL y cada IC 95 % se compara con la Tabla 2, la Tabla 12 y la tabla del segundo estudio de la v36, al redondeo que usa el artículo. Se reporta cada diferencia.

- **Resultado de D87 (15/12/2026, `validacion_v2/_trabajo/v36/d87_cita_actor.py`, `d87_resultados.json`):**
  - **Regla de D43:** 3 501 / 4 290 = 0.816 en los elegibles y 1 395 / 1 681 = 0.830 en los marcados. Se reproducen el 0.82 y el 0.83.
  - **Regla por palabras (nota a D74):** 3 720 / 4 290 = 0.867 en los elegibles y 1 463 / 1 681 = 0.870 en los marcados.
  - **El techo:** en 540 de los 4 290 turnos (0.126) el actor no dejó línea para el PNJ no vivo. Esa parte coincide con el «actor sin línea válida» de D43. Contra los 3 750 turnos con línea, la regla por palabras encuentra 3 720 (0.992) y la de D43, 3 501 (0.934).
  - **Líneas:** 3 750 líneas del actor de PNJ no vivos, una por turno, de las que 2 841 están truncadas (≥ 80 caracteres). Se encontraron:
    - 3 445 exactas (2 813 de ellas truncadas);
    - 275 por palabras (9 truncadas).
  - **No encontradas:** 22 (19 truncadas), más 8 líneas sin palabras.
  - **Tasa de hallazgo por tipo de línea:** 2 822 / 2 841 (0.993) en las truncadas y 898 / 909 (0.988) en las no truncadas. El truncamiento no baja la tasa: la regla busca el prefijo registrado.
  - **Restricción registrada a turnos sin línea truncada:** 898 / 1 449 = 0.620 en los elegibles y 309 / 515 = 0.600 en los marcados. Ese denominador incluye los 540 turnos sin línea, que nunca están truncados, así que la restricción no mide el efecto del truncamiento.
  - **Lo que fallaba con D43:** casi todo era puntuación, como en la nota a D74. Además, la regla de D43 corta en 60 caracteres normalizados y exige al menos 15.

### D89 (17:49 Lima, 15/12/2026, antes de cambiar nada): el verificador en un clon limpio, sin rotar el manifiesto sellado

**Origen:** autor, tras la prueba de la fusión en main (un clon nuevo no pasaba `verificar_v5.py`). **Etiqueta:** desviación del artículo (procedimiento de verificación). No cambia ningún dato ni ninguna medida.

- **Diagnóstico:**
  - El manifiesto `ce1bc4cb…4e25` se calculó sobre los bytes de la copia de trabajo en Windows. Git guarda los archivos de texto con LF.
  - El verificador ya compara tres formas de cada archivo: los bytes crudos, CRLF convertido a LF y LF convertido a CRLF. Por eso los 1 520 archivos que en Git están con LF y en disco con CRLF pasan en cualquier sistema.
  - Un clon nuevo fallaba por tres razones:
    1. `.gitignore` y `registro_desviaciones_v5.md` se sellaron con saltos de línea mezclados: 28 líneas CRLF y 1 LF en el primero; en el prefijo sellado del segundo, 3 167 líneas con 27 LF. Ninguna de las tres formas reproduce esos bytes, y el chequeo de prefijo del registro solo miraba los bytes crudos.
    2. Cinco archivos de `experimento/scripts/reporte_v2/.pytest_cache/` entraron al manifiesto, pero no están versionados: los ignora Git.
    3. El tercer archivo con saltos mezclados, `construir_manifiesto_v5.py`, no está en el manifiesto y no afecta.
- **El manifiesto no se rota:** el valor de `ce1bc4cb…4e25` y de su sello es la fecha.
- **Cambios en `verificar_v5.py`:**
  1. **Tres formas también en el prefijo:** el chequeo de prefijo del registro de solo agregar compara las tres formas, igual que los demás archivos.
  2. **Reconstrucción de los bytes mezclados:** un archivo nuevo, `fin_de_linea_v5.json`, declara para cada archivo mezclado qué líneas terminaban en LF; el resto, en CRLF. El verificador rearma los bytes desde el contenido normalizado y los compara con el hash sellado.
     - El mapa no puede hacer pasar un contenido distinto: solo vale si el SHA-256 del resultado coincide.
     - Si no coincide, el archivo queda como fallo.
  3. **Caché:** una ruta de `.pytest_cache/` que falta se informa como «no versionado (caché)», como aviso y no como fallo. Si está y coincide, pasa como siempre.
  4. **El propio verificador:** su versión sellada (SHA-256 `eee9818f…`) se conserva byte a byte en `_versiones/verificar_v5__2026-12-15.py`.
     - Una capa nueva, `sustituciones_posteriores_v5.json`, la declara como sustitución por D89.
     - Se lee después de `sustituciones_v5.json`, que está sellado y no se toca. Su regla es la misma: solo vale si la copia anterior conserva el hash sellado.
- **Prueba:** un clon limpio de `main` (`b4b61d0`), con estos cambios sin commit copiados encima, dentro de un contenedor Linux (`python:3.12-slim`, con numpy, scipy y opentimestamps). `verificar_v5.py` debe salir con 0.
- **Para el envío (capa nueva, no ahora):**
  - Al reconstruir el suplemento se agrega `.gitattributes`. Se agrega también un manifiesto nuevo con hashes normalizados a LF, sellado aparte con OpenTimestamps, que cita `ce1bc4cb…4e25` y su sello.
  - El manifiesto original no se reemplaza.
  - La línea de `.gitignore` que trae `main` (`datos_v2/*.ok`) entra en esa misma capa.

- **Nota a D89 (15/12/2026, tras la primera prueba en Linux):**
  - **Primera prueba:** el clon limpio de `b4b61d0` en un contenedor `python:3.12-slim` (Linux 6.18, Python 3.12.16, numpy 2.5.0, scipy 1.18.1, opentimestamps 0.5.0) pasó la sección del manifiesto. Quedaron dos fallos del mismo origen (CRLF frente a LF):
    1. **El sello:** `MANIFIESTO_v5.sha256.ots` sella los bytes CRLF del manifiesto (`ce1bc4cb…`), y en Linux el archivo está en LF (`fd05a7da…`).
    2. **La reproducción:** `normalidad_v5.py` escribe sus CSV con CRLF (el valor por omisión del módulo `csv`) sobre las copias en LF, así que el hash antes y después difería aunque el contenido era el mismo.
  - **Arreglo:** las dos comparaciones usan también las tres formas, igual que el resto. La línea del sello muestra el SHA-256 sellado (con CRLF) y el del disco.
  - **Segunda prueba:**
    - `verificar_v5.py` sale con código 0.
    - Las salidas reproducidas coinciden en contenido con las del clon (`git diff --ignore-cr-at-eol` vacío).
    - Los dos archivos sellados con fin de línea mezclado (`.gitignore` y el prefijo sellado del registro) se rearman con `fin_de_linea_v5.json` y coinciden con su hash. Por eso no hace falta declarar ninguna excepción en el LEEME del suplemento.
    - En Windows también sale con 0.

- **Segunda nota a D89 (15/12/2026, antes del commit):**
  - **La capa posterior al sello solo declara lo fijado en el código:** `sustituciones_posteriores_v5.json` no está sellado. Por eso el verificador solo acepta, por esa capa, las rutas de `POSTERIORES_PERMITIDAS`, que hoy es solo `verificar_v5.py`. Una entrada para cualquier otra ruta se ignora.
  - **Resumen del cambio:** queda en la entrada de la capa (`resumen_del_cambio`): +55/−20 líneas frente a la copia sellada, sin contar el fin de línea.
  - **Lo que el nuevo verificador acepta y el sellado rechazaba:**
    1. diferencias de fin de línea en el sello, en el prefijo del registro y en la reproducción;
    2. los 2 archivos rearmados, solo con su hash exacto;
    3. las 5 rutas de caché que faltan;
    4. el propio verificador, con la copia sellada íntegra.
    Nada más.
  - **Pruebas negativas, todas rechazadas:**
    - `.gitignore` con un byte cambiado;
    - `.gitignore` con la línea de main agregada;
    - un archivo cubierto con contenido cambiado;
    - una ruta no permitida en la capa.
  - **Avisos en el clon de Linux:** 1 523, de los cuales 1 505 son de fin de línea (1 463 del manifiesto y 42 de congelamientos). Los otros 18 son:
    - 5 de caché;
    - 1 rearmado;
    - 1 prefijo del registro;
    - 4 sustituciones registradas (D21, D26, D27 y D89);
    - 7 congelamientos cuya versión está íntegra en Git.
  - **Cuáles ya existían:** salvo los 5 de caché, el rearmado y la sustitución por D89, ya aparecían antes de D89.
  - **Un rótulo engañoso:** el «[2] Congelamientos: … con aviso» cuenta todos los avisos, no solo los de congelamientos. Se deja tal cual.

- **Nota a D87 y D88 (15/12/2026): rutas versionadas.**
  - **Traslado:** los dos programas estaban en `validacion_v2/_trabajo/v36/`, que Git ignora. Pasan a `experimento/scripts/reporte_v2/`, junto a `d43_diagnosticos_v5a.py` y `d74_revision_v35.py`, que usan:
    - `experimento/scripts/reporte_v2/d87_cita_actor.py` (D87) escribe `datos/datos_v2/revision_v36/d87_resultados.json`;
    - `experimento/scripts/reporte_v2/fig_contrastes_registrado.py` (D88) escribe `datos/datos_v2/revision_v36/fig_contrastes.pdf` y `.png`.
  - **Solo cambió dónde escriben:** la ruta de salida (antes, la carpeta del programa y una carpeta personal fuera del repositorio) y el texto del docstring.
  - **Comprobación:** después del traslado, `d87_resultados.json` es idéntico al de `_trabajo`, y la figura repite los 28 contrastes con la misma única diferencia de redondeo.
  - **Rutas vigentes:** las que citaba el resultado de D87 quedan reemplazadas por estas.
- **Nota a D89 (15/12/2026): `invarianza_v5.json` en Linux.**
  - **El síntoma:** en el clon limpio de Linux, la reproducción reescribe `datos/datos_v2/v5_resultados/invarianza_v5.json` con 4 decimales distintos en el último dígito (por ejemplo, 0.22457888499102052 → 0.22457888499102058). Es ruido de punto flotante de las librerías numéricas de Linux. En Windows el archivo no cambia.
  - **Por qué no es un fallo:**
    - no cambia ninguna cifra reportada;
    - el verificador compara la salida impresa de `invarianza_v5.py` con `invarianza_v5_salida.md`, y coincide.
  - **Para la rotación final:** el clon queda con ese archivo modificado. Se corrige con que la reproducción escriba en una carpeta temporal.

- **D90 (16/12/2026, registrada antes de cambiar nada): rotación final del manifiesto para el envío de la v37 a TMLR, y espejo anónimo.**
  - **Dónde:** rama `rotacion-final-v37`, creada desde `main` (`2bab6eb`), aparte de la rama de la tesis.
  - **Qué se hace:**
    1. **Manifiesto nuevo.** `MANIFIESTO_v6.sha256` lleva los hashes del contenido normalizado a LF: en los archivos de texto (sin byte NUL), CRLF→LF.
       - Cubre las mismas carpetas que el v5, más `.gitattributes`. Deja fuera las cachés no versionadas (`.pytest_cache`, `__pycache__`).
       - Su cabecera cita `MANIFIESTO_v5.sha256` (`ce1bc4cb…4e25`) y su sello.
       - Se sella aparte con OpenTimestamps. El v5 y su `.ots` no se tocan.
    2. **Verificador.**
       - Comprueba el v6, y que el `.ots` del v5 sigue sellando el v5.
       - La reproducción desvía las escrituras de los tres programas a una carpeta temporal, sin cambiar los programas, y compara desde ahí. Ningún archivo versionado se reescribe.
       - Los avisos de solo fin de línea se resumen en una línea con su total.
       - Los congelamientos cuya versión hoy solo está en la historia de Git se comprueban también contra copias en `_versiones/congelados_git/`, para que un clon sin historia los verifique.
    3. **Capa de anonimización del espejo.** `ANONIMIZACION_espejo_v6.json` guarda, por archivo:
       - los hashes del original (sus tres formas de fin de línea);
       - el hash del archivo anonimizado;
       - el tipo de reemplazo (rutas locales, nombres, institución, correos, usuario del repositorio, metadatos) u «omitido del espejo» con su motivo.
       Nunca guarda los términos originales. Se sella con OpenTimestamps junto con el v6. El verificador acepta un archivo distinto de lo sellado solo si su contenido actual coincide exactamente con el hash anonimizado declarado. Cualquier otro cambio sigue siendo un fallo.
    4. **`sustituciones_posteriores_v5.json` se retira.** El v6 sella el verificador vigente. Las versiones anteriores quedan en `_versiones/` y en la historia de Git.
    5. **Pendientes de forma:**
       - `.gitattributes` (`* text=auto` y los binarios declarados);
       - la línea `datos_v2/*.ok` en `.gitignore`;
       - `.env.example` con placeholder;
       - `docker-compose.yml` sin contraseñas por defecto (`${VAR:?…}`);
       - el autor ajeno quitado de los metadatos de `tesis/sustentacion/Sustentacion_UPAO.pptx`.
    6. **Espejo.**
       - Rama huérfana `espejo-anonimo`, con un solo commit, autor y committer «Anonymous» con un correo genérico.
       - Contiene solo el depósito, con el mismo alcance que el suplemento de TMLR.
       - Antes del push se buscan identificadores en el contenido y en los metadatos de todo binario, y se corre el verificador en un clon limpio.
       - El push lo autoriza Bryan después de ver eso.
  - **Origen:** autores (auditoría de la v37).
  - **¿Cambia una cifra del cuerpo?** No.

- **D91 (16/12/2026, registrada antes de cambiar nada): verificación de los registros comprimidos y rotación v7.**
  - **Brecha que cierra:** `datos/logs/` (281 registros por turno y por llamada) no estaba cubierto por el v5 ni por el v6, y el verificador no abría `datos/logs.tar.xz` del espejo. De esos 281, 97 están anonimizados en la capa; los otros 184 no tenían hash en ningún archivo sellado.
  - **Qué se hace:**
    1. `LOGS_v7.sha256`, archivo cubierto por el manifiesto v7: el SHA-256 del contenido normalizado a LF de cada uno de los 281 registros originales.
    2. El verificador compara cada registro con esa lista:
       - en el repositorio, desde `datos/logs/`;
       - en el espejo, descomprimiendo `datos/logs.tar.xz` en memoria.
       Un registro sin cambios debe coincidir con la lista. Uno anonimizado debe estar declarado en la capa: el hash de la lista entre los del original, y el contenido igual al hash anonimizado. Un registro alterado, faltante o sobrante es un fallo.
    3. `MANIFIESTO_v7.sha256` cita el v6 (`3c849c04…a990`), que a su vez cita el v5. Se sella con OpenTimestamps.
    4. La capa pasa a `ANONIMIZACION_espejo_v7.json`, regenerada sobre los archivos de la v7 y sellada. La capa v6 se retira; queda en la historia de Git.
    5. El espejo se arma cuando el sello v7 esté anclado en Bitcoin, con el `.ots` ya anclado. La rama `espejo-anonimo` se reemplaza (force-push) por un solo commit. Aún no hay entrada en anonymous.4open.science.
  - **Origen:** autores (revisión del espejo).
  - **¿Cambia una cifra del cuerpo?** No.
  - **Nota D91 (mismo día):** el filtro del v6 excluía, sin distinguir mayúsculas, todo archivo cuya ruta contenía «manifiesto_v», y con eso dejaba fuera del manifiesto los propios `construir_manifiesto_v5.py` y `construir_manifiesto_v6.py` y la copia del v5 en `_versiones/`. El v7 excluye solo los archivos que se llaman `MANIFIESTO_v*` y cubre esos programas, más `construir_manifiesto_v7.py`.
