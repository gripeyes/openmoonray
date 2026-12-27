# df.py ref test ... : relative mean difference, rms / mean, share of pixels off by >1% and >5%
import subprocess,array,sys
def rd(f):
  subprocess.run(['oiiotool',f,'--ch','0,1,2','-d','float','-o',f[:-4]+'.pfm'],check=True)
  b=open(f[:-4]+'.pfm','rb').read();p=b.split(b'\n',3);a=array.array('f');a.frombytes(p[3]);return a
r=rd(sys.argv[1]);m=sum(r)/len(r)
for t in sys.argv[2:]:
  a=rd(t);d=[x-y for x,y in zip(a,r)];n=len(r)
  print('%-28s mean %+.3f%%  rms %.3f%%  >1%% %.2f%%  >5%% %.2f%%'%(t,100*sum(d)/n/m,100*(sum(x*x for x in d)/n)**.5/m,100*sum(abs(x)>.01*m for x in d)/n,100*sum(abs(x)>.05*m for x in d)/n))
