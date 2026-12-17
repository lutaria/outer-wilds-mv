from prep import *
import numpy as np,datetime
b=[json.loads(p.read_text()) for p in (Q/'Batches').glob('S*-v*.json')]
if not b: print('No closed batches');sys.exit()
r=rows(E/'Cuts.csv'); done={x['shot'] for x in b};selected=[x for x in r if x['raw']]
print('Date',datetime.datetime.now().astimezone().isoformat(),'batches',len(b),'covered',len(done),'takes',sum(len(x['seeds']) for x in b),'edit capacity',sum(int(x['out24'])-int(x['in24']) for x in r if x['shot'] in done)/24,'selected',len(selected),sum(int(x['out24'])-int(x['in24']) for x in selected)/24)
print('Mean total, startup, first, second, trim in seconds',np.mean([x['total_s'] for x in b]),np.mean([x['start_s'] for x in b]),np.mean([x['request_s'][0] for x in b]),np.mean([x['request_s'][1] for x in b if len(x['request_s'])==2]),np.mean([v for x in b for v in x['trim_s']]))
print('minimum remaining hours without retakes or guard',np.mean([x['total_s'] for x in b if len(x['seeds'])==2])*(80-len(done))/3600)
print('last batches',[(x['shot'],x['finish']) for x in sorted(b,key=lambda x:x['finish'])[-3:]])
