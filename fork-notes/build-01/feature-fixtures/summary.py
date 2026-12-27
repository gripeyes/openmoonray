import collections,csv,json,sys
from pathlib import Path
from statistics import median
import math
import OpenImageIO as oi
oi.attribute('threads',1)
p=Path(__file__).parent
rows=collections.defaultdict(list)
for f in sys.argv[1:]:
 for line in Path(f).read_text().splitlines():
  r=json.loads(line)
  rows[r['case']].append(r)
def metric(rows,condition,key):
 r=next((x for x in rows if condition(x)),{})
 return r.get(key,(None,None))
def rnum(x):return '-' if x is None else format(x,'.6g')
def beauty(tag):
 b=oi.ImageBuf(str(p/'cache'/(tag+'.exr')))
 if not b.read():return []
 return [c for j in range(b.spec().height) for i in range(b.spec().width) for c in b.getpixel(i,j)[:3]]
w=csv.writer(sys.stdout,delimiter='\t',lineterminator='\n')
w.writerow(['case','finite_lit_count','enabled_scalar_mean_change','enabled_scalar_rms_change','effect_by_mode','old_default_mean_change','old_default_rms_change','enabled_scalar_vector_mean_delta','enabled_scalar_xpu_mean_delta','enabled_vector_xpu_rms','errors','gpu_fallback'])
for case,data in rows.items():
 actual=[r for r in data if 'mode'in r]
 images={r['mode']:r['file'] for r in actual if r['role']=='changed' and r['mean'] is not None}
 default=metric(data,lambda r:'old_default'in r,'old_default')
 effect=metric(data,lambda r:r.get('effect')=='scalar','relative_mean_rms')
 effects=[]
 for m in ['scalar','vectorized','xpu']:
  e=metric(data,lambda r:r.get('effect')==m,'relative_mean_rms')
  if e[1] is not None and e[1]>1e-4:effects.append(m)
 ve=metric(data,lambda r:r.get('role')=='changed' and r.get('agreement')=='vectorized','relative_mean_rms')[0]
 xp=metric(data,lambda r:r.get('role')=='changed' and r.get('agreement')=='xpu','relative_mean_rms')[0]
 vx=None
 if 'vectorized'in images and 'xpu'in images:
  a,b=(beauty(images[m]) for m in ['vectorized','xpu'])
  if a and b: vx=math.sqrt(sum((x-y)**2 for x,y in zip(a,b,strict=True))/len(a))
 errors=[f"{r['role']}/{r['mode']}:"+str(r['rc'] or 'black') for r in actual if r['rc'] or r['mean'] is None]
 fallback=sum(any('falling back' in n.lower() for n in r['notes']) for r in actual)
 w.writerow([case,f"{sum(r['mean'] is not None for r in actual)}/{len(actual)}",*[rnum(x) for x in effect],
             ','.join(effects) or '-',*[rnum(x) for x in default],rnum(ve),rnum(xp),rnum(vx),','.join(errors) or '-',fallback])
