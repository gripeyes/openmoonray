"""Compile the files behind the off-by-default volume, frustum, curve and hair switches with those switches on. Repository untouched (clang VFS overlay)."""
import subprocess as s, shlex, re, json, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
h=Path.home(); r=h/'coding/moonray-dev/batch-53/together'; b=h/'coding/moonray-build/obj'; old=str(h/'coding/moonray-build/src/moonray/moonray')+'/'
o=r.parent/'together-objects'; t=o/'trial'; t.mkdir(exist_ok=True)
pat=re.compile(r'(constexpr bool k(?:Native\w*Qualified|Test\w+) = )false;')
files=[p for p in (r/'lib/rendering').rglob('*') if p.suffix in('.h','.mm','.cc') and pat.search(p.read_text(errors='ignore'))]
roots=[]
for i,p in enumerate(files):
    c=t/f'{i}-{p.name}'; c.write_text(pat.sub(r'\1true;',p.read_text())); print('switch on:',p.relative_to(r),pat.findall(p.read_text()))
    rel=p.relative_to(r)
    for virt in {p, r/'include/moonray'/rel.relative_to('lib')}: roots.append({'type':'file','name':str(virt),'external-contents':str(c)})
(t/'overlay.yaml').write_text(json.dumps({'version':0,'case-sensitive':'false','use-external-names':'false','roots':roots}))
man={}
for n in('manifest.tsv','closure-manifest.tsv'):
    for l in (o/n).read_text().splitlines():
        a,d=l.split('\t');
        if Path(d).exists(): man[a]=d
names={p.name for p in files}
def uses(src,seen=None):
    seen=set() if seen is None else seen
    q=r/src
    if q.name in names: return True
    if q in seen or not q.is_file(): return False
    seen.add(q)
    for inc in re.findall(r'#\s*(?:include|import) ["<]([^">]+)',q.read_text(errors='ignore')):
        for c in (q.parent/inc, r/'lib'/inc.replace('moonray/','',1)):
            c=c.resolve()
            if c.exists() and str(c).startswith(str(r)):
                if uses(str(c.relative_to(r)),seen): return True
    return False
jobs=[]
for dep in (b/'moonray/moonray/lib/rendering').rglob('*.o.d'):
    ps=dep.read_text().replace('\\\n',' ').split()
    src=next((p[len(old):] for p in ps if p.startswith(old) and p.endswith(('.cc','.mm','.cpp'))),None)
    if src not in man or not uses(src): continue
    f=next(p for p in dep.parents if p.name=='CMakeFiles'); fm=f/dep.relative_to(f).parts[0]/'flags.make'
    v=dict(l.split(' = ',1) for l in fm.read_text().splitlines() if ' = ' in l)
    L='OBJCXX' if src.endswith('.mm') else 'CXX'
    a=sum((shlex.split(v.get(L+'_'+k,'')) for k in('DEFINES','INCLUDES','FLAGS')),[])
    a=['-I'+str(r/'include')]+[x.replace(old,str(r)+'/') for x in a]
    if 'GPUAccelerator.cc' in src: a+=['-x','objective-c++']
    d=t/(Path(man[src]).stem+'-trial.o'); jobs.append((src,man[src],a,d))
print('compile',[j[0] for j in jobs],flush=True)
def go(j):
    p=s.run(['/usr/bin/c++',*j[2],'-ivfsoverlay',str(t/'overlay.yaml'),'-DMOONRAY_NATIVE_PHASE2_TRIALS=1','-c',str(r/j[0]),'-o',str(j[3])],stdout=s.PIPE,stderr=s.STDOUT,text=True)
    print(j[0],p.returncode,p.stdout[-2500:] if p.returncode else '',flush=True); return p.returncode
with ThreadPoolExecutor(2) as e: bad=sum(map(bool,e.map(go,jobs)))
if bad: sys.exit(1)
sw={j[1]:str(j[3]) for j in jobs}; lk=o/'links-trial'; lk.mkdir(exist_ok=True)
objs={}; links={}
for dep in (b/'moonray/moonray/lib').rglob('*.o.d'):
    ps=dep.read_text().replace('\\\n',' ').split(); src=next((p[len(old):] for p in ps if p.startswith(old) and p.endswith(('.cc','.mm','.cpp'))),None)
    if src in man:
        ob=str(dep)[:-2]; objs[ob]=sw.get(man[src],man[src])
        if man[src] in sw:
            f=next(p for p in dep.parents if p.name=='CMakeFiles'); links[f/dep.relative_to(f).parts[0]/'link.txt']=1
for l in links:
    c=l.parents[2]; a=shlex.split(l.read_text()); i=a.index('-o'); n=Path(a[i+1]).name; a[i+1]=str(lk/n)
    for k,x in enumerate(a):
        if k==i+1: continue
        if x.endswith('.o'): q=str((c/x).resolve()); a[k]=objs.get(q,q)
        elif x.endswith(('.dylib','.a')) and not x.startswith(('/','@')): a[k]=str((c/x).resolve())
    p=s.run(a,cwd=c,stdout=s.PIPE,stderr=s.STDOUT,text=True); print('LINK',n,p.returncode,p.stdout[-1500:] if p.returncode else ''); bad+=p.returncode
sys.exit(bool(bad))
