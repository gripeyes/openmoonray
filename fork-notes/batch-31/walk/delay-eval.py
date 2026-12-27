from pathlib import Path
from statistics import median,mean,stdev
from math import sqrt,isfinite
import json
import OpenImageIO as oi
oi.attribute('threads',1)
def line(*values):
 print(*[format(x,'.8g') if type(x)==float else x for x in values],sep='\t')
cases=json.loads(Path('cases.json').read_text())
def group(build,case,mode):
 rows=[];images=[]
 for i in range(8):
  name=f'{build}/{case}-{mode}-{i}'
  r=Path(name+'.done').read_text().split()
  rows.append(list(map(float,r[3:])))
  b=oi.ImageBuf(name+'.exr')
  img=[v for y in range(b.spec().height) for x in range(b.spec().width) for v in b.getpixel(x,y)[:3]]
  assert all(map(isfinite,img))
  images.append(img)
 t=[r[0]*1000 for r in rows]
 y=[r[1] for r in rows]
 center=[r[2] for r in rows]
 var=sum(sum((v-sum(t)/8)**2 for v in t) for t in zip(*images))/(len(images[0])*7)
 return t,y,center,var,images
def z(d):
 se=stdev(d)/sqrt(len(d))
 return mean(d)/se if se else (0 if not mean(d) else float('inf'))
line('case','mode','base_ms','delayed_ms','baseMin','baseMax','rrMin','rrMax','baseMean','rrMean','zPaired','baseRMS','rrRMS','gainPctEqualNoise','centerBase','centerRR','zCenter','maxSVBase','maxSVRR')
for case in cases:
 for mode in ('s','v'):
  t,y,c,var,images=group('base',case,mode)
  u,x,d,new,trial=group('delayed',case,mode)
  if mode=='s':ref=images;rr=trial
  def peak(a,b):return max(max(abs(x-y) for x,y in zip(p,q)) for p,q in zip(a,b))
  line(case,mode,median(t),median(u),min(t),max(t),min(u),max(u),mean(y),mean(x),z([b-a for a,b in zip(y,x)]),sqrt(var),sqrt(new),100*(1-median(u)*new/(median(t)*var)),mean(c),mean(d),z([b-a for a,b in zip(c,d)]),peak(ref,images),peak(rr,trial))
