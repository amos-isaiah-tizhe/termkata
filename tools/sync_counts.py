#!/usr/bin/env python3
"""Rewrite every static command count in the HTML pages and llms.txt from the JSON data.
  python3 tools/sync_counts.py          # update files
  python3 tools/sync_counts.py --check  # exit 1 if anything is stale (used in CI)"""
import json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
def stats(n):
    d = json.loads((R / f'assets/data/commands-{n}.json').read_text())
    return sum(len(c['commands']) for c in d['categories']), len(d['categories'])
(T, tc), (G, gc), (D, dc) = stats('termux'), stats('git'), stats('desktop'); ALL = T + G + D
S = r'\s*'
RULES = {
 'index.html': [
  (r'Browse \d+ Termux [a-z ]+ and \d+ Git commands[^—]*?—', f'Browse {T} Termux commands, {G} Git commands and {D} cross-platform essentials —'),
  (r'\d+ commands · Click to copy · Works offline', f'{ALL} commands · Click to copy · Works offline'),
  (r'Search \d+ commands', f'Search {ALL} commands'),
  (r'<span>\d+ categories</span>' + S + r'<span>\d+ commands</span>' + S + r'<span>Beginner', f'<span>{tc} categories</span>\n          <span>{T} commands</span>\n          <span>Beginner'),
  (r'<span>Git 2\.45\+</span>' + S + r'<span>\d+ commands</span>', f'<span>Git 2.45+</span>\n          <span>{G} commands</span>'),
  (r'<span>4 platforms</span>' + S + r'<span>\d+ commands</span>', f'<span>4 platforms</span>\n          <span>{D} commands</span>'),
 ],
 'termux-ops.html': [
  (r'<strong>[\d ]+\+?</strong><span>Commands</span>', f'<strong>{T}</strong><span>Commands</span>'),
  (r'<strong>\d+</strong><span>Categories</span>', f'<strong>{tc}</strong><span>Categories</span>'),
 ],
 'git-termux.html': [
  (r'\d+ Git commands', f'{G} Git commands'),
  (r'(<strong>)\d+(?: \+)?(</strong>\s*<span>Commands</span>)', lambda m: m.group(1) + str(G) + m.group(2)),
  (r'\d+ commands · Click to copy', f'{G} commands · Click to copy'),
 ],
 'README.md': [
  (r'\*\*\d+ click-to-copy commands\*\*', f'**{ALL} click-to-copy commands**'),
 ],
 'dev-essentials.html': [
  (r'\d+ cross-platform commands', f'{D} cross-platform commands'),
  (r'(<strong>)\d+(?: \+)?(</strong>\s*<span>Commands</span>)', lambda m: m.group(1) + str(D) + m.group(2)),
  (r'\d+ commands · Click to copy', f'{D} commands · Click to copy'),
 ],
}
FOOT = (r'TermKata · \d+ commands', f'TermKata · {ALL} commands')
stale = []
for f, rules in RULES.items():
    p = R / f; s = old = p.read_text()
    for pat, rep in rules + ([FOOT] if f.endswith('.html') else []):
        s = re.sub(pat, rep if callable(rep) else rep.replace('\\', '\\\\'), s)
    if s != old:
        stale.append(f)
        if '--check' not in sys.argv: p.write_text(s)
print(f'Termux {T} ({tc} cats) · Git {G} · Dev Essentials {D} · total {ALL}')
if stale: print(('STALE: ' if '--check' in sys.argv else 'updated: ') + ', '.join(stale))
sys.exit(1 if stale and '--check' in sys.argv else 0)
