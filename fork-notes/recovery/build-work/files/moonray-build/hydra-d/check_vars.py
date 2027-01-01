import hou
from pxr import UsdRender
n=hou.node("/stage").createNode("karmastandardrendervars")
stage=n.stage()
for p in stage.Traverse():
    if p.IsA(UsdRender.Var):
        print(p.GetPath(),[(a.GetName(),str(a.Get()),str(a.GetTypeName())) for a in p.GetAttributes() if a.HasAuthoredValueOpinion()])
