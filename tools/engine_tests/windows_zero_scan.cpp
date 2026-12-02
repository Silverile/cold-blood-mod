// Mapping-only test: does not send any keyboard/window input.
#include <windows.h>
#define SDL_MAIN_HANDLED
#include <SDL.h>
#include <cassert>
#include <iostream>
#include "../xray-16/src/xrEngine/WindowsZeroScanInput.h"
int main()
{
    using namespace xray::WindowsZeroScanInput;
    for (unsigned vk : {unsigned(VK_RETURN),unsigned(VK_ESCAPE),unsigned(VK_TAB),unsigned(VK_SPACE),unsigned(VK_F10),unsigned(VK_OEM_3)})
        assert(NeedsFallback(vk));
    for (unsigned vk : {unsigned(VK_LEFT),unsigned(VK_CONTROL),unsigned('V'),unsigned(VK_BACK),unsigned(VK_F13)})
        assert(!NeedsFallback(vk)); // SDL already supplies these.
    assert(FromWindowsScan(0x1c,false)==SDL_SCANCODE_RETURN);
    assert(FromWindowsScan(0x1c,true)==SDL_SCANCODE_KP_ENTER);
    assert(FromWindowsScan(0x29,false)==SDL_SCANCODE_GRAVE);
    assert(FromWindowsScan(0x44,false)==SDL_SCANCODE_F10);
    assert(FromWindowsScan(0x57,false)==SDL_SCANCODE_F11);
    assert(FromWindowsScan(0x58,false)==SDL_SCANCODE_F12);
    assert(FromWindowsScan(0x02,false)==SDL_SCANCODE_1);
    assert(FromWindowsScan(0x0b,false)==SDL_SCANCODE_0);
    assert(FromWindowsScan(0x1e,false)==SDL_SCANCODE_A);
    assert(FromWindowsScan(0x38,true)==SDL_SCANCODE_RALT);
    assert(FromWindowsScan(0,false)==SDL_SCANCODE_UNKNOWN);
    assert(FromWindowsScan(MapVirtualKeyW(VK_RETURN,MAPVK_VK_TO_VSC_EX)&255,false)==SDL_SCANCODE_RETURN);
    assert(FromWindowsScan(MapVirtualKeyW(VK_F10,MAPVK_VK_TO_VSC_EX)&255,false)==SDL_SCANCODE_F10);
    std::cout << "Windows zero-scan mapping and SDL fallback exclusions passed\n";
    return 0;
}
