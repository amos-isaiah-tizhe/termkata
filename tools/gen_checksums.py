#!/usr/bin/env python3
"""Write scripts/SHA256SUMS (or --check it). Run after editing any installer."""
import hashlib, pathlib, sys
S = pathlib.Path(__file__).resolve().parent.parent / 'scripts'
lines = ''.join(f'{hashlib.sha256((S / n).read_bytes()).hexdigest()}  {n}\n' for n in ('setup.sh', 'setup.ps1'))
f = S / 'SHA256SUMS'
if '--check' in sys.argv:
    ok = f.exists() and f.read_text() == lines; print('checksums OK' if ok else 'STALE: run python3 tools/gen_checksums.py'); sys.exit(0 if ok else 1)
f.write_text(lines); print(lines, end='')
