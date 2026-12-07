# Shared components

## Header (`assets/js/header.js`)
Every page uses one header: put `<site-header></site-header>` where the header goes and load `assets/js/header.js` in `<head>` (a normal, non-deferred script, so the header renders while the page parses).
- To add a page or change links, edit the `NAV` list at the top of `header.js`. Nothing else needs touching.
- The active link is detected from the URL. Override with `data-active="termux-ops.html"` if needed.
- The header search box is on by default and off on `index.html` (the hero has its own). Force it with `data-search="on"` or `"off"`.
- The theme toggle (`theme.js`) is added to the header automatically.
- Without JavaScript, a plain `<noscript>` link list is shown instead.

### Mobile layout (768 px and below)
- Row 1: logo and title on the left, theme toggle and hamburger on the right. Row 2: search. Row 3: the tagline. Desktop is untouched because every layout rule sits inside one `@media (max-width: 768px)` block in `assets/css/header.css`.
- The hamburger opens a slide-in side menu (`#siteDrawer`) from the right, with a backdrop, a close button, Esc, swipe-right and link-tap to close, scroll lock, and keyboard focus kept inside the menu.
- The menu is rendered outside `<header>` on purpose: the header uses `backdrop-filter`, which would make `position: fixed` children position relative to the header instead of the screen.
- Menu links come from the same `NAV` list, so adding a page updates the desktop nav and the mobile menu together.

## Search (`assets/js/search.js`, `assets/css/search.css`)
Add `data-tk-search` to any `<input>` and it gets a live dropdown across all command sets (Termux, Git, Dev Essentials).
- The dropdown is a floating layer attached to `<body>`, so it is never clipped by a section's `overflow: hidden`.
- To index a new command file, add it to `SOURCES` in `search.js`.
- On pages with the command list, a result on the same page scrolls to the command; others open the other page at that command. Pressing Enter with nothing highlighted filters the current page's cards.
- Keys: `/` focuses search, ↑/↓ move, Enter opens, Esc closes.
