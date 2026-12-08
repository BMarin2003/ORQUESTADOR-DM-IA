# Insumos de la v31 que no dependen del replay (04/12/2026)

Esto completa `validacion_v2/_trabajo/insumos_v31_redaccion.md` (del 03/12), que ya trae las correcciones A1–A18, la tabla diagnóstica, los apéndices y la ética. Aquí están las piezas de su sección G que se pueden escribir antes de tener resultados. El texto en inglés va tal cual al artículo.

| Archivo | Va en | Contenido |
|---|---|---|
| `replay.tex` | sección nueva, después de «What reached the prompt» | diseño del replay, tal como quedó en el preregistro congelado (muestra, condiciones, modelo, medidas A y B, pruebas, potencia, controles) y los cambios posteriores al registro |
| `kit.tex` | sección nueva, después del replay | el test de entrega aplicado a CrewAI, Microsoft Agent Framework y SillyTavern (23 casos: 12, 8 y 3) |
| `implicaciones.tex` | sección nueva, antes de la Discusión | «Implications for evaluating agents with external memory» |
| `dev_filas.tex` | Tabla de desvíos (`tab:dev`), después de Dev-48–54 | filas Dev-55, Dev-56 y Dev-57, con las 7 columnas de la sección E4 |
| `datasheet_jueces.tex` | apéndice «Corpus Datasheet», al final de «Content, licenses and uses» | la línea sobre los jueces en capa gratuita (decisión del 07/12; juez de tercera familia `gpt-oss-120b` en Groq desde el 08/12); cuando ese juez se use. Desde el 08/12 (D65), también la línea de licencias del corpus (SRD 5.1, CC BY 4.0), con la salvedad de las etiquetas de trasfondo de los PJ en un comentario |

## Antes de pegar

1. **Anonimato.** Los dos issues se publicaron desde la cuenta personal de Bryan: [crewAI #10239](https://github.com/crewAIInc/crewAI/issues/10239) y [SillyTavern #6300](https://github.com/SillyTavern/SillyTavern/issues/6300). En la versión para revisión **no se enlazan**; `kit.tex` dice «links withheld for review». Los enlaces entran en la versión final.
2. **Marcadores:**
   - `\url{ANON-OSF}` es el enlace anónimo de OSF, que está en `_trabajo/osf_link_anonimo.txt`;
   - `\url{ANON-KIT}` es el repositorio anónimo del kit, cuando se suba `cdk_anonimo.zip`;
   - `% [REPLAY]` marca lo que se escribe con los resultados.
3. **Reglas de estilo de la v31.** Como máximo dos cifras por oración y ningún código Dev en el cuerpo: solo los usa la tabla del apéndice.

## Fuentes de cada cifra

- **Replay:** preregistro congelado (`_trabajo/preregistro_replay_OSF_borrador.md`), secciones 2 a 10.
  - 200 turnos por diseño, con un tope de 20 por campaña: 13 campañas de MA y 17 de SC.
  - Contexto reconstruido de SC: 2 207 de 2 207 turnos iguales. Router de MA: 4 290 de 4 290.
  - κ = 0,72 [0,54; 0,87]. d_z mínimo detectable: 0,80 en MA y 0,65 en SC.
  - Margen de equivalencia: ±5 pp. Control positivo: 30 turnos por diseño. Segundo generador: 60 turnos de SC.
- **Cambios posteriores al registro:** D57, su resultado y su nota de ejecución, en `registro_desviaciones_v5.md`.
- **Kit:** D49 (resultado), D50 y sus notas, y `context_delivery_kit/resultados/tabla_por_caso.md`.
  - 23 casos: 12 entregados, 8 condicionales por diseño y 3 perdidos por defecto, con 2 causas. El control con el defecto inyectado se detecta en 3 de 3.
  - De los 8 condicionales, 5 dependen del turno (el top-5 de CrewAI y 4 de palabra clave de SillyTavern). Los otros 3 dependen de qué agente lleva el provider (Agent Framework, 2 casos) o de que el LLM fusione los recuerdos (CrewAI, 1 caso).

## Verificación

- Citas y referencias revisadas contra `v30/refs.bib` y las etiquetas de la v30: no falta ninguna.
- Llaves y entornos balanceados.
- **Compilado el 04/12** con tectonic 0.17.0 (`C:\Users\bryan\tools\tectonic\tectonic.exe`), dentro de la fuente de la v30 (`_trabajo/v30_fuente.zip`, con el `math_commands.tex` de `v22/`). Las tres secciones quedan en las páginas 10 a 12, sin referencias ni citas indefinidas y sin cajas desbordadas nuevas. La única que aparece ya estaba en `apendices.tex:21`.
- **Extensión:** unas 2,4 páginas (replay 1,2, kit 0,6 e implicaciones 0,6). Hay que contarlas dentro del tope de 12 páginas del cuerpo.
- **Las filas de desvíos se pegan en la tabla, no con `\input`:** un `\input` dentro de un `tabular`, seguido de `\bottomrule`, da «Misplaced \noalign».
