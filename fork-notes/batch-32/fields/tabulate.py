from pathlib import Path
import sys
print('scene\tdepth\ttested\tbothHit\tmiss\tdistance\tgeom\tprim\tdata\tuv\tng\tinstance\tmatrix\tedgeCandidates\tgeometric\tunresolved\tinstanced\tnested\tstale\tretry')
for file in sys.argv[1:]:
 for line in Path(file).read_text(errors='replace').splitlines():
  if line.startswith('FIELD '):
   print(Path(file).stem,*((line.split()[2::2]) if 'tested' in line else [line[6:]]),sep='\t')
