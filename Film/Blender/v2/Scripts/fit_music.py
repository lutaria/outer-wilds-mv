"""First-order correction to reach the surface, using a dry rehearsal with zero offsets."""
from pathlib import Path
import csv
rows=list(csv.reader(open('QA/v4/fit0.csv',encoding='utf-8-sig')))[1:]
assert len(rows)==102
with open('Animation/StrikeFit.csv','w',encoding='utf-8-sig')as fo:
 w=csv.writer(fo);w.writerow(['Actor','OnsetFrame','Hand','Before_mm','DegreeAdjustment'])
 for n,who,i,fr,j,side,v,obj,d in rows:
  g=(float(d)+.32)/(4.42 if who=='Chert' else 6.38)
  w.writerow([who,fr,side,d,round(g,5)])
