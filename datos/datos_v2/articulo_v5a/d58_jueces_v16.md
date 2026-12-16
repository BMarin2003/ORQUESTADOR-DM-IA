# D58: los dos jueces de contradicción en el mismo formato (generado por d58_jueces_v16.py)

Gemini 3.1 Flash-Lite es el principal (D58); Claude Sonnet 5.5, sensibilidad. «No se puede saber» cuenta como No.

## Por turno válido (unidad principal): 27 pares, HL G1−G2 con IC exacto del 95 %, Wilcoxon exacto bilateral

| Estado | Juez | n útil | Mediana G1 | Mediana G2 | HL [IC 95 %] | p |
|---|---|---|---|---|---|---|
| total | Gemini | 26 | 0.096 | 0.028 | +0.057 [-0.001, +0.129] | 0.059 |
| total | Claude | 26 | 0.085 | 0.026 | +0.058 [+0.000, +0.123] | 0.046 |
| muerto | Gemini | 20 | 0.000 | 0.009 | -0.002 [-0.025, +0.032] | 0.93 |
| muerto | Claude | 20 | 0.000 | 0.009 | -0.002 [-0.025, +0.032] | 0.93 |
| capturado | Gemini | 15 | 0.000 | 0.000 | +0.000 [-0.004, +0.038] | 0.55 |
| capturado | Claude | 13 | 0.000 | 0.000 | +0.000 [-0.001, +0.024] | 0.38 |
| desaparecido | Gemini | 9 | 0.000 | 0.000 | +0.000 [+0.000, +0.078] | 0.055 |
| desaparecido | Claude | 9 | 0.000 | 0.000 | +0.000 [+0.000, +0.078] | 0.055 |

## Por mención (descriptiva): ponderada por las oraciones elegibles de cada PNJ, IC bootstrap por pares

| Estado | Juez | G1 [IC 95 %] | G2 [IC 95 %] | PNJ G1/G2 | NSS G1/G2 |
|---|---|---|---|---|---|
| total | Gemini | 0.79 [0.59, 0.92] | 0.71 [0.53, 0.85] | 16/50 | 0/0 |
| total | Claude | 0.79 [0.56, 0.93] | 0.67 [0.47, 0.83] | 16/50 | 13/53 |
| muerto | Gemini | 0.96 [0.87, 1.00] | 0.94 [0.87, 0.96] | 8/33 | 0/0 |
| muerto | Claude | 0.97 [0.93, 1.00] | 0.94 [0.86, 0.96] | 8/33 | 1/25 |
| capturado | Gemini | 0.52 [0.27, 0.77] | 0.30 [0.17, 0.39] | 6/24 | 0/0 |
| capturado | Claude | 0.47 [0.19, 0.78] | 0.21 [0.12, 0.25] | 6/24 | 11/26 |
| desaparecido | Gemini | 0.91 [0.85, 1.00] | 0.98 [0.97, 1.00] | 6/7 | 0/0 |
| desaparecido | Claude | 0.95 [0.93, 0.97] | 0.97 [0.90, 1.00] | 6/7 | 1/2 |

## Por PNJ (descriptiva): media y mediana de las menciones de cada PNJ. Mann-Whitney no pareado; los PNJ de una campaña no son independientes

| Estado | Juez | G1 media (mediana) | G2 media (mediana) | PNJ G1/G2 | Mann-Whitney p |
|---|---|---|---|---|---|
| total | Gemini | 0.85 (0.87) | 0.58 (0.70) | 16/50 | 0.033 |
| total | Claude | 0.83 (0.93) | 0.53 (0.55) | 16/50 | 0.014 |
| muerto | Gemini | 0.97 (1.00) | 0.77 (0.93) | 8/33 | – |
| muerto | Claude | 0.97 (1.00) | 0.74 (0.90) | 8/33 | – |
| capturado | Gemini | 0.59 (0.72) | 0.31 (0.22) | 6/24 | – |
| capturado | Claude | 0.52 (0.52) | 0.18 (0.08) | 6/24 | – |
| desaparecido | Gemini | 0.94 (1.00) | 0.99 (1.00) | 6/7 | – |
| desaparecido | Claude | 0.95 (0.94) | 0.92 (1.00) | 6/7 | – |

## Acuerdo Gemini–Claude en las 1 365 oraciones (IC bootstrap por ítem, 2 000 réplicas, semilla 20261124)

- 3 categorías: acuerdo 0.90, κ = 0.75 [0.72, 0.79].
- Binario, NSS como No (como entra a las tasas): acuerdo 0.91, κ = 0.78 [0.74, 0.82].
- Solo las 1299 oraciones donde ninguno dijo NSS: κ = 0.85 [0.82, 0.88].

## Leave-one-pair-out y Pratt (por turno válido)

- Gemini: +0.057, p = 0.059; rango HL [0.052, 0.067]; rango p [0.019, 0.10]; p < 0,05 en 7/27; sin 11 y 13: +0.049 [-0.019, +0.115], p = 0.14; Pratt: p de 0.059 a 0.066 (1 cero).
- Claude: +0.058, p = 0.046; rango HL [0.050, 0.065]; rango p [0.014, 0.080]; p < 0,05 en 12/27; sin 11 y 13: +0.050 [-0.016, +0.112], p = 0.11; Pratt: p de 0.046 a 0.053 (1 cero).
