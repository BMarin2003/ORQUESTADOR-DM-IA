# Matriz de trazabilidad del plan v5 (15/11/2026)

Cada afirmación de la tesis apunta a:
- **dónde aparece**: G = documento de tesis completo; PI = proyecto de investigación;
- **la evidencia**: archivo, ruta relativa a la raíz del repositorio;
- **su huella**: primeros 16 dígitos del SHA-256 registrado en `MANIFIESTO_v5.sha256`;
- **la entrada del registro** (`datos/validacion_v2/registro_desviaciones_v5.md`) que la justifica.

**Cómo verificar todo con un solo comando:**

```
pip install opentimestamps-client   # o: pip install opentimestamps==0.5.0 (la versión probada)
PYTHONUTF8=1 python datos/validacion_v2/verificar_v5.py
```

El comando:
- comprueba los 1 193 hashes del manifiesto y los 59 congelamientos;
- vuelve a correr la consolidación de los lotes, la normalidad y la invarianza, y comprueba que reproducen exactamente sus salidas guardadas;
- comprueba que `MANIFIESTO_v5.sha256.ots` sella el SHA-256 exacto del manifiesto vigente (D85). Si el sello falta, sella otro hash o no se puede leer, es un fallo. Si falta la biblioteca `opentimestamps`, el verificador pide instalarla (D86);
- termina con código 0 si todo coincide.

**Fecha verificable por terceros:** `MANIFIESTO_v5.sha256` (SHA-256 `5d7f43864b689035…`) está sellado con OpenTimestamps en `MANIFIESTO_v5.sha256.ots`. Ese sello prueba que toda la evidencia listada existía **a más tardar el 15/11/2026**. Para fechas anteriores valen los commits de Git y este registro.

---

## A. Diseño fijado antes de medir

| # | Afirmación | Dónde | Evidencia | SHA-256 (16) | Registro |
|---|---|---|---|---|---|
| A1 | Instrumentos, umbrales, semillas y análisis se fijaron antes de medir (plan v5, 04/11/2026) | G 5.6.2, 5.7.4 · PI 4.5.2 | `datos/validacion_v2/plan_instrumentos_v5_prerregistro.md` (y su `.sha256`) | 742d93a207c58ba6 | Encabezado del registro |
| A2 | Cada cambio respecto del plan se registró antes de la medición que afecta | G 5.7.4, Anexo 11 · PI Anexo 6 | `datos/validacion_v2/registro_desviaciones_v5.md` (documento de solo agregar: el verificador exige que lo sellado sea un prefijo exacto) | 74f163674c3c5abf | D1–D19 y notas |
| A3 | El análisis confirmatorio se congeló y se probó con datos simulados antes de ver un valor p | G 5.8.5 · PI 4.7.3 | `experimento/scripts/reporte_v2/analisis_confirmatorio_v5.py` · `estadistica_v5.py` · `test_estadistica_v5.py` | 7eb4e1f34f54b3cd · 06c63ed58546cb4d · 4d9e71e7ba0b3e36 | D11 |
| A4 | El multiverso está fijado y tiene candado | G 5.8.5 · PI 4.7.3 | `experimento/scripts/reporte_v2/multiverso_v5.py` | 30efce4475ee7968 | D15 |
| A5 | El análisis no corre mientras quede un instrumento pendiente | G 5.7.4 · PI 4.7.3 | `datos/validacion_v2/estatus_instrumentos_v5.json` (lo lee el análisis) | 1a039338c81958dc | D11 (7) |

## B. Validez de cada instrumento

