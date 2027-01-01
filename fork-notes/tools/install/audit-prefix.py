from pathlib import Path
import subprocess
import sys
root,build=map(Path,sys.argv[1:])
magic={b'\xca\xfe\xba\xbe',b'\xca\xfe\xba\xbf',b'\xcf\xfa\xed\xfe',
       b'\xce\xfa\xed\xfe',b'\xfe\xed\xfa\xcf',b'\xbe\xba\xfe\xca'}
objects=[]
paths=[]
for p in root.rglob('*'):
    if p.is_symlink():
        if str(build) in str(p.readlink()):
            paths.append(str(p.relative_to(root)))
        continue
    if not p.is_file():
        continue
    with p.open('rb') as binary:
        if binary.read(4) in magic:
            objects.append(str(p))
            continue
    if p.suffix in {'.sh','.cmake','.json','.ds','.py','.pc','.txt','.conf','.xml'}:
        if str(build).encode() in p.read_bytes():
            paths.append(str(p.relative_to(root)))
for start in range(0,len(objects),125):
    output=subprocess.check_output(['otool','-l',*objects[start:start+125]],text=True)
    file=''
    for line in output.splitlines():
        if line.startswith(str(root)):
            file=line
        if line.strip().startswith(('path ','name ')) and str(build) in line:
            paths.append(file+' '+line.strip())
print('Audited',len(objects),'Mach-O executables, loaders and link libraries')
if paths:
    print('\n'.join(paths[:30]))
    sys.exit(1)
print('No build-folder paths in runtime configuration, symlinks or Mach-O load commands')
