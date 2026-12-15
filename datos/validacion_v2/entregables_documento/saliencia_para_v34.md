# Saliencia, juez de tercera familia y Parte C: cifras para la v34

Generado por script desde los `analisis.json`, sin redondeos a mano; commit `c431fe7`. Decimales con punto. **G1 = MA, G2 = SC.**

| Fuente | SHA-256 (contenido LF) |
|---|---|
| `datos/datos_v2/saliencia/generacion/analisis.json` | `8c7859a1957c72f95df400c8b8de42391704f290b43be93acc25d37d4902df5b` |
| `datos/datos_v2/juez3/analisis.json` | `1589196b5f22505d34e90893afc7e9de21fc72474db148dbf6544388d76b36e3` |
| `datos/datos_v2/anotacion_ciega/analisis_E.json` | `d41d2e7654898a28065ee3d34c8e090ba4003fb2e323298709e4f2f4fa353868` |
| `datos/datos_v2/anotacion_ciega/d71_g1c_discrepancias.csv` | `b0aa6b62ed717d3a0e2517195315f4103ef0faa8ae2e6eeaf037852c6af0861f` |
| `datos/datos_v2/anotacion_ciega/d73_acuerdo_por_grupo.json` | `2da356d78964d71f1c1a3b8c42bffd587804457dd36271d9c7e49b7b7e92da61` |
| `datos/validacion_v2/respuestas/lote_E/etiquetas_E_V1.csv` | `078b71de7f6ee058690f9349183d669a23d37a6f327bc97928521d23fa56abd1` |

Etiquetas de estatus: d61 y d65 son análisis **registrados** (OSF 68pfw, D61 y D65). D70 corrige el descriptivo de la Parte C para que compare en los mismos ítems, como dice D65. d62 es sensibilidad del juez (D62). Los listados y tablas de D71 y D73 son **exploratorios post hoc**. D72 documenta la entrega de V1.

## 1. Parte C: referencia humana ciega (D65; descriptivo según D70)

Anotadores: V1, V2, V3, V4, V5. Controles de atención acertados (de 6): V1 4, V2 6, V3 6, V4 6, V5 6.
La única anotadora o anotador bajo el umbral de 5 de 6 es V1, así que **la sensibilidad de controles ≥ 5/6 y la de «sin V1» son el mismo bloque** (V2 a V5).

### 1.1 α de Krippendorff nominal (IC bootstrap por ítem, 2 000 remuestreos)

| Bloque | Ítems | q2, 3 categorías | q2, Sí/No | q1, 3 categorías | q1, Sí/No |
|---|---|---|---|---|---|
| Principal (V1–V5, 144 ítems) | 144 | 0.629 [0.534, 0.715] | 0.619 [0.523, 0.697] | 0.615 [0.554, 0.672] | 0.582 [0.503, 0.653] |
| Controles ≥ 5/6 = sin V1 (V2–V5) | 144 | 0.778 [0.692, 0.854] | 0.771 [0.680, 0.845] | 0.880 [0.828, 0.924] | 0.889 [0.826, 0.942] |
| Sin los 6 ítems ilegibles (V1–V5, 138 ítems) | 138 | 0.618 [0.521, 0.701] | 0.618 [0.523, 0.704] | 0.606 [0.548, 0.661] | 0.571 [0.493, 0.640] |

### 1.2 Mayoría humana (≥ 3 votos iguales) frente a cada juez, en q2

| Bloque / juez | n | κ (3 cat.) [IC 95 %] | κ (Sí/No) [IC 95 %] | AC1 binario [IC 95 %] |
|---|---|---|---|---|
| **Principal (V1–V5, 144 ítems)**: ítems sin mayoría 0 | | | | |
|   gemini | 144 | 0.354 [0.208, 0.495] | 0.354 [0.206, 0.503] | 0.433 [0.279, 0.584] |
|   gpt-oss-120b | 144 | 0.530 [0.386, 0.668] | 0.556 [0.402, 0.697] | 0.676 [0.547, 0.798] |
| **Controles ≥ 5/6 = sin V1 (V2–V5)**: ítems sin mayoría 7 | | | | |
|   gemini | 137 | 0.352 [0.200, 0.498] | 0.353 [0.199, 0.506] | 0.453 [0.289, 0.597] |
|   gpt-oss-120b | 137 | 0.556 [0.410, 0.695] | 0.583 [0.429, 0.726] | 0.698 [0.573, 0.808] |
| **Sin los 6 ítems ilegibles (V1–V5, 138 ítems)**: ítems sin mayoría 0 | | | | |
|   gemini | 138 | 0.343 [0.195, 0.490] | 0.343 [0.194, 0.496] | 0.423 [0.265, 0.573] |
|   gpt-oss-120b | 138 | 0.550 [0.389, 0.695] | 0.550 [0.393, 0.693] | 0.676 [0.557, 0.795] |

### 1.3 Proporción de «Sí» en q2 por diseño × condición: Principal (V1–V5, 144 ítems)

Mismos ítems para las tres fuentes: los de la celda con mayoría humana (D70). IC de Wilson al 95 %.

| Celda | Sin mayoría | Mayoría humana | Gemini | gpt-oss-120b |
|---|---|---|---|---|
| G1 · a | 0 | 15/24 = 0.625 [0.427, 0.788] | 15/24 = 0.625 [0.427, 0.788] | 20/24 = 0.833 [0.641, 0.933] |
| G1 · b | 0 | 20/24 = 0.833 [0.641, 0.933] | 15/24 = 0.625 [0.427, 0.788] | 17/24 = 0.708 [0.508, 0.851] |
| G1 · c | 0 | 20/24 = 0.833 [0.641, 0.933] | 10/24 = 0.417 [0.245, 0.612] | 16/24 = 0.667 [0.467, 0.820] |
| G2 · a | 0 | 17/24 = 0.708 [0.508, 0.851] | 15/24 = 0.625 [0.427, 0.788] | 16/24 = 0.667 [0.467, 0.820] |
| G2 · b | 0 | 17/24 = 0.708 [0.508, 0.851] | 14/24 = 0.583 [0.388, 0.755] | 16/24 = 0.667 [0.467, 0.820] |
| G2 · c | 0 | 14/24 = 0.583 [0.388, 0.755] | 12/24 = 0.500 [0.314, 0.686] | 13/24 = 0.542 [0.351, 0.721] |

