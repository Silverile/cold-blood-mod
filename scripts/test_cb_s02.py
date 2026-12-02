#!/usr/bin/env python3
"""Validate slice02 CP1251 resources and run strict API-shaped LuaJIT regressions."""
import ctypes,json,re,sys
from pathlib import Path
import xml.etree.ElementTree as ET
from merge_s02_resources import merge_bar,merge_system
R=Path(__file__).resolve().parents[1];C=R/'mod/gamedata/configs'
def parse(path):
    raw=path.read_bytes();s=raw.decode('utf-8-sig' if raw.startswith(b'\xef\xbb\xbf') else 'cp1251')
    assert 'windows-1251' in s.splitlines()[0]
    s=re.sub(r'<!--.*?-->|<![^>]*>','',s.split('?>',1)[1],flags=re.S)
    return ET.fromstring(s)
def main():
    bar=(C/'gameplay/character_desc_bar.xml').read_bytes();assert merge_bar(bar)==bar
    assert bar.count(b'<actor_dialog>cb_s02_petrenko</actor_dialog>')==1
    assert bar.count(b'<actor_dialog>cb_s02_voronin</actor_dialog>')==1
    assert b'<actor_dialog>dm_ordered_task_dialog</actor_dialog>' in bar and b'<start_dialog>hello_dialog</start_dialog>' in bar
    assert merge_system((C/'system.ltx').read_bytes())==(C/'system.ltx').read_bytes()
    assert b'cb_s01_dialogs' in (C/'system.ltx').read_bytes()
    strings={x.attrib['id']:x.findtext('text') for x in parse(C/'text/rus/st_cb_s02.xml').findall('string')}
    assert strings=={x.attrib['id']:x.findtext('text') for x in parse(C/'text/eng/st_cb_s02.xml').findall('string')}
    for name in ['cb_s02_profiles','cb_s02_characters','cb_s02_dialogs','character_desc_bar']:parse(C/f'gameplay/{name}.xml')
    anchors=json.loads((R/'tools/engine_tests/cb_s02_sources.json').read_text())['anchors']
    by_path={a['path']:a for a in anchors}
    for role in ['korsar','mrakobes','bulba']:
        logic=(C/f'scripts/cb_s02/{role}.ltx').read_text().split('[walker@scene]',1)[0]
        assert 'target = actor\n' in logic and 'behavior_state = beh_move' in logic
        assert 'actor_squad' not in logic and 'commander' not in logic
        assert logic.count('combat_ignore_cond = false')==2 and logic.count('combat_ignore_keep_when_attacked = false')==2
        assert 'combat_ignore_cond = true' not in logic
        assert ('invulnerable = false' if role=='korsar' else 'invulnerable = true') in logic
    chars=parse(C/'gameplay/cb_s02_characters.xml')
    for ch in chars.findall('specific_character'):
        if ch.attrib['id'].startswith('cb_s02_delegate_'):
            assert ch.findtext('community')=='monolith' and ch.findtext('name')=='CB2_MONOLITH'
            assert 'wpn_gauss' in ch.findtext('supplies') if ch.attrib['id'].endswith('gauss') else True
        else:assert ch.findtext('visual').startswith('actors\\stalker_merc\\stalker_merc2') and ch.findtext('community')=='dolg'
    player=['TOPIC_P','TOPIC_V','P_002','LEGEND','HALF','REFUSE','SNIPER','FAKE','ACCEPT','FOLLOW','WAIT','ACK','SCENE_PREPARE','SCENE_CANCEL']
    for a in json.loads((R/'tools/engine_tests/cb_s02_stroyka_sources.json').read_text())['anchors']:
        by_path[a['path']]={'level_vertex':a['lv'],'game_vertex':a['gv'],'path_point_count':a['count'],'raw_xyz':a['xyz']}
    code='SCENE_SCRIPT=[=['+str(R/'mod/gamedata/scripts/cb_s02_scene.script')+']=]\nSCENE_SITES_SCRIPT=[=['+str(R/'mod/gamedata/scripts/cb_s02_scene_sites.script')+']=]\nSCRIPT=[=['+str(R/'mod/gamedata/scripts/cb_s02.script')+']=]\nSTRINGS={' + ','.join('["'+k+'"]=true' for k in strings)+'}\n'
    code+='BATTLE_SCRIPT=[=['+str(R/'mod/gamedata/scripts/cb_s02_battle.script')+']=]\n'
    routes=json.loads((R/'tools/engine_tests/cb_s02_battle_sources.json').read_text())['paths']
    def lua(v):
        if isinstance(v,dict):return '{'+','.join('["'+k+'"]='+lua(x) for k,x in v.items())+'}'
        if isinstance(v,list):return '{'+','.join(lua(x) for x in v)+'}'
        return str(v)
    code+='BATTLE_ANCHORS='+lua(routes)+'\n'
    code+='PLAYERS={'+','.join('["CB_S02_'+k+'"]=true' for k in player)+','+','.join('["'+k+'"]=true' for k in ['CB2_WAIT_GUESTS','CB2_TRIPWIRE','CB2_AGREE'])+'}\nANCHORS={\n'
    for path,a in by_path.items():code+='["'+path+'"]={lv='+str(a['level_vertex'])+',gv='+str(a['game_vertex'])+',count='+str(a['path_point_count'])+',xyz={'+','.join(str(v) for v in a['raw_xyz'])+'}},\n'
    code+='}\n'+(R/'tools/engine_tests/cb_s02_test.lua').read_text()+'\n'+(R/'tools/engine_tests/cb_s02_battle_test.lua').read_text()
    lib=ctypes.CDLL(str(R/('tools/xray-16/bin/x64/Release/LuaJIT.dll' if sys.platform=='win32' else 'tools/xray-16/bin/arm64/Release/xrLuaJIT.dylib')))
    if '--coc-escapes' in sys.argv:
        lib.lj_allow_escape_sequences.argtypes=[ctypes.c_int];lib.lj_allow_escape_sequences(0)
    lib.luaL_newstate.restype=ctypes.c_void_p
    for name,args in {'luaL_openlibs':[ctypes.c_void_p],'luaL_loadbuffer':[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_size_t,ctypes.c_char_p],'lua_pcall':[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int],'lua_tolstring':[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p],'lua_close':[ctypes.c_void_p]}.items():getattr(lib,name).argtypes=args
    lib.lua_tolstring.restype=ctypes.c_char_p
    vm=lib.luaL_newstate()
    try:
        lib.luaL_openlibs(vm);data=code.encode();err=lib.luaL_loadbuffer(vm,data,len(data),b'cb_s02_test')
        if not err:err=lib.lua_pcall(vm,0,0,0)
        if err:
            message=lib.lua_tolstring(vm,-1,None).decode(errors='replace')
            line=re.search(r'\]:(\d+):',message)
            if line:message+='\n'+code.splitlines()[int(line[1])-1]
            raise RuntimeError(message)
    finally:lib.lua_close(vm)
    print(f'CB_S02 resources: {len(strings)} localized strings, native descriptor merge idempotent, S01 registrations retained')
if __name__=='__main__':main()
