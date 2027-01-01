import hou,csv
from pathlib import Path
out=Path.home()/'coding/moonray-build/ui-audit'
stage=hou.node('/stage')
with (out/'solaris.tsv').open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['node','folder','name','kind','default','help','conditionals'])
 def visit(ts,node,path=''):
  for t in ts:
   p=path+'/'+t.label()
   w.writerow([node,p,t.name(),str(t.type()),repr(t.defaultValue()) if hasattr(t,'defaultValue') else '',t.help(),repr(t.conditionals()) if hasattr(t,'conditionals') else ''])
   if isinstance(t,hou.FolderParmTemplate): visit(t.parmTemplates(),node,p)
 for name in ('rendersettings','light','renderproduct','rendervar','DW_MOONRAY::moonrayrendervars::1'):
  n=stage.createNode(name)
  visit(n.parmTemplateGroup().entries(),name)
  print(name,len(n.parms()),n.errors())
  n.destroy()
