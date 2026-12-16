"""El stub responde en los tres formatos y guarda cada request. Solo biblioteca estándar.
Uso: py -m pytest context_delivery_kit/tests/test_stub.py -q
"""
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from context_delivery_kit import stub  # noqa: E402


def post(url, body):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", "X-Agent": "narrador"})
    return urllib.request.urlopen(req).read().decode()


def test_stub(tmp_path):
    log = tmp_path / "c.jsonl"
    srv, base = stub.arrancar(0, log)
    try:
        msgs = [{"role": "system", "content": "Vane: muerto"}, {"role": "user", "content": "hola"}]
        r = json.loads(post(f"{base}/chat/completions", {"model": "x", "messages": msgs}))
        assert r["choices"][0]["message"]["content"] == stub.STUB_REPLY
        sse = post(f"{base}/chat/completions", {"model": "x", "messages": msgs, "stream": True})
        assert sse.rstrip().endswith("data: [DONE]") and "Final Answer" in sse
        sch = {"type": "object", "required": ["a", "b", "c"],
               "properties": {"a": {"type": "array"}, "b": {"$ref": "#/$defs/B"}, "c": {"type": "boolean", "default": True}},
               "$defs": {"B": {"type": "object", "required": ["n"], "properties": {"n": {"type": "integer"}}}}}
        r = json.loads(post(f"{base}/chat/completions", {"messages": msgs, "response_format": {"type": "json_schema", "json_schema": {"schema": sch}}}))
        assert json.loads(r["choices"][0]["message"]["content"]) == {"a": [], "b": {"n": 0}, "c": True}
        e = json.loads(post(f"{base}/embeddings", {"input": ["Vane muerto", "Vane muerto", "otra cosa"]}))["data"]
        assert e[0]["embedding"] == e[1]["embedding"] != e[2]["embedding"] and len(e[0]["embedding"]) == stub.DIM
    finally:
        srv.shutdown()
    filas = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
    assert len(filas) == 4 and filas[0]["agent"] == "narrador" and filas[0]["body"]["messages"] == msgs
