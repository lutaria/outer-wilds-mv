"""Replay the local piano passages at their original speed. Measurement windows follow Cues.csv."""
from playercheck import *
import csv,hashlib
def audition():
 entries=list(csv.DictReader(open('Audio/Cues.csv',encoding='utf-8-sig')))
 names=list(dict.fromkeys(e['track'] for e in entries))
 docs=[]
 for name in names:
  intervals=sorted([(float(e['source_in']),float(e['source_out'])) for e in entries if e['track']==name])
  tag='piano-'+name.split('.')[0]
  p=W.parents[2]/'Music/MikoWorks/mp3'/(name+'.mp3')
  print('Selection',tag,name,intervals,flush=True)
  test(p,tag,windows=intervals,source_only=True)
  evidence=Path('QA/Checks')/(tag+'-player.json')
  record=json.loads(evidence.read_text())
  docs.append(dict(name=name,source=os.path.relpath(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),player=str(evidence),volume=record['volume'],muted=record['muted'],rate=record['rate'],trusted=record['trusted'],levels=record['windows']))
 Path('QA/Checks/piano.json').write_text(json.dumps(docs,ensure_ascii=False,indent=2))
if __name__=='__main__':audition()
