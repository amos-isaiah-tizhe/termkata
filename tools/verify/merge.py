#!/usr/bin/env python3
"""Merge per-platform results into the public file assets/data/verification.json (keeps platforms that are not in the new inputs).
  python3 tools/verify/merge.py verify-linux.json [verify-macos.json verify-windows.json ...] [-o assets/data/verification.json]"""
import argparse, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser(); ap.add_argument('inputs', nargs='+'); ap.add_argument('-o', '--out', default=str(R / 'assets/data/verification.json')); a = ap.parse_args()
out = pathlib.Path(a.out); base = json.loads(out.read_text(encoding='utf-8')) if out.exists() else {'schema': 1, 'runners': {}, 'commands': {}}
ids = {m['id'] for s in ('termux', 'git', 'desktop') for c in json.loads((R / f'assets/data/commands-{s}.json').read_text(encoding='utf-8'))['categories'] for m in c['commands']}
for f in a.inputs:
    d = json.loads(pathlib.Path(f).read_text(encoding='utf-8')); plat = d['platform']; base['runners'][plat] = d['runner']
    for cid, rec in d['commands'].items():
        cur = base['commands'].setdefault(cid, {})
        for p, r in rec.items():
            if p == plat or (p not in cur or cur[p].get('tier') in ('syntax', 'unparsed')): cur[p] = r   # a run on that platform always wins; cross-platform syntax checks never overwrite a real run
base['commands'] = {k: v for k, v in sorted(base['commands'].items()) if k in ids}
tiers = {}
for rec in base['commands'].values():
    for p, r in rec.items(): tiers.setdefault(p, {}); tiers[p][r['tier']] = tiers[p].get(r['tier'], 0) + 1
dates = [r['date'] for rec in base['commands'].values() for r in rec.values()]
base['schema'] = 1; base['generatedAt'] = max(dates) if dates else ''; base['totalCommands'] = len(ids); base['summary'] = tiers
out.write_text(json.dumps(base, indent=1, ensure_ascii=False, sort_keys=False) + '\n', encoding='utf-8')
print(f'wrote {out.name}: {len(base["commands"])} commands | ' + ' | '.join(f'{p}: ' + ', '.join(f'{k} {v}' for k, v in sorted(t.items())) for p, t in tiers.items()) + f' | {out.stat().st_size // 1024} KB')
