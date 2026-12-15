# Preflight del artículo TMLR v17 (2/12/2026)

- **Alcance:** artículo `docs/articulo_tmlr/v17/` en el commit 484d8ef y tesis `2026-12-02_Documento_de_Tesis_Marin_Mostacero_v5_11.docx`. La v5_11 no cambia cifras respecto de la v5_10.
- **Solo lectura:** no se editaron el `.tex` ni la tesis.
- **Scripts:** `verificacion/anonimato_fuentes.py` y `verificacion/cifras.py`.
- **Tabla completa de cifras:** `verificacion/cifras_2026-12-02.md`.

## Resumen

| Comprobación | Resultado |
|---|---|
| 1. Compilación limpia | OK. Sin citas ni referencias indefinidas, sin `??` y sin overfull hbox. Las referencias empiezan en la página 12. El texto es idéntico al de `_trabajo/TMLR_v17.pdf`. |
| 2. Anonimato | OK en `.tex`, `.bib`, texto del PDF, metadatos y figuras. Hay un hallazgo real en el suplemento: «QuestMasters» en `motor/migrations/001_schema.sql:2`. |
| 3. Fuentes | OK. Las 35 fuentes del PDF están embebidas. |
| 4. Cifras | 121 cifras del cuerpo: 96 OK, 23 que faltan en la tesis y 2 que discrepan (un mismo intervalo, el de EAD). |
| 5. Cadena de congelamiento | No da «TODO VERIFICADO». Hay 2 fallos, ambos esperados y del juez Gemini. |
| 6. Juez Gemini (Dev-42) | 318 de 1 365 ítems. Costo acumulado registrado: ninguno, porque la clave es del nivel gratuito. |

## 1. Compilación

Herramientas:
- En esta PC no hay pdflatex, latexmk, pdfinfo ni pdffonts.
- Se compiló con tectonic 0.17, que corre bibtex y repite las pasadas hasta estabilizar las referencias. La compilación partió de `git archive` del commit, sin archivos auxiliares previos.
- Los metadatos y las fuentes se leyeron con pymupdf. El texto se extrajo con `pdftotext`, el de Git para Windows.

Resultados:
- **Indefinidos:** no hay citas ni referencias indefinidas, ni `??` en el texto del PDF.
- **BibTeX:** 2 avisos menores, «can't use both volume and number fields», en `ammanabrolu2020bringing` y `hausknecht2020jericho`.
- **Overfull hbox:** ninguno (el umbral pedido era 5 pt).
- **Páginas:** las referencias empiezan en la página 12 y el PDF tiene 31 páginas con apéndices. Cumple el límite de short submission (≤ 12).
- **Comparación de texto:** la salida de `pdftotext` del PDF recién compilado es idéntica, carácter por carácter, a la de `validacion_v2/_trabajo/TMLR_v17.pdf`.

## 2. Anonimato

