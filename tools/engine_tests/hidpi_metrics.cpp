#define SDL_MAIN_HANDLED
#include "xrEngine/WindowMetrics.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>

static xray::WindowMetrics fixture;
static Uint32 flags = SDL_WINDOW_OPENGL;
extern "C" void SDL_GetWindowSize(SDL_Window*, int* w, int* h) { *w = fixture.width; *h = fixture.height; }
extern "C" Uint32 SDL_GetWindowFlags(SDL_Window*) { return flags; }
extern "C" void SDL_GL_GetDrawableSize(SDL_Window*, int* w, int* h) { *w = fixture.pixelWidth; *h = fixture.pixelHeight; }
static void check(bool condition) { if (!condition) { std::puts("FAIL: HiDPI metrics"); std::exit(1); } }
int main()
{
    const xray::WindowMetrics cases[] = {
        {1800,1169,1800,1169}, {1800,1169,3600,2338},
        {1800,1169,3024,1964}, {1512,982,3024,1964}, {800,600,1200,1200}
    };
    for (const auto& test : cases)
    {
        fixture = test;
        const auto m = xray::WindowMetrics::Query(nullptr);
        check(m.HasDrawable() && m.width == test.width && m.pixelWidth == test.pixelWidth);
        check(std::fabs(m.ScaleX() * m.width - m.pixelWidth) < .001f);
        check(std::fabs(m.ScaleY() * m.height - m.pixelHeight) < .001f);
    }
    fixture = {1800,1169,0,0};
    auto m = xray::WindowMetrics::Query(nullptr);
    check(!m.HasDrawable() && m.ScaleX() == 1.f && m.ScaleY() == 1.f);
    fixture = {0,0,3024,1964};
    m = xray::WindowMetrics::Query(nullptr);
    check(!m.HasDrawable() && m.ScaleX() == 1.f && m.ScaleY() == 1.f);
    flags = 0; fixture = {800,600,1600,1200};
    m = xray::WindowMetrics::Query(nullptr);
    check(m.pixelWidth == 800 && m.pixelHeight == 600 && m.ScaleX() == 1.f);
    std::puts("PASS: production WindowMetrics header; 1x, 2x, fractional/anisotropic scale, zero sizes, non-GL fallback (SDL calls stubbed)");
}
