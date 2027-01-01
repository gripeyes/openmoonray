import hou
for k in ('Vop','Lop','Sop'):
 c=hou.nodeTypeCategories().get(k)
 print(k,c and c.name())
 if c:
  print(*sorted(n for n,v in c.nodeTypes().items() if 'moonray' in n.lower() or 'dwa' in n.lower() or (k=='Lop' and n in ('light','camera','rendersettings','materiallibrary','sublayer'))),sep='\n')
