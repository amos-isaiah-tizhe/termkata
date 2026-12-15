#!/usr/bin/env python3
"""TermKata command verification harness.

For every command variant that belongs to the platform being tested, record ONE honest tier:
  ran      executed in a throwaway sandbox, exit code accepted, real output captured
  syntax   shell-parsed (bash -n) but NOT executed; "reason" says why it was not run
  failed   executed but returned an unexpected result (a bug to fix; never shown as verified)
  keys     not a shell command (keyboard shortcut / editor command)
Nothing here runs anything outside a temp directory, and risky classes (network, root, cloud, devices) are never executed.

  python3 tools/verify/run.py --platform linux --out /tmp/verify-linux.json [--only id1,id2] [--verbose]
"""
import argparse, datetime, json, os, platform as pf, re, shutil, subprocess, sys, tempfile, time, pathlib

R = pathlib.Path(__file__).resolve().parents[2]
SETS = ('termux', 'git', 'desktop')
TODAY = datetime.datetime.now(datetime.timezone.utc).date().isoformat()

# ---------------------------------------------------------------- what is never executed, and why (first match wins)
NOT_RUN = [
 ('needs-termux', r'(^|[\s;&|(])(termux-[a-z-]+|pkg|proot-distro)\b'),
 ('changes-the-system', r'\bsudo\b|\bapt(-get)?\b|\bdpkg\b|\bbrew\b|\bwinget\b|\bsystemctl\b|\bjournalctl\b|\bufw\b|\bcrontab\b|\bmount\b|\bdd if=|\bchown\b|\bsshd\b|\bpasswd\b|nvm-sh|\brustup\b|\bchsh\b'),
 ('needs-docker', r'\bdocker\b'),
 ('needs-a-cluster', r'\b(kubectl|helm)\b'),
 ('needs-a-cloud-account', r'\b(aws|gcloud|az|terraform|ansible|gh|netlify|kaggle|huggingface-cli|ollama|conda|mlflow)\b|netlify-cli'),
 ('needs-a-database-server', r'\b(psql|mysql|redis-cli|mongosh|pg_dump)\b'),
 ('needs-a-mobile-toolchain', r'\b(adb|emulator|sdkmanager|flutter|expo|eas|react-native|xcodebuild|xcrun|pod)\b|gradlew|keytool'),
 ('needs-an-engine-or-gui', r'\b(godot|Unity|blender|love|pygame|ffmpeg|magick|mogrify|jupyter|streamlit)\b'),
 ('needs-the-network', r'\b(curl|wget|ping|nslookup|dig|traceroute|nmap|scp|ssh|ssh-copy-id|ssh-keyscan|ssh-agent|nc)\b|rsync\s[^|;]*:|git (clone|ls-remote|submodule (add|update)|lfs)|\bnpx\b|npm (install|i|ci|audit|outdated|create|ls -g)\b|npm i -g|\bpip3? (install|list --outdated)|pipx|\buv\b|pip-audit|git lfs|openssl s_client'),
 ('interactive-or-long-running', r'\b(vim|nano|less|top|htop|watch|tmux|ncdu|uvicorn|flask|history|nohup|jobs)\b|\bfg\b|\bbg\b|http\.server|http-server|php -S|--watch|tail -f|-Wait|ssh-keygen|gpg (--full-generate-key|-c)|gpg --full|\bsqlite3 app\.db\b|-Wait'),
 ('needs-a-device-or-root', r'\blsblk\b.*/dev|/dev/sd|/dev/rdisk|\bdiskutil\b|\bairport\b|\bnmcli\b|\bnetsh\b|\bpbpaste\b|\bxclip\b|\bxdg-open\b|\bxcopy\b'),
 ('needs-a-python-package', r'import (torch|tensorflow)'),
 ('needs-your-own-input', r'\bcmd\b|\b(PID|NAME|POD|HOST|URL|IMAGE|PROJECT_ID|TOKEN|FOLDER|PORT)\b|abc1234|path/to|user@host|YOUR-|package-name|\blinkname\b|\bdbname\b|\bkeyword\b|owner/|org/model|PHONE-IP|\bpkill\b|\bkill(all)?\b'),
]
KEYS = re.compile(r'^(Ctrl\+|Ctrl |Esc[, ]|Volume |:%?s|Press |Termux:|Debian|macOS:|Windows:)')
ACCEPT = {'diff': {0, 1}, 'lsof': {0, 1}, 'grep': {0}, 'cmp': {0, 1}}
SKIP_TOK = {'cd', 'export', 'set', 'source', 'if', 'for', 'while', 'case', 'do', 'then', 'local', 'time', 'eval', 'true', '#!/usr/bin/env', 'trap', 'tmp="$(mktemp)"', 'log()', 'greet()', 'files=(a.txt'}