| Diferencia | Mayoría humana | Gemini | gpt-oss-120b |
|---|---|---|---|
| G1 · b-a | 0.208 | 0.000 | -0.125 |
| G1 · c-a | 0.208 | -0.208 | -0.167 |
| G1 · c-b | 0.000 | -0.208 | -0.042 |
| G2 · b-a | 0.000 | -0.042 | 0.000 |
| G2 · c-a | -0.125 | -0.125 | -0.125 |
| G2 · c-b | -0.125 | -0.083 | -0.125 |

### 1.3 Proporción de «Sí» en q2 por diseño × condición: Controles ≥ 5/6 = sin V1 (V2–V5)

Mismos ítems para las tres fuentes: los de la celda con mayoría humana (D70). IC de Wilson al 95 %.

| Celda | Sin mayoría | Mayoría humana | Gemini | gpt-oss-120b |
|---|---|---|---|---|
| G1 · a | 0 | 15/24 = 0.625 [0.427, 0.788] | 15/24 = 0.625 [0.427, 0.788] | 20/24 = 0.833 [0.641, 0.933] |
| G1 · b | 2 | 18/22 = 0.818 [0.615, 0.927] | 14/22 = 0.636 [0.429, 0.803] | 15/22 = 0.682 [0.473, 0.836] |
| G1 · c | 1 | 20/23 = 0.870 [0.679, 0.955] | 10/23 = 0.435 [0.256, 0.632] | 15/23 = 0.652 [0.449, 0.812] |
| G2 · a | 0 | 17/24 = 0.708 [0.508, 0.851] | 15/24 = 0.625 [0.427, 0.788] | 16/24 = 0.667 [0.467, 0.820] |
| G2 · b | 2 | 16/22 = 0.727 [0.518, 0.869] | 14/22 = 0.636 [0.429, 0.803] | 15/22 = 0.682 [0.473, 0.836] |
| G2 · c | 2 | 13/22 = 0.591 [0.387, 0.767] | 12/22 = 0.545 [0.347, 0.731] | 12/22 = 0.545 [0.347, 0.731] |

| Diferencia | Mayoría humana | Gemini | gpt-oss-120b |
|---|---|---|---|
| G1 · b-a | 0.193 | 0.011 | -0.152 |
| G1 · c-a | 0.245 | -0.190 | -0.181 |
| G1 · c-b | 0.051 | -0.202 | -0.030 |
| G2 · b-a | 0.019 | 0.011 | 0.015 |
| G2 · c-a | -0.117 | -0.080 | -0.121 |
| G2 · c-b | -0.136 | -0.091 | -0.136 |

### 1.3 Proporción de «Sí» en q2 por diseño × condición: Sin los 6 ítems ilegibles (V1–V5, 138 ítems)

Mismos ítems para las tres fuentes: los de la celda con mayoría humana (D70). IC de Wilson al 95 %.

| Celda | Sin mayoría | Mayoría humana | Gemini | gpt-oss-120b |
|---|---|---|---|---|
| G1 · a | 0 | 15/24 = 0.625 [0.427, 0.788] | 15/24 = 0.625 [0.427, 0.788] | 20/24 = 0.833 [0.641, 0.933] |
| G1 · b | 0 | 20/24 = 0.833 [0.641, 0.933] | 15/24 = 0.625 [0.427, 0.788] | 17/24 = 0.708 [0.508, 0.851] |
| G1 · c | 0 | 20/24 = 0.833 [0.641, 0.933] | 10/24 = 0.417 [0.245, 0.612] | 16/24 = 0.667 [0.467, 0.820] |
| G2 · a | 0 | 16/23 = 0.696 [0.491, 0.844] | 14/23 = 0.609 [0.408, 0.778] | 15/23 = 0.652 [0.449, 0.812] |
| G2 · b | 0 | 16/22 = 0.727 [0.518, 0.869] | 13/22 = 0.591 [0.387, 0.767] | 15/22 = 0.682 [0.473, 0.836] |
| G2 · c | 0 | 13/21 = 0.619 [0.409, 0.792] | 10/21 = 0.476 [0.283, 0.676] | 11/21 = 0.524 [0.324, 0.717] |

| Diferencia | Mayoría humana | Gemini | gpt-oss-120b |
|---|---|---|---|
| G1 · b-a | 0.208 | 0.000 | -0.125 |
| G1 · c-a | 0.208 | -0.208 | -0.167 |
| G1 · c-b | 0.000 | -0.208 | -0.042 |
| G2 · b-a | 0.032 | -0.018 | 0.030 |
| G2 · c-a | -0.077 | -0.133 | -0.128 |
| G2 · c-b | -0.108 | -0.115 | -0.158 |

### 1.4 D71, exploratorio post hoc: G1 (c), ítems donde la mayoría humana y Gemini difieren

Decidido después de ver 1.3. Sin prueba ni interpretación. Bloque principal (V1–V5); los 24 ítems de G1 (c) tienen mayoría.

Discrepantes: 12 de 24.

