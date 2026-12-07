/* Copy buttons for the static pages (progressive enhancement). */
document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.copy'); if (!b) return;
    var code = b.closest('.cmd-block').querySelector('code').innerText;
    function done(ok) { b.textContent = ok ? 'Copied!' : 'Press Ctrl+C'; setTimeout(function () { b.textContent = 'Copy'; }, 1600); }
    function fallback() { try { var t = document.createElement('textarea'); t.value = code; t.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(t); t.select(); var ok = document.execCommand('copy'); t.remove(); done(ok); } catch (x) { done(false); } }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(code).then(function () { done(true); }, fallback); else fallback();
});
