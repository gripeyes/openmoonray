from report import *
rows=table('check')
cost=table('time')
print('scene mode dY pairedSE meanRGBNoise relativeCostEqualNoise throughput_Msamples_s')
for scene in range(3):
 for mode in range(3):
  a=[r for r in rows if r['scene']==scene and r['mode']==mode and not r['brute']]
  b=[r['wall'] for r in cost if r['scene']==scene and r['mode']==mode and r['seed']>500]
  assert len(a)==8 and len(b)==5
  if mode==0: ref=a
  paired=[r['Y']-s['Y'] for r,s in zip(a,ref)]
  images=[image(r) for r in a]
  mse=sum(sum((v-sum(t)/8)**2 for v in t) for t in zip(*images))/(len(images[0])*7)
  if mode==0: baseline=median(b)*mse
  print(scene,mode,*['%.7g'%v for v in (mean(paired),stdev(paired)/math.sqrt(8),math.sqrt(mse),median(b)*mse/baseline,144*144*16/(1000*median(b)))])
