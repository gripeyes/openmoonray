from pathlib import Path
import subprocess as s, shlex, sys
home=Path.home()
base=home/'coding/moonray-build/obj'
old=home/'coding/moonray-build/src/moonray/moonray'
batch=home/'coding/moonray-dev/batch-53'
out=batch/'together-objects'
manifest={}
for name in ('manifest.tsv','closure-manifest.tsv'):
    for line in (out/name).read_text().splitlines():
        src,dest=line.split('\t')
        if Path(dest).exists(): manifest[src]=dest
objects={}
groups={}
for dep in (base/'moonray/moonray/lib').rglob('*.o.d'):
    paths=dep.read_text().replace('\\\n',' ').split()
    src=next((p[len(str(old))+1:] for p in paths if p.startswith(str(old)+'/') and p.endswith(('.cc','.mm','.cpp','.cxx'))),None)
    if src not in manifest: continue
    obj=Path(str(dep)[:-2])
    objects[str(obj)]=manifest[src]
    cf=next(p for p in dep.parents if p.name=='CMakeFiles')
    link=cf/dep.relative_to(cf).parts[0]/'link.txt'
    if link.exists(): groups.setdefault(link,[]).append(obj)
print('Mapped',len(objects),'objects across',len(groups),'link targets',flush=True)
linkout=out/'links'
linkout.mkdir(exist_ok=True)
for link in sorted(groups):
    cwd=link.parents[2]
    args=shlex.split(link.read_text())
    oi=args.index('-o')
    name=Path(args[oi+1]).name
    orig=cwd/args[oi+1]
    if name=='librendering_pbr.dylib':
        print('SKIP',name,'191 MiB exceeds budget',flush=True)
        continue
    dest=linkout/name
    args[oi+1]=str(dest)
    for i,a in enumerate(args):
        if i==oi+1: continue
        if a.endswith('.o'):
            path=str((cwd/a).resolve())
            args[i]=objects.get(path,path)
        elif a.endswith(('.dylib','.a')) and not a.startswith(('/','@')):
            args[i]=str((cwd/a).resolve())
    estimate=orig.stat().st_size if orig.exists() else 0
    used=sum(p.stat().st_size for p in out.rglob('*') if p.is_file())
    if used+estimate>165*1024**2:
        print('SKIP',name,'budget',flush=True)
        continue
    proc=s.run(args,cwd=cwd,stdout=s.PIPE,stderr=s.STDOUT,text=True)
    print('LINK',name,proc.returncode,flush=True)
    if proc.returncode: print(proc.stdout,flush=True)
