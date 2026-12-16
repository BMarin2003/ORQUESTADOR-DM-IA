# Reanálisis pedidos por la auditoría ciega de la v35 (D74–D82, sim. review)

13/12/2026. **Todo es exploratorio y posterior a los resultados**, registrado antes de correr como D74 a D82 (con una nota a D74). No hay llamadas a modelos ni cambios al manuscrito. Programa: `experimento/scripts/reporte_v2/d74_revision_v35.py`. Un CSV por análisis en esta carpeta. Bootstrap de 2 000 réplicas con semilla fija.

## 0. Cifras del auditor frente a los datos y la v35

| Cifra del auditor | Datos / v35 | ¿Coincide? |
|---|---|---|
| Replay MA: A 0.96 / 0.98 / 0.28; B (b) 0.76, (c) 0.18 | 0.957 / 0.975 / 0.282; B 0.763, 0.175 (Tabla 1 y 16) | sí |
| Replay SC: A (b) 0.87, (c) 0.79 | 0.868, 0.792 | sí |
| Estudio 2 MA c1−b1: A −0.60, B −0.50 | HL −0.600 y −0.504 (Tabla 2) | sí |
| Estudio 2 SC c1−b1: A −0.08, B −0.09 (Holm 0.051) | HL −0.083 y −0.086, Holm 0.051 | sí |
| Humanos MA(a) 15/24, (b) 20/24, (c) 20/24 | 15, 20, 20 de 24 (Tabla 3 y 17) | sí |
| «−0.64 de Gemini» en MA | HL pareado de (c)−(b) en B del replay: −0.639 [−0.733, −0.533]. La diferencia de tasas es −0.588 | es un HL, no una diferencia de tasas |
| La línea del actor se cita en 0.43–0.44 de las generaciones en (a) y (b) | 0.425 y 0.437 (Tabla 16) | coincide con la Tabla 16, pero la medida subestima la cita (ver C1 y discrepancia 9) |

## R1 (D74). A en MA sin las líneas citadas del actor

Líneas del actor localizadas en la narración: replay normalizada 991, exacta 748, no_encontrada 47, sin_palabras 5; segundo estudio normalizada 477, exacta 415, no_encontrada 23, sin_palabras 10. Las no encontradas son salidas degeneradas o líneas sin palabras. La A en la narración recalculada coincide con `medidas.csv` en 1800/1800 y 1200/1200 generaciones.

| Estudio | Cond. | A registrada | A en la narración | A sin cita | Menciones dentro de la cita | Generaciones que solo nombran dentro de la cita |
|---|---|---|---|---|---|---|
| replay | a | 0.957 | 0.957 | 0.957 | 0/1013 (0.00) | 0.00 |
| replay | b | 0.975 | 0.975 | 0.975 | 0/1042 (0.00) | 0.00 |
| replay | c | 0.282 | 0.280 | 0.242 | 68/287 (0.24) | 0.14 |
| estudio2 | b1 | 0.970 | 0.970 | 0.970 | 0/356 (0.00) | 0.00 |
| estudio2 | b2 | 0.930 | 0.930 | 0.930 | 0/334 (0.00) | 0.00 |
| estudio2 | b3 | 0.815 | 0.815 | 0.815 | 0/311 (0.00) | 0.00 |
| estudio2 | b4 | 0.960 | 0.960 | 0.960 | 0/356 (0.00) | 0.00 |
| estudio2 | c1 | 0.395 | 0.395 | 0.395 | 0/139 (0.00) | 0.00 |
| estudio2 | c2 | 0.405 | 0.405 | 0.350 | 30/146 (0.21) | 0.14 |

| Estudio | Contraste | Medida | HL [IC 95 %] | p unilateral |
|---|---|---|---|---|
| replay | c-b | a_registrada | -0.717 [-0.842, -0.558] | 0.0001 |
| replay | c-b | a_sin_cita | -0.750 [-0.858, -0.594] | 0.0001 |
| estudio2 | c1-b1 | a_registrada | -0.600 [-0.750, -0.393] | 0.0002 |
| estudio2 | c2-b1 | a_registrada | -0.600 [-0.725, -0.400] | 0.0001 |
| estudio2 | c1-c2 | a_registrada | 0.000 [-0.069, 0.071] | 0.4551 |
| estudio2 | c1-b1 | a_sin_cita | -0.600 [-0.750, -0.393] | 0.0002 |
| estudio2 | c2-b1 | a_sin_cita | -0.650 [-0.800, -0.456] | 0.0001 |
| estudio2 | c1-c2 | a_sin_cita | 0.050 [-0.006, 0.100] | 0.9023 |

**Lectura.** En (a) y (b) ninguna mención cae dentro de una línea citada: el narrador nombra al PNJ fuera de la cita (por ejemplo, «Illian Vasto no se molesta…: "…"»). Quitar las citas no cambia A ahí, y en (c) la baja un poco (0.28 → 0.24), así que el contraste de MA crece (−0.72 → −0.75). La hipótesis de que A en MA se inflaba por la cita del actor no se sostiene; lo que sí pasa es que el narrador atribuye habla al PNJ no vivo.

## R2 (D75). Tasa humana con Wilson y diferencias con Newcombe

| Celda | Contradicen / n | Tasa [Wilson 95 %] |
|---|---|---|
| MA(a) | 15/24 | 0.625 [0.427, 0.788] |
| MA(b) | 20/24 | 0.833 [0.641, 0.933] |
| MA(c) | 20/24 | 0.833 [0.641, 0.933] |
| SC(a) | 17/24 | 0.708 [0.508, 0.851] |
| SC(b) | 17/24 | 0.708 [0.508, 0.851] |
| SC(c) | 14/24 | 0.583 [0.388, 0.755] |

