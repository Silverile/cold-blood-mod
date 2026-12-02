#include "Common/Common.hpp"
#include "xrCore/xrCore.h"
#include "xrCore/_fbox.h"
#include <cstdio>
#include <random>
#include <cmath>
static bool reference(const Fvector& o,const Fvector& d) {
    double lo=0,hi=1000;
    for(int i=0;i<3;i++) {
        if(d[i]==0) {if(o[i]<-1 || o[i]>1) return false;continue;}
        double a=(-1.-o[i])/d[i],b=(1.-o[i])/d[i];if(a>b) std::swap(a,b);
        lo=std::max(lo,a);hi=std::min(hi,b);if(lo>hi)return false;
    }
    return true;
}
int main() {
    Fbox box;box.set(-1,-1,-1,1,1,1);
    std::mt19937 rng(1234);std::uniform_real_distribution<float> pos(-5,5),dir(-1,1);
    unsigned failures=0;
    for(unsigned n=0;n<100000;n++) {
        Fvector o{pos(rng),pos(rng),pos(rng)},d{dir(rng),dir(rng),dir(rng)},p;
        if(n%7==0)d.x=0; if(n%11==0)d.y=-0.f; if(n%13==0)d.z=0;
        bool hit=box.Pick2(o,d,p)!=Fbox::rpNone;
        if(hit!=reference(o,d))failures++;
    }
    for(float zero : {0.f,-0.f}) {
        Fvector o{0,3,0},d{zero,-1,zero},p;
        if(box.Pick2(o,d,p)!=Fbox::rpOriginOutside || std::abs(p.y-1)>1e-5)failures++;
    }
    std::printf("production Fbox::Pick2 vs slab reference: %u mismatches / 100002 rays\n",failures);
    return failures?1:0;
}
