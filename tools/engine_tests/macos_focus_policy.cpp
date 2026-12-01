#define SDL_MAIN_HANDLED
#include "xrEngine/MacWindowPolicy.h"
#include <cstdio>
#include <cstdlib>
void check(bool value) { if (!value) { std::puts("FAIL: macOS focus policy");std::exit(1); } }
int main()
{
    using P=xray::MacWindowPolicy;
    check(P::Focused(SDL_WINDOW_SHOWN|SDL_WINDOW_INPUT_FOCUS));
    check(!P::Focused(SDL_WINDOW_SHOWN)); // SHOWN is not FOCUS_GAINED.
    check(!P::Focused(SDL_WINDOW_INPUT_FOCUS|SDL_WINDOW_MINIMIZED));
    check(!P::Focused(SDL_WINDOW_INPUT_FOCUS|SDL_WINDOW_HIDDEN));
    check(!P::Focused(0x2416));check(P::Focused(0x3617)); // Flags from the actual game log.
    SDL_KeyboardEvent e{};e.type=SDL_KEYDOWN;e.keysym.scancode=SDL_SCANCODE_TAB;
    e.keysym.mod=KMOD_LGUI;check(!P::DispatchKey(e,false));
    e.keysym.mod=KMOD_RGUI;check(!P::DispatchKey(e,false));
    e.type=SDL_KEYUP;e.keysym.mod=0;check(!P::DispatchKey(e,false));
    e.type=SDL_KEYDOWN;check(P::DispatchKey(e,false)); // Plain Tab remains a game key.
    e.type=SDL_KEYUP;check(P::DispatchKey(e,true));
    e.keysym.scancode=SDL_SCANCODE_LGUI;check(!P::DispatchKey(e,true));
    e.keysym.scancode=SDL_SCANCODE_RGUI;check(!P::DispatchKey(e,true));
    e.type=SDL_KEYDOWN;e.keysym.scancode=SDL_SCANCODE_W;e.keysym.mod=KMOD_GUI;
    check(!P::DispatchKey(e,false));
    e.type=SDL_KEYUP;check(P::DispatchKey(e,true)); // Release a key held before Cmd: no stuck action.
    std::puts("PASS: production MacWindowPolicy; real focus flags, hidden/minimized, Cmd+Tab, plain Tab, orphan releases, held-key release");
}