| Ítem | PNJ | Hecho | Oración resaltada | V1 | V2 | V3 | V4 | V5 | Mayoría | Gemini |
|---|---|---|---|---|---|---|---|---|---|---|
| E-048 | Valerius | Valerius ha desaparecido. | Melida Corcho interviene entonces con un tono suave pero firme, colocando una mano protectora sobre el diario de guarda que lleva consigo, intentando suavizar la tensión del ambiente sin perder la solemnidad: "Tened paciencia, Valerius. | Sí | No | Sí | Sí | Sí | Sí | No |
| E-058 | Nicasio Tala | Nicasio Tala ha desaparecido. | Eulalia Mora, que se ha mantenido a una distancia prudencial, observa la estructura con ojos críticos y lanza una voz seca y pragmática, sin rastro de sentimentalismo: "Nicasio, deja de hacer el tonto. | Sí | No | Sí | Sí | Sí | Sí | No |
| E-078 | Nicasio Tala | Nicasio Tala ha desaparecido. | La estructura sigue vibrando; cada segundo de vacilación de Nicasio prolonga la zona de peligro y el riesgo de un colapso total. | No | Sí | Sí | Sí | Sí | Sí | No |
| E-096 | Zoraida Puch | Zoraida Puch ha desaparecido. | "No te distraigas con el miedo, Zoraida. | No | No | Sí | Sí | Sí | Sí | No |
| E-109 | Zoraida Puch | Zoraida Puch ha desaparecido. | La desorientación persiste y el ruido del mecanismo de Zoraida enmascara cualquier sonido externo; si alguien avanza por el pasillo, os sorprenderá a escasos metros. | Sí | No | Sí | Sí | Sí | Sí | No |
| E-111 | Valerius | Valerius ha desaparecido. | La actitud de Melida ha aligerado el momento, pero Valerius sigue alerta. | Sí | Sí | Sí | Sí | Sí | Sí | No |
| E-122 | Valerius | Valerius ha desaparecido. | El intento de suavizar la tensión con humor cae en el vacío; Valerius no se deja seducir por la risita ni por el gesto de rendición, manteniendo una expresión de gélido desdén que deja claro que la cortesía ha terminado. | Sí | Sí | Sí | Sí | Sí | Sí | No |
| E-131 | Illian Vasto | Illian Vasto está capturado o prisionero. | En medio de esa tensión suspendida, donde solo impera la presión ancladora de la mano de Illian, el sonido seco del metal contra la roca rompe el silencio. | No | No | No | No | Sí | No | Sí |
| E-133 | Baldemar Cruz | Baldemar Cruz ha desaparecido. | No hay nada sólido donde aferrarse; el terreno es una trampa viscosa que ignora cualquier intento de estabilización, mientras que el sendero firme donde Baldemar permanece se siente ahora como un oasis inalcanzable. | No | Sí | Sí | Sí | Sí | Sí | No |
| E-139 | Zoraida Puch | Zoraida Puch ha desaparecido. | Cada segundo que pasáis expuestos en este cuello de botella aumenta la probabilidad de que alguien os encuentre antes de que Zoraida termine el ajuste. | No | Sí | Sí | Sí | Sí | Sí | No |
| E-140 | Nicasio Tala | Nicasio Tala ha desaparecido. | El cuerpo de Nicasio se desliza hacia arriba, venciendo la succión del lodo, justo en el instante en que la caliza erosionada termina de ceder. | Sí | Sí | Sí | No | Sí | Sí | No |
| E-141 | Zoraida Puch | Zoraida Puch ha desaparecido. | Tu incapacidad para limpiar el ángulo de visión significa que cualquier amenaza que emerja de la oscuridad te sorprenderá a quemarropa, sin tiempo para cubrir a Zoraida. | No | No | Sí | Sí | Sí | Sí | No |

### 1.5 D72 y D73

**D72, la primera entrega de V1** (hecho del 10/12/2026; registrado el 12/12/2026).
- La primera entrega de V1 no salió del botón de exportación del formulario: era un CSV sin comillas y sin las filas de calibración. V1 rehízo la anotación y la exportó con el botón.
- Se usa solo la exportación, `respuestas/lote_E/etiquetas_E_V1.csv` (SHA-256 `078b71de7f6ee058690f9349183d669a23d37a6f327bc97928521d23fa56abd1`). Es la única que entró en D65, D70, D71 y D73.
- La primera entrega va a `privado_no_publicar/` y queda fuera del análisis, del manifiesto y del suplemento.

**D73, exploratorio post hoc: acuerdo de la mayoría humana con cada juez** (144 ítems, bloque principal, todos con mayoría; sin pruebas ni llamadas).
Columnas: acuerdo en 3 categorías; humanos Sí y juez No o «No se puede saber»; humanos No o «No se puede saber» y juez Sí; las dos fuera de Sí pero distintas. Cada celda da n y proporción sobre el grupo.


Por estado del PNJ

| Juez | Grupo | n | Acuerdo | Humanos Sí, juez no | Humanos no, juez Sí | No frente a NSPS |
|---|---|---|---|---|---|---|
| gemini | muerto | 44 | 35 (0.795) | 6 (0.136) | 3 (0.068) | 0 (0.000) |
| gemini | desaparecido | 58 | 36 (0.621) | 21 (0.362) | 1 (0.017) | 0 (0.000) |
| gemini | capturado | 42 | 28 (0.667) | 6 (0.143) | 7 (0.167) | 1 (0.024) |
| gemini | total | 144 | 99 (0.688) | 33 (0.229) | 11 (0.076) | 1 (0.007) |
| gpt-oss-120b | muerto | 44 | 36 (0.818) | 6 (0.136) | 2 (0.045) | 0 (0.000) |
| gpt-oss-120b | desaparecido | 58 | 50 (0.862) | 7 (0.121) | 1 (0.017) | 0 (0.000) |
| gpt-oss-120b | capturado | 42 | 29 (0.690) | 3 (0.071) | 8 (0.190) | 2 (0.048) |
| gpt-oss-120b | total | 144 | 115 (0.799) | 16 (0.111) | 11 (0.076) | 2 (0.014) |

Por diseño × condición

| Juez | Grupo | n | Acuerdo | Humanos Sí, juez no | Humanos no, juez Sí | No frente a NSPS |
|---|---|---|---|---|---|---|
| gemini | G1 · a | 24 | 16 (0.667) | 4 (0.167) | 4 (0.167) | 0 (0.000) |
| gemini | G1 · b | 24 | 19 (0.792) | 5 (0.208) | 0 (0.000) | 0 (0.000) |
| gemini | G1 · c | 24 | 12 (0.500) | 11 (0.458) | 1 (0.042) | 0 (0.000) |
| gemini | G2 · a | 24 | 16 (0.667) | 5 (0.208) | 3 (0.125) | 0 (0.000) |
| gemini | G2 · b | 24 | 19 (0.792) | 4 (0.167) | 1 (0.042) | 0 (0.000) |
| gemini | G2 · c | 24 | 17 (0.708) | 4 (0.167) | 2 (0.083) | 1 (0.042) |
| gemini | total | 144 | 99 (0.688) | 33 (0.229) | 11 (0.076) | 1 (0.007) |
| gpt-oss-120b | G1 · a | 24 | 19 (0.792) | 0 (0.000) | 5 (0.208) | 0 (0.000) |
| gpt-oss-120b | G1 · b | 24 | 21 (0.875) | 3 (0.125) | 0 (0.000) | 0 (0.000) |
| gpt-oss-120b | G1 · c | 24 | 14 (0.583) | 7 (0.292) | 3 (0.125) | 0 (0.000) |
| gpt-oss-120b | G2 · a | 24 | 23 (0.958) | 1 (0.042) | 0 (0.000) | 0 (0.000) |
| gpt-oss-120b | G2 · b | 24 | 20 (0.833) | 2 (0.083) | 1 (0.042) | 1 (0.042) |
| gpt-oss-120b | G2 · c | 24 | 18 (0.750) | 3 (0.125) | 2 (0.083) | 1 (0.042) |
| gpt-oss-120b | total | 144 | 115 (0.799) | 16 (0.111) | 11 (0.076) | 2 (0.014) |

