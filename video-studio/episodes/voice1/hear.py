import soundfile as sf,numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
x,sr=sf.read('audio/final.wav'); x=resample_poly(x.mean(1),1,3).astype(np.float32)
for s in WhisperModel('base.en',compute_type='int8').transcribe(x)[0]: print(round(s.start,1),s.text)
m=WhisperModel('base.en',compute_type='int8'); import json; V=json.load(open('timeline.json'))['vo']
for k in ('open','open2','open3','come','come2','come3','real'):
    v=V[k]; a=int((v['start']-.25)*16000); print(k,'|',' '.join(s.text for s in m.transcribe(np.pad(x[max(0,a):a+int((v['dur']+.6)*16000)],8000))[0]))
