
/**
 * TermKata — Dynamic Command Renderer
 * Loads command data from JSON and renders it dynamically
 */

class ToolkitRenderer {
    constructor(dataUrl, options = {}) {
        this.dataUrl = dataUrl;
        this.data = null;
        this.options = {
            mainContentId: 'mainContent',
            sidebarNavId: 'sidebarNav',
            categoryMenuCurrentId: 'categoryMenuCurrent',
            searchInputId: 'searchInput',
            categoryMenuSearchId: 'categoryMenuSearch',
            categoryMenuTriggerId: 'categoryMenuTrigger',
            categoryMenuPanelId: 'categoryMenuPanel',
            ...options
        };
    }

    /**
     * Initialize: Load JSON and set up event listeners
     */
    async init() {
        try {
            await this.loadData();
            this.renderCategories();
            this.setupEventListeners();
            this.updateCommandCount();
            this.setupFeatures();
            this.loadVerification();
            this.gotoHash();
            window.addEventListener('hashchange', () => this.gotoHash());
        } catch (error) {
            console.error('Failed to initialize toolkit:', error);
        }
    }

    /**
     * Load command data from JSON file
     */
    async loadData() {
        const response = await fetch(this.dataUrl);
        if (!response.ok) throw new Error(`Failed to load ${this.dataUrl}`);
        this.data = await response.json();
    }

    /**
     * Create or update the debug panel used for clipboard diagnostics
     */
    createDebugPanel() {
        let debugPanel = document.getElementById('clipboardDebugPanel');
        if (!debugPanel) {
            debugPanel = document.createElement('div');
            debugPanel.id = 'clipboardDebugPanel';
            debugPanel.className = 'clipboard-debug-panel';
            debugPanel.style.position = 'fixed';
            debugPanel.style.bottom = '1rem';
            debugPanel.style.right = '1rem';
            debugPanel.style.padding = '0.75rem 1rem';
            debugPanel.style.background = 'rgba(0,0,0,0.8)';
            debugPanel.style.color = '#fff';
            debugPanel.style.fontSize = '0.85rem';
            debugPanel.style.borderRadius = '0.5rem';
            debugPanel.style.maxWidth = '320px';
            debugPanel.style.zIndex = '9999';
            debugPanel.style.boxShadow = '0 12px 30px rgba(0,0,0,0.25)';
            debugPanel.textContent = 'Clipboard debug panel ready.';
            document.body.appendChild(debugPanel);
        }
        return debugPanel;
    }

    /**
     * Update the clipboard debug panel text
     */
    updateDebugPanel(message) {
        const debugPanel = this.createDebugPanel();
        debugPanel.textContent = message;
    }

    /**
     * Render all categories and their commands
     */
    renderCategories() {
        const mainContent = document.getElementById(this.options.mainContentId);
        mainContent.innerHTML = '';

        this.data.categories.forEach(category => {
            const section = this.createCategorySection(category);
            mainContent.appendChild(section);
        });
    }

    /**
     * Create a category section with command cards
     */
    createCategorySection(category) {
        const section = document.createElement('section');
        section.id = category.id;
        section.setAttribute('data-cat-id', category.id);
        section.className = 'category-section';

        // Header
        const h2 = document.createElement('h2');
        h2.innerHTML = `<i class="${category.icon}"></i> ${this.escapeHtml(category.title)}`;
        section.appendChild(h2);

        // Description
        const desc = document.createElement('p');
        desc.className = 'cat-desc';
        desc.textContent = category.description;
        section.appendChild(desc);

        // Commands grid
        const grid = document.createElement('div');
        grid.className = 'cards-grid';

        category.commands.forEach(cmd => {
            grid.appendChild(this.createCommandCard(cmd));
        });

        section.appendChild(grid);
        return section;
    }

