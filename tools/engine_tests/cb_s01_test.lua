local perfEnv=setmetatable({},{__index=_G})
local perfChunk=assert(loadfile(CB_PERF_SCRIPT));setfenv(perfChunk,perfEnv);perfChunk();cb_perf=perfEnv
-- Headless API-shaped regression fixture; not a replacement for CoC runtime tests.
local function copy(t)
    if type(t)~="table" then return t end
    local o={};for k,v in pairs(t) do o[copy(k)]=copy(v) end;return o
end
local root={}
USE_MARSHAL=true
alife_storage_manager={get_state=function() return root end}
local objects,online,logs,callbacks={},{},{},{}
local calls={inventory_passes=0,goodwill_writes=0,brain_writes=0,story_lookups=0,map_checks=0}
local current="l01_escape"
local nextid=100
local actor={inventory={},goodwill={}}
function vector()
    return {set=function(self,x,y,z) self.x=x;self.y=y;self.z=z;return self end,
        distance_to_sqr=function(self,v) return (self.x-v.x)^2+(self.y-v.y)^2+(self.z-v.z)^2 end}
end
local function pos() return vector():set(1,2,3) end
function actor:id() return 1 end
function actor:position() return pos() end
function actor:level_vertex_id() return 5 end
function actor:game_vertex_id() return 7 end
function actor:object(id)
    if type(id)=="string" then for _,obj in pairs(self.inventory) do if obj:section()==id then return obj end end
    else
        local size=0;for _ in pairs(self.inventory) do size=size+1 end
        assert(id>=0 and id<size,"object(number) must be an inventory index")
        local i=0;for _,obj in pairs(self.inventory) do if i==id then return obj end;i=i+1 end
    end
end
function actor:object_count() calls.inventory_passes=calls.inventory_passes+1;local n=0;for _ in pairs(self.inventory) do n=n+1 end;return n end
function actor:give_game_news(...) end
function actor:is_talking() return self.talking or false end
function actor:force_set_goodwill(v,npc) calls.goodwill_writes=calls.goodwill_writes+1;self.goodwill[npc:id()]=v end
local life={}
function life:object(id) return objects[id] end
function life:level_name(id) return current end
function life:create(section,p,lv,gv,parent)
    nextid=nextid+1
    local se={id=nextid,position=p,m_level_vertex_id=lv,m_game_vertex_id=gv,parent=parent,parent_id=parent,section_name=function() return section end,alive=function() return true end}
    function se:brain() return {can_choose_alife_tasks=function(_,value) calls.brain_writes=calls.brain_writes+1;self.choose_tasks=value end} end
    objects[se.id]=se
    local cl={dead=false,goodwill={},id=function() return se.id end,section=function() return section end,alive=function(self) return not self.dead end,
        invulnerable=function(self,v) self.inv=v end,force_set_goodwill=function(self,v,n) calls.goodwill_writes=calls.goodwill_writes+1;self.goodwill[n:id()]=v end,
        set_npc_position=function(self,p) self.moves=(self.moves or 0)+1;se.position=p end}
    cl.visual=section:match('_box$') and ('cb\\s01\\'..section:sub(8)) or 'actors\\test'
    function cl:is_inventory_box() return section:match('_box$')~=nil end
    function cl:position() return se.position end
    function cl:get_visual_name() return self.visual end
    function cl:inv_box_closed(v,reason) assert(type(v)=="boolean" and type(reason)=="string");self.closed=v end
    function cl:inv_box_closed_status() return self.closed or false end
    function cl:inv_box_can_take(v) assert(type(v)=="boolean");self.can_take=v end
    function cl:inv_box_can_take_status() return self.can_take end
    function cl:set_nonscript_usable(v) assert(type(v)=="boolean");self.usable=v end
    function cl:set_tip_text(v) assert(type(v)=="string");self.tip=v end
    function cl:parent() return parent==1 and actor or online[parent] end
    function cl:start_trade(who) assert(who==actor and section=="m_trader");self.trade_opens=(self.trade_opens or 0)+1 end
    function cl:use(who) assert(who==actor and self:is_inventory_box());self.native_opens=(self.native_opens or 0)+1;return true end
    online[se.id]=cl
    db.storage[se.id]={ini_filename="<customdata>",active_section="walker@old_patrol"}
    if parent==1 then actor.inventory[se.id]=cl end
    return se