def commands():
    out = []
    for s in SETS:
        d = json.loads((R / 'assets/data' / f'commands-{s}.json').read_text(encoding='utf-8'))
        for c in d['categories']:
            for m in c['commands']: out.append((s, m))
    return out

def variants(m):
    p = m.get('platforms') or {}
    return dict(p) if p else {'any': m['code']}

def classify(code):
    first = code.strip().split('\n')[0].strip()
    if re.search(r'git (fetch|pull|push)', code) and re.search(r'github\.com|git@|https?://|remote add', code): return 'syntax', 'needs-the-network'
    if KEYS.match(first): return 'keys', 'not a shell command (keyboard shortcut or editor command)'
    for reason, rx in NOT_RUN:
        if re.search(rx, code): return 'syntax', reason
    return None, None

def first_tool(code):
    for line in code.split('\n'):
        line = line.strip()
        if not line or line.startswith('#'): continue
        for tok in re.split(r'[\s;&|(){}]+', line):
            if not tok or tok in SKIP_TOK or tok.startswith(('#', '$', '"', "'", '[', '-', '!', '>', '<')) or re.match(r'^\w+=', tok): continue
            return tok
    return ''
def have(tok):
    return bool(shutil.which(tok)) or subprocess.run(['bash', '-c', f'type -t {tok}'], capture_output=True).returncode == 0

_ver = {}
def tool_version(tok):
    if not tok: return ''
    if tok in _ver: return _ver[tok]
    v = ''
    for flag in (['--version'], ['-V'], ['-v'], ['version']):
        try:
            r = subprocess.run([tok] + flag, capture_output=True, text=True, timeout=4)
            line = ((r.stdout or '') + (r.stderr or '')).strip().split('\n')[0]
            if r.returncode == 0 and re.search(r'\d+\.\d+', line) and len(line) < 90: v = line[:70]; break
        except Exception: pass
    _ver[tok] = v; return v

# ---------------------------------------------------------------- sandbox fixture: a small project with a git repo
def sh(cmd, cwd, env):
    subprocess.run(cmd, shell=True, cwd=cwd, env=env, capture_output=True, text=True, check=False)
