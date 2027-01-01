from pathlib import Path
import math
import os
import re
import signal
import subprocess as sp
import sys
import time

root=Path(__file__).resolve().parent
final=Path('/Applications/MoonRay/installs/openmoonray')
hfs=Path('/Applications/Houdini/Houdini22.0.508/Frameworks/Houdini.framework/Versions/Current/Resources')
env=dict(os.environ)
for k in ('HOUDINI_PACKAGE_SKIP','HOUDINI_PACKAGE_DIR','HOUDINI_USER_PREF_DIR','HOUDINI_PATH',
          'PXR_PLUGIN_PATH','PXR_PLUGINPATH_NAME','DYLD_LIBRARY_PATH','DYLD_INSERT_LIBRARIES',
          'DYLD_FALLBACK_LIBRARY_PATH','HDMOONRAY_EXEC_MODE','HDMOONRAY_DISABLE_RENDER'):
    env.pop(k,None)
env.update(HOUDINI_MAXTHREADS='4',HDMOONRAY_THREADS='4',HDMOONRAY_LOCAL_RESERVED_CORES='4',OIIO_THREADS='2')
normal_host = '''from pathlib import Path
import hou,sys
from pxr import Plug,UsdGeom
p=Plug.Registry().GetPluginWithName("hd_moonray")
assert p and Path(p.path).parent == Path("/Applications/MoonRay/installs/openmoonray/plugin"),p
assert p.Load()
ctx=hou.node("/stage")
src=ctx.createNode("sublayer","VeiledFaceNormalPackage")
src.parm("filepath1").set(sys.argv[1])
stage=src.stage()
assert stage.GetPrimAtPath("/sopcreate1/sculpt")
assert UsdGeom.GetStageMetersPerUnit(stage)==1
print(hou.applicationVersionString(),hou.homeHoudiniDirectory(),p.path,flush=True)
'''
with (root/'normal-houdini.log').open('w') as log:
    sp.run([str(hfs/'bin/hython'),'-c',normal_host,str(root/'normal-smoke.usda')],
           cwd=root,env=env,stdout=log,stderr=sp.STDOUT,check=True,timeout=90)
for mode in os.environ.get('VERIFY_MODES','vectorized xpu').split():
    current=dict(env,HDMOONRAY_EXEC_MODE=mode,HDMOONRAY_INFO='1',DYLD_PRINT_LIBRARIES='1')
    image=root/f'normal-{mode}.exr'
    logfile=root/f'normal-{mode}.log'
    with logfile.open('w') as log:
        proc=sp.Popen([str(hfs/'bin/husk'),'-R','HdMoonrayRendererPlugin','-j','4','-f','32',
                      '-o',str(image),str(root/'normal-smoke.usda')],
                      cwd=root,env=current,stdout=log,stderr=sp.STDOUT,start_new_session=True)
        try:
            rc=proc.wait(timeout=120)
        except sp.TimeoutExpired:
            os.killpg(proc.pid,signal.SIGTERM)
            try:
                proc.wait(timeout=15)
            except sp.TimeoutExpired:
                os.killpg(proc.pid,signal.SIGKILL)
                proc.wait(timeout=15)
            raise
    text=logfile.read_text()
    assert rc==0 and image.is_file(),(mode,rc,logfile)
    assert str(final/'plugin/hd_moonray.dylib') in text,(mode,'installed delegate not seen')
    assert str(final/'lib/libmessage_impl.dylib') in text,(mode,'installed transport not seen')
    assert 'Not enough data written to fill frame' not in text,mode
    assert {'vectorized':'Executing a vectorized render','metal':'Rendering with native Metal'}.get(mode,'Executing an xpu render') in text,mode
    stats=sp.check_output(['/opt/homebrew/bin/oiiotool','--threads','2',str(image),'--printstats'],text=True)
    (root/f'normal-{mode}.stats').write_text(stats)
    def numbers(label):
        return list(map(float,re.search(r'Stats '+label+r':\s*([^\n(]+)',stats)[1].split()))
    avg=numbers('Avg')
    assert len(avg)==4 and max(avg[:3])>1e-4 and avg[3]>0,(mode,avg)
    assert not sum(numbers('NanCount'))+sum(numbers('InfCount')),mode
    if mode=='xpu':
        gpu=float(re.search(r'GPU bundled intersection ray utilization\s*=\s*([0-9.]+)%',text)[1])
        assert gpu>0,gpu
        print(f'{mode} RGB mean {sum(avg[:3])/3:.5f}, alpha {avg[3]:.5f}, GPU intersections {gpu:.2f}%',flush=True)
    else:
        print(f'{mode} RGB mean {sum(avg[:3])/3:.5f}, alpha {avg[3]:.5f}',flush=True)