Búsqueda sin distinguir mayúsculas, por palabra completa, de estos términos: marin, mostacero, cueva, upao, antenor, orrego, trujillo, questmasters, runanta, bmarin y kmotin. También se buscaron rutas `C:\`, `/Users/` y `/home/`, URLs de GitHub o Drive y correos.

| Dónde | Hallazgos |
|---|---|
| `.tex` y `.bib` de v17 | ninguno |
| Texto del PDF | ninguno |
| Metadatos del PDF | ninguno: autor, título y creador vacíos; productor `xdvipdfmx` |
| Figuras (`fig_*.pdf`, texto y metadatos) | ninguno |
| `validacion_v2/_trabajo/tmlr/supplement_anon.zip` (el más reciente de los tres, del 27/11) | **real:** `supplement/motor/migrations/001_schema.sql:2`, comentario `-- QuestMasters / DM-IA · Esquema canónico` |
| Mismo zip | falsos positivos: 260 apariciones de «cueva», el sustantivo común en la narración y en el lugar «Cueva de Brasas Lentas» del par 20 |
| Mismo zip | URLs de terceros, no de los autores: `github.com/johndmendonca/DialEvalML`, `github.com/artetxem/esxnli` y `github.com/omwn/omw-data` |
| Mismo zip | un falso positivo de ruta: `y:\n` en `motor/orquestador/reporte_validacion.py:827`, que es una secuencia de escape |

No hay rutas absolutas, correos ni enlaces de Drive. Tampoco se halló ningún archivo de secretos en el zip.

## 3. Fuentes

Hay 35 fuentes y todas están embebidas como subconjunto: Latin Modern en Type 1/CFF y DejaVu en TrueType/Type 0, estas últimas en las figuras. La lista completa sale de `anonimato_fuentes.py`.

## 4. Consistencia de cifras

**Fuente de verdad:**
- Los JSON de resultados de v5: `v5_resultados/resultados_confirmatorios_v5.json`, `articulo_v5a/*.json` y `nli_v5/validacion/resultados.json`.
- El costo, de `docs/reportes/brechas/costo_arquitectura.csv`.
- El registro hasta D42.

**Método:**
- Los p bilaterales se recalculan como 2·mín de los unilaterales, con Holm sobre I5 e I7 cuando corresponde.
- Una cifra está OK si la fuente, redondeada a los decimales del artículo, da la cifra del artículo y la cifra aparece en la tesis.
- La búsqueda en la tesis es textual, incluidas las tablas. Los casos que no estaban OK se revisaron a mano.

**Diferencias esperadas, que no se cuentan como error:**
- I4 congelado: la tesis da el p unilateral del plan, 0.88, y el artículo el bilateral, 0.28.
- I5 congelado: la tesis da el unilateral del plan, 0.44, y el artículo el bilateral con Holm, 0.88.

### Discrepancias

| Cifra | Artículo | Tesis | Fuente | Estado |
|---|---|---|---|---|
| Expectation-adjusted distinct por campaña, Tabla de los cinco problemas (c) | −0.050 [−0.056, −0.045]; la leyenda dice IC del 95% salvo indicación | no la reporta | `d36_ead.json`: HL −0.0499, **IC 95% [−0.057, −0.044]**. El intervalo del artículo es el IC 90% de la prueba TOST (`d39_reencuadre.json`, `HL_ic90`), que el apéndice sí rotula como 90% | discrepa: falta la etiqueta «90%» en la celda, o hay que usar el IC 95% |

### Cifras del artículo que faltan en la tesis

Todas coinciden con la fuente. Solo faltan en la tesis.

| Cifra | Artículo | Qué dice la tesis |
|---|---|---|
| Medianas de I5 congelado | 108.84 / 108.87 | Solo da el HL +0.18 [−1.44, 1.84]. Las medianas «109.0 / 108.9, p = 0.8408» de la Tabla OE6-6 son el MTLD de la campaña completa de la batería previa, otra medida |
| Medianas de I7 congelado | 0.9861 / 0.9846 | Da la repetición de bigramas a 100 palabras, 0.0139 / 0.0154 = 1 − distinct-2, con HL −0.0014 [−0.0019, −0.0009]. Es equivalente, con el signo invertido |
| Residuos de longitud de I5 | −0.69 [−2.34, 0.93], p = 0.75 | no |
| Residuos de longitud de I7 | p = 0.75 | no; el HL −0.0001 [−0.0005, 0.0003] sí aparece |
| Mediana G1 de I4 en las primeras 100 palabras | 0.347 | no; sí aparecen 0.166, el HL y el IC |
| Pares con G1 mayor en I4 congelado | 7 de 10 | no |
| IC por mención del juez, cota inferior G1 | 0.56 | La tesis da 0.79 y 0.67 sin intervalos |
| Oraciones juzgadas | 1 365 | no; sí dice «66 personajes no vivos» |
| Estado en contexto, G2 | 94% | no |
| Costo en segundos, lado GM | 28.5 / 10.8 | La tesis solo da las llamadas, 2.86 frente a 1 |
| Costo del sistema completo | 4.86 / 3.00 llamadas (1.62); 36.8 / 20.2 s (1.82) | no |
| PNJ por brazo | 109 / 242 | no |

En la tabla completa, 4.86, 3.00 y 109 figuran como OK. Es un efecto de la búsqueda textual: la tesis tiene esas cifras en tablas por par de otras medidas. Esta sección, revisada a mano, prevalece.

### Coincidencias que conviene saber

- **Estado del registro:**
  - Limitaciones dice «correcto» en 0.70 (G1) y 0.45 (G2).
  - Resultados dice «erróneo» en 0.25 y 0.48.
  - Son proporciones distintas de la misma descomposición: el resto es «indeterminado», 0.04 y 0.07. Ambas coinciden con `d42_analisis.json`.
- **Costo de G2:** los segundos del sistema completo son 20.2465, así que el «20.2» del artículo está bien redondeado. El informe de costo los muestra como 20.25.
- **Fuente del costo:** el costo del sistema completo no está en ningún JSON de resultados. Viene del CSV de `costo_arquitectura.py` (21 pares, 21/21 en la misma dirección).

## 5. Cadena de congelamiento

El hash vigente de `datos/validacion_v2/MANIFIESTO_v5.sha256` es SHA-256 `2c17dba68f7f191ce239ed9f0afca1be54ed136550779c1dc7f088b0189d89de`. Es el del archivo en disco, con la misma convención del registro. El de la versión en git, con fin de línea LF, es `5a772f69…cf52`.

`verificar_v5.py` no da «TODO VERIFICADO». Los avisos de fin de línea (CRLF/LF) tienen contenido idéntico. Los dos fallos son:

1. **Cambió `datos/datos_v2/articulo_v5a/d42_juez_gemini/aplicacion_raw.jsonl`.** El manifiesto se rotó el 01/12 a las 11:14 y Gemini siguió escribiendo hasta las 11:30. El archivo no está en git.
2. **Cambió `experimento/scripts/reporte_v2/d42_juez_gemini.py`.** El commit 1696d7e agregó el freno por cuota diaria después de la rotación.

Los dos son los previstos para cuando se integre Gemini: rotar el manifiesto con la salida completa y el script final.

## 6. Juez Gemini (Dev-42)

- **Avance:** 318 de 1 365 ítems juzgados (23%). El archivo no cambia desde el 01/12 a las 11:30, así que no hay corridas del 02/12.
- **Tokens:** 333 367 de entrada y 6 678 de salida, según el `usageMetadata` de cada respuesta.
- **Costo acumulado registrado:** ninguno. La clave es del nivel gratuito. El registro de D42 solo tiene una proyección, unos USD 0.41 en total a precio pagado, con tope de USD 2.
- **Ejecución:** no se corrió.