    /**
     * Create a single command card
     */
    createCommandCard(cmd) {
        const card = document.createElement('article');
        card.id = `cmd-${cmd.id}`;
        card.className = 'command-card';

        // Header with title and badge
        const header = document.createElement('div');
        header.className = 'card-header';

        const h3 = document.createElement('h3');
        h3.textContent = cmd.title;
        header.appendChild(h3);
        if (cmd.level) {
            const lv = document.createElement('span');
            lv.className = 'level-badge level-' + cmd.level; lv.textContent = cmd.level;
            header.appendChild(lv);
        }

        if (cmd.isDanger) {
            const badge = document.createElement('span');
            badge.className = 'danger-badge';
            badge.textContent = 'Danger';
            header.appendChild(badge);
        }

        const shareBtn = document.createElement('button');
        shareBtn.type = 'button'; shareBtn.className = 'share-btn'; shareBtn.textContent = '🔗';
        shareBtn.setAttribute('aria-label', 'Share this command'); shareBtn.title = 'Share this command';
        shareBtn.onclick = () => this.shareCmd(cmd);
        header.appendChild(shareBtn);

        card.appendChild(header);

        // Code block
        const codeBlock = document.createElement('div');
        codeBlock.className = 'code-block';

        const pre = document.createElement('pre');
        const code = document.createElement('code');
        code.textContent = this.pick(cmd);
        code._cmd = cmd; card._cmd = cmd;
        code.id = `code-${cmd.id}`;
        pre.appendChild(code);
        codeBlock.appendChild(pre);
        codeBlock.dataset.size = this.sizeFor(code.textContent);

        // Code actions (copy, edit)
        const actions = document.createElement('div');
        actions.className = 'code-actions';

        const copyBtn = document.createElement('button');
        copyBtn.className = 'copy-btn';
        copyBtn.textContent = 'Copy';
        copyBtn.onclick = () => this.copyToClipboard(code, copyBtn);
        actions.appendChild(copyBtn);

        const favBtn = document.createElement('button');
        favBtn.className = 'fav-btn';
        favBtn.setAttribute('aria-label', 'Toggle favorite');
        favBtn.onclick = () => this.toggleFav(cmd, favBtn);
        this.paintFav(cmd, favBtn);
        actions.appendChild(favBtn);

        const editBtn = document.createElement('button');
        editBtn.className = 'edit-btn';
        editBtn.textContent = 'Edit';
        editBtn.onclick = () => this.toggleEdit(code, editBtn);
        actions.appendChild(editBtn);

        codeBlock.appendChild(actions);
        card.appendChild(codeBlock);
        const verifyRow = document.createElement('div'); verifyRow.className = 'verify-row'; card.appendChild(verifyRow);

        // Description
        if (cmd.description) {
            const desc = document.createElement('p');
            desc.className = 'description';
            desc.textContent = cmd.description;
            card.appendChild(desc);
        }

        // How to use
        if (cmd.howToUse) {
            const howTo = document.createElement('div');
            howTo.className = 'how-to-use';
            const label = document.createElement('span');
            label.className = 'label';
            label.textContent = 'How to use';
            howTo.appendChild(label);
            const p = document.createElement('p');
            p.innerHTML = cmd.howToUse.replace(/\n/g, '<br>');
            howTo.appendChild(p);
            card.appendChild(howTo);
        }

        // What you'll see (written text, plus real captured output when this command was actually run) and common errors
        const seeBox = document.createElement('div'); seeBox.className = 'see-box'; seeBox.hidden = true; card.appendChild(seeBox);
        if (Array.isArray(cmd.commonErrors) && cmd.commonErrors.length) {
            const det = document.createElement('details'); det.className = 'errors-box';
            const sum = document.createElement('summary'); sum.textContent = `Common errors (${cmd.commonErrors.length})`; det.appendChild(sum);
            const ul = document.createElement('ul');
            cmd.commonErrors.forEach(e => { const li = document.createElement('li'); const c = document.createElement('code'); c.textContent = e.error; const f = document.createElement('span'); f.textContent = e.fix; li.append(c, f); ul.appendChild(li); });
            det.appendChild(ul); card.appendChild(det);
        }

        // Tip box
        if (cmd.tip) {
            const tipBox = document.createElement('div');
            tipBox.className = 'tip-box';
            const p = document.createElement('p');
            p.innerHTML = cmd.tip.replace(/\n/g, '<br>');
            tipBox.appendChild(p);
            card.appendChild(tipBox);
        }

        // When to use
        if (cmd.whenToUse) {
            const whenTo = document.createElement('div');
            whenTo.className = 'when-to-use';
            const label = document.createElement('span');
            label.className = 'label';
            label.textContent = 'When to use';
            whenTo.appendChild(label);
            const p = document.createElement('p');
            p.textContent = cmd.whenToUse;
            whenTo.appendChild(p);
            card.appendChild(whenTo);
        }

        this.renderEvidence(card, cmd);
        return card;
    }

