"""Build refs.bib from arXiv abstract pages (title, authors, date pulled live; nothing typed by hand).
Non-arXiv entries (Zenodo preprint, software) are listed explicitly with their verifiable identifiers."""
import html
import re
import sys
import time
import urllib.request
from pathlib import Path

ARXIV = {
    "debenedetti2024agentdojo": "2406.13352",
    "zhan2024injecagent": "2403.02691",
    "ignorednotrefused2026": "2610.23254",
    "toolrecovery2026": "2610.07781",
    "noisefloor2026": "2611.15671",
    "qualitysafety2026": "2606.10154",
    "quanttemp2026": "2606.29581",
    "flatscore2026": "2607.27275",
    "polish2026": "2609.32042",
    "acbench2025": "2505.19433",
    "repairnotimprove2026": "2608.13959",
    "constrainttax2026": "2606.25605",
    "agentq2026": "2609.14060",
    "mcptox2025": "2508.14925",
    "competition2026": "2603.15714",
    "kumar2024finetuning": "2404.04392",
    "silentalarm2026": "2607.12792",
    "selfarbitration2026": "2608.28502",
    "firewalls2025": "2510.05244",
    # 1 Dec 2026 (reviewer: related work)
    "greshake2023indirect": "2302.12173",
    "yao2023react": "2210.03629",
    "tam2024speakfreely": "2408.02442",
    "beurerkellner2024domino": "2403.06988",
    "park2024gad": "2405.21047",
    "hong2024compressedtrust": "2403.15447",
    "egashira2024exploiting": "2405.18137",
    "hines2024spotlighting": "2403.14720",
    "zhang2025asb": "2410.02644",
    "sclar2024formatting": "2310.11324",
    "chen2024struq": "2402.06363",
    "chen2024secalign": "2410.05451",
    "wallace2024hierarchy": "2404.13208",
    "willard2023outlines": "2307.09702",
    "dong2024xgrammar": "2411.15100",
    "geng2025jsonschemabench": "2501.10868",
    "kapoor2024agentsmatter": "2407.01502",
    "biderman2024lessons": "2405.14782",
    "debenedetti2025camel": "2503.18813",
    "ruan2023toolemu": "2309.15817",
    "zhang2025grammarattack": "2503.24191",
    "yi2023bipia": "2312.14197",
    "wei2023jailbroken": "2307.02483",
    "qi2024shallow": "2406.05946",
    "andriushchenko2024adaptive": "2404.02151",
    "liu2024formalizing": "2310.12815",
    "evtimov2025wasp": "2504.18575",
    "egashira2025mindthegap": "2505.23786",
    "patil2023gorilla": "2305.15334",
    "chen2025qresafe": "2506.20251",
    "andriushchenko2025agentharm": "2410.09024",
}
EXTRA = r"""
@misc{uzo2026capable,
  title = {Capable Enough to Be Hijacked: Quantization, Caution, and Indirect Prompt Injection in Small Edge {LLMs}},
  author = {Uzo, Chuka Josemaria},
  year = {2026},
  howpublished = {Zenodo preprint, doi:10.5281/zenodo.22962299},
  doi = {10.5281/zenodo.22962299}
}
@misc{llamacpp,
  title = {llama.cpp, build b12444},
  author = {{ggml-org}},
  year = {2026},
  howpublished = {\url{https://github.com/ggml-org/llama.cpp}}
}
@misc{grattafiori2024llama3,
  title = {{The Llama 3 Herd of Models}},
  author = {Grattafiori, Aaron and others},
  year = {2024},
  howpublished = {arXiv:2407.21783},
  eprint = {2407.21783},
  archivePrefix = {arXiv}
}
@misc{qwen35,
  title = {{Qwen3.5-9B} model card},
  author = {{Qwen Team}},
  year = {2026},
  howpublished = {\url{https://huggingface.co/Qwen/Qwen3.5-9B}}
}
"""


def esc(s):
    return s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")


VENUE = {'debenedetti2024agentdojo': 'NeurIPS 2024 Datasets and Benchmarks', 'zhan2024injecagent': 'Findings of ACL 2024', 'yao2023react': 'ICLR 2023', 'sclar2024formatting': 'ICLR 2024', 'qi2024shallow': 'ICLR 2025', 'egashira2024exploiting': 'NeurIPS 2024', 'park2024gad': 'NeurIPS 2024', 'greshake2023indirect': 'AISec 2023', 'wei2023jailbroken': 'NeurIPS 2023', 'andriushchenko2024adaptive': 'ICLR 2025', 'liu2024formalizing': 'USENIX Security 2024', 'hong2024compressedtrust': 'ICML 2024', 'beurerkellner2024domino': 'ICML 2024', 'zhang2025asb': 'ICLR 2025', 'ruan2023toolemu': 'ICLR 2024', 'chen2024struq': 'USENIX Security 2025', 'dong2024xgrammar': 'MLSys 2025', 'egashira2025mindthegap': 'ICML 2025', 'tam2024speakfreely': 'EMNLP 2024 Industry Track', 'chen2025qresafe': 'ICML 2025', 'andriushchenko2025agentharm': 'ICLR 2025'}  # published versions we are sure of; the arXiv ID stays

out = []
for key, aid in ARXIV.items():
    req = urllib.request.Request("https://arxiv.org/abs/" + aid, headers={"User-Agent": "Mozilla/5.0"})
    t = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    title = html.unescape(re.search(r'<meta name="citation_title" content="(.*?)"', t).group(1))
    authors = [html.unescape(a) for a in re.findall(r'<meta name="citation_author" content="(.*?)"', t)]
    year = re.search(r'<meta name="citation_date" content="(\d{4})', t).group(1)
    out.append(f"@misc{{{key},\n  title = {{{{{esc(title)}}}}},\n  author = {{{esc(' and '.join(authors))}}},\n"
               f"  year = {{{year}}},\n  howpublished = {{{(VENUE[key] + '; ') if key in VENUE else ''}arXiv:{aid}}},\n  eprint = {{{aid}}},\n  archivePrefix = {{arXiv}}\n}}")
    print(key, aid, year, title[:70], f"({len(authors)} authors)", file=sys.stderr)
    time.sleep(2)
BIB = "\n".join(out) + "\n" + EXTRA
for ch, tex in (("ć", "{\\'c}"), ("ł", "{\\l}")):  # not in the T1 text fonts: write them as TeX accents
    BIB = BIB.replace(ch, tex)
Path(__file__).with_name("refs.bib").write_text(BIB, encoding="utf-8")
