-- Uses the real battle module plus the API-shaped world above. Navigation remains an in-game check.
local saved_patrol=patrol
function patrol(path)
 local points=BATTLE_ANCHORS[path]
 if not points then return saved_patrol(path) end
 return {count=function() return #points end,point=function(_,i) return pos(unpack(points[i+1].xyz)) end,
 level_vertex_id=function(_,i) return points[i+1].lv end,game_vertex_id=function(_,i) return points[i+1].gv end}
end
for path,points in pairs(BATTLE_ANCHORS) do for _,a in ipairs(points) do scout_cells[a.lv]=pos(unpack(a.xyz)) end;ANCHORS[path]=ANCHORS[path] or {lv=points[1].lv,gv=points[1].gv,count=#points,xyz=points[1].xyz} end
local saved_vertex_id=level.vertex_id
local saved_direction=level.vertex_in_direction
function level.vertex_in_direction(lv,dir,radius)
 if lv~=BATTLE_ANCHORS.ros_smart_stalker_killers1_guard_3_walk[1].lv then return saved_direction(lv,dir,radius) end
 local index=math.floor((math.atan2(dir.z,dir.x)+math.pi)*8/math.pi+.5)
 local id=820000+index;local a=level.vertex_position(lv)
 scout_cells[id]=pos(a.x+dir.x*radius,a.y,a.z+dir.z*radius);return id
end
local stair=pos(-232.4,4.5505,47.6);scout_cells[17233]=stair
function level.vertex_id(p) if p:distance_to_sqr(stair)<1 then return 810000 end;return saved_vertex_id(p) end
function create_ini_file(body) assert(body:find('[logic]',1,true));return {body=body} end
local commands,checkpoint,files={},nil,true
function getFS() return {exist=function(_,root,name) assert(root=='$game_saves$');return files and name or nil end} end
function get_console() return {
 execute=function(_,cmd) commands[#commands+1]=cmd;if cmd=='save cb_s02_stroyka_2b' then checkpoint=copy(root) end end,
 execute_deferred=function(_,cmd) commands[#commands+1]='deferred:'..cmd end} end
local direction=pos(0,0,1)
function device() return {cam_pos=actor:position(),cam_dir=direction} end
function actor:active_item() return self.active_weapon and {section=function() return actor.active_weapon end} end
function actor:force_set_goodwill(v,npc) assert(v==1000 or v==0 or v==-5000) end
local old_cl_for=cl_for
-- Existing fixture constructor is closed over by life:create; augment each returned client here.
local original_create=life.create
function life:create(...)
 local se=original_create(self,...);local npc=online[se.id]
 function npc:force_set_goodwill(v,n) se.relations=se.relations or {};se.relations[n:id()]=v end
 function npc:kill(who) assert(who:id()==1);se.living=false end
 function npc:level_vertex_id() return se.m_level_vertex_id end
 function npc:game_vertex_id() return se.m_game_vertex_id end
 function npc:explode(delay) assert(delay==0);se.exploded=true end
 return se
end
current='l06_rostok';actor.scene_pos=pos(unpack(center.xyz))
local function setup()
 actor.scene_pos=pos(unpack(center.xyz))
 if root.cb_s02 then cb.reset() end
 assert(cb.start());s=cb.status();s.stage='CB2_Ambush'
 s.scene={active=true,phase='ready',isolated={},blockers={},originals={},aligned={},placed={}}
 for _,role in ipairs({'korsar','mrakobes','bulba'}) do
  local a=ANCHORS[cb_s02_scene_sites.config.positions[role]]
  local se=life:create('cb_s02_'..role,pos(unpack(a.xyz)),a.lv,a.gv,65535);s.ids[role]=se.id;s.created[role]=true;s.scene.aligned[role]=true
 end
 return s
end
local function step(ms) now=now+(ms or 1000);cb_s02_battle.update(s) end
local function arrive()
 direction=pos(0,0,1);assert(cb.debug_arrival());assert(#s.battle.ids==8)
 for i=1,8 do assert(cb_s02_battle.owns(s,s.battle.ids[i]));assert(not s.scene.isolated[s.battle.ids[i]]) end
 cb_s02_battle.update(s)
end
setup();assert(cb.can_trade() and cb.can_tripwire() and cb.can_scene_cancel())
local grenade=life:create('grenade_f1',actor:position(),16389,1901,1)
assert(cb.place_tripwire(actor,online[s.ids.bulba]) and not objects[grenade.id] and s.flags.CB2_TripwireSource=='actor')
assert(not cb.place_tripwire(actor,online[s.ids.bulba]))
assert(cb.begin_trade(actor,online[s.ids.mrakobes]));assert(checkpoint.cb_s02.battle.phase=='checkpoint')
for _=1,29 do step() end;assert(s.battle.phase=='arrival' and #s.battle.ids==0)
-- Looking at the southern spawn must defer appearance even after the timer.
direction=pos(0,0,-1);step();assert(s.battle.phase=='arrival' and #s.battle.ids==0)
direction=pos(0,0,1);step();assert(s.battle.phase=='approach' and #s.battle.ids==8)
assert(not cb.can_scene_cancel());local count=nextid;step();assert(nextid==count)
local first=online[s.battle.ids[1]];assert(objects[first:id()].relations[1]==0)
cb.npc_on_hit_callback(first,0.2,nil,actor,0)
assert(s.stage=='CB2_Fight' and s.flags.CB2_StrikeWindow=='A' and not s.flags.CB2_CommanderKnifed)
assert(objects[first:id()].relations[1]==-5000)
assert(cb.debug_reset_battle() and commands[#commands]=='deferred:load cb_s02_stroyka_2b')
-- Loading a battle save requests full deferred rollback; it never creates another delegation.
count=nextid;assert(cb_s02_battle.first_update(s));step();assert(nextid==count and commands[#commands]=='deferred:load cb_s02_stroyka_2b')
files=false;s.battle.rollback_pending=nil;assert(cb_s02_battle.first_update(s));assert(s.battle.rollback_blocked);files=true
-- Window B and close-range knife: immediate commander kill, marker removal, one transition.
setup();assert(cb.place_tripwire(actor,online[s.ids.bulba]) and s.flags.CB2_TripwireSource=='bulba');arrive()
assert(cb.debug_window('B'));local commander=online[s.battle.ids[1]]
assert(marks[commander:id()].blue_location=='CB2_COMMANDER')
actor.active_weapon='wpn_knife';actor.scene_pos=copy(commander:position())
cb.npc_on_hit_callback(commander,0.1,nil,actor,0)
assert(s.flags.CB2_CommanderKnifed and not commander:alive() and not marks[commander:id()].blue_location)
-- The stair trigger fires once and never through the floor; upper deaths pin Bulba sitting.
local victim=online[s.battle.ids[5]];victim.client_position=pos(-228.2,4.55,42);step();assert(not s.battle.tripwire_spent)
victim.client_position=pos(-228.2,8.92916,42);step();assert(s.battle.tripwire_spent and not victim:alive())
count=nextid;step();assert(nextid==count,'tripwire must not create another grenade')
for i=1,4 do objects[s.battle.ids[i]].living=false end
step();assert(s.flags.CB2_BulbaWounded and db.storage[s.ids.bulba].ini.body:find('anim = sit',1,true))
root=copy(root);cb=fresh();s=cb.status();s.battle.rollback_pending=nil;s.battle.rollback_blocked=nil
for i=5,8 do objects[s.battle.ids[i]].living=false end
objects[s.ids.korsar].living=false;s.flags.CB2_KorsarDead=true
step();assert(s.stage=='CB2_Aftermath');assert(not cb_s02_battle.first_update(s))
step();assert(db.storage[s.ids.bulba].ini.body:find('combat_ignore_cond = true',1,true))
assert(objects[s.ids.bulba].inv)
-- C fires automatically after line 011; ranged attacks in B never get knife credit.
setup();actor.active_weapon='wpn_ak74';arrive()
-- Advance the real trade gate with independently authored route endpoints.
for i=1,8 do
 local path,index
 if i<=4 then path='ros_smart_stalker_killers1_walker_1_walk';index=({1,2,4,7})[i]
 elseif i==6 then path='ros_smart_stalker_killers1_home_3';index=1
 elseif i==8 then path='ros_smart_stalker_killers1_guard_2_walk';index=1
 elseif i==7 then path='ros_smart_stalker_killers1_guard_1_walk';index=1 end
 online[s.battle.ids[i]].client_position=path and pos(unpack(BATTLE_ANCHORS[path][index].xyz)) or copy(stair)
end
step();assert(s.battle.phase=='trade' and s.battle.line==1 and s.flags.CB2_StrikeWindow=='A')
while s.battle.line<6 do step(1500) end
assert(s.flags.CB2_StrikeWindow=='B' and s.flags.CB2_CommanderIdentified)
for _=1,4 do step(1500) end;assert(s.battle.line==6,'oath must remain visible for 7 seconds')
step(1000);assert(s.battle.line==7)
while s.stage~='CB2_Fight' do step(1500) end
assert(s.flags.CB2_StrikeWindow=='C' and s.battle.line==12)
setup();actor.scene_pos=pos(unpack(center.xyz));actor.active_weapon='wpn_ak74';arrive();assert(cb.debug_window('C'))
for _=1,5 do step() end
assert(s.stage=='CB2_Fight' and s.flags.CB2_StrikeWindow=='C' and not s.flags.CB2_CommanderKnifed)
setup();actor.scene_pos=pos(unpack(center.xyz));arrive();assert(cb.debug_window('B'))
cb.npc_on_hit_callback(online[s.battle.ids[2]],0.2,nil,actor,0)
assert(s.stage=='CB2_Fight' and not s.flags.CB2_CommanderKnifed)
cb.reset();assert(root.cb_s01.flags.sentinel)
print('CB_S02 battle2b: checkpoint-before-arrival, out-of-view timer, 8 unique durable IDs, neutral/hostile transition, windows A/B/C, knife commander, marker lifetime, tripwire inventory/floors/one-shot, wounded Bulba reload, aftermath, deferred full rollback/missing checkpoint freeze OK (mock API, native paths/combat pending)')