    /**
     * Render sidebar navigation
     */
    renderSidebar() {
        const sidebarNav = document.getElementById(this.options.sidebarNavId);
        sidebarNav.innerHTML = '';

        if (this.data.categories.length === 1) {
            const category = this.data.categories[0];
            category.commands.forEach(cmd => {
                const link = document.createElement('a');
                link.href = `#cmd-${cmd.id}`;
                link.className = 'cat-link';
                link.setAttribute('data-cat', `cmd-${cmd.id}`);
                link.setAttribute('role', 'menuitem');
                link.textContent = cmd.title;
                link.addEventListener('click', () => this.selectCategory(`cmd-${cmd.id}`));
                sidebarNav.appendChild(link);
            });
            return;
        }

        this.data.categories.forEach(category => {
            const link = document.createElement('a');
            link.href = `#${category.id}`;
            link.className = 'cat-link';
            link.setAttribute('data-cat', category.id);
            link.setAttribute('role', 'menuitem');

            const icon = document.createElement('i');
            icon.className = category.icon;
            link.appendChild(icon);

            const span = document.createElement('span');
            span.textContent = category.title;
            link.appendChild(span);

            link.addEventListener('click', () => this.selectCategory(category.id));

            sidebarNav.appendChild(link);
        });
    }

    /**
     * Setup all event listeners
     */
    setupEventListeners() {
        // Render sidebar
        this.renderSidebar();

        // Search input
        const searchInput = document.getElementById(this.options.searchInputId);
        if (searchInput) {
            searchInput.addEventListener('input', (e) => this.handleSearch(e.target.value));
        }

        // Category menu search
        const catMenuSearch = document.getElementById(this.options.categoryMenuSearchId);
        if (catMenuSearch) {
            catMenuSearch.addEventListener('input', (e) => this.handleCategoryMenuSearch(e.target.value));
        }

        // Category menu trigger
        const trigger = document.getElementById(this.options.categoryMenuTriggerId);
        if (trigger) {
            trigger.addEventListener('click', () => this.toggleCategoryMenu());
        }

        // Category links click handler
        document.addEventListener('click', (e) => {
            if (e.target.closest('.cat-link')) {
                const catId = e.target.closest('.cat-link').getAttribute('data-cat');
                this.selectCategory(catId);
            }
        });
    }

    /**
     * Handle global search
     */
    handleSearch(query) {
        const cards = document.querySelectorAll('.command-card');
        const lowerQuery = query.toLowerCase();

        cards.forEach(card => {
            const text = card.innerText.toLowerCase();
            card.style.display = text.includes(lowerQuery) ? '' : 'none';
        });
    }

    /**
     * Handle category menu search
     */
    handleCategoryMenuSearch(query) {
        const links = document.querySelectorAll('.cat-link');
        const lowerQuery = query.toLowerCase();

        links.forEach(link => {
            const text = link.innerText.toLowerCase();
            link.hidden = !text.includes(lowerQuery);
        });
    }

    /**
     * Toggle category menu
     */
    toggleCategoryMenu() {
        const panel = document.getElementById(this.options.categoryMenuPanelId);
        const trigger = document.getElementById(this.options.categoryMenuTriggerId);

        if (panel.hidden) {
            panel.hidden = false;
            trigger.setAttribute('aria-expanded', 'true');
        } else {
            panel.hidden = true;
            trigger.setAttribute('aria-expanded', 'false');
        }
    }

    /**
     * Select and highlight a category
     */
    selectCategory(catId) {
        // Remove active class from all links
        document.querySelectorAll('.cat-link').forEach(link => {
            link.classList.remove('active');
        });

        const selectedLink = document.querySelector(`[data-cat="${catId}"]`);
        if (selectedLink) {
            selectedLink.classList.add('active');
        }

        const category = this.data.categories.find(c => c.id === catId);
        const current = document.getElementById(this.options.categoryMenuCurrentId);

        if (category) {
            if (current) {
                current.textContent = category.title;
            }
            const section = document.getElementById(catId);
            if (section) {
                section.scrollIntoView({ behavior: 'smooth' });
            }
        } else {
            const command = this.data.categories.reduce((found, cat) => found || cat.commands.find(cmd => `cmd-${cmd.id}` === catId), null);
            if (command) {
                if (current) {
                    current.textContent = command.title;
                }
                const commandEl = document.getElementById(catId);
                if (commandEl) {
                    commandEl.scrollIntoView({ behavior: 'smooth' });
                }
            }
        }

        // Close menu on mobile
        const panel = document.getElementById(this.options.categoryMenuPanelId);
        const trigger = document.getElementById(this.options.categoryMenuTriggerId);
        if (panel && !panel.hidden) {
            panel.hidden = true;
            trigger.setAttribute('aria-expanded', 'false');
        }
    }

