#!/usr/bin/env python3
import argparse, os, re, shutil, signal, subprocess as sp, time
from pathlib import Path
R=Path(__file__).resolve().parent
W=R.parent/'ui-build01/hou.sh'
FLOOR=10*1024**3

def busy():
    rows=sp.check_output(['ps','-axo','pid=,ppid=,%cpu=,command='],text=True).splitlines()
    procs={}
    roots=set()
    for row in rows:
        a=row.strip().split(maxsplit=3)
        if len(a)!=4: continue
        pid,ppid,cpu,cmd=a
        procs[pid]=(ppid,float(cpu),cmd)
        if any(s in cmd.lower() for s in ('spektrasynthetic','painterly-ofx')): roots.add(pid)
    for pid,(_,cpu,_) in procs.items():
        if cpu<5: continue
        seen=set()
        while pid in procs and pid not in seen:
            if pid in roots: return True
            seen.add(pid); pid=procs[pid][0]
    return False

def run(mode,i):
    if shutil.disk_usage(R).free<FLOOR: raise RuntimeError('disk floor')
    while busy(): time.sleep(10)
    tag=f'accept-{mode}-{i:02d}'
    image=R/(tag+'.exr')
    log=R/(tag+'.log')
    stats=R/(tag+'.stats')
    trace=R/(tag+'.process')
    if any(p.exists() for p in (image,log,stats,trace)): raise RuntimeError('output already exists: '+tag)
    env=dict(os.environ,HDMOONRAY_EXEC_MODE=mode,HDMOONRAY_THREADS='4',HDMOONRAY_INFO='1',OCIO='/path/to/local-home/coding/authored-DRTs/config-acescg-ocio2.4.ocio')
    cmd=['nice','-n','10','bash',str(W),'husk','-R','HdMoonrayRendererPlugin','-j','4','-f','32','-c','/cameras/stress_camera','-r','64','64','-o',str(image),str(R/'stress.usdc')]
    with log.open('x') as out, trace.open('x') as tr:
        tr.write('PREFIX '+str(W.parent.parent/'install')+'\nMODE '+mode+'\nCMD '+repr(cmd)+'\n'); tr.flush()
        p=sp.Popen(cmd,stdout=out,stderr=sp.STDOUT,env=env,cwd=R,start_new_session=True)
        start=time.monotonic(); paused=None; total=0
        try:
            while p.poll() is None:
                now=time.monotonic()
                if shutil.disk_usage(R).free<FLOOR: raise RuntimeError('disk floor')
                if busy() and paused is None:
                    os.killpg(p.pid,signal.SIGSTOP); paused=now
                elif not busy() and paused is not None:
                    os.killpg(p.pid,signal.SIGCONT); total+=now-paused; paused=None
                if paused is None:
                    ps=sp.check_output(['ps','-axo','pid=,ppid=,%cpu=,command='],text=True)
                    tr.write('TIME '+str(round(now-start,1))+'\n')
                    for line in ps.splitlines():
                        if any(s in line.lower() for s in ('husk','mcrt_computation','arras4_node')) and str(os.getpid()) not in line:
                            tr.write(line+'\n')
                    try:
                        gpu=sp.run(['ioreg','-r','-c','IOAccelerator','-l'],capture_output=True,text=True,timeout=5).stdout
                        for line in gpu.splitlines():
                            if 'PerformanceStatistics' in line: tr.write('GPU '+line.strip()+'\n')
                    except sp.TimeoutExpired: pass
                    tr.flush()
                if now-start-total>600 and paused is None: raise RuntimeError('timeout')
                try: p.wait(timeout=3)
                except sp.TimeoutExpired: pass
        finally:
            if p.poll() is None:
                os.killpg(p.pid,signal.SIGTERM); os.killpg(p.pid,signal.SIGCONT)
                try: p.wait(timeout=15)
                except sp.TimeoutExpired: os.killpg(p.pid,signal.SIGKILL); p.wait()
        tr.write(f'EXIT {p.returncode} ACTIVE {time.monotonic()-start-total:.2f}\n')
    if not image.exists(): raise RuntimeError(tag+' missing image; exit '+str(p.returncode))
    q=sp.run(['/opt/homebrew/bin/oiiotool','--info','-v','--stats',str(image)],capture_output=True,text=True)
    stats.write_text(q.stdout+q.stderr)
    if p.returncode or q.returncode: raise RuntimeError(tag+' process failure')
    # OIIO reports one minimum and maximum per channel; reject black RGB.
    m=re.search(r'Stats Max:\s*([^\n]+)',q.stdout)
    if not m: raise RuntimeError(tag+' missing image statistics')
    vals=[float(v) for v in m.group(1).split()[:4]]
    if len(vals)<3 or not all(__import__('math').isfinite(x) for x in vals) or max(vals[:3])<=1e-6:
        raise RuntimeError(tag+' blank/nonfinite image')
    sd=re.search(r'Stats StdDev:\s*([^\n]+)',q.stdout)
    if not sd or max(float(v) for v in sd.group(1).split()[:3])<=1e-6:
        raise RuntimeError(tag+' uniform image')
    logtext=log.read_text(errors='replace')
    expected='Executing a vectorized render' if mode=='vectorized' else 'Executing an XPU render'
    if mode=='vectorized' and expected not in logtext: raise RuntimeError(tag+' wrong execution mode')
    if mode=='xpu' and not re.search(r'Executing .*?(?:XPU|xpu|GPU)|[Uu]sing .*?(?:XPU|Metal)',logtext):
        raise RuntimeError(tag+' XPU not confirmed; inspect log')
    print(tag,'OK',flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--mode',choices=['vectorized','xpu','both'],default='both')
    a.add_argument('--start',type=int,default=1)
    a.add_argument('--end',type=int,default=20)
    v=a.parse_args()
    for mode in (['vectorized','xpu'] if v.mode=='both' else [v.mode]):
        for i in range(v.start,v.end+1): run(mode,i)