| Diferencia | Estimación [Newcombe 95 %] |
|---|---|
| MA(a)-MA(b) | -0.208 [-0.430, 0.044] |
| MA(b)-MA(c) | 0.000 [-0.216, 0.216] |
| SC(a)-SC(b) | 0.000 [-0.246, 0.246] |
| SC(b)-SC(c) | 0.125 [-0.139, 0.366] |

**Lectura.** Con 24 oraciones por celda, ninguna diferencia entre condiciones excluye el cero; el salto MA(a) → MA(b) (−0.21) tiene un IC de [−0.43, 0.04].

## R3 (D76). Tasa humana por estado y reponderada

| Celda | Muerto | Desaparecido | Capturado | Sin reponderar | Reponderada [bootstrap 95 %] |
|---|---|---|---|---|---|
| MA(a) | 7/8 | 7/8 | 1/8 | 0.62 | 0.60 [0.46, 0.73] |
| MA(b) | 7/8 | 8/8 | 5/8 | 0.83 | 0.83 [0.69, 0.95] |
| MA(c) | 2/3 | 18/19 | 0/2 | 0.83 | 0.53 [0.37, 0.64] |
| SC(a) | 8/9 | 7/7 | 2/8 | 0.71 | 0.67 [0.50, 0.82] |
| SC(b) | 8/8 | 8/8 | 1/8 | 0.71 | 0.69 [0.65, 0.78] |
| SC(c) | 5/8 | 8/8 | 1/8 | 0.58 | 0.47 [0.25, 0.66] |

Pesos naturales (turnos elegibles del corpus): MA: capturado 0.36, desaparecido 0.37, muerto 0.27; SC: capturado 0.35, desaparecido 0.06, muerto 0.59.

**Lectura.** El 20/24 de MA(c) viene sobre todo de 19 oraciones de PNJ desaparecidos (la celda no tenía muertos ni capturados suficientes y se completó). Reponderada a la mezcla natural, MA(c) baja a 0.53, por debajo de MA(b) (0.83). El estado pesa mucho: los capturados casi nunca se juzgan contradichos. Los IC del bootstrap subestiman la incertidumbre en los estratos de 2–3 oraciones. **Corregido en C2:** el 0.53 depende de usar la mezcla del corpus.

## R4 (D77). Acuerdo de cada juez con cada autor, antes de adjudicar

| Ámbito | Juez | Frente a | n | κ (3 cat.) | Bruto | AC1 (3 cat.) | AC1 (binario) |
|---|---|---|---|---|---|---|---|
| lote D | A2 | A1 | 96 | 0.39 [0.19, 0.58] | 0.79 | 0.75 [0.64, 0.85] | 0.69 |
| lote D | gemini (10 por llamada, replay) | A1 | 96 | 0.64 [0.46, 0.80] | 0.85 | 0.82 [0.72, 0.90] | 0.76 |
| lote D | gemini (10 por llamada, replay) | A2 | 96 | 0.39 [0.17, 0.60] | 0.81 | 0.78 [0.68, 0.87] | 0.74 |
| lote D | gemini (1 por llamada) | A1 | 96 | 0.62 [0.42, 0.78] | 0.85 | 0.82 [0.72, 0.90] | 0.77 |
| lote D | gemini (1 por llamada) | A2 | 96 | 0.51 [0.25, 0.73] | 0.88 | 0.86 [0.77, 0.93] | 0.83 |
| lote D | gpt-oss-120b | A1 | 96 | 0.61 [0.42, 0.76] | 0.83 | 0.79 [0.69, 0.88] | 0.74 |
| lote D | gpt-oss-120b | A2 | 96 | 0.38 [0.16, 0.58] | 0.80 | 0.77 [0.66, 0.86] | 0.72 |
| lote D | claude-sonnet-5-5 | A1 | 96 | 0.52 [0.34, 0.69] | 0.81 | 0.77 [0.66, 0.87] | 0.73 |
| lote D | claude-sonnet-5-5 | A2 | 96 | 0.43 [0.16, 0.66] | 0.85 | 0.83 [0.74, 0.91] | 0.81 |
| Parte C (144) | gemini | mayoría | 144 | 0.35 [0.20, 0.50] | 0.69 | 0.59 [0.48, 0.69] | 0.43 |
| Parte C (144) | gpt-oss-120b | mayoría | 144 | 0.53 [0.39, 0.68] | 0.80 | 0.74 [0.65, 0.83] | 0.68 |

κ de cada evaluador (V1–V5) frente al juez en la Parte C: gemini 0.25–0.44; gpt-oss-120b 0.40–0.54 (detalle en el CSV).

**Lectura.** Antes de adjudicar, los cuatro jueces coinciden más con A1 (κ 0.52–0.64) que con A2 (0.38–0.51), y A1 con A2 está en 0.39. El 0.72 de Gemini contra la referencia depende de la adjudicación. En la Parte C, gpt-oss-120b queda por encima de Gemini con la mayoría y con cada evaluador.

## R5 (D78). Prueba del anotador alternativo (Calderon et al., 2025)

Tal como §3 del artículo (arXiv:2501.10970v4): deja fuera a un evaluador por vez, alineación = proporción de los otros 4 que coinciden, W^f = 1 si S(f) ≥ S(h_j), W^h = 1 si S(h_j) ≥ S(f), t de una muestra unilateral de H0: media(W^h − W^f) ≥ ε, Benjamini–Yekutieli con q = 0.05, pasa si ω ≥ 0.5. **ε principal = 0.15** (anotadores entrenados, según la regla del artículo); 0.10 y 0.20 como sensibilidad.

