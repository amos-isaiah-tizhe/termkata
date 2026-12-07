#!/usr/bin/env python3
"""Source of truth for assets/data/commands-desktop.json. Run: python3 tools/build_desktop_json.py
Code keys: t=termux l=linux m=macos w=windows u=termux+linux+macos a=all four."""
import json, pathlib
HOW = "Choose your platform in the filter bar, copy the line, and paste it into your terminal."
def C(i, t, when, code, tip, danger=False):
    if isinstance(code, str): code = {'a': code}
    p = {}
    for k, v in code.items():
        for x in {'u': 'tlm', 'a': 'tlmw'}.get(k, k):
            plat = {'t':'termux','l':'linux','m':'macos','w':'windows'}[x]
            p[plat] = v.replace(' && ', '; ') if (plat == 'windows' and k == 'a') else v
    c = dict(id=i, title=t, code=p.get('linux') or next(iter(p.values())), platforms=p, description=when, howToUse=HOW, whenToUse=when, tip="💡 " + tip)
    if danger: c['isDanger'] = True
    return c
G = lambda i, t, d, cmds: dict(id='cat-' + i, title=t, icon='fa-solid fa-terminal', description=d, commands=cmds)
cats = [
G('env', 'Environment & Packages', 'Install and verify dev tools on every platform.', [
 C('install-core', 'Install Git, Node.js and Python', 'Setting up a new phone or laptop.', {'t': 'pkg install git nodejs python -y', 'l': 'sudo apt install git nodejs python3 -y', 'm': 'brew install git node python', 'w': 'winget install Git.Git OpenJS.NodeJS Python.Python.3.12'}, 'Never use sudo inside Termux.'),
 C('update-all', 'Update all packages', 'Keep tools current and secure.', {'t': 'pkg update && pkg upgrade -y', 'l': 'sudo apt update && sudo apt upgrade -y', 'm': 'brew update && brew upgrade', 'w': 'winget upgrade --all'}, 'Fedora: sudo dnf upgrade. Arch: sudo pacman -Syu.'),
 C('check-versions', 'Check tool versions', 'After setup, or when a build says a tool is missing.', {'u': 'git --version && node -v && python3 --version', 'w': 'git --version; node -v; python --version'}, 'Reopen the terminal if a new tool is not found.'),
 C('nvm', 'Install Node with nvm', 'Projects that need different Node versions.', {'u': 'curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash && nvm install --lts', 'w': 'winget install CoreyButler.NVMforWindows'}, 'Read any script before piping it to bash.'),
 C('venv', 'Create a Python virtual environment', 'Start of every Python project.', {'u': 'python3 -m venv .venv && source .venv/bin/activate', 'w': 'python -m venv .venv; .venv\\Scripts\\Activate.ps1'}, 'Add .venv/ to .gitignore.'),
 C('which-cmd', 'Find where a command lives', 'Debugging PATH problems.', {'u': 'which node', 'w': 'Get-Command node'}, 'Use type -a node to see every match.'),
]),
G('ssh', 'SSH & Git Auth', 'Keys and identity for GitHub and servers.', [
 C('ssh-keygen', 'Generate an SSH key', 'Before your first push over SSH.', 'ssh-keygen -t ed25519 -C "you@example.com"', 'Add the .pub file to GitHub, then test: ssh -T git@github.com.'),
 C('git-identity', 'Set Git name and email', 'Once per machine.', 'git config --global user.name "Your Name" && git config --global user.email "you@example.com"', 'On PowerShell replace && with ;'),
 C('ssh-agent', 'Load your key into ssh-agent', 'Avoid typing the passphrase repeatedly.', {'u': 'eval "$(ssh-agent -s)" && ssh-add ~/.ssh/id_ed25519', 'w': 'Start-Service ssh-agent; ssh-add $env:USERPROFILE\\.ssh\\id_ed25519'}, 'On Windows run PowerShell as admin once to enable the service.'),
]),
G('net', 'Dev Servers & Network', 'Serve, inspect and debug locally.', [
 C('http-server', 'Serve this folder over HTTP', 'Previewing a static site.', {'u': 'python3 -m http.server 8000', 'w': 'python -m http.server 8000'}, 'Open http://YOUR-IP:8000 from another device on the same Wi-Fi.'),
 C('local-ip', 'Find your local IP', 'Testing on another device.', {'t': 'ip addr | grep inet', 'l': 'ip addr | grep inet', 'm': 'ipconfig getifaddr en0', 'w': 'ipconfig'}, 'Look for 192.168.x.x or 10.x.x.x.'),
 C('port-in-use', 'Find what is using a port', 'Error: address already in use.', {'u': 'lsof -i :3000', 'w': 'netstat -ano | findstr :3000'}, 'Then stop it: kill PID (Windows: taskkill /PID PID /F).'),
 C('curl-json', 'POST JSON with curl', 'Debugging an API.', {'u': 'curl -s -H "Content-Type: application/json" -d \'{"name":"test"}\' https://api.example.com/items', 'w': 'Invoke-RestMethod -Method Post -Uri https://api.example.com/items -ContentType application/json -Body \'{"name":"test"}\''}, 'Add -i to curl to see headers.'),
 C('public-ip', 'Show your public IP', 'Checking VPN or network.', {'u': 'curl -s ifconfig.me', 'w': '(Invoke-RestMethod ifconfig.me)'}, 'Contacts an external service.'),
 C('dns-check', 'Check DNS for a domain', 'Domain not resolving.', {'u': 'nslookup example.com', 'w': 'Resolve-DnsName example.com'}, 'Try dig +short example.com when installed.'),
]),
G('docker', 'Docker', 'Containers for repeatable dev environments (not supported natively in Termux).', [
 C('docker-run', 'Run a container', 'Try a tool without installing it.', {'l': 'docker run --rm -it ubuntu bash', 'm': 'docker run --rm -it ubuntu bash', 'w': 'docker run --rm -it ubuntu bash'}, 'Termux: use proot-distro instead.'),
 C('docker-ps', 'List containers', 'See what is running.', {'l': 'docker ps -a', 'm': 'docker ps -a', 'w': 'docker ps -a'}, 'Drop -a to show only running ones.'),
 C('docker-compose', 'Start a compose project', 'Run an app with its database.', {'l': 'docker compose up -d --build', 'm': 'docker compose up -d --build', 'w': 'docker compose up -d --build'}, 'Stop with docker compose down.'),
 C('docker-logs', 'Follow container logs', 'Debugging a running service.', {'l': 'docker logs -f --tail 100 NAME', 'm': 'docker logs -f --tail 100 NAME', 'w': 'docker logs -f --tail 100 NAME'}, 'Get NAME from docker ps.'),
 C('docker-prune', 'Delete unused Docker data', 'Disk is full.', {'l': 'docker system prune -a', 'm': 'docker system prune -a', 'w': 'docker system prune -a'}, 'Removes unused images and stopped containers.', True),
]),
G('pkgmgr', 'npm & pip', 'JavaScript and Python package basics.', [
 C('npm-init', 'Start a Node project', 'New JavaScript project.', 'npm init -y', 'Then npm install express etc.'),
 C('npm-ci', 'Clean install from lockfile', 'CI or fixing weird dependency state.', 'npm ci', 'Deletes node_modules first and follows package-lock.json.'),
 C('npm-outdated', 'See outdated packages', 'Before upgrading.', 'npm outdated', 'Upgrade one with npm install pkg@latest.'),
 C('npm-audit', 'Audit dependencies', 'Check for known vulnerabilities.', 'npm audit', 'npm audit fix applies safe fixes.'),
 C('pip-install-req', 'Install Python requirements', 'Setting up a Python project.', {'u': 'pip install -r requirements.txt', 'w': 'pip install -r requirements.txt'}, 'Activate your venv first.'),
 C('pip-freeze', 'Save installed Python packages', 'Share your environment.', 'pip freeze > requirements.txt', 'Review the file before committing.'),
]),
G('vim', 'Vim & Nano', 'Edit files in the terminal.', [
 C('nano-save', 'Nano: save and exit', 'Editing a file with nano.', 'Ctrl+O, Enter, Ctrl+X', 'Termux: install with pkg install nano.'),
 C('vim-save', 'Vim: save and quit', 'Stuck inside vim.', 'Esc, then :wq', ':q! quits without saving.'),
 C('vim-search', 'Vim: search and replace', 'Rename text in a file.', ':%s/old/new/g', 'Add c at the end to confirm each change.'),
 C('vim-open', 'Open a file at a line', 'Jump to an error.', 'vim +42 app.js', 'nano +42 app.js works too.'),
]),
G('tmux', 'tmux', 'Keep sessions alive and split your screen.', [
 C('tmux-new', 'Start a named session', 'Long-running work.', {'t': 'pkg install tmux -y && tmux new -s dev', 'l': 'tmux new -s dev', 'm': 'brew install tmux && tmux new -s dev'}, 'Not available natively on Windows; use WSL.'),
 C('tmux-detach', 'Detach and reattach', 'Leave a job running.', {'u': 'Ctrl+B then D   |   tmux attach -t dev'}, 'List sessions with tmux ls.'),
 C('tmux-split', 'Split the window', 'Run a server and a shell together.', {'u': 'Ctrl+B then %  (vertical)   |   Ctrl+B then "  (horizontal)'}, 'Switch panes with Ctrl+B then arrow keys.'),
 C('tmux-kill', 'Kill a session', 'Clean up.', {'u': 'tmux kill-session -t dev'}, 'tmux kill-server stops all sessions.', True),
]),
G('linux', 'Linux Basics', 'Everyday shell commands (Termux, Linux, macOS).', [
 C('find-files', 'Find files by name', 'Locate a file.', {'u': 'find . -name "*.js" -not -path "./node_modules/*"', 'w': 'Get-ChildItem -Recurse -Filter *.js'}, 'Fast text search: grep -rn "text" .'),
 C('grep-text', 'Search inside files', 'Find where something is used.', {'u': 'grep -rn "TODO" .', 'w': 'Select-String -Path . -Pattern TODO -Recurse'}, 'Use rg for faster searching if installed.'),
 C('chmod-x', 'Make a script executable', 'Permission denied on a script.', {'u': 'chmod +x script.sh && ./script.sh'}, 'Windows does not need this.'),
 C('disk-usage', 'See what uses disk space', 'Storage is full.', {'u': 'du -sh * | sort -h', 'w': 'Get-ChildItem | ForEach-Object { "{0:N1} MB {1}" -f ((Get-ChildItem $_ -Recurse -File -EA 0 | Measure-Object Length -Sum).Sum/1MB), $_.Name }'}, 'node_modules is usually the culprit.'),
 C('proc-list', 'List and stop processes', 'Something is hanging.', {'u': 'ps aux | grep node', 'w': 'Get-Process node'}, 'Stop with kill PID / Stop-Process -Id PID.'),
 C('tail-log', 'Follow a log file', 'Watching live output.', {'u': 'tail -f app.log', 'w': 'Get-Content app.log -Wait -Tail 50'}, 'Ctrl+C to stop.'),
 C('rm-folder', 'Delete a folder recursively', 'Remove a project or cache.', {'u': 'rm -rf FOLDER', 'w': 'Remove-Item -Recurse -Force FOLDER'}, 'Double-check the path. This cannot be undone.', True),
]),
G('ps', 'Windows PowerShell Equivalents', 'Map familiar Linux commands to PowerShell.', [
 C('ps-ls', 'ls / cat / cp / mv / rm', 'Moving from Linux to Windows.', {'w': 'Get-ChildItem; Get-Content f; Copy-Item a b; Move-Item a b; Remove-Item f'}, 'PowerShell also accepts ls, cat, cp, mv, rm as aliases.'),
 C('ps-env', 'Set and read env vars', 'Configuring a tool.', {'w': '$env:API_KEY="abc"; $env:API_KEY'}, 'Permanent: setx API_KEY abc (restart terminal).'),
 C('ps-policy', 'Allow local scripts', 'Running .ps1 is blocked.', {'w': 'Set-ExecutionPolicy -Scope CurrentUser RemoteSigned'}, 'Only affects your user account.'),
 C('ps-wsl', 'Install WSL (Linux on Windows)', 'Use Linux tools on Windows.', {'w': 'wsl --install'}, 'Restart when asked.'),
 C('ps-hosts', 'Which program owns a command', 'Debugging PATH.', {'w': 'Get-Command git | Format-List'}, 'where.exe git also works.'),
]),
G('fix', 'Debug & Fix', 'Fix common environment problems.', [
 C('dpkg-fix', 'Fix an interrupted package install', 'pkg/apt says dpkg was interrupted.', {'t': 'dpkg --configure -a && pkg install -f -y', 'l': 'sudo dpkg --configure -a && sudo apt install -f'}, 'Bad mirrors in Termux: run termux-change-repo.'),
 C('termux-storage', 'Grant Termux storage access', 'Cannot see phone files.', {'t': 'termux-setup-storage'}, 'Files appear under ~/storage.'),
 C('secrets', 'Scan history for committed secrets', 'Before making a repo public.', {'u': 'git log -p | grep -iE "api[_-]?key|secret|token|password"', 'w': 'git log -p | Select-String -Pattern "api[_-]?key|secret|token|password"'}, 'If a secret leaked, rotate it. Deleting the commit is not enough.'),
 C('git-undo', 'Undo the last commit (keep changes)', 'Committed too early.', 'git reset --soft HEAD~1', 'Use --hard only if you want to lose changes.'),
]),
]
import commands_more
_d, _t = commands_more.more(C, G)
cats += _d
_tp = pathlib.Path(__file__).resolve().parent.parent / 'assets/data/commands-termux.json'
_tx = json.loads(_tp.read_text()); _ids = {c['id'] for c in _t}
_tx['categories'] = [c for c in _tx['categories'] if c['id'] not in _ids] + _t
for c in _t: c['icon'] = 'fa-solid fa-mobile-screen'
_tx['metadata']['commandCount'] = sum(len(c['commands']) for c in _tx['categories'])
_tp.write_text(json.dumps(_tx, indent=2, ensure_ascii=False))
_d2, _g = commands_more.more2(C, G)
cats += _d2
_gp = pathlib.Path(__file__).resolve().parent.parent / 'assets/data/commands-git.json'
_gx = json.loads(_gp.read_text()); _gids = {c['id'] for c in _g}
for c in _g: c['icon'] = 'fa-solid fa-code-branch'
_gx['categories'] = [c for c in _gx['categories'] if c['id'] not in _gids] + _g
_gx['metadata']['commandCount'] = sum(len(c['commands']) for c in _gx['categories'])
_gp.write_text(json.dumps(_gx, indent=2, ensure_ascii=False))
n = sum(len(c['commands']) for c in cats)
out = pathlib.Path(__file__).resolve().parent.parent / 'assets/data/commands-desktop.json'
out.write_text(json.dumps(dict(metadata=dict(title='TermKata Dev Essentials', description='Cross-platform commands for Termux, Linux, macOS and Windows.', author='Amos Isaiah Tizhe — OneXportal', commandCount=n, lastUpdated='2026-12-03'), categories=cats), indent=2, ensure_ascii=False))
print(f'wrote {out.name}: {n} commands, {len(cats)} categories')

import command_help
command_help.apply_files()
import assign_levels
assign_levels.run()
