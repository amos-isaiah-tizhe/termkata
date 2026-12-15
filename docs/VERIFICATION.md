# Command verification

Every command is tested by `tools/verify/run.py`, and the result is shown on its card and page with the date. Nothing is claimed that was not tested.

## What each status means
| Status | Meaning |
| --- | --- |
| `ran` | Executed in a throwaway sandbox, exit code accepted, real output captured |
| `syntax` | Parsed by the shell (`bash -n`) but not executed. The `reason` says why |
| `keys` | A keyboard shortcut, not a shell command |
| `failed` | Executed and returned an unexpected result. **CI fails on this**, fix the command |

Commands are never executed if they need the network, administrator rights, cloud accounts, devices, or values only the user has (the full list is in `NOT_RUN` in `run.py`).

## Run it
```bash
sudo apt-get install -y $(cat tools/verify/apt-packages.txt)
pip install -r tools/verify/requirements.txt
python3 tools/verify/run.py --platform linux --out verify-linux.json     # add --only id1,id2 for a few commands
python3 tools/verify/merge.py verify-linux.json                         # updates assets/data/verification.json
python3 tools/build_seo.py                                              # refreshes the pages that show it
```

## When a command fails
1. Read the output the harness prints (`id | command | exit | first line`).
2. If the **command is wrong**, fix it in `tools/commands_more.py` (or the JSON). This has already found real bugs.
3. If the **sandbox lacks something** the example assumes (a file, a branch, a mid-merge state), add it to `build_fixture` or `pre_setup` in `run.py`.
4. If it can never run safely, add a rule to `NOT_RUN` so it is recorded as `syntax` with a reason.

## Adding text for a new command
Add one line to `tools/command_extra.txt`:
`id :: what you will see :: error => fix ;; error => fix`
Leave "what you will see" empty if the command is run by the harness, because the real captured output is shown instead. `python3 tools/check_counts.py` fails until every command has common errors and either that text or a real run.

## CI
`.github/workflows/verify.yml` runs Linux, macOS and Windows jobs weekly and on changes, merges the results, and commits `verification.json`. Windows currently checks PowerShell syntax only. Termux is not yet tested in a real Termux environment (a Termux container job is the next step).
