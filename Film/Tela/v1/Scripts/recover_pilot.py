"""After the terminal detached, collect this task's own verified files without touching the guard."""
from dispatch import *
tag='tv-gbs90dv7'
src=TELA/'tmp'/tag/'results'
while any(sp.run(['systemctl','--user','is-active','--quiet',f'tela-{unit}-{tag}.service']).returncode==0 for unit in ('guard','bench')):time.sleep(10)
time.sleep(2)
p=W/'Runs'/('tela-20261214-181207-'+tag)
if not list((W/'Runs').glob('*/*s714500.mp4')):
 data=json.loads((src/'run.json').read_text())
 assert data['seed']==714500 and data['guard_log'].endswith('/'+tag+'.host.csv')
 assert len(data['clips'])>0
 p.mkdir(exist_ok=True)
 for path in src.iterdir():
  if path.suffix in ('.mp4','.jpg','.log','.json'):shutil.copy2(path,p/path.name)
 with (W/'QA/Logs/pilot1.log').open('a') as log:
  log.write(str(dt.datetime.now())+' Collected '+str(len(data['clips']))+' through native results after terminal detached, source '+str(src)+'\n')
