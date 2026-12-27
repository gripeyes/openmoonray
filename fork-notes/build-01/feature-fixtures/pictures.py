from pathlib import Path
import json,sys,math
import OpenImageIO as oi
oi.attribute('threads',1)
p=Path(__file__).parent
rows={}
for kind in ['lights/results','materials/results-complete','colour/results']:
 for line in (p/(kind+'.jsonl')).read_text().splitlines():
  r=json.loads(line)
  if r.get('mode')=='scalar' and r.get('mean') is not None:rows[(r['case'],r['role'])]=r['file']
cases=['rect-ies','rect-focus-tint','intensity-filter','skin-controlled-artist','walk-interior-color','physical-layers',
       'thin-film-base','fuzz-threads','triplanar-hex-color','ocio-srgb']
cols,rows_count=5,2
w,h,g=64,64,3
image=oi.ImageBuf(oi.ImageSpec(cols*(2*w+2*g)-g,rows_count*(h+g)-g,3,oi.UINT8))
def gamma(v):
 v=min(1.,max(0.,v))
 return 12.92*v if v<.0031308 else 1.055*v**(1/2.4)-.055
for i,k in enumerate(cases):
 if not all((k,s) in rows for s in ('default','changed')):continue
 a,b=(oi.ImageBuf(str(p/'cache'/(rows[(k,s)]+'.exr'))) for s in ('default','changed'))
 vals=sorted(c for b0 in (a,b) for y in range(h) for x in range(w) for c in b0.getpixel(x,y)[:3])
 scale=.8/max(.001,vals[int(len(vals)*.99)])
 for j,b0 in enumerate((a,b)):
  for y in range(h):
   for x in range(w):
    image.setpixel((i%cols)*(2*w+2*g)+j*(w+g)+x,(i//cols)*(h+g)+y,
                   tuple(gamma(v*scale) for v in b0.getpixel(x,y)[:3]))
assert image.write(sys.argv[1]),image.geterror()