    /**
     * Copy code to clipboard
     */
    async copyToClipboard(codeElement, button) {
        try {
            const text = codeElement.textContent;
            if (navigator.clipboard && window.isSecureContext) {
                await navigator.clipboard.writeText(text);
            } else {
                const ta = document.createElement('textarea');
                ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
                document.body.appendChild(ta); ta.select();
                const ok = document.execCommand('copy'); ta.remove();
                if (!ok) throw new Error('copy not supported');
            }

            this.addRecent(codeElement._cmd, text);
            button.classList.add('copied');
            button.textContent = 'Copied!';

            setTimeout(() => {
                button.classList.remove('copied');
                button.textContent = 'Copy';
            }, 2000);
        } catch (error) {
            console.error('Failed to copy:', error);
            button.textContent = 'Failed';
        }
    }

    /**
     * Toggle inline editing
     */
    toggleEdit(codeElement, button) {
        if (codeElement.contentEditable === 'true') {
            codeElement.contentEditable = 'false';
            button.classList.remove('active');
            button.textContent = 'Edit';
        } else {
            codeElement.contentEditable = 'true';
            codeElement.focus();
            button.classList.add('active');
            button.textContent = 'Done';
        }
    }

    /**
     * Update command count in hero section
     */
    updateCommandCount() {
        const count = this.data.categories.reduce((sum, cat) => sum + cat.commands.length, 0);
        const total = this.data.metadata.commandCount || count;

        // Update all command count displays
        const countElements = document.querySelectorAll('[data-command-count]');
        countElements.forEach(el => {
            el.textContent = total;
        });

    }

    /**
     * Utility: Escape HTML to prevent XSS
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

/**
 * Auto-initialize on page load
 */
document.addEventListener('DOMContentLoaded', () => {
    // Detect which data file to load based on current page
    const isGitPage = document.title.includes('Git');
    const dataUrl = document.body.dataset.source
        || (isGitPage
        ? 'assets/data/commands-git.json'
        : 'assets/data/commands-termux.json');

    const renderer = new ToolkitRenderer(dataUrl);
    window.toolkit = renderer;
    renderer.init();
});

if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(console.warn));
}

