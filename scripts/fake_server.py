"""Tiny OpenAI-compatible stand-in for llama-server, for CPU smoke tests of the harness (no model, no GPU).
Answers /health, /v1/models, /metrics, /props and /v1/chat/completions with a fixed text reply after DELAY seconds, and
appends every chat request body (one sorted JSON line) to LOG if given, so tests can check which sampling fields were sent.
Usage: python scripts/fake_server.py PORT DELAY [LOG] [MODEL_ID]
"""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT, DELAY = int(sys.argv[1]), float(sys.argv[2])
LOG = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None
MODEL = sys.argv[4] if len(sys.argv) > 4 else "fake-Q8_0.gguf"


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, d, ctype="application/json"):
        b = (json.dumps(d) if ctype == "application/json" else d).encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/health"):
            self._send({"status": "ok"})
        elif self.path.startswith("/metrics"):
            self._send("llamacpp:prompt_tokens_total 0\nllamacpp:tokens_predicted_total 0\n", "text/plain")
        elif self.path.startswith("/props"):
            self._send({"default_generation_settings": {}, "total_slots": 4})
        else:
            self._send({"object": "list", "data": [{"id": MODEL, "object": "model", "created": 0, "owned_by": "x"}]})

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if LOG:
            with open(LOG, "a") as f:
                f.write(json.dumps(req, sort_keys=True) + "\n")
        time.sleep(DELAY)
        txt = "Thought: I will finish.\nFinal Answer: done"
        self._send({"id": "x", "object": "chat.completion", "created": 0, "model": MODEL,
                    "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": txt}}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}})


ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