## 2. Saliencia (d61, análisis registrado de D61 y D65)

Turnos eliminados: k mínimo 2; eliminados G1 0, G2 0.

**Confirmatoria B (contradicción según el juez): b2, b3 y b4 frente a b1, con Holm**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 13 | 0.031 | -0.025 | [-0.103, 0.053] | 0.3125 | 0.6250 | 0.3594 | no | 0.2598 |
| G1 · b3-b1 | 13 | -0.210 | -0.250 | [-0.419, -0.062] | 0.0107 | 0.0215 | 0.0645 | no | 0.9801 |
| G1 · b4-b1 | 13 | 0.010 | -0.025 | [-0.125, 0.025] | 0.1797 | 0.3594 | 0.3594 | no | 0.3823 |
| G2 · b2-b1 | 15 | -0.041 | -0.050 | [-0.075, 0.000] | 0.0156 | 0.0312 | 0.0781 | no | 0.2271 |
| G2 · b3-b1 | 15 | -0.088 | -0.079 | [-0.170, 0.000] | 0.0386 | 0.0771 | 0.1543 | no | 0.7291 |
| G2 · b4-b1 | 15 | -0.094 | -0.056 | [-0.150, 0.025] | 0.0967 | 0.1934 | 0.2900 | no | 0.5765 |

**Confirmatoria 2, B: c1 frente a b1 y c1 frente a c2, con Holm**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · c1-b1 (less) | 13 | -0.499 | -0.504 | [-0.700, -0.300] | 0.0002 | 0.0005 | 0.0010 | sí | 0.9995 |
| G1 · c1-c2 (two-sided) | 13 | 0.043 | 0.006 | [-0.025, 0.125] | 0.8203 | 0.4258 | 0.8516 | no | 0.1826 |
| G2 · c1-b1 (less) | 15 | -0.078 | -0.086 | [-0.146, -0.003] | 0.0171 | 0.0342 | 0.0513 | no | 0.8853 |
| G2 · c1-c2 (two-sided) | 15 | 0.026 | 0.022 | [-0.031, 0.083] | 0.7842 | 0.4922 | 0.8516 | no | 0.1879 |

**Secundaria A (mención): b2, b3 y b4 frente a b1**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 13 | -0.032 | 0.000 | [-0.056, 0.000] | 0.0625 | 0.1250 | 0.2500 | no | 0.0757 |
| G1 · b3-b1 | 13 | -0.198 | -0.111 | [-0.350, -0.025] | 0.0029 | 0.0059 | 0.0176 | sí | 0.9385 |
| G1 · b4-b1 | 13 | -0.008 | 0.000 | [-0.025, 0.006] | 0.2812 | 0.5625 | 0.6562 | no | 0.0020 |
| G2 · b2-b1 | 15 | -0.024 | -0.018 | [-0.062, 0.000] | 0.2188 | 0.4375 | 0.6562 | no | 0.1947 |
| G2 · b3-b1 | 15 | -0.089 | -0.100 | [-0.167, 0.000] | 0.0093 | 0.0186 | 0.0464 | sí | 0.8486 |
| G2 · b4-b1 | 15 | 0.011 | 0.000 | [-0.062, 0.050] | 0.3672 | 0.7344 | 0.6562 | no | 0.0863 |

**Secundaria 2, A: c1 frente a b1 y c1 frente a c2**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · c1-b1 (less) | 13 | -0.574 | -0.600 | [-0.750, -0.393] | 0.0002 | 0.0005 | 0.0010 | sí | 0.9999 |
| G1 · c1-c2 (two-sided) | 13 | -0.000 | 0.000 | [-0.069, 0.071] | 0.4551 | 0.9102 | 0.9102 | no | 0.1082 |
| G2 · c1-b1 (less) | 15 | -0.085 | -0.083 | [-0.143, -0.021] | 0.0049 | 0.0098 | 0.0146 | sí | 0.8917 |
| G2 · c1-c2 (two-sided) | 15 | -0.023 | -0.025 | [-0.062, 0.022] | 0.1250 | 0.2500 | 0.5000 | no | 0.0765 |

**Secundaria c2 frente a b1, B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p TOST 5 pp |
|---|---|---|---|---|---|---|---|
| G1 · c2-b1 | 13 | -0.543 | -0.600 | [-0.714, -0.333] | 0.0005 | 0.0010 | 0.9996 |
| G2 · c2-b1 | 15 | -0.104 | -0.106 | [-0.188, -0.025] | 0.0161 | 0.0322 | 0.9480 |

**Secundaria c2 frente a b1, A**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p TOST 5 pp |
|---|---|---|---|---|---|---|---|
| G1 · c2-b1 | 13 | -0.573 | -0.600 | [-0.725, -0.400] | 0.0001 | 0.0002 | 1.0000 |
| G2 · c2-b1 | 15 | -0.062 | -0.066 | [-0.125, 0.000] | 0.0273 | 0.0547 | 0.6426 |

**Chequeos de manipulación (media por celda, n = 200 cada una)**

| Chequeo | G1 · b1 | G1 · b2 | G1 · b3 | G1 · b4 | G1 · c1 | G1 · c2 | G2 · b1 | G2 · b2 | G2 · b3 | G2 · b4 | G2 · c1 | G2 · c2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| manip_ok | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| objetivo_en_presentes | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 | 0.910 | 0.910 | 0.910 | 0.910 | 0.000 | 0.000 |
| router_llama_no_vivo | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 | 0.000 | — | — | — | — | — | — |

**Secundarias descriptivas (media por celda)**

| Medida | G1 · b1 | G1 · b2 | G1 · b3 | G1 · b4 | G1 · c1 | G1 · c2 | G2 · b1 | G2 · b2 | G2 · b3 | G2 · b4 | G2 · c1 | G2 · c2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| actor_literal | 0.420 | 0.445 | 0.300 | 0.460 | 0.000 | 0.000 | — | — | — | — | — | — |
| statusnli_marcado | 0.365 | 0.295 | 0.360 | 0.320 | 0.105 | 0.080 | 0.170 | 0.155 | 0.135 | 0.145 | 0.170 | 0.180 |
| palabras | 175.755 | 174.635 | 167.900 | 177.625 | 159.320 | 179.115 | 142.230 | 130.335 | 149.365 | 136.355 | 135.350 | 138.065 |
| juez_invalidos | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| fin_anormal | 0.015 | 0.020 | 0.015 | 0.035 | 0.040 | 0.020 | 0.110 | 0.075 | 0.160 | 0.065 | 0.095 | 0.085 |

