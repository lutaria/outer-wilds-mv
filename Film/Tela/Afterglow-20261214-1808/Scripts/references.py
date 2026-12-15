from pathlib import Path
from PIL import Image
import json,sys
W=Path(__file__).resolve().parents[1]
R=W.parents[2]
def crop():
 for out,p,b in [('Resident-front','Resident',(247,62,405,395)),('Resident-back','Resident',(659,65,1200,571)),('Mantle','Resident',(810,163,1050,364)),('Nomai-front','Nomai',(2,7,404,677))]:
  Image.open(R/('Reference/Tela/'+p+'.png')).crop(b).save(W/('Refs/'+out+'.png'))
def extract(seed,frame,name,notes):
 import subprocess
 clip,=W.glob('Runs/*/*-s'+str(seed)+'.mp4')
 output=W/'Refs'/f'{name}.png'
 assert 1<=frame<=120
 subprocess.run(['ffmpeg','-v','error','-i',str(clip),'-vf',f'select=eq(n\\,{frame-1})','-frames:v','1','-y',str(output)],check=True)
 with open(W/'Refs/Continuity.jsonl','a') as f:f.write(json.dumps(dict(file=output.name,source=str(clip.relative_to(W)),seed=seed,frame1=frame,record=notes),ensure_ascii=False)+'\n')
if __name__=='__main__':
 if len(sys.argv)==1:crop()
 else:extract(int(sys.argv[1]),int(sys.argv[2]),*sys.argv[3:])
