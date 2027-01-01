import hou, csv, os, traceback
from pathlib import Path
root=Path.home()/'coding/moonray-build/install/plugin/houdini'
out=Path.home()/'coding/moonray-build/ui-audit'
rows=[]
errors=[]
def visit(templates, owner, path=''):
    for t in templates:
        p=path+'/'+t.label()
        try:
            rows.append([owner,p,t.name(),str(t.type()),repr(t.defaultValue()) if hasattr(t,'defaultValue') else '',t.help(),repr(t.conditionals()) if hasattr(t,'conditionals') else ''])
            if isinstance(t,hou.FolderParmTemplate): visit(t.parmTemplates(),owner,p)
        except Exception as e: errors.append([owner,t.name(),str(e)])
for file in sorted((root/'otls').glob('*.hda')):
    try:
        for d in hou.hda.definitionsInFile(str(file)):
            visit(d.parmTemplateGroup().entries(),d.nodeTypeName())
    except Exception as e: errors.append([file.name,'definition',str(e)])
with (out/'templates.tsv').open('w',newline='') as f:
    w=csv.writer(f,delimiter='\t');w.writerow(['type','folder','name','kind','default','help','conditionals']);w.writerows(rows)
for cat in (hou.vopNodeTypeCategory(),hou.lopNodeTypeCategory()):
    with (out/('types-'+cat.name()+'.tsv')).open('w',newline='') as f:
        w=csv.writer(f,delimiter='\t')
        for name,typ in sorted(cat.nodeTypes().items()):
            if 'moonray' in name.lower():
                w.writerow([name,typ.description(),typ.definition().libraryFilePath() if typ.definition() else 'builtin'])
try:
    import moonray_material_builder as mb
    v=hou.node('/mat')
    if v is None: v=hou.node('/').createNode('matnet','audit_mat')
    b=v.createNode('subnet','audit_builder')
    mb.setup_moonray_material_builder(b)
    print('BUILDER',b.path(),[(n.name(),n.type().name()) for n in b.children()])
    b.destroy()
except Exception: errors.append(['builder','smoke',traceback.format_exc()])
try:
    stage=hou.node('/stage')
    if stage is None: stage=hou.node('/').createNode('lopnet','audit_stage')
    asset=stage.createNode('DW_MOONRAY::moonrayrendervars::1')
    print('RENDERVARS',asset.path(),asset.errors(),len(list(asset.stage().Traverse())))
    asset.destroy()
except Exception: errors.append(['rendervars','smoke',traceback.format_exc()])
with (out/'errors.tsv').open('w',newline='') as f: csv.writer(f,delimiter='\t').writerows(errors)
print('TEMPLATES',len(rows),'ERRORS',len(errors))