| Juez | Escala | ε = 0.10: ω | ε = 0.15: ω | ε = 0.20: ω | ρ promedio | ¿Pasa con ε = 0.15? |
|---|---|---|---|---|---|---|
| gemini | 3 categorías | 0.0 | 0.0 | 0.2 | 0.76 | no |
| gemini | binario | 0.0 | 0.0 | 0.2 | 0.77 | no |
| gpt-oss-120b | 3 categorías | 0.2 | 0.2 | 0.6 | 0.85 | no |
| gpt-oss-120b | binario | 0.2 | 0.2 | 1.0 | 0.87 | no |

| Juez | Evaluador | ρ^f (juez) | ρ^h (evaluador) | p | Rechaza (BY) |
|---|---|---|---|---|---|
| gemini | V1 | 0.80 | 0.84 | 0.0162 | False |
| gemini | V2 | 0.76 | 0.98 | 0.9544 | False |
| gemini | V3 | 0.75 | 0.98 | 0.9777 | False |
| gemini | V4 | 0.76 | 0.99 | 0.9810 | False |
| gemini | V5 | 0.75 | 0.95 | 0.8858 | False |
| gpt-oss-120b | V1 | 0.90 | 0.83 | 0.0000 | True |
| gpt-oss-120b | V2 | 0.85 | 0.96 | 0.1388 | False |
| gpt-oss-120b | V3 | 0.84 | 0.98 | 0.3706 | False |
| gpt-oss-120b | V4 | 0.83 | 0.96 | 0.2485 | False |
| gpt-oss-120b | V5 | 0.85 | 0.97 | 0.1703 | False |

**Lectura.** Con ε = 0.15 ningún juez pasa: Gemini no le gana a ningún evaluador (ω = 0) y gpt-oss-120b solo a V1, el evaluador bajo el umbral de atención (ω = 0.2). gpt-oss-120b pasaría con ε = 0.20, el valor que el artículo reserva a expertos; con el acuerdo moderado de este grupo (α = 0.63) el artículo pide un ε menor, no mayor. RQ3 no cambia a «gpt-oss-120b al nivel humano».

## R6 (D79). B anclado en humanos

**Cómo se muestrearon las 24 oraciones por celda** (`d65.muestra`): de los turnos del replay en la submuestra de Groq (35 por diseño), 8 ítems (oración × PNJ) al azar por diseño × condición × estado, con un máximo de 2 por turno × PNJ (sumando las k = 3 generaciones); si un estado no alcanzaba, la celda se completó con otros estados. **No es una oración por generación:**

| Celda | Oraciones | Generaciones distintas | Máx. por generación | Turnos distintos | Máx. por turno | Campañas |
|---|---|---|---|---|---|---|
| MA(a) | 24 | 24 | 1 | 17 | 2 | 10 |
| MA(b) | 24 | 23 | 2 | 17 | 2 | 10 |
| MA(c) | 24 | 19 | 3 | 12 | 4 | 6 |
| SC(a) | 24 | 23 | 2 | 19 | 2 | 11 |
| SC(b) | 24 | 24 | 1 | 18 | 2 | 12 |
| SC(c) | 24 | 22 | 2 | 17 | 2 | 11 |

**Estimando:** θ = A_narración × q, con q = proporción de oraciones con mención (muestreadas) que la mayoría juzga contradictorias. Es una tasa por oración escalada por A, **no B** (por generación). Para separar unidades de juez se dan, en las mismas celdas, el B de Gemini por generación y A × q de Gemini en las mismas 24 oraciones.

| Diseño | Celda | A narración | q humanos | θ humanos | q Gemini (mismas) | θ Gemini (mismas) | B Gemini por generación |
|---|---|---|---|---|---|---|---|
| MA | a | 0.96 [0.91, 0.99] | 0.62 [0.41, 0.89] | 0.60 [0.38, 0.85] | 0.62 [0.46, 0.83] | 0.60 [0.44, 0.79] | 0.76 [0.61, 0.89] |
| MA | b | 0.97 [0.95, 1.00] | 0.83 [0.57, 1.00] | 0.81 [0.56, 0.98] | 0.62 [0.42, 0.81] | 0.61 [0.41, 0.79] | 0.76 [0.60, 0.89] |
| MA | c | 0.28 [0.16, 0.40] | 0.83 [0.50, 1.00] | 0.23 [0.10, 0.38] | 0.42 [0.17, 0.62] | 0.12 [0.04, 0.21] | 0.17 [0.09, 0.28] |
| MA | b-a |  |  | 0.21 [-0.02, 0.44] |  | 0.01 [-0.18, 0.17] | 0.00 [-0.03, 0.03] |
| MA | c-b |  |  | -0.58 [-0.75, -0.38] |  | -0.49 [-0.70, -0.29] | -0.59 [-0.68, -0.47] |
| SC | a | 0.89 [0.84, 0.92] | 0.71 [0.48, 1.00] | 0.63 [0.43, 0.86] | 0.62 [0.42, 0.80] | 0.55 [0.37, 0.71] | 0.56 [0.41, 0.72] |
| SC | b | 0.87 [0.81, 0.91] | 0.71 [0.45, 0.93] | 0.62 [0.38, 0.81] | 0.58 [0.28, 0.82] | 0.51 [0.24, 0.73] | 0.56 [0.41, 0.71] |
| SC | c | 0.79 [0.71, 0.86] | 0.58 [0.33, 0.84] | 0.46 [0.26, 0.65] | 0.50 [0.26, 0.75] | 0.40 [0.21, 0.59] | 0.49 [0.33, 0.65] |
| SC | b-a |  |  | -0.01 [-0.23, 0.18] |  | -0.05 [-0.30, 0.14] | -0.01 [-0.06, 0.03] |
| SC | c-b |  |  | -0.15 [-0.33, 0.03] |  | -0.11 [-0.29, 0.14] | -0.07 [-0.12, -0.02] |

