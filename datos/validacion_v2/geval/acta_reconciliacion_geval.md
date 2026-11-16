# Acta de reconciliación de la traducción de G-Eval (I1, I2)

**Fecha:** 16/11/2026, 10:11 (Lima)
**Participantes:** B. Marin (BM) y L. Mostacero (LM)
**Método:** guías de la ITC (2018) para traducir y adaptar tests (TD-1 a TD-4). Hubo dos traducciones independientes (`traduccion_BM.txt`, `traduccion_LM.txt`, hashes en `traducciones_geval.sha256`) y luego una reconciliación conjunta.
**Unidades idénticas en las dos traducciones (se adoptan sin cambios):** U4, U5, U6, U7 y U10.

Texto recibido tal cual de los autores:

```
RECONCILIACIÓN G-EVAL (16/11/2026, 10:11) - BM y LM
U1: Se te proporcionará un resumen redactado para un artículo periodístico. | Se prefiere «se te proporcionará» frente a «se te dará» por ser una formulación más precisa y formal sin perder naturalidad. «Redactado» expresa mejor la elaboración textual que «escrito», mientras que «artículo periodístico» resulta más preciso y neutral que «artículo de noticias».
U2: Tu tarea consiste en calificar el resumen según una métrica. | Se conserva «calificar» porque corresponde directamente a «rate». «Consiste en» aporta mayor naturalidad que «es». Se mantiene «según una métrica» para respetar la estructura original sin introducir el matiz adicional de «en una sola métrica».
U1_adaptada: Se te proporcionará una respuesta del DM en una partida de rol. | Adaptación declarada al contexto de Dungeons & Dragons. Se sustituye únicamente el objeto de evaluación original (el resumen de un artículo periodístico) por una respuesta del DM en una partida de rol. Se conserva la estructura de la unidad reconciliada.
U2_adaptada: Tu tarea consiste en calificar la respuesta del DM en una partida de rol según una métrica. | Adaptación declarada al contexto de Dungeons & Dragons. Se sustituye «el resumen» por «la respuesta del DM en una partida de rol», manteniendo la estructura y el criterio de evaluación de la unidad original. No se introducen criterios adicionales sobre la calidad narrativa.
U3: Asegúrate de leer y comprender cuidadosamente estas instrucciones. Mantén este documento abierto mientras realizas la evaluación y consúltalo cuando sea necesario. | Se conserva la primera formulación por su fidelidad y naturalidad. Se eliminan los dos «Por favor» de LM porque son elementos de cortesía que pueden omitirse sin alterar el significado. Se prefiere «realizas la evaluación» frente a «revisas» porque describe mejor la actividad evaluativa del instrumento.
U8: ¿Es esta una respuesta natural en el diálogo? | Se prefiere «en el diálogo» frente a «dentro del diálogo» por ser más conciso y natural en español, sin modificar el significado de «in the dialogue».
U9: ¿Es esta respuesta congruente con el conocimiento que aporta el hecho? | Se elige «congruente» para diferenciar esta dimensión de coherencia (U7) y evitar confusiones conceptuales entre ambas. Se prefiere «conocimiento que aporta el hecho» frente a «conocimiento contenido en el hecho» por resultar más natural y conservar el sentido de la información factual de referencia.
Retrotraducción: No se hizo. | Se considera opcional conforme al procedimiento de adaptación de tests de la ITC. No se contó con un tercer traductor independiente que desconociera el texto original en inglés. La verificación se limita a la comparación y reconciliación de las dos traducciones independientes.

observaciones:
1. U7 y U9 deben permanecer diferenciadas. U7 evalúa la coherencia contextual de la respuesta respecto al historial del diálogo; U9 evalúa su congruencia con la información factual de referencia. No son dimensiones intercambiables.
2. Las adaptaciones U1 y U2 no son traducciones equivalentes del original. Son modificaciones declaradas del objeto de evaluación para trasladar la estructura del instrumento al contexto de D&D.
3. La retrotraducción no es obligatoria. Declarar que no se realizó es metodológicamente más correcto que presentar una retrotraducción propia como si fuera una verificación independiente.
Una observación para la siguiente fase: la expresión «respuesta del DM» debe mantenerse consistente en los instrumentos y prompts posteriores. Así se evita que el evaluador interprete que está calificando la respuesta de un jugador en lugar de la narración generada por el director de juego.
```

## Unidades adoptadas sin cambios (idénticas en BM y LM)

- **U4:** Criterios de evaluación:
- **U5:** Pasos de evaluación:
- **U6:** Formulario de evaluación (SOLO puntuaciones):
- **U7:** ¿Es esta una respuesta coherente dado el historial del diálogo?
- **U10:** response = respuesta ; dialogue history = historial del diálogo ; fact = hecho ; knowledge = conocimiento

## Alineación terminológica derivada del acta (adaptación de los autores, no de la traducción)

Para que la adaptación use los mismos términos que la unidad reconciliada U9 (observación 1 y observación final del acta), en `rubricas_geval_v5.json` → `adaptacion.I2_contexto`:

- «el conocimiento del hecho» pasa a «el conocimiento que aporta el hecho»;
- «La respuesta no es consistente si…» pasa a «La respuesta no es congruente si…».

Las etiquetas «Respuesta del DM» y «Turno anterior del DM» ya eran consistentes con la observación final y no cambian.
