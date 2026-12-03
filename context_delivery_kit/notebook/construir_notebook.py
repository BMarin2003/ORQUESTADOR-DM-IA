"""Builds context_delivery_demo.ipynb from the cells below (standard library only). The same cells run as a plain
script with `python construir_notebook.py --run` (used to time the demo locally).
"""
import json
import sys
from pathlib import Path

CELDAS = [
    ("markdown", """# Context-delivery test: does the state reach each agent's prompt?
No LLM is called: an OpenAI-compatible stub answers fixed text and records every request.
1. Our game-master engine **with the defect** (the state never reaches the prompt): the test **fails**.
2. The same engine **with the fix**: the test **passes**.
3. A third-party framework (Microsoft Agent Framework) produces its table live; stored tables for CrewAI and SillyTavern follow.

Runs on a CPU runtime in about two minutes. No keys."""),
    ("code", """# 1. Get the code (skip if you already opened this notebook from a checkout)
import os, pathlib, urllib.request, zipfile
REPO_ZIP_URL = ""  # zip URL of the (anonymised) repository
if not pathlib.Path("context_delivery_kit").exists() and REPO_ZIP_URL:
    urllib.request.urlretrieve(REPO_ZIP_URL, "repo.zip")
    zipfile.ZipFile("repo.zip").extractall(".")
    raiz = next(p.parent for p in pathlib.Path(".").rglob("context_delivery_kit/pyproject.toml"))
    os.chdir(raiz)
print(os.getcwd())"""),
    ("code", """# 2. Install the kit with the Agent Framework extra (pinned versions)
import subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-e", "./context_delivery_kit[maf]"], check=True)"""),
    ("code", """# 3. Our engine, without its database: defect -> FAIL, fix -> PASS
import sys
sys.path.insert(0, "context_delivery_kit/adaptadores")
import motor_casos
r = motor_casos.demo()"""),
    ("code", """# 4. Microsoft Agent Framework, live (writes to ./demo_out, not to the stored results)
import json, os, pathlib, subprocess, sys
os.environ["CDK_OUT"] = "demo_out"
subprocess.run([sys.executable, "context_delivery_kit/adaptadores/maf_casos.py"], check=True)
print("| case | agent | personaje | estado | lugar | relacion |\\n|---|---|---|---|---|---|")
for f in sorted(pathlib.Path("demo_out/maf").glob("*.json")):
    res = json.loads(f.read_text(encoding="utf-8"))
    por = {}
    for x in res["filas"]:
        por.setdefault(x["agente"], {})[x["campo"]] = por.get(x["agente"], {}).get(x["campo"], False) or x["llego"]
    for ag, c in sorted(por.items()):
        print(f"| {res['caso']} | {ag} | " + " | ".join("yes" if c.get(k) else "NO" for k in ("personaje", "estado", "lugar", "relacion")) + " |")"""),
    ("code", """# 5. Stored results for CrewAI and SillyTavern (produced with the same stub; SHA-256 in resultados/hashes.sha256)
import pathlib
texto = pathlib.Path("context_delivery_kit/resultados/tabla_por_caso.md").read_text(encoding="utf-8")
try:
    from IPython.display import Markdown, display
    display(Markdown(texto))
except ImportError:
    print(texto)"""),
]


def notebook():
    cells = [{"cell_type": t, "metadata": {}, "source": s.splitlines(keepends=True),
              **({"execution_count": None, "outputs": []} if t == "code" else {})} for t, s in CELDAS]
    return {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                         "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}


if __name__ == "__main__":
    if "--run" in sys.argv:
        for t, s in CELDAS[2 if "--sin-instalar" not in sys.argv else 3:]:  # from the install cell on
            if t == "code":
                exec(compile(s, "<celda>", "exec"), {})
    else:
        salida = Path(__file__).with_name("context_delivery_demo.ipynb")
        salida.write_text(json.dumps(notebook(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("escrito", salida)
