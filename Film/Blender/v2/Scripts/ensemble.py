"""One performance map shared by the synthesizer and the rigs."""
import json,math
from pathlib import Path
T=221
roles=['Riebeck','Chert','Gabbro','Feldspar','Esker','Solanum','Cellist']
entry=[0,5.646,11.29,16.93,22.57,28.21,33.85]
def performance():
 notes=json.load(open('Audio/15_notes.json'))
 song=[(x,d,p,v)for x,d,c,p,v in notes if c==0 and x<45.12 and p<78]
 events={a:[]for a in roles}
 for rk,a in enumerate(roles):
  for i,(x,d,p,v) in enumerate(song):
   if x+.01<entry[rk] or x>44.96:continue
   if rk in [2,3,4] and p<64:continue
   if rk in [3,4] and d<.5 and i%3==0:continue
   if rk==1:continue
   if rk==5 and i%2:continue
   if rk==6:continue
   if rk==0:d=min(.8,d*1.3)
   if rk==2:d=min(1.43,d*.86)
   if rk==3:p-=12;d=min(.75,d*.86)
   if rk==4:p+=12;d=min(.89,d*.78)
   if rk==5:p-=12;d=min(.89,d*1.25)
   events[a].append((x,d,p,v/116))
 for i in range(8,64):
  beat=45.12/64
  events['Chert'].append((i*beat,.22,40+(i%2)*5,.95 if i%4==0 else .61))
  if i%4 in (1,3):events['Chert'].append(((i+.5)*beat,.13,52,.37))
 for i,p in enumerate([43,47,45,43,38,43,45,47]):events['Cellist'].append((33.84+i*1.41,1.36,p,.78))
 return events
if __name__=='__main__':json.dump(performance(),open('Animation/ensemble.json','w'),indent=1)
