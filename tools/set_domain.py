#!/usr/bin/env python3
"""Swap the site's domain everywhere. Usage: python3 tools/set_domain.py OLD_HOST NEW_HOST   (e.g. old.example.com new.example.com)"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
old, new = sys.argv[1], sys.argv[2]; n = 0
for p in R.rglob('*'):
    if p.is_file() and '.git/' not in str(p) and p.suffix in {'.html', '.js', '.json', '.txt', '.md', '.py', '.sh', '.ps1', '.xml', '.webmanifest'} and p.name != 'set_domain.py':
        s = p.read_text(encoding='utf-8')
        if old in s: p.write_text(s.replace(old, new), encoding='utf-8'); n += s.count(old); print(f'  {p.relative_to(R)}: {s.count(old)}')
print(f'replaced {n} occurrences of {old} -> {new}')
