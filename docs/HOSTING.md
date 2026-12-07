# Hosting the one-line installers

The toolkit ships two installers in `scripts/`:

| Script | Platforms | Short URL (after deploy) |
| --- | --- | --- |
| `setup.sh` | Termux, Linux, macOS | `https://termkata.onexportalhq.com/install` |
| `setup.ps1` | Windows (PowerShell 5.1+/7) | `https://termkata.onexportalhq.com/install.ps1` |

## 1. Deploy to Netlify
1. Commit everything (the `scripts/` folder, `_redirects` and `_headers` are required) and push, or drag the folder into Netlify.
2. `_redirects` maps `/install` and `/install.ps1` to the scripts with a **200 rewrite**, so `curl` works without `-L`.
3. `_headers` serves them as `text/plain` with a 5-minute cache, so updates reach users quickly.
4. Confirm: `curl -fsSL https://YOUR-DOMAIN/install | head -5` should print the script header, not HTML.

If your domain differs, search the repo for `termkata.onexportalhq.com` (`tools/commands_more.py`, `README.md`, `llms.txt`) and replace it, then run `python3 tools/build_desktop_json.py`.

## 2. How users run them
```bash
# Termux / Linux / macOS
curl -fsSL https://YOUR-DOMAIN/install | bash -s -- --profile web
```
```powershell
# Windows PowerShell
& ([scriptblock]::Create((irm https://YOUR-DOMAIN/install.ps1))) -Profile web
```
Profiles: `base`, `web`, `python`, `full`. Extra flags: `--dry-run`/`-DryRun`, `--doctor`/`-Doctor`, `--git-name`, `--git-email`.

## 3. Release checklist
1. Edit the script.
2. `bash -n scripts/setup.sh` and run `bash scripts/setup.sh --dry-run --profile full`.
3. `python3 tools/gen_checksums.py` to refresh `scripts/SHA256SUMS`, then commit.
4. Push. CI (`.github/workflows/check.yml`) fails if the checksums are stale.

## 4. Security practices
- Tell users to preview with `--dry-run` and to read the script first: `curl -fsSL URL/install | less`.
- Publish checksums (`scripts/SHA256SUMS`) and show how to verify them (see the "Verify the installer checksum" command in Dev Essentials).
- Serve only over HTTPS. Never put secrets, tokens or personal emails in the scripts.
- The scripts never use `sudo` on Termux and only call it on Linux when installing packages.
- For stable pinning, tag releases (`v1.0.0`) and let advanced users download the script from the matching raw GitHub tag instead of `latest`.

## 5. Troubleshooting
| Symptom | Fix |
| --- | --- |
| Browser/curl shows HTML | `_redirects` not deployed. Check the file is at the site root without an extension. |
| Windows says scripts are disabled | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (the one-liner above avoids this for piped code). |
| Termux: command not found after install | Close and reopen Termux so PATH reloads. |
| Old script served | Wait 5 minutes (cache) or clear the Netlify cache and redeploy. |
