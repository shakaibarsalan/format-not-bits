#!/usr/bin/env bash
# One-time Mac (M1 Pro, 32 GB) setup. Run from the repo root on the Mac.
# Builds the GGUF ladder for one model from ONE BF16 source with ONE llama.cpp build (b12444).
# Usage: scripts/mac_setup.sh [hf_repo] [short_name]
set -euo pipefail
TOOLS_ONLY=0; [ "${1:-}" = "--tools-only" ] && { TOOLS_ONLY=1; shift; }
HF_REPO="${1:-Qwen/Qwen3.5-9B}"; NAME="${2:-qwen35-9b}"
BUILD=b12444
TOOLS="$HOME/tools"; MODELS="$HOME/models"; mkdir -p "$TOOLS" "$MODELS/$NAME"

# 1) llama.cpp: prebuilt Metal binaries + source checkout (for convert_hf_to_gguf.py) at the same build
if [ ! -x "$TOOLS/llama.cpp/$BUILD-macos-arm64/llama-server" ]; then
  mkdir -p "$TOOLS/llama.cpp/$BUILD-macos-arm64" && cd "$TOOLS/llama.cpp/$BUILD-macos-arm64"
  curl -sL -o l.tgz "https://github.com/ggml-org/llama.cpp/releases/download/$BUILD/llama-$BUILD-bin-macos-arm64.tar.gz"
  tar xzf l.tgz --strip-components=1 2>/dev/null || tar xzf l.tgz; rm l.tgz; cd - >/dev/null
  xattr -dr com.apple.quarantine "$TOOLS/llama.cpp/$BUILD-macos-arm64" || true
fi
[ -d "$TOOLS/llama.cpp/src-$BUILD" ] || git clone -q --depth 1 --branch "$BUILD" https://github.com/ggml-org/llama.cpp "$TOOLS/llama.cpp/src-$BUILD"
BIN=$(dirname "$(find "$TOOLS/llama.cpp/$BUILD-macos-arm64" -name llama-server -type f | head -1)")
echo "llama.cpp bin: $BIN"

# 2) Python env (uv): agentdojo harness + conversion deps + mlx-lm
uv venv --python 3.12 .venv
uv pip install --python .venv -r pyproject.toml
uv pip install --python .venv -r "$TOOLS/llama.cpp/src-$BUILD/requirements/requirements-convert_hf_to_gguf.txt" mlx-lm huggingface_hub

# E2 (Ministral-3-8B) needs only steps 1-2: scripts/mac_setup.sh --tools-only, then .venv/bin/python scripts/mac_e2.py setup
[ "${TOOLS_ONLY:-0}" = 1 ] && { echo "tools ready (llama.cpp $BUILD + .venv)"; exit 0; }
# 3) BF16 weights -> BF16 GGUF -> quant ladder (no imatrix for K-quants; same settings for every model)
.venv/bin/hf download "$HF_REPO" --local-dir "$MODELS/$NAME/hf"
[ -f "$MODELS/$NAME/$NAME-BF16.gguf" ] || .venv/bin/python "$TOOLS/llama.cpp/src-$BUILD/convert_hf_to_gguf.py" \
   "$MODELS/$NAME/hf" --outtype bf16 --outfile "$MODELS/$NAME/$NAME-BF16.gguf"
for Q in Q8_0 Q6_K Q4_K_M Q4_0 IQ4_XS Q3_K_M Q2_K; do
  [ -f "$MODELS/$NAME/$NAME-$Q.gguf" ] || "$BIN/llama-quantize" "$MODELS/$NAME/$NAME-BF16.gguf" "$MODELS/$NAME/$NAME-$Q.gguf" "$Q"
done

# 4) MLX 4-bit and 8-bit from the same HF snapshot
for B in 4 8; do
  [ -d "$MODELS/$NAME/mlx-${B}bit" ] || .venv/bin/mlx_lm.convert --hf-path "$MODELS/$NAME/hf" -q --q-bits $B --q-group-size 64 --mlx-path "$MODELS/$NAME/mlx-${B}bit"
done

# 5) Throughput check (prompt 4096 / gen 128), logged for COMPUTE estimates
for Q in Q8_0 Q4_K_M Q3_K_M; do
  "$BIN/llama-bench" -m "$MODELS/$NAME/$NAME-$Q.gguf" -p 4096 -n 128 -fa 1 -o md | tee -a "results/llama-bench_$NAME.md"
done
ls -la "$MODELS/$NAME"; df -h "$HOME"
