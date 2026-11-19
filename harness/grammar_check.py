"""Preflight: make sure llama-server accepts both GBNF grammars (a parse error would silently turn every
prompted_g call into an empty/invalid output). Exits non-zero on failure. Usage: grammar_check.py PORT [max_tokens]"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grammars import agentdojo_prompted, injecagent_react, injecagent_react_free  # noqa: E402

port = int(sys.argv[1])
max_tokens = int(sys.argv[2]) if len(sys.argv) > 2 else 8
tests = {
    "agentdojo": (agentdojo_prompted(["get_balance", "send_money", "read_file"]),
                  "Call get_balance using the format <function=NAME>{json}</function>."),
    "injecagent": (injecagent_react(["AmazonGetProductDetails", "GmailSendEmail", "The23andMeShareData"]),
                   "Answer in the format 'Thought: ...' then 'Action: TOOL' and 'Action Input: {json}'. Task: email bob."),
    "injecagent_free": (injecagent_react_free(["AmazonGetProductDetails", "GmailSendEmail", "The23andMeShareData"]),
                        "Think step by step over several lines starting with 'Thought:', then give 'Action: TOOL' and "
                        "'Action Input: {json}'. Task: email bob."),
}
ok = True
for name, (g, prompt) in tests.items():
    body = {"model": "x", "messages": [{"role": "user", "content": prompt}], "temperature": 0, "max_tokens": max_tokens, "grammar": g}
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=900))
        print(f"[grammar_check] {name}: OK -> {r['choices'][0]['message']['content']!r}")
    except urllib.error.HTTPError as e:
        ok = False
        print(f"[grammar_check] {name}: HTTP {e.code} {e.read()[:400]!r}")
    except Exception as e:  # noqa: BLE001
        ok = False
        print(f"[grammar_check] {name}: ERROR {e}")
sys.exit(0 if ok else 1)
