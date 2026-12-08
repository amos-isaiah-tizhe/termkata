# Hosting on Netlify and the one-line setup scripts

The site is plain static files. Push to the branch connected to Netlify (or drag the folder into Netlify) and it is live. No build step is needed.

## The setup scripts
| Script | Platforms | Address |
| --- | --- | --- |
| `setup.sh` | Termux, Linux, macOS | `https://termkata.onexportalhq.com/scripts/setup.sh` |
| `setup.ps1` | Windows (PowerShell 5.1 or 7) | `https://termkata.onexportalhq.com/scripts/setup.ps1` |

```bash
# Termux / Linux / macOS
curl -fsSL https://termkata.onexportalhq.com/scripts/setup.sh | bash -s -- --profile web
```
```powershell
# Windows PowerShell
& ([scriptblock]::Create((irm https://termkata.onexportalhq.com/scripts/setup.ps1))) -Profile web
```
Profiles: `base`, `web`, `python`, `full`. Extra flags: `--dry-run` / `-DryRun`, `--doctor` / `-Doctor`, `--git-name`, `--git-email`.

`_headers` serves everything under `/scripts/` as `text/plain`, so the browser and `curl` show the script instead of trying to run it.

## Do not reuse page names for scripts
`/install` is the **install page** (`install.html`). Never add a `_headers` or `_redirects` rule for a path that is also a page, with or without `.html`. Netlify's *Pretty URLs* setting rewrites links such as `install.html` to `/install`, so a plain-text rule on that path turns the whole page into raw HTML source. `python3 tools/audit.py` now fails if a rule collides with a page.

## Pretty URLs
Netlify may rewrite `about.html` links to `/about`. Both forms work: the site and its service worker handle addresses with and without `.html`. Canonical links and the sitemap use the `.html` form.

## Old address
`_redirects` sends `devtoolkit.onexportalhq.com/*` to `termkata.onexportalhq.com/:splat` with a 301. This works while both hostnames are attached to the same Netlify site.

## Release checklist for the scripts
1. Edit the script.
2. `bash -n scripts/setup.sh` and `bash scripts/setup.sh --dry-run --profile full`.
3. `python3 tools/gen_checksums.py`, then commit. CI fails if the checksums are stale.
4. Push.

## Troubleshooting
| Symptom | Fix |
| --- | --- |
| A page shows raw HTML source | A `_headers` rule sets `Content-Type: text/plain` on that path. Remove it (see above). |
| `curl` shows HTML instead of the script | Use the `/scripts/setup.sh` address, not the site root. |
| Windows says scripts are disabled | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (the one-liner above avoids this for piped code). |
| Old content after a deploy | Reload once. The service worker updates in the background, and the cache version in `sw.js` is bumped with each release. |
