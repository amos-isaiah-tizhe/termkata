#!/usr/bin/env python3
"""One-time cleanup (idempotent): Termux-only setup commands leaked into commands-git.json.
Duplicates of Termux commands are dropped; the rest move to the Termux 'Setup & First Steps' category."""
import json, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / 'assets/data'
MOVE = {'install-termux', 'install-acode-editor', 'install-git-in-termux', 'install-essential-tools',
        'install-node-js-optional', 'install-python-optional', 'create-a-projects-folder', 'set-termux-as-acode-terminal'}
git = json.loads((D / 'commands-git.json').read_text()); tx = json.loads((D / 'commands-termux.json').read_text())
tx_cmds = [m for c in tx['categories'] for m in c['commands']]
tx_codes = {m['code'].strip() for m in tx_cmds}; tx_ids = {m['id'] for m in tx_cmds}
setup = next(c for c in tx['categories'] if c['id'] == 'cat-setup')
keep, moved, dropped = [], [], []
for m in git['categories'][0]['commands']:
    if m['code'].strip() in tx_codes or m['id'] in tx_ids and m['id'] not in MOVE:
        dropped.append(m['id'])
    elif m['id'] in MOVE:
        moved.append(m['id']); setup['commands'].append(m)
    else: keep.append(m)
git['categories'][0]['commands'] = keep
(D / 'commands-git.json').write_text(json.dumps(git, indent=2, ensure_ascii=False))
(D / 'commands-termux.json').write_text(json.dumps(tx, indent=2, ensure_ascii=False))
print('dropped (already in Termux data):', len(dropped), dropped); print('moved:', len(moved), moved)
