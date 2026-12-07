/* One shared site header: <site-header></site-header>. Defined in <head> so it renders as the page parses (no layout shift).
   Desktop: inline nav. Mobile (<=768px): hamburger opens a slide-in side menu (the drawer lives OUTSIDE <header> because
   the header's backdrop-filter would otherwise trap position:fixed children). */
(function () {
    var ROOT = (document.currentScript && document.currentScript.src) ? new URL('../../', document.currentScript.src).href : '/';   // site root, so the header works from any folder depth
    var NAV = [['index.html', 'Home'], ['termux-ops.html', 'Termux'], ['git-termux.html', 'Git'], ['dev-essentials.html', 'Dev Essentials']];
    var TAGLINE = 'Commands for every terminal · by OneXportal';
    var st = document.createElement('style'); st.textContent = 'site-header{display:contents}'; document.head.appendChild(st);
    function file() { var f = location.pathname.split('/').pop(); return f || 'index.html'; }
    class SiteHeader extends HTMLElement {
        connectedCallback() {
            if (this._done) return; this._done = true;
            var f = this.getAttribute('data-active') || file(), pref = this.getAttribute('data-search');
            var search = pref ? pref !== 'off' : f !== 'index.html';   // the homepage has its own hero search
            function links(cls) {
                return NAV.map(function (n) { var on = n[0] === f; return '<a href="' + ROOT + n[0] + '" class="' + cls + (on ? ' active' : '') + '"' + (on ? ' aria-current="page"' : '') + '>' + n[1] + '</a>'; }).join('');
            }
            this.innerHTML =
                '<header class="header" id="siteHeader"><div class="header-inner">' +
                '<div class="header-left"><a class="logo-box" href="' + ROOT + 'index.html" aria-label="TermKata home"><img src="' + ROOT + 'img/logo.png" alt="TermKata logo" class="logo-img"></a>' +
                '<div class="brand"><div class="brand-text">TermKata</div><div class="brand-sub">' + TAGLINE + '</div></div></div>' +
                (search ? '<div class="header-center"><label class="search-wrap"><i class="fa-solid fa-magnifying-glass"></i><input type="search" class="search-input" id="siteSearch" data-tk-search autocomplete="off" spellcheck="false" placeholder="Search all commands…" aria-label="Search all commands"></label></div>' : '') +
                '<div class="header-right">' +
                '<button type="button" class="nav-toggle-btn" id="navMenuBtn" aria-label="Open menu" aria-expanded="false" aria-controls="siteDrawer"><span class="burger" aria-hidden="true"><i></i><i></i><i></i></span></button>' +
                '<nav class="header-nav" aria-label="Primary navigation">' + links('nav-link') + '</nav></div></div></header>' +
                '<div class="nav-backdrop" id="navBackdrop" hidden></div>' +
                '<nav class="site-drawer" id="siteDrawer" aria-label="Menu" aria-hidden="true">' +
                '<div class="drawer-top"><a class="drawer-brand" href="' + ROOT + 'index.html"><img src="' + ROOT + 'img/logo.png" alt="" width="36" height="36"><span>TermKata</span></a>' +
                '<button type="button" class="drawer-close" aria-label="Close menu"><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M3 3l12 12M15 3L3 15" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div>' +
                '<div class="drawer-label">Menu</div><div class="drawer-links">' + links('drawer-link') + '</div>' +
                '<div class="drawer-foot"><a class="drawer-install" href="' + ROOT + 'install.html">Install the app</a><strong>TermKata</strong><span>Commands for every terminal</span><span>by OneXportal</span></div></nav>';
            this._wire();
        }
        _wire() {
            var root = document.documentElement, btn = this.querySelector('#navMenuBtn'), drawer = this.querySelector('#siteDrawer'),
                back = this.querySelector('#navBackdrop'), closeBtn = this.querySelector('.drawer-close'), hideTimer;
            function isOpen() { return drawer.classList.contains('open'); }
            function open() {
                clearTimeout(hideTimer); back.hidden = false; root.classList.add('menu-open'); drawer.classList.add('open'); drawer.setAttribute('aria-hidden', 'false');
                btn.setAttribute('aria-expanded', 'true'); btn.setAttribute('aria-label', 'Close menu');
                requestAnimationFrame(function () { back.classList.add('show'); }); closeBtn.focus();
            }
            function close(returnFocus) {
                if (!isOpen()) return;
                root.classList.remove('menu-open'); drawer.classList.remove('open'); drawer.setAttribute('aria-hidden', 'true'); back.classList.remove('show');
                btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-label', 'Open menu');
                hideTimer = setTimeout(function () { back.hidden = true; }, 300); if (returnFocus) btn.focus();
            }
            btn.addEventListener('click', function () { isOpen() ? close(true) : open(); });
            back.addEventListener('click', function () { close(true); });
            closeBtn.addEventListener('click', function () { close(true); });
            drawer.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) close(false); });
            document.addEventListener('keydown', function (e) {
                if (!isOpen()) return;
                if (e.key === 'Escape') { e.preventDefault(); close(true); return; }
                if (e.key === 'Tab') {                                    // keep keyboard focus inside the open menu
                    var f = [].slice.call(drawer.querySelectorAll('a[href], button')), first = f[0], last = f[f.length - 1];
                    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
                    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
                }
            });
            var x0 = null, y0 = null;                                     // swipe right to close
            drawer.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
            drawer.addEventListener('touchmove', function (e) {
                if (x0 === null) return; var dx = e.touches[0].clientX - x0, dy = Math.abs(e.touches[0].clientY - y0);
                if (dx > 70 && dx > dy * 1.5) { x0 = null; close(true); }
            }, { passive: true });
            drawer.addEventListener('touchend', function () { x0 = null; }, { passive: true });
            var mq = window.matchMedia('(min-width: 769px)');
            (mq.addEventListener ? mq.addEventListener.bind(mq, 'change') : mq.addListener.bind(mq))(function (e) { if (e.matches) close(false); });
        }
    }
    if (!customElements.get('site-header')) customElements.define('site-header', SiteHeader);
})();