/* ---- Platform filter, favorites, recently copied ---- */
const store = {
    get(k, d) { try { return JSON.parse(localStorage.getItem('termkata:' + k)) ?? d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem('termkata:' + k, JSON.stringify(v)); } catch (e) { /* private mode */ } }
};
const LEVELS = { all: 'Any level', beginner: 'Beginner', intermediate: 'Intermediate', pro: 'Pro' };
const PLATFORMS = { all: 'All', termux: 'Termux', linux: 'Linux', macos: 'macOS', windows: 'Windows' };
Object.assign(ToolkitRenderer.prototype, {
    detectPlatform() {
        const ua = navigator.userAgent;
        return /Android/i.test(ua) ? 'termux' : /Win/i.test(ua) ? 'windows' : /Mac/i.test(ua) ? 'macos' : 'linux';
    },
    pick(cmd) {
        const p = this.platform;
        if (cmd.platforms && p && p !== 'all' && cmd.platforms[p]) return cmd.platforms[p];
        return cmd.command || cmd.code || '';
    },
    setupFeatures() {
        const main = document.getElementById(this.options.mainContentId);
        if (!main) return;
        const hasPlat = this.data.categories.some(c => c.commands.some(m => m.platforms));
        const os = new URLSearchParams(location.search).get('os');
        this._fromLink = !!(hasPlat && os && os !== 'all' && PLATFORMS[os]);
        this.platform = !hasPlat ? 'all' : this._fromLink ? os : store.get('platform', this.detectPlatform());
        const bar = document.createElement('div');
        bar.className = 'toolkit-bar';
        if (hasPlat) {
            Object.entries(PLATFORMS).forEach(([k, label]) => {
                const b = document.createElement('button');
                b.className = 'plat-btn'; b.dataset.plat = k; b.textContent = label;
                b.onclick = () => this.setPlatform(k);
                bar.appendChild(b);
            });
        }
        this.level = store.get('level', 'all');
        if (this.data.categories.some(c => c.commands.some(m => m.level))) {
            Object.entries(LEVELS).forEach(([k, label]) => {
                const b = document.createElement('button');
                b.className = 'lvl-btn'; b.dataset.lvl = k; b.textContent = label;
                b.onclick = () => this.setLevel(k);
                bar.appendChild(b);
            });
        }
        [['fav', '★ Favorites'], ['recent', '🕘 Recent']].forEach(([k, label]) => {
            const b = document.createElement('button');
            b.className = 'panel-btn'; b.dataset.panel = k; b.textContent = label;
            b.onclick = () => this.togglePanel(k);
            bar.appendChild(b);
        });
        const pb = document.createElement('button');
        pb.className = 'panel-btn print-btn'; pb.textContent = '🖨 Print sheet'; pb.onclick = () => this.printSheet();
        bar.appendChild(pb);
        this.panel = document.createElement('div');
        this.panel.className = 'toolkit-panel'; this.panel.hidden = true;
        main.parentNode.insertBefore(bar, main); main.parentNode.insertBefore(this.panel, main);
        document.addEventListener('keydown', e => {
            const si = document.getElementById(this.options.searchInputId);
            if (e.key === '/' && si && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); si.focus(); }
        });
        this.setPlatform(this.platform);
        this.setLevel(this.level);
        document.dispatchEvent(new CustomEvent('toolkit:ready'));
    },
    setPlatform(p) {
        this.platform = p; store.set('platform', p);
        document.querySelectorAll('.plat-btn').forEach(b => b.classList.toggle('active', b.dataset.plat === p));
        document.querySelectorAll('.command-card').forEach(card => {
            const cmd = card._cmd; if (!cmd) return;
            const code = card.querySelector('code');
            if (!code.isContentEditable) code.textContent = this.pick(cmd);
            card.classList.toggle('plat-hidden', !!(cmd.platforms && p !== 'all' && !cmd.platforms[p]));
        });
        document.querySelectorAll('#' + this.options.mainContentId + ' section').forEach(sec => {
            const cards = sec.querySelectorAll('.command-card');
            if (cards.length) sec.classList.toggle('plat-hidden', ![...cards].some(c => !c.classList.contains('plat-hidden')));
        });
    },
    paintFav(cmd, btn) {
        const on = store.get('favs', []).includes(cmd.id);
        btn.textContent = on ? '★' : '☆'; btn.classList.toggle('active', on);
    },
    toggleFav(cmd, btn) {
        let f = store.get('favs', []);
        f = f.includes(cmd.id) ? f.filter(x => x !== cmd.id) : [cmd.id, ...f];
        store.set('favs', f); this.paintFav(cmd, btn);
        if (this.panelKind === 'fav') this.togglePanel('fav', true);
    },
    addRecent(cmd, text) {
        if (!cmd) return;
        const r = store.get('recent', []).filter(x => x.id !== cmd.id);
        r.unshift({ id: cmd.id, title: cmd.title, text }); store.set('recent', r.slice(0, 15));
    },
    togglePanel(kind, keepOpen) {
        if (!keepOpen && this.panelKind === kind && !this.panel.hidden) { this.panel.hidden = true; return; }
        this.panelKind = kind; this.panel.hidden = false; this.panel.textContent = '';
        let items;
        if (kind === 'fav') {
            const all = this.data.categories.flatMap(c => c.commands);
            items = store.get('favs', []).map(id => all.find(m => m.id === id)).filter(Boolean)
                .map(m => ({ id: m.id, title: m.title, text: this.pick(m), isDanger: !!m.isDanger }));
        } else items = store.get('recent', []);
        const h = document.createElement('h3');
        h.textContent = kind === 'fav' ? 'Favorites' : 'Recently copied'; this.panel.appendChild(h);
        if (!items.length) { const p = document.createElement('p'); p.textContent = kind === 'fav' ? 'Tap ☆ on any command to save it here.' : 'Commands you copy will show up here.'; this.panel.appendChild(p); }
        items.forEach(it => {
            const row = document.createElement('div'); row.className = 'panel-row';
            const t = document.createElement('a'); t.href = '#cmd-' + it.id; t.textContent = it.title;
            const c = document.createElement('code'); c.textContent = it.text;
            const b = document.createElement('button'); b.textContent = 'Copy';
            b.onclick = () => navigator.clipboard.writeText(it.text).then(() => { b.textContent = 'Copied!'; setTimeout(() => b.textContent = 'Copy', 1500); }).catch(() => {});
            row.append(t, c, b); this.panel.appendChild(row);
        });
        if (kind === 'fav' && items.length) {
            const row = document.createElement('div'); row.className = 'panel-actions';
            const cp = document.createElement('button'); cp.textContent = 'Copy all as script';
            cp.onclick = () => navigator.clipboard.writeText(this.buildScript(items)).then(() => { cp.textContent = 'Copied!'; setTimeout(() => cp.textContent = 'Copy all as script', 1500); }).catch(() => {});
            const dl = document.createElement('button'); dl.textContent = 'Download script';
            dl.onclick = () => this.downloadScript(items);
            row.append(cp, dl); this.panel.appendChild(row);
        }
        if (kind === 'recent' && items.length) {
            const x = document.createElement('button'); x.textContent = 'Clear';
            x.onclick = () => { store.set('recent', []); this.togglePanel('recent', true); }; this.panel.appendChild(x);
        }
    }
});

