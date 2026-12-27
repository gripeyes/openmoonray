from pathlib import Path
import math,struct
def film(name):
    result=[]
    for p in struct.iter_unpack('16f',Path('images/'+name+'.bin').read_bytes()):
        values=[p[i] for i in [0,1,2,4,5,6,8,9,10,12,13]]
        assert all(math.isfinite(x) for x in values)
        result.append(values)
    return result
for i in range(0,33,3):
    a,b,c=[film('edge'+str(i+j)) for j in range(3)]
    def error(ref,test):
        return math.sqrt(sum((x[9]-y[9])**2 for x,y in zip(ref,test))/len(ref))
    print(i,error(a,b),error(b,c),sum(abs(p[8])>0 for p in b))
for mode in range(3):
    assert film('edge'+str(30+mode))==film('check'+str(64+mode))
    def counts(name):
        return list(struct.iter_unpack("56xII",Path("images/"+name+".bin").read_bytes()))
    assert counts("edge"+str(30+mode))==counts("check"+str(64+mode))
print('All modes repeat beauty, AOV and variance after edits')
