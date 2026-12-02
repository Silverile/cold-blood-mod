local moves,heading,position=0,nil,nil
local obstructed,front_obstructed=false,false
function rq_result() return {} end
rq_target={rqtStatic=1}
local logs={}
local current='l01_escape'
local blocked,disconnected,foreign,offline=false,false,false,false
local nav={[1]={x=0,y=0,z=0}}
function vector() return {set=function(self,x,y,z) self.x=x;self.y=y;self.z=z;return self end,
    getH=function(self) return -math.atan2(self.x,self.z) end} end
db={actor={accessible=function() error('actor has no CRestrictedObject accessible API') end,
    set_actor_position=function(_,p) moves=moves+1;position=p end,
    set_actor_direction=function(_,h) heading=h end,
    give_game_news=function() end}}
local se={m_game_vertex_id=5,m_level_vertex_id=1}
local obj={position=function() return nav[1] end,direction=function() return vector():set(1,0,0) end}
local ids={shpala=2,chup=3,chip_box=4,ledger_box=5,radist=6}
function get_story_object_id(name) assert(name=='esc_m_trader');return 1 end
alife_storage_manager={get_state=function() return {cb_s01={ids=ids}} end}
function alife() return {object=function(_,id) return id and se end,
    level_name=function() return foreign and 'l03_agroprom' or current end} end
function game_graph() return {valid_vertex_id=function(_,id) return id==5 end,
    vertex=function() return {level_id=function() return 1 end} end} end
level={ray_pick=function(a,b,length,flags,result,ignore)
        assert(flags==rq_target.rqtStatic and ignore==db.actor)
        return obstructed or (front_obstructed and a.x>1)
    end,name=function() return current end,valid_vertex=function(v) return nav[v]~=nil end,
    vertex_position=function(v) return nav[v] end,
    object_by_id=function() if not offline then return obj end end,
    vertex_in_direction=function(base,d,r)
        if blocked then return base end
        if base~=1 then return disconnected and base or 1 end
        -- Grid cell centres, including the target cell when blocked by geometry.
        local x=math.floor(d.x*r/.7+.5)*.7
        local z=math.floor(d.z*r/.7+.5)*.7
        local id=#nav+1;nav[id]={x=x,y=0,z=z};return id
    end}
function getFS() return {update_path=function(_,_,file) return file end} end
-- No real IO: absence of a pending request.
io={open=function() return nil,'missing',2 end}
function log1(s) logs[#logs+1]=s end
local env=setmetatable({},{__index=_G})
local fn=assert(loadfile('mod/gamedata/scripts/cb_tp.script'));setfenv(fn,env);fn()
assert(env.near('sidorovich') and moves==1)
assert(math.abs(position.x-1.4)<.001 and position.z==0 and position.y==.2)
assert(math.abs(heading+math.pi/2)<.001) -- faces the object at the origin
for name in pairs(ids) do assert(env.near(name)) end
assert(moves==6)
front_obstructed=true;assert(env.near('chup') and position.x<=1);front_obstructed=false
obstructed=true;assert(not env.near('chup'));obstructed=false
moves=6 -- independent refusal checks below
foreign=true;assert(not env.near('shpala') and moves==6);foreign=false
offline=true;assert(not env.near('sidorovich') and moves==6);offline=false
ids.chup=nil;assert(not env.near('chup') and moves==6)
blocked=true;assert(not env.near('chip_box') and moves==6);blocked=false
disconnected=true;assert(not env.near('ledger_box') and moves==6);disconnected=false
assert(not env.near('unknown') and moves==6)
assert(table.concat(logs,'\n'):find('[CB_TP] near sidorovich',1,true))
print('cb_tp.near: actor without restricted-object API, story/save IDs, front nav cell, heading, wrong level/offline/missing/blocked/disconnected/geometry refusal and alternate clear cell passed')
