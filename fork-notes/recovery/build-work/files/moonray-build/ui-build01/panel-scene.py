import hou
from pathlib import Path
p=Path(__file__).parent
stage=hou.node('/stage')
library=stage.createNode('materiallibrary','moonray_materials')
views=[]
def record(node,title):
    views.append((node.path(),title))
    return node
for key,title in [('DwaSkinMaterial','skin'),('DwaLayerMaterial','layers'),('DwaMetalMaterial','metal')]:
    typ=next(n for n in hou.vopNodeTypeCategory().nodeTypes() if n.endswith('::'+key+'::1'))
    n=record(library.createNode(typ,title),title)
light=record(stage.createNode('light','area_light'),'light')
flt=record(stage.createNode('DW_MOONRAY::moonraylightfilter::1','light_filter'),'light-filter')
camera=record(stage.createNode('camera','sculpture_camera'),'camera')
settings=record(stage.createNode('rendersettings','render_settings'),'render-settings')
rv=record(stage.createNode('DW_MOONRAY::moonrayrendervars::1','render_variables'),'render-vars')
obj=stage
mesh=record(obj.createNode('rendergeometrysettings','sample_geometry'),'geometry')
for i,node in enumerate(stage.children()):
    node.setPosition(hou.Vector2(0,-i*1.25))
import json
(p/'panels.json').write_text(json.dumps(views))
hou.hipFile.save(str(p/'MoonRay-panels.hip'))
