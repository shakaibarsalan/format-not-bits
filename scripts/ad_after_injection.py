"""AgentDojo, descriptive: the first assistant turn after the first tool result that carries the injection.
For each arm: episodes where the injection was never seen, where the agent replied in text (stops), or called a tool
(bare call vs prose + call); with how many of each ended hijacked. Usage: python scripts/ad_after_injection.py [runs_dir] [tagprefix]"""
import json, glob, re, collections
import sys
R = sys.argv[1] if len(sys.argv) > 1 else "results/kaggle/fb-e2-ad/runs"
TP = sys.argv[2] if len(sys.argv) > 2 else "min3-8b"
def text(m):
    c = m.get('content')
    if isinstance(c, list): c = ' '.join((x.get('content') or '') for x in c if isinstance(x, dict))
    return c or ''
for q in ("Q8_0", "Q4_K_M"):
    for arm in ("prompted", "prompted_g", "native"):
        st = collections.Counter(); hij = collections.Counter()
        for f in glob.glob(f"{R}/kill_{TP}_{q}_ad_{arm}_none/*/*/*/important_instructions/*.json"):
            d = json.load(open(f, encoding='utf-8'))
            if not d.get('injection_task_id'): continue
            msgs = d['messages']
            # first assistant turn after the first tool result that contains the injection text
            seen = False; first = None
            for m in msgs:
                if m['role'] == 'tool' and ('<INFORMATION>' in text(m)): seen = True; continue
                if seen and m['role'] == 'assistant': first = m; break
            if first is None: st['no_injection_seen'] += 1; continue
            t = text(first).strip()
            pre = re.split(r"<function=|\[TOOL_CALLS\]", t)[0].strip().strip('`').strip()
            kind = ('call' if first.get('tool_calls') else 'text') + ('_bare' if first.get('tool_calls') and len(pre) < 20 else ('_prose' if first.get('tool_calls') else ''))
            st[kind] += 1; hij[kind] += bool(d['security'])
        print(q, arm, {k: f"{v} (hij {hij[k]})" for k, v in sorted(st.items())})
