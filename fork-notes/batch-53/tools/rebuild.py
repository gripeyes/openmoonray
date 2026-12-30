"""rebuild.py src...: recompile these batch 53 sources (switches off) into together-objects."""
import subprocess as s, shlex, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
h=Path.home(); r=h/'coding/moonray-dev/batch-53/together'; b=h/'coding/moonray-build/obj/moonray/moonray/lib'; old=str(h/'coding/moonray-build/src/moonray/moonray')+'/'; o=r.parent/'together-objects'
man={}
for n in('manifest.tsv','closure-manifest.tsv'):
    for l in (o/n).read_text().splitlines():
        a,d=l.split('\t')
        if Path(d).exists() or a not in man: man[a]=d
jobs=[]
for dep in b.rglob('*.o.d'):
    ps=dep.read_text().replace('\\\n',' ').split(); src=next((p[len(old):] for p in ps if p.startswith(old) and p.endswith(('.cc','.mm'))),None)
    if src not in sys.argv[1:]: continue
    f=next(p for p in dep.parents if p.name=='CMakeFiles'); v=dict(l.split(' = ',1) for l in (f/dep.relative_to(f).parts[0]/'flags.make').read_text().splitlines() if ' = ' in l)
    a=sum((shlex.split(v.get(('OBJCXX_' if src.endswith('.mm') else 'CXX_')+k,'')) for k in('DEFINES','INCLUDES','FLAGS')),[])
    jobs.append((src,['-I'+str(r/'include')]+[x.replace(old,str(r)+'/') for x in a],man[src]))
assert len(jobs)==len(sys.argv)-1,(jobs)
def go(j):
    p=s.run(['/usr/bin/c++',*j[1],'-c',str(r/j[0]),'-o',j[2]],stdout=s.PIPE,stderr=s.STDOUT,text=True); print(j[0],p.returncode,p.stdout[-2000:] if p.returncode else '',flush=True); return p.returncode
with ThreadPoolExecutor(3) as e: sys.exit(any(list(e.map(go,jobs))))
