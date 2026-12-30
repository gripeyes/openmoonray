from pathlib import Path
import subprocess as s, shlex
h=Path.home()
r=h/'coding/moonray-dev/batch-53/together'
b=h/'coding/moonray-build'
old=b/'src/moonray/moonray'
f=b/'obj/moonray/moonray/cmd/raas_cmd/moonray/CMakeFiles/moonray.dir/flags.make'
v=dict(x.split(' = ',1) for x in f.read_text().splitlines() if ' = ' in x)
args=sum((shlex.split(v['CXX_'+k]) for k in ('DEFINES','INCLUDES','FLAGS')),[])
args=[a.replace(str(old)+'/',str(r)+'/') for a in args]
out=r.parent/'together-objects/moonray-entry.o'
s.run(['/usr/bin/c++',*args,'-c',str(r/'cmd/raas_cmd/moonray/moonray.cc'),'-o',str(out)],check=True)
print(out)
