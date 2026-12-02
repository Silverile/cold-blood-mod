-- Exercise real constructor/selection/play with CoC-like INI and a void play_sound.
function class(name)
    local c = {}; c.__index = c
    setmetatable(c, {__call=function(_,...) local o=setmetatable({},c); o:__init(...); return o end})
    _G[name]=c
end
stalker_ids={sound_script=100}
function parse_names() return {'3','5','100'} end
function time_global() return 10000 end
local configured
local ini={r_bool_ex=function() return false end, line_exist=function() return false end,
    r_float_ex=function() return nil end,
    r_string_ex=function(_,_,key) if key=='shuffle' then return configured end end}
local played,last_id=0,nil
local pos={distance_to_sqr=function() return 0 end}
local npc={play_sound=function(_,_,_,_,_,_,id) last_id=id; played=played+1 end,
    position=function() return pos end}
db={storage={[7]={object=npc}},actor={position=function() return pos end}}
closecaption={sound=function() return true end}
function sound_object() return {length=function() return 1 end} end
function printf() end
assert(loadfile(os.getenv('CB_SOUND_THEME_SOURCE') or 'mod/gamedata/scripts/sound_theme.script'))()
local function theme(mode,max)
    configured=mode
    local t=npc_sound(ini,'camp_test')
    t.npc[7]={id=123,max=max}; t.sound_path[7]={'a','b','c'}
    return t
end
-- Missing shuffle formerly selected "rand", fell through, passed nil to engine,
-- then raised at played_id + 1. The engine's play_sound returns no value.
local t=theme(nil,2)
assert(t:play(7)==true and type(t.played_id)=='number' and played==1)
assert(type(last_id)=='number')
assert(t.shuffle=='rnd')
for _,mode in ipairs({'rnd','seq','loop'}) do
    t=theme(mode,2)
    for i=1,20 do
        local previous=t.played_id
        local id=t:select_next_sound(7)
        assert(type(id)=='number' and id>=-1 and id<=2)
        if mode=='rnd' and previous~=nil then assert(id~=previous) end
        t.played_id=id
    end
end
t=theme('seq',0); t.played_id=0
local before=played; assert(t:play(7)==false and played==before)
t=theme('loop',0); assert(t:play(7)==true and t.played_id==0)
-- Unsupported configured modes must not pass nil to the engine.
t=theme('unknown',2); before=played
assert(t:play(7)==false and played==before)
print('sound_theme: absent/rnd/seq/loop/unknown shuffle and void play_sound passed')
