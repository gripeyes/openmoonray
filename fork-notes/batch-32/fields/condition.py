"""Reconstruct float32 inputs at double precision, independently of both tracers."""
from pathlib import Path
import math, struct
def f(x):
    return struct.unpack('f',struct.pack('f',float(x)))[0]
def sub(a,b): return [x-y for x,y in zip(a,b)]
def add(a,b): return [x+y for x,y in zip(a,b)]
def mul(a,x): return [v*x for v in a]
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return [a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3)]
def norm(a): return math.sqrt(dot(a,a))
def unit(a): return mul(a,1/norm(a))
def worst(a): return max(map(abs,a))
def ulp(x): return 2**(math.floor(math.log2(abs(x)))-23)
print('case ray geom prim type absCos minAltitudeOrRadius maxDelta maxCPUerror maxGPUerror cpuResidualULP gpuResidualULP cpuPointErr gpuPointErr'.replace(' ','\t'))
for record in Path('outliers.tsv').read_text().splitlines():
    scene,line=record.split('\t',1)
    r=line.split()
    a=list(map(f,r[4:22]))
    org,d,cpu,gpu=a[:3],a[3:6],a[6:12],a[12:18]
    kind=r[22]
    verts=list(map(f,r[23:]))
    A=verts[:3]
    if kind=='sphere':
        radius=verts[3]
        center=sub(A,org)
        t=(dot(d,center)-math.sqrt(dot(d,center)**2-dot(d,d)*(dot(center,center)-radius**2)))/dot(d,d)
        normal=unit(sub(mul(d,t),center))
        def actual(h): return h[3:]
        def point(h): return add(A,mul(actual(h),radius))
        exact=normal
        length=radius
    else:
        e,g=sub(verts[3:6],A),sub(verts[6:9],A)
        normal=unit(cross(e,g))
        length=norm(cross(e,g))/max(norm(e),norm(g),norm(sub(e,g)))
        t=dot(normal,sub(A,org))/dot(normal,d)
        delta=sub(add(org,mul(d,t)),A)
        area=norm(cross(e,g))
        u,v=dot(cross(delta,g),normal)/area,dot(cross(e,delta),normal)/area
        exact=[u,v] if kind=='first' else [1-v,u+v]
        def actual(h): return h[1:3]
        def point(h):
            u,v=actual(h)
            if kind=='second': u,v=u+v-1,1-u
            return add(A,add(mul(e,u),mul(g,v)))
    ref=add(org,mul(d,t))
    scale=ulp(max(worst(org),worst(verts),worst(mul(d,t))))
    residual=[norm(sub(point(h),add(org,mul(d,h[0]))))/scale for h in (cpu,gpu)]
    err=[worst(sub(actual(h),exact)) for h in (cpu,gpu)]
    pos=[norm(sub(point(h),ref)) for h in (cpu,gpu)]
    values=[abs(dot(normal,unit(d))),length,worst(sub(actual(cpu),actual(gpu))),*err,*residual,*pos]
    print(scene,*r[1:4],kind,*['%.7g'%x for x in values],sep='\t')
