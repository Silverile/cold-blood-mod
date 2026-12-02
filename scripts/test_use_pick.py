#!/usr/bin/env python3
"""Compile the production Fbox::Pick2 regression at -O3 with normal strict aliasing."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
engine = root / 'tools/xray-16'
libs = engine / 'bin/arm64/Release'
with tempfile.TemporaryDirectory(prefix='cb-use-pick-') as temporary:
    output = Path(temporary) / 'use_box_pick'
    command = ['c++', '-std=c++17', '-O3', '-DNDEBUG', '-DXRAY_EXCEPTIONS=1',
               '-Wno-deprecated-declarations', '-fdelayed-template-parsing']
    command += ['-I' + str(engine / directory) for directory in
                ('src', 'Externals', 'Externals/tracy/public')]
    command += ['-I/opt/homebrew/include', '-I/opt/homebrew/include/SDL2',
                str(root / 'tools/engine_tests/use_box_pick.cpp'), str(libs / 'xrCore.dylib'),
                '-Wl,-rpath,' + str(libs), '-o', str(output)]
    subprocess.run(command, check=True)
    subprocess.run([str(output)], check=True)
