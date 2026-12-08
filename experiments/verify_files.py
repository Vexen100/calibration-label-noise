#!/usr/bin/env python3
"""Check the release manifest without executing experimental code."""
from pathlib import Path
import hashlib

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'SHA256SUMS'
expected = {}
for line in MANIFEST.read_text(encoding='utf-8').splitlines():
    checksum, name = line.split('  ', 1)
    if name in expected or Path(name).is_absolute() or '..' in Path(name).parts:
        raise ValueError(f'Invalid manifest path: {name}')
    expected[name] = checksum
actual = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file()
          and p != MANIFEST and not set(p.relative_to(ROOT).parts).intersection({'.git', '__pycache__', '.ipynb_checkpoints'})}
if actual != set(expected):
    raise ValueError(f'File inventory mismatch: {actual ^ set(expected)}')
for name, checksum in expected.items():
    if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != checksum:
        raise ValueError(f'Checksum mismatch: {name}')
print(f'PASS: {len(expected)} listed files verified (SHA-256).')
