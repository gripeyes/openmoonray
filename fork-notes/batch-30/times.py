from render import *
import re,random,csv,statistics
cases=['mesh','points','inst']
variants=[('base','vectorized',0,0),('base','xpu',0,0),('mix','xpu',0,0),('mix','xpu',1,0),('mix','xpu',1,1)]
def busy():
 return subprocess.call(['bash','-c','source $B/env;idle'])!=0
f=b/'timings.tsv'
done={x.split('\t')[0] for x in f.read_text().splitlines()} if f.exists() else set()
for rep in range(5):
 for j,k in enumerate(cases):
  for i in range(len(variants)):
   v=(i+rep+j)%len(variants);build,mode,four,over=variants[v]
   tag=f'{k}-{rep}-{v}'
   if tag in done:continue
   if busy():sys.exit(2)
   os.environ.update(MOONRAY_METAL4=str(four),MOONRAY_METAL_OVERLAP=str(over))
   load=os.getloadavg()[0];run(build,'bench'+k,tag,mode)
   log=pathlib.Path('run/'+tag+'.log').read_text()
   if v: assert 'Using GPU: Apple M2' in log and ('Metal 4 shadow dispatch' in log)==bool(four)
   def sec(t):
    m=re.search(t+r'\s+= (\d+):(\d+):([.\d]+)',log)
    return sum(float(a)*x for a,x in zip(m.groups(),(3600,60,1))) if m else -1
   with f.open('a') as out:print(tag,round(load,2),sec('Total time'),sec('Building GPU BVH'),sep='\t',file=out)