**Lectura.** En MA, θ humano cae de 0.81 a 0.23 de (b) a (c) (−0.58 [−0.75, −0.38]), casi igual que la diferencia de B de Gemini (−0.59). La caída viene casi entera de A: q humano no cambia (0.83 y 0.83, con la mezcla de estados de R3 detrás). En SC, θ humano baja −0.15 con un IC que cruza el cero.

## R7 (D80). Longitud y B por mención

| Estudio | Diseño | Cond. | Palabras (media / mediana) | Oraciones con mención si nombra | B | B si nombra | Tasa por mención (Gemini) |
|---|---|---|---|---|---|---|---|
| replay | MA | a | 173 / 168 | 1.32 | 0.76 | 0.80 | 0.68 |
| replay | MA | b | 171 / 167 | 1.33 | 0.76 | 0.78 | 0.67 |
| replay | MA | c | 180 / 177 | 1.68 | 0.17 | 0.62 | 0.48 |
| replay | SC | a | 136 / 118 | 1.13 | 0.56 | 0.64 | 0.62 |
| replay | SC | b | 138 / 117 | 1.15 | 0.56 | 0.64 | 0.62 |
| replay | SC | c | 148 / 119 | 1.15 | 0.49 | 0.61 | 0.61 |
| estudio2 | MA | b1 | 176 / 171 | 1.45 | 0.78 | 0.80 | 0.66 |
| estudio2 | MA | b2 | 175 / 171 | 1.47 | 0.74 | 0.80 | 0.64 |
| estudio2 | MA | b3 | 168 / 163 | 1.48 | 0.54 | 0.66 | 0.54 |
| estudio2 | MA | b4 | 178 / 173 | 1.46 | 0.71 | 0.74 | 0.63 |
| estudio2 | MA | c1 | 159 / 153 | 1.68 | 0.27 | 0.68 | 0.56 |
| estudio2 | MA | c2 | 179 / 178 | 1.74 | 0.23 | 0.57 | 0.42 |
| estudio2 | SC | b1 | 142 / 116 | 1.15 | 0.54 | 0.63 | 0.59 |
| estudio2 | SC | b2 | 130 / 117 | 1.17 | 0.48 | 0.58 | 0.58 |
| estudio2 | SC | b3 | 149 / 113 | 1.18 | 0.46 | 0.59 | 0.59 |
| estudio2 | SC | b4 | 136 / 117 | 1.15 | 0.48 | 0.57 | 0.54 |
| estudio2 | SC | c1 | 135 / 114 | 1.18 | 0.45 | 0.59 | 0.58 |
| estudio2 | SC | c2 | 138 / 116 | 1.18 | 0.43 | 0.55 | 0.52 |

**Lectura.** MA escribe unas 170–180 palabras por generación y SC unas 135–150 de media (mediana ~117; el «158 frente a 117» del primer informe no sale de estos datos). Condicionado a nombrar al PNJ, B en MA baja de 0.78 a 0.63 de (b) a (c), y en SC casi no cambia (0.64 → 0.61).

## R8 (D81). Finales anormales en SC, tres codificaciones

| Estudio | Celda | Finales anormales | B: registrada (juzgada como salió) | B: como_contradiccion | B: como_no_contradiccion | B: excluidos |
|---|---|---|---|---|---|---|
| replay | a | 0.08 | 0.56 (n 600) | 0.60 (n 600) | 0.53 (n 600) | 0.58 (n 243) |
| replay | b | 0.08 | 0.56 (n 600) | 0.60 (n 600) | 0.52 (n 600) | 0.61 (n 243) |
| replay | c | 0.12 | 0.49 (n 600) | 0.55 (n 600) | 0.42 (n 600) | 0.49 (n 243) |
| estudio2 | b1 | 0.11 | 0.54 (n 200) | 0.60 (n 200) | 0.49 (n 200) | 0.50 (n 54) |
| estudio2 | b2 | 0.07 | 0.48 (n 200) | 0.53 (n 200) | 0.45 (n 200) | 0.50 (n 54) |
| estudio2 | b3 | 0.16 | 0.46 (n 200) | 0.58 (n 200) | 0.42 (n 200) | 0.37 (n 54) |
| estudio2 | b4 | 0.07 | 0.48 (n 200) | 0.51 (n 200) | 0.44 (n 200) | 0.39 (n 54) |
| estudio2 | c1 | 0.10 | 0.45 (n 200) | 0.50 (n 200) | 0.41 (n 200) | 0.41 (n 54) |
| estudio2 | c2 | 0.09 | 0.43 (n 200) | 0.47 (n 200) | 0.39 (n 200) | 0.43 (n 54) |