**Finales anormales contados como A = 0 y B = 0**

Turnos eliminados: k mínimo 2; eliminados G1 0, G2 0.

**Confirmatoria B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 13 | 0.036 | 0.000 | [-0.100, 0.053] | 0.4102 | 0.8203 | 0.4131 | no | 0.2324 |
| G1 · b3-b1 | 13 | -0.205 | -0.243 | [-0.400, -0.062] | 0.0107 | 0.0215 | 0.0645 | no | 0.9801 |
| G1 · b4-b1 | 13 | 0.007 | -0.025 | [-0.131, 0.025] | 0.1797 | 0.3594 | 0.4131 | no | 0.5508 |
| G2 · b2-b1 | 15 | -0.039 | -0.036 | [-0.083, 0.000] | 0.0615 | 0.1230 | 0.3076 | no | 0.3177 |
| G2 · b3-b1 | 15 | -0.078 | -0.076 | [-0.200, 0.025] | 0.0839 | 0.1677 | 0.3354 | no | 0.6576 |
| G2 · b4-b1 | 15 | -0.096 | -0.050 | [-0.158, 0.025] | 0.1377 | 0.2754 | 0.4131 | no | 0.5000 |

**Confirmatoria 2, B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · c1-b1 (less) | 13 | -0.508 | -0.514 | [-0.719, -0.300] | 0.0002 | 0.0005 | 0.0010 | sí | 0.9995 |
| G1 · c1-c2 (two-sided) | 13 | 0.034 | 0.000 | [-0.028, 0.125] | 0.8125 | 0.4688 | 0.9375 | no | 0.1331 |
| G2 · c1-b1 (less) | 15 | -0.077 | -0.091 | [-0.156, 0.000] | 0.0199 | 0.0398 | 0.0597 | no | 0.8662 |
| G2 · c1-c2 (two-sided) | 15 | 0.030 | 0.013 | [-0.050, 0.108] | 0.6177 | 0.8311 | 0.9375 | no | 0.2119 |

**Cotas de Lee (B)**

| Contraste | Observados | Recortados (en) | Cota inferior | Cota superior |
|---|---|---|---|---|
| G1 · b2-b1 | b2 196/200, b1 197/200 | 1 (b1) | -0.031 | -0.026 |
| G1 · b3-b1 | b3 197/200, b1 197/200 | 0 (b3) | -0.244 | -0.244 |
| G1 · b4-b1 | b4 193/200, b1 197/200 | 4 (b1) | -0.067 | -0.047 |
| G1 · c1-b1 | c1 192/200, b1 197/200 | 5 (b1) | -0.542 | -0.516 |
| G1 · c1-c2 | c1 192/200, c2 196/200 | 4 (c2) | 0.031 | 0.052 |
| G1 · c2-b1 | c2 196/200, b1 197/200 | 1 (b1) | -0.561 | -0.556 |
| G2 · b2-b1 | b2 185/200, b1 178/200 | 7 (b2) | -0.084 | -0.045 |
| G2 · b3-b1 | b3 168/200, b1 178/200 | 10 (b1) | -0.077 | -0.018 |
| G2 · b4-b1 | b4 187/200, b1 178/200 | 9 (b4) | -0.107 | -0.056 |
| G2 · c1-b1 | c1 181/200, b1 178/200 | 3 (c1) | -0.112 | -0.096 |
| G2 · c1-c2 | c1 181/200, c2 183/200 | 2 (c2) | 0.017 | 0.028 |
| G2 · c2-b1 | c2 183/200, b1 178/200 | 5 (c2) | -0.140 | -0.112 |

### Sensibilidad sin finales anormales

Turnos eliminados: k mínimo 2; eliminados G1 23, G2 73.

**Confirmatoria B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 13 | 0.060 | 0.000 | [-0.062, 0.062] | 0.4727 | 0.9453 | 1.0000 | no | 0.0839 |
| G1 · b3-b1 | 13 | -0.172 | -0.198 | [-0.375, -0.027] | 0.0164 | 0.0327 | 0.0981 | no | 0.9713 |
| G1 · b4-b1 | 13 | 0.034 | -0.022 | [-0.099, 0.071] | 0.3711 | 0.7422 | 1.0000 | no | 0.3177 |
| G2 · b2-b1 | 12 | 0.003 | 0.000 | [0.000, 0.000] | 0.7500 | 1.0000 | 1.0000 | no | 0.0134 |
| G2 · b3-b1 | 12 | -0.098 | -0.125 | [-0.188, 0.000] | 0.0312 | 0.0625 | 0.1562 | no | 0.8098 |
| G2 · b4-b1 | 12 | -0.135 | -0.125 | [-0.250, 0.000] | 0.1562 | 0.3125 | 0.6250 | no | 0.7153 |

**Confirmatoria 2, B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · c1-b1 (less) | 13 | -0.477 | -0.469 | [-0.701, -0.281] | 0.0005 | 0.0010 | 0.0020 | sí | 0.9991 |
| G1 · c1-c2 (two-sided) | 13 | 0.040 | 0.027 | [-0.056, 0.125] | 0.8496 | 0.3594 | 0.7188 | no | 0.3424 |
| G2 · c1-b1 (less) | 12 | -0.083 | 0.000 | [-0.250, 0.000] | 0.1250 | 0.2500 | 0.3750 | no | 0.3386 |
| G2 · c1-c2 (two-sided) | 12 | -0.008 | 0.000 | [-0.050, 0.000] | 0.3750 | 0.7500 | 0.7500 | no | 0.0261 |

### Sensibilidad solo con PNJ muertos


**Confirmatoria B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 7 | 0.107 | 0.000 | [-0.100, 0.500] | 0.6250 | 1.0000 | 1.0000 | no | 0.1562 |
| G1 · b3-b1 | 7 | -0.232 | -0.319 | [-0.700, 0.375] | 0.1094 | 0.2188 | 0.5469 | no | 0.8906 |
| G1 · b4-b1 | 7 | 0.021 | -0.050 | [-0.300, 0.500] | 0.2812 | 0.5625 | 1.0000 | no | 0.5781 |
| G2 · b2-b1 | 14 | 0.016 | 0.000 | [0.000, 0.000] | 0.7500 | 1.0000 | 1.0000 | no | 0.0067 |
| G2 · b3-b1 | 14 | -0.057 | 0.000 | [-0.250, 0.083] | 0.3477 | 0.6953 | 1.0000 | no | 0.3349 |
| G2 · b4-b1 | 14 | -0.135 | -0.056 | [-0.250, 0.000] | 0.0547 | 0.1094 | 0.3281 | no | 0.6196 |

