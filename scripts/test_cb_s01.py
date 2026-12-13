#!/usr/bin/env python3
"""Check generated CoC resources and run API-mocked Lua regressions with local LuaJIT."""
import argparse
import csv
import ctypes
import json
import re
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from merge_s01_system import merge

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / 'mod/gamedata/configs'


def main(lua_library=None):
    rows = list(csv.DictReader((ROOT / 'mod/text/slice01_ru.csv').open(encoding='utf-8-sig', newline='')))
    ids = [row['ID'] for row in rows]
    assert len(set(ids)) == len(ids), 'Duplicate source IDs'
    for path in CONFIG.rglob('*.xml'):
        raw = path.read_bytes()
        assert re.search(r"encoding=[\"']windows-1251[\"']", raw.decode('utf-8-sig' if raw.startswith(b'\xef\xbb\xbf') else 'cp1251').splitlines()[0])
        # ElementTree's Expat does not accept multi-byte encoding names on all Python builds.
        xml_text = raw.decode('utf-8-sig' if raw.startswith(b'\xef\xbb\xbf') else 'cp1251').split('?>', 1)[1]
        if path.name in ['character_desc_escape.xml', 'character_desc_bar.xml']:
            # Native GSC XML has permissive <!----- comments rejected by Expat.
            xml_text = re.sub(r'<!--.*?-->|<![^>]*>', '', xml_text, flags=re.S)
        tree = ET.fromstring(xml_text)
        if path.name == 'st_cb_s01.xml':
            target_ids = [s.attrib['id'] for s in tree.findall('string')]
            assert len(target_ids) == len(set(target_ids))
            assert set(ids) <= set(target_ids), 'Lost dialogue IDs'
    from merge_s01_sidorovich import merge as merge_sid
    sid_data = (CONFIG / 'gameplay/character_desc_escape.xml').read_bytes()
    assert merge_sid(sid_data) == sid_data
    assert sid_data.count(b'<actor_dialog>cb_s01_contact</actor_dialog>') == 1
    assert b'<start_dialog>esc_2_12_stalker_trader_start_dialog</start_dialog>' in sid_data
    assert b'<actor_dialog>dm_broker_dialog</actor_dialog>' in sid_data
    raw = (CONFIG / 'system.ltx').read_bytes()
    assert merge(raw) == raw, 'Registration merge is not idempotent'
    foreign = raw.replace(b'cb_s01_dialogs', b'foreign_dialogs, cb_s01_dialogs')
    assert merge(foreign) == foreign, 'Merge changed existing addon registrations'
    item_text = (CONFIG / 'misc/items/cb_s01.ltx').read_text('ascii')
    assert 'story_id' not in item_text and item_text.count(':device_pda') == 5
    assert 'visual = cb\\s01\\chip_box.ogf' in item_text and 'visual = cb\\s01\\ledger_box.ogf' in item_text
    chip_config = item_text.split('[cb_item_chip]:device_pda', 1)[1].split('\n[', 1)[0]
    assert 'quest_item = false' in chip_config and 'can_trade = false' in chip_config, 'Native box UI rejects quest_item=true deposits'
    for role in ['radist', 'guard']:
        profile = item_text.split('[cb_s01_'+role+']:stalker',1)[1].split('\n[',1)[0]
        assert 'community = trader' in profile, 'Scene NPC must not inherit hostile Monolith relations'
        logic = (CONFIG / f'scripts/cb_s01/{role}.ltx').read_text()
        assert 'active = remark@idle' in logic and 'combat_ignore_keep_when_attacked = true' in logic
    from prepare_s01_box_models import chunks, GHOST, TEXTURE
    for name in ['chip_box', 'ledger_box']:
        model = (ROOT / f'mod/gamedata/meshes/cb/s01/{name}.ogf').read_bytes()
        assert GHOST not in model and TEXTURE in model
        assert 16 in dict(chunks(model)), 'Missing native collision/IK data'
    for role in ['informant', 'shpala', 'chup']:
        assert (CONFIG / f'scripts/cb_s01/{role}.ltx').exists()
    anchors = json.loads((ROOT / 'tools/engine_tests/cb_s01_sources.json').read_text())['anchors']
    counts = {a['path']: a['path_point_count'] for a in anchors}
    for role in ['shpala', 'chup']:
        logic = (CONFIG / f'scripts/cb_s01/{role}.ltx').read_text()
        path = next(line.split('=', 1)[1].strip() for line in logic.splitlines() if line.startswith('path_walk'))
        assert counts[path] == 1, 'Story NPC must not receive a multi-point patrol'
    meeting = json.loads((CONFIG/'scripts/cb_s01/meeting.json').read_text())
    anchors_b = json.loads((ROOT/'tools/engine_tests/cb_s01_eol_anchors.json').read_text())['anchors']
    assert {meeting[k] for k in ['radist_path','guard_path','cache_path']} <= {a['path'] for a in anchors_b}
    assert meeting['level']=='l01_escape'
    localization = (CONFIG / 'localization.ltx').read_text()
    assert 'language = rus' in localization and 'font_prefix =\n' in localization
    print(f'cb_s01 resources: {len(ids)} source IDs preserved in rus/eng; CP1251 XML; registrations idempotent; no inherited quest story IDs')
    library = ROOT / 'tools/xray-16/bin/arm64/Release/xrLuaJIT.dylib'
    if sys.platform == 'win32':
        library = ROOT / 'tools/xray-16/bin/x64/Release/LuaJIT.dll'
    if lua_library is not None:
        library = lua_library.resolve()
    if not library.is_file():
        raise SystemExit(f'Resources checked; Lua fixture NOT run: missing {library}')
    print(f'Lua library: {library}', flush=True)
    lib = ctypes.CDLL(str(library))
    lib.luaL_newstate.restype = ctypes.c_void_p
    lib.luaL_openlibs.argtypes = [ctypes.c_void_p]
    lib.luaL_loadbuffer.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t, ctypes.c_char_p]
    lib.lua_pcall.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int]
    lib.lua_tolstring.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_size_t)]
    lib.lua_tolstring.restype = ctypes.c_char_p
    lib.lua_close.argtypes = [ctypes.c_void_p]
    state = lib.luaL_newstate()
    if not state:
        raise RuntimeError('Cannot create Lua state')
    try:
        lib.luaL_openlibs(state)
        script = ROOT / 'mod/gamedata/scripts/cb_s01.script'
        speakers = 'CB_PLAYERS={' + ','.join('["' + row['ID'] + '"]=true' for row in rows if row['Speaker'] == 'Kalter') + '}\n'
        code = (f'CB_SCRIPT=[=[{script}]=]\nCB_PERF_SCRIPT=[=[{script.parent / "cb_perf.script"}]=]\n' + 'cb_s01_sites={}\nassert(loadfile([=['+str(script.parent/'cb_s01_sites.script')+']=]))()\ncb_s01_sites.meeting=meeting\n' + speakers + (ROOT / 'tools/engine_tests/cb_s01_test.lua').read_text()).encode()
        status = lib.luaL_loadbuffer(state, code, len(code), b'cb_s01_test')
        if not status:
            status = lib.lua_pcall(state, 0, 0, 0)
        if status:
            raise RuntimeError(lib.lua_tolstring(state, -1, None).decode(errors='replace'))
    finally:
        lib.lua_close(state)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lua-library', type=Path, help='Путь к библиотеке с API Lua 5.1 для проверки среза')
    main(parser.parse_args().lua_library)
