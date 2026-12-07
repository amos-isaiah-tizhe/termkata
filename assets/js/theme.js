/* Dark/light theme. Runs in <head> (blocking) so there is no flash of the wrong theme. */
(function () {
    var KEY = 'termkata:theme', root = document.documentElement;
    var mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: light)') : null;
    function stored() { try { var v = JSON.parse(localStorage.getItem(KEY)); return v === 'light' || v === 'dark' ? v : null; } catch (e) { return null; } }
    function current() { return stored() || (mq && mq.matches ? 'light' : 'dark'); }
    function apply(t) {
        root.setAttribute('data-theme', t);
        var m = document.querySelector('meta[name="theme-color"]'); if (m) m.setAttribute('content', t === 'light' ? '#F7F4EE' : '#101418');
        var b = document.querySelector('.theme-toggle');
        if (b) {
            var next = t === 'light' ? 'dark' : 'light';
            b.textContent = t === 'light' ? '\uD83C\uDF19' : '\u2600\uFE0F';
            b.setAttribute('aria-label', 'Switch to ' + next + ' theme'); b.setAttribute('title', 'Switch to ' + next + ' theme');
            b.setAttribute('aria-pressed', String(t === 'light'));
        }
    }
    apply(current());
    if (mq && mq.addEventListener) mq.addEventListener('change', function () { if (!stored()) apply(current()); });
    document.addEventListener('DOMContentLoaded', function () {
        var host = document.querySelector('.header-right') || document.querySelector('.header-inner'); if (!host) return;
        var b = document.createElement('button'); b.type = 'button'; b.className = 'theme-toggle';
        b.onclick = function () {
            var n = root.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
            try { localStorage.setItem(KEY, JSON.stringify(n)); } catch (e) { /* private mode */ }
            apply(n);
        };
        host.insertBefore(b, host.firstChild); apply(root.getAttribute('data-theme') || current());
    });
})();
