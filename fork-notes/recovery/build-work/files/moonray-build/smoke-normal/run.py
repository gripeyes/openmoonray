import pathlib
import subprocess as sp
import sys

folder=pathlib.Path(__file__).resolve().parent
prefix=pathlib.Path(sys.argv[1]).resolve()
out=folder/'results'
out.mkdir(exist_ok=True)
env=dict(HOME=str(pathlib.Path.home()),PATH='/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin',
         REZ_MOONRAY_ROOT=str(prefix),RDL2_DSO_PATH=str(prefix/'rdl2dso'),
         MOONRAY_CLASS_PATH=str(prefix/'shader_json'),TMPDIR=str(folder),
         DYLD_PRINT_LIBRARIES='1')
mode=sys.argv[2]
assert mode in ('scalar','vectorized','xpu')
kind=sys.argv[3] if len(sys.argv)>3 else 'native'
log=out/f'{kind}-{mode}.log'
if kind=='native':
    cmd=[str(prefix/'bin/moonray'),'-info','-threads','4','-exec_mode',mode,
         '-in',str(folder/'scene.rdla'),'-out',str(out/f'{mode}.exr')]
elif kind=='solaris':
    env['HOUDINI_PACKAGE_SKIP']='1'
    cmd=['/bin/bash',str(folder/'solaris.sh'),str(prefix),mode]
else:
    raise ValueError(kind)
with log.open('x') as file:
    rc=sp.run(cmd,env=env,cwd=folder,stdout=file,stderr=sp.STDOUT,timeout=240)
print(kind, mode, rc.returncode)
sys.exit(rc.returncode)
