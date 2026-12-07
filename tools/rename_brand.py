#!/usr/bin/env python3
"""Rename the product across the whole project, leaving the parent brand "OneXportal" untouched.
  python3 tools/rename_brand.py --dry-run     # preview
  python3 tools/rename_brand.py               # apply
Edit PAIRS below (order matters: most specific first) to change the name again later."""
import pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
NEW = 'TermKata'
PAIRS = [  # (old, new) plain-text replacements, applied in order
 ('OneXp Mobile Devs Command Toolkit — Termux & Git Command Reference for Android', 'TermKata — Commands for Every Terminal, from Termux to Windows'),
 ('Name: OneXp Mobile Devs Command Toolkit (also "OneXp Toolkit")', 'Name: TermKata (formerly "OneXp Mobile Devs Command Toolkit")'),
 ('Complete Git Reference for Termux & Acode — OneXp Mobile Devs Command Toolkit', 'Complete Git Reference for Termux & Acode — TermKata'),
 ('Install OneXp Mobile Devs Command Toolkit for offline access', 'Install TermKata for offline access'),
 ('OneXp Mobile Devs Command Toolkit', NEW), ('OneXp Git Command Reference', NEW + ' Git Reference'),
 ('OneXp Dev Essentials', NEW + ' Dev Essentials'), ('OneXp Toolkit', NEW), ('OneXp toolkit', NEW), ('OneXp setup', NEW + ' setup'),
 ('OneXportal Toolkit — PWA Upgrade', NEW + ' — PWA Upgrade'),
 ('onexp-static', 'termkata-static'), ('onexp-runtime', 'termkata-runtime'), ('onexp-favorites', 'termkata-favorites'), ("'onexp:", "'termkata:"),
 ("KEY = 'onexp:", "KEY = 'termkata:"),
]
EXT = {'.html', '.js', '.css', '.json', '.txt', '.md', '.py', '.sh', '.ps1', '.webmanifest', '.xml', '.yml'}
dry = '--dry-run' in sys.argv; changed = {}
for p in sorted(R.rglob('*')):
    if not p.is_file() or '.git/' in str(p) or p.suffix not in EXT or p.name in ('rename_brand.py', 'SHA256SUMS'): continue
    s = old = p.read_text(encoding='utf-8')
    for a, b in PAIRS: s = s.replace(a, b)
    if s != old:
        changed[str(p.relative_to(R))] = sum(old.count(a) for a, _ in PAIRS)
        if not dry: p.write_text(s, encoding='utf-8')
print(('would change ' if dry else 'changed ') + f'{len(changed)} files')
for f, n in changed.items(): print(f'  {f}: {n}')
left = []
for p in sorted(R.rglob('*')):
    if p.is_file() and p.suffix in EXT and '.git/' not in str(p) and p.name != 'rename_brand.py':
        for i, line in enumerate(p.read_text(encoding='utf-8').splitlines(), 1):
            if re.search(r'onexp(?!ortal)', line, re.I): left.append(f'{p.relative_to(R)}:{i}: {line.strip()[:110]}')
print(f'\nremaining "OneXp" (not OneXportal) mentions: {len(left)}'); print('\n'.join(left[:25]))
