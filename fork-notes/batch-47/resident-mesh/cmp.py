# cmp.py mesh seeds "scenes" : paired comparison of the GPU films with the CPU film
import sys,array,math
from statistics import mean,stdev
m=sys.argv[1]; S=int(sys.argv[2])
def load(s,k,r):
    b=open(f'f-{m}-{s}-{k}-{r}.film','rb').read(); a=array.array('f',b); u=array.array('I',b)
    n=u[14]; return [a[i]/n for i in range(len(a)) if i%16<3],[a[i]/n for i in range(4,len(a),16)],all(map(math.isfinite,a))
for s in sys.argv[3].split():
    d={1:[],2:[]}; px={1:[],2:[]}; av=[]; other=0; ok=True; N=0
    for r in range(1,S+1):
        c,ca,f=load(s,0,r); ok&=f; av.append(mean(c))
        for k in (1,2):
            g,ga,f=load(s,k,r); ok&=f; e=[x-y for x,y in zip(g,c)]; d[k].append(sum(e)/len(e)); px[k].append(math.sqrt(sum(x*x for x in e)/len(e))/av[-1]); other+=sum(abs(x-y)>1e-4 for x,y in zip(ga,ca)); N+=len(ca)
    print('scene',s,'finite' if ok else 'NOT FINITE','mean %.4f'%mean(av),*[f"| {n} diff {100*mean(d[k])/mean(av):+.4f}% = {abs(mean(d[k]))/(stdev(d[k])/S**.5+1e-30):.2f} SE, per pixel {100*mean(px[k]):.2f}%" for k,n in ((1,'mega'),(2,'queue'))],f'| other first hit {other}/{N}')
