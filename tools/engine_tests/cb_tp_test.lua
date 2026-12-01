local script_path, root = CB_SCRIPT, CB_ROOT
local current_level="l01_escape"
local commands, callbacks={},{}
local actor={pos={x=0,y=1,z=2}, moves=0}
function actor:position() return self.pos end
function actor:level_vertex_id() return 321 end
function actor:game_vertex_id() return 123 end
function actor:set_actor_position(v) self.pos={x=v.x,y=v.y,z=v.z};self.moves=self.moves+1 end
db={actor=actor}
local graph_levels, nav_positions={},{}
SIMBOARD={smarts_by_names={}}
local anchors={
    {"l01_escape","esc_smart_terrain_2_12"}, {"l03_agroprom","agr_smart_terrain_1_6"},
    {"l03_agroprom","agr_smart_terrain_4_4"}, {"l03u_agr_underground","agr_u_bandits"},
    {"l04_darkvalley","val_smart_terrain_7_3"}, {"l05_bar","bar_visitors"},
    {"l06_rostok","ros_smart_stalker1"}, {"l07_military","mil_smart_terrain_7_7"},
    {"l10_red_forest","red_smart_terrain_4_2"}, {"l10_red_forest","red_smart_terrain_bridge"},
    {"l10_radar","rad_antenna_patrol"}, {"l11_pripyat","pri_smart_neutral_stalker1"},
    {"pripyat","pri_a16"}, {"jupiter","jup_a6"}
}
for i,row in ipairs(anchors) do
    graph_levels[i]=row[1]; nav_positions[i]={x=i*10,y=2,z=i*20}
    SIMBOARD.smarts_by_names[row[2]]={m_level_vertex_id=i,m_game_vertex_id=i}
end
local routes={bar_visitors_guard_door_walk=15,pri_stadium_help_guard_1_walk=16}
graph_levels[15]="l05_bar";graph_levels[16]="l11_pripyat"
nav_positions[15]={x=125,y=-4.8,z=24};nav_positions[16]={x=30,y=1.3,z=358}
level={name=function() return current_level end,
    valid_vertex=function(id) return nav_positions[id]~=nil and graph_levels[id]==current_level end,
    vertex_position=function(id) assert(graph_levels[id]==current_level);return nav_positions[id] end,
    patrol_path_exists=function(name) return routes[name]~=nil end}
function game_graph() return {valid_vertex_id=function(self,id) return graph_levels[id]~=nil end,
    vertex=function(self,id) assert(graph_levels[id]);return {level_id=function() return id end} end} end
function alife() return {level_name=function(self,id) return graph_levels[id] end} end
function patrol(name)
    local id=assert(routes[name]);return {count=function() return 1 end,
        level_vertex_id=function(self,index) assert(index==0);return id end,
        game_vertex_id=function(self,index) assert(index==0);return id end}
