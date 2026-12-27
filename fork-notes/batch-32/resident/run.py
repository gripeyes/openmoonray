import hashlib,os,subprocess,sys,struct,time,pathlib,statistics,math
from pathlib import Path
out=Path('images')
out.mkdir(exist_ok=True)
def gap():
    g=subprocess.run(['bash','gap'],capture_output=True,text=True)
    if g.returncode: sys.exit('Deferred '+g.stdout)
    return g.stdout.strip().split()[1]
def jobs(stage):
    if stage=='smoke':
        for mode in range(3): yield mode,1,93,48,4,0,0,0,.35,1
    elif stage=='check':
        for scene in range(4):
            for seed in range(8):
                for mode in range(3):
                    yield mode,scene,100+seed,80,16,0,0,0,.35,1
                if scene!=3: yield 0,scene,300+seed,80,32,1,0,0,.35,1
    elif stage=='edge':
        for scene in range(3):
            for c,r,k in [(0,.35,.01),(.12,0,1),(-.12,1,1)]:
                for mode in range(3): yield mode,scene,450,64,8,0,0,c,r,k
        for mode in range(3): yield mode,1,451,48,128,0,1,0,.35,1
        for mode in range(3): yield mode,2,100,80,16,0,0,0,.35,1
    elif stage=='time':
        for scene in range(3):
            for rep in range(6):
                for k in range(3): yield (rep+k)%3,scene,500+rep,144,16,0,0,0,.35,1
    else: raise ValueError(stage)
stage=sys.argv[1]
table=Path(stage+'.tsv')
key=hashlib.sha256()
for name in ['host','resident.metallib','run.py']:
    key.update(Path(name).read_bytes())
key.update(str(list(jobs(stage))).encode())
stamp=Path(stage+'.sha256')
if table.exists(): assert stamp.read_text()==key.hexdigest()
else: stamp.write_text(key.hexdigest())
done=len(table.read_text().splitlines())-1 if table.exists() else 0
gap()
with subprocess.Popen(['./host'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as host,table.open('a') as file:
    if not table.stat().st_size: print('mode scene seed width spp brute adaptive camera roughness scale wall gpu wait copy maxCommand baselineGPU Y stopped samples',file=file)
    for i,job in enumerate(jobs(stage)):
        if i<done: continue
        baseline=gap()
        name=out/(stage+str(i)+'.bin')
        print(*job,name,file=host.stdin,flush=True)
        result=host.stdout.readline().strip().split()
        assert len(result)==5,result
        film=name.read_bytes()
        assert len(film)==64*job[3]**2
        y=0; stopped=0; count=0
        for mean,m2,n,stop in struct.iter_unpack('48xffII',film):
            assert math.isfinite(mean+m2) and 0<n<=job[4] and (job[6] or n==job[4]) and mean>=0
            y+=mean;stopped+=stop;count+=n
        print(*job,*result,baseline,y/job[3]**2,stopped,count,file=file,flush=True)
        if stage=='time': name.unlink()
    host.stdin.close()