Object.assign(ToolkitRenderer.prototype, {
    setPlatform(p) {
        this.platform = p;
        if (this._fromLink) this._fromLink = false; else store.set('platform', p);
        document.querySelectorAll('.plat-btn').forEach(b => b.classList.toggle('active', b.dataset.plat === p));
        document.querySelectorAll('.command-card').forEach(card => {
            const code = card.querySelector('code');
            if (card._cmd && !code.isContentEditable) code.textContent = this.pick(card._cmd);
            const cb = card.querySelector('.code-block'); if (cb) cb.dataset.size = this.sizeFor(code.textContent);
        });
        this.applyFilters();
        document.querySelectorAll('.command-card').forEach(c => c._cmd && this.renderEvidence(c, c._cmd));
    },
    setLevel(l) {
        this.level = l; store.set('level', l);
        document.querySelectorAll('.lvl-btn').forEach(b => b.classList.toggle('active', b.dataset.lvl === l));
        this.applyFilters();
    },
    applyFilters() {
        const p = this.platform || 'all', l = this.level || 'all';
        document.querySelectorAll('.command-card').forEach(card => {
            const m = card._cmd; if (!m) return;
            const noPlat = !!(m.platforms && p !== 'all' && !m.platforms[p]);
            const noLvl = !!(m.level && l !== 'all' && m.level !== l);
            card.classList.toggle('plat-hidden', noPlat || noLvl);
        });
        document.querySelectorAll('#' + this.options.mainContentId + ' section').forEach(sec => {
            const cards = sec.querySelectorAll('.command-card');
            if (cards.length) sec.classList.toggle('plat-hidden', ![...cards].some(c => !c.classList.contains('plat-hidden')));
        });
    },
    buildScript(items, platform) {
        const win = (platform || this.platform) === 'windows';
        const out = win
            ? ['# TermKata — favorites script (PowerShell)', '# Review every line before running. Dangerous commands are commented out.', '']
            : ['#!/usr/bin/env bash', '# TermKata — favorites script', '# Review every line before running. Dangerous commands are commented out.', ''];
        items.forEach(it => {
            out.push('# ' + it.title);
            it.text.split('\n').forEach(line => out.push(it.isDanger && line.trim() ? '# [DISABLED - dangerous] ' + line : line));
            out.push('');
        });
        return out.join('\n');
    },
    downloadScript(items) {
        const win = this.platform === 'windows';
        const a = document.createElement('a');
        a.href = URL.createObjectURL(new Blob([this.buildScript(items)], { type: 'text/plain' }));
        a.download = win ? 'termkata-favorites.ps1' : 'termkata-favorites.sh';
        document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    }
});

