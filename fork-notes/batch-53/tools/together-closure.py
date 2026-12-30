from pathlib import Path
import subprocess as s, shlex, sys
home=Path.home()
root=home/'coding/moonray-dev/batch-53/together'
build=home/'coding/moonray-build/obj'
old=home/'coding/moonray-build/src/moonray/moonray'
out=root.parent/'together-objects'
def git(*a): return s.check_output(['git','-C',str(root),*a],text=True).splitlines()
changed=set(git('diff','--name-only','989fc3f','HEAD'))
aliases={'include/moonray/'+p[4:]:p for p in changed if p.startswith('lib/')}
prev={}
for line in (out/'manifest.tsv').read_text().splitlines():
    rel,dest=line.split('\t')
    prev[rel]=Path(dest)
targets=[]
prefix=str(old)+'/'
for dep in (build/'moonray/moonray/lib').rglob('*.o.d'):
    paths=dep.read_text().replace('\\\n',' ').split()
    relevant=[p[len(prefix):] for p in paths if p.startswith(prefix)]
    if not any(p in changed or p in aliases for p in relevant): continue
    src=next((p for p in relevant if p.endswith(('.cc','.mm','.cpp','.cxx'))),None)
    if not src or not (root/src).exists(): continue
    folder=next((p for p in dep.parents if p.name=='CMakeFiles'),None)
    if not folder: continue
    fm=folder/dep.relative_to(folder).parts[0]/'flags.make'
    if not fm.exists(): continue
    lang='OBJCXX' if src.endswith('.mm') else 'CXX'
    vals=dict(line.split(' = ',1) for line in fm.read_text().splitlines() if ' = ' in line)
    args=[]
    for k in ('DEFINES','INCLUDES','FLAGS'): args+=shlex.split(vals.get(lang+'_'+k,''))
    args=[x.replace(prefix,str(root)+'/') for x in args]
    custom=next((line for line in fm.read_text().splitlines() if str(dep).split('/obj/')[-1].removesuffix('.d')+'_FLAGS' in line),'')
    if 'GPUAccelerator.cc' in src: args+=['-x','objective-c++']
    args=['-I'+str(root/'include'),*args]
    # Prior objects compiled before overlay. Rebuild only if they consumed a changed alias.
    alias_used=any(p in aliases for p in relevant)
    if src in prev and prev[src].exists(): continue
    dest=out/('closure-'+str(len(targets))+'.o')
    targets.append((src,args,dest))
print('Overlay headers',len(aliases),'additional or corrected TUs',len(targets),flush=True)
(out/'closure-manifest.tsv').write_text(''.join(f'{r}\t{d}\n' for r,a,d in targets))
errors=0
for rel,args,dest in targets:
    proc=s.run(['/usr/bin/c++',*args,'-c',str(root/rel),'-o',str(dest)],stdout=s.PIPE,stderr=s.STDOUT,text=True)
    print(rel,proc.returncode,flush=True)
    if proc.returncode:
        errors+=1
        print(proc.stdout,flush=True)
    size=sum(p.stat().st_size for p in out.glob('*.o'))+sum(p.stat().st_size for p in out.glob('*.metallib'))
    if size>165*1024**2:
        print('Scratch ceiling reached',flush=True)
        errors+=1
        break
print('Closure failures',errors,flush=True)
sys.exit(bool(errors))
