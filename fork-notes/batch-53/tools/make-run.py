"""make-run.py NAME [trial]: clone the staged install (APFS, no real space) and put the batch 53 libraries in it."""
import subprocess as s, shlex, shutil, sys
from pathlib import Path
h=Path.home(); b=h/'coding/moonray-build'; d=h/'coding/moonray-dev/batch-53'; o=d/'together-objects'
name=sys.argv[1]; links=o/(sys.argv[2] if len(sys.argv)>2 else 'links')
run=d/name
if not run.exists(): s.run(['cp','-Rc',str(b/'install'),str(run)],check=True)
exe=o/'moonray'
if not exe.exists() or exe.stat().st_mtime<(o/'moonray-entry.o').stat().st_mtime:
    cwd=b/'obj/moonray/moonray/cmd/raas_cmd/moonray'
    a=shlex.split((cwd/'CMakeFiles/moonray.dir/link.txt').read_text())
    a[a.index('-o')+1]=str(exe); a=[str(o/'moonray-entry.o') if x.endswith('moonray.cc.o') else x for x in a]
    s.run(a,cwd=cwd,check=True)
def rpaths(f):
    L=s.check_output(['otool','-l',str(f)],text=True).splitlines()
    return [L[i+2].split('path ')[1].split(' (offset')[0] for i,x in enumerate(L) if 'cmd LC_RPATH' in x]
want=rpaths(b/'install/lib/librendering_rndr.dylib')
def put(src,dst):
    if dst.exists(): dst.unlink()
    shutil.copy2(src,dst)
    ref=b/'install'/dst.relative_to(run)
    for r in rpaths(dst): s.run(['install_name_tool','-delete_rpath',r,str(dst)],check=True,stderr=s.DEVNULL)
    for r in want: s.run(['install_name_tool','-add_rpath',r,str(dst)],check=True,stderr=s.DEVNULL)
    A=lambda f:[l.split(' (')[0].strip() for l in s.check_output(['otool','-L',str(f)],text=True).splitlines()[1:]]
    names={Path(x).name:x for x in A(ref)}
    for x in A(dst):
        n=names.get(Path(x).name)
        if n and n!=x: s.run(['install_name_tool','-change',x,n,str(dst)],check=True,stderr=s.DEVNULL)
    s.run(['codesign','-f','-s','-',str(dst)],check=True,stderr=s.DEVNULL)
    left=[x for x in A(dst) if 'moonray-build/obj' in x]; print(dst.relative_to(run),'ok' if not left else left)
base=o/'links'
for f in sorted(base.glob('*.dylib')):
    src=links/f.name if (links/f.name).exists() else f
    put(src,run/'lib'/f.name)
put(exe,run/'bin/moonray')
(run/'shaders/default.metallib').unlink(); shutil.copy2(o/'default.metallib',run/'shaders/default.metallib')
