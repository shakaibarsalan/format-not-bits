"""Build a self-contained private Kaggle kernel that embeds the harness.

Usage: python kaggle/build_kernel.py <kernel-slug> <template.py>
Writes kaggle/build/<slug>/{run.py, kernel-metadata.json}. The template must contain the
placeholder __HARNESS_B64__ (a base64 tar.gz of harness/, configs/, pyproject.toml).
Push with:
  export KAGGLE_API_TOKEN=...   # your own Kaggle API token; never commit it
  uv run --with kaggle --with six kaggle kernels push -p kaggle/build/<slug>
"""
import base64
import io
import json
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
slug, template = sys.argv[1], Path(sys.argv[2])

buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as tf:
    for p in sorted((ROOT / "harness").glob("*.py")) + sorted((ROOT / "configs").glob("*")) + [ROOT / "pyproject.toml"]:
        tf.add(p, arcname=str(p.relative_to(ROOT)).replace("\\", "/"))
b64 = base64.b64encode(buf.getvalue()).decode()

out = ROOT / "kaggle" / "build" / slug
out.mkdir(parents=True, exist_ok=True)
(out / "run.py").write_text(template.read_text(encoding="utf-8").replace("__HARNESS_B64__", b64), encoding="utf-8")
meta = {
    "id": f"YOUR_KAGGLE_USER/{slug}", "title": slug, "code_file": "run.py", "language": "python",
    "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_tpu": False,
    "enable_internet": True, "dataset_sources": [], "kernel_sources": [], "competition_sources": [],
    "model_sources": [], "machine_shape": "NvidiaTeslaT4",
}
(out / "kernel-metadata.json").write_text(json.dumps(meta, indent=2))
print(f"built {out} (harness {len(b64)//1024} KB b64)")
