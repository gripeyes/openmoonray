import os,subprocess,sys,ctypes,time,pathlib,signal
b=pathlib.Path(os.environ['B']);os.chdir(b)
lib=ctypes.CDLL('/usr/lib/libproc.dylib')
def run(build,scene,name,mode):
 tag='run/'+name
 e=dict(os.environ,TH='4')
 t=time.monotonic()
 with open(tag+'.log','w') as f:
  j='/Applications/MoonRay/installs/openmoonray';z=str(b/build)
  e.update(RDL2_DSO_PATH=j+'/rdl2dso',MOONRAY_CLASS_PATH=j+'/shader_json',REZ_MOONRAY_ROOT=z+'/root',DYLD_LIBRARY_PATH=z,DYLD_INSERT_LIBRARIES=z+'/librendering_rt.dylib')
  p=subprocess.Popen([j+'/bin/moonray','-info','-threads','4','-exec_mode',mode,'-in','run/'+scene+'.rdla','-out',tag+'.exr'],env=e,stdout=f,stderr=f)
  peak=0;data=(ctypes.c_uint64*32)()
  while True:
   try:p.wait(timeout=.1);break
   except subprocess.TimeoutExpired:
    if lib.proc_pidinfo(p.pid,4,0,ctypes.byref(data),96)>0:peak=max(peak,data[1])
    if peak>2048*1024**2 or time.monotonic()-t>45:p.kill();p.wait();raise RuntimeError('memory or time limit')
  if p.returncode:raise RuntimeError((name,p.returncode))
  print(name,round(time.monotonic()-t,4),peak//1048576,flush=True)
if __name__=='__main__':run(*sys.argv[1:])