end
local released={}
local deferRelease=false
local pendingRelease={}
function life:release(se)
    if deferRelease then pendingRelease[se.id]=true;return end
    released[se.id]=true;objects[se.id]=nil;online[se.id]=nil;actor.inventory[se.id]=nil
end
function alife() return life end
function system_ini() return {section_exist=function() return true end} end
function game_graph() return {valid_vertex_id=function() return true end,vertex=function() return {level_id=function() return 1 end} end} end
function patrol(path) return {count=function() return 1 end,level_vertex_id=function() return 5 end,game_vertex_id=function() return 7 end,point=pos} end
local marks={}
-- Distinct userdata wrappers for the same native object; unsupported __eq like luabind.
local backing=setmetatable({},{__mode="k"})
local prototype=newproxy(true)
getmetatable(prototype).__eq=function() error("No such operator defined",0) end
getmetatable(prototype).__index=function(proxy,key) return backing[proxy][key] end
getmetatable(prototype).__newindex=function(proxy,key,value) backing[proxy][key]=value end
local function wrap(obj)
    if not obj then return nil end
    local proxy=newproxy(prototype);backing[proxy]=obj;return proxy
end
level={name=function() return current end,object_by_id=function(id) assert(type(id)=="number");return wrap(online[id]) end,patrol_path_exists=function() return true end,
    valid_vertex=function() return true end,vertex_position=pos,map_has_object_spot=function(id) calls.map_checks=calls.map_checks+1;return marks[id] and 1 or 0 end,
    map_add_object_spot_ser=function(id) marks[id]=true end,map_remove_object_spot=function(id) marks[id]=nil end}
function level.get_target_obj() return nil end
db={actor=actor,storage={}}
game={translate_string=function(id) return id end}
local logicBindings=0
modules={stype_stalker=1}
function ini_file(filename) return {filename=filename} end
xr_logic={switch_to_section=function(npc,ini,section) db.storage[npc:id()].active_section=section end,
    configure_schemes=function(npc,ini,filename,stype,section,gulag)
        logicBindings=logicBindings+1;local st=db.storage[npc:id()];st.ini=ini;st.ini_filename=filename
    end,
    activate_by_section=function(npc,ini,section) db.storage[npc:id()].active_section=section end}
