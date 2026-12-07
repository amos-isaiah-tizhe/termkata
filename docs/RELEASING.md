# Publishing the Windows app

The `.exe` files are built by GitHub Actions on a Windows machine (`.github/workflows/release.yml`). Nothing needs to be built on your own computer.

## Publish a release
```bash
git tag v1.0.0
git push origin v1.0.0
```
After a few minutes the repository's **Releases** page has `TermKata-Setup.exe` (installer), `TermKata-Portable.exe` and `SHA256SUMS.txt`. The install links on the website use GitHub's `releases/latest/download/...` addresses, so they always point to the newest release with no edits.

**Important:** those links return "404 Not Found" until the first release exists. Publish `v1.0.0` before announcing the download.

## Test without publishing
Actions tab, **Build Windows app (.exe)**, **Run workflow**. The files are attached to that run as an artifact and no release is created.

## What the app is
`desktop/` is a small Electron app that bundles the website (copied from the repo root into `desktop/app` at build time) and serves it from a private `termkata://` address, so it works fully offline. `npm run dist` runs on the CI machine only.

Run it on your own machine (needs Node 20+):
```bash
cd desktop
npm ci
npm start        # opens the app
npm test         # unit tests for the file server
```

## Known limits
- **Not code-signed.** Windows SmartScreen shows "Windows protected your PC" until the app is signed with a code-signing certificate (or builds enough reputation). The install instructions already explain "More info, Run anyway".
- **Icons and fonts load from a CDN** (Font Awesome, Google Fonts), so the app falls back to plain fonts and may lack a few icons when fully offline. Self-hosting them would fix this.
- **No auto-update yet.** Users download a new installer from the latest release.
- **Windows only.** macOS and Linux users install from the browser (see `docs/INSTALL.md`).

## Renaming the GitHub repository
The repository is still called `onexpcmdtoolkits`. If you rename it (for example to `termkata`), GitHub keeps redirecting the old address. Then update `REPO` in `tools/site_config.py` and in `desktop/main.js` and `docs/INSTALL.md`, and run `python3 tools/build_seo.py`.
