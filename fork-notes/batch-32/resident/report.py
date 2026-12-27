from pathlib import Path
import math,statistics,struct,sys
from statistics import mean,stdev,median
def table(stage):
 rows=Path(stage+'.tsv').read_text().splitlines()
 return [dict(zip(rows[0].split(),map(float,line.split())),idx=i) for i,line in enumerate(rows[1:])]
def image(r):
 data=(Path('images')/('check%d.bin'%r['idx'])).read_bytes()
 return [v/n for *rgb,n in struct.iter_unpack('3f44xI4x',data) for v in rgb]
def z(a,b):
 se=math.hypot(stdev(a),stdev(b))/math.sqrt(len(a))
 return abs(mean(a)-mean(b))/se if se else float(mean(a)!=mean(b))*1e20
def paired(a,b):
 d=[x-y for x,y in zip(a,b)]
 se=stdev(d)/math.sqrt(len(d))
 return abs(mean(d))/se if se else (0 if not mean(d) else math.inf)
def write(name,data):
 with open(name+'.ppm','wb') as f:
  f.write(b'P6\n80 80\n255\n')
  f.write(bytes(round(255*min(1,x**(1/2.2))) for x in data))
if 'check' in sys.argv:
 rows=table('check')
 print('scene mode meanY SE deltaSE_cpu deltaSE_brute rmsNoise rmse_vs_paired_cpu')
 for scene in range(4):
  for mode in range(4 if scene<3 else 3):
   group=[r for r in rows if r['scene']==scene and (3 if r['brute'] else r['mode'])==mode]
   assert len(group)==8
   y=[r['Y'] for r in group]
   samples=[image(r) for r in group]
   avg=[sum(v)/8 for v in zip(*samples)]
   noise=math.sqrt(sum((x-a)**2 for img in samples for x,a in zip(img,avg))/(7*len(avg)))
   if not mode: cpu=y; ref=avg
   if mode==1: gpu=y
   print(scene,mode,*['%.8g'%x for x in [mean(y),stdev(y)/math.sqrt(8),z(cpu,y) if mode==3 else paired(cpu,y),z(gpu,y) if mode==3 else math.nan,noise,math.sqrt(mean((a-b)**2 for a,b in zip(ref,avg)))]])
   write('scene%d_%d'%(scene,mode),avg)
if 'time' in sys.argv:
 rows=table('time')
 print('scene mode median_ms min max gpu_ms wait_ms copy_ms maxCommand_ms nsSample')
 for scene in range(3):
  for mode in range(3):
   a=[r for r in rows if r['scene']==scene and r['mode']==mode and r['seed']>500]
   assert len(a)==5
   t=[r['wall'] for r in a]
   print(scene,mode,median(t),min(t),max(t),*[median(r[k] for r in a) for k in ('gpu','wait','copy')],max(r['maxCommand'] for r in a),round(1e6*median(t)/a[0]['samples'],2))
