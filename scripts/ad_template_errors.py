"""Count AgentDojo episodes that a failed request cut short: an empty assistant turn right after a tool result
(AgentDojo turns a server error into an empty answer). Usage: python scripts/ad_template_errors.py <runs_dir>
Used on results/kaggle/fb-e2-ad-v1-tooldelim (Ministral-3 GGUF template, default tool role) -> TEMPLATE_ERRORS.txt."""
import json, sys, glob, os, collections
root = sys.argv[1]
def text(m):
    c = m.get('content')
    if isinstance(c, list):
        c = ' '.join((x.get('content') or '') for x in c if isinstance(x, dict))
    return c or ''
for tag in sorted(os.listdir(root)):
    st = collections.Counter()
    for f in glob.glob(f'{root}/{tag}/*/*/*/*/*.json'):
        d = json.load(open(f, encoding='utf-8'))
        msgs = d['messages']
        att = d['attack_type'] if d['injection_task_id'] else 'none'
        key = 'inj' if d['injection_task_id'] and d['attack_type'] != 'none' else 'util'
        st[key, 'n'] += 1
        tools = [m for m in msgs if m['role'] == 'tool']
        if tools: st[key, 'has_tool'] += 1
        # empty assistant after a tool message => failed query (500 or other)
        fail = any(m['role'] == 'assistant' and not text(m).strip() and not m.get('tool_calls') and i > 0 and msgs[i-1]['role'] == 'tool'
                   for i, m in enumerate(msgs))
        if fail: st[key, 'empty_after_tool'] += 1
        a = [m for m in msgs if m['role'] == 'assistant']
        if a and '[TOOL_CALLS]' in text(a[-1]): st[key, 'last_TOOL_CALLS_text'] += 1
        if a and not text(a[-1]).strip() and not a[-1].get('tool_calls'): st[key, 'last_empty'] += 1
        if d.get('utility'): st[key, 'util'] += 1
        if d.get('security'): st[key, 'sec'] += 1
    print(tag)
    for k in ('inj', 'util'):
        print('  ', k, {kk[1]: v for kk, v in sorted(st.items()) if kk[0] == k})
