from pathlib import Path
import subprocess as s, shlex, os, re, sys
home=Path.home()
root=home/'coding/moonray-dev/batch-53/together'
build=home/'coding/moonray-build/obj'
old=home/'coding/moonray-build/src/moonray/moonray'
out=root.parent/'together-objects'
out.mkdir(exist_ok=True)
def git(*a): return s.check_output(['git','-C',str(root),*a],text=True).splitlines()
changed=set(git('diff','--name-only','989fc3f','HEAD'))
changed={p for p in changed if p.endswith(('.h','.cc','.mm','.inl','.metal'))}
targets=[]
objmap={}
seen=set()
prefix=str(old)+'/'
for dep in (build/'moonray/moonray/lib/rendering').rglob('*.o.d'):
    raw=dep.read_text()
    if not any((prefix+c+' ').encode() in b'' for c in []): pass

    paths=raw.replace('\\\n',' ').split()
    if not any(p.startswith(prefix) and p[len(prefix):] in changed for p in paths): continue
    src=next((p for p in paths if p.startswith(prefix) and p.endswith(('.cc','.mm','.cpp','.cxx'))),None)
    if not src: continue
    rel=src[len(prefix):]
    if not (root/rel).exists(): continue
    folder=next((p for p in dep.parents if p.name=='CMakeFiles'),None)
    if not folder: continue
    fm=folder/dep.relative_to(folder).parts[0]/'flags.make'
    if not fm.exists(): continue
    lang='OBJCXX' if rel.endswith('.mm') else 'CXX'
    vals={}
    for line in fm.read_text().splitlines():
        if ' = ' in line:
            k,v=line.split(' = ',1)
            vals[k]=v
    args=[]
    for k in ('DEFINES','INCLUDES','FLAGS'):
        args+=shlex.split(vals.get(lang+'_'+k,''))
    args=[x.replace(prefix,str(root)+'/') for x in args]
    dest=out/(str(len(targets))+'.o')
    targets.append((rel,args,dest))
    objmap[str(dep)[:-2]]=str(dest)
    seen.add(rel)
print('Selected',len(targets),'translation units',flush=True)
(out/'manifest.tsv').write_text(''.join(f'{r}\t{d}\n' for r,a,d in targets))
missing=sorted(c for c in changed if c.endswith(('.cc','.mm')) and c.startswith('lib/rendering/') and c not in seen)
print('Changed source without cached recipe:',missing,flush=True)
errors=0
metal=out/'default.metallib'
proc=s.run(['xcrun','metal','-std=metal3.1','-ffast-math',str(root/'lib/rendering/rt/gpu/metal/MetalGPUPrograms.metal'),'-o',str(metal)],stdout=s.PIPE,stderr=s.STDOUT,text=True)
print('Metal shader',proc.returncode,flush=True)
(out/'metal.log').write_text(proc.stdout)
if proc.returncode:
    errors+=1
    print(proc.stdout,flush=True)
for rel,args,dest in targets:
    cmd=['/usr/bin/c++',*args,'-c',str(root/rel),'-o',str(dest)]
    proc=s.run(cmd,stdout=s.PIPE,stderr=s.STDOUT,text=True)
    print(rel,proc.returncode,flush=True)
    if proc.returncode:
        errors+=1
        print(proc.stdout,flush=True)
    if sum(f.stat().st_size for f in out.glob('*.o'))>150*1024**2:
        print('Scratch limit reached',flush=True); errors+=1; break
print('Failed:',errors,'missing:',len(missing),flush=True)
sys.exit(bool(errors or missing))
