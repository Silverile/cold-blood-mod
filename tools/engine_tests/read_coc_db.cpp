// Read-only CoC database extractor. See README_read_coc_db.md.
#include <windows.h>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
#include <stdexcept>
#include <filesystem>
bool _decompressLZ(unsigned char**, size_t*, void*, size_t, size_t);
using Bytes = std::vector<unsigned char>;
static uint32_t u32(const Bytes& b, size_t p) {
    if (p + 4 > b.size()) throw std::runtime_error("truncated database");
    return b[p] | (uint32_t(b[p+1])<<8) | (uint32_t(b[p+2])<<16) | (uint32_t(b[p+3])<<24);
}
int main(int argc, char** argv) try {
    const bool list = argc == 3 && std::string(argv[1]) == "--list";
    const bool dds = argc == 5 && std::string(argv[3]) == "--dds";
    const bool props = argc == 5 && std::string(argv[3]) == "--props";
    const bool models = argc == 5 && std::string(argv[3]) == "--models";
    const bool batch = dds || props || models;
    if (!list && argc != 5) throw std::runtime_error("usage: read_coc_db --list archive.db | xrCore.dll archive.db internal/path output | xrCore.dll archive.db --dds directory | xrCore.dll archive.db --props directory | xrCore.dll archive.db --models directory");
    if(batch) std::filesystem::create_directories(argv[4]);
    HMODULE dll=nullptr;
    std::ifstream in(argv[2], std::ios::binary);
    if (!in) throw std::runtime_error("cannot open archive");
    in.seekg(0, std::ios::end);
    auto length = in.tellg();
    if(length < 0 || length > std::streamoff(1ULL<<32)) throw std::runtime_error("invalid database size");
    Bytes b(static_cast<size_t>(length)), table;
    in.seekg(0);
    if(!in.read(reinterpret_cast<char*>(b.data()), b.size())) throw std::runtime_error("truncated database");
    for (size_t p=0; p+8<=b.size();) {
        auto type=u32(b,p), n=u32(b,p+4); p+=8;
        if (n>b.size()-p) throw std::runtime_error("invalid chunk bounds");
        if ((type&0x7fffffff)==1) {
            if (type&0x80000000) {
                unsigned char* dest=nullptr; size_t size=0;
                if (!_decompressLZ(&dest,&size,b.data()+p,n,b.size())) throw std::runtime_error("cannot decode table");
                table.assign(dest,dest+size); free(dest);
            } else table.assign(b.begin()+p,b.begin()+p+n);
            break;
        }
        p+=n;
    }
    if (table.empty()) throw std::runtime_error("missing table (encrypted archives unsupported)");
    std::string wanted=list ? "" : argv[3]; for(auto& c:wanted) if(c=='/') c='\\';
    for (size_t p=0; p+2<=table.size();) {
        size_t n=table[p] | (size_t(table[p+1])<<8); p+=2;
        if(n<16 || n>table.size()-p) throw std::runtime_error("invalid file entry");
        auto real=u32(table,p), packed=u32(table,p+4);
        std::string name(reinterpret_cast<char*>(table.data()+p+12),n-16);
        auto offset=u32(table,p+n-4); p+=n;
        if(list) { std::cout << name << '\t' << real << '\n'; continue; }
        std::string ext = dds ? ".dds" : ".ogf";
        if(batch) {
            if(models) {
                if(name.find("meshes\\")!=0 || name.find("weapons")!=std::string::npos ||
                   name.find("grenadier")!=std::string::npos) continue;
                if(name.size()>=3 && name.compare(name.size()-3,3,".dm")==0) ext=".dm";
            }
            if(props && (name.find("meshes\\dynamics\\")!=0 || name.find("weapons")!=std::string::npos)) continue;
            if(name.size()<ext.size() || name.compare(name.size()-ext.size(),ext.size(),ext)!=0) continue;
        } else if(name!=wanted) continue;
        if(offset>b.size() || packed>b.size()-offset || real>256*1024*1024) throw std::runtime_error("invalid file bounds");
        Bytes out(real);
        if(real==packed) std::copy(b.begin()+offset,b.begin()+offset+real,out.begin());
        else {
            char full[MAX_PATH];
            if(!GetFullPathNameA(argv[1],MAX_PATH,full,nullptr)) throw std::runtime_error("invalid DLL path");
            if(!dll) dll=LoadLibraryExA(full,nullptr,LOAD_WITH_ALTERED_SEARCH_PATH);
            if(!dll) throw std::runtime_error("cannot load xrCore.dll");
            using Decompress=size_t(*)(void*,size_t,const void*,size_t);
            auto decompress=reinterpret_cast<Decompress>(GetProcAddress(dll,"?rtc_decompress@@YA_KPEAX_KPEBX1@Z"));
            if(!decompress || decompress(out.data(),real,b.data()+offset,packed)!=real) throw std::runtime_error("decompression failed");
        }
        // Keep archive names out of filesystem paths. Each table entry has a unique position.
        std::filesystem::path target(argv[4]);
        if(batch) target /= std::to_string(p)+ext;
        std::ofstream file(target,std::ios::binary);
        file.write(reinterpret_cast<char*>(out.data()),out.size());
        if(!file) throw std::runtime_error("cannot write output");
        if(batch) { std::cout<<name<<'\t'<<p<<ext<<"\n"; continue; }
        std::cout<<name<<": "<<out.size()<<" bytes\n"; return 0;
    }
    if(list || batch) return 0;
    throw std::runtime_error("file not found");
} catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;}
