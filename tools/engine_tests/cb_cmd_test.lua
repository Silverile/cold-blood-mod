local args,now,actor="",0,{}
local files,callbacks,commands,logs={},{},{},{}
local opens=0
local rename_fail,remove_fail=false,false
local level_name='l01_escape'
local lua_calls={}
local function fresh()
    local env=setmetatable({},{__index=_G})
    env._G=env
    env.level={name=function() return level_name end}
    env.cb_tp={list=function()
        assert(not files['cb_cmd.txt.running']);lua_calls[#lua_calls+1]='list'
    end}
    env.cb_s01={start=function() lua_calls[#lua_calls+1]='start' end,
        status=function() lua_calls[#lua_calls+1]='status' end}
    env.command_line=function() return args end
    env.time_global=function() return now end
    env.db={actor=actor}
    env.getFS=function() return {update_path=function(_,_,name) return name end} end
    env.RegisterScriptCallback=function(name,fn) callbacks[name]=fn end
    env.log1=function(line) logs[#logs+1]=line end
    env.io={open=function(path,mode)
        opens=opens+1
        if not files[path] then return nil end
        return {close=function() end,read=function(_,n) return files[path]:sub(1,n) end}
    end}
    env.os={rename=function(src,dst)
        if rename_fail then return nil,"locked" end
        assert(not files[dst]);files[dst]=files[src];files[src]=nil;return true
    end,remove=function(path)
        if remove_fail then return nil,"locked" end
        files[path]=nil;return true
    end}
    env.get_console=function() return {execute=function(_,line)
        assert(not files['cb_cmd.txt.running'])
        commands[#commands+1]=line
        if line=='save bad' then error('command failure') end
    end} end
    local fn=assert(loadfile('mod/gamedata/scripts/cb_cmd.script'));setfenv(fn,env);fn()
    env.on_game_start();return env
end
for _,flag in ipairs({'','-cb_developer','-cb_dev_extra'}) do
    args=flag;callbacks={};local t=fresh();t.actor_on_update()
    assert(next(callbacks)==nil and opens==0)
end
args='-fsltx fsgame.ltx -cb_dev -i';local t=fresh()
assert(callbacks.actor_on_update)
files['cb_cmd.txt']='run_string cb_tp.list()\r\n\n save bad\nrun_string cb_s01.start()\nrun_string cb_s01.status()'
level_name='fake_start';local before_opens=opens;t.actor_on_update()
assert(opens==before_opens and files['cb_cmd.txt'] and #lua_calls==0)
level_name=nil;t.actor_on_update();assert(opens==before_opens)
level_name='l01_escape';t.actor_on_update()
assert(#commands==1 and commands[1]=='save bad')
assert(table.concat(lua_calls,',')=='list,start,status')
assert(not files['cb_cmd.txt'] and not files['cb_cmd.txt.running'])
files['cb_cmd.txt']='save next';t.actor_on_update();assert(#commands==1)
now=1000;t.actor_on_update();assert(commands[2]=='save next')
-- Survives module reload without replaying consumed commands.
t=fresh();t.actor_on_update();assert(#commands==2)
files['cb_cmd.txt']='blocked';rename_fail=true;now=2000;t.actor_on_update()
assert(files['cb_cmd.txt'] and #commands==2)
rename_fail=false;files['cb_cmd.txt.running']='stale';now=3000;t.actor_on_update()
assert(files['cb_cmd.txt.running']=='stale' and #commands==2)
files['cb_cmd.txt.running']=nil;remove_fail=true;now=4000;t.actor_on_update()
assert(files['cb_cmd.txt.running'] and #commands==2)
remove_fail=false;files={['cb_cmd.txt']=string.rep('x',65537)};now=5000;t.actor_on_update()
assert(#commands==2 and not files['cb_cmd.txt.running'])
files={['cb_cmd.txt']='save after clock reset'};now=1;t.actor_on_update();assert(#commands==3)
files={['cb_cmd.txt']='run_string this is invalid Lua\nrun_string error("runtime failure")\nrun_string cb_s01.status()'}
now=1001;t.actor_on_update()
assert(#commands==3 and #lua_calls==4 and lua_calls[4]=='status')
local output=table.concat(logs,'\n')
assert(output:find('[CB_CMD] ERROR execute: compile:',1,true))
assert(output:find('runtime failure',1,true) and output:find('command failure',1,true))
-- Lifecycle/config/queued Lua commands must never reach the native console.
local before_commands=#commands
files={['cb_cmd.txt']=[[load cb_win_a1
disconnect
quit
main_menu on
start server(all/single)
cfg_load user
run_string get_console():execute("load cb_win_a1")
run_string _G.get_console():execute("main_menu on")
run_string get_console():execute("run_string cb_s01.start()")
run_string get_console():execute("save\nload bad")
run_string cb_cmd_probe=42
run_string get_console():execute("save guarded"); cb_s01.status()
save native
]]}
now=2001;t.actor_on_update()
assert(#commands==before_commands+2)
assert(commands[before_commands+1]=='save guarded' and commands[before_commands+2]=='save native')
assert(t.cb_cmd_probe==42 and lua_calls[#lua_calls]=='status')
output=table.concat(logs,'\n')
assert(output:find('native command refused in actor callback: load',1,true))
assert(output:find('native command refused in actor callback: run_string',1,true))
print('cb_cmd: fake_start gate, distinct immediate Lua batch, compile/runtime errors, flag gate, CRLF, throttle, consume, reload, lock/stale passed')
