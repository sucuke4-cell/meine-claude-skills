# Narration with free Kokoro (kokoro-onnx). Usage: python3 tts.py <episode_dir>
# Model files: ../../.models/kokoro-v1.0.onnx + voices-v1.0.bin (setup.sh downloads them)
import json, sys, os, importlib.util, numpy as np, soundfile as sf
ep=sys.argv[1];spec=importlib.util.spec_from_file_location('s',os.path.join(ep,'script.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
from kokoro_onnx import Kokoro
MD=os.environ.get('KOKORO_DIR',os.path.join(os.path.dirname(__file__),'..','.models'))
k=Kokoro(os.path.join(MD,'kokoro-v1.0.onnx'),os.path.join(MD,'voices-v1.0.bin'))
VOICE=getattr(m,'VOICE','bm_lewis');SPEED=getattr(m,'SPEED',0.88)
SR=24000;CARD=2.4;GAP=0.55
tl=[];t=0.0;audio=[]
def pad(sec):
    global t;audio.append(np.zeros(int(sec*SR),np.float32));t+=sec
for row in m.S:
    sid,card,d0,d1,why,lines=row[:6]
    sc={'id':sid,'card':card,'d0':d0,'d1':d1,'start':t,'lines':[]}
    if len(row)>6: sc['tips']=row[6].get('tips',[]); sc['steps']=[st for st in row[6].get('steps',[]) if isinstance(st,(tuple,list)) and len(st) in (4,5)]  # howTo panels (ep.3 v2)
    pad(CARD if card else 0.6)
    for ln in lines:
        hold=0.0
        if '||' in ln: ln,h=ln.split('||'); ln=ln.rstrip(); hold=float(h)   # "text||2.0" = held silence after the line (story-architect: >= 3 silent beats; ep.4)
        a,sr=k.create(ln,voice=VOICE,speed=SPEED,lang='en-gb')
        idx=np.where(np.abs(a)>0.01)[0];a=a[max(0,idx[0]-200):idx[-1]+800].astype(np.float32)
        audio.append(a);d=len(a)/SR;sc['lines'].append({'text':ln,'start':t,'dur':d});t+=d
        pad(GAP+(0.4 if ln.rstrip().endswith('?') else 0)+hold); sc['lines'][-1]['hold']=hold
    pad(0.5);sc['end']=t;tl.append(sc);print(sid,round(t,1),flush=True)
y=np.concatenate(audio);sf.write(os.path.join(ep,'narration.wav'),y/np.max(np.abs(y))*0.9,SR)
json.dump({'total':t,'scenes':tl},open(os.path.join(ep,'timeline.json'),'w'),indent=1);print('TOTAL',round(t,1))