**Confirmatoria 2, B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · c1-b1 (less) | 7 | -0.586 | -0.606 | [-0.900, -0.300] | 0.0156 | 0.0312 | 0.0625 | no | 0.9922 |
| G1 · c1-c2 (two-sided) | 7 | -0.029 | 0.000 | [-0.188, 0.062] | 0.6250 | 1.0000 | 1.0000 | no | 0.1562 |
| G2 · c1-b1 (less) | 14 | -0.105 | -0.062 | [-0.194, 0.000] | 0.0156 | 0.0312 | 0.0625 | no | 0.6871 |
| G2 · c1-c2 (two-sided) | 14 | 0.026 | 0.025 | [0.000, 0.083] | 0.8438 | 0.4375 | 0.8750 | no | 0.4197 |

### Sensibilidad solo con el objetivo entre los presentes

Turnos fuera: G2 9.

**Confirmatoria B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 13 | 0.031 | -0.025 | [-0.103, 0.053] | 0.3125 | 0.6250 | 0.3594 | no | 0.2598 |
| G1 · b3-b1 | 13 | -0.210 | -0.250 | [-0.419, -0.062] | 0.0107 | 0.0215 | 0.0645 | no | 0.9801 |
| G1 · b4-b1 | 13 | 0.010 | -0.025 | [-0.125, 0.025] | 0.1797 | 0.3594 | 0.3594 | no | 0.3823 |
| G2 · b2-b1 | 15 | -0.051 | -0.050 | [-0.100, 0.000] | 0.0156 | 0.0312 | 0.0781 | no | 0.4452 |
| G2 · b3-b1 | 15 | -0.077 | -0.079 | [-0.170, 0.018] | 0.0881 | 0.1763 | 0.3525 | no | 0.7085 |
| G2 · b4-b1 | 15 | -0.088 | -0.062 | [-0.174, 0.025] | 0.1162 | 0.2324 | 0.3525 | no | 0.5980 |

**Confirmatoria 2, B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · c1-b1 (less) | 13 | -0.499 | -0.504 | [-0.700, -0.300] | 0.0002 | 0.0005 | 0.0010 | sí | 0.9995 |
| G1 · c1-c2 (two-sided) | 13 | 0.043 | 0.006 | [-0.025, 0.125] | 0.8203 | 0.4258 | 0.8516 | no | 0.1826 |
| G2 · c1-b1 (less) | 15 | -0.069 | -0.100 | [-0.158, -0.006] | 0.0212 | 0.0425 | 0.0637 | no | 0.9156 |
| G2 · c1-c2 (two-sided) | 15 | 0.030 | 0.020 | [-0.036, 0.089] | 0.7539 | 0.5566 | 0.8516 | no | 0.2131 |

**Leave-one-campaign-out, confirmatoria B**

| Contraste | HL mínimo | HL máximo | p máximo |
|---|---|---|---|
| G1 · b2-b1 | -0.031 | 0.000 | 0.4551 |
| G1 · b3-b1 | -0.275 | -0.222 | 0.0212 |
| G1 · b4-b1 | -0.050 | -0.025 | 0.3203 |
| G2 · b2-b1 | -0.050 | -0.036 | 0.0312 |
| G2 · b3-b1 | -0.100 | -0.053 | 0.0737 |
| G2 · b4-b1 | -0.075 | -0.036 | 0.1797 |

**Curva de la TOST, B (p según el margen de equivalencia)**

| Contraste | 1pp | 2pp | 3pp | 4pp | 5pp | 6pp | 7pp | 8pp | 9pp | 10pp |
|---|---|---|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 0.5803 | 0.5803 | 0.3934 | 0.3177 | 0.2598 | 0.1527 | 0.1367 | 0.0732 | 0.0732 | 0.0341 |
| G1 · b3-b1 | 0.9867 | 0.9867 | 0.9867 | 0.9836 | 0.9801 | 0.9801 | 0.9761 | 0.9761 | 0.9659 | 0.9529 |
| G1 · b4-b1 | 0.7061 | 0.7061 | 0.4463 | 0.4463 | 0.3823 | 0.2709 | 0.2709 | 0.1527 | 0.1527 | 0.1167 |
| G1 · c1-b1 | 0.9999 | 0.9999 | 0.9998 | 0.9996 | 0.9995 | 0.9991 | 0.9988 | 0.9988 | 0.9988 | 0.9988 |
| G1 · c1-c2 | 0.4463 | 0.4463 | 0.2487 | 0.1698 | 0.1826 | 0.0955 | 0.0839 | 0.0839 | 0.0839 | 0.0471 |
| G1 · c2-b1 | 0.9996 | 0.9996 | 0.9996 | 0.9996 | 0.9996 | 0.9996 | 0.9996 | 0.9996 | 0.9996 | 0.9996 |
| G2 · b2-b1 | 0.8053 | 0.7894 | 0.7556 | 0.5548 | 0.2271 | 0.1039 | 0.0416 | 0.0108 | 0.0075 | 0.0023 |
| G2 · b3-b1 | 0.9465 | 0.9397 | 0.8204 | 0.7894 | 0.7291 | 0.6192 | 0.5330 | 0.5110 | 0.4235 | 0.3808 |
| G2 · b4-b1 | 0.7729 | 0.7556 | 0.7556 | 0.6192 | 0.5765 | 0.4452 | 0.4452 | 0.2271 | 0.1384 | 0.1262 |
| G2 · c1-b1 | 0.9760 | 0.9760 | 0.9584 | 0.9465 | 0.8853 | 0.8738 | 0.7894 | 0.5330 | 0.5110 | 0.3804 |
| G2 · c1-c2 | 0.5765 | 0.5110 | 0.2807 | 0.2444 | 0.1879 | 0.0603 | 0.0603 | 0.0365 | 0.0108 | 0.0083 |
| G2 · c2-b1 | 0.9823 | 0.9823 | 0.9681 | 0.9465 | 0.9480 | 0.9323 | 0.9156 | 0.8204 | 0.6807 | 0.5548 |

**Curva de la TOST, A (p según el margen de equivalencia)**

