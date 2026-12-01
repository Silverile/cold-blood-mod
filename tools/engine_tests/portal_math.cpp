#include "Common/Common.hpp"
#include "xrCore/xrCore.h"
#include "xrCDB/Frustum.h"
#include <cstdio>
#include <random>
#include <sys/stat.h>
#include "xrCore/FS_internal.h"
int main() {
    char params[]=""; Core.Params=params;
    Fmatrix projection;
    projection.build_projection(1.570796327f, 1.f, .1f, 100.f);
    CFrustum view;
    view.CreateFromMatrix(projection, FRUSTUM_P_ALL);
    Fvector eye{0,0,0}, normal{0,0,-1};
    sPoly src,dst;
    src.push_back(Fvector{-1,-1,5}); src.push_back(Fvector{-1,1,5});
    src.push_back(Fvector{1,1,5}); src.push_back(Fvector{1,-1,5});
    auto* clipped=view.ClipPoly(src,dst);
    if (!clipped) { std::puts("FAIL: visible portal rejected by view frustum"); return 1; }
    CFrustum through;
    through.CreateFromPortal(clipped,normal,eye,projection);
    bool inside=through.testSphere_dirty(Fvector{0,0,10},.1f);
    bool behind=through.testSphere_dirty(Fvector{0,0,2},.1f);
    bool outside=through.testSphere_dirty(Fvector{20,0,10},.1f);
    std::printf("portal vertices=%u planes=%zu inside=%d behind=%d outside=%d\n",clipped->size(),through.p_count,inside,behind,outside);
    if (!(inside && !behind && !outside)) return 1;
    Fvector vertices[]={{-2,0,-2},{-2,0,2},{2,0,2},{2,0,-2}};
    CDB::TRI triangles[2]{};
    triangles[0].verts[0]=0; triangles[0].verts[1]=1; triangles[0].verts[2]=2;
    triangles[1].verts[0]=0; triangles[1].verts[1]=2; triangles[1].verts[2]=3;
    CDB::MODEL model;
    model.build(vertices,4,triangles,2);
    CDB::COLLIDER query;
    unsigned failures=0;
    for (int x=-3;x<=3;++x) for(int z=-3;z<=3;++z) {
        query.ray_query(CDB::OPT_ONLYNEAREST,&model,Fvector{float(x),5,float(z)},Fvector{0,-1,0},10.f);
        bool expected=std::abs(x)<=2 && std::abs(z)<=2;
        if (bool(query.r_count()) != expected) ++failures;
    }
    std::printf("vertical sector-detection rays: mismatches=%u/49\n",failures);
    if (failures) return 1;
    std::minstd_rand rng(7319);
    std::uniform_real_distribution<float> sample(-4.f,4.f);
    for (unsigned i=0;i<2000;++i) {
        Fvector origin{sample(rng),5,sample(rng)};
        Fvector direction{sample(rng)*.1f,-1,sample(rng)*.1f};
        direction.normalize();
        float t=-origin.y/direction.y;
        float x=origin.x+t*direction.x, z=origin.z+t*direction.z;
        bool expected=t<=10.f && std::abs(x)<2.f && std::abs(z)<2.f;
        query.ray_query(CDB::OPT_ONLYNEAREST,&model,origin,direction,10.f);
        if (bool(query.r_count()) != expected) ++failures;
    }
    std::printf("oblique sector-detection rays: mismatches=%u/2000\n",failures);
    if (failures) return 1;
    const char* filename="tools/engine_tests/writer-mode-test.ltx";
    std::remove(filename);
    const mode_t previous=umask(0022);
    {
        CFileWriter writer(filename,true);
        if (!writer.valid()) return 2;
        const char content[]="test";
        writer.w(content,4);
    }
    umask(previous);
    struct stat status{};
    if (stat(filename,&status)!=0) return 2;
    FILE* reader=std::fopen(filename,"rb");
    char content[4]{};
    bool readable=reader && std::fread(content,1,4,reader)==4 && std::memcmp(content,"test",4)==0;
    if (reader) std::fclose(reader);
    std::printf("exclusive writer: mode=%03o readable=%d\n",unsigned(status.st_mode&0777),readable);
    std::remove(filename);
    return (status.st_mode&0777)==0644 && readable ? 0 : 2;
}
