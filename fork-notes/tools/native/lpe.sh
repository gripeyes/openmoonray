#!/bin/bash
# lpe.sh scene... : light path layers of the CPU and of native Metal, average of each layer
set -eo pipefail
source "$(dirname "$0")/env.sh"; free_or_stop; use_moonray "$INST"; I=$INST; cd "$WORK/scenes" || exit 2
for s in "$@"; do for m in vectorized metal; do python3 - $s $m <<'P'
import sys,re
s,m=sys.argv[1:]; t=open(s+'.rdla').read()
n=0
def lab(k):
    global n; n+=1; return k.group(0)+'["label"]="light%d",'%(n-1)
t=re.sub(r'^\w*Light\("/l\d"\)\{',lab,t,flags=re.M)
L=dict(pre='unoccluded;C.*[<L.>O]',preDiffuse='unoccluded;C<RD>[<L.>O]',diffuse='C<RD>[<L.>O]',glossy='C<RG>[<L.>O]',mirror='C<RS>[<L.>O]',below='C<T.>.*[<L.>O]',indirect='C[DSG][DSG]+[<L.>O]',l0="C.*<L.'light0'>",l1="C.*<L.'light1'>",emit='CO',direct='C<L.>',all='C.*[<L.>O]')
if n < 2: del L["l1"]
for k,v in L.items(): t+='\nRenderOutput("/o_%s"){["result"]="light aov",["lpe"]="%s",["channel_name"]="%s",["file_name"]="lpe-%s-%s.exr"}'%(k,v,k,s,m)
open('lpe-tmp-%s.rdla'%m,'w').write(t)
P
 rm -f "lpe-$s-$m.exr"
 python3 "$NATIVE_TOOLS/provenance.py" run --timeout 90 "lb-$s-$m" "lpe-tmp-$m.rdla" "$m" "$I/bin/moonray" $ARGS
 test -s "lpe-$s-$m.exr"
 done
 python3 - $s <<'P'
import subprocess,sys,re
s=sys.argv[1]
def st(f):
    i=subprocess.run(['oiiotool','-v','--info',f],capture_output=True,text=True,check=True).stdout
    c=re.search(r'channel list: (.*)',i).group(1).split(', ')
    o=subprocess.run(['oiiotool','--stats',f],capture_output=True,text=True,check=True).stdout
    return dict(zip([x.split()[0] for x in c],map(float,re.search(r'Stats Avg: ([^(]*)',o).group(1).split())))
r={}
for m in('vectorized','metal'):
    r[m]=st(f'lpe-{s}-{m}.exr'); b=st(f'lb-{s}-{m}.exr'); r[m].update({'beauty.'+k:v for k,v in b.items() if k in'RGB'})
if set(r['metal']) != set(r['vectorized']): raise ValueError('different LPE channels')
for k in sorted({x.split('.')[0] for x in r['metal']}):
    f=lambda m:[v for n,v in r[m].items() if n.split('.')[0]==k]
    a,b=sum(f('vectorized')),sum(f('metal')); print(s,'%-9s cpu %.5f gpu %.5f %+.2f%%'%(k,a/3,b/3,100*(b/a-1) if a else 0))
P
done
