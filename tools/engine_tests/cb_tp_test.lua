local script_path, root = CB_SCRIPT, CB_ROOT
local current_level="l01_escape"
local commands, callbacks={},{}
local actor={pos={x=0,y=1,z=2}, moves=0}
function actor:position() return self.pos end
function actor:level_vertex_id() return 321 end
function actor:game_vertex_id() return 123 end
function actor:set_actor_position(v) self.pos={x=v.x,y=v.y,z=v.z};self.moves=self.moves+1 end
db={actor=actor}
level={name=function() return current_level end}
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
assert(#tp.list()==12)
assert(tp.go("bar"));assert(commands[#commands]=="jump_to_level l05_bar");assert(actor.moves==0)
assert(not tp.go("cordon"));assert(not tp.mark("busy"))
current_level="l05_bar";update();assert(actor.moves==0)
assert(tp.go("bar"));assert(actor.moves==0) -- no fabricated coordinates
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
assert(tp.go("высотка"));assert(#tp.list()==13)
local data=contents();assert(not data:find("[\128-\255]"))
CB_MARKS_SAMPLE=data
assert(data:find("game_vertex = 123",1,true));assert(data:find("level_vertex = 321",1,true))
assert(not tp.mark("bad\nname"));assert(not tp.go("missing"))
assert(not tp.mark(string.rep(string.char(198),200))) -- CP1251 expands beyond canonical size limit
local native_open=io.open
io.open=function(path,mode) if mode=="wb" then return nil,"test write denied",13 end;return native_open(path,mode) end
assert(not tp.mark("blocked"))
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
assert(tp.go(raw_cp1251));assert(#tp.list()==13)
assert(tp.go("cordon"));tp=fresh();before=actor.moves;current_level="l01_escape";update();assert(actor.moves==before) -- pending not persisted
local f=assert(io.open(root.."/cb_marks.ltx","wb"));f:write("[meta]\nversion=1\nnames=utf8_hex\n[point_626172]\nlevel=l05_bar; injected\nx=1\ny=2\nz=3\n");f:close()
local corrupt=contents();tp=fresh();assert(not tp.mark("anything"));assert(contents()==corrupt)
db.actor=nil;assert(not tp.go("bar"));assert(not tp.mark("x"));assert(not tp.god(true))
print("cb_tp: LuaJIT checks passed (callbacks, one-shot arrival, entries, disk reload, CP1251/UTF-8, rollback, invalid data, god)")
