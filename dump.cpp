// dump TORONTO.BIN LAYOUT OUT : the exact native blocks. u32 count, then per block 4 doubles, 5 i32 walls, u32 vertices, vertices
#include "game/ui/tileview/live3d/toronto.h"
#include <fstream>
#include <iostream>
using namespace OpenApoc;
int main(int,char**a){ std::ifstream l(a[2],std::ios::binary); std::vector<int> t(10000); l.read((char*)t.data(),40000);
 Toronto w(a[1],Toronto::openLand(t)); std::ofstream o(a[3],std::ios::binary); uint32_t n=w.blocks.size(); o.write((char*)&n,4); size_t q=0;
 for(auto&b:w.blocks){ o.write((char*)&b.x,32); o.write((char*)b.walls.data(),20); uint32_t v=b.vertices.size(); o.write((char*)&v,4); o.write((char*)b.vertices.data(),v*sizeof(Toronto::Vertex)); q+=v/4; }
 std::cout<<n<<" blocks "<<q<<" quads, vertex "<<sizeof(Toronto::Vertex)<<"\n"; }
