#!/usr/bin/env python3
"""Adds `platforms` variants to commands-termux.json and commands-git.json (idempotent).
Unix (termux/linux/macos) default to the existing code; tables below give overrides and Windows PowerShell."""
import json, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / 'assets/data'
TONLY = {'setup-storage','termux-info','termux-share','termux-battery','grant-storage-permission','grant-termux-storage-access',
         'show-termux-environment-info','set-termux-as-acode-terminal','install-termux','install-acode-editor'}
def pk(upd=None, **k): return k
APT = lambda s: 'sudo apt install ' + s + ' -y'
# id -> {platform: code}; applied on top of the unix default
OV = {
 'pkg-update': dict(l='sudo apt update && sudo apt upgrade -y', m='brew update && brew upgrade', w='winget upgrade --all'),
 'install-toolkit': dict(l=APT('git nodejs python3 openssh-client curl wget nano zip unzip'), m='brew install git node python curl wget nano zip unzip', w='winget install Git.Git OpenJS.NodeJS Python.Python.3.12 cURL.cURL'),
 'pkg-install': dict(l=APT('package-name'), m='brew install package-name', w='winget install package-name'),
 'pkg-uninstall': dict(l='sudo apt remove package-name', m='brew uninstall package-name', w='winget uninstall package-name'),
 'pkg-search': dict(l='apt search keyword', m='brew search keyword', w='winget search keyword'),
 'list-installed': dict(l='apt list --installed', m='brew list', w='winget list'),
 'create-workspace': dict(w='mkdir ~\\dev\\projects -Force; cd ~\\dev\\projects'),
 'cd-home': dict(w='cd ~'), 'pwd': dict(w='pwd'),
 'ls-detailed': dict(w='Get-ChildItem -Force'),
 'mkdir-nested': dict(w='New-Item -ItemType Directory -Force my-app\\src,my-app\\public,my-app\\config,my-app\\tests,my-app\\scripts'),
 'rm-rf': dict(w='Remove-Item -Recurse -Force folder-name'),
 'touch': dict(w='New-Item index.html, style.css, app.js'),
 'echo-create': dict(w='Set-Content app.js "console.log(\'Hello World\')"'),
 'cp': dict(w='Copy-Item source.js destination.js'), 'mv': dict(w='Move-Item old-name.js new-name.js'),
 'rm': dict(w='Remove-Item filename.js'), 'cat': dict(w='Get-Content filename.js'),
 'head': dict(w='Get-Content server.js -TotalCount 20'), 'tail': dict(w='Get-Content app.log -Tail 50'),
 'grep': dict(w='Select-String -Path .\\src -Pattern TODO -Recurse'),
 'df-storage': dict(w='Get-PSDrive -PSProvider FileSystem'),
 'du-folder-size': dict(w='"{0:N1} MB" -f ((Get-ChildItem folder-name -Recurse -File | Measure-Object Length -Sum).Sum/1MB)'),
 'find-file': dict(w='Get-ChildItem -Recurse -Filter *.js'), 'which-command': dict(w='Get-Command node'),
 'ps-processes': dict(w='Get-Process'), 'kill-process': dict(w='Stop-Process -Id PID'), 'kill-process-force': dict(w='Stop-Process -Id PID -Force'),
 'top': dict(w='Get-Process | Sort-Object CPU -Descending | Select-Object -First 15'),
 'ping': dict(w='ping -n 4 google.com'), 'curl-head': dict(w='curl.exe -I https://example.com'),
 'download-file': dict(m='curl -O https://example.com/file.zip', w='Invoke-WebRequest https://example.com/file.zip -OutFile file.zip'),
 'download-custom-name': dict(m='curl -o backup.zip https://example.com/file.zip', w='Invoke-WebRequest https://example.com/file.zip -OutFile backup.zip'),
 'zip-folder': dict(w='Compress-Archive project-folder backup.zip'), 'unzip-file': dict(w='Expand-Archive backup.zip'),
 'tar-create': dict(w='tar -czvf backup.tar.gz project-folder'), 'tar-extract': dict(w='tar -xzvf backup.tar.gz'),
 'show-environment-vars': dict(w='Get-ChildItem Env:'),
 'edit-bashrc': dict(m='nano ~/.zshrc', w='notepad $PROFILE'), 'reload-bashrc': dict(m='source ~/.zshrc', w='. $PROFILE'),
 'create-alias': dict(m='echo "alias ll=\'ls -lah\'" >> ~/.zshrc', w='Add-Content $PROFILE "function ll { Get-ChildItem -Force }"'),
 'termux-open': dict(l='xdg-open filename.pdf', m='open filename.pdf', w='Invoke-Item filename.pdf'),
 'termux-clipboard-get': dict(l='xclip -o -selection clipboard', m='pbpaste', w='Get-Clipboard'),
 'termux-clipboard-set': dict(l='echo "Hello World" | xclip -selection clipboard', m='echo "Hello World" | pbcopy', w='Set-Clipboard "Hello World"'),
 'wc': dict(w='(Get-Content filename.js).Count'),
 # ---- git-only ids
 'update-termux-packages': dict(l='sudo apt update && sudo apt upgrade -y', m='brew update && brew upgrade', w='winget upgrade --all'),
 'install-the-full-dev-toolkit': None, 'install-a-package': None, 'remove-a-package': None, 'search-for-a-package': None,
 'list-all-installed-packages': None, 'create-your-dev-workspace': None, 'create-nested-project-structure': None,
 'install-git-in-termux': dict(l=APT('git'), m='brew install git', w='winget install Git.Git'),
 'install-essential-tools': dict(l=APT('openssh-client curl wget nano'), m='brew install curl wget nano', w='winget install cURL.cURL'),
 'install-node-js-optional': dict(l=APT('nodejs'), m='brew install node', w='winget install OpenJS.NodeJS.LTS'),
 'install-python-optional': dict(l=APT('python3'), m='brew install python', w='winget install Python.Python.3.12'),
 'create-a-projects-folder': dict(l='mkdir -p ~/projects && cd ~/projects', m='mkdir -p ~/projects && cd ~/projects', w='mkdir ~\\projects -Force; cd ~\\projects'),
 'set-default-text-editor': dict(w='git config --global core.editor notepad'), 'set-nano-as-default-editor': dict(w='git config --global core.editor notepad'),
 'enable-credential-caching': dict(t='git config --global credential.helper "cache --timeout=3600"', l='git config --global credential.helper "cache --timeout=3600"', m='git config --global credential.helper osxkeychain', w='git config --global credential.helper manager'),
 'display-your-public-ssh-key': dict(w='Get-Content $env:USERPROFILE\\.ssh\\id_ed25519.pub'),
 'display-your-public-key': dict(w='Get-Content $env:USERPROFILE\\.ssh\\id_ed25519.pub'),
 'start-ssh-agent': dict(w='Start-Service ssh-agent; ssh-add $env:USERPROFILE\\.ssh\\id_ed25519'),
 'auto-start-ssh-agent': dict(w='Get-Service ssh-agent | Set-Service -StartupType Automatic'),
 'fix-ssh-permissions': dict(w='icacls "$env:USERPROFILE\\.ssh\\id_ed25519" /inheritance:r /grant:r "$env:USERNAME:R"'),
 'global-gitignore': dict(w='git config --global core.excludesFile "$HOME/.gitignore_global"'),
}
for a, b in [('install-the-full-dev-toolkit','install-toolkit'),('install-a-package','pkg-install'),('remove-a-package','pkg-uninstall'),
             ('search-for-a-package','pkg-search'),('list-all-installed-packages','list-installed'),
             ('create-your-dev-workspace','create-workspace'),('create-nested-project-structure','mkdir-nested')]: OV[a] = OV[b]