dialogs={free_trade_with_npc=function() end}
function log1(s) logs[#logs+1]=s end
function flush1() end
local fake_now=10000
function time_global() return fake_now end
local godCommands=0
function get_console() return {execute=function(self,command) assert(command=="g_god on");godCommands=godCommands+1 end} end
function RegisterScriptCallback(name,func) callbacks[name]=func end
local function fresh()
    local env=setmetatable({},{__index=_G})
    local chunk=assert(loadfile(CB_SCRIPT));setfenv(chunk,env);chunk();cb_s01=env;env.on_game_start();return env
end
local sid=life:create("m_trader",pos(),5,7,65535)
local sidid=sid.id
function get_story_object_id(name) calls.story_lookups=calls.story_lookups+1;assert(name=="esc_m_trader");return sidid end
local cb=fresh()
assert(cb.start());local s=cb.status()
assert(godCommands==1)
assert(s.stage=="CB_NotStarted" and not s.ids.informant and s.ids.shpala and not s.ids.chup)
assert(objects[s.ids.shpala].parent==65535)
assert(objects[s.ids.orders].parent==1)
local informer=s.ids.shpala
assert(cb.start() and cb.status().ids.shpala==informer)
assert(online[informer].inv and online[informer].goodwill[1]==1000)
assert(objects[informer].choose_tasks==false and online[informer].moves==1)
assert(db.storage[informer].ini_filename=="scripts\\cb_s01\\shpala.ltx")
local bindings=logicBindings;cb.actor_on_first_update();assert(logicBindings==bindings and online[informer].moves==1)
db.storage[informer].ini_filename="scripts\\some_smart_job.ltx";cb.actor_on_first_update()
assert(logicBindings==bindings+1 and online[informer].moves==2)
local markerChecks=calls.map_checks
local settingsWrites=calls.goodwill_writes
for _=1,10 do fake_now=fake_now+100;cb.actor_on_update() end
assert(calls.goodwill_writes==settingsWrites and calls.map_checks==markerChecks)
local passes=calls.inventory_passes;cb.pause(true)
for _=1,20 do fake_now=fake_now+100;cb.actor_on_update() end
assert(calls.inventory_passes==passes and cb.status().stage=="CB_NotStarted")
cb.pause(false)
cb.pass_fail();assert(cb.need_password());cb.pass_correct();assert(cb.need_trap())
cb.trap_fail();assert(cb.blocked() and not cb.need_trap())
current="l03_agroprom";cb.actor_on_first_update();assert(not s.ids.chup)
current="l01_escape";cb.actor_on_first_update();assert(cb.need_trap() and not cb.blocked())
cb.trap_correct();assert(cb.need_briefing());cb.finish_briefing();assert(s.stage=="CB_Briefed")
local bolt=s.ids.bolts;assert(bolt and actor.inventory[bolt])
local pouch=s.ids.bolt_pouch;assert(pouch and actor.inventory[pouch] and s.flags.CB_BoltPouchGiven)
local grants=nextid;cb.finish_briefing();cb.give_bolts();assert(s.ids.bolts==bolt and nextid==grants)
-- Replace saved root, reload module: old local tables cannot retain A's state in B.
local saveA=copy(root)
root={};cb=fresh();assert(cb.status()==nil);assert(cb.start());local saveB=copy(root)
root=copy(saveA);cb=fresh();s=cb.status();assert(s.stage=="CB_Briefed" and s.flags.CB_TrapFail)
current="l03_agroprom";cb.actor_on_first_update();s=cb.status()
assert(s.ids.chup and s.ids.chip_box and s.ids.ledger_box)
assert(objects[s.ids.chup].parent==65535 and objects[s.ids.chip_box].parent==65535)
assert(objects[s.ids.chip].parent==s.ids.chip_box and objects[s.ids.ledger].parent==s.ids.ledger_box)
assert(online[s.ids.chip_box].can_take and online[s.ids.chip_box].usable and not online[s.ids.chip_box].closed)
assert(math.abs(objects[s.ids.chip_box].position.y-2.03)<.0001) -- raw patrol point, 3 cm lift
cb.inspect()
assert(cb.open_box("chip") and online[s.ids.chip_box].native_opens==1)
assert(s.stage=="CB_Briefed") -- opening does not grant loot
local a,b=level.object_by_id(s.ids.chip_box),level.object_by_id(s.ids.chip_box)
local equalOK,equalError=pcall(function() return a==b end)
assert(not equalOK and equalError=="No such operator defined") -- the removed cache expression
cb.actor_on_first_update();cb.actor_on_first_update()
for _,line in ipairs(logs) do assert(not line:find("ERROR:",1,true),line) end
-- A deliberately bad native call must report its exact step/stack and deduplicate repeats.
local realUnlock=online[s.ids.chip_box].inv_box_closed
online[s.ids.chip_box].inv_box_closed=function() error("injected native failure",0) end
db.storage[s.ids.chip_box].cb_s01_box_revision=nil
local beforeFailure=#logs;cb.actor_on_first_update();cb.actor_on_first_update()
local errorLines=0
for i=beforeFailure+1,#logs do
    if logs[i]:find("ERROR:",1,true) then
        errorLines=errorLines+1
        assert(logs[i]:find("step=configure_box/chip_box/unlock",1,true) and logs[i]:find("stack traceback",1,true))
    end
end
assert(errorLines==1)
online[s.ids.chip_box].inv_box_closed=realUnlock
cb.actor_on_first_update();assert(logs[#logs]:find("update recovered after 2 failure(s)",1,true))
print("cb_s01: strict userdata equality regression, argument types, error context/traceback/deduplication/recovery OK")
-- Old saves keep the ghost visual: report it, never silently delete/recreate loot.
local spawnCount=nextid
online[s.ids.chip_box].visual='dynamics\\equipment_cache\\equipment_box_01_case'
db.storage[s.ids.chip_box].cb_s01_box_revision=nil -- a newly loaded binder
cb=fresh();cb.actor_on_first_update();assert(nextid==spawnCount and s.stage=="CB_Briefed")
local warned=false;for _,line in ipairs(logs) do if line:find('legacy box visual',1,true) then warned=true end end
assert(warned)
online[s.ids.chip_box].visual='cb\\s01\\chip_box'
assert(s.stage=="CB_Briefed") -- opening box / spawn does not grant chip
cb.actor_on_item_take_from_box(online[s.ids.chip_box],online[s.ids.ledger]);assert(s.stage=="CB_Briefed")
cb.knows_patron();cb.duel();assert(s.flags.CB_KnowsPatron and s.flags.CB_Duel)
assert(online[s.ids.chup].goodwill[1]==-5000 and not online[s.ids.chup].inv)
local fake=life:create("cb_item_chip",pos(),5,7,1);cb.actor_on_item_take(online[fake.id]);assert(s.stage=="CB_Briefed")
objects[s.ids.chip].parent_id=1;actor.inventory[s.ids.chip]=online[s.ids.chip];cb.actor_on_item_take_from_box(online[s.ids.chip_box],online[s.ids.chip]);assert(s.stage=="CB_ChipHeld")
local before=#logs;cb.actor_on_item_take(online[s.ids.chip]);assert(#logs==before)
actor.inventory[s.ids.ledger]=online[s.ids.ledger];cb.actor_on_item_take(online[s.ids.ledger]);assert(s.flags.CB_HasLedger)
local chip=s.ids.chip
-- A level transition may have no client inventory while the server keeps ownership.
actor.inventory[chip]=nil;current="l01_escape";cb.actor_on_first_update()
fake_now=fake_now+5000;cb.actor_on_update()
assert(s.stage=="CB_ChipHeld" and not s.flags.CB_LostChipReported and not marks[chip])
actor.inventory[chip]=online[chip];cb.actor_on_first_update()
-- A transient absence or destroyed object cannot immediately report loss.
objects[chip].parent_id=65535;actor.inventory[chip]=nil;cb.actor_on_first_update()
fake_now=fake_now+2999;cb.actor_on_first_update();assert(s.stage=="CB_ChipHeld")
fake_now=fake_now+1;cb.actor_on_first_update();assert(s.stage=="CB_Recovery" and s.flags.CB_LostChipReported)
objects[chip].parent_id=1
actor.inventory[chip]=online[chip];cb.actor_on_first_update();assert(s.stage=="CB_ChipHeld")
local saveEnd=copy(root);root=copy(saveEnd);cb=fresh();s=cb.status();assert(s.flags.CB_HasLedger and s.flags.CB_ChipTaken and s.stage=="CB_ChipHeld")
-- Only the native story NPC owns the topic; migrate our legacy NPC without touching flags.
assert(cb.is_contact(actor,online[sidid]) and not cb.is_contact(actor,online[s.ids.shpala]))
assert(online[sidid].inv==nil and online[sidid].goodwill[1]==nil)
assert(cb.trade(actor,online[sidid]) and online[sidid].trade_opens==1)
local legacy=life:create("cb_s01_informant",pos(),5,7,65535)
s.ids.informant=legacy.id;s.created.informant=true;marks[legacy.id]=true
actor.talking=true;cb.actor_on_first_update();assert(objects[legacy.id])
actor.talking=false;cb.actor_on_first_update();cb.actor_on_first_update()
assert(not objects[legacy.id] and not s.ids.informant and s.stage=="CB_ChipHeld" and s.flags.CB_HasLedger)
-- Branch A consumes the tracked items; historical ledger flag alone is insufficient.
local ledgerid=s.ids.ledger
actor.inventory[ledgerid]=nil;assert(not cb.can_submit_ledger())
actor.inventory[ledgerid]=online[ledgerid]
deferRelease=true
assert(cb.can_submit_chip());assert(cb.submit_chip(actor,online[sidid]))
assert(actor.inventory[chip] and objects[chip] and not s.flags.CB_ChipDelivered)
assert(cb.finish_return(actor,online[sidid]));assert(s.flags.CB_LedgerHanded and pendingRelease[ledgerid]);cb.actor_on_first_update();assert(s.stage=="CB_ChipHeld")
-- A save before GE_DESTROY completes retries after module/state reload.
root=copy(root);cb=fresh();s=cb.status();cb.actor_on_first_update();assert(s.stage=="CB_ChipHeld" and pendingRelease[chip])
deferRelease=false
for id in pairs(pendingRelease) do if objects[id] then life:release(objects[id]) end;pendingRelease[id]=nil end
cb.actor_on_first_update()
assert(not actor.inventory[chip] and not objects[chip] and s.flags.CB_ChipDelivered and s.stage=="CB_Returned")
assert(s.flags.CB_LedgerDelivered and s.flags.CB_LedgerReported and not actor.inventory[ledgerid])
-- A historical completed save with unsubmitted records is repaired only at native contact.
local late=life:create("cb_item_ledger",pos(),5,7,1)
s.ids.ledger=late.id;s.created.ledger=true;s.flags.CB_LedgerHanded=nil;s.flags.CB_LedgerDelivered=nil;s.flags.CB_LedgerReported=nil
assert(cb.can_submit_ledger())
cb.begin_contact(actor,online[s.ids.shpala]);assert(actor.inventory[late.id])
cb.begin_contact(actor,online[sidid]);assert(not actor.inventory[late.id] and s.flags.CB_LedgerReported)
assert(not cb.finish_return(actor,online[sidid]) and s.stage=="CB_Returned")
local turnInLogs=#logs;cb.submit_chip(actor,online[sidid]);cb.submit_ledger(actor,online[sidid]);cb.finish_return(actor,online[sidid]);cb.actor_on_first_update()
assert(s.stage=="CB_Returned" and #logs==turnInLogs)
assert(not cb.can_radio() and not cb.can_exchange())
root=copy(root);cb=fresh();s=cb.status();cb.actor_on_first_update();assert(s.stage=="CB_Returned" and s.flags.CB_ReturnReported)
local n=nextid;cb.actor_on_first_update();assert(nextid==n)
-- Owned NPC disappearing must not duplicate; reused ID of another section must never be deleted.
objects[s.ids.chup]=nil;online[s.ids.chup]=nil;cb.actor_on_first_update();assert(nextid==n)
local replaced=s.ids.shpala;objects[replaced]={id=replaced,section_name=function() return "stalker" end}
cb.reset();assert(objects[replaced] and not released[replaced]);assert(released[bolt]);assert(objects[fake.id]);assert(cb.status()==nil and objects[sidid] and not released[sidid])
-- Existing vanilla bolts are preserved; a separate pouch is always granted once.
root={};current="l01_escape";local vanillaBolt=life:create("bolt",pos(),5,7,1)
cb=fresh();cb.start();cb.pass_correct();cb.trap_correct();cb.finish_briefing();assert(not cb.status().ids.bolts)
local pouch2=cb.status().ids.bolt_pouch;assert(pouch2 and actor.inventory[pouch2])
local total=nextid;cb.give_bolts();cb.actor_on_first_update();assert(nextid==total)
-- Simulate an old completed save: no pouch flag/ID, vanilla bolt already present.
local old=cb.status();actor.inventory[pouch2]=nil;objects[pouch2]=nil;online[pouch2]=nil
old.ids.bolt_pouch=nil;old.created.bolt_pouch=nil;old.flags.CB_BoltPouchGiven=nil
root=copy(root);cb=fresh();cb.actor_on_first_update()
local migrated=cb.status().ids.bolt_pouch;assert(migrated and cb.status().flags.CB_BoltPouchGiven)
local afterMigration=nextid;cb.actor_on_first_update();cb.give_bolts();assert(nextid==afterMigration)
cb.reset();assert(objects[vanillaBolt.id] and released[migrated])
-- Branch B starts on an existing completed save without replaying Agroprom.
root={};current="l01_escape";cb=fresh();cb.start();s=cb.status();s.stage="CB_Returned";s.flags.CB_ReturnReported=true
assert(cb.debug_branch_b());cb.actor_on_first_update();s=cb.status()
assert(s.stage=="CB_ChipHeld" and cb.can_radio() and not s.flags.CB_ReturnReported)
local testChip=s.ids.chip
local msgs=#logs;cb.actor_on_first_update();assert(#logs==msgs)
cb.eol_riddle();assert(s.flags.CB_EolTone==0 and cb.radio_riddle())
root=copy(root);cb=fresh();s=cb.status();assert(cb.radio_riddle())
cb.eol_offer();assert(cb.radio_terms());cb.eol_alone();cb.actor_on_first_update()
assert(s.flags.CB_EolMeeting and not s.flags.CB_ExtraGuard and s.ids.radist and not s.ids.guard)
assert(online[s.ids.radist].inv==false and objects[s.ids.radist].choose_tasks==false)
assert(db.storage[s.ids.radist].active_section=="remark@idle")
assert(not cb.submit_exchange(actor,online[sidid]))
deferRelease=true
assert(cb.submit_exchange(actor,online[s.ids.radist]));assert(not cb.can_finish_return() and not cb.can_submit_ledger())
cb.actor_on_first_update();assert(s.stage~="CB_Exchanged" and not s.ids.hoop)
root=copy(root);cb=fresh();s=cb.status();cb.actor_on_first_update()
deferRelease=false
for id in pairs(pendingRelease) do if objects[id] then life:release(objects[id]) end;pendingRelease[id]=nil end
cb.actor_on_first_update();assert(s.stage=="CB_Exchanged" and actor.inventory[s.ids.hoop] and not objects[testChip])
local reward=s.ids.hoop;local nspawn=nextid;local terminalMessages=#logs
cb.actor_on_first_update();assert(nextid==nspawn and #logs==terminalMessages)
root=copy(root);cb=fresh();s=cb.status();cb.actor_on_first_update();assert(s.ids.hoop==reward and nextid==nspawn)
-- Explicit debug restart waits for asynchronous destruction and never grants two chips.
deferRelease=true;assert(cb.debug_branch_b());assert(s.flags.CB_DebugResetB and not cb.can_submit_chip())
cb.actor_on_first_update();assert(s.ids.hoop==reward and nextid==nspawn)
root=copy(root);cb=fresh();s=cb.status();deferRelease=false
for id in pairs(pendingRelease) do if objects[id] then life:release(objects[id]) end;pendingRelease[id]=nil end
cb.actor_on_first_update();assert(not s.flags.CB_DebugResetB and s.stage=="CB_ChipHeld")
cb.actor_on_first_update();assert(cb.can_radio())
-- Lost tracked chip: marker and one notice, never replacement.
local lost=s.ids.chip;objects[lost].parent_id=65535;actor.inventory[lost]=nil
cb.actor_on_first_update();fake_now=fake_now+3000;cb.actor_on_first_update();assert(s.stage=="CB_Recovery" and s.flags.CB_LostChipReported and marks[lost])
local lossLogs=#logs;cb.actor_on_first_update();assert(#logs==lossLogs and s.ids.chip==lost)
objects[lost].parent_id=1;actor.inventory[lost]=online[lost];cb.actor_on_first_update();assert(s.stage=="CB_ChipHeld" and not s.flags.CB_LostChipReported)
cb.eol_direct();assert(s.flags.CB_EolTone==1 and cb.radio_photo())
root=copy(root);cb=fresh();s=cb.status();assert(cb.radio_photo())
cb.eol_photo();assert(s.flags.CB_PhotoSent and cb.radio_terms())
cb.eol_alone();cb.actor_on_first_update();assert(s.flags.CB_ExtraGuard and s.ids.guard)
local rad=s.ids.radist;objects[rad].alive=function() return false end;online[rad].dead=true
cb.actor_on_first_update();assert(s.flags.CB_RadistDead and s.stage=="CB_Recovery" and s.ids.exchange_box)
local boxid=s.ids.exchange_box;assert(online[boxid].usable)
assert(not s.ids.hoop and not cb.can_exchange())
-- Depositing an unrelated chip cannot pay for the reward.
local wrong=life:create("cb_item_chip",pos(),5,7,boxid)
cb.actor_on_first_update();assert(not s.ids.hoop and not s.flags.CB_ExchangeRequested)
-- Actual deposit uses the native server parent_id, not a visual or historically-held flag.
actor.inventory[lost]=nil;objects[lost].parent_id=boxid
cb.actor_on_first_update();assert(s.flags.CB_ExchangeViaCache and not objects[lost])
assert(s.ids.hoop and objects[s.ids.hoop].parent_id==boxid and not actor.inventory[s.ids.hoop] and s.stage=="CB_Recovery")
root=copy(root);cb=fresh();s=cb.status();local cacheReward=s.ids.hoop;cb.actor_on_first_update();assert(s.ids.hoop==cacheReward)
actor.inventory[cacheReward]=online[cacheReward];objects[cacheReward].parent_id=1
cb.actor_on_item_take_from_box(online[boxid],online[cacheReward]);assert(s.stage=="CB_Exchanged")
local afterB=nextid;local bLogs=#logs;cb.actor_on_first_update();assert(nextid==afterB and #logs==bLogs)
assert(cb.debug_branch_b());cb.actor_on_first_update();s=cb.status()
cb.eol_riddle();cb.eol_offer();cb.eol_accept();cb.actor_on_first_update()
assert(s.flags.CB_EolTone==0 and s.flags.CB_ExtraGuard and s.ids.guard)
cb.reset();assert(objects[sidid] and objects[wrong.id])
print("cb_s01 branch B: radio persistence, tone/photo/guard, async handoff, mutually exclusive endings, death/cache deposit, reward pickup, debug migration and lost-item recovery OK (mock API)")
-- Compile all graph branches and resolve every exported action/precondition/script-text.
local phraseCount=0
for _,init in ipairs({"init_contact","init_shpala","init_chup","init_radist","init_guard"}) do
    local graph={}
    local dialog={AddPhrase=function(self,label,id,parent,goodwill)
        assert(not graph[id]);assert(id=="0" or graph[parent])
        local depth=id=="0" and (init=="init_contact" and 1 or 0) or graph[parent].depth+1
        if not label:find("CB_S01_X_",1,true) then
            assert((CB_PLAYERS[label] or false)==(depth%2==1),"wrong speaker turn: "..label)
        end
        graph[id]={parent=parent,label=label,depth=depth};phraseCount=phraseCount+1
        return {GetPhraseScript=function() return {
            AddAction=function(self,name) assert(type(cb[name:match("%.(.+)$")])=="function") end,
            AddPrecondition=function(self,name) assert(type(cb[name:match("%.(.+)$")])=="function") end,
            SetScriptText=function(self,name) assert(type(cb[name:match("%.(.+)$")])=="function") end} end}
    end}
    cb[init](dialog);assert(graph["0"])
end
USE_MARSHAL=false;assert(not pcall(cb.start));USE_MARSHAL=true
print("cb_s01: native Sidorovich identity/legacy migration, async handoff/late ledger/terminal reload OK")
print("cb_s01: state isolation/reload, spawn parents, password/trap, bolts, item ownership, recovery, cleanup, dialogue graph OK ("..phraseCount.." phrases); mocked engine API")

-- Profiler contract: native API-shaped microsecond timer, multi-return/error preservation.
function profile_timer()
    return {elapsed=0,start=function(self) self.running=true end,
        stop=function(self) assert(self.running);self.running=false;self.elapsed=self.elapsed+25 end,
        time=function(self) return self.elapsed end}
end
cb_perf.set_enabled(true);cb_perf.reset()
local x,y,z=cb_perf.measure("unit",function() return 7,false,"ok" end)
assert(x==7 and y==false and z=="ok")
fake_now=fake_now+5001;cb_perf.measure("unit",function() end)
local metric=false
for _,line in ipairs(logs) do if line:find("unit calls=2 avg_us=25.000 max_us=25.000 total_ms=0.050",1,true) then metric=true end end
assert(metric)
local ok,message=pcall(function() cb_perf.measure("unit.error",function() error("perf sentinel",0) end) end)
assert(not ok and message=="perf sentinel")
cb_perf.set_enabled(false)
print("cb_perf: timer units, reporting cadence, multi-return and errors OK (mock native timer)")
function command_line() return 'app -cb_perf' end
local autoPerf=setmetatable({},{__index=_G})
local autoChunk=assert(loadfile(CB_PERF_SCRIPT));setfenv(autoChunk,autoPerf);autoChunk()
autoPerf.measure('auto_flag',function() end);autoPerf.report()
assert(logs[#logs]:find('auto_flag calls=1 avg_us=25.000',1,true))
command_line=nil
