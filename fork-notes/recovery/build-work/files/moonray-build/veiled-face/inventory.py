import hou
hou.hipFile.load('/path/to/local-home/coding/moonray-build/veiled-face/veildface-init3.hiplc', suppress_save_prompt=True, ignore_load_warnings=True)
for n in hou.node('/').allSubChildren():
 if n.type().category().name() in ('Lop','Object'):
  print(n.path(), n.type().name(), 'display', n.isDisplayFlagSet() if hasattr(n,'isDisplayFlagSet') else '-')
