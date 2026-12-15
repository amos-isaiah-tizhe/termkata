/* Shared command search. Any <input data-tk-search> gets a live dropdown across all command sets. */
(function () {
    var ROOT = (document.currentScript && document.currentScript.src) ? new URL('../../', document.currentScript.src).href : '';
    var SOURCES = [
        { label: 'Termux Operations', url: 'termux-ops.html', data: 'assets/data/commands-termux.json' },
        { label: 'Git for Termux & Acode', url: 'git-termux.html', data: 'assets/data/commands-git.json' },
        { label: 'Dev Essentials', url: 'dev-essentials.html', data: 'assets/data/commands-desktop.json' }
    ];
    var index = null, loading = null, panel = null, active = -1, current = null;
    function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
    function platform() { try { var v = JSON.parse(localStorage.getItem('termkata:platform')); return v && v !== 'all' ? v : null; } catch (e) { return null; } }
    function flatten(json, src) {
        var out = [];
        ((json && json.categories) || []).forEach(function (cat) {
            (cat.commands || []).forEach(function (c) {
                var code = (c.code || c.command || '').trim(); if (!code) return;
                var variants = c.platforms ? Object.keys(c.platforms).map(function (k) { return c.platforms[k]; }).join('\n') : '';
                out.push({ src: src, c: c, code: code, title: (c.title || '').trim(),
                    hay: [c.title, code, variants, c.description, c.whenToUse, c.tip, c.whatYoullSee, (c.commonErrors || []).map(function (e) { return e.error + ' ' + e.fix; }).join(' '), (c.keywords || []).join(' ')].join(' ').toLowerCase() });
            });
        });
        return out;
    }
    function load() {
        if (index) return Promise.resolve(index);
        if (!loading) loading = Promise.all(SOURCES.map(function (s) {
            return fetch(ROOT + s.data, { credentials: 'same-origin' }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
                .then(function (j) { return flatten(j, s); }).catch(function () { return []; });
        })).then(function (chunks) { index = [].concat.apply([], chunks); return index; });
        return loading;
    }
    function hl(text, toks) {
        var s = esc(text); if (!toks.length) return s;
        return s.replace(new RegExp('(' + toks.map(function (t) { return esc(t).replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|') + ')', 'ig'), '<mark>$1</mark>');
    }
    function ensurePanel() {
        if (panel) return panel;
        panel = document.createElement('div'); panel.className = 'tk-search-panel'; panel.id = 'tkSearchPanel'; panel.setAttribute('role', 'listbox'); panel.setAttribute('aria-label', 'Search results');
        panel.addEventListener('mousedown', function (e) { e.preventDefault(); });
        panel.addEventListener('click', function (e) {
            var a = e.target.closest && e.target.closest('a.tk-item'); if (!a) return;
            var u = new URL(a.href, location.href);
            if (u.pathname === location.pathname && u.hash) {            // same page: jump without reloading
                e.preventDefault(); var tk = window.toolkit; if (current) { current.value = ''; } if (tk) tk.handleSearch('');
                close();
                if (location.hash === u.hash && tk) tk.gotoHash(); else location.hash = u.hash;
            }
        });
        document.body.appendChild(panel); return panel;
    }
    function place() {
        if (!panel || !current || !panel.classList.contains('open')) return;
        var anchor = (current.closest && current.closest('.search-box, .search-wrap')) || current, r = anchor.getBoundingClientRect(), vw = window.innerWidth, vh = window.innerHeight;
        var w = vw <= 560 ? vw - 16 : Math.min(Math.max(r.width, 520), vw - 16);
        var left = vw <= 560 ? 8 : Math.min(Math.max(8, r.left), vw - w - 8), top = r.bottom + 8;
        panel.style.cssText = 'left:' + left + 'px;top:' + top + 'px;width:' + w + 'px;max-height:' + Math.max(160, Math.min(vh * 0.7, vh - top - 12)) + 'px';
    }
    function open() { ensurePanel().classList.add('open'); if (current) { current.setAttribute('aria-expanded', 'true'); current.setAttribute('aria-controls', 'tkSearchPanel'); } place(); }
    function close() { if (panel) panel.classList.remove('open'); active = -1; if (current) { current.setAttribute('aria-expanded', 'false'); current.removeAttribute('aria-activedescendant'); } }
    function render(q) {
        var toks = q.toLowerCase().split(/\s+/).filter(Boolean), p = platform();
        var hits = index.map(function (it) {
            if (!toks.every(function (t) { return it.hay.indexOf(t) !== -1; })) return null;
            var ql = q.toLowerCase(), sc = (it.title.toLowerCase().indexOf(ql) !== -1 ? 4 : 0) + (it.title.toLowerCase().indexOf(ql) === 0 ? 2 : 0) + (it.code.toLowerCase().indexOf(ql) !== -1 ? 3 : 0) + 1;
            return { it: it, sc: sc };
        }).filter(Boolean).sort(function (a, b) { return b.sc - a.sc; }).slice(0, 40);
        ensurePanel();
        if (!hits.length) { panel.innerHTML = '<div class="tk-status">No commands match “' + esc(q) + '”.</div>'; open(); return; }
        var groups = {}, order = [];
        hits.forEach(function (h) { var l = h.it.src.label; if (!groups[l]) { groups[l] = []; order.push(l); } groups[l].push(h.it); });
        var n = 0, html = '';
        order.forEach(function (l) {
            html += '<div class="tk-group">' + esc(l) + ' · ' + groups[l].length + '</div>';
            groups[l].forEach(function (it) {
                var c = it.c, show = (c.platforms && p && c.platforms[p]) || it.code, lines = show.split('\n'), shown = lines.slice(0, 2).join('\n') + (lines.length > 2 ? ' …' : '');
                var desc = (c.description || c.whenToUse || '').replace(/\s+/g, ' ').slice(0, 140);
                html += '<a class="tk-item" role="option" id="tkOpt' + n + '" data-i="' + n + '" href="' + ROOT + it.src.url + (c.id ? '#cmd-' + esc(c.id) : '') + '"><code>' + hl(shown, toks) + '</code><div class="tk-meta"><strong>' + hl(it.title, toks) + '</strong>' +
                    (c.level ? '<span class="tk-level tk-level-' + esc(c.level) + '">' + esc(c.level) + '</span>' : '') + (desc ? '<span class="tk-desc">' + hl(desc, toks) + '</span>' : '') + '</div></a>';
                n++;
            });
        });
        html += '<div class="tk-foot">↑↓ navigate · Enter open' + (window.toolkit ? ' (or filter this page)' : '') + ' · Esc close</div>';
        panel.innerHTML = html; active = -1; open();
    }
    function move(d) {
        var items = panel ? panel.querySelectorAll('.tk-item') : []; if (!items.length) return;
        active = (active + d + items.length) % items.length;
        items.forEach(function (el, i) { el.classList.toggle('active', i === active); });
        items[active].scrollIntoView({ block: 'nearest' }); current.setAttribute('aria-activedescendant', items[active].id);
    }
    function attach(input) {
        if (input._tk) return; input._tk = true;
        input.setAttribute('role', 'combobox'); input.setAttribute('aria-autocomplete', 'list'); input.setAttribute('aria-expanded', 'false');
        var t;
        input.addEventListener('input', function () {
            current = input; var q = input.value.trim(); clearTimeout(t);
            if (!q) { close(); if (window.toolkit) window.toolkit.handleSearch(''); return; }
            ensurePanel(); panel.innerHTML = '<div class="tk-status">Searching…</div>'; open();
            t = setTimeout(function () { load().then(function () { if (input.value.trim() === q) render(q); }); }, 100);
        });
        input.addEventListener('focus', function () { current = input; if (input.value.trim() && index) render(input.value.trim()); });
        input.addEventListener('keydown', function (e) {
            current = input; var openNow = panel && panel.classList.contains('open');
            if (e.key === 'ArrowDown') { e.preventDefault(); if (openNow) move(1); }
            else if (e.key === 'ArrowUp') { e.preventDefault(); if (openNow) move(-1); }
            else if (e.key === 'Enter') {
                if (openNow && active >= 0) { e.preventDefault(); panel.querySelectorAll('.tk-item')[active].click(); }
                else if (window.toolkit && input.value.trim()) { e.preventDefault(); window.toolkit.handleSearch(input.value.trim()); close(); }
            } else if (e.key === 'Escape') { close(); } else if (e.key === 'Tab') { close(); }
        });
    }
    document.addEventListener('pointerdown', function (e) { if (panel && !panel.contains(e.target) && !(e.target.closest && e.target.closest('[data-tk-search]'))) close(); });
    window.addEventListener('resize', place); window.addEventListener('scroll', place, true);
    document.addEventListener('keydown', function (e) {
        if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey) return;
        var tag = document.activeElement && document.activeElement.tagName; if (/^(INPUT|TEXTAREA|SELECT)$/.test(tag) || (document.activeElement && document.activeElement.isContentEditable)) return;
        var el = [].slice.call(document.querySelectorAll('[data-tk-search]')).filter(function (x) { return x.getClientRects().length; })[0];
        if (el) { e.preventDefault(); el.focus(); }
    });
    function auto() {
        [].forEach.call(document.querySelectorAll('[data-tk-search]'), attach);
        var q = new URLSearchParams(location.search).get('q');
        if (q) { var el = [].slice.call(document.querySelectorAll('[data-tk-search]')).filter(function (x) { return x.getClientRects().length; })[0]; if (el) { el.value = q; el.focus(); el.dispatchEvent(new Event('input')); } }
    }
    window.TermKataSearch = { attach: attach, load: load };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', auto); else auto();
})();
