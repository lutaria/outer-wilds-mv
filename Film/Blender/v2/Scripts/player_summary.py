import json,sys,numpy as np
from pathlib import Path
for name in sys.argv[1:]:
 p=Path('QA')/('player_'+name);info=json.load(open(p/'playback.json'));samples=info['samples'];data=[]
 for a,b in [(0,5),(50,54),(94,98),(99,101.5),(137,143),(170,176),(201,205),(222,229),(244,250),(272,276),(276,278)]:
  q=[r for r in samples if a<=r['t']<b and not r['paused']]
  if not q:continue
  level=np.array([s['level']for s in q]);data.append([a,b,len(level),*np.round(np.max(level,axis=0),6).tolist(),*np.round(np.mean(level,axis=0),6).tolist()])
 z={'player':info['player'],'duration_monotonic':info['seconds'],'last':info['last'],'sample_count':len(samples),'mute_events':sum(s['muted']for s in samples),'min_volume':min(s['volume']for s in samples),'speeds':sorted(set(s['rate']for s in samples)),'time_jumps_over_0.4':int((abs(np.diff([s['t']for s in samples]))>.4).sum()),'levels_schema':['start','end','samples','L max RMS','R max RMS','L mean RMS','R mean RMS'],'levels':data}
 print(name,str(z)[:690]);json.dump(z,open(p/'summary.json','w'),indent=1)
