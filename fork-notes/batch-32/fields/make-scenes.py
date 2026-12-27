from pathlib import Path
import re
r=Path('run')
def subset(name,base,exclude):
 s=(r/(base+'.rdla')).read_text()
 for k in exclude:
  s=re.sub(r'^local g'+str(k)+r'=.*\n','',s,flags=re.M)
  s=s.replace(',g'+str(k), '').replace(',{g'+str(k)+',"",m,ls}', '')
 (r/(name+'.rdla')).write_text(s)
subset('quad','prims',[1,2,3])
subset('deform','motion',[2])
s=(r/'points.rdla').read_text().replace('SceneVariables {','SceneVariables {enable_motion_blur=true,motion_steps={-1,0},')
def moving(m):
 first=m.group(1)
 second=re.sub(r'Vec3\(([^,]+),',lambda v:'Vec3('+str(float(v[1])+.15)+',',first)
 return 'vertex_list_0={'+first+'},vertex_list_1={'+second+'}'
s=re.sub(r'vertex_list_0=\{([^}]+)\}',moving,s)
(r/'movingpoints.rdla').write_text(s)
s=(r/'inst.rdla').read_text()
for case,flag in [('instmask','visible_in_camera=false'),('instshadow','visible_shadow=false')]:
 (r/(case+'.rdla')).write_text(s.replace('RdlInstancerGeometry("ins"){','RdlInstancerGeometry("ins"){'+flag+','))
