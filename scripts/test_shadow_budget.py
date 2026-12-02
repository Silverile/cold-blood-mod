#!/usr/bin/env python3
"""Compile production macOS shadow policy against mock light/package types, no GPU."""
from pathlib import Path
import subprocess
import tempfile
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='cb-shadow-budget-') as tmp:
    binary=Path(tmp)/'shadow_budget'
    subprocess.run(['c++','-std=c++17','-O2','-I'+str(root/'tools/xray-16/src'),
                    str(root/'tools/engine_tests/shadow_budget.cpp'),'-o',str(binary)],check=True)
    subprocess.run([str(binary)],check=True)
