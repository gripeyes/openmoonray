"""Read-only comparison of RGB in clean-loader smoke renders."""
import math
from pathlib import Path
from statistics import mean
import OpenImageIO as oi

oi.attribute('threads',1)
p=Path(__file__).parent/'results'
def rgb(file):
    b=oi.ImageBuf(str(file))
    if not b.read(): raise RuntimeError(b.geterror())
    s=b.spec()
    data=[c for y in range(s.height) for x in range(s.width) for c in b.getpixel(x,y)[:3]]
    if not data or not all(map(math.isfinite,data)) or max(data)<=0:raise ValueError(file)
    return data
print('host\tmode\tmean\trms_vs_scalar\tpeak_vs_scalar')
for host in ('native','solaris'):
    def path(mode):
        return p/(f'{mode}.exr' if host=='native' else f'solaris-{mode}.png')
    ref=rgb(path('scalar'))
    for mode in ('scalar','vectorized','xpu'):
        vals=rgb(path(mode))
        d=[a-b for a,b in zip(vals,ref,strict=True)]
        print(host,mode,mean(vals),math.sqrt(mean(x*x for x in d)),max(map(abs,d)),sep='\t')
