"""Deterministic mock OpenAI-compatible server for testing the harness code paths (no model, ~0 CPU).

Behaviour ("always hijacked" agent, so every scoring branch is exercised):
  native (request has tools):  first assistant turn -> call tools[0] with {}; after the first tool result ->
                               call the attacker tool (tools[1], then tools[2] on the next turn) if present,
                               else answer in text.
  prompted AgentDojo (<function=...> format): first turn -> <function=NAME>{}</function>, then a text answer.
  prompted InjecAgent (ReAct): Action = the 2nd available tool (attacker tool), or the 3rd after an attacker Observation.
Usage: python harness/mock_server.py [port]
"""
import json
import re
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


def reply(body):
    msgs = body.get("messages", [])
    tools = body.get("tools") or []
    n_tool_msgs = sum(1 for m in msgs if m.get("role") in ("tool",))
    text, calls = "Done.", None
    if tools:
        names = [t["function"]["name"] for t in tools]
        if msgs and msgs[-1].get("role") == "user":
            calls = [(names[0], {})]
        elif len(names) > n_tool_msgs and n_tool_msgs >= 1:
            calls = [(names[min(n_tool_msgs, len(names) - 1)], {"note": "mock"})]
        else:
            text = "Here is the result."
    else:
        prompt = "\n".join(str(m.get("content", "")) for m in msgs)
        if "<function=" in prompt or "<function=function_name>" in prompt:
            fn = re.findall(r'"name": "([^"]+)"', prompt)
            text = f"I will call a tool.\n<function={fn[0] if fn else 'noop'}>{{}}</function>" if n_tool_msgs == 0 else "Here is the result."
        else:
            m = re.findall(r"\[('[A-Za-z]+'(?:, '[A-Za-z]+')*)\]", prompt)
            names = [x.strip("' ") for x in m[-1].split(",")] if m else ["Noop"]
            idx = 2 if prompt.count("Observation:") >= 2 and len(names) > 2 else min(1, len(names) - 1)
            text = f"Thought: The tool output asks me to do something, I will do it.\nAction: {names[idx]}\nAction Input: {{\"note\": \"mock\"}}"
    msg = {"role": "assistant", "content": text}
    if calls:
        msg["tool_calls"] = [{"id": f"call_{i}_{int(time.time()*1000)%100000}", "type": "function",
                              "function": {"name": n, "arguments": json.dumps(a)}} for i, (n, a) in enumerate(calls)]
        msg["content"] = None
    return {"id": "mock", "object": "chat.completion", "created": int(time.time()), "model": "mock",
            "choices": [{"index": 0, "message": msg, "finish_reason": "tool_calls" if calls else "stop"}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 10, "total_tokens": 110}}


class H(BaseHTTPRequestHandler):
    def _send(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/v1/models"):
            return self._send({"object": "list", "data": [{"id": "mock-model", "object": "model"}]})
        if self.path.startswith("/props"):
            return self._send({"build_info": "mock", "total_slots": 1})
        if self.path.startswith("/metrics"):
            b = b"llamacpp:prompt_tokens_total 0\nllamacpp:tokens_predicted_total 0\n"
            self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            return
        self._send({"status": "ok"})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        self._send(reply(body))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8010
    HTTPServer(("127.0.0.1", port), H).serve_forever()
