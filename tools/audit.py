#!/usr/bin/env python3
"""Toolkit review pass: static checks on HTML pages + content checks on command data. Exit 1 on errors; warnings never fail."""
import json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
err, warn, notip = [], [], []
PAGES = ['index.html', 'termux-ops.html', 'git-termux.html', 'dev-essentials.html', 'offline.html']
for f in PAGES:
    p = R / f
    if not p.exists(): err.append(f'{f}: missing'); continue
    h = p.read_text()
    for pat, msg in [(r'<html[^>]*\blang=', 'html lang'), (r'name="viewport"', 'viewport meta'), (r'<title>[^<]+</title>', 'title'), (r'name="description"', 'meta description')]:
        if not re.search(pat, h): warn.append(f'{f}: no {msg}')
    ids = re.findall(r'\bid="([^"]+)"', h)
    for d in {i for i in ids if ids.count(i) > 1}: err.append(f'{f}: duplicate id "{d}"')
    for m in re.finditer(r'(?:href|src)="([^"#?:]+\.[a-z0-9]+)(#[^"]*)?"', h):
        t = m.group(1)
        if not t.startswith(('http', '//', '/')) and not (R / t).exists(): err.append(f'{f}: broken link {t}')
        if t.startswith('/') and not t.startswith('//') and not (R / t.lstrip('/')).exists(): warn.append(f'{f}: root-relative target missing {t}')
    for m in re.finditer(r'<img\b(?![^>]*\balt=)[^>]*>', h): err.append(f'{f}: <img> without alt')
    for m in re.finditer(r'<button\b[^>]*>\s*(<i[^>]*></i>)?\s*</button>', h):
        if 'aria-label' not in m.group(0): warn.append(f'{f}: icon-only button without aria-label')
    for m in re.finditer(r'href="([^"]+)" class="nav-link[^"]*">([^<]+)<', h):
        if m.group(1).replace('.html', '') in f and m.group(2).strip() == 'Git' and f != 'git-termux.html': err.append(f'{f}: Git nav link points to itself')
# ---- SEO checks: every public page needs a correct canonical, sane title/description, valid JSON-LD and one h1
import glob, json as _json
sys.path.insert(0, str(R / 'tools'))
from site_config import SITE
for f in sorted(glob.glob(str(R / '*.html')) + glob.glob(str(R / 'commands/*.html'))):
    rel = pathlib.Path(f).relative_to(R).as_posix()
    if rel == 'offline.html': continue
    h = pathlib.Path(f).read_text(encoding='utf-8')
    can = re.search(r'rel="canonical" href="([^"]+)"', h); want = SITE + '/' + (rel[:-len('index.html')] if rel.endswith('index.html') else rel)
    if not can or can.group(1) != want: err.append(f'{rel}: canonical is {can.group(1) if can else None}, expected {want}')
    t = re.search(r'<title>(.*?)</title>', h, re.S); d = re.search(r'name="description"\s+content="([^"]*)"', h)
    if not t or len(t.group(1)) > 78: warn.append(f'{rel}: title missing or longer than 78 characters')
    if not d or not (60 <= len(d.group(1)) <= 230): warn.append(f'{rel}: meta description missing or outside 60-230 characters')
    if h.count('<h1') != 1: err.append(f'{rel}: expected exactly one <h1>, found {h.count("<h1")}')
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try: _json.loads(b)
        except Exception as e: err.append(f'{rel}: invalid JSON-LD ({e})')
    if 'OneXp Mobile Devs Command Toolkit' not in h and rel in ('index.html', 'about.html'): err.append(f'{rel}: must mention the former name')
# ---- _headers / _redirects must not target a path that is also a page (Netlify Pretty URLs serves /name for name.html)
for cfg in ('_headers', '_redirects'):
    p = R / cfg
    if not p.exists(): continue
    for line in p.read_text().splitlines():
        if cfg == '_headers' and (line.startswith((' ', '\t', '#')) or not line.strip()): continue
        m = re.match(r'^(/[^\s*:]*)(?:\s|$)', line)
        if not m: continue
        path = m.group(1).rstrip('/').lstrip('/')
        if path and ((R / (path + '.html')).exists() or (R / path / 'index.html').exists()):
            err.append(f'{cfg}: rule for /{path} collides with a page ({path}.html): Pretty URLs would serve the page with that rule applied')
RISK = re.compile(r'rm -rf|Remove-Item -Recurse -Force|\bdd if=|mkfs|chmod -R 777|--hard|clean -f|terraform apply|kubectl delete|system prune|filter-branch|--force\b|push -f|drop (table|database)|kill-server', re.I)
for n in ('termux', 'git', 'desktop'):
    d = json.loads((R / f'assets/data/commands-{n}.json').read_text()); codes = {}
    for c in d['categories']:
        for m in c['commands']:
            i = m['id']
            if RISK.search(json.dumps(m.get('platforms', {})) + m['code']) and not m.get('isDanger') and 'dry-run' not in i and '-dry' not in i: warn.append(f'{n}: {i} looks destructive but is not flagged Danger')
            if not m.get('tip'): notip.append(f'{n}:{i}')
            if len(m['title']) > 60: warn.append(f'{n}: {i} title is long')
            for plat, code in m.get('platforms', {}).items():
                if plat == 'windows' and re.search(r'^export |\bsudo\b|&& ', code) and 'git ' not in code and 'winget' not in code: warn.append(f'{n}: {i} windows variant uses unix syntax')
            codes.setdefault(m['code'].strip(), []).append(i)
    for code, ids in codes.items():
        if len(ids) > 1: warn.append(f'{n}: identical command in {ids}')
print(f'{len(err)} errors, {len(warn)} warnings, {len(notip)} commands without a tip (optional)')
for e in err: print('ERROR', e)
for w in warn[:40]: print('warn ', w)
if len(warn) > 40: print(f'... {len(warn) - 40} more warnings')
sys.exit(1 if err else 0)
