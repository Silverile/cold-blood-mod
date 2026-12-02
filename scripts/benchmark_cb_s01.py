#!/usr/bin/env python3
"""Compare pre-optimization cb_s01 and working copy with mocks; not a game/FPS benchmark."""
import argparse
import ctypes
import json
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--baseline', default='6b9d966', help='read-only git revision for the old script')
args = parser.parse_args()
lib = ctypes.CDLL(str(root / 'tools/xray-16/bin/arm64/Release/xrLuaJIT.dylib'))
lib.luaL_newstate.restype = ctypes.c_void_p
lib.luaL_openlibs.argtypes = [ctypes.c_void_p]
lib.luaL_loadbuffer.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p]
lib.lua_pcall.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int]
lib.lua_tolstring.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_size_t)]
lib.lua_tolstring.restype = ctypes.c_char_p
lib.lua_getfield.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p]
lib.lua_close.argtypes = [ctypes.c_void_p]
prefix = (root / 'tools/engine_tests/cb_s01_test.lua').read_text().split('local cb=fresh()', 1)[0]
scenario = '''
local cb=fresh();cb.start();cb.pass_correct();cb.trap_correct();cb.finish_briefing()
current="l03_agroprom";cb.actor_on_first_update();local s=cb.status()
actor.inventory[s.ids.chip]=online[s.ids.chip];actor.inventory[s.ids.ledger]=online[s.ids.ledger]
cb.actor_on_item_take(online[s.ids.chip]);cb.actor_on_item_take(online[s.ids.ledger])
current="l01_escape";cb.actor_on_first_update()
for key in pairs(calls) do calls[key]=0 end
local clock=os.clock()
for _=1,1000 do fake_now=fake_now+1000;cb.actor_on_update() end
local elapsed=(os.clock()-clock)*1000000
BENCH_RESULT=string.format('{"updates":1000,"mock_us_total":%.3f,"inventory_passes":%d,"goodwill_writes":%d,"brain_writes":%d,"story_lookups":%d,"map_checks":%d}',elapsed,calls.inventory_passes,calls.goodwill_writes,calls.brain_writes,calls.story_lookups,calls.map_checks)
'''
result = {'baseline_commit': subprocess.check_output(['git', 'rev-parse', args.baseline], cwd=root, text=True).strip(),
          'scope': '1000 throttled updates on Cordon, tracked chip+ledger held; mocked bindings. Timings do NOT measure game cost or FPS.'}
with tempfile.TemporaryDirectory(prefix='cb-perf-') as temporary:
    baseline = Path(temporary) / 'baseline.script'
    baseline.write_bytes(subprocess.check_output(['git', 'show', args.baseline + ':mod/gamedata/scripts/cb_s01.script'], cwd=root))
    for name, script in [('baseline', baseline), ('optimized', root / 'mod/gamedata/scripts/cb_s01.script')]:
        vm = lib.luaL_newstate()
        if not vm:
            raise RuntimeError('Cannot create Lua VM')
        try:
            lib.luaL_openlibs(vm)
            code = (f'CB_SCRIPT=[=[{script}]=]\nCB_PERF_SCRIPT=[=[{root / "mod/gamedata/scripts/cb_perf.script"}]=]\n' + prefix + scenario).encode()
            status = lib.luaL_loadbuffer(vm, code, len(code), b'cb_s01_benchmark')
            if not status:
                status = lib.lua_pcall(vm, 0, 0, 0)
            if status:
                raise RuntimeError(lib.lua_tolstring(vm, -1, None).decode(errors='replace'))
            lib.lua_getfield(vm, -10002, b'BENCH_RESULT')
            result[name] = json.loads(lib.lua_tolstring(vm, -1, None))
        finally:
            lib.lua_close(vm)
path = root / 'tools/engine_tests/cb_s01_perf.json'
path.write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