end
function vector() return {set=function(self,x,y,z) self.x=x;self.y=y;self.z=z;return self end} end
function printf(...) end
function getFS() return {update_path=function(self,alias,file) assert(alias=="$app_data_root$");assert(file=="cb_marks.ltx");return root.."/"..file end} end
function get_console() return {execute=function(self,command) commands[#commands+1]=command end} end
function RegisterScriptCallback(name,callback)
    callbacks[name]=callbacks[name] or {};callbacks[name][callback]=true
end
local function fresh()
    callbacks={}
    local env=setmetatable({},{__index=_G})
    local loader=assert(loadfile(script_path));setfenv(loader,env);loader()
    env.on_game_start();return env
end
local function update()
    for callback in pairs(callbacks.actor_on_first_update) do callback({},0) end
end
local function contents()
    local file=assert(io.open(root.."/cb_marks.ltx","rb"));local data=file:read("*a");file:close();return data
end
local tp=fresh()
assert(#tp.list()==16)
assert(tp.go("bar"));assert(commands[#commands]=="jump_to_level l05_bar");assert(actor.moves==0)
assert(not tp.go("cordon"));assert(not tp.mark("busy"))
current_level="l05_bar";update();assert(actor.moves==1)
assert(actor.pos.x==125 and math.abs(actor.pos.y+4.6)<0.00001)
assert(tp.go("bar"));assert(actor.moves==2) -- same-level anchor also positions the actor
-- Every preset resolves after arrival, without applying a foreign level vertex.
for _,row in ipairs(tp.list()) do
    current_level="not_the_destination";local count=actor.moves
    assert(tp.go(row.name));assert(actor.moves==count)
    current_level=row.point.level;update();assert(actor.moves==count+1)
    update();assert(actor.moves==count+1)
end
current_level="l05_bar"
-- Missing anchors/invalid vertices/wrong-level anchors must not silently report arrival.
local original=SIMBOARD.smarts_by_names.bar_visitors;SIMBOARD.smarts_by_names.bar_visitors=nil
local count=actor.moves;assert(not tp.go("bar_camp"));assert(actor.moves==count)
SIMBOARD.smarts_by_names.bar_visitors={m_level_vertex_id=999,m_game_vertex_id=6}
assert(not tp.go("bar_camp"));assert(actor.moves==count)
SIMBOARD.smarts_by_names.bar_visitors=SIMBOARD.smarts_by_names.esc_smart_terrain_2_12
assert(not tp.go("bar_camp"));assert(actor.moves==count)
SIMBOARD.smarts_by_names.bar_visitors=original
routes.bar_visitors_guard_door_walk=nil;assert(not tp.go("bar"));assert(actor.moves==count)
routes.bar_visitors_guard_door_walk=15
actor.pos={x=123.25,y=4.5,z=-78.125};assert(tp.mark("bar"))
actor.pos={x=0,y=0,z=0};assert(tp.go("bar"));assert(actor.pos.x==123.25 and actor.pos.z==-78.125)
local before=actor.moves
current_level="l01_escape";assert(tp.go("bar"));assert(actor.moves==before)
current_level="l05_bar";update();assert(actor.moves==before+1)
update();assert(actor.moves==before+1) -- consumed once
current_level="l01_escape";assert(tp.go("bar"));assert(tp.cancel());current_level="l05_bar";update();assert(actor.moves==before+1)
current_level="l01_escape";assert(tp.go("bar"));current_level="jupiter";update()
current_level="l05_bar";update();assert(actor.moves==before+1) -- wrong arrival cancels
local raw_cp1251=string.char(226,251,241,238,242,234,224)
actor.pos={x=22.5,y=3,z=99};assert(tp.mark(raw_cp1251)) -- vysotka
assert(tp.go("высотка"));assert(#tp.list()==17)
local data=contents();assert(not data:find("[\128-\255]"))
assert(not data:find("point_636f72646f6e",1,true)) -- do not persist unresolved presets
CB_MARKS_SAMPLE=data
assert(data:find("game_vertex = 123",1,true));assert(data:find("level_vertex = 321",1,true))
assert(not tp.mark("bad\nname"));assert(not tp.go("missing"))
assert(not tp.mark(string.rep(string.char(198),200))) -- CP1251 expands beyond canonical size limit
local native_open=io.open
io.open=function(path,mode) if mode=="wb" then return nil,"test write denied",13 end;return native_open(path,mode) end
assert(not tp.mark("blocked"));assert(not tp.reset("bar"))
io.open=native_open
assert(contents()==data)
local native_rename=os.rename
os.rename=function() return nil,"test rename denied" end
actor.pos={x=999,y=999,z=999};assert(not tp.mark("bar"))
os.rename=native_rename
assert(contents()==data);assert(tp.go("bar"));assert(actor.pos.x==123.25)
assert(tp.god(true));assert(commands[#commands]=="g_god on")
assert(tp.god(false));assert(commands[#commands]=="g_god off")
assert(not tp.god("on"))
tp=fresh();actor.pos={x=0,y=0,z=0};assert(tp.go("высотка"));assert(actor.pos.x==22.5) -- disk reload
assert(tp.go(raw_cp1251));assert(#tp.list()==17)
assert(tp.go("cordon"));tp=fresh();before=actor.moves;current_level="l01_escape";update();assert(actor.moves==before) -- pending not persisted
-- Legacy ENTRY ONLY rows gain anchors; measured coordinates retain priority.
local f=assert(io.open(root.."/cb_marks.ltx","wb"));f:write("[meta]\nversion=1\nnames=utf8_hex\n[point_626172]\nlevel=l05_bar\n");f:close()
tp=fresh();current_level="l05_bar";assert(tp.go("bar"));assert(actor.pos.x==125)
assert(tp.mark("new_mark"));assert(not contents():find("point_626172",1,true))
actor.pos={x=999,y=0,z=999};assert(tp.mark("bar"));assert(tp.go("bar"));assert(actor.pos.x==999)
assert(tp.reset("bar"));assert(tp.go("bar"));assert(actor.pos.x==125)
assert(not tp.reset("new_mark"));assert(not tp.reset("unknown"))
assert(tp.go("cordon"));assert(not tp.reset("bar"));assert(tp.cancel())
-- A missing anchor after a cross-level load consumes pending once, with no positioning.
assert(tp.go("cordon"));local saved=SIMBOARD.smarts_by_names.esc_smart_terrain_2_12
SIMBOARD.smarts_by_names.esc_smart_terrain_2_12=nil;current_level="l01_escape";before=actor.moves
update();assert(actor.moves==before);SIMBOARD.smarts_by_names.esc_smart_terrain_2_12=saved
update();assert(actor.moves==before)
f=assert(io.open(root.."/cb_marks.ltx","wb"));f:write("[meta]\nversion=1\nnames=utf8_hex\n[point_626172]\nlevel=l05_bar; injected\nx=1\ny=2\nz=3\n");f:close()
local corrupt=contents();tp=fresh();assert(not tp.mark("anything"));assert(contents()==corrupt)
db.actor=nil;assert(not tp.go("bar"));assert(not tp.mark("x"));assert(not tp.god(true))
print("cb_tp: LuaJIT checks passed (callbacks, one-shot arrival, 16 verified-name anchor presets, invalid anchors, legacy migration, disk reload, CP1251/UTF-8, rollback, invalid data, god)")
