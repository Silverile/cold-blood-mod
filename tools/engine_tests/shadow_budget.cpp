#include <cassert>
#include <cstdint>
#include <cmath>
#include <cstring>
#include <limits>
#include <vector>
using u32=uint32_t;template<class T>using xr_vector=std::vector<T>;
struct Fcolor {float r=1,g=1,b=1,a=1;};
struct Vec {float x=0,y=0,z=0;float distance_to_sqr(const Vec& p)const{return (x-p.x)*(x-p.x)+(y-p.y)*(y-p.y)+(z-p.z)*(z-p.z);}};
struct {const char* Params="-render_diag";} Core;
void Msg(const char*,...) {}
#define USE_OGL
#define RENDER_NAMESPACE diag
namespace xray::render::diag {
struct IRender_Light {enum {POINT,SPOT,OMNIPART};};
struct light {struct {int type=IRender_Light::POINT;bool bShadow=true;} flags;light* shadow_owner=nullptr;Fcolor color;float range=8;Vec position;
    float get_LOD()const{return .8f;}void set_shadow(bool b){flags.bShadow=b;}};
struct light_Package {xr_vector<light*> v_point,v_spot,v_shadowed;};
struct {u32 dwTimeGlobal=2000,dwFrame=1;Vec vCameraPosition;} Device;
int ps_gl_shadow_point_limit=-1;
}
#include "Layers/xrRender/MacShadowBudget.h"
int main() {
    using namespace cb_shadow_policy;
    assert(select({{1,10},{2,9}},1,{2})[0]==2); // 20% hysteresis
    assert(select({{1,12},{2,9}},1,{2})[0]==1);
    assert(select({{2,1},{1,1}},1,{})[0]==1);
    assert(select({{1,1}},0,{}).empty());assert(select({{1,1}},-1,{}).size()==1);
    assert(select({{1,std::numeric_limits<double>::quiet_NaN()},{2,1}},1,{})[0]==2);
    assert(map_limit(1536,1024)==1024 && map_limit(768,2048)==768);
    using namespace xray::render::diag;
    light parents[3],faces[18],spot;spot.flags.type=IRender_Light::SPOT;
    parents[0].position.x=1;parents[1].position.x=2;parents[2].position.x=20;
    const auto package=[&]() {light_Package p;p.v_shadowed.push_back(&spot);for(int i=0;i<18;i++){faces[i].flags.type=IRender_Light::OMNIPART;faces[i].shadow_owner=&parents[i/6];p.v_shadowed.push_back(&faces[i]);}return p;};
    auto p=package();
    {CBMacShadowBudget budget;budget.apply(p);assert(p.v_shadowed.size()==19 && p.v_point.empty());}
    ps_gl_shadow_point_limit=2;p=package();
    {CBMacShadowBudget budget;budget.apply(p);assert(p.v_shadowed.size()==13 && p.v_point.size()==1);assert(p.v_point[0]==&parents[2]);assert(!parents[2].flags.bShadow && std::abs(parents[2].color.r-.8f)<1e-6);assert(spot.flags.bShadow);}
    assert(parents[2].flags.bShadow && parents[2].color.r==1);
    ps_gl_shadow_point_limit=0;p=package();
    {CBMacShadowBudget budget;budget.apply(p);assert(p.v_shadowed.size()==1 && p.v_shadowed[0]==&spot && p.v_point.size()==3);}
    for(auto& parent:parents)assert(parent.flags.bShadow && parent.color.r==1);
    ps_gl_shadow_point_limit=-1;p=package();
    {CBMacShadowBudget budget;budget.apply(p);assert(p.v_shadowed.size()==19 && p.v_point.empty());}
    puts("shadow budget: six faces grouped per parent, spot preserved, downgrade keeps illumination, state restored, unlimited/zero/ties/hysteresis/atlas bounds OK (mock lights)");
}
