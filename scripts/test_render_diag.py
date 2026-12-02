#!/usr/bin/env python3
"""Compile production render diagnostics against strict GL stubs, without opening a window."""
from pathlib import Path
import subprocess
import tempfile
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='cb-render-diag-') as tmp:
    binary=Path(tmp)/'render_diag'
    subprocess.run(['c++','-std=c++17','-O2','-I'+str(root/'tools/xray-16/src'),
                    str(root/'tools/engine_tests/render_diag.cpp'),'-o',str(binary)],check=True)
    subprocess.run([str(binary)],check=True)
