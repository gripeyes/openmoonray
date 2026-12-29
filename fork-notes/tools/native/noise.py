# noise.py reference.exr picture.exr... : noise and average color against the reference
import subprocess,sys,re
def st(a,b,op='--sub'):
    o=subprocess.run(['oiiotool',a,'--ch','R,G,B',b,'--ch','R,G,B','--sub','--printstats'],capture_output=True,text=True,check=True).stdout
    g=lambda k:[float(x) for x in re.search(k+r':\s+([-\d.e ]+)',o)[1].split()[:3]]
    m=g('Stats Avg'); s=g('Stats StdDev'); return m,s
def mean(a):
    o=subprocess.run(['oiiotool',a,'--ch','R,G,B','--printstats'],capture_output=True,text=True,check=True).stdout
    return [float(x) for x in re.search(r'Stats Avg:\s+([-\d.e ]+)',o)[1].split()[:3]]
ref=sys.argv[1]; M=mean(ref)
for f in sys.argv[2:]:
    m,s=st(f,ref); print(f'{f:26s} noise '+' '.join(f'{100*x/y:.2f}%' for x,y in zip(s,M))+'   colour shift '+' '.join(f'{100*x/y:+.2f}%' for x,y in zip(m,M)))
