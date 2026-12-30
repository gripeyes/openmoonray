import sys,OpenImageIO as o
def f(p):
    r=o.ImageInput.open(p);s=r.spec();c=[x.lower() for x in s.channelnames];d=r.read_native_deep_image(0,0);z,a=c.index('z'),c.index('a');out={}
    for i in range(d.pixels):
        x,y=s.x+i%s.width,s.y+i//s.width;t=1;n=0
        for k in range(d.samples(i)):
            if 4.2<d.deep_value(i,z,k)<6: t*=1-min(1,d.deep_value(i,a,k));n+=1
        out[x,y]=(1-t,n)
    return out
A,B=map(f,sys.argv[1:]);k=set(A)|set(B);z=(0,0);g=[(A.get(p,z)[0],B.get(p,z)[0]) for p in k]
full=[(a,b) for a,b in g if a>.4 and b>.4]
print('pixels',len(k),'volume pixels',sum(a>0 for a,_ in g),sum(b>0 for _,b in g),'mean alpha',*(round(sum(v)/len(v),5) for v in zip(*g)),'interior',len(full),'largest interior difference',max(abs(a-b) for a,b in full))