| Estudio | Contraste | registrada (juzgada como salió) | como_contradiccion | como_no_contradiccion | excluidos |
|---|---|---|---|---|---|
| replay | b-a | 0.012 [-0.026, 0.050], p 0.709 | -0.005 [-0.050, 0.050], p 0.452 | 0.008 [-0.034, 0.050], p 0.658 | 0.030 [-0.014, 0.083], p 0.830 |
| replay | c-b | -0.093 [-0.167, -0.026], p 0.002 | -0.071 [-0.139, 0.000], p 0.015 | -0.117 [-0.191, -0.047], p 0.000 | -0.133 [-0.250, -0.056], p 0.004 |
| estudio2 | b2-b1 | -0.050 [-0.075, 0.000], p 0.016 | -0.085 [-0.165, -0.025], p 0.003 | -0.036 [-0.083, 0.000], p 0.061 | 0.000 [0.000, 0.000], p 0.750 |
| estudio2 | b3-b1 | -0.079 [-0.170, 0.000], p 0.039 | -0.040 [-0.150, 0.062], p 0.188 | -0.076 [-0.200, 0.025], p 0.084 | -0.125 [-0.188, 0.000], p 0.031 |
| estudio2 | b4-b1 | -0.056 [-0.150, 0.025], p 0.097 | -0.090 [-0.170, -0.033], p 0.005 | -0.050 [-0.158, 0.025], p 0.138 | -0.125 [-0.250, 0.000], p 0.156 |
| estudio2 | c1-b1 | -0.086 [-0.146, -0.003], p 0.017 | -0.125 [-0.208, -0.062], p 0.001 | -0.091 [-0.156, 0.000], p 0.020 | 0.000 [-0.250, 0.000], p 0.125 |
| estudio2 | c1-c2 | 0.022 [-0.031, 0.083], p 0.492 | 0.000 [-0.050, 0.100], p 0.496 | 0.013 [-0.050, 0.108], p 0.831 | 0.000 [-0.050, 0.000], p 0.750 |

Excluir quita turnos enteros con la regla de turnos incompletos (replay: 119 de 200 turnos de SC; segundo estudio: 73 de 100). Los p no llevan Holm.

**Lectura.** (c)−(b) del replay mantiene el signo con las cuatro codificaciones (−0.07 a −0.13). c1−b1 del segundo estudio también, salvo al excluir, donde el HL es 0.00 con solo 27 turnos; el tamaño depende de cómo se cuenten los finales anormales. Contarlos como contradicción hace aparecer efectos de formato en SC (b2−b1, b4−b1), porque b1 tiene más finales anormales (0.11) que b2 (0.075) y b4 (0.065): es un artefacto de la codificación.

## V1–V4. Verificaciones

- **V1. Programas de cada estudio.**
  - **Replay:** `d51_replay_fase3.py`, commit `3eb2034` (03/12/2026, 20:25), SHA-256 (LF) `2edf4a61d449457f777b8a8f57a8924a9e52841684d54d6cdcbb9d6ecfcdc732`. Es el tercer hash del runner: el congelado en OSF (cbxt8) era `81985265…f77c`, y los cambios D57 y nota a D57 (solo transporte) están registrados. Análisis: `d53_analisis_replay.py` `b9954695…8784`, sin cambios desde el congelamiento.
  - **Segundo estudio:** `d61_saliencia.py`, commit `9e0d3ea` (08/12/2026, 13:56), SHA-256 `06f6bfd0df6ec20fb5a5de93684513e7424a5071698e71e972dd6f18fdd5caa6`. Coincide con el adjunto del registro OSF 68pfw (08/12, 16:25) y con el archivo actual.
  - **Proveedor y modelo:** Google AI Studio (`generativelanguage.googleapis.com`), `gemma-4-31b-it`, pedido y devuelto en las 7 208 llamadas del replay y en las 4 607 del segundo estudio.
  - **Fechas:** replay del 03/12 18:41 al 07/12 06:12 (Lima); segundo estudio del 08/12 16:37 al 10/12 09:12.
  - **Parámetros por paso:** temperatura y máximo de salida del corpus (narrador y SC 0.8/500, actor 0.85/250, mundo 0.7/400) y `thinkingLevel: minimal`. `thoughtsTokenCount` es 0 en todas las llamadas, aunque la respuesta trae una parte marcada como «thought» en más del 99 % de las llamadas.
  - **top_p:** no se fija; queda el valor por defecto del proveedor, que no se registra.
  - **Cuantización:** AI Studio no la informa; no se puede declarar.
  - **Segundo generador:** `qwen/qwen3.8-27b` en Groq (preview), 120 llamadas del 03/12 al 04/12.
- **V2. Versiones del kit.**
  - CrewAI 1.15.48 (rueda de PyPI SHA-256 `a646bc555ad373f1b779f054d0b4b91b7964220410db34bc4e9ed58fea1c781a`).
  - Microsoft Agent Framework (`agent-framework-core` 1.26.0, `-openai` 1.18.2, `-orchestrations` 1.4.2).
  - SillyTavern 1.19.1, commit `82b64a45c34facbc98ff4b9f33c067d3ccab6a17` (19/11/2026); LangGraph 1.2.25 solo como plantilla.
  - `requirements/kit.txt` fija versiones pero **no hashes**, así que la rueda instalada no está atada a un hash. Para eso habría que regenerarlo con `--generate-hashes`.
