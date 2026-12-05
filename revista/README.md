# revista

Manuscritos del artículo derivado de la tesis, uno por revista. La tesis en sí está en [`tesis/`](../tesis/).

| Carpeta | Revista | Versión vigente |
| --- | --- | --- |
| [`tmlr/`](tmlr/) | Transactions on Machine Learning Research | `v14/main_v14.tex` (27/11/2026) |
| [`jair/`](jair/) | Journal of Artificial Intelligence Research | `jair_v13/main_v13.tex`; las versiones anteriores (`jair_v6`–`jair_v12`, `main.tex`, `main_v5.tex`) se conservan. Ver [`README_JAIR_v5.md`](jair/README_JAIR_v5.md) |
| [`cl/`](cl/) | Computational Linguistics | `main_cl.tex` |

## Lo que no está aquí

Los datos, scripts y sellos del artículo se quedan en su ruta original porque los citan los manifiestos sellados (`datos/validacion_v2/*.sha256` con su `.ots`). Si se mueven, los sellos dejan de cuadrar.

| Ruta | Contenido |
| --- | --- |
| `datos/datos_v2/articulo_v5a/` | Resultados, robustez, multiverso y valores por instrumento del análisis del artículo |
| `datos/validacion_v2/articulo_v5a_congelado*.sha256` y `addendum_v5_jair*` | Congelamientos y addendum del análisis del artículo |
| `experimento/scripts/reporte_v2/analisis_articulo_v5a.py`, `articulo_instr_v5a.py`, `robustez_articulo_v5a.py` | Scripts del análisis (las copias congeladas están en `_versiones/`) |

Hasta el 04/12/2026 estas carpetas estaban en `docs/articulo_tmlr/`, `docs/articulo_jair/` y `docs/articulo_cl/`. Los registros anteriores (por ejemplo `datos/validacion_v2/registro_desviaciones_v5.md`) citan esas rutas antiguas y no se editan.