Object.assign(ToolkitRenderer.prototype, {
    sizeFor(text) {
        const lines = text.split('\n'), longest = Math.max(...lines.map(l => l.length));
        if (lines.length === 1 && longest <= 32) return 'sm';
        if (lines.length <= 2 && longest <= 60) return 'md';
        return lines.length >= 4 ? 'xl' : 'lg';
    },
    printSheet() {
        const cards = [...document.querySelectorAll('.command-card')].filter(c => c._cmd && c.offsetParent !== null);
        const el = document.createElement('div'); el.id = 'printSheet';
        const h = document.createElement('h1'); h.textContent = (this.data.metadata && this.data.metadata.title) || 'Command cheat-sheet'; el.appendChild(h);
        const meta = document.createElement('div'); meta.className = 'ps-meta';
        meta.textContent = `Platform: ${PLATFORMS[this.platform] || 'All'} · Level: ${LEVELS[this.level] || 'Any'} · ${cards.length} commands · ${new Date().toISOString().slice(0, 10)}`;
        el.appendChild(meta);
        let cols = null, last = null;
        cards.forEach(card => {
            const sec = card.closest('section'), title = sec && sec.querySelector('h2, h1') ? sec.querySelector('h2, h1').textContent.trim() : 'Commands';
            if (title !== last) { last = title; const h2 = document.createElement('h2'); h2.textContent = title; el.appendChild(h2); cols = document.createElement('div'); cols.className = 'ps-cols'; el.appendChild(cols); }
            const m = card._cmd, it = document.createElement('div'); it.className = 'ps-item';
            const b = document.createElement('b'); b.textContent = (m.isDanger ? '⚠ ' : '') + m.title;
            const pre = document.createElement('pre'); pre.textContent = this.pick(m);
            it.append(b, pre); cols.appendChild(it);
        });
        document.body.appendChild(el); document.body.classList.add('printing');
        const done = () => { document.body.classList.remove('printing'); el.remove(); window.removeEventListener('afterprint', done); };
        window.addEventListener('afterprint', done); window.print();
    }
});

Object.assign(ToolkitRenderer.prototype, {
    toast(msg) {
        let t = document.querySelector('.toolkit-toast');
        if (!t) { t = document.createElement('div'); t.className = 'toolkit-toast'; t.setAttribute('role', 'status'); t.setAttribute('aria-live', 'polite'); document.body.appendChild(t); }
        t.textContent = msg; t.classList.add('show'); clearTimeout(this._tt); this._tt = setTimeout(() => t.classList.remove('show'), 2200);
    },
    async copyText(text) {
        try { if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(text); return true; } } catch (e) { /* fall through */ }
        try {
            const ta = document.createElement('textarea'); ta.value = text; ta.style.cssText = 'position:fixed;opacity:0';
            document.body.appendChild(ta); ta.select(); const ok = document.execCommand('copy'); ta.remove(); return ok;
        } catch (e) { return false; }
    },
    shareUrl(cmd) {
        const u = new URL(location.href); u.search = ''; u.hash = 'cmd-' + cmd.id;
        if (cmd.platforms && this.platform && this.platform !== 'all') u.searchParams.set('os', this.platform);
        return u.toString();
    },
    async shareCmd(cmd) {
        const url = this.shareUrl(cmd), touch = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;
        if (touch && navigator.share) {
            try { await navigator.share({ title: cmd.title, text: cmd.title + ' — TermKata', url }); return; }
            catch (e) { if (e && e.name === 'AbortError') return; }
        }
        this.toast((await this.copyText(url)) ? 'Link copied' : 'Copy failed: ' + url);
    },
    gotoHash() {
        if (location.hash.length < 2) return;
        let t; try { t = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) { return; }
        if (!t) return;
        if (t.classList.contains('plat-hidden')) { this.setLevel('all'); if (t.classList.contains('plat-hidden')) this.setPlatform('all'); }
        t.scrollIntoView({ block: 'center' });
        t.classList.remove('flash'); void t.offsetWidth; t.classList.add('flash'); setTimeout(() => t.classList.remove('flash'), 2200);
    }
});

