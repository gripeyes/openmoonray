import hou
r='/path/to/local-home/coding/moonray-build/veiled-face'
hou.hipFile.load(r+'/veildface-init3.hiplc',suppress_save_prompt=True,ignore_load_warnings=True)
for n in hou.node('/stage').children():
 if 'automated_texture_builder' in n.type().name(): n.bypass(True)
for n in hou.node('/stage/sopcreate1').allSubChildren():
 if n.type().category()!=hou.sopNodeTypeCategory(): continue
 print(n.path(),n.type().name(), 'errors',n.errors(),'warnings',n.warnings(),flush=True)
 for p in n.parms():
  if p.parmTemplate().type()==hou.parmTemplateType.String:
   try:
    v=p.unexpandedString()
    if any(t in v.lower() for t in ('.usd','.bgeo','.obj','.abc','.fbx','.vdb','.hip','/users/')): print(' PATH',p.path(),v,flush=True)
   except: pass
 try:
  g=n.geometry();print(' GEO',len(g.points()),len(g.prims()),flush=True)
 except Exception as e: print('ERR',e,flush=True)
