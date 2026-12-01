#!/usr/bin/env python3
"""Compile and run the headless math/file regression checks against local OpenXRay."""
from pathlib import Path
import subprocess
root = Path(__file__).resolve().parents[1]
engine = root / 'tools/xray-16'
libs = engine / 'bin/arm64/Release'
source = root / 'tools/engine_tests/portal_math.cpp'
output = root / 'tools/engine_tests/portal_math'
command = ['c++', '-std=c++17', '-O3', '-DNDEBUG', '-DXRAY_EXCEPTIONS=1',
           '-Wno-deprecated-declarations', '-fdelayed-template-parsing']
command += ['-I' + str(engine / directory) for directory in
            ('src', 'Externals', 'Externals/tracy/public')]
command += ['-I/opt/homebrew/include', '-I/opt/homebrew/include/SDL2', str(source),
            str(libs / 'xrCDB.dylib'), str(libs / 'xrCore.dylib'),
            '-Wl,-rpath,' + str(libs), '-o', str(output)]
subprocess.run(command, check=True)
subprocess.run([str(output)], cwd=root, check=True)
