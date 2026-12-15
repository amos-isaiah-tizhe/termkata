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
# Second authoring file: id :: what you'll see (\\n = new line; may be empty) :: error => fix ;; error => fix
EXTRA = {}
_xf = T / 'command_extra.txt'
for line in (_xf.read_text(encoding='utf-8').splitlines() if _xf.exists() else []):
    if not line.strip() or line.startswith('#'): continue
    i, see, errs = [x.strip() for x in line.split(' :: ', 2)]
    errors = []
    for part in errs.split(' ;; '):
        if ' => ' in part: e, f = part.split(' => ', 1); errors.append({'error': e.strip(), 'fix': f.strip()})
    EXTRA[i] = (see.replace('\\n', '\n') or None, errors)
def apply(cats):
    n = 0
    for c in cats:
        for m in c['commands']:
            if m['id'] in HELP:
                what, how = HELP[m['id']]
                if what: m['description'] = what
                m['howToUse'] = how; n += 1
            if m['id'] in EXTRA:
                see, errors = EXTRA[m['id']]
                if see: m['whatYoullSee'] = see
                if errors: m['commonErrors'] = errors
    return n
def apply_files():
    for name in ('termux', 'git', 'desktop'):
        p = D / f'commands-{name}.json'; d = json.loads(p.read_text(encoding='utf-8')); n = apply(d['categories'])
        p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding='utf-8'); print(f'command_help: {name} {n} commands updated')
    ids = {m['id'] for name in ('termux', 'git', 'desktop') for c in json.loads((D / f'commands-{name}.json').read_text(encoding='utf-8'))['categories'] for m in c['commands']}
    unused = sorted(set(HELP) - ids)
    if unused: print('WARNING: help entries with no matching command:', unused)
def todo():
    ver = {}
    vp = D / 'verification.json'
    if vp.exists(): ver = json.loads(vp.read_text(encoding='utf-8')).get('commands', {})
    need_see, need_err = [], []
    for name in ('termux', 'git', 'desktop'):
        for c in json.loads((D / f'commands-{name}.json').read_text(encoding='utf-8'))['categories']:
            for m in c['commands']:
                ran_any = any(r.get('tier') == 'ran' for r in ver.get(m['id'], {}).values())   # real output or the automatic "prints nothing" line covers it
                if not m.get('whatYoullSee') and not ran_any: need_see.append(m['id'])
                if not m.get('commonErrors'): need_err.append(m['id'])
    return need_see, need_err
if __name__ == '__main__':
    import sys
    if '--todo' in sys.argv:
        a, b = todo(); print(f'need written "what you will see": {len(a)} | need common errors: {len(b)}')
        if '--list' in sys.argv:
            cm = {m['id']: m for n in ('termux', 'git', 'desktop') for c in json.loads((D / f'commands-{n}.json').read_text(encoding='utf-8'))['categories'] for m in c['commands']}
            lo, hi = int(sys.argv[sys.argv.index('--list') + 1]), int(sys.argv[sys.argv.index('--list') + 2])
            for i in b[lo:hi]:
                m = cm[i]; code = ((m.get('platforms') or {}).get('linux') or m['code']).split('\n')[0]
                print(f'{i}|{m["title"][:34]}|{code[:60]}|{"SEE" if i in a else ""}')
    else: apply_files()
