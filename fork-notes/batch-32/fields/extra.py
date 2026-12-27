from pathlib import Path
import re
r=Path('run')
n=(r/'nest.rdla').read_text()
m=(r/'minst.rdla').read_text()
velocity='velocities={'+','.join(['Vec3(12,2,0)']*30)+'}'
n=n.replace('SceneVariables {','SceneVariables {enable_motion_blur=true,motion_steps={-1,0},')
n=n.replace('RdlInstancerGeometry("ins"){','RdlInstancerGeometry("ins"){'+velocity+',')
(r/'movingnest.rdla').write_text(n)
q=(r/'quad.rdla').read_text()
for i,name in [(4,'boxonly'),(5,'sphereonly')]:
 s=re.sub('^local g'+str(i)+'=.*\n','',q,flags=re.M)
 s=s.replace(',g'+str(i),'').replace(',{g'+str(i)+',"",m,ls}','')
 (r/(name+'.rdla')).write_text(s)
# Reuse the translating transforms and add a real nested prototype.
m=m.replace('references={RdlMeshGeometry("proto")}','references={RdlInstancerGeometry("mid")}')
line=next(x for x in n.splitlines() if x.startswith('RdlInstancerGeometry("mid")'))
m=m.replace('local g0=',line+'\nlocal g0=').replace('Layer("layer"){{','Layer("layer"){{RdlInstancerGeometry("mid"),"",m,ls},{')
(r/'nestedtranslation.rdla').write_text(m)
