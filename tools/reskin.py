#!/usr/bin/env python3
"""Re-skin from purple to TermKata vermilion/ink/paper. Idempotent. Dry run: --dry-run"""
import pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
HEX = {  # exact hex literals (lower-case keys)
 '#8b5cf6': '#FF6B52', '#a78bfa': '#FF8F78', '#c4b5fd': '#FFC2B5', '#7c3aed': '#C93A26',
 '#1a1225': '#101418', '#251a36': '#171C22', '#3a2952': '#2B323B', '#2f2044': '#1F252C', '#150e20': '#0C0F12',
 '#f0edf5': '#F4F1EA', '#faf5ff': '#101418', '#7c6f8a': '#8B93A0',
 '#faf7ff': '#F7F4EE', '#f1eafb': '#EFE9DD', '#f3edfb': '#F1ECE2', '#ddd0f0': '#E0D9CB', '#1e1530': '#101418', '#665a76': '#5E6672',
}
RGB = {  # (r,g,b) -> (r,g,b) for rgba() literals, alpha preserved
 (139, 92, 246): (255, 107, 82), (167, 139, 250): (255, 143, 120), (26, 18, 37): (16, 20, 24), (37, 26, 54): (23, 28, 34),
 (47, 32, 68): (31, 37, 44), (21, 14, 32): (12, 15, 18), (240, 237, 245): (244, 241, 234), (250, 247, 255): (247, 244, 238),
 (30, 21, 48): (16, 20, 24), (60, 30, 110): (60, 40, 20), (96, 165, 250): (242, 169, 0),
}
dry = '--dry-run' in sys.argv; changed = {}
def hexsub(m):
    return HEX.get(m.group(0).lower(), m.group(0))
def rgbsub(m):
    nums = [x.strip() for x in m.group(2).split(',')]
    try: key = tuple(int(float(n)) for n in nums[:3])
    except ValueError: return m.group(0)
    if key in RGB:
        r, g, b = RGB[key]; rest = ''.join(',' + n for n in nums[3:])
        return f'{m.group(1)}({r}, {g}, {b}{rest})'
    return m.group(0)
files = list((R / 'assets/css').glob('*.css')) + list((R / 'assets/js').glob('*.js')) + list(R.glob('*.html')) + [R / 'offline.html']
for p in files:
    s = old = p.read_text(encoding='utf-8')
    s = re.sub(r'#[0-9a-fA-F]{6}\b', hexsub, s)
    s = re.sub(r'(rgba?)\(([^)]*)\)', rgbsub, s)
    if s != old:
        changed[p.name] = sum(1 for _ in re.finditer(r'#[0-9a-fA-F]{6}\b|rgba?\(', old))
        if not dry: p.write_text(s, encoding='utf-8')
print(('would change: ' if dry else 'changed: ') + ', '.join(f'{k}' for k in changed))
