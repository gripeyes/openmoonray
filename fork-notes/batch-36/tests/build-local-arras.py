"""Link changed hdMoonRay objects and a real-process smoke test in scratch."""
import argparse
from pathlib import Path
import shlex
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('objects',type=Path)
parser.add_argument('output',type=Path)
parser.add_argument('--build',type=Path,default=Path.home()/'coding/moonray-build/obj')
parser.add_argument('--install',type=Path,default=Path('/Applications/MoonRay/installs/openmoonray'))
args = parser.parse_args()
root=Path(__file__).resolve().parents[3]
repo=root/'moonray/hydra/hdMoonray'
recipe=args.build/'moonray/hydra/hdMoonray/plugin/hd_moonray'
cmake=recipe/'CMakeFiles/hd_moonray.dir'
work=args.output.resolve()
work.mkdir(parents=True,exist_ok=True)
library=work/'hd_moonray.dylib'
original=args.install/'plugin/hd_moonray.dylib'

def run(argv):
    subprocess.run(list(map(str,argv)),cwd=work,check=True)

def rpaths(image):
    lines=subprocess.check_output(['otool','-l',image],text=True).splitlines()
    return [lines[i+2].strip().removeprefix('path ').rsplit(' (offset ',1)[0]
            for i,line in enumerate(lines) if line.strip()=='cmd LC_RPATH']

recipe_args=shlex.split((cmake/'link.txt').read_text())
link=[]
i=0
while i<len(recipe_args):
    token=recipe_args[i]
    if recipe_args[i:i+3]==['-Xlinker','-rpath','-Xlinker']:
        i+=4
        continue
    if token.startswith('-Wl,-rpath,'):
        i+=1
        continue
    if token=='-o':
        link.extend(['-o',library])
        i+=2
        continue
    if token.endswith('.o'):
        changed=args.objects/Path(token).name
        token=changed if changed.is_file() else (recipe/token).resolve(strict=True)
    elif token.endswith('.dylib') and not token.startswith('@') and not Path(token).is_absolute():
        token=(args.install/'lib'/Path(token).name).resolve(strict=True)
    link.append(token)
    i+=1
link.extend(f'-Wl,-rpath,{path}' for path in [*rpaths(original),str(args.install/'lib')])
run(link)
run(['/usr/bin/codesign','--force','--sign','-',library])

flags=dict(line.split(' = ',1) for line in (cmake/'flags.make').read_text().splitlines() if ' = ' in line)
opts=sum((shlex.split(flags[key]) for key in ('CXX_DEFINES','CXX_INCLUDES','CXX_FLAGS')),[])
source=Path(__file__).with_name('LocalArrasViewport.cc')
binary=work/'LocalArrasViewport'
python_framework = next(Path(path)/'Python' for path in rpaths(original)
                        if (Path(path)/'Python').is_file())
direct_libs = [args.install/'lib'/name for name in
               ('libscene_rdl2.dylib','libhydramoonray.dylib',
                'libcommon_fb_util.dylib','librender_logging.dylib')]
direct_libs += [python_framework,args.install.parent/'lib/libjsoncpp.dylib']
run(['/usr/bin/c++', '-iquote',repo/'plugin/hd_moonray', '-I',repo/'lib',*opts,
     source, library,*direct_libs,
     *[f'-Wl,-rpath,{path}' for path in (work,*rpaths(original),args.install/'lib')],
     '-o',binary])
