#include <cassert>
#include <cstdint>
#include <cstring>
#include <cstdarg>
#include <cstdio>
#include <string>
#include <vector>
using u32=uint32_t;using pcstr=const char*;
using GLuint=unsigned;using GLenum=unsigned;using GLint=int;using GLuint64=uint64_t;
struct { const char* Params="-render_diag"; } Core;
std::vector<std::string> messages;
void Msg(const char* fmt,...) { char b[2048];va_list a;va_start(a,fmt);vsnprintf(b,sizeof(b),fmt,a);va_end(a);messages.emplace_back(b); }
#define RENDER_NAMESPACE diag
#define USE_OGL
namespace xray::render::diag {
namespace IRender {using RenderContext=void*;}
struct { void* context=(void*)1; void* GetCurrentContext(){return context;} } HW;
struct {u32 dwFrame=1;} Device;
struct {struct {struct {u32 calls=17,polys=23;} render;struct {struct E {u32 dips=2;};E s_dynamic,s_dynamic_sw,s_dynamic_4B;} r;}stat;} RCache;
struct {struct {u32 l_shadowed=3,l_total=4;} Stats;} RImplementation;
constexpr GLenum GL_QUERY_RESULT_AVAILABLE=1,GL_QUERY_RESULT=2,GL_TIME_ELAPSED=3,GL_CURRENT_QUERY=4,GL_QUERY_COUNTER_BITS=5;
bool GLAD_GL_VERSION_3_3=true,GLAD_GL_ARB_timer_query=false;
bool ready=false,valid=true;int busy=0,beginCalls=0,endCalls=0,resultReads=0,deletes=0;
bool glIsQuery(GLuint) {return valid;}
void glGetQueryObjectiv(GLuint,GLenum e,GLint* out) {assert(e==GL_QUERY_RESULT_AVAILABLE);*out=ready;}
void result(GLuint,GLenum e,GLuint64* out) {assert(e==GL_QUERY_RESULT && ready);++resultReads;*out=2500000;}
auto glGetQueryObjectui64v=&result;
void glDeleteQueries(int n,GLuint*) {assert(n==1);++deletes;}
void glGetQueryiv(GLenum e,GLenum p,GLint* out) {assert(e==GL_TIME_ELAPSED);*out=p==GL_CURRENT_QUERY?busy:64;}
void glGenQueries(int n,GLuint* out) {assert(n==1);*out=42;}
void glBeginQuery(GLenum,GLuint) {assert(busy==0);++beginCalls;}
void glEndQuery(GLenum) {++endCalls;}
}
#include "Layers/xrRender/RenderDiagnostics.h"
int main() {
    using namespace xray::render::diag;
    {CBRenderDiagScope frame;}
    assert(beginCalls==1 && endCalls==1 && resultReads==0);
    ++Device.dwFrame;{CBRenderDiagScope frame;}
    assert(resultReads==0); // unavailable results must never be fetched synchronously
    ready=true;++Device.dwFrame;{CBRenderDiagScope frame;}
    assert(resultReads==1 && deletes==1);
    bool gpu=false,cpu=false;
    for(auto& text:messages) {gpu|=text.find("gpu_frame=1 gpu_render_ms=2.500")!=std::string::npos;cpu|=text.find("draws=17 tris=23")!=std::string::npos;}
    assert(gpu && cpu);
    HW.context=(void*)2;busy=7;{CBRenderDiagScope frame;}
    assert(beginCalls==1); // never nest into someone else's active elapsed query
    HW.context=(void*)3;busy=0;GLAD_GL_VERSION_3_3=false;{CBRenderDiagScope frame;}
    assert(beginCalls==1); // unsupported timer must retain CPU-only diagnostics
    {CBShaderDiagScope shader("compile","test");}
    {CBShaderDiagScope shader("link","test");}
    assert(cb_render_compiles==1 && cb_render_links==1);
    Core.Params="";HW.context=(void*)4;
    const auto count=messages.size();{CBRenderDiagScope frame;CBShaderDiagScope shader("compile","off");}
    assert(count==messages.size() && cb_render_compiles==1 && beginCalls==1);
    puts("render diagnostics: no unavailable GPU-result read, no nested query, CPU-only fallback, frame tagging, counters, disabled mode OK (mock GL)");
}
