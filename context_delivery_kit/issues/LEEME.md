# Borradores de issue (publicados el 04/12/2026)

**Publicados el 04/12/2026 desde la cuenta de Bryan, con su aprobación para esta ocasión:**
- CrewAI: https://github.com/crewAIInc/crewAI/issues/10239
- SillyTavern: https://github.com/SillyTavern/SillyTavern/issues/6300

El texto es el de los dos `.md`, repartido en los campos de la plantilla de cada repo. Antes de publicar se repitió la búsqueda de duplicados (desde el 01/12): no había ninguno.

Los dos `.md` no mencionan el artículo, la tesis ni el kit. Los `repro_*.py` son los scripts que verificaron cada repro sin stub y sin LLM (USD 0); se corrieron el 02/12/2026.

## Búsqueda de issues existentes (`gh api search/issues`, 02/12/2026)

- **crewAIInc/crewAI:** 11 consultas (por ejemplo «memory recall error», «MemoryRetrievalFailedEvent» o «memory recall fails silently»). No hay ningún issue sobre el fallo silencioso de la recuperación. Lo más cercano:
  - #8394 (cerrado): el fallo de un *save* deja el spinner trabado. Es otro tema.
  - #8556/#8557 (abierto): piden que el recall **no** reviente cuando falla `list_scopes`. Confirma que la degradación a «sin memoria» es por diseño. El borrador no la discute: pide que sea visible.
- **SillyTavern/SillyTavern:** 6 consultas. Lo más cercano es **#5864** (abierto, etiquetas Confirmed y Low Priority). Documenta que ST «es efectivamente de una ventana» y que con dos ventanas se pierden *escrituras* (la última gana). Su PR opcional es #5865, abierto y sin fusionar. Nuestro caso es el lado de *lectura*, y también ocurre sin segunda ventana: basta editar el archivo en disco. Por eso el borrador va como issue nuevo y cita #5864. Si Bryan prefiere, puede ir como comentario en #5864.

## Documentación de SillyTavern (criterio 3c)

- La página de World Info no menciona caché, pestañas, recarga ni dispositivos.
- Barrido de las 107 páginas del sitemap de docs.sillytavern.app con patrones de varias pestañas, varios dispositivos, «stale», «reload», «cached» y «in sync»: no hay nada sobre el comportamiento.
- **No está documentado como caché esperada**, así que sigue en «lost by defect».

## Verificación en upstream

Los dos defectos siguen en la rama principal:

| Repo | Rama | Evidencia |
|---|---|---|
| CrewAI | `main@ae7e4dc` | `core.py:983` y `:2023` («degrades to no memory»); `event_listener.py` no maneja `MemoryRetrievalFailedEvent` |
| SillyTavern | `staging@c96a1d0` | `world-info.js:2041-2042` y `:2054` |
