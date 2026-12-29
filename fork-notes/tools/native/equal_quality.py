# noise against a clean reference, and the time a picture would need for the noise of the first one. q.py ref name...
import subprocess,sys,array,re,tempfile,os
T=os.path.join(tempfile.mkdtemp(),"p.pfm")
def load(f):
    subprocess.run(['oiiotool',f,'--ch','R,G,B','-d','float','-o',T],check=True); b=open(T,'rb').read(); h=b.split(b'\n',3); a=array.array('f',h[3]); 
    if float(h[2])>0: a.byteswap()
    return a[1::3]
r=load(sys.argv[1]); base=None
for n in sys.argv[2:]:
    a=load(n+'.exr'); m=sum(r)/len(r); e=0
    for x,y in zip(a,r): e+=(x-y)**2/(y+.05*m)**2 if y+.05*m>0 else 0
    e/=len(r); L=open(n+'.log').read(); t=re.search(r'Native Metal finished in ([\d.]+)',L)
    t=float(t[1]) if t else (lambda x:sum(float(v)*w for v,w in zip(x.split(':'),(3600,60,1))))(re.findall(r'Total time\s+= ([\d:.]+)',L)[-1])
    base=base or (e*t); print(f'{n:20s} noise {100*e**.5:6.2f}%  time {t:6.2f} s  speed at equal quality {base/(e*t):.2f}x')
