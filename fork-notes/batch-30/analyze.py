from pathlib import Path
import math,statistics as st,csv,os,re
import OpenImageIO as oi
oi.attribute('threads',1)
p=Path(os.environ['B']);os.chdir(p/'run')
def read(f):
 buf=oi.ImageBuf(str(f)+'.exr');spec=buf.spec()
 assert spec.width and spec.nchannels>=3
 return [v for j in range(spec.height) for i in range(spec.width) for v in buf.getpixel(i,j)[:3]]
def compare(x,r):
 assert len(x)==len(r)
 m=st.fmean(r)
 return 100*(st.fmean(x)/m-1),100*math.sqrt(st.fmean((a-b)**2 for a,b in zip(x,r)))/m
tim={k:(float(l),float(t),float(h)) for k,l,t,h in csv.reader((p/'timings.tsv').open(),delimiter='\t')}
f=(p/'quality.tsv').open('w');print('scene round variant load seconds bvh mean_percent rms_percent'.replace(' ','\t'),file=f)
for k in ('mesh','points','inst'):
 a=[read(f'{k}-{j}-0') for j in range(5)]
 for v in range(5):
  fields=[]
  for j in range(5):
   tag=f'{k}-{j}-{v}'
   x=read(tag);m,e=compare(x,a[j] if v else a[(j+1)%5]);t=tim[tag]
   print(k,j,v,*t,m,e,sep='\t',file=f)
   fields.append((t[1],m,e))
  t,m,e=zip(*fields)
  print(k,v,'%.3f %.3f-%.3f mean %+.4f rms %.3f'%(st.median(t),min(t),max(t),st.fmean(m),st.median(e)))
 z=[re.findall(r'PROBE .*?cpu_us (\S+) gpu_us (\S+) disagreement (\d+) (\d+) distance (\d+)',l)[0] for l in Path('probe'+k+'.log').read_text().splitlines() if l.startswith('PROBE ')][1:]
 print('closest',k,*[st.median(map(float,h)) for h in zip(*z)])
f.close()
with (p/'agreement.tsv').open('w') as f:
 print('backend scene rays extra missed pct'.replace(' ','\t'),file=f)
 for backend in ('ray','v4','mix'):
  tot=[0]*3
  for k in (p/'scenes').read_text().split():
   log=Path(backend+'_'+k+'.log')
   if not log.exists():continue
   n,a,b=map(int,re.search(r'CHECK rays (\d+).*?free (\d+).*?hit (\d+)',log.read_text()).groups())
   print(backend,k,n,a,b,100*(a+b)/n if n else 'CPU',sep='\t',file=f)
   tot=[v+w for v,w in zip(tot,[n,a,b])]
  print(backend,tot)
