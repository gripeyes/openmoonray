import hou,sys
try: hou.hipFile.load(sys.argv[1],suppress_save_prompt=True,ignore_load_warnings=True)
except hou.LoadWarning as e: print('WARN',str(e)[:300])
st=hou.node('/stage')
for n in st.children(): print(n.name(),n.type().name(),'DISPLAY' if n.isDisplayFlagSet() else '',[i.name() for i in n.inputs() if i])
c=st.node('MOONRAY_CONTROLS')
for p in c.parms():
    t=p.parmTemplate().type().name()
    if t in('Label','Separator','FolderSet','Folder'): continue
    print(' ',p.name(),t,p.eval() if t!='Button' else '', p.menuLabels() if t=='Menu' else '')
s=[n for n in st.children() if n.isDisplayFlagSet()][0].stage()
print([str(p.GetPath()) for p in s.Traverse() if p.GetTypeName() in('Camera','RectLight','Mesh','DomeLight','DistantLight')], hou.frame())
