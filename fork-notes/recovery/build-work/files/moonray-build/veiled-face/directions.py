from pxr import Usd,UsdGeom
import math,struct,zlib
from pathlib import Path
r=Path('/path/to/local-home/coding/moonray-build/veiled-face')
s=Usd.Stage.Open(str(r/'stress.usdc'))
m=UsdGeom.Mesh(s.GetPrimAtPath('/sopcreate1/sculpt'))
pts=m.GetPointsAttr().Get(32)
norm=m.GetNormalsAttr().Get(32)
def png(path,w,h,pix):
 def chunk(t,b): return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 raw=b''.join(b'\0'+bytes(pix[y*w*3:(y+1)*w*3]) for y in range(h))
 path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
size=220; W=size*3; H=size*2
pix=bytearray(W*H*3)
for k,(u,v,d,sign) in enumerate([(0,1,2,1),(0,1,2,-1),(2,1,0,1),(2,1,0,-1),(0,2,1,1),(0,2,1,-1)]):
 lo=[min(p[i] for p in pts) for i in range(3)]; hi=[max(p[i] for p in pts) for i in range(3)]
 scale=(size-18)/max(hi[u]-lo[u],hi[v]-lo[v])
 zb=[-1e10]*(size*size)
 for p in pts:
  x=int((p[u]-(lo[u]+hi[u])/2)*scale+size/2)
  y=int(((lo[v]+hi[v])/2-p[v])*scale+size/2)
  z=p[d]*sign
  shade=int(65+170*(z-(lo[d] if sign>0 else -hi[d]))/(hi[d]-lo[d]))
  for dy in (-1,0,1):
   for dx in (-1,0,1):
    a=x+dx;b=y+dy
    if 0<=a<size and 0<=b<size and z>zb[b*size+a]:
     zb[b*size+a]=z
     pos=(((k//3)*size+b)*W+(k%3)*size+a)*3
     pix[pos:pos+3]=bytes((shade,shade,shade))
png(r/'directions.png',W,H,pix)