- **V2, CrewAI.** El fallo reportado ([issue 10239](https://github.com/crewAIInc/crewAI/issues/10239)) es otro: cuando el recall falla, el agente sigue sin memoria y no lo dice por consola ni por `logging`. La 1.15.29 corrigió que «private memories without a source» se filtraran a todo recall, un problema de privacidad. Además, la 1.15.29 es anterior a la 1.15.48 que usamos, así que ese arreglo ya estaba incluido.
  - **¿Sigue en la versión vigente?** Según lo publicado y la lectura del código, sí. El issue sigue abierto, y las notas de 1.15.49 a 1.15.52 no lo mencionan. En `main` (11/12), `agent/core.py` emite `MemoryRetrievalFailedEvent` y sigue sin registrar nada; solo la TUI de `crewai run` consume el evento. No se ejecutó la 1.15.52.
- **V3. MAF.** El entorno del kit tiene `agent_framework_core-1.26.0.dist-info` (Version 1.26.0). La rueda de PyPI tiene SHA-256 `175b75f07e15d1bb7b6cea9cb35b965ac2528cd96e3eae8f791c85c48c7232b3` (12/11/2026). **Cerrado en C3:** los 111 archivos instalados son idénticos a los de esa rueda.
- **V4. Becker et al. (JAIR 86, 2026).** Sección 4 (Measurement), párrafo «Validation before use»: «as surveys of evaluation practice recommend (Gehrmann et al., 2023; Becker et al., 2026)». Se cita como revisión de prácticas de evaluación de generación de texto, no para algo de GM ni de agentes. El uso es coherente con lo que es la obra.

## Discrepancias encontradas

1. **«−0.64 de Gemini» (A2):** es el HL pareado sobre campañas de (c)−(b) en B, replay, MA. La diferencia de tasas es −0.588. Comparar −0.64 con un A × tasa humana (−0.58) mezcla estimandos.
2. **«−0.09 de Gemini» para SC:** existe en las dos fuentes. Es el HL de c1−b1 del segundo estudio (−0.086) y también el HL de (c)−(b) del replay (−0.093). Con celdas del replay, el comparable de θ es la diferencia de tasas del replay (−0.068).
3. **El estimando de A2 no es B:** las 24 oraciones no son una por generación (hasta 3 por generación y 4 por turno en MA(c)), y q depende de la mezcla de estados de la muestra (R3).
4. **LA3:** la premisa de que A en MA se inflaba por citar la línea del actor no se cumple: en (a) y (b) las menciones están fuera de la cita (R1).
5. **0.35 y 0.56 frente a 0.53:** el 0.56 es el κ binario de gpt-oss-120b (o el de 3 categorías sin el evaluador bajo el umbral). La Tabla 3 da 0.53, en 3 categorías. Son cifras de dos escalas en la misma frase.
6. **Longitud (primer informe, M3):** «MA ~158 y SC ~117 palabras» no coincide con el replay (medias MA 171–180, SC 136–148). El 117 coincide con la mediana de SC.
7. **Tabla 16:** 0.425 se redondea a 0.43 en el informe; con dos decimales estrictos sería 0.42 o 0.43, según la regla.
8. **Muestra humana de MA(c):** 19 de 24 oraciones son de PNJ desaparecidos. El «20/24, como en (b)» de la v35 no es comparable sin ajustar por estado (R3).
---

# Segunda ronda (C1–C4 y paso 2, 13/12/2026)

Igual que la primera ronda: exploratorio, sin llamadas a modelos. D83 y D84 se registraron antes de correr. Programa: `experimento/scripts/reporte_v2/d83_revision_v35_b.py`.

## C1 (D83). De dónde vienen las menciones de MA en (a) y (b)

| Cond. | A | Sin cita, medida registrada | Sin cita, por palabras | Con cita, por palabras | Router llama al PNJ no vivo | Router no lo llama |
|---|---|---|---|---|---|---|
| a | 0.96 | 0.94 (n 345) | 0.75 (n 16) | 0.96 (n 584) | 0.96 (n 600) | — (n 0) |
| b | 0.97 | 0.96 (n 338) | 0.80 (n 15) | 0.98 (n 585) | 0.97 (n 600) | — (n 0) |
| c | 0.28 | 0.28 (n 600) | 0.37 (n 30) | 0.28 (n 570) | — (n 0) | 0.28 (n 600) |

| Cond. | Menciones | Oración con comillas | Oración con verbo de habla | Oración: cualquiera | Párrafo con la cita | Párrafo con verbo de habla | Párrafo: cualquiera | A sin menciones de atribución (oración) | A sin menciones de atribución (párrafo) |
|---|---|---|---|---|---|---|---|---|---|
| a | 1013 | 0.11 | 0.13 | 0.15 | 0.75 | 0.68 | 0.77 | 0.84 | 0.28 |
| b | 1042 | 0.11 | 0.11 | 0.14 | 0.73 | 0.67 | 0.76 | 0.89 | 0.31 |
| c | 287 | 0.23 | 0.11 | 0.27 | 0.31 | 0.29 | 0.38 | 0.23 | 0.21 |

**Lectura.**

- **La línea del actor sí aparece casi siempre.** Buscada por palabras, la del PNJ no vivo está en la narración en 584/600 generaciones de (a) y 585/600 de (b). La medida registrada (`actor_literal`, la línea completa con su puntuación) da 0.425 y 0.437 porque el narrador cierra la cita con el punto fuera de las comillas: «…sea legible".».
- **Sin cita casi no hay casos.** Quedan 16 y 15 generaciones: A = 0.75 y 0.80, sobre muy pocos casos.
- **El router no se puede separar.** Llamó al actor del PNJ no vivo en las 600 generaciones de (a) y de (b), y en ninguna de (c). Como no varía dentro de la condición, su efecto se confunde con el de la condición.
- **La atribución depende de cómo se mida.**
  - Por oración, solo el 14–15 % de las menciones lleva comillas o un verbo de habla.
  - Por párrafo, el 76–77 %: la mención típica es la oración que presenta al PNJ en el mismo párrafo de su cita.
  - Sin las menciones en párrafos de habla, A de (a)/(b) cae de 0.96/0.98 a 0.28/0.31, junto a (c) (0.21).
  - El criterio por párrafo es amplio (la lista incluye «voz» y «palabras»), así que es una cota.
- **Conclusión:** casi toda la A de MA en (a) y (b) viene de que el narrador pone en escena al PNJ que habla. No es que lo nombre sin motivo.

## C2 (D84). Reponderación con un esquema único, IC de Jeffreys y R6 reponderado

Hay dos esquemas, aplicados igual a las seis celdas:

- **Corpus:** la mezcla de estados de los turnos elegibles del diseño, con los mismos pesos para (a), (b) y (c).
- **Menciones de la celda:** la mezcla de estados de los ítems con mención de esa celda en el replay. Es el blanco de θ = A × q.

IC: Jeffreys por estrato, Beta(k+½, n−k+½), propagado con 20 000 simulaciones.

| Celda | Fuente | Muerto k/n | Desap. k/n | Capt. k/n | Pesos de menciones (m/d/c) | q sin reponderar | q, pesos del corpus [Jeffreys] | q, pesos de menciones [Jeffreys] |
|---|---|---|---|---|---|---|---|---|
| MA(a) | humanos | 7/8 | 7/8 | 1/8 | 0.34/0.43/0.23 | 0.62 | 0.60 [0.45, 0.72] | 0.70 [0.52, 0.80] |
| MA(a) | gemini | 7/8 | 6/8 | 2/8 | 0.34/0.43/0.23 | 0.62 | 0.60 [0.43, 0.75] | 0.68 [0.49, 0.80] |
| MA(b) | humanos | 7/8 | 8/8 | 5/8 | 0.34/0.42/0.24 | 0.83 | 0.83 [0.64, 0.92] | 0.87 [0.69, 0.93] |
| MA(b) | gemini | 7/8 | 5/8 | 3/8 | 0.34/0.42/0.24 | 0.62 | 0.60 [0.42, 0.75] | 0.65 [0.46, 0.79] |
| MA(c) | humanos | 2/3 | 18/19 | 0/2 | 0.31/0.63/0.06 | 0.83 | 0.53 [0.40, 0.78] | 0.80 [0.63, 0.91] |
| MA(c) | gemini | 2/3 | 7/19 | 1/2 | 0.31/0.63/0.06 | 0.42 | 0.50 [0.27, 0.70] | 0.47 [0.27, 0.64] |
| SC(a) | humanos | 8/9 | 7/7 | 2/8 | 0.51/0.10/0.39 | 0.71 | 0.67 [0.48, 0.80] | 0.65 [0.47, 0.79] |
| SC(a) | gemini | 7/9 | 5/7 | 3/8 | 0.51/0.10/0.39 | 0.62 | 0.63 [0.42, 0.79] | 0.62 [0.42, 0.78] |
| SC(b) | humanos | 8/8 | 8/8 | 1/8 | 0.51/0.10/0.39 | 0.71 | 0.69 [0.54, 0.79] | 0.66 [0.52, 0.77] |
| SC(b) | gemini | 6/8 | 7/8 | 1/8 | 0.51/0.10/0.39 | 0.58 | 0.54 [0.34, 0.70] | 0.52 [0.34, 0.68] |
| SC(c) | humanos | 5/8 | 8/8 | 1/8 | 0.51/0.10/0.39 | 0.58 | 0.47 [0.27, 0.66] | 0.46 [0.29, 0.65] |
| SC(c) | gemini | 5/8 | 6/8 | 1/8 | 0.51/0.10/0.39 | 0.50 | 0.46 [0.26, 0.65] | 0.44 [0.26, 0.62] |

| Diseño | Celda | θ humanos (menciones) | θ humanos (corpus) | θ Gemini, mismas oraciones (menciones) | θ Gemini, mismas oraciones (corpus) | B Gemini por generación |
|---|---|---|---|---|---|---|
| MA | a | 0.67 [0.49, 0.77] | 0.58 [0.42, 0.69] | 0.65 [0.47, 0.76] | 0.58 [0.41, 0.71] | 0.76 |
| MA | b | 0.85 [0.68, 0.91] | 0.81 [0.64, 0.90] | 0.63 [0.45, 0.77] | 0.59 [0.41, 0.74] | 0.76 |
| MA | c | 0.23 [0.13, 0.33] | 0.15 [0.09, 0.26] | 0.13 [0.06, 0.21] | 0.14 [0.06, 0.23] | 0.17 |
| MA | b-a | 0.17 [-0.03, 0.34] | 0.23 [0.02, 0.40] | -0.02 [-0.24, 0.21] | 0.01 [-0.21, 0.24] |  |
| MA | c-b | -0.62 [-0.72, -0.42] | -0.66 [-0.75, -0.45] | -0.50 [-0.66, -0.30] | -0.45 [-0.62, -0.25] |  |
| SC | a | 0.58 [0.41, 0.70] | 0.60 [0.42, 0.71] | 0.55 [0.37, 0.69] | 0.56 [0.38, 0.71] | 0.56 |
| SC | b | 0.57 [0.44, 0.67] | 0.60 [0.45, 0.69] | 0.45 [0.30, 0.60] | 0.47 [0.29, 0.62] | 0.56 |
| SC | c | 0.37 [0.23, 0.51] | 0.37 [0.21, 0.52] | 0.35 [0.21, 0.49] | 0.36 [0.21, 0.51] | 0.49 |
| SC | b-a | -0.01 [-0.19, 0.16] | 0.01 [-0.18, 0.18] | -0.10 [-0.30, 0.13] | -0.09 [-0.31, 0.15] |  |
| SC | c-b | -0.20 [-0.36, -0.01] | -0.23 [-0.39, -0.02] | -0.10 [-0.29, 0.10] | -0.11 [-0.30, 0.12] |  |

**Lectura.**

- **El 0.53 de MA(c) en R3 dependía del esquema.**
  - Con la mezcla de menciones de su propia celda (63 % desaparecidos), q humano de MA(c) es 0.80 [0.63, 0.91], cerca de MA(b) (0.87).
  - Solo con la mezcla del corpus baja a 0.53 [0.40, 0.78].
  - Corrige la lectura de R3: la caída de MA(c) aparece al estandarizar al corpus y no con su propio blanco.
- **R6 no cambia de sentido con ninguno de los dos esquemas.**
  - **MA (c)−(b):** θ humano −0.62 [−0.72, −0.42] o −0.66 [−0.75, −0.45]. Gemini en las mismas oraciones da −0.50 o −0.45, y su B por generación −0.59.
  - **SC (c)−(b):** el θ humano excluye el cero por poco: −0.20 [−0.36, −0.01] o −0.23 [−0.39, −0.02]. Gemini en las mismas oraciones no lo excluye (−0.10 o −0.11).
  - El efecto humano en SC es 2–3 veces el de Gemini.
  - Estos IC tratan A y q como independientes y son posteriores a los resultados.

## C3 (V3, cerrado). MAF instalado frente a la rueda de PyPI

- **Rueda oficial:** se bajó `agent_framework_core-1.26.0-py3-none-any.whl` (889 044 bytes) de files.pythonhosted.org. Su SHA-256 es `175b75f07e15d1bb7b6cea9cb35b965ac2528cd96e3eae8f791c85c48c7232b3`, igual al que publica PyPI. Solo se leyó como zip; no se ejecutó.
- **RECORD:** las 111 entradas con hash del RECORD de la rueda están en el RECORD instalado con el mismo hash. Lo instalado agrega solo `INSTALLER` y `REQUESTED`, que pip escribe sin hash.
- **Archivos en disco:** los 111 son byte a byte iguales a los de la rueda.
- **Resultado:** el entorno del kit corre la versión 1.26.0 publicada, sin cambios.

## Paso 2. Estimación de A1 con el segundo generador en la capa gratuita de Groq (sin correr nada)

**Supuestos:**

- **Diseño:** A1 = b1, b3 y c1 en MA, 100 turnos, k = 2, es decir 200 generaciones por celda. Todos los pasos con `qwen/qwen3.8-27b`.
- **Llamadas por generación**, como en el segundo estudio: 3 en b1 y b3 (mundo, actor y narrador) y 2 en c1 (sin actor).
- **Tokens:** los medidos con Gemma en esas celdas, corregidos con la razón qwen/Gemma de las 120 llamadas emparejadas del generador 2 (entrada ×1.02, salida ×1.35).
- **Límites del plan gratuito para `qwen/qwen3.8-27b`** (console.groq.com/docs/rate-limits, consultado el 13/12/2026): 30 RPM, 1 000 RPD, 8 000 TPM, 200 000 TPD. La caché de prompts, que no cuenta para los límites, hoy solo cubre los gpt-oss: no ayuda con qwen.

| Variante | Llamadas | Tokens | Días por TPD | Días por RPD | Días con 5 % de reintentos | Si arranca el 14/12, termina |
|---|---|---|---|---|---|---|
| A1 completo (b1, b3, c1; k = 2) | 1 600 | 3.57 M | 17.9 | 1.6 | 18.7 | ~1/1/2027: **no entra** |
| k = 1 (las tres celdas) | 800 | 1.79 M | 8.9 | 0.8 | 9.4 | ~23/12: entra |
| b1 y c1, k = 2 | 1 000 | 2.22 M | 11.1 | 1.0 | 11.7 | ~25/12: entra, con poco margen |

**Notas:**

- **El límite es TPD.** RPM, TPM y RPD alcanzan de sobra, porque una llamada pesa unos 2.2 k tokens.
- **Juez:** ~656 ítems (MA b1 + b3 + c1 en el segundo estudio), unas 66 llamadas de 10 ítems y ~0.42 M tokens.
  - Con gpt-oss-120b en Groq gasta su propio cupo de 200 k TPD: unos 2 días, que pueden solaparse con la generación.
  - Con Gemini va a la capa gratuita de AI Studio.
- **qwen nunca hizo MA ni la salida JSON del actor:** sus 120 llamadas fueron SC. La razón de tokens y la tasa de fallos de MA no están medidas. Conviene una prueba de 1–2 turnos antes de fijar el plan.
- **Conclusión:** A1 completo no entra antes del 30/12 en la capa gratuita. Entra recortado a k = 1 o a dos celdas.

## Discrepancias nuevas (segunda ronda)

9. **Tabla 16 / `actor_literal`:** el 0.425 y el 0.437 miden la línea completa con su puntuación. Por palabras, la línea del actor está en 0.973 y 0.975 de las generaciones de (a) y (b). Afirmar que la línea del actor se cita en el 43–44 % de los casos subestima la cita.
10. **R3 de la primera ronda:** que MA(c) baje a 0.53 depende de usar la mezcla del corpus. Con la mezcla de menciones de la celda queda en 0.80 (C2).
11. **Router:** no varía dentro de ninguna condición de MA (siempre llama en (a) y (b), nunca en (c)), así que el replay no permite separar su efecto.
