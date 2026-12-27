from pathlib import Path
import re
r=Path("run")
s=(r/"inst.rdla").read_text().replace('RdlMeshGeometry("proto"){','RdlMeshGeometry("proto"){side_type=1,')
def reflect(m):
 a=m[1].split(',')
 for i in range(3): a[i]=str(-float(a[i]))
 return 'Mat4('+','.join(a)+')'
(r/'mirror.rdla').write_text(re.sub(r'Mat4\(([^)]*)\)',reflect,s))
s=(r/'side.rdla').read_text()
(r/'back.rdla').write_text(s.replace('vertices_by_index={0,1,2,3}','vertices_by_index={0,3,2,1}'))