def build_fixture(root):
    home = root / 'home'; demo = home / 'demo'; demo.mkdir(parents=True)
    env = dict(os.environ, HOME=str(home), GIT_CONFIG_NOSYSTEM='1', LC_ALL='C.UTF-8', GIT_AUTHOR_NAME='Demo User', GIT_AUTHOR_EMAIL='demo@example.com', GIT_COMMITTER_NAME='Demo User', GIT_COMMITTER_EMAIL='demo@example.com', GIT_TERMINAL_PROMPT='0', PAGER='cat', GIT_PAGER='cat', GIT_EDITOR='true', GIT_SEQUENCE_EDITOR='true', PS1='$ ')
    w = lambda name, txt: (demo / name).write_text(txt)
    for n in ('app.js', 'filename.js', 'source.js', 'old-name.js'): w(n, "const http = require('http');\n// TODO: add routes\nconsole.log('hello from TermKata');\n")
    w('component.jsx', "import React from 'react';\nexport default function App() { return null; }\n")
    w('server.js', ''.join(f"// line {i}\n" for i in range(1, 31))); w('index.html', '<!doctype html><title>Demo</title><h1>Hello</h1>\n'); w('style.css', 'body { margin: 0; }\n')
    w('file.txt', 'alpha\nbeta\ngamma\nbeta\n'); w('old.txt', 'one\ntwo\nthree\n'); w('new.txt', 'one\n2\nthree\n'); w('notes.txt', 'Remember the milk\n'); w('input.txt', 'first\nsecond\nthird\n')
    w('data.csv', 'id,name,qty\n1,apple,3\n2,pear,5\n'); w('data.json', json.dumps({'items': [{'name': 'alpha'}, {'name': 'beta'}]}, indent=2) + '\n'); w('config.json', '{"port": 3000}\n')
    w('app.log', ''.join(f"2026-12-09 12:00:{i:02d} INFO request ok id={i}\n" for i in range(60))); w('big.log', 'x' * 20000 + '\n'); w('README.md', '# Demo project\n')
    w('.gitignore', 'node_modules/\n*.log\n.env\nfilename\n'); w('filename', 'ignored file\n'); w('requirements.txt', ''); (demo / 'file.iso').write_bytes(os.urandom(1024))
    for i in (1, 2, 3): w(f'file{i}.txt', f'file {i}\n')
    w('package.json', json.dumps({'name': 'demo', 'version': '1.0.0', 'scripts': {'dev': 'echo dev server started', 'build': 'echo build ok', 'test': 'echo tests passed'}}, indent=2) + '\n')
    w('script.sh', '#!/usr/bin/env bash\necho "script ran"\n'); os.chmod(demo / 'script.sh', 0o755)
    w('Makefile', 'build:\n\t@echo building the project\ntest:\n\t@echo all tests passed\n'); w('main.c', '#include <stdio.h>\nint main(void){ printf("hello from C\\n"); return 0; }\n')
    w('test_demo.py', 'def test_demo():\n    assert 1 + 1 == 2\n'); w('Main.java', 'public class Main { public static void main(String[] a){ System.out.println("hello from Java"); } }\n')
    for d in ('folder-name', 'project-folder', 'my-app', 'src', 'src/components', 'zsrc'): (demo / d).mkdir(parents=True, exist_ok=True)
    for d in ('folder-name', 'project-folder', 'zsrc'): w(f'{d}/a.txt', 'a\n'); w(f'{d}/b.txt', 'b\n')
    w('src/app.js', "// TODO: handle errors\n"); w('src/utils.js', 'module.exports = {};\n')
    sh('zip -qr backup.zip zsrc && tar -czf backup.tar.gz folder-name && rm -rf zsrc', demo, env)
    g = lambda c: sh(c, demo, env)
    g('git init -q -b main && git config user.name "Demo User" && git config user.email demo@example.com')
    g('git add README.md app.js .gitignore notes.txt style.css package.json && git commit -q -m "Initial commit" && git tag v1.0.0')
    g('echo "// route /" >> app.js && git commit -qam "Add home route"'); g('echo "// route /about" >> app.js && git commit -qam "Add about route"')
    w('config.sample', 'API_KEY=EXAMPLE-NOT-A-REAL-KEY\n'); g('git add config.sample && git commit -q -m "Add sample config"')
    g('git branch hotfix-branch && git branch hotfix/urgent && git branch feature/login && git branch new-feature')
    g('echo wip >> notes.txt && git stash -q'); g('echo wip2 >> style.css && git stash -q')
    g('echo "// unstaged change" >> app.js'); g('echo staged > staged.txt && git add staged.txt'); g('echo new > new-file.txt')
    sh('git config --global user.name "Demo User" && git config --global user.email demo@example.com && git config --global init.defaultBranch main', demo, env)
    return home, env

