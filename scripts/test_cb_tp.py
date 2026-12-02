#!/usr/bin/env python3
"""Run cb_tp Lua tests with mocked game bindings using the locally built LuaJIT."""
import ctypes
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    root = Path(__file__).resolve().parents[1]
    if sys.platform == 'win32':
        luajit = root / 'tools/xray-16/bin/x64/Release/LuaJIT.dll'
    else:
        luajit = root / 'tools/xray-16/bin/arm64/Release/xrLuaJIT.dylib'
    lib = ctypes.CDLL(str(luajit))
    if '--coc-escapes' in sys.argv:
        lib.lj_allow_escape_sequences.argtypes = [ctypes.c_int]
        lib.lj_allow_escape_sequences(0)
        print('cb_tp: CoC decimal string escapes disabled')
    lib.luaL_newstate.restype = ctypes.c_void_p
    lib.luaL_openlibs.argtypes = [ctypes.c_void_p]
    lib.luaL_loadbuffer.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p]
    lib.lua_pcall.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int]
    lib.lua_tolstring.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_size_t)]
    lib.lua_tolstring.restype = ctypes.c_char_p
    lib.lua_close.argtypes = [ctypes.c_void_p]
    lib.lua_getfield.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p]
    state = lib.luaL_newstate()
    if not state:
        raise RuntimeError('Cannot create Lua state')
    try:
        lib.luaL_openlibs(state)
        with tempfile.TemporaryDirectory(prefix='cb-tp-') as temp:
            # Long strings keep paths out of Lua code syntax; fixed local paths contain no ]].
            script = root / 'mod/gamedata/scripts/cb_tp.script'
            code = (f'CB_SCRIPT=[=[{script}]=]\nCB_PERF_SCRIPT=[=[{script.parent / "cb_perf.script"}]=]\nCB_ROOT=[=[{temp}]=]\n' +
                    (root / 'tools/engine_tests/cb_tp_test.lua').read_text(encoding='utf-8')).encode()
            result = lib.luaL_loadbuffer(state, code, len(code), b'cb_tp_test')
            if result == 0:
                result = lib.lua_pcall(state, 0, 0, 0)
            if result != 0:
                error = lib.lua_tolstring(state, -1, None)
                raise RuntimeError(error.decode('utf-8', errors='replace') if error else 'Lua failure')
            lib.lua_getfield(state, -10002, b'CB_MARKS_SAMPLE')  # LUA_GLOBALSINDEX, Lua 5.1
            sample = lib.lua_tolstring(state, -1, None)
            sample_path = Path(temp) / 'valid-marks.ltx'
            sample_path.write_bytes(sample)
            result = subprocess.run([sys.executable, str(root / 'scripts/read_cb_marks.py'), str(sample_path)],
                                    check=True, capture_output=True, text=True)
            rows = json.loads(result.stdout)
            point = next(row for row in rows if row['name'] == 'высотка')
            assert point['x'] == 22.5 and point['game_vertex'] == 123
            print('read_cb_marks: decoded actual Lua output successfully')
            fixture = (root / 'tools/engine_tests/cb_tp_test.lua').read_text(encoding='utf-8').split('local tp=fresh()', 1)[0]
            bootstrap = f'CB_SCRIPT=[=[{script}]=]\nCB_PERF_SCRIPT=[=[{script.parent / "cb_perf.script"}]=]\nCB_ROOT=[=[{temp}]=]\n'

            def run_chunk(source):
                raw = source.encode()
                status = lib.luaL_loadbuffer(state, raw, len(raw), b'cb_tp_vm_reload')
                if status == 0:
                    status = lib.lua_pcall(state, 0, 0, 0)
                if status:
                    raise RuntimeError(lib.lua_tolstring(state, -1, None).decode(errors='replace'))

            run_chunk(bootstrap + fixture + '\nos.remove(root.."/cb_marks.ltx"); local tp=fresh(); assert(tp.go("bar")); assert(actor.moves==0)')
            lib.lua_close(state)
            state = lib.luaL_newstate()
            if not state:
                raise RuntimeError('Cannot recreate Lua state')
            lib.luaL_openlibs(state)
            run_chunk(bootstrap + fixture + '\nlocal tp=fresh();current_level="l05_bar";update();assert(actor.moves==1 and actor.pos.x==60);update();assert(actor.moves==1);assert(io.open(root.."/cb_tp_pending.ltx","rb")==nil);assert(io.open(root.."/cb_tp_pending.ltx.claim","rb")==nil)')
            print('cb_tp: request survived complete LuaJIT VM destruction/recreation; consumed once')
    finally:
        if state:
            lib.lua_close(state)


if __name__ == '__main__':
    main()
