/* First-visit tour. Starts after the renderer fires `toolkit:ready`; skips steps whose target is missing. */
(function () {
    const KEY = 'termkata:tourDone';
    const done = () => { try { return localStorage.getItem(KEY) === '1'; } catch (e) { return false; } };
    const mark = () => { try { localStorage.setItem(KEY, '1'); } catch (e) { /* private mode */ } };
    const STEPS = [
        ['.plat-btn.active', 'Pick your platform', 'Termux, Linux, macOS or Windows. Every command switches to the right version, and commands that do not exist on your system are hidden.'],
        ['.lvl-btn.active', 'Filter by level', 'New to the terminal? Choose Beginner. Choose Pro for advanced tools.'],
        ['.search-input, input[type="search"]', 'Search everything', 'Type to find a command by name or description. Press / anywhere to jump here.'],
        ['.theme-toggle', 'Dark or light', 'Switch themes here. It follows your device setting by default and remembers your choice.'],
        ['.command-card .code-actions', 'Copy, favorite, edit', 'Copy sends the command to your clipboard. ☆ saves it to Favorites. Edit lets you change placeholders first.'],
        ['.command-card .share-btn', 'Share a command', 'Copies a link to this exact command (and your platform). On phones it opens the share sheet.'],
        ['[data-panel="fav"]', 'Favorites and scripts', 'Your starred commands live here. Copy or download them all as one ready-to-run script (dangerous lines are commented out).'],
        ['[data-panel="recent"]', 'Recently copied', 'Your last 15 copied commands, so you never lose one.'],
        ['.print-btn', 'Printable cheat-sheet', 'Prints exactly what you see, so filter by platform and level first for a one-page reference.'],
        ['.tour-btn', 'Replay anytime', 'Tap here to see this tour again. Enjoy!']
    ];
    const vis = el => el && el.getClientRects().length > 0;
    let i = 0, steps = [], spot, pop;
    function cleanup() { spot && spot.remove(); pop && pop.remove(); spot = pop = null; document.removeEventListener('keydown', key); window.removeEventListener('resize', place); }
    function end() { mark(); cleanup(); }
    function key(e) { if (e.key === 'Escape') end(); else if (e.key === 'ArrowRight') go(1); else if (e.key === 'ArrowLeft') go(-1); }
    function go(d) { i += d; if (i < 0) i = 0; if (i >= steps.length) return end(); show(); }
    function show() {
        const [sel, title, text] = steps[i], el = document.querySelector(sel);
        el.scrollIntoView({ block: 'center', behavior: 'auto' });
        pop.querySelector('h4').textContent = title; pop.querySelector('p').textContent = text;
        pop.querySelector('.tour-step').textContent = `${i + 1} / ${steps.length}`;
        pop.querySelector('.back').hidden = i === 0; pop.querySelector('.next').textContent = i === steps.length - 1 ? 'Done' : 'Next';
        place();
    }
    function place() {
        if (!pop) return;
        const el = document.querySelector(steps[i][0]); if (!vis(el)) return;
        const r = el.getBoundingClientRect(), pad = 6;
        Object.assign(spot.style, { top: r.top - pad + 'px', left: r.left - pad + 'px', width: r.width + pad * 2 + 'px', height: r.height + pad * 2 + 'px' });
        if (window.innerWidth <= 560) return;
        const w = pop.offsetWidth, h = pop.offsetHeight;
        let top = r.bottom + 14; if (top + h > window.innerHeight - 8) top = Math.max(8, r.top - h - 14);
        pop.style.top = top + 'px'; pop.style.left = Math.min(Math.max(8, r.left), window.innerWidth - w - 8) + 'px';
    }
    function start() {
        steps = STEPS.filter(s => vis(document.querySelector(s[0]))); if (!steps.length) return;
        i = 0; cleanup();
        spot = document.createElement('div'); spot.className = 'tour-spot';
        pop = document.createElement('div'); pop.className = 'tour-pop'; pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-live', 'polite');
        pop.innerHTML = '<h4></h4><p></p><div class="tour-nav"><span class="tour-step"></span><button class="skip" type="button">Skip</button><button class="back" type="button">Back</button><button class="next primary" type="button">Next</button></div>';
        pop.querySelector('.skip').onclick = end; pop.querySelector('.back').onclick = () => go(-1); pop.querySelector('.next').onclick = () => go(1);
        document.body.append(spot, pop); document.addEventListener('keydown', key); window.addEventListener('resize', place);
        show(); pop.querySelector('.next').focus();
    }
    document.addEventListener('toolkit:ready', () => {
        const bar = document.querySelector('.toolkit-bar'); if (!bar || bar.querySelector('.tour-btn')) return;
        const b = document.createElement('button'); b.className = 'panel-btn tour-btn'; b.type = 'button'; b.textContent = '❓ Tour'; b.onclick = start; bar.appendChild(b);
        if (!done()) setTimeout(start, 700);
    });
})();
