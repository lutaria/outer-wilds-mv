import os,subprocess,sys
from pathlib import Path
Path('Temp').mkdir(exist_ok=True)
log=Path('QA')/(sys.argv[1]+'.log')
with open(log,'wb')as f:
 p=subprocess.Popen(sys.argv[2:],start_new_session=True,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,env={**os.environ,'TMPDIR':str(Path('Temp').resolve())})
Path(str(log)+'.pid').write_text(str(p.pid))
print(p.pid,log)
