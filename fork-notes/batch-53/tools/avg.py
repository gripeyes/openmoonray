import subprocess,sys,array
for n in sys.argv[1:]:
    for m in('off-scalar','off-vectorized','on-metal'):
        try: subprocess.run(['oiiotool',f'{n}-{m}.exr','--ch','R,G,B','-o','t.pfm'],check=True,capture_output=True)
        except subprocess.CalledProcessError: continue
        f=open('t.pfm','rb');f.readline();W,H=map(int,f.readline().split());f.readline();a=array.array('f',f.read())
        print(f'{n:18}{m:16}',*('%.5f'%(sum(a[c::3])/(W*H)) for c in range(3)))
