"""Record only clips that were probed and written by the guard before a documented interruption."""
from inspect_takes import *
from datetime import datetime
import re
def rescue(shot,rev):
 label=shot+'-v%02d'%rev
 target=Q/'Batches'/(label+'.json');assert not target.exists()
 log=(Q/'Batches'/(label+'.txt')).read_text()
 dt,cmd=[(s,c) for s,c in re.findall(r'(?m)^(\d{4}-[^ ]+) (\[.*?\])$',log)][-1]
 cmd=json.loads(cmd)
 mpath=Path(re.findall('Output directory: (.+)',log)[-1]).resolve()/'run.json'
 assert mpath.is_relative_to(W/'Runs')
 m=json.loads(mpath.read_text())
 assert 0<len(m['clips'])<m['count'] and m['backend']=='wsl-linux'
 for r in m['clips']:
  assert ('Verified '+r['file']) in log and (mpath.parent/r['sheet']).exists()
  probe(mpath.parent/r['file'])
 stop=re.findall(r'host floor reached (\S+?),',log)[-1]
 finish=datetime.fromisoformat(stop).astimezone()
 item=dict(shot=shot,revision=rev,command=cmd,start=dt,finish=finish.isoformat(),run=str(mpath.relative_to(W)),seeds=[c['seed'] for c in m['clips']],start_s=m['startup_s'],request_s=[c['request_s'] for c in m['clips']],trim_s=[c['trim_s'] for c in m['clips']],total_s=(finish-datetime.fromisoformat(dt)).total_seconds(),partial=True)
 target.write_text(json.dumps(item,indent=2))
 print('recovered only verified raw files',label,item['seeds'])
if __name__=='__main__':rescue(sys.argv[1],int(sys.argv[2]))