| # | Afirmación | Dónde | Evidencia | SHA-256 (16) | Registro |
|---|---|---|---|---|---|
| B1 | I4 supera las inyecciones (P .99, R .93) | G 5.6.3, A1-1 · PI Anexo 1 | `datos/datos_v2/nli_v5/validacion/resultados.json` | b2c380189386f210 | D6 |
| B2 | I3 falla con mDeBERTa (P .78, R .64) y pasa con XLM-R (P .90, R .79) | G 5.6.3 · PI Anexo 4 | Mismo archivo que B1 | b2c380189386f210 | D6 |
| B3 | Exactitud en español: esXNLI .778 (mDeBERTa) y .794 (XLM-R) | G 3.3.5.5 · PI 4.5.3 | `datos/datos_v2/nli_v5/esxnli/resultados.json` · `evaluar_esxnli_v5.py` | d6769d56a10b724a · d78838bdb89b4e02 | Verificación de cita (06/11) |
| B4 | I4: precisión humana .77 [.61, .88] (C1); I3: 0/40 (C2); I4 no marca .59 de las contradicciones (C3) | G 5.6.3, 5.7.3, A1-1 · PI Anexos 1 y 6 | `datos/validacion_v2/lote_C/resultados_lote_C.json`, consolidado con `consolidar_lote_C.py` (congelado el 05/11, antes de recibir respuestas) | 8b2a5a339d67938c · 8c1067b0b8406887 | Decisiones 09/11, 11/11 y 15/11 |
| B5 | I4 no muestra error diferencial entre brazos (+.10 [−.18, +.36]); equivalencia no demostrada | G 5.6.3 · PI 4.5.3 | `datos/validacion_v2/invarianza_v5_salida.md` · `experimento/scripts/reporte_v2/invarianza_v5.py` | 21394c0f29a178cd · 3a77bc82eebc6127 | D19 |
| B6 | I5 e I7 superan la sensibilidad; I6 (MATTR W = 500) falla P9 (δ .32) | G 5.6.3, Anexo 10 · PI Anexo 4 | `datos/datos_v2/qn1_v5/sensibilidad_qn1_v5.json` · `medir_qn1_v5.py` | 002973f2bb448a5d · f9fa61308bee78c2 | D9 |
| B7 | I8 v4.2: exhaustividad .48 | G Anexo 10 · PI Anexo 4 | `datos/datos_v2/persona2_v42/inyeccion/resultados.json` | 5c68d4f5e854d162 | D12 |
| B8 | I8 v4.3: exhaustividad .26 con plantillas independientes de Author B | G Anexo 10 · PI Anexo 4 | `datos/datos_v2/persona2_v43/inyeccion/resultados.json` · `datos/validacion_v2/plantillas_inyeccion_LM.txt` | 0cfe6611317e50c6 · 9106dcb69140790d | D13 |
| B9 | Respuestas humanas conservadas tal como llegaron, con las reparaciones documentadas | G 5.7.4, Anexo 11 · PI Anexo 6 | `datos/validacion_v2/respuestas/lote_C/` y `_originales/` (hashes en el registro) | En el manifiesto | Incidencias 08/11 y 15/11 |

## C. Datos y diagnóstico

| # | Afirmación | Dónde | Evidencia | SHA-256 (16) | Registro |
|---|---|---|---|---|---|
| C1 | Valores por campaña y bloque de los instrumentos confirmatorios | G 5.8 · PI 4.7 | `datos/datos_v2/v5_valores/I4.csv` · `I5.csv` · `I7.csv`, generados con `preparar_valores_v5.py` | c1933635dd14e54a · 03f3e5bc7e93b79b · 4e393abf719dad5c · a899d66dfa1cf2fb | D11, D15 |
| C2 | Normalidad y simetría de las diferencias (diagnóstico, no decide la prueba) | G 5.8.3, Tabla 4 · PI Anexo 5, Tabla 9 | `datos/validacion_v2/normalidad_v5.md` | 4e3a67166fadb55d | Sin desviación (descriptivo) |
| C3 | Muestra estratificada de G-Eval: 7 560 turnos | G 5.6.2 · PI 4.5.2 | `datos/datos_v2/geval_v5/muestra_S1.csv` · `muestra_geval_v5.py` | d1f41b31a4fe95c5 · 253a36e0c9a77023 | D16 |
| C4 | El código de G-Eval se congeló antes de traducir las rúbricas | G 5.6.3 · PI 4.5.3 | `experimento/scripts/reporte_v2/geval_v5.py` · `datos/validacion_v2/geval/rubricas_geval_v5.json` (aún «POR_TRADUCIR») | 48c2064be99084c7 · 0708135bc03829af | D18 |

## D. Integridad y fecha de todo lo anterior

| # | Afirmación | Dónde | Evidencia | SHA-256 (16) | Registro |
|---|---|---|---|---|---|
| D1 | Toda la evidencia existía a más tardar el 15/11/2026 y no cambió desde entonces | G 5.7.4, Anexo 3 · PI Anexo 3 | `datos/validacion_v2/MANIFIESTO_v5.sha256` y su `.ots` · `verificar_v5.py` | 5d7f43864b689035 · f00ed6367b0bbfcc | Notas 15/11 |
| D2 | Las versiones congeladas de la batería previa (28/10) están íntegras, aunque los archivos siguieron evolucionando | G Anexo 11 | Historia de Git: commits 5b91add, f9e80ed y e03de57 (12/10/2026); lo comprueba `verificar_v5.py` | — | Nota 15/11 |
| D3 | Segundo sello independiente: commit y tag en GitHub | G Anexo 3 | Tag `v5-pre-geval` (pendiente: tarea 5 de Author B) | — | Por registrar |

---

**Mantenimiento:** cada vez que se cierre una etapa (G-Eval, lote B, análisis confirmatorio), se regenera el manifiesto, se vuelve a sellar y se agrega aquí la fila correspondiente. Las filas existentes no se editan: se agregan filas nuevas.
