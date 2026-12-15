#!/usr/bin/env python3
"""Fail (exit 1) if command data drifts. Run: python3 tools/check_counts.py [--fix]"""
import json, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
fix = '--fix' in sys.argv
PLAT = {'termux', 'linux', 'macos', 'windows'}
REQ = ('id', 'title', 'code', 'description')
LEVELS = {'beginner', 'intermediate', 'pro'}
errors = []
_vp = root / 'assets/data/verification.json'
VERC = json.loads(_vp.read_text(encoding='utf-8')).get('commands', {}) if _vp.exists() else {}
for _cid, _rec in VERC.items():
    for _plat, _r in _rec.items():
        if _r.get('tier') == 'failed': errors.append(f'verification.json: {_cid} FAILED on {_plat} (a command that does not work cannot ship)')
for f in sorted((root / 'assets/data').glob('commands-*.json')):
    d = json.loads(f.read_text()); seen = set(); n = 0
    for c in d['categories']:
        for m in c['commands']:
            n += 1
            for k in REQ:
                if not m.get(k): errors.append(f'{f.name}: {m.get("id", "?")} missing {k}')
            if m.get('id') in seen: errors.append(f'{f.name}: duplicate id {m["id"]}')
            seen.add(m.get('id'))
            if not (m.get('howToUse') or '').strip() or m['howToUse'].startswith('Choose your platform'): errors.append(f'{f.name}: {m.get("id")} has no real howToUse (add a line to tools/command_help.txt)')
            if (m.get('description') or '').strip() == (m.get('whenToUse') or '').strip(): errors.append(f'{f.name}: {m.get("id")} description repeats whenToUse')
            _ce = m.get('commonErrors')
            if not isinstance(_ce, list) or not _ce or any(not isinstance(e, dict) or not str(e.get('error', '')).strip() or not str(e.get('fix', '')).strip() for e in _ce): errors.append(f'{f.name}: {m.get("id")} needs commonErrors (add a line to tools/command_extra.txt)')
            if not (m.get('whatYoullSee') or '').strip() and not any(r.get('tier') == 'ran' for r in VERC.get(m.get('id'), {}).values()): errors.append(f'{f.name}: {m.get("id")} needs whatYoullSee text (it was not run, so there is no captured output)')
            if m.get('level') not in LEVELS: errors.append(f'{f.name}: {m.get("id")} missing level (run tools/assign_levels.py)')
            bad = set(m.get('platforms', {})) - PLAT
            if bad: errors.append(f'{f.name}: {m["id"]} unknown platform {bad}')
    meta = d['metadata'].get('commandCount')
    if meta != n:
        if fix: d['metadata']['commandCount'] = n; f.write_text(json.dumps(d, indent=2, ensure_ascii=False)); print(f'fixed {f.name}: {meta} -> {n}')
        else: errors.append(f'{f.name}: metadata says {meta}, actual {n}')
    print(f'{f.name}: {n} commands')
sw = (root / 'sw.js').read_text()
for u in re.findall(r"'(/[^']*)'", sw.split('PRECACHE_URLS')[1].split(']')[0]):
    p = root / u.lstrip('/')
    if u != '/' and not p.exists(): errors.append(f'sw.js precaches missing file {u}')
print('\n'.join(errors) or 'OK'); sys.exit(1 if errors else 0)