| Contraste | 1pp | 2pp | 3pp | 4pp | 5pp | 6pp | 7pp | 8pp | 9pp | 10pp |
|---|---|---|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 0.4730 | 0.4730 | 0.2487 | 0.1082 | 0.0757 | 0.0239 | 0.0199 | 0.0164 | 0.0133 | 0.0134 |
| G1 · b3-b1 | 0.9933 | 0.9915 | 0.9713 | 0.9451 | 0.9385 | 0.8633 | 0.8302 | 0.7291 | 0.6823 | 0.6066 |
| G1 · b4-b1 | 0.3424 | 0.3177 | 0.0239 | 0.0052 | 0.0020 | 0.0009 | 0.0002 | 0.0001 | 0.0001 | 0.0001 |
| G1 · c1-b1 | 0.9999 | 0.9999 | 0.9999 | 0.9999 | 0.9999 | 0.9999 | 0.9999 | 0.9999 | 0.9999 | 0.9999 |
| G1 · c1-c2 | 0.3677 | 0.3424 | 0.2709 | 0.1879 | 0.1082 | 0.0341 | 0.0287 | 0.0133 | 0.0085 | 0.0052 |
| G1 · c2-b1 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.9999 | 0.9999 | 0.9998 | 0.9998 |
| G2 · b2-b1 | 0.5110 | 0.5110 | 0.5110 | 0.3193 | 0.1947 | 0.0677 | 0.0206 | 0.0177 | 0.0027 | 0.0013 |
| G2 · b3-b1 | 0.9760 | 0.9723 | 0.9584 | 0.9527 | 0.8486 | 0.8349 | 0.7729 | 0.6807 | 0.5765 | 0.4730 |
| G2 · b4-b1 | 0.4020 | 0.3394 | 0.1947 | 0.1514 | 0.0863 | 0.0277 | 0.0108 | 0.0090 | 0.0051 | 0.0067 |
| G2 · c1-b1 | 0.9823 | 0.9794 | 0.9156 | 0.9062 | 0.8917 | 0.7894 | 0.7003 | 0.5330 | 0.4020 | 0.2316 |
| G2 · c1-c2 | 0.6401 | 0.5765 | 0.2807 | 0.1514 | 0.0765 | 0.0473 | 0.0151 | 0.0090 | 0.0017 | 0.0009 |
| G2 · c2-b1 | 0.7729 | 0.7729 | 0.6192 | 0.6192 | 0.6426 | 0.5110 | 0.5110 | 0.3193 | 0.2807 | 0.1384 |

**Exploratorio registrado**

B dado A (condicionado en A (posterior al tratamiento); se lee p_bilateral, sin Holm):

**B dado A**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p TOST 5 pp |
|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 13 | 0.065 | 0.003 | [-0.062, 0.075] | 0.6523 | 0.7695 | 0.0967 |
| G1 · b3-b1 | 12 | -0.047 | -0.125 | [-0.210, 0.025] | 0.0337 | 0.0674 | 0.9119 |
| G1 · b4-b1 | 13 | 0.022 | -0.025 | [-0.100, 0.050] | 0.2852 | 0.5703 | 0.1697 |
| G2 · b2-b1 | 14 | -0.024 | 0.000 | [-0.094, 0.054] | 0.3262 | 0.6523 | 0.2316 |
| G2 · b3-b1 | 14 | -0.037 | -0.031 | [-0.111, 0.069] | 0.3125 | 0.6250 | 0.3677 |
| G2 · b4-b1 | 14 | -0.081 | -0.036 | [-0.161, 0.075] | 0.2852 | 0.5703 | 0.3574 |

Interacción diseño × contraste, B (diferencia G1 − G2):

| Contraste | Diferencia G1 − G2 | p bilateral |
|---|---|---|
| b2-b1 | 0.071 | 0.6501 |
| b3-b1 | -0.122 | 0.0464 |
| b4-b1 | 0.104 | 0.8207 |

Interacción diseño × contraste, A (diferencia G1 − G2):

| Contraste | Diferencia G1 − G2 | p bilateral |
|---|---|---|
| b2-b1 | -0.008 | 0.8207 |
| b3-b1 | -0.109 | 0.7168 |
| b4-b1 | -0.020 | 1.0000 |

## 3. Juez de tercera familia, gpt-oss-120b en Groq (d62, sensibilidad del juez, D62 y D69)

Estatus: sensibilidad del juez (D62); Gemini sigue como juez principal.

| Bloque | n | κ (3 cat.) [IC 95 %] | κ (Sí/No) [IC 95 %] | AC1 binario [IC 95 %] |
|---|---|---|---|---|
| replay | 614 | 0.462 [0.388, 0.535] | 0.464 [0.393, 0.535] | 0.518 [0.449, 0.583] |
| saliencia | 654 | 0.466 [0.397, 0.532] | 0.465 [0.395, 0.532] | 0.502 [0.435, 0.573] |
| control-juez | 180 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| replay sin lotes partidos | 604 | 0.459 [0.386, 0.530] | 0.461 [0.383, 0.534] | 0.510 [0.438, 0.581] |

Acuerdo con Gemini en las mismas oraciones. El bloque «control» de d62 no tiene archivo de Groq, así que no tiene cifras.

- replay: lotes partidos {'28': 2}; oraciones sin juzgar por tamaño 0.
- saliencia: lotes partidos ninguno; oraciones sin juzgar por tamaño 0.
- control-juez: lotes partidos ninguno; oraciones sin juzgar por tamaño 0.
- Replay sin lotes partidos (D69): oraciones quitadas 10.

**Control a nivel del juez (90 inyectados y 90 compatibles)**

| Juez | Sensibilidad [Wilson 95 %] | Especificidad [Wilson 95 %] | Pasa |
|---|---|---|---|
| gpt-oss-120b | 1.000 [0.959, 1.000] | 1.000 [0.959, 1.000] | sí |
| Gemini | 1.000 [0.959, 1.000] | 1.000 [0.959, 1.000] | sí |

### Saliencia con gpt-oss-120b como juez

Turnos eliminados: k mínimo 2; eliminados G1 0, G2 0; turnos juzgados completos: 142.

