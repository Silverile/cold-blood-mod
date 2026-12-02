-- API-shaped LuaJIT fixture; does not execute AI navigation or the graphics engine.
local function copy(t) if type(t)~="table" then return t end;local o={};for k,v in pairs(t) do o[k]=copy(v) end;return o end
local root={cb_s01={stage="CB_Exchanged",flags={sentinel=true}}}
local current="l05_bar"
local now=10000
local logs,callbacks,objects,online,marks={},{},{},{},{}
local nextid=100
local deferred=false;local released={}
local teleport_count=0;local move_calls=0
USE_MARSHAL=true
alife_storage_manager={get_state=function() return root end}
function vector() return {set=function(s,x,y,z) s.x=x;s.y=y;s.z=z;return s end,distance_to_sqr=function(s,p) return (s.x-p.x)^2+(s.y-p.y)^2+(s.z-p.z)^2 end} end
local function pos(x,y,z) return vector():set(x or 70,y or 0,z or 140) end
local actor={inventory={}}
function actor:id() return 1 end
function actor:position() return pos() end
function actor:level_vertex_id() return current=="l05_bar" and 30000 or 60000 end
function actor:game_vertex_id() return current=="l05_bar" and 1700 or 1900 end
function actor:give_game_news(...) end
function actor:force_set_goodwill(v,npc) assert(v==1000 and type(npc:id())=="number") end
local function cl_for(se)
 local npc={}
 function npc:id() return se.id end
 function npc:section() return se:section_name() end
 function npc:alive() return se.living end
 function npc:position() return se.position end
 function npc:invulnerable(b) assert(type(b)=="boolean");se.inv=b end
 function npc:force_set_goodwill(v,n) assert(v==1000 and n:id()==1) end
 function npc:set_npc_position(p) move_calls=move_calls+1;se.position=p end
 online[se.id]=npc;db.storage[se.id]={ini_filename="spawn_ini",active_section="remark@wait"}
 return npc
end
local life={}
function life:object(id) assert(type(id)=="number");return objects[id] end
function life:level_name(id) return ({[5]="l05_bar",[6]="l06_rostok",[1]="l01_escape"})[id] end
function life:create(section,p,lv,gv,parent)
 assert(type(section)=="string" and type(lv)=="number" and type(gv)=="number" and type(parent)=="number")
 nextid=nextid+1;local se={id=nextid,position=p,m_level_vertex_id=lv,m_game_vertex_id=gv,parent_id=parent,living=true,online=true}
 function se:section_name() return section end
 function se:alive() return self.living end
 function se:brain() return {can_choose_alife_tasks=function(_,v) assert(v==false);self.no_jobs=true end} end
 objects[se.id]=se;local cl=cl_for(se);if parent==1 then actor.inventory[se.id]=cl end;return se
end
function life:teleport_object(id,gv,lv,p)
 assert(type(id)=="number" and type(gv)=="number" and type(lv)=="number" and p.x and p.y and p.z)
 local se=assert(objects[id]);assert(se:section_name():find('cb_s02_',1,true));assert(se.living)
 assert((gv==1700 and lv==30000) or (gv==1900 and lv==60000),'coherent actor tuple required')
 assert(db.offline_objects[id].level_vertex_id==nil and db.spawned_vertex_by_id[id]==nil,'CoC caches must be invalidated before teleport')
 teleport_count=teleport_count+1
 se.m_game_vertex_id=gv;se.m_level_vertex_id=lv;se.position=p;se.online=false
 online[id]=nil;db.storage[id]=nil
end
function life:release(se)
 if deferred then released[se.id]=true;return end
 objects[se.id]=nil;online[se.id]=nil;db.storage[se.id]=nil;actor.inventory[se.id]=nil
end
function alife() return life end
function game_graph() return {valid_vertex_id=function(_,v) return type(v)=="number" and v>0 end,vertex=function(_,v) return {level_id=function() return v>=1900 and 6 or 5 end} end} end
local backing=setmetatable({},{__mode="k"});local proxy=newproxy(true)
getmetatable(proxy).__eq=function() error('No such operator defined',0) end
getmetatable(proxy).__index=function(p,k) return backing[p][k] end
local function wrap(o) if not o then return nil end;local p=newproxy(proxy);backing[p]=o;return p end
level={name=function() return current end,object_by_id=function(id) assert(type(id)=="number");return wrap(online[id]) end,
 patrol_path_exists=function(path) return ANCHORS[path]~=nil end,valid_vertex=function(v) return type(v)=="number" and v>0 and v<1000000 end,
 vertex_position=function(v) for _,a in pairs(ANCHORS) do if a.lv==v then return pos(unpack(a.xyz)) end end;return pos() end,
 map_has_object_spot=function(id,kind) return marks[id] and 1 or 0 end,
 map_add_object_spot_ser=function(id,kind,label) marks[id]=true end,
 map_remove_object_spot=function(id) marks[id]=nil end}
