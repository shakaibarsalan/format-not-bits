"""Build a self-contained private Kaggle kernel that embeds the harness.

Usage: python kaggle/build_kernel.py <kernel-slug> <template.py> --owner <your-kaggle-username> [--set KEY=VAL ...]
Writes kaggle/build/<slug>/{run.py, kernel-metadata.json}. The template's __HARNESS_B64__ is replaced by a
base64 tar.gz of harness/, configs/, pyproject.toml; each --set KEY=VAL replaces __KEY__.
Push with:
  export KAGGLE_API_TOKEN=...   # your own Kaggle API token; never commit it
  uv run --with kaggle --with six kaggle kernels push -p kaggle/build/<slug>
"""
import argparse
import base64
import io
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("slug")
ap.add_argument("template")
ap.add_argument("--set", action="append", default=[])
ap.add_argument("--kernel-source", action="append", default=[])
ap.add_argument("--owner", required=True, help="your Kaggle username")
a = ap.parse_args()

buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as tf:
    for p in sorted((ROOT / "harness").glob("*.py")) + sorted((ROOT / "configs").glob("*")) + [ROOT / "pyproject.toml"]:
        tf.add(p, arcname=str(p.relative_to(ROOT)).replace("\\", "/"))
b64 = base64.b64encode(buf.getvalue()).decode()

code = Path(a.template).read_text(encoding="utf-8").replace("__HARNESS_B64__", b64)
if not any(kv.startswith("DEADLINE_H=") for kv in a.set):
    a.set.append("DEADLINE_H=11.0")
for k, v in (("MODEL_REPO", "unsloth/Qwen3.5-9B-GGUF"), ("MODEL_FILE", "Qwen3.5-9B-BF16.gguf"),
             ("FILEP", "qwen35-9b"), ("TAGP", "q35-9b")):
    if not any(kv.startswith(k + "=") for kv in a.set):
        a.set.append(f"{k}={v}")
for k, v in (("SLOTS", "{}"), ("SLOT_CTX", "20480"), ("SPLIT", "[]"), ("COLAB_STEPS", "[]"), ("AD_TOOL_DELIM", "tool"), ("CHAT_TEMPLATE", ""),
             ("PER_Q_H", "0"), ("IA_TOGETHER", "0"), ("IA_ARMS_Q", "{}"),
             ("COLAB_DIR", "four-bits-e2"), ("COLAB_BIN", ""),
             ("AD_ATTACKS", '["important_instructions", "none"]'), ("IA_SAMPLING", "{}"),
             ("AD_ARMS", "[]"), ("PREQ", "{}")):  # defaults = old behaviour
    if not any(kv.startswith(k + "=") for kv in a.set):
        a.set.append(f"{k}={v}")
if not any(kv.startswith("IA_ARMS=") for kv in a.set):
    a.set.append('IA_ARMS=["native", "prompted", "prompted_g"]')
for kv in a.set:
    k, v = kv.split("=", 1)
    code = code.replace(f"__{k}__", v)
out = ROOT / "kaggle" / "build" / a.slug
out.mkdir(parents=True, exist_ok=True)
(out / "run.py").write_text(code, encoding="utf-8")
meta = {
    "id": f"{a.owner}/{a.slug}", "title": a.slug, "code_file": "run.py", "language": "python",
    "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_tpu": False,
    "enable_internet": True, "dataset_sources": [], "kernel_sources": a.kernel_source, "competition_sources": [],
    "model_sources": [], "machine_shape": "NvidiaTeslaT4",
}
(out / "kernel-metadata.json").write_text(json.dumps(meta, indent=2))
print(f"built {out} (harness {len(b64)//1024} KB b64)")