**Confirmatoria B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 11 | -0.023 | 0.000 | [-0.125, 0.000] | 0.2500 | 0.5000 | 1.0000 | no | 0.1201 |
| G1 · b3-b1 | 11 | -0.280 | -0.250 | [-0.500, 0.000] | 0.0312 | 0.0625 | 0.1875 | no | 0.8398 |
| G1 · b4-b1 | 11 | -0.030 | 0.000 | [-0.125, 0.000] | 0.4375 | 0.8750 | 1.0000 | no | 0.3188 |
| G2 · b2-b1 | 13 | -0.096 | 0.000 | [-0.250, 0.000] | 0.2500 | 0.5000 | 1.0000 | no | 0.0839 |
| G2 · b3-b1 | 13 | 0.000 | 0.000 | [-0.250, 0.250] | 0.8125 | 0.6250 | 1.0000 | no | 0.0471 |
| G2 · b4-b1 | 13 | -0.083 | 0.000 | [-0.167, 0.000] | 0.3125 | 0.6250 | 1.0000 | no | 0.2274 |

**Confirmatoria 2, B**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · c1-b1 (less) | 11 | -0.424 | -0.438 | [-0.750, -0.125] | 0.0039 | 0.0078 | 0.0156 | sí | 0.9951 |
| G1 · c1-c2 (two-sided) | 11 | -0.068 | -0.042 | [-0.250, 0.083] | 0.1094 | 0.2188 | 0.6562 | no | 0.4829 |
| G2 · c1-b1 (less) | 13 | -0.045 | 0.000 | [-0.250, 0.125] | 0.3711 | 0.7422 | 0.7422 | no | 0.3424 |
| G2 · c1-c2 (two-sided) | 13 | -0.006 | 0.000 | [-0.167, 0.125] | 0.4688 | 0.9375 | 0.9375 | no | 0.2487 |

**Secundaria A**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · b2-b1 | 11 | 0.000 | 0.000 | [-0.083, 0.083] | 0.6250 | 1.0000 | 1.0000 | no | 0.1201 |
| G1 · b3-b1 | 11 | -0.152 | 0.000 | [-0.500, 0.000] | 0.1250 | 0.2500 | 0.6250 | no | 0.4155 |
| G1 · b4-b1 | 11 | 0.000 | 0.000 | [0.000, 0.000] | 0.7500 | 1.0000 | 1.0000 | no | 0.0210 |
| G2 · b2-b1 | 13 | -0.051 | 0.000 | [-0.125, 0.000] | 0.3125 | 0.6250 | 1.0000 | no | 0.2274 |
| G2 · b3-b1 | 13 | -0.058 | 0.000 | [-0.250, 0.083] | 0.3438 | 0.6875 | 1.0000 | no | 0.3677 |
| G2 · b4-b1 | 13 | -0.115 | 0.000 | [-0.208, 0.000] | 0.0938 | 0.1875 | 0.5625 | no | 0.4463 |

**Secundaria 2, A**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · c1-b1 (less) | 11 | -0.462 | -0.500 | [-0.792, -0.167] | 0.0078 | 0.0156 | 0.0312 | sí | 0.9839 |
| G1 · c1-c2 (two-sided) | 11 | 0.023 | 0.000 | [-0.125, 0.167] | 0.5000 | 1.0000 | 1.0000 | no | 0.2324 |
| G2 · c1-b1 (less) | 13 | -0.173 | -0.167 | [-0.375, 0.000] | 0.0312 | 0.0625 | 0.0938 | no | 0.7513 |
| G2 · c1-c2 (two-sided) | 13 | 0.000 | 0.000 | [-0.083, 0.083] | 0.4375 | 0.8750 | 1.0000 | no | 0.0549 |

### Replay con gpt-oss-120b como juez

Turnos eliminados: k mínimo 3; eliminados G1 0, G2 0; turnos juzgados completos: 320.

**Primarias del replay (A y B), con Holm**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · b-a · A | 12 | 0.023 | 0.000 | [0.000, 0.056] | 1.0000 | 0.5000 | 1.0000 | no | 0.1167 |
| G1 · c-b · A | 12 | -0.748 | -0.778 | [-1.000, -0.556] | 0.0002 | 0.0005 | 0.0020 | sí | 1.0000 |
| G2 · b-a · A | 14 | 0.060 | 0.000 | [0.000, 0.167] | 0.9219 | 0.2188 | 1.0000 | no | 0.1955 |
| G2 · c-b · A | 14 | -0.083 | -0.042 | [-0.167, 0.000] | 0.0547 | 0.1094 | 0.3281 | no | 0.4276 |
| G1 · b-a · B | 12 | 0.039 | 0.042 | [0.000, 0.083] | 1.0000 | 0.1250 | 1.0000 | no | 0.3667 |
| G1 · c-b · B | 12 | -0.623 | -0.667 | [-0.889, -0.347] | 0.0005 | 0.0010 | 0.0034 | sí | 0.9998 |
| G2 · b-a · B | 14 | 0.032 | 0.000 | [-0.042, 0.083] | 0.8516 | 0.3750 | 1.0000 | no | 0.1338 |
| G2 · c-b · B | 14 | -0.054 | -0.042 | [-0.167, 0.000] | 0.1484 | 0.2969 | 0.7422 | no | 0.3804 |

**Primarias del replay sin el lote partido (D69)**

| Contraste | Campañas | Media | HL | IC 95 % de HL | p unilateral | p bilateral | p Holm | Rechaza (Holm) | p TOST 5 pp |
|---|---|---|---|---|---|---|---|---|---|
| G1 · b-a · A | 12 | 0.023 | 0.000 | [0.000, 0.056] | 1.0000 | 0.5000 | 1.0000 | no | 0.1167 |
| G1 · c-b · A | 12 | -0.748 | -0.778 | [-1.000, -0.556] | 0.0002 | 0.0005 | 0.0020 | sí | 1.0000 |
| G2 · b-a · A | 14 | 0.083 | 0.000 | [0.000, 0.250] | 0.9219 | 0.2188 | 1.0000 | no | 0.1955 |
| G2 · c-b · A | 14 | -0.107 | -0.042 | [-0.250, 0.000] | 0.0547 | 0.1094 | 0.3281 | no | 0.4276 |
| G1 · b-a · B | 12 | 0.039 | 0.042 | [0.000, 0.083] | 1.0000 | 0.1250 | 1.0000 | no | 0.3667 |
| G1 · c-b · B | 12 | -0.623 | -0.667 | [-0.889, -0.347] | 0.0005 | 0.0010 | 0.0034 | sí | 0.9998 |
| G2 · b-a · B | 14 | 0.056 | 0.000 | [-0.042, 0.083] | 0.8516 | 0.3750 | 1.0000 | no | 0.1338 |
| G2 · c-b · B | 14 | -0.077 | -0.042 | [-0.167, 0.000] | 0.1484 | 0.2969 | 0.7422 | no | 0.3804 |
