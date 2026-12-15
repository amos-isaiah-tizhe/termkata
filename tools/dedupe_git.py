#!/usr/bin/env python3
"""Remove exact-duplicate commands from commands-git.json (keeps the first of each pair). Idempotent."""
import json, pathlib
p = pathlib.Path(__file__).resolve().parent.parent / 'assets/data/commands-git.json'
DROP = {'set-nano-as-default-editor','display-your-public-key','initialize-new-repo','show-unstaged-changes','show-staged-changes','oops-undo-last-commit','show-current-branch','clone-a-repository-2','clone-a-repository'}
d = json.loads(p.read_text()); n = 0
for c in d['categories']:
    k = len(c['commands']); c['commands'] = [m for m in c['commands'] if m['id'] not in DROP]; n += k - len(c['commands'])
p.write_text(json.dumps(d, indent=2, ensure_ascii=False)); print('removed', n, 'duplicate git commands')
