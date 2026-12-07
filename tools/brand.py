#!/usr/bin/env python3
"""TermKata brand assets: TK Hanko Seal. Run: python3 tools/brand.py  (writes img/*.svg and img/*.png; needs playwright+chromium)."""
import pathlib
R = pathlib.Path(__file__).resolve().parent.parent
INK, PAPER, VERM, VERM_LT = '#101418', '#F4F1EA', '#E8442E', '#FF6B52'
def st(w, c=PAPER): return f'fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
SEAL = f'<rect x="8" y="8" width="112" height="112" rx="14" fill="{VERM}"/>'
# full mark: terminal window (title bar + dots) + TK letters + ">_" prompt line
FULL_BODY = (f'<rect x="18" y="18" width="92" height="92" rx="8" fill="none" stroke="{PAPER}" stroke-width="4" opacity=".8"/>'
  f'<path d="M18 38H110" {st(4)} opacity=".8"/><g fill="{PAPER}"><circle cx="30" cy="28" r="2.8"/><circle cx="40" cy="28" r="2.8"/><circle cx="50" cy="28" r="2.8"/></g>'
  f'<path d="M36 46H60M48 46V76" {st(8)}/><path d="M70 46V76M70 62L88 46M77 56L90 76" {st(8)}/>'
  f'<path d="M30 86l7 7-7 7" {st(5)}/><rect x="43" y="96" width="16" height="5" rx="2.5" fill="{PAPER}"/>')
# compact mark: big TK, for favicons and small sizes
COMP_BODY = (f'<rect x="18" y="18" width="92" height="92" rx="8" fill="none" stroke="{PAPER}" stroke-width="3.5" opacity=".7"/>'
  f'<path d="M32 44H62M47 44V92" {st(11)}/><path d="M74 44V92M74 70L96 44M84 58L99 92" {st(11)}/>')
def svg(inner, size=128, vb='0 0 128 128', label='TermKata logo'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="{vb}" role="img" aria-label="{label}">{inner}</svg>'
FULL = svg(f'<g transform="rotate(-4 64 64)">{SEAL}{FULL_BODY}</g>')
COMPACT = svg(f'<g transform="rotate(-4 64 64)">{SEAL}{COMP_BODY}</g>')
MASK = svg(f'<rect width="128" height="128" fill="{VERM}"/><g transform="translate(64 64) scale(.62) translate(-64 -64)">{COMP_BODY}</g>')
if __name__ == '__main__':
    from playwright.sync_api import sync_playwright
    I = R / 'img'
    (I / 'termkata-logo.svg').write_text(FULL); (I / 'termkata-mark.svg').write_text(COMPACT); (I / 'favicon.svg').write_text(COMPACT)
    def sized(s, n): return s.replace('width="128" height="128"', f'width="{n}" height="{n}"', 1)
    jobs = [('logo.png', COMPACT, 128), ('favicon.png', COMPACT, 32), ('icon-192.png', FULL, 192), ('icon-512.png', FULL, 512),
            ('icon-maskable-512.png', MASK, 512), ('apple-touch-icon.png', MASK, 180)]
    og = (f'<div style="width:1200px;height:630px;background:{INK};display:flex;align-items:center;gap:64px;padding:0 90px;box-sizing:border-box;font-family:ui-monospace,\'DejaVu Sans Mono\',monospace">'
          f'{sized(FULL, 340)}<div><div style="font-weight:700;font-size:120px;color:{PAPER};line-height:1">Term<span style="color:{VERM_LT}">Kata</span></div>'
          f'<div style="font-family:sans-serif;font-size:42px;color:{PAPER};margin-top:26px">Commands for every terminal</div>'
          f'<div style="font-family:sans-serif;font-size:30px;color:#A9AEB6;margin-top:14px">Termux · Linux · macOS · Windows</div>'
          f'<div style="font-family:sans-serif;font-size:26px;color:#A9AEB6;margin-top:48px">by OneXportal</div></div></div>')
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        for name, s, n in jobs:
            pg.set_viewport_size({'width': n, 'height': n}); pg.set_content(f'<body style="margin:0;background:transparent">{sized(s, n)}</body>')
            pg.screenshot(path=str(I / name), omit_background=True, clip={'x': 0, 'y': 0, 'width': n, 'height': n})
        pg.set_viewport_size({'width': 1200, 'height': 630}); pg.set_content(f'<body style="margin:0">{og}</body>'); pg.screenshot(path=str(I / 'og-image.png'))
        b.close()
    for f in sorted(I.iterdir()): print(f'{f.name:26} {f.stat().st_size:>8} bytes')
