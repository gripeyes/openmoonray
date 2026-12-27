#include <moonray/rendering/pbr/integrator/WalkMedium.h>
using Medium = moonray::pbr::WalkMedium;
Medium medium(float a,float d,float scale,float g){return moonray::pbr::makeWalkMedium(a,d,scale,g,false);}
#include "sss_preview.h"
int main(){return sssPreview();}
