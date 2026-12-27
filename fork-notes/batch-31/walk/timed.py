from pathlib import Path
import math,os,subprocess,re,sys,json
import OpenImageIO as oi
oi.attribute('threads',1)
C=Path(__file__).resolve().parent
os.chdir(C)
J='/Applications/MoonRay/installs/openmoonray'
manifest=json.loads(Path('cases.json').read_text())
def run(build,case,mode,i):
 tag=f'{build}/{case}-{mode[0]}-{i}'
 if Path(tag+'.done').exists():return
 subprocess.run(['bash','gap'],check=True,stdout=subprocess.DEVNULL)
 lib=str(C/build)
 data=manifest[case]
 e=dict(os.environ,RDL2_DSO_PATH=J+'/rdl2dso',MOONRAY_CLASS_PATH=J+'/shader_json',REZ_MOONRAY_ROOT=J,TMPDIR=str(C),DYLD_LIBRARY_PATH=lib,DYLD_INSERT_LIBRARIES=lib+'/librendering_pbr.dylib',OMP_NUM_THREADS='2',OIIO_THREADS='1',TBB_NUM_THREADS='4',WALK_INTERIOR=str(int(case=='interior')),**data['env'])
 if build in ('delayed','profile'):e['DYLD_PRINT_LIBRARIES']='1'
 with open(tag+'.log','w') as f:
  p=subprocess.run([J+'/bin/moonray','-info','-threads','4','-exec_mode',mode,'-in',data['scenes'][i]['rdla'],'-out',tag+'.exr'],env=e,stdout=f,stderr=f,timeout=45)
 t=Path(tag+'.log').read_text(errors='replace')
 if p.returncode:
  print(t[-900:]);sys.exit(p.returncode)
 b=oi.ImageBuf(tag+'.exr');w,h=b.spec().width,b.spec().height
 vals=[sum(b.getpixel(x,y)[:3])/3 for y in range(h) for x in range(w)]
 assert w*h>0 and all(map(math.isfinite,vals)) and max(vals)>.001,(tag,w,h,max(vals,default=0))
 counts=[list(map(int,r.split())) for r in re.findall(r'walk steps exits nulls setup_ns trace_ns finish_ns ([0-9 ]+)',t)]
 if build=='delayed':assert lib+'/librendering_pbr.dylib' in t
 if build=='profile':assert counts and lib+'/librendering_pbr.dylib' in t,tag
 secs=re.search(r'Mcrt time += (\d+):(\d+):([.\d]+)',t)
 elapsed=sum(float(s)*k for s,k in zip(secs.groups(),[3600,60,1]))
 center=sum(vals[y*w+x] for y in range(h//4,3*h//4) for x in range(w//4,3*w//4))*4/(w*h)
 row=' '.join(map(str,[case,mode,i,elapsed,sum(vals)/len(vals),center,max(vals),*map(sum,zip(*counts))]))
 print(row,flush=True)
 Path(tag+'.done').write_text(row+'\n')
if __name__=='__main__':
 for i in range(int(sys.argv[2])):
  for case in sys.argv[3:]:
   for mode in (['vectorized','scalar'] if i%2==0 else ['scalar','vectorized']):
    builds=sys.argv[1].split(',')
    for build in (builds if (i+(mode=='scalar'))%2==0 else reversed(builds)):
     run(build,case,mode,i)
