import time,subprocess
from pathlib import Path
with subprocess.Popen(['./host'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as host,open('steady.tsv','x') as out:
    t=time.monotonic()
    print('elapsed scene seed wall gpu wait copy maxCommand baselineGPU',file=out)
    for i in range(12000):
        if time.monotonic()-t>=180: break
        guard=subprocess.run(['bash','gap'],capture_output=True,text=True)
        if guard.returncode: print('Interrupted',guard.stdout); break
        print(2,i%3,800+i,192,64,0,0,0,.35,1,'steady.bin',file=host.stdin,flush=True)
        row=host.stdout.readline().strip().split()
        assert len(row)==5
        print(round(time.monotonic()-t,3),i%3,i+800,*row,guard.stdout.split()[1],file=out,flush=True)
    host.stdin.close()
