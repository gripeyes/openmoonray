from pathlib import Path
import re
r=Path('run')
n=(r/'nest.rdla').read_text()
m=(r/'minst.rdla').read_text()
velocity=re.search(r'velocities=\{[^}]*\}',m)[0]
n=n.replace('SceneVariables {','SceneVariables {enable_motion_blur=true,motion_steps={-1,0},')
n=n.replace('RdlInstancerGeometry("ins"){','RdlInstancerGeometry("ins"){'+velocity+',')
(r/'movingnest.rdla').write_text(n)
q=(r/'quad.rdla').read_text()
for i,name in [(4,'boxonly'),(5,'sphereonly')]:
 s=re.sub('^local g'+str(i)+'=.*\n','',q,flags=re.M)
 s=s.replace(',g'+str(i),'').replace(',{g'+str(i)+',"",m,ls}','')
 (r/(name+'.rdla')).write_text(s)
