#define SDL_MAIN_HANDLED
#include <SDL.h>
#include <cstdio>
#include <cstring>
int main(int argc, char** argv)
{
    SDL_SetMainReady();
    SDL_version version; SDL_GetVersion(&version);
    std::printf("SDL %d.%d.%d\n",version.major,version.minor,version.patch); std::fflush(stdout);
    if (SDL_Init(SDL_INIT_VIDEO) != 0) { std::fprintf(stderr,"SDL_Init: %s\n",SDL_GetError()); return 1; }
    for (int display=0;display<SDL_GetNumVideoDisplays();++display)
    {
        SDL_Rect bounds{}; SDL_DisplayMode desktop{};
        SDL_GetDisplayBounds(display,&bounds); SDL_GetDesktopDisplayMode(display,&desktop);
        std::printf("display=%d name=%s bounds=%dx%d at %d,%d desktop=%dx%d (%dHz)\n",
            display,SDL_GetDisplayName(display),bounds.w,bounds.h,bounds.x,bounds.y,desktop.w,desktop.h,desktop.refresh_rate);
        // Same order and token formatting as CRenderDevice::FillVideoModes.
        for (int i=SDL_GetNumDisplayModes(display)-1;i>=0;--i)
        {
            SDL_DisplayMode mode{};
            if (SDL_GetDisplayMode(display,i,&mode)==0)
                std::printf("vid_mode display=%d index=%d %ux%u (%dHz)\n",display,i,mode.w,mode.h,mode.refresh_rate);
        }
    }
    if (argc>1 && std::strcmp(argv[1],"--window")==0)
    {
        SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK,SDL_GL_CONTEXT_PROFILE_CORE);
        SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION,4);SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION,1);
        auto* window=SDL_CreateWindow("OpenXRay HiDPI probe",SDL_WINDOWPOS_CENTERED,SDL_WINDOWPOS_CENTERED,
            800,600,SDL_WINDOW_HIDDEN|SDL_WINDOW_OPENGL|SDL_WINDOW_ALLOW_HIGHDPI);
        if (!window) { std::fprintf(stderr,"SDL_CreateWindow: %s\n",SDL_GetError()); SDL_Quit();return 2; }
        auto context=SDL_GL_CreateContext(window);
        if (!context) { std::fprintf(stderr,"SDL_GL_CreateContext: %s\n",SDL_GetError()); SDL_DestroyWindow(window);SDL_Quit();return 3; }
        int w,h,pw,ph;SDL_GetWindowSize(window,&w,&h);SDL_GL_GetDrawableSize(window,&pw,&ph);
        std::printf("hidden window=%dx%d drawable=%dx%d scale=%.4fx%.4f\n",w,h,pw,ph,float(pw)/w,float(ph)/h);
        SDL_GL_DeleteContext(context);SDL_DestroyWindow(window);
    }
    SDL_Quit();return 0;
}
