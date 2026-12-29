# cryptomatte.py : coverage of every object, cr-vectorized.exr against cr-metal.exr in this folder
import subprocess,struct,array,collections,tempfile,os
scratch=tempfile.TemporaryDirectory()
T=os.path.join(scratch.name,"p.pfm")
r={}
for m in ('vectorized','metal'):
    cov=collections.Counter()
    for sub in (1,2,3):
        for pair in ('0,1,1','2,3,3'):
            subprocess.run(['oiiotool',f'cr-{m}.exr','--subimage',str(sub),'--ch',pair,'-d','float','-o',T],check=True)
            h=open(T,'rb').read().split(b'\n',3); a=array.array('f',h[3])
            for i in range(0,len(a),3):
                if a[i+1]>0: cov['%08x'%struct.unpack('I',struct.pack('f',a[i]))]+=a[i+1]
    r[m]=cov
for k in sorted(set(r['vectorized'])|set(r['metal'])): print(k,'cpu %.1f gpu %.1f'%(r['vectorized'][k],r['metal'][k]))

if not r['vectorized'] or set(r['vectorized']) != set(r['metal']):
    raise SystemExit('Missing or mismatched Cryptomatte IDs')
for k, value in r['vectorized'].items():
    if not abs(r['metal'][k] / value - 1) <= .001:
        raise SystemExit(f'Coverage differs by more than 0.1% for {k}')
