"""Render source fixtures against the staged and installed renderers."""
import argparse,hashlib,json,math,re,time
from pathlib import Path
import subprocess as sp
from statistics import mean
import OpenImageIO as oi
oi.attribute('threads',1)
p=argparse.ArgumentParser()
p.add_argument('manifest',type=Path)
p.add_argument('--prefix',type=Path,required=True)
p.add_argument('--only',default='.')
p.add_argument('--no-old',action='store_true')
args=p.parse_args()
folder=Path(__file__).parent
cache=folder/'cache'
cache.mkdir(exist_ok=True)
old=Path('/Applications/MoonRay/installs/openmoonray')
rows=json.loads(args.manifest.read_text())
prefix=args.prefix.resolve()
def guard():
    disk=sp.check_output(["df","-Pk",str(cache)],text=True).splitlines()[1].split()
    if int(disk[3]) < 10*1024*1024:
        raise SystemExit("Deferred at the 10 GiB disk floor")
    for line in sp.check_output(['ps','-Ao','%cpu,command'],text=True).splitlines()[1:]:
        a=line.split(None,1)
        if len(a)==2 and ('SpektraSynthetic' in a[1] or 'painterly-ofx' in a[1]) and float(a[0])>5:
            raise SystemExit('Deferred for SpektraSynthetic activity')
def image(path):
    b=oi.ImageBuf(str(path))
    if not b.read():return None
    data=[c for j in range(b.spec().height) for i in range(b.spec().width) for c in b.getpixel(i,j)[:3]]
    return data if data and all(map(math.isfinite,data)) and max(data)>0 else None
def render(build,mode,scene,ocio=None):
    key=hashlib.sha256((str(build)+mode+(str(ocio) if ocio else "")+str((build/'bin/moonray').stat().st_mtime_ns)).encode()+scene.read_bytes()).hexdigest()[:20]
    path=cache/(key+'.exr')
    stat=cache/(key+'.json')
    log=cache/(key+'.log')
    if stat.is_file():
        saved=json.loads(stat.read_text())
        return saved,image(path) if saved['rc']==0 else None
    guard()
    env=dict(HOME=str(Path.home()),PATH='/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin',
             REZ_MOONRAY_ROOT=str(build),RDL2_DSO_PATH=str(build/'rdl2dso'),
             MOONRAY_CLASS_PATH=str(build/'shader_json'),TMPDIR=str(cache),OIIO_THREADS='1')
    if ocio: env['OCIO']=ocio
    start=time.monotonic()
    with log.open('w') as f:
        try: rc=sp.run([build/'bin/moonray','-info','-threads','4','-exec_mode',mode,
                        '-in',scene,'-out',path],env=env,cwd=scene.parent,stdout=f,stderr=f,timeout=60).returncode
        except sp.TimeoutExpired: rc=124
    notes=[]
    for line in log.read_text(errors='replace').splitlines():
        if re.search(r'(Error:|Warning \(lib.render\)|fatal error|falling back|GPU bundled intersection ray utilization)',line,re.I):
            notes.append(re.sub(r'\x1b\[[0-9;]*m','',line.strip())[:210])
    saved=dict(rc=rc,wall=time.monotonic()-start,file=key,notes=notes[:5])
    stat.write_text(json.dumps(saved)+'\n')
    return saved,image(path) if rc==0 else None
def compare(a,b):
    if a is None or b is None:return (None,None)
    scale=max(mean(map(abs,a)),1e-10)
    d=[x-y for x,y in zip(a,b,strict=True)]
    return (mean(d)/scale, math.sqrt(mean(x*x for x in d))/scale)
for row in rows:
    case=row['case']
    if not re.search(args.only,case):continue
    for role in ('default','changed'):
        path=Path(row[role]).resolve()
        modes={}
        for mode in ('scalar','vectorized','xpu'):
            status, modes[mode]=render(prefix,mode,path,row.get('ocio'))
            print(json.dumps(dict(case=case,role=role,mode=mode,mean=mean(modes[mode]) if modes[mode] else None,**status)),flush=True)
        for mode in ('vectorized','xpu'):
            print(json.dumps(dict(case=case,role=role,agreement=mode,relative_mean_rms=compare(modes['scalar'],modes[mode]))),flush=True)
        if role=='default':
            base=modes
            if row.get('installed_default') and not args.no_old:
                status,ref=render(old,'scalar',path,row.get('ocio'))
                print(json.dumps(dict(case=case,old_default=compare(ref,base['scalar']),**status)),flush=True)
        else:
            for mode in ('scalar','vectorized','xpu'):
                print(json.dumps(dict(case=case,effect=mode,relative_mean_rms=compare(base[mode],modes[mode]))),flush=True)
