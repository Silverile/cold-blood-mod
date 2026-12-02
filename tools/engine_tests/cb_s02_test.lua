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
local scout_cells,scout_keys={},{}
local block_scout_nav=false
local disconnected_scout_nav=false
local function pos(x,y,z) return vector():set(x or 70,y or 0,z or 140) end
local actor={inventory={},enemies={}}
game_object={enemy=1,friend=0}
function IsStalker(obj) return obj and obj:section()~="cb_s02_base_map" end
function IsMonster(obj) return false end
function actor:relation(enemy) return self.enemies[enemy:id()] and game_object.enemy or game_object.friend end
function actor:id() return 1 end
function actor:position() return self.scene_pos or pos() end
function actor:level_vertex_id() return current=="l05_bar" and 30000 or 60000 end
function actor:game_vertex_id() return current=="l05_bar" and 1700 or 1900 end
function actor:object(section) for _,o in pairs(self.inventory) do if o:section()==section then return o end end end
function actor:give_game_news(...) end
function actor:force_set_goodwill(v,npc) assert(v==1000 and type(npc:id())=="number") end
local function cl_for(se)
 local cached=db.offline_objects[se.id]
 local npc={client_position=copy(cached and cached.level_vertex_id and cached.fixture_position or se.position)}
 if cached then cached.level_vertex_id=nil end -- xr_motivator restores BEFORE npc_on_net_spawn
 function npc:id() return se.id end
 function npc:section() return se:section_name() end
 function npc:alive() return se.living end
 function npc:position() return self.client_position end
 function npc:invulnerable(b) assert(type(b)=="boolean");se.inv=b end
 function npc:force_set_goodwill(v,n)
  assert((v==1000 and n:id()==1) or (v==-5000 and n:id()~=1))
  se.relations=se.relations or {};se.relations[n:id()]=v
 end
 function npc:relation(other) return se.relations and se.relations[other:id()]==-5000 and game_object.enemy or game_object.friend end
 function npc:get_visual_name() return se.visual or 'actors\\stalker_neutral\\stalker_neutral_1' end
 function npc:set_visual_name(v) assert(type(v)=='string' and v:find('actors\\stalker_merc\\stalker_merc2',1,true));se.visual=v end
 function npc:best_enemy() return se.selected_enemy and online[se.selected_enemy] end
 function npc:accessible(v) assert(type(v)=="number");return level.valid_vertex(v) end
 function npc:memory_visible_objects()
  local i=0
  return function() i=i+1;local id=se.visible and se.visible[i];if id and online[id] then return {object=function() return online[id] end} end end
 end
 function npc:set_npc_position(p) move_calls=move_calls+1;npc.client_position=copy(p);se.position=copy(p) end
 online[se.id]=npc;db.storage[se.id]={ini_filename="spawn_ini",active_section="remark@wait"}
 return npc
end
local life={}
function life:object(id) assert(type(id)=="number");return objects[id] end
function life:level_name(id) return ({[5]="l05_bar",[6]="l06_rostok",[1]="l01_escape"})[id] end
function life:create(section,p,lv,gv,parent)
 assert(type(section)=="string" and type(lv)=="number" and type(gv)=="number" and type(parent)=="number")
 nextid=nextid+1;local se={id=nextid,position=p,m_level_vertex_id=lv,m_game_vertex_id=gv,parent_id=parent,living=true,online=true,allow_online=true,allow_offline=true,offline_move=true}
 function se:section_name() return section end
 function se:alive() return self.living end
 function se:move_offline(v) if v==nil then return self.offline_move end;assert(type(v)=="boolean");self.offline_move=v end
 function se:brain() return {can_choose_alife_tasks=function(_,v) assert(v==false);self.no_jobs=true end} end
 objects[se.id]=se;local cl=cl_for(se);if parent==1 then actor.inventory[se.id]=cl end;return se
