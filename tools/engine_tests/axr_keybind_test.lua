local callbacks, values, saves = {}, {}, 0
local function strict_enum(values)
    local enum = newproxy(true)
    getmetatable(enum).__index = function(_, name)
        if values[name] == nil then error("no static '" .. tostring(name) .. "'") end
        return values[name]
    end
    return enum
end
local commands = {}
for i=1,15 do commands['kCUSTOM'..i] = i end
key_bindings = strict_enum(commands)
DIK_keys = strict_enum({DIK_NUMPADENTER=156, DIK_NUMPAD0=82, DIK_F5=63})
function dik_to_bind(key) return key == 200 and 1 or -1 end
function RegisterScriptCallback(name, callback) callbacks[name] = callback end
axr_main = {config={
    line_exist=function(_,_,name) return values[name] ~= nil end,
    r_value=function(_,_,name,_,default) return values[name] or default end,
    w_value=function(_,_,name,value) values[name] = value end,
    save=function() saves = saves + 1 end
}}
assert(loadfile('mod/gamedata/scripts/axr_keybind.script'))()
-- Existing stock options must be preserved, including a user's raw-key remap.
values.debug_test = 'DIK_F5'
values.debug_demo_record = 'DIK_NUMPAD0'
on_game_start()
assert(values.debug_test == 'DIK_F5' and saves == 1)
local calls = {}
for name in pairs(action) do
    local captured = name
    action[name] = function(phase) calls[#calls+1] = captured .. ':' .. phase end
end
for _, case in ipairs({{'on_key_release',0},{'on_key_press',1},{'on_key_hold',2}}) do
    local callback, phase = callbacks[case[1]], case[2]
    calls = {}; callback(63); assert(#calls == 1 and calls[1] == 'debug_test:'..phase)
    calls = {}; callback(82); assert(#calls == 1 and calls[1] == 'debug_demo_record:'..phase)
    calls = {}; callback(156); assert(#calls == 0)
    calls = {}; callback(200); assert(#calls == 1 and calls[1] == 'companion_cycle_combat_mode:'..phase)
    calls = {}; callback(12); assert(#calls == 0)
    values.debug_test = 'DIK_OBSOLETE'
    calls = {}; callback(63); assert(#calls == 0)
    values.debug_test = ''
    calls = {}; callback(63); assert(#calls == 0)
    values.debug_test = 'DIK_F5'
end
-- A fresh configuration recreates stock defaults and works on all callbacks.
values = {}; saves = 0; on_game_start()
assert(values.debug_test == 'DIK_NUMPADENTER' and saves == 1)
for _, name in ipairs({'on_key_release','on_key_press','on_key_hold'}) do
    calls = {}; callbacks[name](156); assert(#calls == 1)
end
on_game_start(); assert(saves == 1)
print('axr_keybind: strict userdata enums, fresh/stock/remapped/unknown keys, press/release/hold passed')
