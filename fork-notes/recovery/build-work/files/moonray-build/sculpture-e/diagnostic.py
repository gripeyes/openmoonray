from pathlib import Path
import json
import sys
import sculpture
folder, source, prepared = (Path(arg).resolve() for arg in sys.argv[1:])
for label, path in [('source',source),('mipmapped',prepared)]:
    scene=sculpture.make_scene(96,54,1,path)
    (folder/(label+'.rdla')).write_text(scene)