end
function life:teleport_object(id,gv,lv,p)
 assert(type(id)=="number" and type(gv)=="number" and type(lv)=="number" and p.x and p.y and p.z)
 local se=assert(objects[id]);assert(se:section_name():find('cb_s02_',1,true));assert(se.living)
 local anchored=false;for _,a in pairs(ANCHORS) do if a.gv==gv and a.lv==lv then anchored=true end end
 assert(anchored or (gv==1700 and lv==30000) or (gv==1900 and lv==60000),'coherent actor or authored patrol tuple required')
 assert((not db.offline_objects[id] or db.offline_objects[id].level_vertex_id==nil) and db.spawned_vertex_by_id[id]==nil,'CoC caches must be invalidated before teleport')
 teleport_count=teleport_count+1
 -- xr_motivator:net_destroy rewrites the old vertex AFTER caller invalidation.
 if online[id] and se.m_game_vertex_id>=1900 and gv>=1900 then db.offline_objects[id]={level_vertex_id=se.m_level_vertex_id,fixture_position=copy(online[id]:position())} end
 se.m_game_vertex_id=gv;se.m_level_vertex_id=lv;se.position=p;se.online=false
 online[id]=nil;db.storage[id]=nil
end
function life:release(se)
 if deferred then released[se.id]=true;return end
 objects[se.id]=nil;online[se.id]=nil;db.storage[se.id]=nil;actor.inventory[se.id]=nil
end
function life:set_switch_online(id,v) assert(type(v)=='boolean');objects[id].allow_online=v end
function life:set_switch_offline(id,v) assert(type(v)=='boolean');objects[id].allow_offline=v end
cse_alife_object={can_switch_online=function(o) return o.allow_online end,can_switch_offline=function(o) return o.allow_offline end}
function alife() return life end
axr_companions={companion_squads={}}
SIMBOARD={smarts_by_names={}}
for _,name in ipairs({'ros_smart_stalker_killers1','ros_smart_stalker_bandits1','ros_smart_poltergeist2'}) do
 SIMBOARD.smarts_by_names[name]={respawn_params={sentinel=name},name=function() return name end}
end
function get_object_story_id(id) return objects[id] and objects[id].story or nil end
function game_graph() return {valid_vertex_id=function(_,v) return type(v)=="number" and v>0 end,vertex=function(_,v) return {level_id=function() return v>=1900 and 6 or 5 end} end} end
local backing=setmetatable({},{__mode="k"});local proxy=newproxy(true)
getmetatable(proxy).__eq=function() error('No such operator defined',0) end
getmetatable(proxy).__index=function(p,k) return backing[p][k] end
local function wrap(o) if not o then return nil end;local p=newproxy(proxy);backing[p]=o;return p end
level={name=function() return current end,object_by_id=function(id) assert(type(id)=="number");return wrap(online[id]) end,
 patrol_path_exists=function(path) return ANCHORS[path]~=nil end,valid_vertex=function(v) return type(v)=="number" and v>0 and v<1000000 end,
 vertex_position=function(v) if scout_cells[v] then return scout_cells[v] end;for _,a in pairs(ANCHORS) do if a.lv==v then return pos(unpack(a.xyz)) end end;return pos() end,
 map_has_object_spot=function(id,kind) return marks[id] and marks[id][kind] and 1 or 0 end,
 map_add_object_spot_ser=function(id,kind,label) marks[id]=marks[id] or {};marks[id][kind]=label end,
 map_remove_object_spot=function(id,kind) if marks[id] then marks[id][kind]=nil end end}
function level.vertex_id(p) return actor:level_vertex_id() end
function level.vertex_in_direction(base,direction,radius)
 if scout_cells[base] then return disconnected_scout_nav and base or actor:level_vertex_id() end
 if block_scout_nav then return base end
 local key=base..':'..string.format('%.3f %.3f %.3f',direction.x,direction.z,radius)
 local id=scout_keys[key]
 if not id then
  id=800000;for _ in pairs(scout_cells) do id=id+1 end;scout_keys[key]=id
  local p=level.vertex_position(base)
  -- Deliberately offer a wrong-floor cell first: production must reject it.
  scout_cells[id]=pos(p.x+direction.x*radius,p.y+((direction.x>.99 and radius==2) and 3 or 0),p.z+direction.z*radius)
 end
 return id
end
function level.iterate_online_objects(f)
 for _,obj in pairs(online) do if f(wrap(obj)) then return end end
