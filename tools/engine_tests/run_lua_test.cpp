// Run a local Lua fixture using the engine's exact LuaJIT DLL, without the game.
#include <windows.h>
#include <cstdio>
struct lua_State;
int main(int argc, char** argv) {
    if(argc != 3) return 2;
    auto dll = LoadLibraryA(argv[1]);
    if(!dll) { fprintf(stderr,"Cannot load LuaJIT (%lu)\n",GetLastError()); return 2; }
    auto create = (lua_State*(*)())GetProcAddress(dll,"luaL_newstate");
    auto open = (void(*)(lua_State*))GetProcAddress(dll,"luaL_openlibs");
    auto load = (int(*)(lua_State*,const char*))GetProcAddress(dll,"luaL_loadfile");
    auto call = (int(*)(lua_State*,int,int,int))GetProcAddress(dll,"lua_pcall");
    auto error = (const char*(*)(lua_State*,int,size_t*))GetProcAddress(dll,"lua_tolstring");
    auto close = (void(*)(lua_State*))GetProcAddress(dll,"lua_close");
    if(!create || !open || !load || !call || !error || !close) return 2;
    auto state = create(); if(!state) return 2; open(state);
    int status=load(state,argv[2]); if(!status) status=call(state,0,0,0);
    if(status) fprintf(stderr,"%s\n",error(state,-1,nullptr));
    close(state); return status ? 1 : 0;
}
