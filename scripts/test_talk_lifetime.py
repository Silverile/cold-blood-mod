#!/usr/bin/env python3
"""Compile actual actor/dialog-window methods against lifecycle-focused mock objects."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def method(path, signature):
    source = (ROOT / 'tools/xray-16/src/xrGame' / path).read_text()
    start = source.index(signature)
    brace = source.index('{', start)
    depth = 1
    end = brace + 1
    while depth:
        depth += (source[end] == '{') - (source[end] == '}')
        end += 1
    return source[start:end]


body = method('actor_communication.cpp', 'void CActor::UpdateAvailableDialogs(')
body += '\n' + method('ui/UITalkWnd.cpp', 'void CUITalkWnd::Update()')
template = (ROOT / 'tools/engine_tests/talk_lifetime_harness.cpp').read_text()
with tempfile.TemporaryDirectory(prefix='cb-talk-lifetime-') as tmp:
    cpp = Path(tmp) / 'test.cpp'
    exe = Path(tmp) / 'test'
    cpp.write_text(template.replace('// PRODUCTION_METHODS', body))
    subprocess.run(['c++', '-std=c++17', '-O2', str(cpp), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