end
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
local scene_saves=0
function get_console() return {execute=function(_,cmd) if cmd=='g_god on' then god=god+1 else assert(cmd=='save cb_s02_stroyka_2a');scene_saves=scene_saves+1 end end} end
local pet=life:create('bar_dolg_general_petrenko_stalker',pos(),30000,1700,65535)
local vor=life:create('bar_dolg_leader',pos(),30000,1700,65535)
function get_story_object_id(name) return ({bar_dolg_general_petrenko_stalker=pet.id,bar_dolg_leader=vor.id})[name] end
local function fresh()
 local battle_env=setmetatable({},{__index=_G});local battle_chunk=assert(loadfile(BATTLE_SCRIPT));setfenv(battle_chunk,battle_env);battle_chunk();cb_s02_battle=battle_env
 local site_env=setmetatable({},{__index=_G});local site_chunk=assert(loadfile(SCENE_SITES_SCRIPT));setfenv(site_chunk,site_env);site_chunk();cb_s02_scene_sites=site_env
 local scene_env=setmetatable({},{__index=_G});local scene_chunk=assert(loadfile(SCENE_SCRIPT));setfenv(scene_chunk,scene_env);scene_chunk();cb_s02_scene=scene_env
 local env=setmetatable({},{__index=_G});env.this=env
 local chunk=assert(loadfile(SCRIPT));setfenv(chunk,env);chunk();cb_s02=env;env.on_game_start();return env
end
local function sync_clients()
 for _,se in pairs(objects) do
  local parent=se.group_id and objects[se.group_id] or se
  if parent.allow_online==false and parent.allow_offline then
   se.online=false;parent.online=false;online[se.id]=nil;db.storage[se.id]=nil
  elseif not online[se.id] and ((se.m_game_vertex_id>=1900 and current=='l06_rostok') or (se.m_game_vertex_id<1900 and current=='l05_bar')) and not se.squad_members then
   se.online=true;local npc=cl_for(se)
   if callbacks.npc_on_net_spawn then callbacks.npc_on_net_spawn(npc,se) end
  end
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
local function logged(fragment) for i=#logs,1,-1 do if logs[i]:find(fragment,1,true) then return true end end;return false end
advance(cb);local ids={s.ids.korsar,s.ids.mrakobes,s.ids.bulba};assert(ids[1] and ids[2] and ids[3])
assert(not objects[ids[1]].inv and objects[ids[2]].inv and objects[ids[3]].inv)
for _,id in ipairs(ids) do assert(objects[id].no_jobs and db.storage[id].active_section=='remark@wait') end
for i,role in ipairs({'KORSAR','MRAKOBES','BULBA'}) do
 assert(marks[ids[i]].blue_location=='CB_S02_'..role and not marks[ids[i]].secondary_task_location)
end
-- Existing saves retain old task markers; migrate only our squad's markers.
marks[ids[1]].blue_location=nil;marks[ids[1]].secondary_task_location='old';s.markers[ids[1]]=true
advance(cb)
assert(marks[ids[1]].blue_location=='CB_S02_KORSAR' and not marks[ids[1]].secondary_task_location)
assert(marks[pet.id].secondary_task_location=='CB_S02_TOPIC_P')
assert(not cb.follow(actor,online[pet.id]));assert(cb.follow(actor,online[ids[2]]));advance(cb)
for _,id in ipairs(ids) do assert(db.storage[id].active_section=='beh@follow') end
-- Revision1 saves rebind combat and replace only live client visuals, preserving identities/health.
local merc=life:create('merc_test_enemy',pos(),30000,1700,65535)
local friend=life:create('friendly_test_npc',pos(),30000,1700,65535)
local attacker=life:create('neutral_attacker_test',pos(),30000,1700,65535)
actor.enemies[merc.id]=true
for _,id in ipairs(ids) do objects[id].visible={merc.id,friend.id,ids[2]};objects[id].health=.4;objects[id].visual='actors\\stalker_neutral\\stalker_neutral_1';db.storage[id].cb_s02_revision=1 end
local pre_migration=nextid;advance(cb)
for _,id in ipairs(ids) do
 assert(objects[id].visual:find('stalker_merc2',1,true) and objects[id].health==.4 and db.storage[id].cb_s02_revision==2)
 assert(online[id]:relation(online[merc.id])==game_object.enemy)
 assert(online[id]:relation(online[friend.id])~=game_object.enemy)
 assert(online[id]:relation(online[ids[2]])~=game_object.enemy)
