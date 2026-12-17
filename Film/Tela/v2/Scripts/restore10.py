"""Retrieve only the outputs of the already guarded S10 job if its terminal did not collect them."""
from inspect_takes import *
from datetime import datetime
import shutil
tag='tv-lbt387i7'
r=Q/'Batches/S10-v01.json'
stage=Path('/mnt/e/H3-Local/Tela-WSL/tmp')/tag/'results'
def active(unit):
 return sp.call(['systemctl','--user','is-active','--quiet',unit+'-'+tag+'.service'])==0
while active('tela-guard') or active('tela-bench'):
 time.sleep(25)
if r.exists():sys.exit(0)
if not stage.exists():sys.exit('Check terminal collection of S10')
src=json.loads((stage/'run.json').read_text())
assert src['seed']==93190550 and src['backend']=='wsl-linux' and not src['join']
out=W/'Runs'/('tela-S10-recovered-'+tag)
out.mkdir(exist_ok=True)
for f in stage.iterdir():
 if f.suffix in ['.mp4','.json','.log','.jpg'] and f.is_file():shutil.copy2(f,out/f.name)
assert len(src['clips'])==1 and src['clips'][0]['seed']==93190550
for row in src['clips']:
 probe(out/row['file']);assert (out/row['sheet']).is_file()
command=(Q/'Batches/S10-v01.txt').read_text().splitlines()[0].split(' ',1)
item=dict(shot='S10',revision=1,command=json.loads(command[1]),start=command[0],finish='2026-12-16T03:13:41.691118+08:00',run=str((out/'run.json').relative_to(W)),seeds=[x['seed'] for x in src['clips']],start_s=src['startup_s'],request_s=[x['request_s'] for x in src['clips']],trim_s=[x['trim_s'] for x in src['clips']],total_s=src['startup_s']+src['clips'][0]['exact5_s'],partial=True,note='Terminal status 143. Kept original guarded job and copied its completed results after service exit.')
r.write_text(json.dumps(item,indent=2))
print('S10 restored from guarded job',tag)
