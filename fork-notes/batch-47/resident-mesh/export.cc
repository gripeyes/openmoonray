// Writes all polygon meshes of a USD file as one triangle list, scaled to stand on the bench floor.
#include <pxr/usd/usd/stage.h>
#include <pxr/usd/usd/primRange.h>
#include <pxr/usd/usdGeom/mesh.h>
#include <pxr/usd/usdGeom/xformCache.h>
#include <pxr/base/gf/range3d.h>
#include <cstdio>
#include <unistd.h>
#include <map>
#include <vector>
PXR_NAMESPACE_USING_DIRECTIVE
int main(int n,char**a){ auto s=UsdStage::Open(a[1]); int lev=atoi(a[3]); std::vector<GfVec3d> P; std::vector<unsigned> T; UsdGeomXformCache X;
 for(auto p:s->Traverse()){ UsdGeomMesh m(p); if(!m) continue; VtVec3fArray q; VtIntArray c,i; m.GetPointsAttr().Get(&q,UsdTimeCode::EarliestTime()); m.GetFaceVertexCountsAttr().Get(&c,UsdTimeCode::EarliestTime()); m.GetFaceVertexIndicesAttr().Get(&i,UsdTimeCode::EarliestTime());
  auto M=X.GetLocalToWorldTransform(p); unsigned b=P.size(); for(auto& v:q) P.push_back(M.Transform(GfVec3d(v))); size_t o=0; for(int k:c){ for(int j=2;j<k;++j){T.push_back(b+i[o]);T.push_back(b+i[o+j-1]);T.push_back(b+i[o+j]);} o+=k; } printf("%s %zu points %zu faces\n",p.GetPath().GetText(),q.size(),c.size()); }
 for(;lev>0;--lev){ std::map<std::pair<unsigned,unsigned>,unsigned> E; auto mid=[&](unsigned x,unsigned y){ auto k=std::minmax(x,y); auto r=E.insert({k,(unsigned)P.size()}); if(r.second) P.push_back((P[x]+P[y])*.5); return r.first->second; }; std::vector<unsigned> N; for(size_t t=0;t<T.size();t+=3){ unsigned x=T[t],y=T[t+1],z=T[t+2],u=mid(x,y),v=mid(y,z),w=mid(z,x); for(unsigned q:{x,u,w,u,y,v,w,v,z,u,v,w}) N.push_back(q);} T.swap(N); }
 GfRange3d R; for(auto& v:P) R.UnionWith(v); auto z=R.GetSize(); double k=2.0/std::max(z[1],std::max(z[0],z[2])*.8); GfVec3d c=R.GetMidpoint();
 FILE* f=fopen(a[2],"wb"); unsigned h[2]={(unsigned)P.size(),(unsigned)T.size()/3}; fwrite(h,4,2,f); for(auto& v:P){ float o[3]={float((v[0]-c[0])*k),float((v[1]-R.GetMin()[1])*k+.02),float((v[2]-c[2])*k)}; fwrite(o,4,3,f);} fwrite(T.data(),4,T.size(),f); fclose(f); printf("%u points %u triangles size %g %g %g\n",h[0],h[1],z[0]*k,z[1]*k,z[2]*k); fflush(stdout); _exit(0); }
