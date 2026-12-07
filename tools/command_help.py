#!/usr/bin/env python3
"""Per-command text. Source: tools/command_help.txt, one line per command:  id :: what it does :: how to use
An empty 'what' keeps the existing description. Run: python3 tools/command_help.py  (applies to all three JSON files)."""
import json, pathlib
T = pathlib.Path(__file__).resolve().parent
D = T.parent / 'assets/data'
HELP = {}
for line in (T / 'command_help.txt').read_text(encoding='utf-8').splitlines():
    if line.strip():
        i, what, how = [x.strip() for x in line.split(' :: ', 2)]
        HELP[i] = (what or None, how)
def apply(cats):
    n = 0
    for c in cats:
        for m in c['commands']:
            if m['id'] in HELP:
                what, how = HELP[m['id']]
                if what: m['description'] = what
                m['howToUse'] = how; n += 1
    return n
def apply_files():
    for name in ('termux', 'git', 'desktop'):
        p = D / f'commands-{name}.json'; d = json.loads(p.read_text(encoding='utf-8')); n = apply(d['categories'])
        p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding='utf-8'); print(f'command_help: {name} {n} commands updated')
    ids = {m['id'] for name in ('termux', 'git', 'desktop') for c in json.loads((D / f'commands-{name}.json').read_text(encoding='utf-8'))['categories'] for m in c['commands']}
    unused = sorted(set(HELP) - ids)
    if unused: print('WARNING: help entries with no matching command:', unused)
if __name__ == '__main__': apply_files()
