"""Verify live Chrome playback samples against the PTS of the decoded film and the shot list."""
from pathlib import Path
import json, sys
import numpy as np
from PIL import Image
from cut import F, shots

q=Path('QA')
ref=np.load(q/'final_review/reference.npy').astype(np.float32)
assert len(ref)==F
def check(name):
    directory=q/('player_'+name)
    info=json.loads((directory/'playback.json').read_text())
    playing=[r for r in info['samples'] if not r['paused']]
    levels=np.array([x['level'] for x in playing])
    summary={'playing_samples':len(playing),'time_coverage':[playing[0]['t'],playing[-1]['t']],
             'rate':sorted(set(s['rate'] for s in playing)),
             'volume':sorted(set(s['volume'] for s in playing)),
             'mute_states':sorted(set(s['muted'] for s in playing)),
             'audio_context':sorted(set(s['ctx'] for s in playing)),
             'max_4096_sample_RMS':levels.max(axis=0).tolist(),
             'playback_quality':info['last']['quality']}
    assert summary['rate']==[1] and summary['volume']==[1]
    assert summary['mute_states']==[name=='silent']
    assert summary['audio_context']==['running']
    if name=='alt':
        windows=[]
        for left,right in info['windows']:
            block=[r['level'] for r in playing if left<=r['t']<=right]
            windows.append([left,right,*np.max(block,axis=0).tolist()])
        summary['window_peak_rms']=windows
        assert len(windows)==5 and min(min(row[2:]) for row in windows)>.001
        return summary
    assert info['last']['ended'] and info['last']['t']==278
    assert info['last']['quality']['total']==F and info['last']['quality']['corrupted']==0
    if name=='silent':
        assert levels.max()==0
    else:
        assert levels.max(axis=0).min()>.01
    samples=json.loads((directory/'samples4Hz.json').read_text())
    seq=np.arange(F*4//30)
    intervals=np.array([r[0] for r in samples])
    summary['missing_quarter_second_intervals']=np.setdiff1d(seq,intervals).tolist()
    ids=[]
    errors=[]
    last_page=None
    for index,t,count in samples:
        page_id=index//40
        if last_page!=page_id:
            last_page=page_id
            with Image.open(directory/f'motion_{page_id:02d}.jpg') as im:
                page=im.convert('L')
        x,y=index%10*160,(index%40)//10*90
        tile=page.crop((x,y,x+160,y+90)).resize((48,27),Image.Resampling.BOX)
        i=round(t*30)
        ids.append(i+1)
        errors.append(np.mean(abs(ref[i]-np.array(tile))))
    summary['shot_samples']={s['id']:sum(s['start']<=i<=s['end'] for i in ids)
                             for s in shots.values()}
    summary['luma_error_median']=round(float(np.median(errors)),3)
    summary['luma_error_max']=round(float(max(errors)),3)
    summary['highest_error_frame']=ids[int(np.argmax(errors))]
    summary['luma_error_over_10']=[i for i,e in zip(ids,errors) if e>10]
    assert min(summary['shot_samples'].values())>0
    return summary

for n in sys.argv[1:] or ['main','alt','silent']:
    result=check(n)
    (q/('player_'+n)/'screen_check.json').write_text(json.dumps(result,indent=1)+'\n')
    print(n,{k:v for k,v in result.items() if k!='shot_samples'})
