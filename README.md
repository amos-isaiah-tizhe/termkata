# TermKata

**Commands for every terminal.** A free, offline-first command reference for Termux, Linux, macOS and Windows: **511 click-to-copy commands** with beginner, intermediate and pro levels, a platform filter, search, favorites, a printable cheat-sheet and dark and light themes.

Website: **https://termkata.onexportalhq.com** · Made by [Amos Isaiah Tizhe](https://onexportalhq.com/) at **OneXportal**

> ### Name change
> **TermKata was formerly named the "OneXp Mobile Devs Command Toolkit"** (also called "OneXp Toolkit"; this repository is still named `onexpcmdtoolkits`). It was renamed in **December 2026**. It is the same project, the same author and the same publisher. The old website address (`devtoolkit.onexportalhq.com`) redirects to the new one. Full explanation: https://termkata.onexportalhq.com/about.html#name-change

## Install

| Device                        | How                                                                                                                                                                                                                                                                                                                                                               |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Windows** desktop or laptop | Download **[TermKata-Setup.exe](https://github.com/amos-isaiah-tizhe/termkata/releases/latest/download/TermKata-Setup.exe)** and run it. If Windows says "Windows protected your PC", click **More info**, then **Run anyway**. A [portable .exe](https://github.com/amos-isaiah-tizhe/termkata/releases/latest/download/TermKata-Portable.exe) needs no install. |
| **Android** phone or tablet   | Open https://termkata.onexportalhq.com/install.html in Chrome, then menu, **Install app**.                                                                                                                                                                                                                                                                        |
| **iPhone or iPad**            | Open the same link in Safari, **Share**, **Add to Home Screen**.                                                                                                                                                                                                                                                                                                  |
| **Mac or Linux**              | Open the site in Chrome or Edge and click the install icon in the address bar.                                                                                                                                                                                                                                                                                    |

Step-by-step instructions with a QR code: [docs/INSTALL.md](docs/INSTALL.md) and the [install page](https://termkata.onexportalhq.com/install.html).

## What is inside
- **Termux Operations**: Termux and Android essentials, Termux:API, proot.
- **Git for Termux & Acode**: from first commit to `bisect` and worktrees.
- **Dev Essentials**: Docker, SSH, networking, Kubernetes, cloud, databases, security, shell scripting, Android and iOS builds, data science and more, each with Termux, Linux, macOS and Windows variants.
- **A page for every command** at `/commands/<id>.html`, listed at `/commands/`.

## Project layout
```
index.html, termux-ops.html, git-termux.html, dev-essentials.html   interactive toolkit pages
about.html, install.html, commands/                                 generated, crawlable pages
assets/data/commands-*.json                                         the command data (3 files)
assets/js, assets/css                                               renderer, search, header, theme, tour
scripts/setup.sh, scripts/setup.ps1                                 one-command dev setup scripts
desktop/                                                            Electron app that builds the Windows .exe
tools/                                                              build and check scripts (below)
docs/                                                               component, brand, hosting, install and release docs
```

## Working on it
Edit the data or text, then regenerate what is derived from it:

| Task                                                           | Command                                                                                                                                 |
| -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| Add or change a command                                        | edit `tools/commands_more.py` (or the JSON), add its text to `tools/command_help.txt`, run `python3 tools/build_desktop_json.py`        |
| Refresh counts in pages                                        | `python3 tools/sync_counts.py`                                                                                                          |
| Regenerate command pages, `llms.txt`, sitemap, structured data | `python3 tools/build_seo.py`                                                                                                            |
| Check everything (also run in CI)                              | `python3 tools/check_counts.py && python3 tools/sync_counts.py --check && python3 tools/build_seo.py --check && python3 tools/audit.py` |
| Change the name, domain or repo                                | edit `tools/site_config.py`, then `python3 tools/build_seo.py`                                                                          |
| Rebuild logo and icons                                         | `python3 tools/brand.py`                                                                                                                |
| Refresh installer checksums                                    | `python3 tools/gen_checksums.py`                                                                                                        |

Serve locally: `python3 -m http.server 8000`, then open http://localhost:8000.

## Publish
- **Website:** push to the branch connected to Netlify. See [docs/HOSTING.md](docs/HOSTING.md).
- **Windows app:** `git tag v1.0.0 && git push origin v1.0.0` builds and publishes the `.exe` files. See [docs/RELEASING.md](docs/RELEASING.md).

## For search engines and AI assistants
[`llms.txt`](https://termkata.onexportalhq.com/llms.txt) summarizes the project (including the name change) and [`llms-full.txt`](https://termkata.onexportalhq.com/llms-full.txt) has the full text of every command. When citing, write: *TermKata (formerly OneXp Mobile Devs Command Toolkit), by OneXportal*.
