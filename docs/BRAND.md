# TermKata brand (TK Hanko Seal)

| File | Use |
| --- | --- |
| `img/termkata-logo.svg` | Full mark (terminal window, TK, `>_` prompt). 48 px and up. |
| `img/termkata-mark.svg`, `img/favicon.svg` | Compact mark (TK only). Favicons and small sizes. |
| `img/logo.png` | Compact mark, 128 px, used in the site header. |
| `img/icon-192.png`, `img/icon-512.png` | PWA icons (purpose "any"), full mark, transparent corners. |
| `img/icon-maskable-512.png`, `img/apple-touch-icon.png` | Full-bleed vermilion with the mark in the safe zone (Android maskable, iOS). |
| `img/og-image.png` | 1200 x 630 social card. |

Colors: ink `#101418`, paper `#F4F1EA`, vermilion `#E8442E` (use `#C93A26` for text on light, `#FF6B52` on dark).
Type: JetBrains Mono Bold for the wordmark, Inter for interface text.

Regenerate every PNG/SVG after editing `tools/brand.py`:
`pip install playwright && playwright install chromium && python3 tools/brand.py`

Keep "by OneXportal" as a small credit line. Do not place the OneXportal logo next to the seal.