CLEAN = 'git reset -q --hard HEAD && git clean -fdq'
MERGE_CONFLICT = CLEAN + ' && git switch -q -c ca && echo A > c.txt && git add c.txt && git commit -qm A && git switch -q main && echo B > c.txt && git add c.txt && git commit -qm B && (git merge ca || true)'
REBASE_CONFLICT = CLEAN + ' && git switch -q -c ca && echo A > c.txt && git add c.txt && git commit -qm A && git switch -q main && echo B > c.txt && git add c.txt && git commit -qm B && git switch -q ca && (git rebase main || true)'
def pre_setup(code):
    """Shell steps that put the sandbox into the state the example assumes (e.g. 'mid-merge'). Honest: these are the prerequisites each command's own text describes."""
    pre = []
    if re.search(r'git merge --abort', code): pre.append(MERGE_CONFLICT)
    elif re.search(r'git rebase --abort', code): pre.append(REBASE_CONFLICT)
    elif re.search(r'git rebase --continue', code): pre.append(REBASE_CONFLICT + ' ; echo resolved > c.txt && git add c.txt')
    elif re.search(r'git (bisect|rebase|merge|cherry-pick|worktree)|git pull --rebase', code): pre.append(CLEAN)
    if re.search(r'HEAD~5', code): pre.append('for i in 1 2 3 4 5 6; do echo $i >> r.txt; git add r.txt; git commit -qm c$i; done')
    if (re.search(r'\borigin\b', code) or re.search(r'git (pull|push|fetch)\b', code)) and not re.search(r'remote add|clone|git init', code):
        pre.append('git init -q --bare ../remote.git && git remote add origin ../remote.git && git push -q -u origin main && git push -q origin --all && git push -q origin --tags')
    if re.search(r'\bupstream\b', code) and not re.search(r'remote add', code): pre.append('git remote add upstream ../remote.git && git fetch -q upstream')
    if re.search(r'git tag (-a )?v1\.0\.0', code): pre.append('git tag -d v1.0.0 ; git push -q origin :refs/tags/v1.0.0 2>/dev/null ; true')
    m = re.search(r'git (?:switch -c|checkout -b|branch) ([A-Za-z][\w./-]*)', code)
    if m and not re.search(r'git branch -m', code): pre.append(f'git branch -D {m.group(1)} 2>/dev/null; true')
    m = re.search(r'git branch -m (\S+) (\S+)', code)
    if m: pre.append(f'git branch {m.group(1)}')
    if re.search(r'git switch -($|\s)', code): pre.append('git switch -q hotfix-branch && git switch -q main')
    m = re.search(r'git worktree add \S+ (\S+)', code)
    if m: pre.append(f'git branch {m.group(1)} 2>/dev/null; true')
    if re.search(r'git bisect run', code): pre.append('git bisect start && git bisect bad && git bisect good v1.0.0')
    return ' ; '.join(pre)

def clean(text, home):
    text = re.sub(r'\x1b\[[0-9;?]*[A-Za-z]', '', text).replace('\r', '')
    text = text.replace(str(home), '/home/user').replace(str(home.parent), '/home/user')
    text = re.sub(r'\b[0-9a-f]{40}\b', lambda m: m.group(0)[:40], text)
    lines = [l.rstrip()[:118] for l in text.strip('\n').split('\n')]
    return '\n'.join(lines[:14] + (['…'] if len(lines) > 14 else []))[:1100]

def run_one(code, template, tmp, n, template_env, pre=''):
    work = tmp / f'w{n}'; shutil.copytree(template, work, symlinks=True)
    env = dict(template_env, HOME=str(work / 'home')); demo = work / 'home' / 'demo'
    if pre: subprocess.run(['bash', '--noprofile', '--norc', '-c', pre], cwd=demo, env=env, capture_output=True, text=True, timeout=30)
    t0 = time.time()
    try:
        p = subprocess.run(['bash', '--noprofile', '--norc', '-c', code], cwd=demo, env=env, input='y\n', capture_output=True, text=True, timeout=12)
        res = dict(exit=p.returncode, out=(p.stdout or '') + (('\n' + p.stderr) if p.stderr.strip() else ''), err=p.stderr)
    except subprocess.TimeoutExpired: res = dict(exit=-9, out='timed out', err='timed out')
    res['ms'] = int((time.time() - t0) * 1000); res['home'] = work / 'home'
    shutil.rmtree(work, ignore_errors=True); return res

def is_bad(r, tok):
    return r['exit'] not in ACCEPT.get(tok, {0}) or 'command not found' in r['err']

