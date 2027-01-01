#!/usr/bin/env python3
"""Run the requested MoonRay scenes serially with one build prefix per mode."""
import argparse
import os
from pathlib import Path
import shutil
import signal
import subprocess
import time

MIN_FREE = 10 * 1024**3


def machine_busy():
    listing = subprocess.check_output(['ps','-axo','pid=,ppid=,%cpu=,command='], text=True)
    processes = {}
    watched = set()
    for line in listing.splitlines():
        cols = line.strip().split(maxsplit=3)
        if len(cols) != 4:
            continue
        pid, parent, cpu, command = cols
        processes[pid] = parent, float(cpu)
        if any(term in command.lower() for term in ('spektrasynthetic','painterly-ofx')):
            watched.add(pid)
    for pid, (_, cpu) in processes.items():
        if cpu < 5:
            continue
        ancestor = pid
        while ancestor in processes and ancestor != '1':
            if ancestor in watched:
                return True
            ancestor = processes[ancestor][0]
    return False



def space_ok(directory):
    return shutil.disk_usage(directory).free >= MIN_FREE


def render(root, scene, destination, job, mode):
    if not space_ok(destination):
        raise RuntimeError('Less than 10 GiB is free')
    while machine_busy():
        time.sleep(10)
        if not space_ok(destination):
            raise RuntimeError('Less than 10 GiB is free')
    env = dict(os.environ)
    for key in ('DYLD_LIBRARY_PATH','DYLD_INSERT_LIBRARIES','DYLD_FALLBACK_LIBRARY_PATH'):
        env.pop(key,None)
    env.update(HDMOONRAY_EXEC_MODE=mode, HDMOONRAY_INFO='1', HDMOONRAY_LOGLEVEL='3')
    image = destination / (job+'.exr')
    cmd = ['nice','-n','10','/bin/bash',str(Path(__file__).with_name('husk-env.sh')),
           str(root),'-R','HdMoonrayRendererPlugin','-j','4','-f','32',
           '-c','/cameras/veiled_face','-o',str(image),str(scene)]
    log = destination / (job+'.log')
    with log.open('x') as output:
        start = time.monotonic()
        proc = subprocess.Popen(cmd, cwd=destination, env=env, stdout=output,
                                stderr=subprocess.STDOUT, start_new_session=True)
        paused = None
        paused_total = 0.0
        try:
            while proc.poll() is None:
                now = time.monotonic()
                if not space_ok(destination):
                    raise RuntimeError('Render stopped at 10 GiB floor')
                busy = machine_busy()
                if busy and paused is None:
                    os.killpg(proc.pid, signal.SIGSTOP)
                    paused = now
                    print(job, 'paused for shared Mac', flush=True)
                elif not busy and paused is not None:
                    os.killpg(proc.pid, signal.SIGCONT)
                    paused_total += now-paused
                    paused = None
                    print(job, 'resumed', flush=True)
                if now-start-paused_total > 720 and paused is None:
                    raise RuntimeError('Render exceeded 720 active seconds')
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    continue
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGTERM)
                os.killpg(proc.pid, signal.SIGCONT)
                proc.wait(timeout=20)
    elapsed = time.monotonic()-start-paused_total
    print(f'{job}\t{proc.returncode}\t{elapsed:.3f}\t{paused_total:.3f}', flush=True)
    if proc.returncode or not image.is_file():
        raise RuntimeError(f'{job} failed. See {log.name}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene',type=Path)
    parser.add_argument('destination',type=Path)
    parser.add_argument('reference',type=Path)
    parser.add_argument('stage',type=Path)
    parser.add_argument('--mode',choices=('scalar','vectorized','xpu'))
    parser.add_argument('--name')
    args=parser.parse_args()
    args.destination.mkdir(parents=True,exist_ok=True)
    jobs=[(args.stage,args.name or args.mode,args.mode)] if args.mode else [
        (args.reference,'installed-scalar','scalar'),
        (args.stage,'new-scalar','scalar'),
        (args.stage,'new-vector','vectorized'),
        (args.stage,'new-gpu','xpu')]
    for root, job, mode in jobs:
        render(root.resolve(),args.scene.resolve(),args.destination.resolve(),job,mode)
