#include <cassert>
#include <iostream>
#include <string>
#include "xrScriptEngine/console_thread_source.hpp"
extern "C" {
#include "lua.h"
#include "lauxlib.h"
#include "lualib.h"
}

int main()
{
    const char* entry = "console_command_run_string_main_thread_function";
    lua_State* vm = luaL_newstate();
    assert(vm);
    luaL_openlibs(vm);
    // Both exceed the former 256-byte wrapper, including normal console's 4K limit.
    for (size_t length : {size_t(0), size_t(180), size_t(316), size_t(4000)})
    {
        std::string command = "result = (result or 0) + 1 ";
        if (length) command.append(length - command.size(), ' ');
        else command.clear();
        auto source = console_thread_source<std::string>(entry, command.c_str());
        assert(source == std::string("function ") + entry + "()\n" + command + "\nend\n");
        assert(luaL_loadbuffer(vm, source.data(), source.size(), "@console_command") == 0);
        assert(lua_pcall(vm, 0, 0, 0) == 0);
        std::string call = std::string(entry) + "()";
        assert(luaL_loadbuffer(vm, call.data(), call.size(), "@_thread_main") == 0);
        assert(lua_pcall(vm, 0, 0, 0) == 0);
    }
    lua_getglobal(vm, "result");
    assert(lua_tointeger(vm, -1) == 3);
    // Bad user Lua remains a compilation error, not a truncated valid command.
    auto invalid = console_thread_source<std::string>(entry, "this is not valid lua");
    assert(luaL_loadbuffer(vm, invalid.data(), invalid.size(), "@console_command") != 0);
    lua_close(vm);
    std::cout << "console thread source: 0/180/316/4000 bytes execute, syntax errors preserved\n";
}