end
assert(nextid==pre_migration)
assert(callbacks.actor_on_hit_callback)
callbacks.actor_on_hit_callback(actor,0,pos(),online[attacker.id],0);assert(not s.actor_attacker)
callbacks.actor_on_hit_callback(actor,1,pos(),online[ids[2]],0);assert(not s.actor_attacker)
callbacks.actor_on_hit_callback(actor,1,pos(),online[attacker.id],0);assert(s.actor_attacker.id==attacker.id)
root=copy(root);cb=fresh();s=cb.status();advance(cb)
for _,id in ipairs(ids) do assert(online[id]:relation(online[attacker.id])==game_object.enemy) end
local count=nextid
root=copy(root);cb=fresh();cb.actor_on_first_update();s=cb.status();assert(s.flags.CB2_Following and nextid==count and move_calls==0)
-- Follow uses navigation, never per-tick same-level teleport or client set-position.
advance(cb);advance(cb);assert(teleport_count==0 and move_calls==0)
for _,id in ipairs(ids) do db.offline_objects[id]={level_vertex_id=999};db.spawned_vertex_by_id[id]=999 end
current='l06_rostok';root=copy(root);cb=fresh();cb.actor_on_first_update();s=cb.status();assert(teleport_count==1 and nextid==count)
-- Reload halfway through a transfer: persisted server graph IDs are the queue, not locals.
root=copy(root);cb=fresh();advance(cb);advance(cb);advance(cb);s=cb.status()
assert(teleport_count==3 and s.flags.CB2_VisitedWild and not s.flags.CB2_RoundTrip and nextid==count,table.concat(logs,'\n'))
for _,id in ipairs(ids) do assert(objects[id].m_game_vertex_id==1900 and db.storage[id].active_section=='beh@follow') end
-- Pause is saved; an uncommanded companion must not cross a level.
assert(cb.wait(actor,online[ids[2]]));advance(cb);assert(not s.flags.CB2_Following and not s.actor_attacker)
callbacks.actor_on_hit_callback(actor,1,pos(),online[friend.id],0);assert(not s.actor_attacker)
current='l05_bar';root=copy(root);cb=fresh();cb.actor_on_first_update();assert(teleport_count==3)
current='l06_rostok';cb.actor_on_first_update();assert(cb.follow(actor,online[ids[2]]))
for _,id in ipairs(ids) do db.offline_objects[id]={level_vertex_id=888};db.spawned_vertex_by_id[id]=888 end
current='l05_bar';cb.actor_on_first_update();advance(cb);advance(cb);advance(cb);s=cb.status()
assert(teleport_count==6 and s.flags.CB2_RoundTrip and s.stage=='CB2_Deal' and s.ids.plan==plan and nextid==count)
local before=#logs;advance(cb);assert(#logs==before)
-- Scouting carry: only explicit successful arrival, three separated same-floor nav cells.
friend.position=pos(71.732,0,141) -- a live bystander occupies one otherwise-eligible cell
online[friend.id].client_position=copy(friend.position)
local request={level='l05_bar',x=70,y=0,z=140,level_vertex=30000}
local moved_before=move_calls
-- Hostile destination and already-fighting members must not be force-transformed.
assert(not cb.scout_arrival(request) and move_calls==moved_before and s.scout_blocked)
merc.position=pos(2000,0,2000);attacker.position=pos(2000,0,2000)
online[merc.id].client_position=copy(merc.position);online[attacker.id].client_position=copy(attacker.position)
objects[ids[2]].selected_enemy=merc.id
assert(not cb.scout_arrival(request) and move_calls==moved_before)
objects[ids[2]].selected_enemy=nil
assert(cb.scout_arrival(request));assert(move_calls==moved_before+3 and not s.scout_request)
local used={}
for _,id in ipairs(ids) do
 local p=objects[id].position;assert(math.abs(p.y-.15)<.001 and p:distance_to_sqr(friend.position)>1.44)
 for _,other in ipairs(used) do assert(p:distance_to_sqr(other)>=1.44) end
 used[#used+1]=p
end
local carried=move_calls;advance(cb);advance(cb);assert(move_calls==carried)
assert(cb.scout_carry(false));root=copy(root);cb=fresh();s=cb.status()
assert(s.flags.CB2_ScoutCarry==false and not cb.scout_arrival(request) and move_calls==carried)
assert(cb.scout_carry(true))
s.scene={active=true};assert(not cb.scout_arrival(request));s.scene=nil
assert(cb.wait(actor,online[ids[2]]));assert(not cb.scout_arrival(request));assert(cb.follow(actor,online[ids[2]]))
-- Unsafe/no-free-cell requests expire without stacking the party on the actor.
disconnected_scout_nav=true;assert(cb.scout_arrival(request));assert(move_calls==carried);s.scout_request=nil;disconnected_scout_nav=false
block_scout_nav=true;assert(cb.scout_arrival(request));assert(move_calls==carried)
for _=1,18 do advance(cb) end
assert(not s.scout_request and move_calls==carried);block_scout_nav=false
-- Arrival request survives module/state reload while native cross-level transfers run as before.
current='l06_rostok';request.level=current;request.level_vertex=60000
friend.position=pos(70,0,140);actor.enemies[friend.id]=true
online[friend.id].client_position=copy(friend.position)
local before_block=teleport_count
assert(not cb.scout_arrival(request));advance(cb);advance(cb)
assert(teleport_count==before_block,'normal cross-level loop must not bypass an unsafe scouting destination')
actor.enemies[friend.id]=nil;friend.position=pos(2000,0,2000)
online[friend.id].client_position=copy(friend.position)
assert(cb.scout_arrival(request));advance(cb)
root=copy(root);cb=fresh();s=cb.status();for _=1,5 do advance(cb) end
assert(not s.scout_request and nextid==count)
for _,id in ipairs(ids) do assert(objects[id].m_game_vertex_id==1900 and math.abs(objects[id].position.y-.15)<.001) end
current='l05_bar';request.level=current;request.level_vertex=30000
assert(cb.scout_arrival(request));for _=1,5 do advance(cb) end
assert(not s.scout_request and nextid==count)
print('CB_S02 scout safety: hostile destination/combat-owner refusal and disconnected reverse-nav rejection OK (mock API)')
print('CB_S02 scout carry: same-level immediate cells, occupied/wrong-floor rejection, once-only movement, persisted disable, wait/scene exclusion, no-slot expiry and cross-level reload OK (mock API)')
-- Dead Korsar is not teleported/recreated, while the two protected characters remain.
objects[ids[1]].living=false;advance(cb);assert(s.flags.CB2_KorsarDead and nextid==count)
assert(not marks[ids[1]].blue_location and marks[ids[2]].blue_location)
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
-- Scene2a: isolate group roots, preserve/reload flags, staged points, checkpoint and cancellation.
cb.reset();current='l05_bar';actor.scene_pos=nil;assert(cb.start())
cb.petrenko_report(actor,online[pet.id]);cb.choose_legend(actor,online[vor.id]);cb.accept_deal(actor,online[vor.id]);advance(cb)
s=cb.status();cb.follow(actor,online[s.ids.mrakobes]);current='l06_rostok'
for _=1,5 do advance(cb) end
cb.status();assert(logged('plan in_actor_inventory=true parent=1 stored_level=l05_bar'))
assert(logged('plan id='..s.ids.plan..' level=l06_rostok alive=true'))
local center=ANCHORS.ros_smart_stalker_killers1_kamp_1
actor.scene_pos=pos(unpack(center.xyz))
local local_group=life:create('local_merc_group',actor:position(),16389,1901,65535)
online[local_group.id]=nil;db.storage[local_group.id]=nil
local locals={life:create('local_merc_npc',actor:position(),16389,1901,65535),life:create('local_merc_npc2',actor:position(),16389,1901,65535)}
for _,se in ipairs(locals) do se.group_id=local_group.id end
function local_group:squad_members() local i=0;return function() i=i+1;if locals[i] then return {id=locals[i].id} end end end
local_group.allow_offline=false;local_group.offline_move=true
local respawn=SIMBOARD.smarts_by_names.ros_smart_stalker_killers1.respawn_params
local npc_count=nextid;assert(cb.can_scene_prepare())
assert(cb.prepare_scene(actor,online[s.ids.mrakobes]));assert(s.scene.active and not s.flags.CB2_Following)
assert(s.scene.isolated[local_group.id] and not s.scene.isolated[locals[1].id])
assert(not local_group.allow_online and local_group.allow_offline and not local_group.offline_move)
assert(SIMBOARD.smarts_by_names.ros_smart_stalker_killers1.respawn_params.sentinel==nil)
-- A protected story NPC blocks progress without being disabled or deleted.
local vip=life:create('story_test_npc',actor:position(),16389,1901,65535);vip.story='quest_story'
advance(cb);assert(s.scene.phase=='clearing' and vip.allow_online and not s.scene.isolated[vip.id])
life:release(vip)
-- Mimic world reload: original smart config is rebuilt, flags remain in server state.
SIMBOARD.smarts_by_names.ros_smart_stalker_killers1.cb_s02_scene_respawn=nil
SIMBOARD.smarts_by_names.ros_smart_stalker_killers1.respawn_params=respawn
root=copy(root);cb=fresh();s=cb.status()
advance(cb);assert(s.scene.phase=='placing')
local placed_first=s.ids.korsar
-- Server has the authored destination; client is absent until the next scheduler pass.
assert(not online[placed_first] and objects[placed_first].position.x<-200)
advance(cb)
assert(s.scene.phase=='placing' and db.storage[placed_first].active_section=='walker@scene')
assert(online[placed_first]:position().x<-200 and s.scene.aligned.korsar)
-- Callback at spawn must never fall back to remark@wait while other roles are pending.
assert(s.scene.aligned.mrakobes==nil)
for _=1,6 do advance(cb) end
assert(s.scene.phase=='ready' and s.stage=='CB2_Ambush' and scene_saves==1)
-- Scene's early return must not suppress marker repair or client visual migration.
local scene_member=s.ids.mrakobes
marks[scene_member].blue_location=nil;objects[scene_member].visual='actors\\stalker_neutral\\stalker_neutral_1'
advance(cb)
assert(marks[scene_member].blue_location=='CB_S02_MRAKOBES' and objects[scene_member].visual:find('stalker_merc2b',1,true))
assert(not locals[1].online and not local_group.online)
for _,role in ipairs({'mrakobes','bulba'}) do
 local id=s.ids[role];assert(db.storage[id].active_section=='walker@scene' and objects[id].position.y>9 and online[id]:position().y>9)
end
assert(not cb.can_group_orders() and not cb.follow(actor,online[s.ids.mrakobes]))
root=copy(root);cb=fresh();s=cb.status();for _=1,3 do advance(cb) end
assert(scene_saves==1 and s.scene.phase=='ready')
local settled_moves=move_calls
for _=1,3 do advance(cb) end
assert(move_calls==settled_moves,'ready updates must not keep teleporting clients')
-- A newly spawned local intruder is isolated through the callback, not killed.
local intruder=life:create('new_local_intruder',actor:position(),16389,1901,65535)
callbacks.npc_on_net_spawn(online[intruder.id],intruder);assert(s.scene.isolated[intruder.id] and not intruder.allow_online)
advance(cb);assert(not intruder.online)
assert(cb.debug_cancel_scene());assert(not s.scene.active and s.flags.CB2_Following and s.stage=='CB2_Deal')
for role,saved in pairs(s.scene.originals) do assert(online[s.ids[role]]:position():distance_to_sqr(saved.position)<.001,'cancel must restore live clients') end
assert(local_group.allow_online and not local_group.allow_offline and local_group.offline_move)
assert(intruder.allow_online and SIMBOARD.smarts_by_names.ros_smart_stalker_killers1.respawn_params==respawn)
assert(objects[locals[1].id] and objects[intruder.id])
-- Snapshot identifiers must not restore permissions onto an unrelated reused server ID.
for _=1,3 do advance(cb) end
assert(cb.prepare_scene(actor,online[s.ids.mrakobes]));advance(cb)
local snapshot=s.scene.isolated[intruder.id];assert(snapshot)
local old_section=intruder.section_name;intruder.section_name=function() return 'unrelated_reused_id' end
intruder.allow_online=false
cb.debug_cancel_scene();assert(intruder.allow_online==false)
intruder.section_name=old_section
cb.reset();assert(root.cb_s01.flags.sentinel and objects[local_group.id])
for _,by_type in pairs(marks) do assert(not by_type.blue_location and not by_type.secondary_task_location) end
print('CB_S02 identity: named blue map/minimap markers, old-save migration, death/reset removal and active-scene repair OK (mock API)')
print('CB_S02 scene2a: stale offline-cache client restore, place/net_spawn/configure during placing, one-shot alignment, upper-floor clients, checkpoint/reload, cancellation positions/ID reuse, isolation/respawn restore OK (mock scheduler, not native A-Life)')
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
print('CB_S02 combat revision2: visual/logic migration preserves ID/health, visible actor enemies, neutral/party filters, hit event across reload, wait filtering OK (mock API)')
print('CB_S02: native identities, refusal/retry/legend, unique plan, state isolation, follow/wait, both level directions + mid-transfer reload, ID reuse/reset, deaths, graph '..phrases..' phrases OK (mock API, not AI navigation)')
