"""Check the actual Blender sequence mix against the stereo PCM master, without saving the project."""
import json
from pathlib import Path
import subprocess
import tempfile
import sys
sys.path.insert(0,'Scripts/lib')
import numpy as np
import soundfile as sf

def run():
    with tempfile.TemporaryDirectory(dir='.') as folder:
        p=Path(folder).resolve()/'test.wav'
        expr=("import bpy; print(bpy.context.window.workspace.name, "
              "[(a.type,a.spaces.active.view_type) for a in bpy.context.screen.areas if a.type=='SEQUENCE_EDITOR']); "
              "r=bpy.ops.sound.mixdown(filepath="+repr(str(p))+",check_existing=False,container='WAV',"
              "codec='PCM',channels='STEREO',format='S24',accuracy=1024,mixrate=48000); assert 'FINISHED' in r")
        subprocess.run(['blender','-b','out-wilds-mv-v2.blend','-t','3','--python-exit-code','1','--python-expr',expr],check=True)
        with sf.SoundFile(p) as a, sf.SoundFile('Audio/Answer.wav') as b:
            assert a.samplerate==b.samplerate==48000 and a.channels==b.channels==2
            report={'rate':a.samplerate,'subtype':a.subtype,'frames_rendered':len(a),'frames_master':len(b)}
            delta=np.zeros(2)
            power=np.zeros(2)
            overlap=min(len(a),len(b))
            for i in range(0,overlap,48000):
                n=min(overlap-i,48000)
                diff=a.read(n)-b.read(n)
                delta=np.maximum(delta,np.abs(diff).max(axis=0))
                power+=np.sum(diff**2,axis=0)
            report.update({'abs_error_peak':delta.tolist(),'abs_error_rms':np.sqrt(power/overlap).tolist()})
            # Blender rounds the mixdown to a complete sample block. Check every
            # extra sample in that final block and every sample within the cut.
            extra=a.read()
            report['trailing_frames']=len(extra)
            report['trailing_abs_peak']=float(np.max(np.abs(extra),initial=0))
            print(report)
            Path('QA/TimelineSound.json').write_text(json.dumps(report,indent=2)+'\n')
            assert len(b)==overlap==13344000 and max(delta)==0
            assert 0<=len(extra)<=1024 and report['trailing_abs_peak']==0
if __name__=='__main__':
    run()