function patrol(path)
 local a=assert(ANCHORS[path]);return {count=function() return a.count end,level_vertex_id=function() return a.lv end,game_vertex_id=function() return a.gv end,point=function() return pos(unpack(a.xyz)) end}
end
db={actor=actor,storage={},offline_objects={},spawned_vertex_by_id={}}
function ini_file(name) return {filename=name} end
modules={stype_stalker=1}
xr_logic={configure_schemes=function(n,ini,filename) local st=db.storage[n:id()];st.ini=ini;st.ini_filename=filename end,
 activate_by_section=function(n,ini,section) db.storage[n:id()].active_section=section end,
 switch_to_section=function(n,ini,section) db.storage[n:id()].active_section=section end}
game={translate_string=function(s) return s end}
function log1(s) logs[#logs+1]=s end
function flush1() end
function time_global() return now end
function RegisterScriptCallback(name,f) callbacks[name]=f end
function system_ini() return {section_exist=function() return true end} end
local god=0
function get_console() return {execute=function(_,cmd) assert(cmd=='g_god on');god=god+1 end} end
local pet=life:create('bar_dolg_general_petrenko_stalker',pos(),30000,1700,65535)
local vor=life:create('bar_dolg_leader',pos(),30000,1700,65535)
function get_story_object_id(name) return ({bar_dolg_general_petrenko_stalker=pet.id,bar_dolg_leader=vor.id})[name] end
local function fresh()
 local env=setmetatable({},{__index=_G});env.this=env
 local chunk=assert(loadfile(SCRIPT));setfenv(chunk,env);chunk();cb_s02=env;env.on_game_start();return env
end
local function sync_clients()
 for _,se in pairs(objects) do
  if not online[se.id] and se.m_game_vertex_id==(current=='l05_bar' and 1700 or 1900) then cl_for(se) end
 end
end
local function advance(cb) now=now+1000;sync_clients();cb.actor_on_update() end
local cb=fresh();assert(cb.start());local s=cb.status();assert(god==1 and s.stage=='CB2_NotStarted')
local initial=#logs;assert(cb.start());assert(god==1 and #logs==initial+1)
assert(not s.ids.plan and not s.ids.korsar and root.cb_s01.flags.sentinel)
assert(not cb.petrenko_report(actor,online[vor.id]));assert(cb.petrenko_report(actor,online[pet.id]));assert(s.stage=='CB2_Arsenal')
cb.choose_refuse(actor,online[vor.id]);assert(s.flags.CB2_Legend=='refused' and not cb.can_accept())
root=copy(root);cb=fresh();s=cb.status();assert(s.stage=='CB2_Arsenal')
cb.choose_half(actor,online[vor.id]);assert(s.flags.CB2_Legend=='half')
cb.choose_legend(actor,online[vor.id]);assert(s.flags.CB2_Legend=='legend')
assert(not cb.accept_deal(actor,online[pet.id]));assert(cb.accept_deal(actor,online[vor.id]));assert(s.stage=='CB2_Deal' and actor.inventory[s.ids.plan])
local plan=s.ids.plan;assert(not cb.accept_deal(actor,online[vor.id]))
advance(cb);local ids={s.ids.korsar,s.ids.mrakobes,s.ids.bulba};assert(ids[1] and ids[2] and ids[3])
assert(not objects[ids[1]].inv and objects[ids[2]].inv and objects[ids[3]].inv)
for _,id in ipairs(ids) do assert(objects[id].no_jobs and db.storage[id].active_section=='remark@wait') end
assert(not cb.follow(actor,online[pet.id]));assert(cb.follow(actor,online[ids[2]]));advance(cb)
for _,id in ipairs(ids) do assert(db.storage[id].active_section=='beh@follow') end
local count=nextid
root=copy(root);cb=fresh();cb.actor_on_first_update();s=cb.status();assert(s.flags.CB2_Following and nextid==count and move_calls==0)
-- Follow uses navigation, never per-tick same-level teleport or client set-position.
advance(cb);advance(cb);assert(teleport_count==0 and move_calls==0)
for _,id in ipairs(ids) do db.offline_objects[id]={level_vertex_id=999};db.spawned_vertex_by_id[id]=999 end
current='l06_rostok';root=copy(root);cb=fresh();cb.actor_on_first_update();s=cb.status();assert(teleport_count==1 and nextid==count)
-- Reload halfway through a transfer: persisted server graph IDs are the queue, not locals.
root=copy(root);cb=fresh();advance(cb);advance(cb);advance(cb);s=cb.status()
assert(teleport_count==3 and s.flags.CB2_VisitedWild and not s.flags.CB2_RoundTrip and nextid==count)
for _,id in ipairs(ids) do assert(objects[id].m_game_vertex_id==1900 and db.storage[id].active_section=='beh@follow') end
-- Pause is saved; an uncommanded companion must not cross a level.
assert(cb.wait(actor,online[ids[2]]));advance(cb);assert(not s.flags.CB2_Following)
current='l05_bar';root=copy(root);cb=fresh();cb.actor_on_first_update();assert(teleport_count==3)
current='l06_rostok';cb.actor_on_first_update();assert(cb.follow(actor,online[ids[2]]))
for _,id in ipairs(ids) do db.offline_objects[id]={level_vertex_id=888};db.spawned_vertex_by_id[id]=888 end
current='l05_bar';cb.actor_on_first_update();advance(cb);advance(cb);advance(cb);s=cb.status()
assert(teleport_count==6 and s.flags.CB2_RoundTrip and s.stage=='CB2_Deal' and s.ids.plan==plan and nextid==count)
local before=#logs;advance(cb);assert(#logs==before)
-- Dead Korsar is not teleported/recreated, while the two protected characters remain.
objects[ids[1]].living=false;advance(cb);assert(s.flags.CB2_KorsarDead and nextid==count)
-- Corrupt/reused tracked ID cannot be deleted by reset.
local oldK=objects[ids[1]];objects[ids[1]]={id=ids[1],section_name=function() return 'foreign_npc' end}
deferred=true;cb.reset();assert(s.resetting and objects[pet.id] and root.cb_s01.flags.sentinel)
root=copy(root);cb=fresh();s=cb.status();assert(s.resetting)
deferred=false;for id in pairs(released) do if objects[id] then life:release(objects[id]) end end;advance(cb)
assert(not root.cb_s02 and root.cb_s01.flags.sentinel and objects[pet.id] and objects[vor.id] and objects[ids[1]])
-- A missing critical NPC fails, with no silent replacement or trust decision.
assert(cb.start());cb.petrenko_report(actor,online[pet.id]);cb.choose_half(actor,online[vor.id]);cb.accept_deal(actor,online[vor.id]);advance(cb)
s=cb.status();cb.follow(actor,online[s.ids.mrakobes]);objects[s.ids.bulba]=nil;online[s.ids.bulba]=nil;advance(cb)
assert(s.stage=='CB2_Failed' and not s.flags.CB2_Following and s.flags.CB_TrustKnown==false)
-- Compile graph, check native/player turn parity and all handlers/labels.
local phrases=0
for _,init in ipairs({'petrenko','voronin','korsar','mrakobes','bulba'}) do
 local graph={};local d={AddPhrase=function(_,label,id,parent)
  assert(STRINGS[label],label);assert(not graph[id]);assert(id=='0' or graph[parent])
  local depth=id=='0' and ((init=='petrenko' or init=='voronin') and 1 or 0) or graph[parent]+1
  assert((PLAYERS[label] or false)==(depth%2==1),'speaker '..label)
  graph[id]=depth;phrases=phrases+1
  return {GetPhraseScript=function() return {AddAction=function(_,n) assert(type(cb[n:match('%.(.+)$')])=='function') end,AddPrecondition=function(_,n) assert(type(cb[n:match('%.(.+)$')])=='function') end,SetScriptText=function(_,n) assert(type(cb[n:match('%.(.+)$')])=='function') end} end}
 end};cb['init_'..init](d)
end
for _,line in ipairs(logs) do assert(not line:find('ERROR',1,true),line) end
print('CB_S02: native identities, refusal/retry/legend, unique plan, state isolation, follow/wait, both level directions + mid-transfer reload, ID reuse/reset, deaths, graph '..phrases..' phrases OK (mock API, not AI navigation)')