NEW_GIT = [dict(id='git-line-endings', title='Set line endings', code='git config --global core.autocrlf input', description='Stops CRLF/LF noise when a repo is shared between Windows and Unix machines.', howToUse='Run once per machine.', whenToUse='Every file shows as changed after switching OS.', tip='💡 Windows uses true (CRLF in checkout, LF in repo); everyone else uses input.', platforms={'termux':'git config --global core.autocrlf input','linux':'git config --global core.autocrlf input','macos':'git config --global core.autocrlf input','windows':'git config --global core.autocrlf true'}),
 dict(id='git-filemode-off', title='Ignore file-mode changes on shared storage', code='git config core.fileMode false', description='Android shared storage cannot hold Unix permissions, so every file looks modified.', howToUse='Run inside the repo.', whenToUse='git status lists files you did not touch (repos under ~/storage).', tip='💡 Only for repos on phone shared storage.', platforms={'termux':'git config core.fileMode false'})]
for name in ('termux', 'git'):
    p = D / f'commands-{name}.json'; d = json.loads(p.read_text()); n = 0
    if name == 'git' and not any(m['id'] == 'git-line-endings' for m in d['categories'][0]['commands']): d['categories'][0]['commands'] += NEW_GIT
    for c in d['categories']:
        for m in c['commands']:
            if m.get('platforms') or (name == 'git' and m['id'] not in OV and m['id'] not in TONLY): continue
            if m['id'] in TONLY: m['platforms'] = {'termux': m['code']}; n += 1; continue
            base = m['code']; v = {x: base for x in ('termux', 'linux', 'macos')}
            for k, val in (OV.get(m['id']) or {}).items(): v[{'t':'termux','l':'linux','m':'macos','w':'windows'}[k]] = val
            if 'macos' not in (OV.get(m['id']) or {}) and '~/.bashrc' in base: v['macos'] = base.replace('~/.bashrc', '~/.zshrc')
            if m['id'] in OV and 'w' not in OV[m['id']] and name == 'termux': pass
            m['platforms'] = v; n += 1
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False)); print(name, 'variants added to', n)