def bash_syntax_ok(code):
    p = subprocess.run(['bash', '-n'], input=code, capture_output=True, text=True); return p.returncode == 0, p.stderr.strip()[:200]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--platform', default='linux'); ap.add_argument('--out', default=None); ap.add_argument('--only', default=''); ap.add_argument('--verbose', action='store_true')
    a = ap.parse_args(); only = set(filter(None, a.only.split(',')))
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='tkverify-')); template = tmp / 'template'; template.mkdir()
    home, tenv = build_fixture(template)
    results, failed, n = {}, [], 0
    for setname, m in commands():
        if only and m['id'] not in only: continue
        rec = {}
        for plat, code in variants(m).items():
            if plat == 'windows': continue                                    # PowerShell is checked by the Windows job (tools/verify/windows.ps1)
            tier, reason = classify(code)
            if tier == 'keys': rec[plat] = dict(tier='keys', reason=reason, date=TODAY); continue
            if plat in ('termux', 'macos') and plat != a.platform and a.platform != 'termux':
                ok, err = bash_syntax_ok(code); rec[plat] = dict(tier='syntax' if ok else 'unparsed', reason=('not run on this platform: only the bash syntax was checked' if ok else err), date=TODAY); continue
            if plat not in (a.platform, 'any'): continue
            if tier == 'syntax':
                ok, err = bash_syntax_ok(code); rec[a.platform] = dict(tier='syntax' if ok else 'unparsed', reason=reason if ok else err, date=TODAY); continue
            tok = first_tool(code)
            if tok and not have(tok): rec[a.platform] = dict(tier='syntax', reason='the tool is not installed on this runner', date=TODAY); continue
            n += 1; pre = pre_setup(code); r = run_one(code, template, tmp, n, tenv, pre); note = ''
            if is_bad(r, tok):
                lines = [l for l in code.split('\n') if l.strip() and not l.strip().startswith('#')]
                if len(lines) >= 2:                                             # a block of alternative lines (each is a separate option)?
                    rs = [run_one(l, template, tmp, f'{n}_{i}', tenv, pre_setup(l)) for i, l in enumerate(lines)]
                    if all(not is_bad(x, first_tool(l) or tok) for x, l in zip(rs, lines)): r, note = rs[0], 'each line is an alternative and was run on its own'
            if is_bad(r, tok):
                rec[a.platform] = dict(tier='failed', exit=r['exit'], output=clean(r['out'], r['home']), date=TODAY); failed.append((m['id'], code.split('\n')[0][:70], r['exit'], clean(r['out'], r['home']).split('\n')[0][:90]))
            else:
                rec[a.platform] = dict(tier='ran', exit=r['exit'], ms=r['ms'], tool=tool_version(tok), output=clean(r['out'], r['home']), date=TODAY, **({'note': note} if note else {}))
            if a.verbose: print(m['id'], rec[a.platform]['tier'])
        if rec: results[m['id']] = rec
    meta = dict(os=(lambda f: dict(l.split('=', 1) for l in f.read_text().splitlines() if '=' in l).get('PRETTY_NAME', '').strip('"'))(pathlib.Path('/etc/os-release')) if pathlib.Path('/etc/os-release').exists() else f'{pf.system()} {pf.release()}',
                shell=subprocess.run(['bash', '--version'], capture_output=True, text=True).stdout.split('\n')[0][:60], date=TODAY)
    doc = dict(schema=1, platform=a.platform, runner=meta, commands=results)
    tiers = {}
    for rec in results.values():
        t = rec.get(a.platform, {}).get('tier')
        if t: tiers[t] = tiers.get(t, 0) + 1
    print(f'platform {a.platform}: {len(results)} commands | ' + ' | '.join(f'{k}: {v}' for k, v in sorted(tiers.items())))
    if failed:
        print(f'\n{len(failed)} FAILED (fix the command, the fixture, or classify it):')
        for f in failed: print('  ', f[0], '|', f[1], '| exit', f[2], '|', f[3])
    if a.out: pathlib.Path(a.out).write_text(json.dumps(doc, indent=1, ensure_ascii=False)); print('wrote', a.out)
    shutil.rmtree(tmp, ignore_errors=True)
    return 1 if failed else 0
if __name__ == '__main__': sys.exit(main())
