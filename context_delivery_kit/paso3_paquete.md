# Kit de entrega de contexto: Paso 3, paquete (D50, 02/12/2026)

| # | Resultado | Archivo |
|---|---|---|
| 1 | El kit se instala con `pip install -e context_delivery_kit`. El núcleo (stub y plantilla) solo usa la biblioteca estándar. Los frameworks entran como extras con las versiones de los resultados: `[crewai]`, `[maf]`, `[langgraph]` y `[sillytavern]`. | `pyproject.toml` |
| 2 | Adaptador de nuestro motor **sin la base**. Llama a las funciones reales que arman los prompts (`db.Campaña.contexto_escena`, `contexto_escena_narrador`, `vertical_slice_g1.ficha_pnj_actor`) y al router; solo la conexión es falsa. Con los interruptores apagados (código del corpus) **fallan** los tests (a) y (b); con la corrección **pasan**. | `adaptadores/motor_casos.py` |
| 3 | Plantilla mínima en LangGraph: el caso positivo pasa y el defecto inyectado falla. No cuenta en la tabla. | `adaptadores/langgraph_plantilla.py` |
| 4 | README en inglés con el checklist de una página (0–4 y casos límite), el uso con código propio, la tabla de resultados y los límites. | `README.md` |
| 5 | Notebook para Colab, sin claves ni GPU. Muestra el motor con el defecto (falla), con la corrección (pasa), Agent Framework en vivo y las tablas guardadas de CrewAI y SillyTavern. Se genera desde `notebook/construir_notebook.py`. | `notebook/context_delivery_demo.ipynb` |
| 6 | Versión anónima: 91 archivos, sin cadenas identificables (verificado por el propio exportador), con licencia MIT de «Anonymous Authors». Sin cachés ni `demo_out` (nota de D50). | `exportar_anonimo.py` → `validacion_v2/_trabajo/cdk_anonimo.zip` (141 KB) y `cdk_anonimo.MANIFEST.sha256` |

## Verificación

- **El notebook en un venv limpio**, con solo `[maf]` instalado y Python 3.12:
  - la demo tarda **6 s**;
  - la instalación local tardó 4 s porque salió de la caché de uv. En Colab la descarga de `[maf]` no está medida; estimo entre 20 y 60 s, así que el total queda por debajo de 2 minutos.
- **La copia anónima corre sola:** el kit instalado desde `cdk_anonimo` da el mismo resultado, en 6 s. Los resultados guardados del repo no cambian, porque la demo escribe en `CDK_OUT`.
- `tests/test_stub.py` pasa.

## Hashes (SHA-256)

```
06790c0b996f1ffd7a6351cd3baea822dba629570995d002de4259f790a24c2d  cdk_anonimo.zip   (reemplaza a 97fcf24d…1390, nota de D50)
1a46f1806e92e323f637d7d3ca4ed0ed160aa360ee3d99753554f62f4deaaa59  cdk_anonimo.MANIFEST.sha256
96cbac5c3c22ceb25267a8ec0d8521491bc70f643dab94658272f4e8669592d1  src/context_delivery_kit/stub.py
a4723412ebc109d83a9a5bd189c3d0391aa5bcc642876b163481ed74d89c1704  src/context_delivery_kit/plantilla.py
eae03eb0d6715c298fa68c54b6f841779d401c9933fda82af7dc796ad5da135c  adaptadores/motor_casos.py
d79f2b21243b13541da3329a4220a7fbe4939c586498c0976567aa175d231f9b  notebook/context_delivery_demo.ipynb
9db9175e13481e7199e10b0dc7a88a479bb54ddd359e0531ec73b6ab13834eb6  resultados/hashes.sha256   (los 26 JSONL del Paso 2)
```

## Salvedades

- **El stub y la plantilla cambiaron después del Paso 2:** pasé los docstrings y los mensajes al inglés, y el cuerpo del 500 de `/embeddings` dice ahora «embeddings down». Ninguno de los dos cambios toca lo que se captura ni lo que se verifica.
- **En las copias del motor** reemplacé la sigla del proyecto por «proyecto» y «la tesis» por «el estudio»: son 11 líneas, todas de comentarios. Los hashes de esos 7 archivos son los de `MANIFEST.sha256`, no los del repo.
- `tabla_por_caso.md` está en inglés, con categoría y nombres descriptivos (nota de D50). La celda en vivo de Agent Framework del notebook todavía imprime los nombres internos de los casos.
- **Falta lo que hace Bryan:**
  - pegar en el notebook la URL del zip anónimo (`REPO_ZIP_URL`);
  - subir el contenido de `cdk_anonimo.zip` a un repo nuevo y anonimizarlo en anonymous.4open.science;
  - borrar a mano la carpeta vieja `_trabajo/cdk_anonimo/`, que quedó desactualizada.
