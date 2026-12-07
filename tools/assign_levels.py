#!/usr/bin/env python3
"""Assign `level` (beginner|intermediate|pro) to every command. Existing levels are kept; edit the sets below or the JSON to change one."""
import json, pathlib, re
D = pathlib.Path(__file__).resolve().parent.parent / 'assets/data'
CAT = {'cat-setup':'beginner','cat-pkg':'beginner','cat-nav':'beginner','cat-files':'beginner','cat-view':'intermediate','cat-power':'intermediate','cat-api':'intermediate',
 'cat-env':'beginner','cat-ssh':'beginner','cat-net':'intermediate','cat-docker':'intermediate','cat-pkgmgr':'beginner','cat-vim':'beginner','cat-tmux':'intermediate',
 'cat-linux':'beginner','cat-ps':'intermediate','cat-fix':'intermediate','cat-files':'intermediate','cat-archive':'beginner','cat-sysinfo':'intermediate','cat-netpro':'intermediate',
 'cat-pyx':'intermediate','cat-nodex':'intermediate','cat-docker2':'intermediate','cat-k8s':'pro','cat-cloud':'pro','cat-db':'intermediate','cat-sec':'intermediate',
 'cat-build':'intermediate','cat-proc':'intermediate','cat-ds':'intermediate','cat-game':'intermediate','cat-mobile':'intermediate','cat-shell':'beginner','cat-toolkit':'beginner','cat-git-power':'pro'}
B = set('''cat head tail wc which-command pwd touch tree diff wc-count install-core update-all check-versions which-cmd venv ssh-keygen git-identity http-server local-ip npm-init pip-install-req
nano-save vim-save vim-open disk-usage git-undo ps-ls ps-env ps-wsl ps-hosts htop uname whoami uptime history date-fmt pip-upgrade pip-outdated npx npm-run docker-images sqlite
openssl-rand chmod-ssh go-run cargo-new php-serve java ncdu jupyter-lab ds-install ollama adb-install-tools adb-devices adb-install adb-start gh-clone gh-auth termux-storage a-install a-toast
a-vibrate a-notify a-torch sh-shebang sh-if-file sh-if-compare sh-case sh-for sh-function sh-args sh-subst sh-read sh-which t-wakelock t-changerepo docker-ps docker-run docker-logs'''.split())
I = set('''nvm ssh-agent port-in-use curl-json public-ip dns-check docker-compose docker-prune npm-ci npm-outdated npm-audit tmux-new tmux-detach tmux-split vim-search find-files grep-text chmod-x proc-list
tail-log ps-policy ps-env dpkg-fix secrets-check sh-while-read sh-default sh-trap sh-heredoc sh-array sh-expansion sh-exitcode sh-redirect sh-shellcheck gp-graph gp-shortlog gp-grep gp-diff-stat
gp-amend gp-tag gp-shallow gp-alias gp-archive gp-size gp-untracked gp-stash-u gp-blame-lines gp-pickaxe netlify-deploy'''.split())
P = set('''xargs ssh-tunnel openssl-cert nmap curl-timing gpg-gen gpg-encrypt strace dd-image keytool lsblk journalctl crontab t-backup t-sshd sh-getopts sh-logging terraform-apply kubectl-delete
rm-folder tmux-kill'''.split())
GIT_P = re.compile(r'filter-branch|filter-repo|rebase|reflog|bisect|cherry-pick|submodule|worktree|--force|force-with-lease|reset --hard|\bgc\b|fsck|rev-list|subtree|lfs|update-index')
GIT_I = re.compile(r'stash|merge|revert|\btag\b|restore|reset|blame|remote|fetch|\bshow\b|clean|log -|log --|check-ignore|--cached|amend|config --global|switch -c|checkout -b|\bdiff\b|cherry')
def level(cat, m):
    i = m['id']
    if i in P: return 'pro'
    if i in I: return 'intermediate'
    if i in B: return 'beginner'
    if cat == 'cat-git-all':
        c = m['code'] + ' ' + i
        return 'pro' if GIT_P.search(c) else 'intermediate' if GIT_I.search(c) else 'beginner'
    return CAT.get(cat, 'intermediate')
def run():
    for n in ('termux', 'git', 'desktop'):
        p = D / f'commands-{n}.json'; d = json.loads(p.read_text()); k = 0
        for c in d['categories']:
            for m in c['commands']:
                if m.get('level') not in ('beginner', 'intermediate', 'pro'): m['level'] = level(c['id'], m); k += 1
        p.write_text(json.dumps(d, indent=2, ensure_ascii=False))
        from collections import Counter; print(n, 'assigned', k, dict(Counter(m['level'] for c in d['categories'] for m in c['commands'])))
if __name__ == '__main__': run()
