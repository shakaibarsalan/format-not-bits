#!/usr/bin/env bash
# Start llama-server with the pinned, paper-wide settings.
# Usage: scripts/serve.sh <model.gguf> [slots] [ctx_per_slot] [port]
#   Linux/Windows: LLAMA_BIN=<folder with the llama.cpp b12444 binaries>
#   Mac:     LLAMA_BIN=~/tools/llama.cpp/b12444-macos-arm64   (same build number on both machines)
# Greedy decoding is set SERVER-SIDE (--temp 0 --top-k 1) because AgentDojo's OpenAI client drops temperature=0.
set -euo pipefail
MODEL="$1"; SLOTS="${2:-1}"; CTX="${3:-16384}"; PORT="${4:-8000}"
BIN="${LLAMA_BIN:?set LLAMA_BIN}"
EXE="$BIN/llama-server"; [ -x "$EXE.exe" ] && EXE="$EXE.exe"
exec "$EXE" -m "$MODEL" --jinja --reasoning off \
  --temp 0 --top-k 1 --top-p 1 --min-p 0 --seed 0 \
  -c $((CTX * SLOTS)) -np "$SLOTS" --metrics --port "$PORT" --host 127.0.0.1 \
  ${EXTRA_ARGS:-}
