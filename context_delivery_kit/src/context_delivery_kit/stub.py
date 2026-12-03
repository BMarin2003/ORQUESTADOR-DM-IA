"""OpenAI-compatible stub: calls no model. Answers with fixed text and records every request as JSONL.

Endpoints: POST /v1/chat/completions (streaming or not), POST /v1/embeddings, GET /v1/models.
- Chat: returns STUB_REPLY. If the request asks for `response_format` with a `json_schema`, returns the minimal valid
  instance of the schema, using its `default` values when declared (for frameworks that parse JSON).
- Embeddings: deterministic hashed bag-of-words vectors (no model), normalised.
Every request goes to the JSONL with timestamp, path, X-Agent/X-Role headers if present, and the full body.

Usage: python -m context_delivery_kit.stub --port 8765 --log capturas.jsonl
"""
import argparse
import hashlib
import json
import math
import re
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STUB_REPLY = "Thought: I have what I need.\nFinal Answer: OK."
DIM = 256


def instancia_minima(schema, defs=None):
    """Simplest instance that validates a JSON Schema (required, types, enum, $ref, anyOf, default)."""
    defs = defs if defs is not None else schema.get("$defs", schema.get("definitions", {}))
    if "$ref" in schema:
        return instancia_minima(defs[schema["$ref"].split("/")[-1]], defs)
    if "default" in schema:  # the schema's own default, not an invented value
        return schema["default"]
    if "enum" in schema:
        return schema["enum"][0]
    if "const" in schema:
        return schema["const"]
    for k in ("anyOf", "oneOf", "allOf"):
        if k in schema:
            return instancia_minima(schema[k][0], defs)
    t = schema.get("type", "object")
    t = t[0] if isinstance(t, list) else t
    if t == "object":
        props = schema.get("properties", {})
        return {p: instancia_minima(props[p], defs) for p in schema.get("required", props)}
    return {"array": [], "string": "", "integer": 0, "number": 0.0, "boolean": False, "null": None}[t]


def embedding(texto):
    v = [0.0] * DIM
    for w in re.findall(r"\w+", texto.lower()):
        h = int(hashlib.sha256(w.encode()).hexdigest(), 16)
        v[h % DIM] += 1.0 if (h >> 8) & 1 else -1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def respuesta_chat(body):
    rf = body.get("response_format") or {}
    if rf.get("type") == "json_schema":
        return json.dumps(instancia_minima(rf["json_schema"].get("schema", {})))
    if rf.get("type") == "json_object":
        return "{}"
    return STUB_REPLY


class Stub(BaseHTTPRequestHandler):
    log_path = "capturas.jsonl"
    lock = threading.Lock()

    def log_message(self, *a):  # quiet console
        pass

    def _json(self, obj, code=200):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.rstrip("/").endswith("/models"):
            return self._json({"object": "list", "data": [{"id": "stub", "object": "model", "owned_by": "stub"}]})
        self._json({"error": "not found"}, 404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        with self.lock, open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": datetime.now(timezone.utc).isoformat(), "path": self.path,
                "agent": self.headers.get("X-Agent"), "role": self.headers.get("X-Role"), "body": body,
            }, ensure_ascii=False) + "\n")
        if self.path.rstrip("/").endswith("/embeddings"):
            if self.server.fallar_embeddings:  # "retrieval failure" case
                return self._json({"error": {"message": "stub: embeddings down", "type": "server_error"}}, 500)
            inp = body.get("input", [])
            inp = [inp] if isinstance(inp, str) else inp
            return self._json({"object": "list", "model": body.get("model", "stub"),
                               "data": [{"object": "embedding", "index": i, "embedding": embedding(str(t))}
                                        for i, t in enumerate(inp)],
                               "usage": {"prompt_tokens": 0, "total_tokens": 0}})
        if not self.path.rstrip("/").endswith("/chat/completions"):
            return self._json({"error": "not found"}, 404)
        texto, modelo, creado = respuesta_chat(body), body.get("model", "stub"), int(time.time())
        if body.get("stream"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for delta, fin in (({"role": "assistant", "content": texto}, None), ({}, "stop")):
                chunk = {"id": "stub", "object": "chat.completion.chunk", "created": creado, "model": modelo,
                         "choices": [{"index": 0, "delta": delta, "finish_reason": fin}]}
                self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode())
            self.wfile.write(b"data: [DONE]\n\n")
            return
        self._json({"id": "stub", "object": "chat.completion", "created": creado, "model": modelo,
                    "choices": [{"index": 0, "message": {"role": "assistant", "content": texto},
                                 "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}})


def arrancar(port=0, log_path="capturas.jsonl"):
    """Starts the stub in a thread; returns (server, base_url). port=0 picks a free port."""
    handler = type("StubH", (Stub,), {"log_path": str(log_path)})
    srv = ThreadingHTTPServer(("127.0.0.1", port), handler)
    srv.fallar_embeddings = False  # set True to make /embeddings answer HTTP 500
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/v1"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--log", default="capturas.jsonl")
    a = ap.parse_args()
    handler = type("StubH", (Stub,), {"log_path": a.log})
    print(f"stub en http://127.0.0.1:{a.port}/v1 -> {a.log}")
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), handler)
    srv.fallar_embeddings = False
    srv.serve_forever()
