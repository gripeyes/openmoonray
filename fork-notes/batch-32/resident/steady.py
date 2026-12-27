from report import *
rows=table('steady')
print('elapsed_s scene count median_ms min_ms max_ms maxCommand_ms first20 last20')
for scene in range(3):
 a=[r for r in rows if r['scene']==scene]
 t=[r['wall'] for r in a]
 print(rows[-1]['elapsed'],scene,len(t),median(t),min(t),max(t),max(r['maxCommand'] for r in a),median(t[:20]),median(t[-20:]))
