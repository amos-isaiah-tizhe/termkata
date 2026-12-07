/* Install page: browser install button, device detection, copy/share link. */
(function () {
    var deferred = null, btn = document.getElementById('pwaInstall'), note = document.getElementById('pwaNote'), done = document.getElementById('installedMsg');
    window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); deferred = e; if (btn) btn.hidden = false; if (note) note.hidden = true; });
    if (btn) btn.addEventListener('click', function () { if (!deferred) return; deferred.prompt(); deferred.userChoice.then(function () { deferred = null; btn.hidden = true; }); });
    window.addEventListener('appinstalled', function () { if (btn) btn.hidden = true; if (done) done.hidden = false; });
    if ((window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) || navigator.standalone) { if (done) done.hidden = false; }
    var ua = navigator.userAgent;
    var key = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1) ? 'ios' : /Android/.test(ua) ? 'android' : /Windows/.test(ua) ? 'windows' : /Mac/.test(ua) ? 'mac' : /Linux|X11/.test(ua) ? 'linux' : '';
    var card = key && document.querySelector('[data-os="' + key + '"]');
    if (card) { card.classList.add('recommended'); var tag = card.querySelector('.here'); if (tag) tag.hidden = false; card.parentNode.insertBefore(card, card.parentNode.firstChild); }
    var copy = document.getElementById('copyLink');
    if (copy) copy.addEventListener('click', function () {
        var url = copy.getAttribute('data-url'), ok = function () { copy.textContent = 'Link copied!'; setTimeout(function () { copy.textContent = 'Copy install link'; }, 1800); };
        if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(url).then(ok, function () { window.prompt('Copy this link:', url); }); else window.prompt('Copy this link:', url);
    });
    var share = document.getElementById('shareLink');
    if (share && navigator.share) { share.hidden = false; share.addEventListener('click', function () { navigator.share({ title: 'Install TermKata', url: share.getAttribute('data-url') }).catch(function () {}); }); }
})();
