from pathlib import Path
import math
rows=Path('condition.tsv').read_text().splitlines()[1:]
assert len(rows)==14
for line in rows:
    case,ray,geo,prim,typ,*data=line.split()
    c,h,delta,cpu,gpu,ce,ge,pc,pg=map(float,data)
    assert 0<delta<1.e-3 and max(ce,ge)<=8
    # In radially projected points the vector displacement is r*dN.
    # A near-tangent ray amplifies origin and plane errors by 1/absCos.
    # Triangle u,v gradients have magnitude <= 1/minAltitude.
    extent=1
    for row in Path('outliers.tsv').read_text().splitlines():
        scene,s=row.split('\t',1)
        if scene==case and s.split()[1]==ray:
            q=s.split()
            extent=max(abs(float(t)) for t in q[23:]+q[4:7])
            break
    ulp=2**(math.floor(math.log2(extent))-23)
    assert max(pc,pg)*c<=8*ulp
    assert max(cpu,gpu)*h*c<=8*ulp
    print(case,ray,'amplified position error projected onto plane in ULP',round(max(pc,pg)*c/ulp,4))
