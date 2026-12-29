# block averages: what is left when noise is averaged away. blocks.py modeA modeB scene...
import subprocess,sys,array,tempfile,os
T=os.path.join(tempfile.mkdtemp(),"p.pfm")
def load(f):
    subprocess.run(['oiiotool',f,'--ch','R,G,B','--resize:filter=box','40x20','-d','float','-o',T],check=True)
    b=open(T,'rb').read(); h=b.split(b'\n',3); a=array.array('f',h[3][:40*20*12]); 
    if float(h[2])>0: a.byteswap()
    return a
A=sys.argv[1]; B=sys.argv[2]
for s in sys.argv[3:]:
    a=load(f'{s}-{A}.exr'); b=load(f'{s}-{B}.exr'); m=sum(a)/len(a)
    r=sorted((((sum(b[i:i+3])-sum(a[i:i+3]))/(sum(a[i:i+3])+.3*m), i//3%40, 19-i//3//40) for i in range(0,len(a),3)),key=lambda t:-abs(t[0]))
    d=[t[0]*100 for t in r]; print(f'{s:10s} block rms {(sum(x*x for x in d)/len(d))**.5:.2f}%  worst',' '.join(f'{x*100:+.0f}%@{i*8},{j*8}' for x,i,j in r[:5]))
