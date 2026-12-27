from report import *
rows=table('check')
def get(stage,i):
 data=Path(f'images/{stage}{i}.bin').read_bytes()
 return list(struct.iter_unpack('3f4x3f4x3f4xffII',data))
for mode in range(3):
 y=[]
 for r in rows:
  if r['scene']!=3 or r['mode']!=mode:continue
  film=get('check',r['idx'])
  vals=[p[9] for p in film if p[3]==p[11]]
  assert vals
  y.append(mean(vals))
 print('white foreground',mode,len(vals),mean(y),stdev(y)/math.sqrt(len(y)))
for i in range(0,30,3):
 a,b,c=[get('edge',i+j) for j in range(3)]
 for j,film in enumerate([a,b,c]):
  assert all(p[11]>0 and (not p[12] or p[11]>=64 and p[11]%32==0) for p in film)
  if not j:continue
  print('edge',i,j,'AOV rms',math.sqrt(mean((p[k]/p[11]-q[k]/q[11])**2 for p,q in zip(a,film) for k in range(3,9))),'count mismatch',sum(p[11:]!=q[11:] for p,q in zip(a,film)))
