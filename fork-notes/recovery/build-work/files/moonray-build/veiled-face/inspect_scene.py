import hou
hou.hipFile.load('/path/to/local-home/coding/moonray-build/veiled-face/veildface-init3.hiplc',suppress_save_prompt=True,ignore_load_warnings=True)
s=hou.node('/stage')
print('DISPLAY',s.displayNode())
for n in s.children():
 print('NODE',n.path(), n.type().name(),'inputs', [x.path() if x else None for x in n.inputs()], 'flags', [(a, getattr(n,a)()) for a in ('isDisplayFlagSet','isBypassed') if hasattr(n,a)])
 for p in n.parms():
  if p.parmTemplate().type()==hou.parmTemplateType.String:
   try:
    v=p.unexpandedString()
    if any(x in v.lower() for x in ('/users/','hip','usd','png','exr','tx','$job')): print(' PATH',p.path(),v[:350])
   except: pass