/* ---- Verification evidence: badge + "what you'll see", driven by assets/data/verification.json ---- */
const REASONS = { 'needs-the-network': 'it needs internet', 'needs-your-own-input': 'it needs your own values', 'changes-the-system': 'it changes the system', 'needs-a-mobile-toolchain': 'it needs the Android or iOS toolchain', 'interactive-or-long-running': 'it is interactive or long-running', 'needs-a-cloud-account': 'it needs a cloud account', 'needs-docker': 'it needs Docker', 'needs-a-cluster': 'it needs a Kubernetes cluster', 'needs-an-engine-or-gui': 'it needs a game engine or GUI app', 'needs-a-database-server': 'it needs a database server', 'needs-a-device-or-root': 'it needs a device or root access', 'needs-termux': 'it needs Termux', 'needs-a-python-package': 'it needs a large Python package', 'the tool is not installed on this runner': 'the tool is not installed on the test machine' };
const PLATNAME = { termux: 'Termux', linux: 'Linux', macos: 'macOS', windows: 'Windows' };
const fmtDate = (d) => { try { return new Date(d + 'T00:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }); } catch (e) { return d; } };
Object.assign(ToolkitRenderer.prototype, {
    loadVerification() {
        const base = (location.pathname.indexOf('/commands/') !== -1) ? '../' : '';
        fetch(base + 'assets/data/verification.json').then(r => r.ok ? r.json() : null).then(j => {
            if (!j) return; this.verify = j.commands || {}; this.verifyMeta = j;
            document.querySelectorAll('.command-card').forEach(c => c._cmd && this.renderEvidence(c, c._cmd));
        }).catch(() => { /* offline or missing: cards simply show no badge */ });
    },
    evidenceFor(cmd) {
        const recs = this.verify && this.verify[cmd.id]; if (!recs) return null;
        const p = !this.platform || this.platform === 'all' ? (cmd.platforms ? Object.keys(cmd.platforms)[0] : 'linux') : this.platform;
        let r = recs[p], via = p, same = '';
        if (p === 'termux' && (!r || r.tier !== 'ran') && recs.linux && recs.linux.tier === 'ran' && cmd.platforms && cmd.platforms.termux === cmd.platforms.linux) { r = recs.linux; via = 'linux'; same = 'termux'; }
        return { p, via, same, r };
    },
    renderEvidence(card, cmd) {
        const row = card.querySelector('.verify-row'), see = card.querySelector('.see-box'); if (!row || !see) return;
        const ev = this.evidenceFor(cmd); row.textContent = ''; row.className = 'verify-row';
        let out = '';
        if (ev) {
            const r = ev.r, name = PLATNAME[ev.via] || ev.via, b = document.createElement('span'); b.className = 'verify-badge';
            if (!r) { b.classList.add('none'); b.textContent = `○ Not yet checked on ${PLATNAME[ev.p] || ev.p}`; }
            else if (r.tier === 'ran') { b.classList.add('ran'); b.textContent = `✓ Ran on ${name}${ev.same ? ' (same command on Termux)' : ''} · ${fmtDate(r.date)}`; b.title = [r.tool, r.note].filter(Boolean).join(' · '); out = r.output || ''; }
            else if (r.tier === 'keys') { b.classList.add('none'); b.textContent = 'Keyboard shortcut, not a shell command'; }
            else { b.classList.add('syntax'); b.textContent = `◐ Syntax-checked on ${name}, not run${REASONS[r.reason] ? ': ' + REASONS[r.reason] : ''} · ${fmtDate(r.date)}`; }
            const a = document.createElement('a'); a.href = (location.pathname.indexOf('/commands/') !== -1 ? '../' : '') + 'verification.html'; a.textContent = 'How we verify'; a.className = 'verify-link';
            row.append(b, a);
        }
        // "What you'll see": written text first, then the real captured output (only for the platform it was run on)
        see.textContent = '';
        const label = document.createElement('span'); label.className = 'label'; label.textContent = "What you'll see"; see.appendChild(label);
        let any = false;
        if (cmd.whatYoullSee) { const p = document.createElement('p'); p.textContent = cmd.whatYoullSee; see.appendChild(p); any = true; }
        if (out) { const pre = document.createElement('pre'); pre.className = 'see-out'; pre.textContent = out; const cap = document.createElement('small'); cap.textContent = 'Real output from a test run (example files, so your output will differ).'; see.append(pre, cap); any = true; }
        else if (ev && ev.r && ev.r.tier === 'ran' && !cmd.whatYoullSee) { const p = document.createElement('p'); p.textContent = 'It prints nothing when it works.'; see.appendChild(p); any = true; }
        see.hidden = !any;
    }
});
