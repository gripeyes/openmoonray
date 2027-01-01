"""Audit dyld load images by process. The two ABI aliases may share a UUID."""
import collections
from pathlib import Path
import re
import sys
pattern=re.compile(r'^dyld\[(\d+)\]: <([0-9A-Fa-f-]+)> (/.+)$')
failed=False
for arg in sys.argv[1:]:
    path=Path(arg)
    data=collections.defaultdict(dict)
    for line in path.read_text(errors='replace').splitlines():
        m=pattern.match(line)
        if not m: continue
        pid,u,library=m.groups()
        name=Path(library).name
        for group in ('libtbb','libtbbmalloc','libOpenImageDenoise'):
            if name.startswith(group+'.'):
                data[pid].setdefault(group,{})[u]=library
    print(path.name)
    if not data:failed=True
    for pid, families in sorted(data.items()):
        for fam,images in sorted(families.items()):
            print(pid,fam,len(images),*images.values(),sep='\t')
            if len(images)!=1 or any('/Applications/Houdini/' not in v for v in images.values()):
                failed=True
sys.exit(int(failed))
