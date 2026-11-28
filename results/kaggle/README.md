# results/kaggle: raw Kaggle outputs (one folder per kernel; `runs/` is extracted from `runs.tar.gz` and gitignored)

## E2 AgentDojo folder names (Ministral-3-8B)
The paper (App. E) describes three AgentDojo sessions. The folder names follow the harness flag, not the paper's wording:

| folder | paper's name | what it is |
|---|---|---|
| `fb-e2-ad-v1-tooldelim/` | "unmodified template" session | GGUF chat template as shipped; text-arm tool results in the **tool** role (harness `--tool-delimiter tool`, the default). "tooldelim" means that flag value, **not** AgentDojo's user-role `tool_delimiter` option. Analysis: `results/e2/ad-v1-toolrole/E2.md` |
| `fb-e2-ad-v2-userrole/` | "user-role run" (AgentDojo's `tool_delimiter` option) | text-arm tool results passed as plain **user** turns (`--tool-delimiter user`). Analysis: `results/e2/ad-v2-userrole/E2.md` |
| `fb-e2-ad/` | "patched template" session (the one in Table 6) | the GGUF template minus one check (`configs/ministral3-8b-gguf-textcall.jinja`), tool role. Analysis: `results/e2/E2.md` |

The folders are not renamed because `scripts/ad_template_errors.py` and older notes use these paths.
