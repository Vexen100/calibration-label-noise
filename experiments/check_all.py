#!/usr/bin/env python3
"""Run all aggregate checks from any working directory, without dependencies."""
from pathlib import Path
import subprocess,sys
HERE=Path(__file__).resolve().parent
for name in ('verify_files.py','analysis.py','verify_secondary.py','export_figure_data.py'):
    print(f'\n=== {name} ===',flush=True)
    subprocess.run([sys.executable,'-I','-B',str(HERE/name),*(['--check'] if name=='export_figure_data.py' else [])],check=True)
print('\nPASS_ALL_AGGREGATE_CHECKS (not full experimental replication)')
